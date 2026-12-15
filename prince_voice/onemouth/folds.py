"""The fold audit's stand-alone simulator (WORKPLAN Step 3a): his folds on plain tubes at his size.

Every rung uses the same tubes, the same airflow-effects law and the same measures. They differ only in the folds:
- r1 one mass per fold (Flanagan & Landgraf 1968);
- r2 two masses (Ishizaka & Flanagan 1972, with Steinecke & Herzel's collision);
- r3 body-cover, three masses (Story & Titze 1995);
- r4 r3 plus a leak at the back, left-right difference, tissue irregularity and jet noise;
- r5 (folds3d.py) 3D tissue by finite elements, through the same flow law.

The tubes are Kelly-Lochbaum lines at FS (one sample per slice, so exact for a stepped tube: no time-step warp; Step
2). The windpipe ends in the lungs, the mouth tube radiates from the lips (a piston in a baffle: R parallel L).

The airflow's measured effects (glottal_flow.py, M5 data), along each strip of the glottis from bottom to top:
- Bernoulli from rest below the folds; an entrance loss k_l x (1/2) rho u_min^2 where the slit narrows;
- friction 12 mu (t_visc dz) U / (w g^3) along the slit (Poiseuille between plates);
- the jet leaves the wall where the gap first reaches ks x its narrowest (measured 1.05-2.24) or at the top;
- above that the pressure is the pressure above the folds less the small regain k_ex x (1/2) rho u_sep^2.
Units cgs.
"""
import numpy as np
from numba import njit

RHO = 1.14e-3
C = 35000.0
MU = 1.81e-4
FS = 176400.0

# airflow-effects defaults from the M5 fit (glottal_flow.fit_m5, gaps <= 0.08 cm): k_l - k_ex = 0.42, t_visc 0.675;
# k_ex 0.15 (M5 Table II, gaps 0.01-0.04 cm); ks 1.2 (classic) within the measured 1.05-2.24
FLOW = dict(k_l=0.57, k_ex=0.15, t_visc=0.675, ks=1.2)


@njit(cache=True)
def strip_U(dp, a, b):
    """Flow through one strip for push dp, law dp = a U^2 + b U (sign-symmetric)."""
    s = 1.0 if dp >= 0 else -1.0
    q = abs(dp)
    if a <= 0.0:
        return s * q / b if b > 0 else 0.0
    return s * (-b + np.sqrt(b * b + 4.0 * a * q)) / (2.0 * a)


@njit(cache=True)
def strip_law(g, z, w, k_l, k_ex, t_visc, ks, out):
    """For one strip with full gaps g[k] at heights z[k] (bottom to top), width w: fill out[0]=a, out[1]=b,
    out[2]=index of the narrowest point, out[3]=index where the jet leaves, out[4]=index where the loss starts,
    out[5]=narrowest area, out[6]=separation area. a = 0 and b = 0 flags a closed strip."""
    K = g.shape[0]
    imin = 0
    for k in range(1, K):
        if g[k] < g[imin]:
            imin = k
    gmin = g[imin]
    out[2] = imin
    if gmin <= 1e-7:
        out[0] = 0.0; out[1] = 0.0; out[3] = imin; out[4] = imin; out[5] = 0.0; out[6] = 0.0
        return
    isep = K - 1
    for k in range(imin + 1, K):
        if g[k] >= ks * gmin:
            isep = k
            break
    ient = imin
    for k in range(imin, -1, -1):
        if g[k] <= 1.5 * gmin:
            ient = k
        else:
            break
    Amin = w * gmin
    Asep = w * g[isep] if isep > imin else Amin
    if Asep < Amin:
        Asep = Amin
    bv = 0.0
    for k in range(isep):
        dz = z[k + 1] - z[k]
        if dz > 0:
            gm = 0.5 * (g[k] + g[k + 1])
            if gm < 1e-7:
                gm = 1e-7
            bv += 12.0 * MU * t_visc * dz / (w * gm * gm * gm)
    out[0] = 0.5 * RHO * (k_l / (Amin * Amin) + (1.0 - k_ex) / (Asep * Asep))
    out[1] = bv
    out[3] = isep; out[4] = ient; out[5] = Amin; out[6] = Asep


@njit(cache=True)
def strip_pressures(g, z, w, U, psub, psup, k_l, k_ex, t_visc, law, p):
    """Pressure at each point of a strip, given its flow."""
    K = g.shape[0]
    imin = int(law[2]); isep = int(law[3]); ient = int(law[4])
    if law[5] <= 0.0:              # closed: below the closure the push from below, above it the pressure above
        for k in range(K):
            p[k] = psub if k < imin else (psup if k > imin else 0.5 * (psub + psup))
        return
    qmin = 0.5 * RHO * (U / law[5]) ** 2
    qsep = 0.5 * RHO * (U / law[6]) ** 2
    visc = 0.0
    for k in range(K):
        if k > 0 and k <= isep:
            dz = z[k] - z[k - 1]
            gm = 0.5 * (g[k] + g[k - 1])
            if gm < 1e-7:
                gm = 1e-7
            visc += 12.0 * MU * t_visc * dz * U / (w * gm * gm * gm)
        if k <= isep:
            A = w * g[k]
            if A < law[5]:
                A = law[5]
            pk = psub - 0.5 * RHO * (U / A) ** 2 - visc
            if k >= ient:
                pk -= k_l * qmin
            if k == isep:
                pk = psup - k_ex * qsep
            p[k] = pk
        else:
            p[k] = psup - k_ex * qsep


@njit(cache=True)
def solve_glottis(G, Z, W, D, Zt, k_l, k_ex, t_visc, ks, laws, Us):
    """Strips in parallel (rows of G, heights Z, widths W) between the windpipe and the mouth tube.
    D = 2 (incoming wave from below - incoming wave from above); Zt = sum of the two tubes' impedances.
    Solves sum_j U_j(dp) = (D - dp) / Zt. Returns (U_total, dp)."""
    J = G.shape[0]
    anyopen = False
    for j in range(J):
        strip_law(G[j], Z[j], W[j], k_l, k_ex, t_visc, ks, laws[j])
        if laws[j, 5] > 0.0:
            anyopen = True
    if not anyopen:
        for j in range(J):
            Us[j] = 0.0
        return 0.0, D
    lo = -abs(D); hi = abs(D)
    if lo == hi:
        hi = lo + 1.0
    dp = 0.5 * (lo + hi)
    for it in range(60):
        dp = 0.5 * (lo + hi)
        s = 0.0
        for j in range(J):
            if laws[j, 5] > 0.0:
                s += strip_U(dp, laws[j, 0], laws[j, 1])
        f = s - (D - dp) / Zt
        if f > 0:
            hi = dp
        else:
            lo = dp
        if hi - lo < 1e-6 * (abs(D) + 1.0):
            break
    Ut = 0.0
    for j in range(J):
        Us[j] = strip_U(dp, laws[j, 0], laws[j, 1]) if laws[j, 5] > 0.0 else 0.0
        Ut += Us[j]
    return Ut, dp


@njit(cache=True)
def _tube_step(fR, bL, fL, bR, A, alpha):
    """Advance one tube one sample: waves travel one slice, then scatter at the inner junctions.
    fL/bR are the waves leaving the left/right ends of each slice (set last sample); fR/bL arrive at the
    right/left ends now."""
    n = A.shape[0]
    for i in range(n):
        fR[i] = alpha * fL[i]
        bL[i] = alpha * bR[i]
    for i in range(n - 1):
        pj = 2.0 * (A[i] * fR[i] + A[i + 1] * bL[i + 1]) / (A[i] + A[i + 1])
        fL[i + 1] = pj - bL[i + 1]
        bR[i] = pj - fR[i]


@njit(cache=True)
def _tube_step_v(fR, bL, fL, bR, A, alv):
    """_tube_step with a loss per slice (alv[i]); used for the windpipe and airway tree (Step 3c)."""
    n = A.shape[0]
    for i in range(n):
        fR[i] = alv[i] * fL[i]
        bL[i] = alv[i] * bR[i]
    for i in range(n - 1):
        pj = 2.0 * (A[i] * fR[i] + A[i + 1] * bL[i + 1]) / (A[i] + A[i + 1])
        fL[i + 1] = pj - bL[i + 1]
        bR[i] = pj - fR[i]


@njit(cache=True)
def run_lumped(nsamp, model, P, Psub_t, eps_t, noise_t, Asub, Asup, alpha, r_lung, flow, out_U, out_rad, out_g, out_x,
               alsub):
    """Lumped folds (r1-r4) on the tubes.

    model: 1 one mass, 2 two masses, 3 body-cover.  P: parameter array (see LUMPED_KEYS).
    Psub_t: lung push per sample; eps_t[n, 0]: tissue irregularity (stiffness multiplier - 1); eps_t[n, 1]: how
    close the folds are held (rest-gap multiplier - 1); eps_t[n, 2]: unit noise for the jet's turbulent push on the
    folds (x P[22] x the jet's dynamic pressure); noise_t: unit noise for the jet's sound. flow: k_l, k_ex, t_visc, ks.
    Outputs: glottal flow, radiated pressure (scaled), full gap per region, displacements."""
    L = P[0]; T1 = P[1]; T2 = P[2]
    m1 = P[3]; m2 = P[4]; mb = P[5]
    k1 = P[6]; k2 = P[7]; kc = P[8]; kb = P[9]
    z1 = P[10]; z2 = P[11]; zb = P[12]
    x01 = P[13]; x02 = P[14]
    eta = P[15]; hcol = P[16]
    asym = P[17]                    # right fold's mass x (1+asym), stiffness x (1-asym)... (Steinecke-Herzel Q)
    leak = P[18]                    # posterior leak, full gap (cm) over leak width
    leakw = P[19]
    jet = P[20]; Rec = P[21]        # jet noise gain, critical Reynolds number
    turbf = P[22]                   # the jet's turbulent push on the folds, share of its dynamic pressure
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    nreg = 1 if model == 1 else 2
    body = model >= 3
    if model == 1:
        T1 = T1 + T2
    ns = Asub.shape[0]; ne = Asup.shape[0]
    fRs = np.zeros(ns); bLs = np.zeros(ns); fLs = np.zeros(ns); bRs = np.zeros(ns)
    fRe = np.zeros(ne); bLe = np.zeros(ne); fLe = np.zeros(ne); bRe = np.zeros(ne)
    Zs = RHO * C / Asub[ns - 1]; Ze = RHO * C / Asup[0]
    # strips: 0 the folds (points: bottom/top of region 1, bottom/top of region 2), 1 the leak (if any)
    J = 2 if leak > 0 else 1
    K = 4
    G = np.zeros((J, K)); Zz = np.zeros((J, K)); W = np.zeros(J)
    Zz[0, 0] = 0.0; Zz[0, 1] = T1; Zz[0, 2] = T1; Zz[0, 3] = T1 + (T2 if nreg == 2 else 0.0)
    W[0] = L
    if J == 2:
        for k in range(K):
            G[1, k] = leak
        Zz[1, 0] = 0.0; Zz[1, 1] = T1; Zz[1, 2] = T1; Zz[1, 3] = T1 + T2
        W[1] = leakw
    laws = np.zeros((J, 7)); Us = np.zeros(J); pr = np.zeros(K)
    # state per side (0 left, 1 right): x1, x2, xb and velocities
    x = np.zeros((2, 3)); v = np.zeros((2, 3))
    mm = np.zeros((2, 3)); kk = np.zeros((2, 4))
    for s in range(2):
        q = 1.0 if s == 0 else (1.0 + asym)
        mm[s, 0] = m1 * q; mm[s, 1] = m2 * q; mm[s, 2] = mb * q
        kk[s, 0] = k1 / q; kk[s, 1] = k2 / q; kk[s, 2] = kc / q; kk[s, 3] = kb / q
    dt = 1.0 / FS
    # lips: radiation piston, R parallel M
    Al = Asup[ne - 1]
    a_l = np.sqrt(Al / np.pi)
    Rr = 128.0 * RHO * C / (9.0 * np.pi * np.pi * Al)
    Mr = 8.0 * RHO / (3.0 * np.pi * np.pi * a_l)
    Zl = RHO * C / Al
    UM = 0.0; pl_prev = 0.0; Ulip_prev = 0.0
    ycoef = 1.0 / Zl + 1.0 / Rr + dt / (2.0 * Mr)
    for n in range(nsamp):
        _tube_step_v(fRs, bLs, fLs, bRs, Asub, alsub)
        _tube_step(fRe, bLe, fLe, bRe, Asup, alpha)
        # lungs (left end of the windpipe)
        ps_wave = Psub_t[n] * (1.0 - r_lung) * 0.5
        fLs[0] = ps_wave + r_lung * bLs[0]
        # lips (right end of the mouth tube)
        f = fRe[ne - 1]
        pl = (2.0 * f / Zl - UM - dt / (2.0 * Mr) * pl_prev) / ycoef
        UM += dt / (2.0 * Mr) * (pl + pl_prev)
        pl_prev = pl
        bRe[ne - 1] = pl - f
        Ulip = (f - (pl - f)) / Zl
        out_rad[n] = (Ulip - Ulip_prev) * FS
        Ulip_prev = Ulip
        # the folds' gaps
        e = eps_t[n, 0]
        ex = 1.0 + eps_t[n, 1]
        g1 = 2.0 * x01 * ex + x[0, 0] + x[1, 0]
        g2 = (2.0 * x02 * ex + x[0, 1] + x[1, 1]) if nreg == 2 else g1
        G[0, 0] = g1; G[0, 1] = g1; G[0, 2] = g2; G[0, 3] = g2
        D = 2.0 * (fRs[ns - 1] - bLe[0])
        Ut, dp = solve_glottis(G, Zz, W, D, Zs + Ze, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * fRs[ns - 1] - Zs * Ut
        psup = 2.0 * bLe[0] + Ze * Ut
        bRs[ns - 1] = fRs[ns - 1] - Zs * Ut
        # jet noise (Re above critical), a pressure source just above the folds
        pn = 0.0
        if jet > 0.0 and laws[0, 5] > 0.0:
            Re = abs(Us[0]) / (L * MU / RHO)
            if Re > Rec:
                pn = jet * (Re * Re - Rec * Rec) * 1e-6 * noise_t[n]
        fLe[0] = bLe[0] + Ze * Ut + pn
        out_U[n] = Ut
        out_g[n, 0] = g1; out_g[n, 1] = g2
        # pressures on the fold surfaces
        strip_pressures(G[0], Zz[0], W[0], Us[0], psub, psup, k_l, k_ex, t_visc, laws[0], pr)
        pt = 0.0
        if turbf > 0.0 and laws[0, 5] > 0.0:
            pt = turbf * 0.5 * RHO * (Us[0] / laws[0, 5]) ** 2 * eps_t[n, 2]
        F1 = L * T1 * (0.5 * (pr[0] + pr[1]) + pt)
        F2 = L * T2 * (0.5 * (pr[2] + pr[3]) + pt) if nreg == 2 else 0.0
        for s in range(2):
            ms0 = mm[s, 0]; ms1 = mm[s, 1]; msb = mm[s, 2]
            K1 = kk[s, 0] * (1.0 + e); K2 = kk[s, 1] * (1.0 + e); KC = kk[s, 2] * (1.0 + e); KB = kk[s, 3] * (1.0 + e)
            xb = x[s, 2] if body else 0.0
            vb = v[s, 2] if body else 0.0
            d1 = x[s, 0] - xb; d2 = x[s, 1] - xb
            B1 = 2.0 * z1 * np.sqrt(ms0 * K1); B2 = 2.0 * z2 * np.sqrt(ms1 * K2)
            c1 = 0.0; c2 = 0.0
            if g1 < 0.0:
                pen = -0.5 * g1
                c1 = hcol * K1 * pen * (1.0 + eta * pen * pen) - 2.0 * np.sqrt(ms0 * K1) * v[s, 0]
            if nreg == 2 and g2 < 0.0:
                pen = -0.5 * g2
                c2 = hcol * K2 * pen * (1.0 + eta * pen * pen) - 2.0 * np.sqrt(ms1 * K2) * v[s, 1]
            a1 = (F1 - K1 * d1 * (1.0 + eta * d1 * d1) - B1 * (v[s, 0] - vb) + c1) / ms0
            if nreg == 2:
                a1 -= KC * (x[s, 0] - x[s, 1]) / ms0
                a2 = (F2 - K2 * d2 * (1.0 + eta * d2 * d2) - B2 * (v[s, 1] - vb) - KC * (x[s, 1] - x[s, 0]) + c2) / ms1
            else:
                a2 = 0.0
            if body:
                Bb = 2.0 * zb * np.sqrt(msb * KB)
                ab = (-KB * xb - Bb * vb + K1 * d1 * (1.0 + eta * d1 * d1) + B1 * (v[s, 0] - vb)) / msb
                if nreg == 2:
                    ab += (K2 * d2 * (1.0 + eta * d2 * d2) + B2 * (v[s, 1] - vb)) / msb
            else:
                ab = 0.0
            # semi-implicit Euler
            v[s, 0] += dt * a1; x[s, 0] += dt * v[s, 0]
            if nreg == 2:
                v[s, 1] += dt * a2; x[s, 1] += dt * v[s, 1]
            if body:
                v[s, 2] += dt * ab; x[s, 2] += dt * v[s, 2]
        out_x[n, 0] = x[0, 0]; out_x[n, 1] = x[0, 1]; out_x[n, 2] = x[0, 2]
    return 0


LUMPED_KEYS = ["L", "T1", "T2", "m1", "m2", "mb", "k1", "k2", "kc", "kb", "z1", "z2", "zb", "x01", "x02", "eta",
               "hcol", "asym", "leak", "leakw", "jet", "Rec", "turbf"]

# Ishizaka & Flanagan 1972 human values (cgs) and Story & Titze 1995's body
HUMAN = dict(L=1.4, T1=0.25, T2=0.05, m1=0.125, m2=0.025, mb=0.05, k1=80000.0, k2=8000.0, kc=25000.0, kb=100000.0,
             z1=0.1, z2=0.6, zb=0.1, x01=0.0125, x02=0.0125, eta=100.0, hcol=3.0, asym=0.0, leak=0.0, leakw=0.0,
             jet=0.0, Rec=1200.0, turbf=0.0)


def scaled(s, **over):
    """Human folds scaled by s in every length, same tissue: masses s^3, springs s, eta 1/s^2."""
    p = dict(HUMAN)
    for k in ("L", "T1", "T2", "x01", "x02", "leak", "leakw"):
        p[k] *= s
    for k in ("m1", "m2", "mb"):
        p[k] *= s ** 3
    for k in ("k1", "k2", "kc", "kb"):
        p[k] *= s
    p["eta"] /= s * s
    p.update(over)
    return p


def excised():
    """An excised larynx on a bench (Doellinger et al.): a 6 mm supply tube below, open air above."""
    return tube(6.0, np.pi * 0.3 ** 2), tube(0.4, 3.0)


def tube(length, area):
    n = max(1, int(round(length / (C / FS))))
    return np.full(n, float(area))


def lowpass_noise(n, fc, rng):
    """Unit-variance noise low-passed at fc (one pole, run twice)."""
    w = rng.standard_normal(n)
    a = np.exp(-2 * np.pi * fc / FS)
    from scipy.signal import lfilter
    y = lfilter([1 - a], [1, -a], lfilter([1 - a], [1, -a], w))
    return y / (np.std(y) + 1e-30)


def simulate(model, p, ps, dur=0.30, rise=0.02, tubes=None, eps_sd=0.0, eps_fc=8.0, seed=0, flow=None,
             alpha=0.9995, r_lung=-0.5, ps_t=None, epsx_sd=0.0, alpha_sub=None):
    """Run a lumped rung. alpha_sub: a loss per windpipe slice (default: alpha everywhere). ps in dyn/cm^2 (10 dyn/cm^2 = 1 Pa). eps_sd: stiffness wobble; epsx_sd: wobble in how
    close the folds are held; both low-passed at eps_fc. p["turbf"]: the jet's turbulent push (white)."""
    rng = np.random.default_rng(seed)
    n = int(dur * FS)
    if ps_t is None:
        t = np.arange(n) / FS
        ps_t = ps * np.clip(t / rise, 0, 1) if rise > 0 else np.full(n, ps)
    eps = np.zeros((n, 3))
    if eps_sd > 0:
        eps[:, 0] = eps_sd * lowpass_noise(n, eps_fc, rng)
    if epsx_sd > 0:
        eps[:, 1] = epsx_sd * lowpass_noise(n, eps_fc, rng)
    eps[:, 2] = rng.standard_normal(n)
    noi = rng.standard_normal(n)
    Asub, Asup = tubes if tubes is not None else (tube(6.0, 0.33), tube(9.0, 0.5))
    fl = dict(FLOW); fl.update(flow or {})
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    P = np.array([float(p.get(k, HUMAN[k])) for k in LUMPED_KEYS])
    U = np.zeros(n); rad = np.zeros(n); g = np.zeros((n, 2)); x = np.zeros((n, 3))
    als = np.full(len(Asub), float(alpha)) if alpha_sub is None else np.asarray(alpha_sub, float)
    run_lumped(n, model, P, ps_t, eps, noi, Asub, Asup, alpha, r_lung, fa, U, rad, g, x, als)
    return dict(U=U, rad=rad, g=g, x=x, fs=FS)


# ---------------------------------------------------------------- measures (his source numbers, HIS_BUZZ defs)
def periods(sig, fs, fmin=80, fmax=1500):
    """Cycle lengths from upward mean-crossings of the low-passed signal (s)."""
    from scipy.signal import butter, sosfiltfilt
    y = sig - np.mean(sig)
    if np.std(y) < 1e-12:
        return np.array([])
    # rough f0 from autocorrelation
    ac = np.correlate(y[: min(len(y), 20000)], y[: min(len(y), 20000)], "full")[min(len(y), 20000) - 1:]
    lo, hi = int(fs / fmax), int(fs / fmin)
    if hi >= len(ac):
        return np.array([])
    f0 = fs / (lo + int(np.argmax(ac[lo:hi])))
    sos = butter(2, [0.5 * f0, 1.6 * f0], "bandpass", fs=fs, output="sos")
    z = sosfiltfilt(sos, y)
    i = np.where((z[:-1] < 0) & (z[1:] >= 0))[0]
    tc = i + (-z[i]) / (z[i + 1] - z[i])
    T = np.diff(tc) / fs
    return T[3:-3] if len(T) > 12 else T[:0]      # the band filter's edges disturb the first and last cycles


def measures(res, tail=0.12):
    """Steady-part measures: f0, jitter (%), shimmer (dB), H1-H2 and slope of the flow derivative (dB, dB/oct,
    harmonics 0.5-5 kHz), NAQ, open quotient, mean flow, peak opening, oscillating?"""
    fs = res["fs"]; U = res["U"]; n = len(U); a = n - int(tail * fs)
    Us = U[a:]; out = dict(osc=False)
    out["U_mean"] = float(np.mean(Us)); out["g_max"] = float(res["g"][a:, :].max())
    ac = np.ptp(Us)
    if ac < 0.02 * max(abs(out["U_mean"]), 1e-9) or ac < 1e-6:
        return out
    T = periods(Us, fs)
    if len(T) < 5:
        return out
    out["osc"] = True
    f0 = 1 / np.median(T); out["f0"] = float(f0)
    out["jitter_pct"] = float(np.mean(np.abs(np.diff(T))) / np.mean(T) * 100)
    # cycles by the crossings, peak-to-peak flow per cycle -> shimmer (radiated-free, source)
    dU = np.gradient(U, 1 / fs)[a:]
    P = int(round(fs / f0)); ncyc = len(Us) // P
    if ncyc < 4:
        out["osc"] = False
        return out
    # spectrum of the derivative over whole cycles
    N = ncyc * P; seg = dU[-N:]
    S = np.abs(np.fft.rfft(seg * np.hanning(N)))
    fr = np.fft.rfftfreq(N, 1 / fs)
    ks = np.arange(1, int(min(6000, fs / 2) // f0) + 1)
    if len(ks) < 3:                      # a "pitch" this high is not a voice
        out["osc"] = False
        return out
    H = np.array([S[max(0, int(round(k * f0 * N / fs)) - 2): int(round(k * f0 * N / fs)) + 3].max() for k in ks])
    Hd = 20 * np.log10(H / H[0] + 1e-300)
    out["H1_H2"] = float(-Hd[1]) if len(Hd) > 1 else np.nan
    ok = (ks * f0 >= 500) & (ks * f0 <= 5000)
    out["slope_dB_oct"] = float(np.polyfit(np.log2(ks[ok] * f0), Hd[ok], 1)[0]) if ok.sum() > 2 else np.nan
    out["harm_dB"] = Hd[:24].tolist()
    # per-cycle amplitude (flow peak-to-peak), NAQ and OQ from the cycles
    amps, naq, oq = [], [], []
    tc = np.cumsum(np.r_[0, T]) * fs
    for j in range(len(tc) - 1):
        i0, i1 = int(tc[j]), int(tc[j + 1])
        if i1 - i0 < 8 or i1 > len(Us):
            continue
        c = Us[i0:i1]; dc = dU[i0:i1]
        amps.append(np.ptp(c))
        naq.append(np.ptp(c) / (-dc.min() * (i1 - i0) / fs + 1e-30))
        gg = res["g"][a + i0:a + i1, :].min(1)
        oq.append(float(np.mean(gg > 0)))
    amps = np.array(amps)
    out["shimmer_dB"] = float(np.mean(np.abs(np.diff(20 * np.log10(amps))))) if len(amps) > 2 else np.nan
    out["NAQ"] = float(np.median(naq)) if naq else np.nan
    out["OQ"] = float(np.median(oq)) if oq else np.nan
    out["U_ac"] = float(np.median(amps)) if len(amps) else np.nan
    return out


def praat_jitter_shimmer(rad, fs, fmin=150, fmax=600):
    """Jitter (local, %) and shimmer (local, dB) of the radiated sound, the way his were read (Praat cc)."""
    import parselmouth
    from parselmouth.praat import call
    from scipy.signal import resample_poly
    y = resample_poly(rad, 1, 4)
    y = y / (np.abs(y).max() + 1e-30) * 0.5
    snd = parselmouth.Sound(y, sampling_frequency=fs / 4)
    pitch = call(snd, "To Pitch (cc)", 0.0025, fmin, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14, fmax)
    pp = call([snd, pitch], "To PointProcess (cc)")
    j = call(pp, "Get jitter (local)", 0, 0, 1 / 600, 1 / 150, 1.3)          # as Step 1 read his
    sh = call([snd, pp], "Get shimmer (local_dB)", 0, 0, 1 / 600, 1 / 150, 1.3, 1.6)
    return float(j * 100), float(sh)
