"""The engine with the missing parts (docs/ONE_MOUTH_BUILD.md; Da Boss 12-28, "Build the missing parts").

B1. The folds move in time. The rest gap is a path: the whole fold's (dxu, cm, added to every point's rest position)
    and its back end's (dxp: strip j moves dxp x its place along the fold, y_j / L, 0 at the front where the folds are
    fixed to the thyroid, 1 at the back where the arytenoids pull them apart). The stiffness (sfac) and the lungs'
    push are paths as before.

B3. The tube cut at its narrowings (hiss, closures and releases). Sondhi & Schroeter's hybrid (the engine's method:
    the folds in time, the tube solved exactly by the calculator, the two meeting through reflection kernels),
    extended as they extended it for fricatives:
    - the tube is cut at each narrowing (a Cut); the sections a cut spans are taken out of the tube and lumped into an
      orifice: its air's mass rho l / A(t), its friction 8 pi mu l / A(t)^2 (the engine's), and the jet's lost push
      (rho / 2) U |U| (1 / A^2 - 1 / A_in^2) (the engine's: Bernoulli into the narrowing, its push lost past it). Its
      width A(t) is set at every sample, so it can close (no flow) and open (the release); its air's compliance is put
      half on each side, at the key shape's width;
    - each piece of tube between two cuts is solved exactly by the calculator as a two-port: its four scattering
      kernels (time, the kernels' window and cut as the one-port's) and what each end sends to the microphone
      (frequency); waves are p = a + b with reference rho c / (the neighbouring section's area);
    - each orifice is solved in time like the glottis (the instantaneous reflections folded into its two sides'
      impedances; the pieces' transmissions take at least one step, so the cuts and the glottis are solved one by one
      in each step);
    - a noise source sits at a cut (in series, Stevens' dipole just past the narrowing, as the engine's): strength
      gain x |v|^3 x sqrt(A) (Stevens; v = U / A of the jet that drives it, its flow low-passed at 500 Hz as the
      engine's), its rise limited (3 ms on its square root, as the engine's), tapered for widths over 0.5 cm^2 and
      under 0.15 cm^2 (x his size^2), outgoing flow only. A cut with no orifice (span 0) can carry the noise of
      another cut's jet (an obstacle downstream: the teeth);
    - the breath noise (aspiration) is a source in the tube 1.5 cm x size above the folds (as before), now inside
      the tube's own piece, so it passes through the cuts (and feeds back on the folds, slightly).
    No cuts and no paths: the same numbers as step8_moving_render, bit for bit (build_checks.py b1_identity).
"""
from __future__ import annotations

import copy
import os
import sys
from dataclasses import dataclass
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.identify import game_tube_defaults  # noqa: E402
game_tube_defaults()       # the game's tube: smooth and wide (Da Boss 12-30); STEP8_GRAIN / STEP8_WIDE_MODES override
from prince_voice.onemouth.folds import solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402

RHO, C, MU = 1.14e-3, 3.5e4, 1.86e-4
OPEN = 1e30                      # a cut while the pieces are solved: no flow through it
A_CLOSE = 1e-4                   # a narrowing shut below this (cm2 at the template's size: VTL's MIN_AREA, x size^2)


@dataclass
class Cut:
    """A cut in the tube before template section `at`; `span` sections from there lumped into an orifice (0: no
    orifice, the tube only cut: a place for a noise source). noise: None or (gain, corner_hz, driven_by) with
    driven_by the index of the cut whose jet drives it (-1: its own)."""
    at: int
    span: int = 1
    noise: tuple | None = None


# ---------------------------------------------------------------------------------------------------------------
# the pieces of tube, from the calculator
# ---------------------------------------------------------------------------------------------------------------
def _base_tract(model, th, shape, f):
    from prince_voice.onemouth import identify as I
    fr_, fn_ = model.T[shape]
    T = I.build_tract(model.SC, fr_, fn_, f, th, shape, I.engine_grain(), "exact", sub="tree")
    T.sec_L = np.asarray(fr_["lengths"], float)        # the template's sections, where cuts are placed
    return T


def _split_at(tube, xs):
    """tube's slices split (in place) at the places xs (cm from the joining end), so a slice edge falls on each: a
    slice cut in two keeps its width, walls and losses (its two parts make the same sound as the whole). Returns the
    slice index at each x (the first slice from there)."""
    L = np.asarray(tube.L, float); N = len(L)
    X = np.r_[0.0, np.cumsum(L)]
    cuts = sorted({float(x) for x in xs})
    per = {}                                                       # slice -> the places inside it
    for x in cuts:
        k = int(np.clip(np.searchsorted(X, x, side="right") - 1, 0, N - 1))
        d = min(abs(x - X[k]), abs(X[k + 1] - x))
        if d > 1e-9 * max(1.0, X[-1]):
            per.setdefault(k, []).append(x)
    if per:
        rep = np.ones(N, int); newL = []
        for k in range(N):
            pts = [X[k]] + per.get(k, []) + [X[k + 1]]
            rep[k] = len(pts) - 1
            newL += list(np.diff(pts))
        idx = np.repeat(np.arange(N), rep)
        tube.A = np.asarray(tube.A, float)[idx]
        tube.L = np.asarray(newL, float)
        if tube.wall is not None:
            tube.wall = tuple(np.broadcast_to(np.asarray(v, float), (N,))[idx] if np.ndim(v) else v for v in tube.wall)
        if getattr(tube, "rloss", None) is not None and np.ndim(tube.rloss):
            tube.rloss = np.asarray(tube.rloss)[idx]
    X = np.r_[0.0, np.cumsum(tube.L)]
    return {x: int(np.argmin(np.abs(X - x))) for x in cuts}


def _cut_tube(T, cuts, asp_x):
    """A copy of T's tube with each cut's span lumped out (its slices left as slivers 1e-7 cm long) and a
    zero-length series edge (a calculator Source) at each cut, and the breath noise's source at asp_x. A span that
    reaches the lips gives its slivers the cut's open width (the opening the sound leaves by). Returns the tube and,
    per cut, the orifice's length, the span's areas and lengths, the areas before and after.
    Cuts are placed by the template's 40 sections. On the 40-step tube a section is a slice; on a finer tube (the
    smooth tube, STEP8_GRAIN; Da Boss 12-30) the slices are split where the cut's sections begin and end (T.sec_L,
    the template's section lengths, set by _base_tract), so the span is the same stretch of tube, and its slices
    carry the finer widths."""
    from prince_voice.onemouth import calc as K
    tube = copy.deepcopy(T.tube)
    if not cuts and asp_x is None:
        return tube, []
    N0 = len(tube.A)
    if N0 == 40:
        lim = [(c.at, c.at + c.span) for c in cuts]
    else:
        sec = getattr(T, "sec_L", None)
        if sec is None or len(sec) != 40:
            raise ValueError("cuts on a finer tube need the template's 40 section lengths (T.sec_L)")
        Xs = np.r_[0.0, np.cumsum(sec)]
        Xs = Xs * (float(np.sum(tube.L)) / Xs[-1])                   # the sections as built (scale, length)
        Xs[-1] = float(np.sum(tube.L))
        kids0 = list(tube.kids)
        where = _split_at(tube, [Xs[c.at] for c in cuts] + [Xs[c.at + c.span] for c in cuts])
        tube.kids = kids0                                            # places along the tube: unchanged by a split
        lim = [(where[float(Xs[c.at])], where[float(Xs[c.at + c.span])]) for c in cuts]
    A = np.asarray(tube.A, float).copy(); L0 = np.asarray(tube.L, float).copy(); L = L0.copy()
    N = len(A)
    info = []
    for ci, c in enumerate(cuts):
        a, b = lim[ci]
        wall = None
        if tube.wall is not None:
            wall = np.stack([np.broadcast_to(np.asarray(v, float), (N,))[a:b] for v in tube.wall], 1)
        info.append(dict(l=float(L0[a:b].sum()), A=A[a:b].copy(), Ls=L0[a:b].copy(), A_in=float(A[a - 1]), wall=wall,
                         A_out=float(A[b]) if b < N else float(getattr(c, "open_area", None) or A[a - 1]),
                         at=a, span=b - a))
        L[a:b] = 1e-7
        if b == N and c.span:
            A[a:b] = info[-1]["A_out"]
    X0 = np.r_[0.0, np.cumsum(L0)]; X1 = np.r_[0.0, np.cumsum(L)]
    moved = (lambda x: x) if not cuts else (lambda x: float(np.interp(x, X0, X1)))
    tube.kids = [(moved(x), k) for x, k in tube.kids]
    tube.L = L; tube.A = A
    for i, c in enumerate(cuts):
        tube.kids.append((float(X1[lim[i][0]]) + (0.5e-7 if c.span else 0.0), K.Source(name=f"J{i}")))
    if asp_x is not None:
        tube.kids.append((moved(asp_x), K.Source(name="asp")))
    return tube, info


PIECES_CHUNK = 512         # the wide tube: frequencies solved at a time (about 2.4 MB each on the smooth tube)


def pieces(model, th, shape, f, cuts, asp_x=None, shunt=False):
    """The tube cut at `cuts` (sorted by place), solved at f: per piece its impedance matrix and what each end sends
    to the microphone per unit flow in (the other end shut); the breath source's open-end pressures and sound.
    Returns dict(Z=[(F,2,2) or (F,1,1)], H=[(F,2) or (F,1)], z0=[(2,) or (1,)], info, asp, T).
    The wide tube (STEP8_WIDE_MODES > 1) keeps every slice's mode matrices at every frequency, so long grids are
    solved PIECES_CHUNK frequencies at a time (each frequency on its own, the head's series sized for the whole grid:
    the same numbers); T is then the first block's tract, for its frequency-free parts only, and Hwall (the walls'
    sound per unit outward flow) is joined from the blocks. The plain tube: one solve, as before."""
    from prince_voice.onemouth import identify as I
    f = np.asarray(f, float)
    if I.wide_modes() == 1 or len(f) <= PIECES_CHUNK:
        return _pieces_once(model, th, shape, f, cuts, asp_x, shunt)
    from prince_voice.onemouth import calc as K
    K.HEAD_W_TOP[0] = 2 * np.pi * float(np.max(f))           # each block's head series sized as for the whole grid
    try:
        parts = [_pieces_once(model, th, shape, f[i:i + PIECES_CHUNK], cuts, asp_x, shunt)
                 for i in range(0, len(f), PIECES_CHUNK)]
    finally:
        K.HEAD_W_TOP[0] = None
    out = dict(Z=[np.concatenate([q["Z"][k] for q in parts]) for k in range(len(parts[0]["Z"]))],
               H=[np.concatenate([q["H"][k] for q in parts]) for k in range(len(parts[0]["H"]))],
               z0=parts[0]["z0"], info=parts[0]["info"], T=parts[0]["T"],
               Hwall=None if parts[0]["Hwall"] is None else np.concatenate([q["Hwall"] for q in parts]))
    if asp_x is not None:
        out["asp"] = dict(ps=np.concatenate([q["asp"]["ps"] for q in parts]),
                          H=np.concatenate([q["asp"]["H"] for q in parts]))
    return out


def _pieces_once(model, th, shape, f, cuts, asp_x=None, shunt=False):
    from prince_voice.onemouth import calc as K
    T0 = _base_tract(model, th, shape, f)
    tube, info = _cut_tube(T0, cuts, asp_x)
    T = K.Tract(tube, f, sub=T0.sub, Zg=None, mode=T0.mode, losses=T0.losses, head=T0.head).build()
    net = T.net; w = T.w; one = np.ones(len(w), complex)
    cut_e = [net.sources[f"J{i}"] for i in range(len(cuts))]
    for i, e in enumerate(cut_e):                # each cut shut while the pieces are solved; the span's air either side
        net.e_K[e] = (one, OPEN * one, 0 * one, one)
        net.e_thru[e] = False                    # (the wide tube: a cut passes no higher mode; its pieces apart)
        if shunt:                                # (old layout: the span's air springiness at the pieces' ends)
            Cc = float(np.sum(info[i]["A"] * info[i]["Ls"])) / (RHO * C * C) if info[i]["span"] else 0.0
            n1, n2 = net.e_n[e]
            net.add_shunt(n1, 0.5j * w * Cc); net.add_shunt(n2, 0.5j * w * Cc)
    ga = net.e_n[T.glottis][1]
    A40 = np.asarray(tube.A, float)
    ports = [(ga, T.glottis, float(max(A40[0], 1e-4)))]
    for i, c in enumerate(sorted(cuts, key=lambda c: c.at)):
        n1, n2 = net.e_n[cut_e[i]]
        ports.append((n1, cut_e[i], float(max(info[i]["A_in"], 1e-4))))        # the piece behind: its far end
        ports.append((n2, cut_e[i], float(max(info[i]["A_out"], 1e-4))))           # the piece in front: its start
    out = dict(Z=[], H=[], z0=[], info=info, T=T,
               Hwall=T._heard({}, np.ones(len(w), complex)) if T.tube.radiating_walls else None)
    npc = len(cuts) + 1
    for k in range(npc):
        pa = ports[0] if k == 0 else ports[2 * k]
        pb = ports[2 * k + 1] if k < npc - 1 else None
        own = [pa] + ([pb] if pb is not None else [])
        Zm = np.zeros((len(w), len(own), len(own)), complex); Hm = np.zeros((len(w), len(own)), complex)
        for i, (n, e, _) in enumerate(own):
            Y, st = net.admittance(n, e)
            P, flows, wall = net.propagate(st, one)
            Hm[:, i] = T._heard(flows, wall)
            for j, (m, _, _) in enumerate(own):
                Zm[:, j, i] = (1.0 / Y) if j == i else P[m]       # as calc.Tract.voiced: Z = 1 / Y
        out["Z"].append(Zm); out["H"].append(Hm); out["z0"].append(np.array([RHO * C / o[2] for o in own]))
    if asp_x is not None:                         # the breath source, every end shut: open-end pressures, its sound
        e = net.sources["asp"]
        U, (P1, f1, w1), (P2, f2, w2) = net.gap_solve(e, one)
        flows = {k_: f1.get(k_, 0.0) + f2.get(k_, 0.0) for k_ in set(f1) | set(f2)}
        Hs = T._heard(flows, w1 + w2)
        own0 = [ports[0]] + ([ports[1]] if npc > 1 else [])
        ps = np.stack([(P1.get(n) if n in P1 else P2.get(n)) for n, _, _ in own0], 1)
        out["asp"] = dict(ps=ps, H=Hs)
    return out


def scattering(Z, H, z0):
    """Impedance matrix -> scattering (waves p = a + b, references z0), and the microphone per incoming wave."""
    n = Z.shape[1]
    Zn = Z / z0[None, None, :]
    I_ = np.eye(n)[None]
    inv = np.linalg.inv(Zn + I_)
    if n == 1:                    # a one-port exactly as hybrid.kernels: (Z - Ze) / (Z + Ze)
        S = ((Z[:, 0, 0] - z0[0]) / (Z[:, 0, 0] + z0[0]))[:, None, None]
    else:
        S = (Zn - I_) @ inv
    g = np.einsum("fi,fij->fj", H / z0[None, :], I_ - S)
    return S, g, inv


def pencil(y, K_max=8, D=50, tol=1e-7):
    """y[i] ~ sum_k c_k lam_k^i (the matrix pencil on y decimated by D; amplitudes by least squares on all of y)."""
    yd = y[::D]; N = len(yd); L = N // 2
    Y = np.lib.stride_tricks.sliding_window_view(yd, L + 1)
    U, sv, Vh = np.linalg.svd(Y, full_matrices=False)
    K = int(max(1, min(K_max, np.sum(sv > tol * sv[0]))))
    V = Vh[:K].conj().T
    lam = np.linalg.eigvals(np.linalg.pinv(V[:-1]) @ V[1:]).astype(complex) ** (1.0 / D)
    lam = np.where(np.abs(lam) >= 1.0, 0.999999 * lam / np.abs(lam), lam)
    i = np.arange(len(y))
    Vm = lam[None, :] ** i[:, None]
    c, *_ = np.linalg.lstsq(Vm, y.astype(complex), rcond=None)
    return lam, c


def tail_modes(X, n, M, K_max=8):
    """The slow tail of a causal kernel from its windowed spectrum X (length n // 2 + 1) past sample M, as decaying
    exponentials (pencil), corrected for the FFT's wrap-around (amplitudes x (1 - lam^n)). Returns lam, c and the
    fit's residual energy share."""
    r = np.fft.irfft(X, n)
    half = r[: n // 2]
    tot = float(np.sum(half ** 2)) or 1.0
    lam, c = pencil(half[M:], K_max)
    tail = (lam[None, :] ** np.arange(n // 2 - M)[:, None] @ c).real
    return lam, c * (1.0 - lam ** n), float(np.sum((half[M:] - tail) ** 2) / tot)


def tail_spectrum(lam, c, M, fs, ng):
    z = np.exp(-2j * np.pi * np.fft.rfftfreq(ng, 1.0 / fs) / fs)
    return np.sum(c[None, :] * z[:, None] ** M / (1.0 - lam[None, :] * z[:, None]), axis=1)


def _ls_solve(Wt, tgt, M, start):
    """The direct part (M samples, zero before `start`) minimizing sum_f Wt |its spectrum - tgt|^2 over
    rfftfreq(4 M): Toeplitz normal equations (Levinson)."""
    from scipy.linalg import solve_toeplitz
    ng = 4 * M
    m = M - start
    col = ng * np.fft.irfft(Wt, ng)[:m]
    col[0] += 1e-9 * ng
    rhs = ng * np.fft.irfft(Wt * tgt, ng)[start:M]
    return np.r_[np.zeros(start), solve_toeplitz(col, rhs)]


def fit_two_port(Sx, Et, z0, fs, M, band=20000.0, w_out=1e-2, cap=0.99, iters=80):
    """A two-port's four kernels (AA, AB, BA, BB: Sx[:, out, in], Et their tails' spectra) fitted together, the
    two-port held passive above `band`: wherever the power-normalized matrix's largest singular value passes cap, all
    four are shrunk together toward cap (reweighted). AB and BA with no instantaneous term. Returns the four direct
    parts and the worst error below 15 kHz."""
    ng = 4 * M
    f = np.fft.rfftfreq(ng, 1.0 / fs)
    inb = f < band
    W = np.where(inb, 1.0, w_out)
    idx = [(0, 0), (0, 1), (1, 0), (1, 1)]
    tg = [Sx[:, i, j] - Et[k] for k, (i, j) in enumerate(idx)]
    extra = np.zeros(len(f))
    D = np.sqrt(np.asarray(z0, float))
    for _ in range(iters):
        ds = [_ls_solve(W + extra, tg[k], M, 0 if i == j else 1) for k, (i, j) in enumerate(idx)]
        X = np.stack([np.fft.rfft(d, ng) + Et[k] for k, d in enumerate(ds)], 1).reshape(len(f), 2, 2)
        Sn = X * (1.0 / D)[None, :, None] * D[None, None, :]
        sig = np.linalg.svd(Sn, compute_uv=False)[:, 0]
        over = (sig > cap) & ~inb
        if not over.any():
            break
        extra = np.where(over, extra + 1.0, extra)
        sc = np.where(over, cap / sig, 1.0)
        tg = [np.where(over, X[:, i, j] * sc - Et[k], tg[k]) for k, (i, j) in enumerate(idx)]
    err = max(float(np.abs(X[:, i, j] - Sx[:, i, j])[f < 15000.0].max()) for i, j in idx)
    return [np.ascontiguousarray(d) for d in ds], err


def ls_kernel(Sx, Et, fs, M, band=20000.0, w_out=1e-2, cap=None, start=0, iters=60):
    """The direct part (M samples, zero before `start`) of a causal kernel whose spectrum, with its tail's Et, best
    matches the exact response Sx on rfftfreq(4 M) (weight 1 below `band`, w_out above, up to fs / 2). With cap, the
    spectrum's size is held <= cap above `band` (reweighted least squares: a reflection stays passive, so the loop
    stays stable). The normal equations are Toeplitz (Levinson). Returns the direct part and its spectrum's worst
    error below 15 kHz."""
    from scipy.linalg import solve_toeplitz
    ng = 4 * M
    f = np.fft.rfftfreq(ng, 1.0 / fs)
    inb = f < band
    W = np.where(inb, 1.0, w_out)
    tgt = Sx - Et
    extra = np.zeros(len(f))
    m = M - start
    for _ in range(iters):
        Wt = W + extra
        col = ng * np.fft.irfft(Wt, ng)[:m]
        col[0] += 1e-9 * ng
        rhs = ng * np.fft.irfft(Wt * tgt, ng)[start:M]
        d = np.r_[np.zeros(start), solve_toeplitz(col, rhs)]
        if cap is None:
            break
        Xf = np.fft.rfft(d, ng) + Et
        mag = np.abs(Xf)
        over = (mag > cap) & ~inb
        if not over.any():
            break
        extra = np.where(over, extra + 1.0, extra)
        tgt = np.where(over, Xf * cap / mag - Et, tgt)
    Xf = np.fft.rfft(d, ng) + Et
    return np.ascontiguousarray(d), float(np.abs(Xf - Sx)[f < 15000.0].max())


class SplitTube:
    """A sound's tube at one shape, cut at `cuts`: the time kernels at fs (KER (npieces, 4, L): AA, AB, BA, BB, i.e.
    out at A from A, out at A from B, out at B from A, out at B from B), the references z0, the breath source's
    kernels (2, L) and every end's sound at the microphone on the grid fg."""

    def __init__(self, model, th, shape, cuts, fs, asp=True, fg=None, ls=None):
        """ls: the kernels fitted by least squares to the exact responses (with exponential tails); default for a
        cut tube. Off (the uncut default): the old window and causal cut, bit for bit."""
        import step8_folds as S
        from prince_voice.onemouth import hybrid as Hh
        self.cuts = sorted(cuts, key=lambda c: c.at)
        self.ls = bool(self.cuts) if ls is None else bool(ls)
        if self.cuts and not self.ls:
            raise ValueError("a cut tube's kernels are fitted by least squares")
        s = float(np.exp(th.shared["scale"]))
        # the uncut tube: the old window (bit for bit); a cut tube: a window 8 x as long (its pieces' slow modes, the
        # walls' compliance charging through the cut's reference) and its kernels' tails as exponentials past M
        self.M = int(round(2048 * fs / 176400.0))
        n = int(2 ** round(np.log2(fs * (1 << (15 if not self.ls else 18)) / 176400.0)))
        fall = np.fft.rfftfreq(n, 1.0 / fs)
        win = Hh._window(fall, S.CUT[0], S.CUT[1]); use = win > 0
        asp_x = 1.5 * s if asp else None
        P = pieces(model, th, shape, fall[use], self.cuts, asp_x)
        self.info = P["info"]

        def full(x):
            y = np.zeros(len(fall), complex); y[use] = x * win[use]; return y
        kers, tails, self.z0, self.fit_resid, self.fit_err = [], [], [], 0.0, 0.0
        if self.ls:                                # the exact responses up to fs / 2, on the fit's grid
            ngf = 4 * self.M
            fgf = np.fft.rfftfreq(ngf, 1.0 / fs)
            Pf = pieces(model, th, shape, np.maximum(fgf, 1e-3), self.cuts, asp_x)
        for p_, (Z, H, z0) in enumerate(zip(P["Z"], P["H"], P["z0"])):
            S_, _, inv = scattering(Z, H, z0)
            idx = [(0, 0)] + ([(0, 1), (1, 0), (1, 1)] if S_.shape[1] == 2 else [])
            if not self.ls:
                kers.append([Hh._causal(full(S_[:, i, j]), n) for i, j in idx]); tails.append(None)
            else:
                Sf_, _, _ = scattering(Pf["Z"][p_], Pf["H"][p_], Pf["z0"][p_])
                ts, Ets = [], []
                for i, j in idx:
                    lam, c, res = tail_modes(full(S_[:, i, j]), n, self.M)
                    ts.append((lam, c)); Ets.append(tail_spectrum(lam, c, self.M, fs, ngf))
                    self.fit_resid = max(self.fit_resid, res)
                if len(idx) == 1:
                    d_, err = ls_kernel(Sf_[:, 0, 0], Ets[0], fs, self.M, cap=0.99)
                    ks = [d_]
                else:
                    ks, err = fit_two_port(Sf_, Ets, z0, fs, self.M)
                self.fit_err = max(self.fit_err, err)
                kers.append(ks); tails.append(ts)
            self.z0.append(z0)
        Lk = max(len(x) for k in kers for x in k)
        self.KER = np.zeros((len(kers), 4, Lk))
        self.TL = np.zeros((len(kers), 4, 8), complex); self.TC = np.zeros((len(kers), 4, 8), complex)
        for i, k in enumerate(kers):
            for j, x in enumerate(k):
                self.KER[i, j, :len(x)] = x
                if tails[i] is not None:
                    lam, c = tails[i][j]
                    self.TL[i, j, :len(lam)] = lam; self.TC[i, j, :len(c)] = c
        self.lead = np.array([[k[1][0], k[2][0]] if len(k) == 4 else [0.0, 0.0] for k in kers])   # dropped: ~0
        self.KER[:, 1, 0] = 0.0; self.KER[:, 2, 0] = 0.0        # (a cut tube's are fitted with none)
        if asp:
            Z0, H0, z00 = P["Z"][0], P["H"][0], P["z0"][0]
            S_, _, inv = scattering(Z0, H0, z00)
            Q = np.einsum("fij,fj->fi", inv, P["asp"]["ps"])
            # b = S a + Q s, Q = (Zn + I)^-1 ps (ps the open-end pressures per unit source)
            self.QL = np.zeros((2, 8), complex); self.QC = np.zeros((2, 8), complex)
            if not self.ls:
                qs = [Hh._causal(full(Q[:, i]), n) for i in range(Q.shape[1])]
            else:
                _, _, invf = scattering(Pf["Z"][0], Pf["H"][0], Pf["z0"][0])
                Qf = np.einsum("fij,fj->fi", invf, Pf["asp"]["ps"])
                qs = []
                for i in range(Q.shape[1]):
                    lam, c, res = tail_modes(full(Q[:, i]), n, self.M)
                    d_, err = ls_kernel(Qf[:, i], tail_spectrum(lam, c, self.M, fs, ngf), fs, self.M)
                    qs.append(d_); self.QL[i, :len(lam)] = lam; self.QC[i, :len(c)] = c
            Lq = max(len(x) for x in qs)
            self.QK = np.zeros((2, Lq))
            for i, x in enumerate(qs):
                self.QK[i, :len(x)] = x
        else:
            self.QK = np.zeros((2, 2)); self.QL = np.zeros((2, 8), complex); self.QC = np.zeros((2, 8), complex)
        # the microphone, on the output grid
        self.fg = np.linspace(20.0, 24000.0, 3000) if fg is None else fg
        Pg = pieces(model, th, shape, self.fg, self.cuts, asp_x)
        self.H = [h for h in Pg["H"]]                  # the sound per unit flow into each end (the others shut)
        self.Hwall = Pg["Hwall"]                        # the walls' sound per unit outward flow (the mouth's walls heard)
        self.Hs = Pg["asp"]["H"] if asp else np.zeros(len(self.fg), complex)
        self.g = []
        for Z, H, z0 in zip(Pg["Z"], Pg["H"], Pg["z0"]):
            S_, g, _ = scattering(Z, H, z0)
            self.g.append(g)
        if asp:
            Z0, H0, z00 = Pg["Z"][0], Pg["H"][0], Pg["z0"][0]
            S_, g0, inv = scattering(Z0, H0, z00)
            Q = np.einsum("fij,fj->fi", inv, Pg["asp"]["ps"])
            self.g_asp = Pg["asp"]["H"] - np.einsum("fi,fi->f", H0 / z00[None, :], Q)
        else:
            self.g_asp = np.zeros(len(self.fg), complex)
        self.Ze = float(self.z0[0][0])
        self.scale2 = s * s
        T0 = P["T"]
        self.losses = dict(loss=T0.tube.loss, q=T0.losses.q, ref_area=T0.losses.ref_area, lining=float(T0.tube.lining))
        if getattr(T0.losses, "stiffen_narrow", False) or T0.losses.slit != 0.01:
            raise NotImplementedError("the narrowing's ladder assumes stiffen_narrow off and the 0.01 cm slit rule")


# ---------------------------------------------------------------------------------------------------------------
# the time loop
# ---------------------------------------------------------------------------------------------------------------
@njit(cache=True)
def _blend_conv(KER, TC, TS, ka, wa, p, kind, hist, n, tails):
    """The wave a piece sends out (history part: lags >= 1) through kernel `kind`, at key ka blended with ka + 1 by
    wa; the tail past the direct part from the exponentials' states. Returns it and the instantaneous term."""
    a = ka; b = wa
    h = _conv_at(KER[a, p, kind], hist, n)
    if tails:
        t = 0.0
        for k in range(TS.shape[3]):
            t += (TC[a, p, kind, k] * TS[a, p, kind, k]).real
        h += t
    if b < 1e-12:
        return h, KER[a, p, kind, 0]
    h1 = _conv_at(KER[a + 1, p, kind], hist, n)
    if tails:
        t = 0.0
        for k in range(TS.shape[3]):
            t += (TC[a + 1, p, kind, k] * TS[a + 1, p, kind, k]).real
        h1 += t
    return (1.0 - b) * h + b * h1, (1.0 - b) * KER[a, p, kind, 0] + b * KER[a + 1, p, kind, 0]


@njit(cache=True)
def _step_tails(TL, TS, hist, kinds, p, n, M):
    """Each key's exponential states for piece p's kernels `kinds`, fed by hist[n - M]."""
    x = hist[n - M] if n >= M else 0.0
    for a in range(TS.shape[0]):
        for kind in kinds:
            for k in range(TS.shape[3]):
                TS[a, p, kind, k] = x + TL[a, p, kind, k] * TS[a, p, kind, k]


@njit(cache=True)
def _thomas(D, K, R, lo, hi, out, cp, dp):
    """Rows lo..hi of  -K[j-1] x[j-1] + D[j] x[j] - K[j] x[j+1] = R[j]  (x outside lo..hi taken as 0)."""
    for j in range(lo, hi + 1):
        a = -K[j - 1] if j > lo else 0.0
        c = -K[j] if j < hi else 0.0
        den = D[j] - (a * cp[j - 1] if j > lo else 0.0)
        cp[j] = c / den
        dp[j] = (R[j] - (a * dp[j - 1] if j > lo else 0.0)) / den
    for j in range(hi, lo - 1, -1):
        out[j] = dp[j] - (cp[j] * out[j + 1] if j < hi else 0.0)


@njit(cache=True)
def _quad(a1, a2, D):
    """U with a1 U + a2 U |U| = D (a1 > 0, a2 >= 0)."""
    aD = abs(D)
    if a2 > 0.0:
        U = 2.0 * aD / (a1 + np.sqrt(a1 * a1 + 4.0 * a2 * aD))
    else:
        U = aD / a1
    return U if D >= 0.0 else -U


@njit(cache=True)
def _orifice(S, Asec, lsec, Ain, Aout, ZBp, ZAp, B0, BS, B0p, BSp, pn, dt, a_close, nsub, warp, wall, bl, sq_p,
             sq_c,
             Uh, Vl, Lh, Ws, Ph, Ih, Vh, Wv, Wx, WF, Ys, U, P, D, K, R, al, be, cp, dp, rhsb, Lw, Rs, Kz, kin_on):
    # returns the walls' outward volume flow at the sample's end (heard, as the calculator hears the mouth's walls)
    """One sample of a narrowing's air, in nsub steps: its S sections each an inertance (half each side) around a
    node of air springiness (a ladder of T-sections), with the calculator's own section physics (calc.Builder.
    _slices): the steady friction (Poiseuille, the slit rule below 0.01 cm), the [bun] boundary-layer loss in series
    and in shunt (x sqrt(s), by the engine's sum of first-order terms sq_p, sq_c), the soft walls at each node (mass,
    resistance, stiffness per cm2: wall[i] = M, B, K); the kinetic loss on the way in (Bernoulli into the narrowest
    from the side the flow comes from; none recovered on the way out: the jet); the walls' moving volume. The
    trapezoid rule, in the conserving forms: momentum d(L U)/dt = the pressure drop across each inertance, mass
    d(V (1 + p / rho c^2))/dt = the net inflow at each node. The ends: the pieces' Thevenin forms
    p_back = B0 - ZBp U[0], p_front = BS + ZAp U[S], their sources moving linearly from the last sample's (B0p, BSp)
    over the sub-steps; pn a pressure source at the exit. Below a_close the narrowing is shut. Flows U[0..S] and node
    pressures P[0..S-1] out at the sample's end; the histories moved on."""
    Amin = 1e30
    for i in range(S):
        if Asec[i] < Amin:
            Amin = Asec[i]
    rc2 = RHO * C * C
    NT = sq_p.shape[0]
    if Amin <= a_close:                      # shut: no flow; the air inside between the two sides' pressures
        for j in range(S + 1):
            U[j] = 0.0; Vl[j] = 0.0; Uh[j] = 0.0; Lh[j] = 0.0
            for k in range(NT):
                Ws[j, k] = 0.0
        for i in range(S):
            P[i] = B0 + (BS - B0) * (i + 0.5) / S
            Ph[i] = P[i]; Ih[i] = 0.0; Vh[i] = Asec[i] * lsec[i]
            Wv[i] = 0.0; Wx[i] = 0.0; WF[i] = 0.0
            for k in range(NT):
                Ys[i, k] = P[i]
        return 0.0
    h = dt / nsub
    kq = 2.0 / h if warp <= 0.0 else 2.0 * np.pi * warp / np.tan(np.pi * warp * h)   # trapezoid, pre-warped at warp Hz
    iq = 1.0 / kq
    uwall = 0.0
    # the sample's section constants (the areas move per sample)
    for j in range(S + 1):
        Lw[j] = 0.0; Rs[j] = 0.0; Kz[j] = 0.0
    for i in range(S):
        A = Asec[i]; Af = max(A, 1e-4); li = lsec[i]
        r = np.sqrt(Af / np.pi); a = max(r, 0.01); b = Af / (np.pi * a)
        Rhalf = 2.0 * MU * li * (a * a + b * b) / (np.pi * a ** 3 * b ** 3)
        kz = 0.0
        if bl[0] > 0.0:
            q = bl[1] * (np.sqrt(bl[2] / Af) if bl[2] > 0.0 else 1.0)
            kz = RHO / Af * np.sqrt(q) * bl[3]
        for j in (i, i + 1):
            Lw[j] += RHO * li / (2.0 * A); Rs[j] += Rhalf; Kz[j] += 0.5 * kz * li
    for m in range(nsub):
        uwall = 0.0
        fr = (m + 1.0) / nsub
        B0m = B0p + (B0 - B0p) * fr; BSm = BSp + (BS - BSp) * fr
        for j in range(S + 1):
            D[j] = kq * Lw[j] + Rs[j]
            R[j] = kq * Lh[j] * Uh[j] + Vl[j]
            for k in range(NT):
                pk = sq_p[k] * iq
                ak = (1.0 - pk) / (1.0 + pk); bk = pk / (1.0 + pk)
                Rk = Kz[j] * sq_c[k]
                D[j] += Rk * (1.0 - bk)
                R[j] += Rk * (ak * Ws[j, k] + bk * Uh[j])
        for i in range(S):
            A = Asec[i]; Af = max(A, 1e-4); li = lsec[i]
            V = A * li
            kap = rc2 * iq / V
            hp = (Vh[i] * Ph[i] + rc2 * (iq * Ih[i] - (V - Vh[i]))) / V
            Ytot = 0.0; Jtot = 0.0
            circ = 2.0 * np.sqrt(np.pi * A)
            Sw = circ * li
            M_, B_, K_ = wall[i, 0], wall[i, 1], wall[i, 2]
            if M_ > 0.0:
                den = M_ + iq * B_ + K_ * iq * iq
                aw = iq / den
                bw = (M_ * Wv[i] + iq * (WF[i] - K_ * Wx[i] - K_ * iq * Wv[i])) / den
                Ytot += Sw * aw; Jtot += Sw * bw
            if bl[0] > 0.0:
                q = bl[1] * (np.sqrt(bl[2] / Af) if bl[2] > 0.0 else 1.0)
                ky = Af / rc2 * np.sqrt(q) * bl[3] * li
                for k in range(NT):
                    pk = sq_p[k] * iq
                    ak = (1.0 - pk) / (1.0 + pk); bk = pk / (1.0 + pk)
                    Gk = ky * sq_c[k]
                    Ytot += Gk * (1.0 - bk)
                    Jtot -= Gk * (ak * Ys[i, k] + bk * Ph[i])
            kp = kap / (1.0 + kap * Ytot)
            hp2 = (hp - kap * Jtot) / (1.0 + kap * Ytot)
            K[i] = kp; P[i] = hp2
            D[i] += kp; D[i + 1] += kp
            R[i] -= hp2
            R[i + 1] += hp2
        D[0] += ZBp; R[0] += B0m
        D[S] += ZAp; R[S] += pn - BSm
        a2f = 0.5 * RHO * (1.0 / Amin ** 2 - 1.0 / Ain ** 2) if (Ain > Amin and kin_on) else 0.0
        a2b = 0.5 * RHO * (1.0 / Amin ** 2 - 1.0 / Aout ** 2) if (Aout > Amin and kin_on) else 0.0
        # the flow in from the back as the one unknown: the rest linear in it
        _thomas(D, K, R, 1, S, al, cp, dp)
        for j in range(S + 1):
            rhsb[j] = 0.0
        rhsb[1] = K[0]
        _thomas(D, K, rhsb, 1, S, be, cp, dp)
        a1 = D[0] - K[0] * be[1]
        Df = R[0] + K[0] * al[1]
        if Df >= 0.0:
            U[0] = _quad(a1, a2f, Df)
            for j in range(1, S + 1):
                U[j] = al[j] + be[j] * U[0]
        else:                                 # the flow in from the front as the unknown
            _thomas(D, K, R, 0, S - 1, al, cp, dp)
            for j in range(S + 1):
                rhsb[j] = 0.0
            rhsb[S - 1] = K[S - 1]
            _thomas(D, K, rhsb, 0, S - 1, be, cp, dp)
            a1b = D[S] - K[S - 1] * be[S - 1]
            Db = R[S] + K[S - 1] * al[S - 1]
            U[S] = _quad(a1b, a2b, Db) if Db <= 0.0 else Db / a1b    # (both ways out: the air inside emptying)
            for j in range(S):
                U[j] = al[j] + be[j] * U[S]
        # the histories
        for j in range(S + 1):
            v = kq * (Lw[j] * U[j] - Lh[j] * Uh[j]) - Vl[j]
            Vl[j] = v
            for k in range(NT):
                pk = sq_p[k] * iq
                ak = (1.0 - pk) / (1.0 + pk); bk = pk / (1.0 + pk)
                Ws[j, k] = ak * Ws[j, k] + bk * (U[j] + Uh[j])
            Uh[j] = U[j]; Lh[j] = Lw[j]
        for i in range(S):
            A = Asec[i]; Af = max(A, 1e-4); li = lsec[i]
            pnew = P[i] + K[i] * (U[i] - U[i + 1])
            out = 0.0
            M_, B_, K_ = wall[i, 0], wall[i, 1], wall[i, 2]
            if M_ > 0.0:
                Sw = 2.0 * np.sqrt(np.pi * A) * li
                den = M_ + iq * B_ + K_ * iq * iq
                vw = (iq * pnew + M_ * Wv[i] + iq * (WF[i] - K_ * Wx[i] - K_ * iq * Wv[i])) / den
                xw = Wx[i] + iq * (vw + Wv[i])
                WF[i] = pnew - B_ * vw - K_ * xw
                Wv[i] = vw; Wx[i] = xw
                out += Sw * vw
                uwall += Sw * vw
            if bl[0] > 0.0:
                q = bl[1] * (np.sqrt(bl[2] / Af) if bl[2] > 0.0 else 1.0)
                ky = Af / rc2 * np.sqrt(q) * bl[3] * li
                for k in range(NT):
                    pk = sq_p[k] * iq
                    ak = (1.0 - pk) / (1.0 + pk); bk = pk / (1.0 + pk)
                    wn = ak * Ys[i, k] + bk * (pnew + Ph[i])
                    out += ky * sq_c[k] * (pnew - wn)
                    Ys[i, k] = wn
            Ih[i] = U[i] - U[i + 1] - out
            Ph[i] = pnew; P[i] = pnew; Vh[i] = A * li
    return uwall


@njit(cache=True)
def _run_split(nsamp, dt, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx0, gz, w, kc, inc_lung, rd, Zs, flow, q, qd,
               out_U, turbf, noise, out_A, sfac, dxu, dxp, taper, KER, ZE, Z0A, Z0B, ka, wa,
               nsec, lsec, Asec, Aor, Ain, Aout, ngain, ndrv, enoise, nlo, nhi, AW, UJ, UJ2, UWL, PBF, PN,
               asp_gain, easp, QK, SIG, scale2, tc_rise, a_lp, ufix, TL, TC, QL, QC, M, a_close, kin_on,
               nsub, warp, wall, bl, sq_p, sq_c):
    """step8_moving_render._run_tv with the folds' paths (B1) and the tube cut at narrowings (B3). AW (npieces, 2, n):
    the waves sent into each piece at its two ends; UJ, UJ2 (ncut, n): each narrowing's flow in and out; PBF
    (ncut, 2, n): the pressures either side; UWL its walls' flow; PN its noise source."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    npc = KER.shape[1]; ncut = npc - 1
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0d = rd[0]
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    om = np.sqrt(w2)
    ulp = np.zeros(max(ncut, 1)); amp = np.zeros(max(ncut, 1))
    Smax = lsec.shape[1]
    nc1 = max(ncut, 1)
    NT = sq_p.shape[0]
    Uh = np.zeros((nc1, Smax + 1)); Vl = np.zeros((nc1, Smax + 1)); Lh = np.zeros((nc1, Smax + 1))
    Ws = np.zeros((nc1, Smax + 1, NT)); Ys = np.zeros((nc1, Smax, NT))
    Ph = np.zeros((nc1, Smax)); Ih = np.zeros((nc1, Smax)); Vh = np.zeros((nc1, Smax))
    Wv = np.zeros((nc1, Smax)); Wx = np.zeros((nc1, Smax)); WF = np.zeros((nc1, Smax))
    B0h = np.full(nc1, np.nan); BSh = np.full(nc1, np.nan)
    Rsw = np.zeros(Smax + 1); Kzw = np.zeros(Smax + 1)
    for c in range(ncut):
        for i in range(nsec[c]):
            Vh[c, i] = Asec[c, i, 0] * lsec[c, i]
    Uw = np.zeros(Smax + 1); Pw = np.zeros(Smax); Dw = np.zeros(Smax + 1); Kw = np.zeros(Smax + 1)
    Rw = np.zeros(Smax + 1); alw = np.zeros(Smax + 1); bew = np.zeros(Smax + 1); cpw = np.zeros(Smax + 1)
    dpw = np.zeros(Smax + 1); rbw = np.zeros(Smax + 1); As_ = np.zeros(Smax); Lww = np.zeros(Smax + 1)
    use_paths = False
    for n in range(nsamp):
        if dxp[n] != 0.0:
            use_paths = True
            break
    fu = AW[0, 0]
    tails = M > 0
    TS = np.zeros(TL.shape, np.complex128); QS = np.zeros(QL.shape, np.complex128)
    k02 = np.array([0, 2]); k13 = np.array([1, 3]); k01 = np.array([0, 1])
    for n in range(nsamp):
        a = ka[n]; b = wa[n]
        if tails:
            for p_ in range(npc):
                _step_tails(TL, TS, AW[p_, 0], k02, p_, n, M)
                _step_tails(TL, TS, AW[p_, 1], k13, p_, n, M)
            if asp_gain > 0.0:
                _step_tails(QL, QS, SIG, k01, 0, n, M)
        # ---- the glottis: the wave coming down at it
        if tails:
            hu, r0u = _blend_conv(KER, TC, TS, a, b, 0, 0, fu, n, tails)
            Ze = ZE[a] if b < 1e-12 else (1.0 - b) * ZE[a] + b * ZE[a + 1]
        elif b < 1e-12:
            hu = _conv_at(KER[a, 0, 0], fu, n)
            r0u = KER[a, 0, 0, 0]; Ze = ZE[a]
        else:
            hu = (1.0 - b) * _conv_at(KER[a, 0, 0], fu, n) + b * _conv_at(KER[a + 1, 0, 0], fu, n)
            r0u = (1.0 - b) * KER[a, 0, 0, 0] + b * KER[a + 1, 0, 0, 0]; Ze = (1.0 - b) * ZE[a] + b * ZE[a + 1]
        if npc > 1:
            h2, _ = _blend_conv(KER, TC, TS, a, b, 0, 1, AW[0, 1], n, tails)
            hu += h2
        if asp_gain > 0.0:
            if n > 0:
                Ap = out_A[n - 1]
                if Ap > 1e-9:
                    v = out_U[n - 1] / Ap
                    SIG[n] = asp_gain * abs(v) * v * v * np.sqrt(Ap) * easp[n]
            h2, q0 = _blend_conv(QK, QC, QS, a, b, 0, 0, SIG, n, tails)
            hu += h2 + q0 * SIG[n]
        Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for j in range(ns):
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                if use_paths:
                    G[j, k] = 2.0 * ((gx0[k] + dxu[n] + dxp[n] * taper[j]) + ux)
                else:
                    G[j, k] = 2.0 * ((gx0[k] + dxu[n]) + ux)
                Zz[j, k] = gz[k] + uz
            for k in range(1, K_):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        D = 2.0 * (hdp - hup)
        if ufix.shape[0] == nsamp:              # a check: the glottis an ideal flow source (the tube alone)
            Ut = ufix[n]
            for j in range(ns):
                laws[j, 5] = 0.0
        else:
            Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
        At = 0.0
        for j in range(ns):
            At += laws[j, 5]
        out_A[n] = At
        # ---- the cuts, back to front
        for c in range(ncut):
            hb, rb0 = _blend_conv(KER, TC, TS, a, b, c, 3, AW[c, 1], n, tails)
            h2, _ = _blend_conv(KER, TC, TS, a, b, c, 2, AW[c, 0], n, tails)
            hb += h2
            if c == 0 and asp_gain > 0.0:
                h2, q0 = _blend_conv(QK, QC, QS, a, b, 0, 1, SIG, n, tails)
                hb += h2 + q0 * SIG[n]
            hf, rf0 = _blend_conv(KER, TC, TS, a, b, c + 1, 0, AW[c + 1, 0], n, tails)
            if c + 1 < npc - 1:
                h2, _ = _blend_conv(KER, TC, TS, a, b, c + 1, 1, AW[c + 1, 1], n, tails)
                hf += h2
            ZB = Z0B[c]; ZA = Z0A[c + 1]
            hbp = hb / (1.0 - rb0); ZBp = ZB * (1.0 + rb0) / (1.0 - rb0)
            hfp = hf / (1.0 - rf0); ZAp = ZA * (1.0 + rf0) / (1.0 - rf0)
            # the noise source here, driven by the jet of cut ndrv[c]
            pn = 0.0
            if ngain[c] > 0.0:
                d = ndrv[c]
                Ad = Aor[d, n]
                target = 0.0
                if Ad > 1e-9 and ulp[d] > 0.0:
                    v = ulp[d] / Ad
                    g_ = ngain[c]
                    if Ad >= nhi[c, 0]:
                        g_ *= max(0.0, 1.0 - (Ad - nhi[c, 0]) / (nhi[c, 1] - nhi[c, 0]))
                    if Ad < nlo[c]:
                        g_ *= Ad / nlo[c]
                    target = g_ * v * v * v * np.sqrt(Ad)
                if target > amp[c]:
                    sa = np.sqrt(amp[c]); st_ = np.sqrt(target)
                    sa = (1.0 - tc_rise) * st_ + tc_rise * sa
                    amp[c] = sa * sa
                else:
                    amp[c] = target
                pn = amp[c] * enoise[c, n]
            PN[c, n] = pn
            if nsec[c] == 0:                    # a cut only: the two pieces meet (and the noise source between)
                U0 = (2.0 * (hbp - hfp) + pn) / (ZBp + ZAp)
                US = U0
            else:
                S_ = nsec[c]
                for i in range(S_):
                    As_[i] = Asec[c, i, n]
                B0 = 2.0 * hbp; BS = 2.0 * hfp
                if np.isnan(B0h[c]):
                    B0h[c] = B0; BSh[c] = BS
                UWL[c, n] = _orifice(S_, As_, lsec[c], Ain[c, n], Aout[c, n], ZBp, ZAp, B0, BS, B0h[c], BSh[c], pn, dt,
                         a_close,
                         nsub, warp, wall[c], bl, sq_p, sq_c, Uh[c], Vl[c], Lh[c], Ws[c], Ph[c], Ih[c], Vh[c], Wv[c], Wx[c],
                         WF[c], Ys[c], Uw, Pw, Dw, Kw, Rw, alw, bew, cpw, dpw, rbw, Lww, Rsw, Kzw, kin_on)
                B0h[c] = B0; BSh[c] = BS
                U0 = Uw[0]; US = Uw[S_]
            UJ[c, n] = U0; UJ2[c, n] = US
            PBF[c, 0, n] = 2.0 * hbp - ZBp * U0; PBF[c, 1, n] = 2.0 * hfp + ZAp * US
            ulp[c] = (1.0 - a_lp) * US + a_lp * ulp[c]
            AW[c, 1, n] = (hb - ZB * U0) / (1.0 - rb0)
            AW[c + 1, 0, n] = (hf + ZA * US) / (1.0 - rf0)
        # ---- the folds' tissue
        for j in range(ns):
            strip_pressures(G[j], Zz[j], W[j], Us[j], psub, psup, k_l, k_ex, t_visc, laws[j], prow)
            pt = 0.0
            if turbf > 0.0 and laws[j, 5] > 0.0:
                pt = turbf * 0.5 * RHO * (Us[j] / laws[j, 5]) ** 2 * noise[n, j]
            for k in range(K_):
                pk = prow[k] + (pt if k >= int(laws[j, 2]) - 1 and k <= int(laws[j, 3]) else 0.0)
                if G[j, k] < 0.0:
                    pk += kc * (-0.5 * G[j, k])
                pr[j, k] = pk
        sf = sfac[n]; sq = np.sqrt(sf)
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K_):
                    fi += Fgrid[i, j, k] * pr[j, k]
            acc = fi - 2.0 * zeta * om[i] * sq * qd[i] - w2[i] * sf * q[i]
            qd[i] += dt * acc
            q[i] += dt * qd[i]
    return 0


# ---------------------------------------------------------------------------------------------------------------
# running it
# ---------------------------------------------------------------------------------------------------------------
def exact_areas(model, mtube, shape, cuts, ngrid=257):
    """B4: each narrowing's section areas and the areas either side, exact along the movement: the shape's own
    (mtube.th(s), the curved path if it has one) on a grid of ngrid progress values, then linear in progress between
    them (at the game's 9 keys the blend is linear between shapes 1/8 of the movement apart). Returns a function of
    the progress at each sample: per cut dict(A (span, n), A_in (n), A_out (n))."""
    sg = np.linspace(0.0, 1.0, ngrid)
    cuts = sorted(cuts, key=lambda c: c.at)
    rows = []
    for s in sg:
        T = _base_tract(model, mtube.th(float(s)), shape, np.array([1e3]))
        _, info = _cut_tube(T, cuts, None)
        rows.append(info)

    def at(s_t):
        s_t = np.clip(np.asarray(s_t, float), 0.0, 1.0)
        out = []
        for c in range(len(cuts)):
            A = np.array([r[c]["A"] for r in rows])          # (ngrid, span)
            out.append(dict(A=np.stack([np.interp(s_t, sg, A[:, i]) for i in range(A.shape[1])]) if A.shape[1]
                            else np.zeros((0, len(s_t))),
                            A_in=np.interp(s_t, sg, [r[c]["A_in"] for r in rows]),
                            A_out=np.interp(s_t, sg, [r[c]["A_out"] for r in rows])))
        return out
    return at


# ---------------------------------------------------------------------------------------------------------------
# B2: the folds' shape free
# ---------------------------------------------------------------------------------------------------------------
FOLD_FREE = ("T", "hc", "th_inf", "ratio")     # medial thickness (cm), cover depth (cm), underside slope (deg), Eb/Ec


def fold_shape(T=None, hc=None, th_inf=None, ratio=None, cache=None):
    """The game's folds (r5 'cover08', 64 points along the flow: step8_irregular.load_k64) with their shape's numbers
    free: the medial thickness T, the cover's depth hc, the underside's slope th_inf, the body/cover stiffness ratio
    (Eb = ratio x Ec, the cover's Ec held). None = cover08's own. Each shape's mesh and modes are built once
    (folds3d.build) and kept in out/onemouth/fold_shapes/. All None: the game's own folds, as loaded by the game."""
    import hashlib
    import json as _json
    import step8_irregular as R
    base = R.load_k64()
    if T is None and hc is None and th_inf is None and ratio is None:
        return base
    g = dict(base["g"])
    if T is not None:
        g["T"] = float(T)
    if hc is not None:
        g["hc"] = float(hc)
    if th_inf is not None:
        g["th_inf"] = float(th_inf)
    if ratio is not None:
        g["Eb"] = float(ratio) * float(g["Ec"])
    d = Path(cache) if cache else R.SCR / "fold_shapes"
    d.mkdir(parents=True, exist_ok=True)
    key = hashlib.sha1(_json.dumps(g, sort_keys=True).encode()).hexdigest()[:16]
    fn = d / f"folds_{key}.npz"
    if not fn.exists():
        from prince_voice.onemouth import folds3d as F3
        M = F3.build(g); gg = M.pop("g")
        # each mode's sign fixed (the eigensolver's is arbitrary): its largest medial displacement positive
        PX = np.asarray(M["PhiX"], float)
        flat = PX.reshape(-1, PX.shape[2])
        sg = np.sign(flat[np.argmax(np.abs(flat), axis=0), np.arange(PX.shape[2])])
        M["PhiX"] = PX * sg[None, None, :]; M["PhiZ"] = np.asarray(M["PhiZ"], float) * sg[None, None, :]
        M["Fgrid"] = np.asarray(M["Fgrid"], float) * sg[:, None, None]; M["ftop"] = np.asarray(M["ftop"], float) * sg
        tmp = d / f"folds_{key}.tmp.npz"
        np.savez(tmp, g=_json.dumps(gg), **M)
        tmp.replace(fn)
    z = np.load(fn)
    M = {k: z[k] for k in z.files if k != "g"}
    M["g"] = _json.loads(str(z["g"])); M["w"] = float(M["w"])
    return M


def noise_signal(n, fs, corner, seed, kind="lowpass"):
    """Unit-rms noise: white through the engine's 2nd-order low-pass (Q 1/sqrt 2) at `corner`, or ("band", f, Q) a
    2nd-order band-pass (a jet's broad peak)."""
    from scipy import signal
    e = np.random.default_rng(seed).standard_normal(n + 4000)
    if kind == "lowpass":
        if corner < 0.45 * fs:
            e = signal.sosfilt(signal.butter(2, corner, fs=fs, output="sos"), e)
    else:
        f0, Q = corner
        b, a = signal.iirpeak(min(f0, 0.45 * fs), Q, fs=fs)
        e = signal.lfilter(b, a, e)
    e = e[4000:]
    return np.ascontiguousarray(e / e.std())


def run_split(M, ps_t, tubes, s_t, stiff, n, fs, zeta, dxu, dxp=None, sfac=None, state=None, turb=None,
              orifice_area=None, asp_db=None, seed=1, kern_lung=None, ufix=None, kinetic=True, sub=2, nsub=1,
              warp=9000.0, span_losses=True, areas_at=None):
    """The folds against the cut tube for n samples.
    M: the folds (scaled); ps_t: the lungs' pressure at each sample; tubes: SplitTube at the key shapes (NKEY of them,
    evenly along the movement's progress s_t; one: held); dxu, dxp: the rest gap's paths (arrays or numbers);
    orifice_area: (ncut, n) the orifices' widths at each sample (None: the key shapes' own, blended);
    asp_db: the breath noise's strength (step8_irregular.aspiration's), None: none.
    kinetic: the narrowings' kinetic loss (off: a check against the uncut tube); sub: ladder steps per section;
    nsub: time steps a sample inside a narrowing; warp: the trapezoid pre-warped to be exact at this frequency (Hz);
    span_losses: its walls and boundary-layer loss (off: a check);
    areas_at: B4, each narrowing's widths exact along the movement (exact_areas: the shape's own at every sample's
    progress), instead of blended between the key shapes (None: blended, as before).
    Returns dict(U, A, AW, UJ, PN, SIG, state)."""
    import step8_irregular as I
    import step8_moving_render as MR
    from prince_voice.onemouth import folds as F
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"]) ** 2
    nm = len(w2); ns = M["PhiX"].shape[0]
    q = np.zeros(nm) if state is None else state[0].copy()
    qd = np.zeros(nm) if state is None else state[1].copy()
    kl = kern_lung
    p_t = np.asarray(ps_t, float)[:n]
    if state is None:
        inc = np.convolve(p_t, kl["tl"])[:n]
    else:
        inc = float(np.sum(kl["tl"])) * p_t[0] + np.convolve(p_t - p_t[0], kl["tl"])[:n]
    if turb is None or turb[0] == 0:
        tf_, noise = 0.0, np.zeros((n, ns))
    else:
        tf_, noise = float(turb[0]), I.make_noise(n, ns, fs, turb[1], turb[2])
    nk = len(tubes)
    if nk == 1:
        tubes = [tubes[0], tubes[0]]
    ka, wa = MR.key_weights(s_t, len(tubes))
    npc = tubes[0].KER.shape[0]; ncut = npc - 1
    Lk = max(t.KER.shape[2] for t in tubes)
    KER = np.zeros((len(tubes), npc, 4, Lk))
    for i, t in enumerate(tubes):
        KER[i, :, :, :t.KER.shape[2]] = t.KER
    ZE = np.array([t.Ze for t in tubes])
    TL = np.ascontiguousarray(np.stack([t.TL for t in tubes])); TC = np.ascontiguousarray(np.stack([t.TC for t in tubes]))
    Mt = tubes[0].M if tubes[0].ls else 0
    if Mt:
        for i, t in enumerate(tubes):          # the tails start where each tube's direct part ends
            assert t.KER.shape[2] == Mt
    z0 = tubes[0].z0
    Z0A = np.array([z[0] for z in z0]); Z0B = np.array([z[1] if len(z) > 1 else 0.0 for z in z0])
    cuts = tubes[0].cuts; info = tubes[0].info
    s_sz = None
    nsec = np.array([len(info[c]["Ls"]) * sub for c in range(len(cuts))] + [0], np.int64)[:max(ncut, 1)]
    Smax = max(1, int(nsec.max()))
    lsec = np.zeros((max(ncut, 1), Smax)); Asec = np.ones((max(ncut, 1), Smax, n))
    wall = np.zeros((max(ncut, 1), Smax, 3))
    lo = tubes[0].losses if span_losses else None
    bl = np.array([1.0, lo["q"], lo["ref_area"], lo["lining"]]) if (lo and lo["loss"] == "bun") else np.zeros(4)
    from prince_voice.onemouth import calc as K_
    sq_p, sq_c = K_._fit_sqrt() if K_._SQRT_TERMS[0] is None else K_._SQRT_TERMS[0]
    sq_p = np.ascontiguousarray(sq_p, float); sq_c = np.ascontiguousarray(sq_c, float)
    Aor = np.zeros((max(ncut, 1), n)); Ain = np.ones((max(ncut, 1), n)); Aout = np.ones((max(ncut, 1), n))
    k1 = np.minimum(ka + 1, len(tubes) - 1)
    ex = areas_at(np.asarray(s_t, float)[:n]) if areas_at is not None else None
    for c in range(ncut):
        own = np.array([[t.info[c]["A_in"], t.info[c]["A_out"]] for t in tubes])
        Ain[c] = (1 - wa) * own[ka, 0] + wa * own[k1, 0]; Aout[c] = (1 - wa) * own[ka, 1] + wa * own[k1, 1]
        if ex is not None:
            Ain[c] = ex[c]["A_in"]; Aout[c] = ex[c]["A_out"]
        if not nsec[c]:
            Aor[c] = 1.0
            continue
        lsec[c, :nsec[c]] = np.repeat(info[c]["Ls"] / sub, sub)
        if span_losses and info[c].get("wall") is not None:
            wall[c, :nsec[c]] = np.repeat(info[c]["wall"], sub, axis=0)
        As = np.array([t.info[c]["A"] for t in tubes])                     # (keys, span)
        sec = (1 - wa)[None, :] * As[ka].T + wa[None, :] * As[k1].T           # (span, n)
        if ex is not None:
            sec = ex[c]["A"]
        amin = sec.min(0)
        Aor[c] = amin if orifice_area is None else np.asarray(orifice_area[c], float)[:n]
        Asec[c, :nsec[c]] = np.repeat(Aor[c][None, :] + np.maximum(sec - amin[None, :], 0.0), sub, axis=0)
    ngain = np.zeros(max(ncut, 1)); ndrv = np.zeros(max(ncut, 1), np.int64)
    enoise = np.zeros((max(ncut, 1), n)); nlo = np.full(max(ncut, 1), 0.15); nhi = np.tile([0.5, 1.0], (max(ncut, 1), 1))
    scale2 = getattr(tubes[0], "scale2", 1.0)
    for c, cut in enumerate(cuts):
        if cut.noise is not None:
            g_, corner, drv = cut.noise
            ngain[c] = g_; ndrv[c] = c if drv < 0 else drv
            kind = "band" if isinstance(corner, tuple) else "lowpass"
            enoise[c] = noise_signal(n, fs, corner, seed + 101 + c, kind)
            nlo[c] = 0.15 * scale2; nhi[c] = [0.5 * scale2, 1.0 * scale2]
    AW = np.zeros((npc, 2, n)); UJ = np.zeros((max(ncut, 1), n)); UJ2 = np.zeros((max(ncut, 1), n))
    UWL = np.zeros((max(ncut, 1), n)); PBF = np.zeros((max(ncut, 1), 2, n))
    PN = np.zeros((max(ncut, 1), n))
    SIG = np.zeros(n)
    if asp_db is not None:
        s_ = float(np.sqrt(scale2))
        easp = noise_signal(n, fs, min(10000.0 / s_, 0.45 * fs), seed + 7)
        ag = 1e-6 * 10 ** (asp_db / 20)
        QK = np.zeros((len(tubes), 1, 2, max(t.QK.shape[1] for t in tubes)))
        for i, t in enumerate(tubes):
            QK[i, 0, :, :t.QK.shape[1]] = t.QK
        if Mt:
            assert all(t.QK.shape[1] == Mt for t in tubes)
    else:
        easp = np.zeros(n); ag = 0.0; QK = np.zeros((len(tubes), 1, 2, 2))
    QL = np.ascontiguousarray(np.stack([t.QL for t in tubes])[:, None]); QC = np.ascontiguousarray(np.stack([t.QC for t in tubes])[:, None])
    U = np.zeros(n); A = np.zeros(n)
    dxu = np.broadcast_to(np.asarray(dxu, float), (n,)).copy()
    dxp = np.zeros(n) if dxp is None else np.broadcast_to(np.asarray(dxp, float), (n,)).copy()
    taper = (np.arange(ns) + 0.5) / ns
    tc = float(np.exp(-1.0 / (0.003 * fs))); a_lp = float(np.exp(-2 * np.pi * 500.0 / fs))
    _run_split(n, 1.0 / fs, w2, zeta, np.ascontiguousarray(M["PhiX"]), np.ascontiguousarray(M["PhiZ"]),
               np.ascontiguousarray(M["Fgrid"]), np.ascontiguousarray(M["ftop"]), np.ascontiguousarray(M["gx"]),
               M["gz"], M["w"], M["g"]["kc"], np.ascontiguousarray(inc), kl["rd"], kl["Zs"], fa, q, qd, U, tf_,
               noise, A, np.ones(n) if sfac is None else np.ascontiguousarray(sfac[:n], float), dxu, dxp, taper,
               KER, ZE, Z0A, Z0B, np.ascontiguousarray(ka), np.ascontiguousarray(wa), nsec, lsec, Asec, Aor, Ain,
               Aout, ngain, ndrv, enoise, nlo, nhi, AW, UJ, UJ2, UWL, PBF, PN, ag, easp, QK, SIG, scale2, tc, a_lp,
               np.zeros(1) if ufix is None else np.ascontiguousarray(ufix[:n], float), TL, TC, QL, QC, int(Mt),
               float(A_CLOSE * scale2), bool(kinetic), int(nsub), float(warp or 0.0), wall, bl,
               sq_p, sq_c)
    return dict(U=U, A=A, AW=AW, UJ=UJ, UJ2=UJ2, UWL=UWL, PB=PBF[:, 0], PF=PBF[:, 1], PN=PN, SIG=SIG, Aor=Aor, state=(q, qd), fs=fs, ka=ka,
                wa=wa)


def sound(res, tubes, s_out, fs, sr_out=48000, tilt=0.0):
    """The sound at the microphone from the flows the run made: each piece's sound per unit flow into each of its
    ends (the others shut) times that flow (the glottis's into the first piece; -U at a cut's back, +U at its front),
    plus the breath source's own (every end shut). The old engine's way (step8_irregular.radiate: H_tube x the
    folds' flow), so the tube heard is the calculator's exact one. Each key shape's, blended by the movement's
    progress at the output's samples (as radiate_moving)."""
    from scipy import signal
    import step8_moving_render as MR
    from prince_voice.onemouth import identify as I
    U, UJ, UJ2, SIG = res["U"], res["UJ"], res.get("UJ2", res["UJ"]), res["SIG"]
    n = len(U)
    npc = len(tubes[0].H)
    F = np.fft.rfftfreq(n, 1 / fs)
    flows = [np.fft.rfft(U - U.mean())]
    for c in range(npc - 1):
        flows += [np.fft.rfft(-UJ[c]), np.fft.rfft(UJ2[c])]
    ssig = np.fft.rfft(SIG) if np.any(SIG) else None
    UWL = res.get("UWL")
    swall = np.fft.rfft(UWL[:npc - 1].sum(0)) if (UWL is not None and npc > 1 and np.any(UWL)) else None

    def on(F_, fg, G_):
        return np.interp(F_, fg, G_.real, left=0, right=0) + 1j * np.interp(F_, fg, G_.imag, left=0, right=0)
    sigs = []
    for t in tubes:
        tot = np.zeros(len(F), complex)
        mic = 10 ** (I.mic_db(t.fg, tilt) / 20)
        i = 0
        for p, H in enumerate(t.H):
            for e in range(H.shape[1]):
                tot += flows[i] * on(F, t.fg, H[:, e] * mic); i += 1
        if ssig is not None:
            tot += ssig * on(F, t.fg, t.Hs * mic)
        if swall is not None and getattr(t, "Hwall", None) is not None:
            tot += swall * on(F, t.fg, t.Hwall * mic)
        y = np.fft.irfft(tot, n)
        if int(sr_out) != int(fs):
            gg = np.gcd(int(fs), int(sr_out))
            y = signal.resample_poly(y, int(sr_out) // gg, int(fs) // gg)
        sigs.append(y)
    if len(tubes) == 1:
        return sigs[0]
    m = min(len(y) for y in sigs)
    return MR.blend_out([y[:m] for y in sigs], np.asarray(s_out, float)[:m], len(tubes))
