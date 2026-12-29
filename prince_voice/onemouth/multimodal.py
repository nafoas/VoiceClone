"""The wide tube (Da Boss 12-29, "Build the wide tube"): a tube of round sections on one axis, right at any width.

A plain tube carries only the plane wave. Where its width steps, the air also moves sideways for a short way on
either side (the near field), which adds mass to the flow through the step. In a narrow tube this is small; in his
ee's (sections 3 mm long, 10-15 mm in radius, widths jumping 2-3x) it moves every resonance above 2.5 kHz by 4-8 %
(B6, build_3d.py). Here each section carries its own axisymmetric cross modes as well as the plane wave (mode n:
J0(alpha_n r / R), alpha_n the zeros of J1; alpha_0 = 0 the plane wave), each a 1D line of its own (evanescent below
its cutoff, alpha_n c / (2 pi R): 10.7 kHz at 10 mm radius for the first); at each step the pressure is continuous
over the smaller face and the flow through it, and the annulus is a wall (mode matching: Pagneux, Amir & Kergomard
1996, J. Acoust. Soc. Am. 100, 2034). Solved with reflection matrices (stable for the evanescent modes).

Units: whatever the caller's are, as long as they agree (the calculator: cgs; the 3D check: mm, rho c = 1). Each
mode's amplitudes are its pressure P_n (mean over the face, weighted by the mode) and its flow U_n (S x the mode's
velocity), so the plane mode's are the plane wave's pressure and volume flow, and P . U is the power.

    modes_for(radii, nmax)      how many modes each section carries (in proportion to its radius; at least 1)
    proj(Rbig, Rsmall, nb, ns)  the step's projection: P_small = F^T P_big, U_big = F U_small
    Chain                       a run of sections: the admittance sweep from the far end, then the push forward
"""
import numpy as np
from scipy.special import j0, j1, jn_zeros

_ALPHA = np.r_[0.0, jn_zeros(1, 199)]


def alphas(n):
    return _ALPHA[:n]


def modes_for(radii, nmax):
    """Modes per section, in proportion to its radius (the largest gets nmax; every section at least the plane wave).
    In proportion: the step's projections converge when both sides resolve the same fineness across the face."""
    r = np.asarray(radii, float)
    if nmax <= 1:
        return np.ones(len(r), int)
    return np.maximum(1, np.ceil(nmax * r / r.max() - 1e-9)).astype(int)


def proj(Rb, Rs, nb, ns):
    """F[m, n] = (1 / S_small) int_{S_small} psi_m^big psi_n^small dS, psi_n = J0(alpha_n r / R) / J0(alpha_n)
    (so (1/S) int psi_m psi_n dS = delta_mn on its own face). Rb >= Rs."""
    a = alphas(max(nb, ns))
    F = np.zeros((nb, ns))
    F[0, 0] = 1.0
    if nb == 1:
        return F
    am = a[1:nb]                                   # the big section's higher modes
    be = am / Rb
    F[1:, 0] = 2 * j1(be * Rs) / (be * Rs * j0(am))
    if ns > 1:
        an = a[1:ns]
        ga = an / Rs
        den = be[:, None] ** 2 - ga[None, :] ** 2
        same = np.abs(den) < 1e-12 * ga[None, :] ** 2
        with np.errstate(divide="ignore", invalid="ignore"):
            G = 2 * be[:, None] * j1(be[:, None] * Rs) / (Rs * den * j0(am)[:, None])
        G = np.where(same, j0(an)[None, :] / j0(am)[:, None], G)
        F[1:, 1:] = G
    return F


def _inv(M):
    return np.linalg.inv(M)


class Chain:
    """Sections k = 0..K-1 (near end first) of radii R_k and lengths L_k, each with n_k modes. The plane mode's line
    constants are the caller's (gamma0, Zc0: (K, F), any losses and walls); the higher modes' are the air's alone,
    gamma_n = sqrt((alpha_n / R)^2 - (w / c)^2), Zc_n = j w rho / (gamma_n S) (evanescent in his band; losses there
    change nothing). shunts: {k: Y (F,)} added to the plane mode at the far end of section k (where a side branch
    leaves, before the step into k+1)."""

    def __init__(self, R, L, gamma0, Zc0, w, rho, c, nmodes, shunts=None):
        self.R = np.asarray(R, float); self.L = np.asarray(L, float)
        self.K = len(self.R); self.F = len(w)
        self.w = np.asarray(w)
        self.n = np.asarray(nmodes, int)
        self.S = np.pi * self.R ** 2
        self.shunts = shunts or {}
        k2 = (self.w / c) ** 2
        self.gam, self.Zc = [], []
        for i in range(self.K):
            a = alphas(self.n[i]) / self.R[i]
            g = np.sqrt((a[None, :] ** 2 - k2[:, None]).astype(complex))       # (F, n)
            g[:, 0] = gamma0[i]
            Z = 1j * self.w[:, None] * rho / (g * self.S[i])
            Z[:, 0] = Zc0[i]
            self.gam.append(g); self.Zc.append(Z)
        self.F_ = []                                                            # the step after section i
        for i in range(self.K - 1):
            R1, R2 = self.R[i], self.R[i + 1]
            if R2 >= R1:
                self.F_.append(("out", proj(R2, R1, self.n[i + 1], self.n[i])))   # into a wider one
            else:
                self.F_.append(("in", proj(R1, R2, self.n[i], self.n[i + 1])))    # into a narrower one

    # ---- the sweep from the far end ----------------------------------------------------------------------------
    def sweep(self, Y_end):
        """Y_end: (F,) the plane mode's load at the far end (flow out over pressure); the higher modes there meet a
        wall. Stores each section's reflection at both ends; returns the admittance matrix at the near end (F, n0, n0)."""
        K, Fq = self.K, self.F
        self.Rfar, self.Rnear, self.Ynear = [None] * K, [None] * K, [None] * K
        n = self.n[-1]
        Y = np.zeros((Fq, n, n), complex)
        Y[:, 0, 0] = Y_end
        for i in range(K - 1, -1, -1):
            if i in self.shunts:
                Y = Y.copy(); Y[:, 0, 0] = Y[:, 0, 0] + self.shunts[i]
            Yc = 1.0 / self.Zc[i]                                              # (F, n)
            Rf = np.linalg.solve(Y + _diag(Yc), _diag(Yc) - Y)
            E = np.exp(-self.gam[i] * self.L[i])
            Rn = E[:, :, None] * Rf * E[:, None, :]
            I = np.eye(self.n[i])[None]
            Yn = np.swapaxes(np.linalg.solve(np.swapaxes(I + Rn, 1, 2), np.swapaxes(Yc[:, :, None] * (I - Rn), 1, 2)), 1, 2)
            self.Rfar[i], self.Rnear[i], self.Ynear[i] = Rf, Rn, Yn
            if i > 0:
                kind, F = self.F_[i - 1]
                if kind == "out":            # section i-1 narrow, i wide: Z_small = F^T Z_big F
                    Zb = _inv(Yn)
                    Y = _inv(F.T[None] @ Zb @ F[None])
                else:                        # section i-1 wide, i narrow: Y_big = F Y_small F^T
                    Y = F[None] @ Yn @ F.T[None]
        return self.Ynear[0]

    # ---- the push forward ----------------------------------------------------------------------------------------
    def push(self, U0):
        """The flows into the near end (F, n0) (a wall there: (U_plane, 0, ...)). Returns each section's plane-mode
        pressure and flow at its near and far ends, and the modal state at the far end."""
        K = self.K
        Pn, Un, Pf, Uf = (np.zeros((self.F, K), complex) for _ in range(4))
        U = U0
        for i in range(K):
            I = np.eye(self.n[i])[None]
            Yc = 1.0 / self.Zc[i]
            Rn, Rf = self.Rnear[i], self.Rfar[i]
            P = np.linalg.solve(self.Ynear[i], U[:, :, None])[:, :, 0]
            Pn[:, i], Un[:, i] = P[:, 0], U[:, 0]
            A = np.linalg.solve(I - Rn, (self.Zc[i] * U)[:, :, None])[:, :, 0]
            A = A * np.exp(-self.gam[i] * self.L[i])
            Pfar = A + (Rf @ A[:, :, None])[:, :, 0]
            Ufar = Yc * (A - (Rf @ A[:, :, None])[:, :, 0])
            Pf[:, i], Uf[:, i] = Pfar[:, 0], Ufar[:, 0]
            if i in self.shunts:                                               # the branch takes its flow here
                Ufar = Ufar.copy(); Ufar[:, 0] = Ufar[:, 0] - self.shunts[i] * Pfar[:, 0]
            if i < K - 1:
                kind, F = self.F_[i]
                if kind == "out":
                    U = (F[None] @ Ufar[:, :, None])[:, :, 0]
                else:
                    Pnext = (F.T[None] @ Pfar[:, :, None])[:, :, 0]
                    U = (self.Ynear[i + 1] @ Pnext[:, :, None])[:, :, 0]
        self.far_state = (Pfar, Ufar)
        return Pn, Un, Pf, Uf


def _diag(v):
    out = np.zeros(v.shape + (v.shape[-1],), complex)
    idx = np.arange(v.shape[-1])
    out[..., idx, idx] = v
    return out


def plane_admittance(Ymat):
    """The plane mode's admittance at a face whose higher modes meet a wall there: 1 / Z_00."""
    return 1.0 / _inv(Ymat)[:, 0, 0]
