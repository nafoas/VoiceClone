"""One mouth Step 4: the calculator, built to the detail ledger (docs/ONE_MOUTH_DETAIL.md).

From one mouth (his anatomy, and one sound's tube shape) to the sound at the microphone, exactly, in the frequency
domain. It holds every part the ledger asks for:
- his tube: slices of any grain from the folds to the lips;
- side spaces anywhere: a neck and a cavity (beside the larynx, under the tongue, the cheek, the sinuses), and
  chambers behind them;
- his nose: the shared duct above the soft palate, then two passages (the septum), each to its own nostril;
- yielding walls (mass, loss and stiffness per cm2 of wall), with separate values wherever they are given;
- the air's friction and heat loss at the walls: the engine's [bun] law (Sondhi & Schroeter's sqrt(s) loss, x
  sqrt(ref / area)), or Kirchhoff's boundary layer for the airway tree;
- below the folds, the airway tree (Weibel's symmetric tree as its equivalent tube) ending in the lungs;
- his head: a rigid sphere (its load on each opening, and the sound heard at the microphone's angle), or the
  engine's piston in an infinite wall;
- the folds as a source with the glottis's own impedance between the windpipe and the tube (the folds' coupling
  to both, linearized), or as an ideal flow source.

Two grains of physics, one network:
- mode "exact": each slice a uniform lossy line (its chain matrix: exact for a stepped tube);
- mode "engine": VocalTractLab's own lumped network (TdsModel: one node per section with its air's compliance, its
  walls and its heat loss; each section's inertance and friction half on each side; a section feeding two
  branches shares its half; side spaces as neck + cavity), solved in the frequency domain. Step 5 uses it to tell
  the engine's lumping from its time stepping.

The network is a tree of nodes joined by two-ports; any point can be the source. Units cgs, e^{jwt}.

    from prince_voice.onemouth import calc
    net = calc.Tract(anatomy, shape, f).build()
    H = net.voiced()["H"]          # sound at the microphone per unit of the folds' flow
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

RHO, C, MU = 1.14e-3, 3.5e4, 1.86e-4      # the engine's air (Constants.h): g/cm3, cm/s, dyn s/cm2
GAMMA, PRANDTL = 1.4, 0.71
SIDE_WALL = (0.0, 6500.0, 100000.0)        # the engine's walls of every side space (Tube.cpp)
HUMAN_WALL = (2.4, 5000.0, 100000.0)       # the engine's standard wall (Tube.cpp)


# ---------------------------------------------------------------------------------------------------------------
# the network: a tree of nodes joined by two-ports
# ---------------------------------------------------------------------------------------------------------------
class Net:
    """Nodes (each with a shunt admittance to the outside) joined by reciprocal two-ports, [P1;U1] = K [P2;U2] with
    K = [[A,B],[C,D]], AD - BC = 1, U flowing from n1 to n2 (seen from n2: [[D,B],[C,A]]). An exit is a node whose
    shunt is a radiation load: the flow into it is the flow that leaves him there. The volume the yielding walls move
    (for the sound they give off) is tracked: at nodes (Yw P) and inside edges, as Wp P2 + Wu U2 of the edge's n2 end."""

    def __init__(self, w):
        self.w = np.asarray(w) if np.iscomplexobj(w) else np.asarray(w, float)   # complex: a discrete-time axis
        self.F = len(self.w)
        self.adj: list[list[tuple[int, int]]] = []
        self.Y: list = []            # node shunt admittance (F,) or 0.0
        self.Yw: list = []           # the wall's part of it (radiating walls only), or 0.0
        self.e_n: list[tuple[int, int]] = []
        self.e_K: list = []          # (A, B, C, D) arrays
        self.e_W: list = []          # (Wp, Wu): the walls' flow inside the edge, or None
        self.exits: dict[str, int] = {}
        self.tags: dict[str, int] = {}
        self.sources: dict[str, int] = {}   # name -> the zero-impedance series edge the source sits in
        # the wide tube (Pipe.modes > 1): a node may carry nm > 1 axisymmetric modes (its pressures and flows are
        # vectors, mode 0 the plane wave); an edge may be a modal line or a step (e_M); a series edge between two
        # modal nodes passes their higher modes straight through when e_thru (a source inside the tube). Every
        # other edge joins mode 0 alone, its higher modes meeting a wall there. Off (no modal node): the plain
        # solver below, bit for bit.
        self.nm: list[int] = []
        self.e_M: list = []
        self.e_thru: list[bool] = []
        self.modal = False

    def node(self, Y=0.0, Yw=0.0, tag=None, nm=1):
        self.adj.append([]); self.Y.append(Y); self.Yw.append(Yw); self.nm.append(int(nm))
        if nm > 1:
            self.modal = True
        if tag is not None:
            self.tags[tag] = len(self.Y) - 1
        return len(self.Y) - 1

    def add_shunt(self, n, Y, Yw=0.0):
        self.Y[n] = self.Y[n] + Y; self.Yw[n] = self.Yw[n] + Yw

    def edge(self, n1, n2, A, B, Cm, D=None, W=None, M=None, thru=False):
        e = len(self.e_n)
        self.e_n.append((n1, n2)); self.e_K.append((A, B, Cm, A if D is None else D)); self.e_W.append(W)
        self.e_M.append(M); self.e_thru.append(bool(thru))
        self.adj[n1].append((e, n2)); self.adj[n2].append((e, n1))
        return e

    def series(self, n1, n2, Z, thru=False):
        one = np.ones(self.F, complex)
        return self.edge(n1, n2, one, Z * one, np.zeros(self.F, complex), thru=thru)

    # ---- solving ----------------------------------------------------------------------------------------------
    def _order(self, root, skip_edge):
        """Nodes reachable from root without skip_edge, parents first: list of (node, parent edge, parent)."""
        out = [(root, -1, -1)]; seen = {root}; i = 0
        while i < len(out):
            n = out[i][0]; i += 1
            for e, m in self.adj[n]:
                if e == skip_edge or m in seen:
                    continue
                seen.add(m); out.append((m, e, n))
        return out

    def _K(self, e, near):
        A, B, Cm, D = self.e_K[e]
        return (A, B, Cm, D) if self.e_n[e][0] == near else (D, B, Cm, A)

    def admittance(self, root, skip_edge=-1):
        """Admittance looking into the part of the tree on root's side (without skip_edge), and the pass's state.
        (A modal root: its plane mode's, the higher modes meeting a wall where skip_edge was.)"""
        if self.modal:
            return self._admittance_modal(root, skip_edge)
        order = self._order(root, skip_edge)
        Yn = {n: (np.zeros(self.F, complex) + self.Y[n]) for n, _, _ in order}
        Yin = {}
        for n, e, p in reversed(order):
            if e < 0:
                continue
            A, B, Cm, D = self._K(e, p)
            yl = Yn[n]
            Yin[e] = (Cm + D * yl) / (A + B * yl)
            Yn[p] = Yn[p] + Yin[e]
        return Yn[root], (order, Yn, Yin)

    def propagate(self, state, U0):
        """Push a flow U0 into the root of a solved part: node pressures, exit flows, the walls' flow. (A modal root:
        U0 the plane mode's flow, or the flows of all its modes (F, nm); every node's P its plane mode's pressure.)"""
        if self.modal:
            return self._propagate_modal(state, U0)
        order, Yn, Yin = state
        root = order[0][0]
        P = {root: U0 / Yn[root]}
        wall = np.zeros(self.F, complex) + self.Yw[root] * P[root]
        for n, e, p in order[1:]:
            A, B, Cm, D = self._K(e, p)
            P[n] = P[p] / (A + B * Yn[n])
            W = self.e_W[e]
            if W is not None:    # the walls' flow inside the edge, from its n2 end's pressure and flow (n1 -> n2)
                if self.e_n[e][0] == p:
                    wall = wall + W[0] * P[n] + W[1] * (Yn[n] * P[n])
                else:
                    wall = wall + W[0] * P[p] - W[1] * (Yin[e] * P[p])
            yw = self.Yw[n]
            if not np.isscalar(yw) or yw != 0.0:
                wall = wall + yw * P[n]
        flows = {k: self.Y[x] * P[x] for k, x in self.exits.items() if x in P}
        return P, flows, wall

    def gap_solve(self, edge, Ps):
        """A pressure source Ps in series inside `edge` (a series element: its own impedance stays in the loop).
        Returns the loop flow and both sides' propagation (side 1: edge's first node, flow pushed out of it = -U)."""
        n1, n2 = self.e_n[edge]
        Y1, s1 = self.admittance(n1, edge)
        Y2, s2 = self.admittance(n2, edge)
        Zs = self.e_K[edge][1]
        if self.modal and self.e_thru[edge] and self.nm[n1] > 1:
            # inside the wide tube: the higher modes pass the source; P2 - P1 = e0 (Ps - Zs U_0), P1 = -Z1 U, P2 = Z2 U
            Z = np.linalg.inv(s1[1][n1]) + np.linalg.inv(s2[1][n2])
            Z[:, 0, 0] = Z[:, 0, 0] + Zs
            e0 = np.zeros((self.F, self.nm[n1]), complex); e0[:, 0] = Ps
            Uv = np.linalg.solve(Z, e0[:, :, None])[:, :, 0]
            return Uv[:, 0], self.propagate(s1, -Uv), self.propagate(s2, Uv)
        U = Ps / (Zs + 1.0 / Y1 + 1.0 / Y2)
        return U, self.propagate(s1, -U), self.propagate(s2, U)

    # ---- the wide tube's solver (any node with nm > 1) ---------------------------------------------------------
    def _admittance_modal(self, root, skip_edge):
        order = self._order(root, skip_edge)
        nm = self.nm
        Yn = {}
        for n, _, _ in order:
            if nm[n] > 1:
                Y = np.zeros((self.F, nm[n], nm[n]), complex); Y[:, 0, 0] = Y[:, 0, 0] + self.Y[n]
            else:
                Y = np.zeros(self.F, complex) + self.Y[n]
            Yn[n] = Y
        Yin, Rs = {}, {}
        for n, e, p in reversed(order):
            if e < 0:
                continue
            yl, M = Yn[n], self.e_M[e]
            if M is None:
                A, B, Cm, D = self._K(e, p)
                if self.e_thru[e] and nm[n] > 1:                       # a series source: its Z on mode 0 alone
                    if np.all(B == 0):
                        y = yl
                    else:
                        Zl = np.linalg.inv(yl); Zl[:, 0, 0] = Zl[:, 0, 0] + B; y = np.linalg.inv(Zl)
                else:
                    y0 = yl if nm[n] == 1 else _plane(yl)
                    y = (Cm + D * y0) / (A + B * y0)
            elif M[0] == "line":                                     # n and p carry the same modes
                _, gL, Yc = M
                E = np.exp(-gL)
                Rf = np.linalg.solve(yl + _dg(Yc), _dg(Yc) - yl)
                Rn = E[:, :, None] * Rf * E[:, None, :]
                I = np.eye(nm[n])[None]
                y = np.swapaxes(np.linalg.solve(np.swapaxes(I + Rn, 1, 2), np.swapaxes(Yc[:, :, None] * (I - Rn), 1, 2)), 1, 2)
                Rs[e] = (Rf, Rn, E)
            else:                                                    # a step: P_small = F^T P_big, U_big = F U_small
                _, Fm, big = M
                ylm = yl[:, None, None] if nm[n] == 1 else yl
                if self.e_n[e][big] == p:                            # from the big side, into the small one
                    y = Fm[None] @ ylm @ Fm.T[None]
                else:
                    y = np.linalg.inv(Fm.T[None] @ np.linalg.inv(ylm) @ Fm[None])
                if nm[p] == 1:
                    y = y[:, 0, 0]
            Yin[e] = y
            if nm[p] > 1 and np.ndim(y) == 1:
                Yp = Yn[p].copy(); Yp[:, 0, 0] = Yp[:, 0, 0] + y; Yn[p] = Yp
            else:
                Yn[p] = Yn[p] + y
        Yr = Yn[root] if nm[root] == 1 else _plane(Yn[root])
        return Yr, (order, Yn, Yin, Rs)

    def _propagate_modal(self, state, U0):
        order, Yn, Yin, Rs = state
        nm = self.nm
        root = order[0][0]

        def p0(v):
            return v if v.ndim == 1 else v[:, 0]
        if nm[root] > 1:
            Uv = U0 if np.ndim(U0) == 2 else np.zeros((self.F, nm[root]), complex) + np.c_[U0, np.zeros((self.F, nm[root] - 1))]
            Pv = {root: np.linalg.solve(Yn[root], Uv[:, :, None])[:, :, 0]}
        else:
            Pv = {root: U0 / Yn[root]}
        wall = np.zeros(self.F, complex) + self.Yw[root] * p0(Pv[root])
        for n, e, p in order[1:]:
            Pp, M = Pv[p], self.e_M[e]
            W = self.e_W[e]
            if M is None:
                A, B, Cm, D = self._K(e, p)
                if self.e_thru[e] and nm[n] > 1:
                    if np.all(B == 0):
                        Pc = Pp
                    else:
                        G = np.zeros((self.F, nm[n], nm[n]), complex); G[:, 0, :] = B[:, None] * Yn[n][:, 0, :]
                        Pc = np.linalg.solve(np.eye(nm[n])[None] + G, Pp[:, :, None])[:, :, 0]
                    Un0 = (Yn[n] @ Pc[:, :, None])[:, 0, 0]
                    Ue0 = (Yin[e] @ Pp[:, :, None])[:, 0, 0]
                else:
                    y0 = Yn[n] if nm[n] == 1 else _plane(Yn[n])
                    P0 = p0(Pp) / (A + B * y0)
                    if nm[n] == 1:
                        Pc = P0
                    else:
                        u = np.zeros((self.F, nm[n]), complex); u[:, 0] = y0 * P0
                        Pc = np.linalg.solve(Yn[n], u[:, :, None])[:, :, 0]
                    Un0 = y0 * P0
                    Ue0 = Yin[e] * p0(Pp)
            elif M[0] == "line":
                Rf, Rn, E = Rs[e]
                a = np.linalg.solve(np.eye(nm[n])[None] + Rn, Pp[:, :, None])[:, :, 0] * E
                Pc = a + (Rf @ a[:, :, None])[:, :, 0]
                Un0 = (Yn[n] @ Pc[:, :, None])[:, 0, 0]
                Ue0 = (Yin[e] @ Pp[:, :, None])[:, 0, 0]
            else:
                _, Fm, big = M
                if self.e_n[e][big] == p:
                    Pc = (Fm.T[None] @ (Pp if Pp.ndim == 2 else Pp[:, None])[:, :, None])[:, :, 0]
                else:
                    Ue = (Yin[e] @ Pp[:, :, None])[:, :, 0] if Pp.ndim == 2 else (Yin[e] * Pp)[:, None]
                    ylm = Yn[n][:, None, None] if nm[n] == 1 else Yn[n]
                    Pc = np.linalg.solve(ylm, (Fm[None] @ Ue[:, :, None]))[:, :, 0]
                if nm[n] == 1:
                    Pc = Pc[:, 0]
                Un0 = Ue0 = None
            Pv[n] = Pc
            if W is not None:    # the walls' flow inside the edge (its plane mode), from its n2 end (n1 -> n2)
                if self.e_n[e][0] == p:
                    wall = wall + W[0] * p0(Pc) + W[1] * Un0
                else:
                    wall = wall + W[0] * p0(Pp) - W[1] * Ue0
            yw = self.Yw[n]
            if not np.isscalar(yw) or yw != 0.0:
                wall = wall + yw * p0(Pc)
        P = {n: p0(v) for n, v in Pv.items()}
        flows = {k: self.Y[x] * P[x] for k, x in self.exits.items() if x in P}
        return P, flows, wall


def _plane(Ym):
    """A modal node's plane-mode admittance when its higher modes carry no flow there: 1 / (Y^-1)_00."""
    return 1.0 / np.linalg.inv(Ym)[:, 0, 0]


def _dg(v):
    out = np.zeros(v.shape + (v.shape[-1],), complex)
    i = np.arange(v.shape[-1]); out[..., i, i] = v
    return out


FAST_PRODUCT = False     # the game sets this (scripts/onemouth/step8_engine.py): _run_product compiled, straight through


def _run_product(A, B, Cm, D, wf=None):
    if FAST_PRODUCT:
        return _run_product_fast(A, B, Cm, D, wf)
    return _run_product_scan(A, B, Cm, D, wf)


def _run_product_fast(A, B, Cm, D, wf=None):
    """_run_product_scan's answer (the same products, the same to round-off), compiled and straight through each
    frequency: M_{m-1} = K_{m-1}, M_k = K_k M_{k+1} (the speed audit, docs/ONE_MOUTH_SPEED.md, D)."""
    A = np.ascontiguousarray(A, complex); B = np.ascontiguousarray(B, complex)
    Cm = np.ascontiguousarray(Cm, complex); D = np.ascontiguousarray(D, complex)
    has_w = wf is not None
    W_ = np.ascontiguousarray(wf, complex) if has_w else np.zeros((1, 1), complex)
    a, b, c, d, wp, wu = _suffix_products(A, B, Cm, D, W_, has_w)
    return a, b, c, d, ((wp, wu) if has_w else None)


def _suffix_products_py(A, B, Cm, D, W_, has_w):
    m, nf = A.shape
    oa = np.empty(nf, np.complex128); ob = np.empty(nf, np.complex128)
    oc = np.empty(nf, np.complex128); od = np.empty(nf, np.complex128)
    wp = np.zeros(nf, np.complex128); wu = np.zeros(nf, np.complex128)
    for f in range(nf):
        a = A[m - 1, f]; b = B[m - 1, f]; c = Cm[m - 1, f]; d = D[m - 1, f]
        # walls: sum_k wf_k (M_k[1,:] - M_{k+1}[1,:]), M_m = identity
        if has_w:
            wp[f] += W_[m - 1, f] * (c - 0.0)
            wu[f] += W_[m - 1, f] * (d - 1.0)
        for k in range(m - 2, -1, -1):
            a2 = A[k, f] * a + B[k, f] * c
            b2 = A[k, f] * b + B[k, f] * d
            c2 = Cm[k, f] * a + D[k, f] * c
            d2 = Cm[k, f] * b + D[k, f] * d
            if has_w:
                wp[f] += W_[k, f] * (c2 - c)
                wu[f] += W_[k, f] * (d2 - d)
            a, b, c, d = a2, b2, c2, d2
        oa[f] = a; ob[f] = b; oc[f] = c; od[f] = d
    return oa, ob, oc, od, wp, wu


try:
    from numba import njit as _njit
    _suffix_products = _njit(cache=True)(_suffix_products_py)
except Exception:        # pragma: no cover
    _suffix_products = _suffix_products_py


def _run_product_scan(A, B, Cm, D, wf=None):
    """A run of two-ports k = 0..m-1 (arrays (m, F), near end first) as one: K = K_0 K_1 ... K_{m-1}, by a log-depth
    scan of the suffix products M_k = K_k ... K_{m-1}. With wf (the walls' share of each piece's shunt flow): the
    walls' flow in the run, Wp P_m + Wu U_m, from U_k - U_{k+1} = (M_k - M_{k+1})[1,:] [P_m; U_m]."""
    m = A.shape[0]
    # S_j = R_j R_{j-1} ... R_0 with R_j = K_{m-1-j}: an inclusive scan (Hillis & Steele) on the reversed run
    a, b, c, d = A[::-1].copy(), B[::-1].copy(), Cm[::-1].copy(), D[::-1].copy()
    off = 1
    while off < m:
        a2 = a[off:] * a[:-off] + b[off:] * c[:-off]
        b2 = a[off:] * b[:-off] + b[off:] * d[:-off]
        c2 = c[off:] * a[:-off] + d[off:] * c[:-off]
        d2 = c[off:] * b[:-off] + d[off:] * d[:-off]
        a[off:], b[off:], c[off:], d[off:] = a2, b2, c2, d2
        off *= 2
    # M_k = S_{m-1-k}
    Mc, Md = c[::-1], d[::-1]
    W = None
    if wf is not None:
        Mc1 = np.vstack([Mc[1:], np.zeros((1, A.shape[1]), complex)])
        Md1 = np.vstack([Md[1:], np.ones((1, A.shape[1]), complex)])
        W = (np.sum(wf * (Mc - Mc1), axis=0), np.sum(wf * (Md - Md1), axis=0))
    return a[-1], b[-1], c[-1], d[-1], W


# ---------------------------------------------------------------------------------------------------------------
# the head: radiation loads and the sound at the microphone
# ---------------------------------------------------------------------------------------------------------------
def piston_load(area, w):
    """The engine's piston in an infinite wall (Flanagan): R parallel L (acoustic impedance)."""
    area = max(float(area), 1e-4)
    Rr = 128 * RHO * C / (9 * np.pi ** 2 * area)
    Lr = 8 * RHO / (3 * np.pi * np.sqrt(np.pi * area))
    jwL = 1j * w * Lr
    return jwL * Rr / (Rr + jwL)


def baffled_piston_exact(area, w):
    """Textbook: a rigid circular piston in an infinite wall (Rayleigh; Bessel J1 and Struve H1)."""
    from scipy.special import j1, struve
    a = np.sqrt(area / np.pi); x = 2 * w / C * a
    x = np.maximum(x, 1e-9)
    return RHO * C / area * ((1 - 2 * j1(x) / x) + 1j * 2 * struve(1, x) / x)


def _h2_logs(nmax, x):
    """Outgoing spherical Hankel functions (e^{jwt}: h2 = j - i y): log h_n(x) and h_n'(x)/h_n(x), n = 0..nmax,
    by the stable upward ratio recurrence. x: (F,)."""
    x = np.asarray(x, float)
    h0 = 1j * np.exp(-1j * x) / x
    h1 = np.exp(-1j * x) * (1j / x ** 2 - 1.0 / x)
    logh = np.empty((nmax + 1, len(x)), complex); dr = np.empty_like(logh)
    logh[0] = np.log(h0)
    q = h1 / h0                                   # h_n / h_{n-1}
    for n in range(1, nmax + 1):
        if n > 1:
            q = (2 * n - 1) / x - 1.0 / q
        logh[n] = logh[n - 1] + np.log(q)
    # h_n' = h_{n-1} - (n+1)/x h_n  ->  h_n'/h_n = 1/q_n - (n+1)/x ; for n = 0: h_0' = -h_1
    dr[0] = -h1 / h0
    q = h1 / h0
    for n in range(1, nmax + 1):
        if n > 1:
            q = (2 * n - 1) / x - 1.0 / q
        dr[n] = 1.0 / q - (n + 1) / x
    return logh, dr


def _legendre_all(nmax, c):
    P = np.empty(nmax + 2); P[0] = 1.0; P[1] = c
    for n in range(1, nmax + 1):
        P[n + 1] = ((2 * n + 1) * c * P[n] - n * P[n - 1]) / (n + 1)
    return P


_CAP = {}


def _cap_terms(area, a, nlim=20000):
    """A cap of `area` on a sphere of radius a: its half-angle's cosine, the series length, I_n = int_{x0}^1 P_n,
    and the large-order tail sums T1 = sum (2n+1) I_n^2 / (2(n+1)), T2 = sum (2n+1) I_n^2 / (2 (n+1)^2 (2n-1)) from
    each n on (cached per cap)."""
    key = (round(float(area), 9), round(float(a), 6))
    if key in _CAP:
        return _CAP[key]
    x0 = 1.0 - area / (2 * np.pi * a * a)
    th0 = np.arccos(np.clip(x0, -1, 1))
    nmax = int(min(nlim, max(60, 60.0 / max(th0, 1e-5))))
    P = _legendre_all(nmax + 1, x0)
    n = np.arange(nmax + 1)
    In = np.empty(nmax + 1); In[0] = 1.0 - x0
    In[1:] = (P[0:nmax] - P[2:nmax + 2]) / (2 * n[1:] + 1)
    t1 = (2 * n + 1) * In ** 2 / (2 * (n + 1))
    t2 = (2 * n + 1) * In ** 2 / (2 * (n + 1) ** 2 * np.maximum(2 * n - 1, 1))
    T1 = np.cumsum(t1[::-1])[::-1]; T2 = np.cumsum(t2[::-1])[::-1]     # sums from n to nmax
    if len(_CAP) > 256:            # bounded: a fit visits thousands of opening areas (the values are unchanged)
        _CAP.clear()
    _CAP[key] = (x0, nmax, In, T1, T2)
    return _CAP[key]


_HEADC = {}


HEAD_W_TOP = [None]   # a grid solved in blocks (build_engine.pieces): the whole grid's top frequency (rad/s), so
                      # each block's head series has as many exact terms as one solve of the whole grid would (the
                      # same numbers); None: the grid's own top (as always)


def _head_x_top(x, a):
    """The top of ka the head's series is sized for: this grid's, or the whole grid's when solved in blocks."""
    t = float(np.max(x))
    return t if HEAD_W_TOP[0] is None else max(t, HEAD_W_TOP[0] / C * a)


def _head_cached(fn):
    """The head's results depend only on (area, radius, angle, frequencies): kept, so a fit that moves only the
    widths inside the tube does not recompute them (the same numbers, read-only)."""
    def g(area, a, w, *args, **kw):
        w = np.asarray(w, float)
        key = (fn.__name__, float(area), float(a), args, tuple(sorted(kw.items())), w.tobytes(), HEAD_W_TOP[0])
        r = _HEADC.get(key)
        if r is None:
            if len(_HEADC) > 512:
                _HEADC.clear()
            r = fn(area, a, w, *args, **kw)
            r.setflags(write=False)
            _HEADC[key] = r
        return r
    g.__name__ = fn.__name__; g.__doc__ = fn.__doc__
    return g


@_head_cached
def sphere_cap_load(area, a, w, exact_all=False):
    """Acoustic impedance of a cap of `area` (uniform normal velocity) on a rigid sphere of radius a (Morse &
    Ingard 7.2): Z = (2 pi a^2 / A^2) sum_n (2n+1)/2 I_n^2 z_n, z_n = -j rho c h_n(ka) / h_n'(ka).
    Terms past n0 = ka + 50 use the large-order form z_n = j rho c x / (n+1) (1 + x^2 / ((n+1)(2n-1))), summed
    once per cap (exact_all: every term exactly, for the check)."""
    x0, nmax, In, T1, T2 = _cap_terms(area, a)
    k = w / C; x = k * a
    n0 = nmax if exact_all else int(min(nmax, _head_x_top(x, a) + 50))
    _, dr = _h2_logs(n0, x)
    zn = -1j * RHO * C / dr
    n = np.arange(n0 + 1)[:, None]
    s = np.sum((2 * n + 1) / 2 * In[: n0 + 1, None] ** 2 * zn, axis=0)
    if n0 < nmax:
        s = s + 1j * RHO * C * (x * T1[n0 + 1] + x ** 3 * T2[n0 + 1])
    return 2 * np.pi * a * a / area ** 2 * s


@_head_cached
def sphere_far(area, a, w, theta_deg, nmax=None):
    """Far-field sound of a cap on a rigid sphere at angle theta from the cap's axis, over a free monopole of the
    same flow (-> 1 at low frequency; the e^{-jkr}/r of the path removed)."""
    x0, nm, In, _, _ = _cap_terms(area, a)
    k = w / C; x = k * a
    nmax = int(min(nm, _head_x_top(x, a) + 60)) if nmax is None else nmax
    logh, dr = _h2_logs(nmax, x)
    n = np.arange(nmax + 1)
    P = _legendre_all(nmax + 1, np.cos(np.radians(theta_deg)))[: nmax + 1]
    un = (2 * n + 1) * In[: nmax + 1] * (2 * np.pi * a * a / area)   # 4 pi (u_n/u0) / area x a^2: (2n+1) for a point
    # 1/h_n' = exp(-log h_n) / (h_n'/h_n)
    inv_hp = np.exp(-logh) / dr
    jn1 = (1j) ** (n + 1)
    s = np.sum((-jn1 * un * P)[:, None] * inv_hp, axis=0)
    return s / x ** 2


# ---------------------------------------------------------------------------------------------------------------
# the parts
# ---------------------------------------------------------------------------------------------------------------
@dataclass
class Pipe:
    """A run of slices from the end where it joins (or the folds) to its far end."""
    A: np.ndarray
    L: np.ndarray
    wall: tuple | None = None        # (M, B, K) per cm2 of wall: scalars or per-slice arrays; None = rigid
    loss: str = "bun"                # "bun" (the engine's [bun] law), "kirchhoff" (boundary layer), "none"
    lining: float = 1.0              # x the loss (a folded lining's extra surface)
    rloss: np.ndarray | None = None  # kirchhoff: the radius of the real branches (a tree's), per slice
    visc: bool = True                # the engine's steady friction (Poiseuille), half per side of each section
    end: str = "closed"              # "radiate", "closed", "matched", "load", "open" (p = 0: textbook tests)
    load: object = None              # end "load": the far end's impedance (scalar or per frequency)
    atten: float = 0.0               # a frequency-flat loss, Np/cm (the fold simulator's per-slice loss; checks only)
    damping: float = 0.0             # nostril damping: x rho c / A in series with the radiation load
    radiating_walls: bool = False    # its walls' motion is heard (the engine: pharynx and mouth)
    name: str = ""
    kids: list = field(default_factory=list)   # (x cm from the joining end, Pipe or Side)
    modes: int = 1                   # the wide tube (multimodal.py): its widest slice carries this many round
                                     # (axisymmetric) modes, the others in proportion to their radius; 1: the plane
                                     # wave alone (the old tube, bit for bit). Exact mode only.


@dataclass
class Side:
    """A side space: a neck (inertance and friction) into a cavity (its air's compliance and its walls)."""
    neck_A: float
    neck_L: float
    V: float
    surface: float = 1.0             # x a sphere's surface (a labyrinth's folds)
    loss: float = 1.0                # x the neck's friction
    wall: tuple = SIDE_WALL
    name: str = ""
    kids: list = field(default_factory=list)   # chambers behind it: (0.0, Side)


@dataclass
class Source:
    """The hiss: a pressure source in series with the tube at x (Stevens' dipole at an obstacle or just past a
    narrowing; the engine's noise sources are of this kind). Its spectrum is applied by Tract.noise."""
    name: str = "hiss"


def hiss_spectrum(f, corner):
    """The engine's noise rule's shape: white noise through a 2nd-order low-pass (Q = 1/sqrt 2) at `corner` Hz
    (the ledger: the engine's human corner / his size). Amplitude per unit source strength."""
    return 1.0 / np.sqrt(1.0 + (np.asarray(f, float) / corner) ** 4)


@dataclass
class Losses:
    q: float = 4.0                   # Sondhi & Schroeter's loss constant (rad/s); the engine's [bun] q
    ref_area: float = 3.0            # cm2: q x sqrt(ref / A) as the tube narrows (0: off)
    slit: float = 0.01               # cm: below this half-axis a section's steady friction is a slit's (engine)
    sqrt_s: str = "exact"            # "exact" or "engine" (the engine's sum of first-order terms)
    stiffen_narrow: object = False   # the engine's rule (TdsModel::setTube): a section narrower than 1 cm2 has its
                                     # wall stiffness / max(A, 0.01); a side space by its NECK's area.
                                     # True / "all", or "tube" / "sides" only (to split its effect)


def _sqrt_s_engine(w):
    p, c = _SQRT_TERMS[0] if _SQRT_TERMS[0] is not None else _fit_sqrt()
    s = 1j * w[None, :]
    return np.sum(c[:, None] * s / (s + p[:, None]), axis=0)


_SQRT_TERMS = [None]


def _fit_sqrt(n=10, f_lo=20.0, f_hi=40000.0):
    """The engine's fit (vtl_tube.sqrt_s_terms): sqrt(s) ~ sum_k c_k s / (s + p_k)."""
    from scipy.optimize import nnls
    p = 2 * np.pi * np.geomspace(f_lo, f_hi, n)
    w = 2 * np.pi * np.geomspace(30.0, 16000.0, 400); s = 1j * w
    T = s[:, None] / (s[:, None] + p[None, :]); y = np.sqrt(s)
    W = 1.0 / np.abs(y)[:, None]
    c, _ = nnls(np.r_[(T * W).real, (T * W).imag], np.r_[(y[:, None] * W).real[:, 0], (y[:, None] * W).imag[:, 0]])
    _SQRT_TERMS[0] = (p, c)
    return p, c


class Builder:
    """Lays pipes and side spaces into a Net, at the chosen grain of physics."""

    def __init__(self, w, mode="exact", losses: Losses | None = None, head=None):
        self.net = Net(w); self.w = self.net.w; self.mode = mode
        self.loss = losses or Losses()
        self.head = head or dict(kind="baffle")
        self.sjw = np.sqrt(1j * self.w) if self.loss.sqrt_s == "exact" else _sqrt_s_engine(self.w)

    # ---- per-slice physics ------------------------------------------------------------------------------------
    def _slices(self, p: Pipe):
        A = np.maximum(np.asarray(p.A, float), 1e-4); L = np.asarray(p.L, float); S = len(A)
        w = self.w[None, :]
        r = np.sqrt(A / np.pi)
        a = np.maximum(r, self.loss.slit); b = A / (np.pi * a)
        Rhalf = 2 * MU * L * (a * a + b * b) / (np.pi * a ** 3 * b ** 3) if p.visc else np.zeros(S)
        if p.loss == "bun":
            q = self.loss.q * (np.sqrt(self.loss.ref_area / A) if self.loss.ref_area > 0 else 1.0)
            kz = RHO / A * np.sqrt(q) * p.lining                      # series, per cm, x sqrt(s)
            ky = A / (RHO * C * C) * np.sqrt(q) * p.lining            # shunt, per cm, x sqrt(s)
        elif p.loss == "kirchhoff":
            rl = np.asarray(p.rloss if p.rloss is not None else r, float)
            kz = RHO / A * (2 / rl) * np.sqrt(MU / RHO) * p.lining
            ky = A / (RHO * C * C) * (GAMMA - 1) * (2 / rl) * np.sqrt(MU / (RHO * PRANDTL)) * p.lining
        else:
            kz = ky = np.zeros(S)
        circ = 2 * np.sqrt(np.pi * A)
        if p.wall is not None:
            M, B, K = (np.broadcast_to(np.asarray(v, float), (S,)) for v in p.wall)
            if self.loss.stiffen_narrow in (True, "all", "tube"):
                K = K / np.minimum(np.maximum(A, 0.01), 1.0)
            # wall admittance per cm of tube: circ / (jw M + B + K / jw)
            yw = circ[:, None] / (1j * w * M[:, None] + B[:, None] + K[:, None] / (1j * w))
        else:
            yw = np.zeros((S, self.net.F), complex)
        if p.atten > 0:   # distortionless line: R' = a rho c / A, G' = a A / (rho c) -> gamma = a + jw/c, Z0 = rho c / A
            Rhalf = Rhalf + 0.5 * L * p.atten * RHO * C / A
            yw = yw + (p.atten * A / (RHO * C))[:, None]
        return A, L, Rhalf, kz, ky, yw

    # ---- pipes ----------------------------------------------------------------------------------------------
    def chain(self, p: Pipe):
        """The whole chain matrix (A, B, C, D) of a pipe without side branches, exact lines, near end first."""
        A, L, Rh, kz, ky, yw = self._slices(p)
        w = self.w
        z = 1j * w[None, :] * (RHO / A)[:, None] + (2 * Rh / L)[:, None] + kz[:, None] * self.sjw[None, :]
        y = 1j * w[None, :] * (A / (RHO * C * C))[:, None] + yw + ky[:, None] * self.sjw[None, :]
        g = np.sqrt(z * y); Z0 = np.sqrt(z / y); x = g * L[:, None]
        ch, sh = np.cosh(x), np.sinh(x)
        a_, b_, c_, d_, _ = _run_product(ch, Z0 * sh, sh / Z0, ch)
        return a_, b_, c_, d_

    def end_impedance(self, p: Pipe):
        w = self.w; area = float(np.maximum(np.asarray(p.A, float)[-1], 1e-4))
        if p.end == "matched":
            return np.full(len(w), RHO * C / area + 0j)
        if p.end == "load":
            return np.zeros(len(w), complex) + p.load
        raise ValueError("end_impedance: matched or load ends only")

    def pipe(self, p: Pipe, n0, parent_K=0.0):
        """Lay pipe p from node n0 (where it joins). Returns nothing; registers exits and children."""
        A, L, Rh, kz, ky, yw = self._slices(p)
        S = len(A)
        kids = sorted(p.kids, key=lambda t: t[0])
        if self.mode == "exact" and getattr(p, "modes", 1) > 1:
            self._pipe_modal(p, n0, A, L, Rh, kz, ky, yw, kids)
        elif self.mode == "exact":
            self._pipe_exact(p, n0, A, L, Rh, kz, ky, yw, kids)
        else:
            self._pipe_engine(p, n0, A, L, Rh, kz, ky, yw, kids, parent_K)

    def _pipe_exact(self, p, n0, A, L, Rh, kz, ky, yw, kids):
        """Exact lossy lines, slice by slice; every run of slices between two places where something joins becomes
        one two-port."""
        w = self.w
        x_edges = np.r_[0.0, np.cumsum(L)]
        # the pieces (slice, length) and, after each piece, the children joining there
        pieces, after, ki = [], {}, 0
        start = []
        while ki < len(kids) and kids[ki][0] <= 0.0:
            start.append(kids[ki][1]); ki += 1
        for s in range(len(A)):
            pos, x1 = x_edges[s], x_edges[s + 1]
            while ki < len(kids) and kids[ki][0] < x1:
                xk = max(kids[ki][0], pos)
                if xk > pos + 1e-12:
                    pieces.append((s, xk - pos)); pos = xk
                after.setdefault(len(pieces) - 1, []).append(kids[ki][1]); ki += 1
            pieces.append((s, x1 - pos))
        while ki < len(kids):
            after.setdefault(len(pieces) - 1, []).append(kids[ki][1]); ki += 1
        # per-length line constants of every slice, then every piece's chain matrix
        z = 1j * w[None, :] * (RHO / A)[:, None] + (2 * Rh / L)[:, None] + kz[:, None] * self.sjw[None, :]
        y = 1j * w[None, :] * (A / (RHO * C * C))[:, None] + yw + ky[:, None] * self.sjw[None, :]
        g = np.sqrt(z * y); Z0 = np.sqrt(z / y)
        si = np.array([q[0] for q in pieces]); lp = np.array([q[1] for q in pieces])
        x = g[si] * lp[:, None]
        ch, sh = np.cosh(x), np.sinh(x)
        Bp, Cp = Z0[si] * sh, sh / Z0[si]
        wf = (yw / y)[si] if p.radiating_walls else None
        cur, k0 = self._attach(start, n0, 0.0), 0
        breaks = sorted(after) + ([len(pieces) - 1] if (len(pieces) - 1) not in after else [])
        for kb in breaks:
            r = slice(k0, kb + 1)
            a_, b_, c_, d_, W = _run_product(ch[r], Bp[r], Cp[r], ch[r], None if wf is None else wf[r])
            nn = self.net.node()
            self.net.edge(cur, nn, a_, b_, c_, d_, W)
            cur, k0 = self._attach(after.get(kb, []), nn, 0.0), kb + 1
        self._end(p, cur, A[-1], 0.0, 0.0)

    def _pipe_modal(self, p, n0, A, L, Rh, kz, ky, yw, kids, sliver=1e-5):
        """The wide tube: each slice a round section on one axis with its own modes (multimodal.py), each piece of
        it (between joins) one modal line, each change of width a step. The plane mode carries the slice's losses
        and walls exactly as _pipe_exact; the higher modes are the air's alone (evanescent in his band). The ends
        (where the pipe joins, and its far end) and every join of a branch meet the higher modes with a wall; a
        source inside passes them. A sliver (a cut tube's lumped-out span, shorter than `sliver` cm) is plane
        wave alone and joins its neighbours without a step (the cut's own orifice is the junction's)."""
        from . import multimodal as MMod
        w = self.w
        x_edges = np.r_[0.0, np.cumsum(L)]
        pieces, after, ki = [], {}, 0
        start = []
        while ki < len(kids) and kids[ki][0] <= 0.0:
            start.append(kids[ki][1]); ki += 1
        R = np.sqrt(A / np.pi)
        pre = {}                       # a source exactly where a slice steps into a narrower one: on the narrow face
        for s in range(len(A)):
            pos, x1 = x_edges[s], x_edges[s + 1]
            while ki < len(kids) and kids[ki][0] < x1:
                xk = max(kids[ki][0], pos)
                if xk > pos + 1e-12:
                    pieces.append((s, xk - pos)); pos = xk
                if (isinstance(kids[ki][1], Source) and s > 0 and abs(kids[ki][0] - x_edges[s]) <= 1e-12
                        and len(pieces) and pieces[-1][0] == s - 1 and R[s] < R[s - 1] and L[s] >= sliver
                        and L[s - 1] >= sliver):
                    pre.setdefault(len(pieces), []).append(kids[ki][1]); ki += 1
                    continue
                after.setdefault(len(pieces) - 1, []).append(kids[ki][1]); ki += 1
            pieces.append((s, x1 - pos))
        while ki < len(kids):
            after.setdefault(len(pieces) - 1, []).append(kids[ki][1]); ki += 1
        z = 1j * w[None, :] * (RHO / A)[:, None] + (2 * Rh / L)[:, None] + kz[:, None] * self.sjw[None, :]
        y = 1j * w[None, :] * (A / (RHO * C * C))[:, None] + yw + ky[:, None] * self.sjw[None, :]
        g = np.sqrt(z * y); Z0 = np.sqrt(z / y)
        wf = (yw / y) if p.radiating_walls else None
        sl = L < sliver
        nmode = np.ones(len(A), int)
        if (~sl).any():
            nmode[~sl] = MMod.modes_for(R[~sl], int(p.modes))
        gh = {}
        for s in np.unique([q[0] for q in pieces]):
            if nmode[s] > 1:
                a = MMod.alphas(nmode[s])[1:] / R[s]
                gam = np.sqrt((a[None, :] ** 2 - (w[:, None] / C) ** 2).astype(complex))
                gh[s] = (gam, gam * A[s] / (1j * w[:, None] * RHO))
        cur = self._attach(start, n0, 0.0)
        prev = None
        for k, (s, lp) in enumerate(pieces):
            if prev is None:                                  # into the first slice: a wall for its higher modes
                nn = self.net.node(nm=nmode[s]); self.net.series(cur, nn, np.zeros(len(w), complex)); cur = nn
            elif prev != s:
                if sl[s] or sl[prev] or nmode[s] == 1 and nmode[prev] == 1 or R[s] == R[prev] and nmode[s] == nmode[prev]:
                    if nmode[s] == nmode[prev] and nmode[s] > 1:   # the same width (a split slice): straight on
                        nn = cur
                    else:
                        nn = self.net.node(nm=nmode[s]); self.net.series(cur, nn, np.zeros(len(w), complex))
                else:
                    big = 0 if R[prev] >= R[s] else 1
                    nb, ns_ = (nmode[prev], nmode[s]) if big == 0 else (nmode[s], nmode[prev])
                    Rb, Rs_ = (R[prev], R[s]) if big == 0 else (R[s], R[prev])
                    nn = self.net.node(nm=nmode[s])
                    one = np.ones(len(w), complex)
                    self.net.edge(cur, nn, one, 0 * one, 0 * one, one, M=("proj", MMod.proj(Rb, Rs_, nb, ns_), big))
                cur = nn
            if k in pre:
                cur = self._attach(pre[k], cur, 0.0)
            x = g[s] * lp
            ch, sh = np.cosh(x), np.sinh(x)
            Bp, Cp = Z0[s] * sh, sh / Z0[s]
            W = None if wf is None else (wf[s] * Cp, wf[s] * (ch - 1.0))
            nn = self.net.node(nm=nmode[s])
            if nmode[s] > 1:
                gam, Ych = gh[s]
                gL = np.c_[x, gam * lp]; Yc = np.c_[1.0 / Z0[s], Ych]
                self.net.edge(cur, nn, ch, Bp, Cp, ch, W, M=("line", gL, Yc))
            else:
                self.net.edge(cur, nn, ch, Bp, Cp, ch, W)
            cur = self._attach(after.get(k, []), nn, 0.0)
            prev = s
        self._end(p, cur, A[-1], 0.0, 0.0)

    def _pipe_engine(self, p, n0, A, L, Rh, kz, ky, yw, kids, parent_K):
        """VocalTractLab's network: node per section (C + walls + heat loss), half-section L and R to each side; the
        bun loss of a current is (K_from + K_to) / 2 sqrt(s); a section feeding two branches shares its half."""
        w = self.w; S = len(A)
        Lh = RHO * 0.5 * L / A
        Kb = kz * L                               # the engine's K (rho len / A sqrt(q_eff) lining)
        Cn = A * L / (RHO * C * C)
        surf = 2 * np.sqrt(np.pi * A) * L
        # where each child joins: in the engine a side branch leaves a section after its outflow half, i.e. at the
        # section's end; a child at x joins the section whose end is nearest
        ends = np.cumsum(L)
        at = {}
        for xk, ch in kids:
            at.setdefault(int(np.argmin(np.abs(ends - xk))), []).append(ch)
        nodes = []
        for s in range(S):
            Y = 1j * w * Cn[s] + ky[s] * L[s] * self.sjw
            Ywl = yw[s] * L[s]                    # = 1/(jw M/S + B/S + K/(jw S)) with S = circ len
            nodes.append(self.net.node(Y + Ywl, Ywl if p.radiating_walls else 0.0))
        # into the first section, from where the pipe joins
        self.net.series(n0, nodes[0], 1j * w * Lh[0] + Rh[0] + 0.5 * (parent_K + Kb[0]) * self.sjw)
        for s in range(S):
            common = 1j * w * Lh[s] + Rh[s]
            if s in at:                           # a junction after this section's half
                J = self.net.node()
                self.net.series(nodes[s], J, common * np.ones(len(w)))
                src, pre = self._attach(at[s], J, Kb[s]), 0.0
            else:
                src, pre = nodes[s], common
            if s + 1 < S:
                self.net.series(src, nodes[s + 1], pre + 1j * w * Lh[s + 1] + Rh[s + 1]
                                + 0.5 * (Kb[s] + Kb[s + 1]) * self.sjw)
            else:
                self._end(p, src, A[s], pre, 0.0)

    def _end(self, p, n, area, Zpre, _):
        w = self.w
        if p.end == "closed":
            return
        if p.end == "open":                       # ideal open end, p = 0 (textbook tests)
            x = self.net.node(np.full(len(w), 1e12 + 0j))
            self.net.series(n, x, Zpre * np.ones(len(w)) if not np.isscalar(Zpre) or Zpre != 0 else np.zeros(len(w), complex))
            self.net.exits[p.name or f"exit{len(self.net.exits)}"] = x
            return
        if p.end in ("matched", "load"):
            Zl = RHO * C / area if p.end == "matched" else p.load
            if np.isscalar(Zpre) and Zpre == 0.0:
                self.net.add_shunt(n, 1.0 / Zl * np.ones(len(w)))
            else:
                x = self.net.node(); self.net.series(n, x, Zpre); self.net.add_shunt(x, 1.0 / Zl * np.ones(len(w)))
            return
        # radiate
        kind = self.head.get("kind", "baffle")
        if kind == "sphere":
            Zl = sphere_cap_load(area, self.head["a"], w)
        elif kind == "baffle_exact":
            Zl = baffled_piston_exact(area, w)
        else:
            Zl = piston_load(area, w)
        Zd = RHO * C / area * p.damping
        # the exit: a node whose shunt is (series part + load); the flow into it is the flow that leaves him
        x = self.net.node(1.0 / (Zl + Zd + Zpre))
        self.net.series(n, x, np.zeros(len(w), complex))
        self.net.exits[p.name or f"exit{len(self.net.exits)}"] = x

    def _attach(self, chs, n, parent_K):
        """Attach children at node n; a Source among them is put in series after n. Returns the node the pipe
        continues from."""
        for ch in chs:
            if not isinstance(ch, Source):
                self._child(ch, n, parent_K)
        for ch in chs:
            if isinstance(ch, Source):
                nm = self.net.nm[n]                # inside the wide tube: its modes pass the source
                m = self.net.node(nm=nm)
                self.net.sources[ch.name] = self.net.series(n, m, np.zeros(len(self.w), complex), thru=nm > 1)
                n = m
        return n

    def _child(self, ch, n, parent_K):
        if isinstance(ch, Pipe):
            self.pipe(ch, n, parent_K)
        else:
            self.side(ch, n, parent_K)

    def side(self, s: Side, n, parent_K=0.0):
        w = self.w
        L = RHO * s.neck_L / s.neck_A
        R = 8.0 * MU * np.pi * s.neck_L / s.neck_A ** 2 * s.loss
        Cc = s.V / (RHO * C * C)
        surf = 4 * np.pi * (3 * s.V / (4 * np.pi)) ** (2 / 3) * s.surface
        M, B, K = s.wall
        if self.loss.stiffen_narrow in (True, "all", "sides"):
            K = K / min(max(s.neck_A, 0.01), 1.0)
        Zw = 1j * w * M / surf + B / surf + K / (1j * w * surf)
        cav = self.net.node(1j * w * Cc + 1.0 / Zw)
        self.net.series(n, cav, 1j * w * L + R + 0.5 * parent_K * self.sjw)
        for _, k in s.kids:
            self.side(k, cav, 0.0)


# ---------------------------------------------------------------------------------------------------------------
# the airway tree
# ---------------------------------------------------------------------------------------------------------------
# Weibel (1963) model A: generation -> (diameter cm, length cm), human
WEIBEL = [(1.8, 12.0), (1.22, 4.76), (0.83, 1.90), (0.56, 0.76), (0.45, 1.27), (0.35, 1.07), (0.28, 0.90),
          (0.23, 0.76), (0.186, 0.64), (0.154, 0.54), (0.130, 0.46), (0.109, 0.39), (0.095, 0.33), (0.082, 0.27),
          (0.074, 0.23), (0.066, 0.20), (0.060, 0.165)]


def airway_tree(length0=6.0, area0=0.33, loss=1.0, dx=0.2, wall=None):
    """Weibel's symmetric tree, scaled so its windpipe is length0 x area0, as its equivalent tube (all branches
    alike: plane waves see exactly this), from the folds down, ending matched in the lungs. Losses: Kirchhoff's
    boundary layer from each generation's own branch radius, x loss."""
    sl = length0 / WEIBEL[0][1]; sa = area0 / (np.pi * WEIBEL[0][0] ** 2 / 4)
    A, L, R = [], [], []
    for z, (d, l) in enumerate(WEIBEL):
        n = max(1, int(round(l * sl / dx)))
        A += [2 ** z * np.pi * d ** 2 / 4 * sa] * n; L += [l * sl / n] * n; R += [d / 2 * np.sqrt(sa)] * n
    return Pipe(np.array(A), np.array(L), wall=wall, loss="kirchhoff", lining=loss, rloss=np.array(R),
                visc=False, end="matched", name="lungs")


# ---------------------------------------------------------------------------------------------------------------
# the glottis
# ---------------------------------------------------------------------------------------------------------------
def glottal_impedance(w, area, flow, depth=0.3, length=1.0):
    """The open glottis, linearized about its mean opening (area cm2) and flow (cm3/s): the kinetic loss's slope
    rho U / A^2, a slit's friction 12 mu d l^2 / A^3, and the air's inertance rho d / A."""
    return RHO * flow / area ** 2 + 12 * MU * depth * length ** 2 / area ** 3 + 1j * w * RHO * depth / area


# ---------------------------------------------------------------------------------------------------------------
# one mouth saying one sound
# ---------------------------------------------------------------------------------------------------------------
class Tract:
    """His tube (folds to lips) with everything joined to it, and the windpipe below the folds.

    tube: Pipe from the folds to the lips (end="radiate"); its kids hold the nose (a Pipe) and side spaces.
    sub: Pipe below the folds (the airway tree), or None (an ideal flow source: nothing below matters).
    Zg: the glottis's impedance (F,) or None (ideal flow source).
    head: dict(kind="baffle" | "baffle_exact" | "sphere", a=cm, theta=deg (the microphone), offsets={exit: deg}).
    walls_heard: the yielding walls' motion is part of the sound (the engine's [bun] wall radiation)."""

    def __init__(self, tube: Pipe, f, sub: Pipe | None = None, Zg=None, mode="exact", losses=None, head=None,
                 discrete=None):
        self.f = np.asarray(f, float); self.w = 2 * np.pi * np.maximum(self.f, 1e-3)
        if discrete is not None:
            # the engine's time stepping: every L, C (and loss term) stepped by the theta method at fs, so the network
            # answers at f as the continuous one does at s = (1 - z^-1) / (T (theta + (1 - theta) z^-1)), z = e^{jwT};
            # carried as a complex "w" with jw = s
            fs, theta = discrete
            T = 1.0 / fs; zi = np.exp(-1j * self.w * T)
            self.w = -1j * (1 - zi) / (T * (theta + (1 - theta) * zi))
        self.tube, self.sub, self.Zg, self.mode = tube, sub, Zg, mode
        self.losses = losses or Losses(); self.head = head or dict(kind="baffle")

    def build(self):
        b = Builder(self.w, self.mode, self.losses, self.head)
        net = b.net
        gs = net.node(tag="below"); ga = net.node(tag="above")
        Zg = self.Zg if self.Zg is not None else np.full(len(self.w), 1e30 + 0j)
        self.glottis = net.series(gs, ga, Zg)
        b.pipe(self.tube, ga)
        if self.sub is not None:
            b.pipe(self.sub, gs)
        self.net = net; self.builder = b
        return self

    def _heard(self, flows, wall):
        """Sum the openings' flows (and the walls') as heard at the microphone: jw x flow x the head's factor."""
        h = self.head; kind = h.get("kind", "baffle"); w = self.w
        tot = np.zeros(len(w), complex)
        for name, U in flows.items():
            D = 1.0
            if kind == "sphere":
                th = h.get("theta", 0.0) + h.get("offsets", {}).get(name, 0.0)
                D = sphere_far(self._exit_area(name), h["a"], w, th)
            tot = tot + D * U
        if wall is not None:
            D = 1.0
            if kind == "sphere":
                D = sphere_far(0.01, h["a"], w, h.get("theta", 0.0) + h.get("offsets", {}).get("walls", 0.0))
            tot = tot + D * wall
        return 1j * w * tot

    def _exit_area(self, name):
        def find(p):
            if isinstance(p, Pipe):
                if p.name == name:
                    return float(np.asarray(p.A)[-1])
                for _, k in p.kids:
                    r = find(k)
                    if r is not None:
                        return r
            return None
        return find(self.tube) or 0.1

    def noise(self, name="hiss", corner=None):
        """The sound at the microphone per unit strength of the series source `name` (times the hiss spectrum if a
        corner is given). The folds are as built (Zg; None = closed to the source's flow)."""
        U, (_, f1, w1), (_, f2, w2) = self.net.gap_solve(self.net.sources[name], np.ones(len(self.w), complex))
        flows = {k: f1.get(k, 0.0) + f2.get(k, 0.0) for k in set(f1) | set(f2)}
        H = self._heard(flows, w1 + w2)
        if corner is not None:
            H = H * hiss_spectrum(self.f, corner)
        return dict(H=H, U=U, flows=flows)

    def voiced(self):
        """The folds' source flow U_s in (Norton: U_s with Zg across it): the flow through the glottis U_g, and the
        sound H at the microphone, both per unit U_s; and H_tube, the sound per unit U_g (the tube alone)."""
        net = self.net
        n1, n2 = net.e_n[self.glottis]
        Y_above, s_above = net.admittance(n2, self.glottis)
        if self.sub is not None:
            Y_below, _ = net.admittance(n1, self.glottis)
            Zb = 1.0 / Y_below
        else:
            Zb = 0.0
        Za = 1.0 / Y_above
        if self.Zg is None:
            Ug = np.ones(len(self.w), complex)
        else:
            Ug = self.Zg / (self.Zg + Za + Zb)
        P, flows, wall = net.propagate(s_above, np.ones(len(self.w), complex))
        Ht = self._heard(flows, wall)
        return dict(H=Ht * Ug, H_tube=Ht, Ug=Ug, Z_above=Za, Z_below=Zb, flows=flows, wall=wall)
