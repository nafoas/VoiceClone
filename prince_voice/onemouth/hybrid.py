"""One mouth Step 4.2, the full pass: his folds in the time domain, on the calculator's exact tube.

The hybrid method of Sondhi & Schroeter (1987): the folds move in time; the tube is solved exactly in the frequency
domain (calc.py), and the two meet at the glottis through the tube's reflection kernels:
- above the folds, the tube reflects the pressure wave the folds send up, r_up = (Z_above - Ze) / (Z_above + Ze),
  Ze = rho c / (the first slice's area);
- below, the windpipe and airway tree reflect the wave sent down, r_down with Zs = rho c / (the windpipe's top area);
- the lungs' push arrives through the windpipe's own direct transfer (the glottis end matched, so nothing reflects
  there; every later reflection is in r_down).
A kernel's instantaneous term r[0] is solved with the folds (as a changed impedance: Z (1 + r0) / (1 - r0)).
The sound is the flow entering the tube (the folds' flow, plus the jet noise's share), through the calculator's own
response H_tube: the same tube, exactly, for the folds and for the sound.

Kernels: the reflectances are taken to 0 between 20 and 30 kHz (a zero-phase raised cosine: the 1D tube means nothing
up there, and the folds feel nothing there), then brought to time at FS (176.4 kHz) and cut where 1e-7 of their
energy is left.

The folds' mechanics and airflow are folds.run_lumped's, line for line; only the tubes differ (the check:
scripts/onemouth/step4_full.py, against the fold simulator's own Kelly-Lochbaum tubes).
"""
from __future__ import annotations

import numpy as np
from numba import njit

from . import calc as K
from . import folds as F
from .folds import RHO, C, FS, MU, solve_glottis, strip_pressures


def _window(f, f_lo=20000.0, f_hi=30000.0):
    w = np.ones_like(f)
    m = (f > f_lo) & (f < f_hi)
    w[m] = 0.5 * (1 + np.cos(np.pi * (f[m] - f_lo) / (f_hi - f_lo)))
    w[f >= f_hi] = 0.0
    return w


def _causal(R, n, keep=1e-7, nmax=1 << 15):
    """The time kernel of a windowed spectrum: its causal part, cut where `keep` of its energy is left."""
    r = np.fft.irfft(R, n)
    r = r[: n // 2]
    e = np.cumsum(r[::-1] ** 2)[::-1]
    tot = e[0] if e[0] > 0 else 1.0
    m = int(np.searchsorted(-e / tot, -keep)) + 1
    return np.ascontiguousarray(r[: max(2, min(m, nmax))])


VOICED_CHUNK = 512    # the wide tube: frequencies solved at a time (it keeps every slice's mode matrices)


def voiced_on(tract, f):
    """tract's voiced solve (calc.Tract.voiced) at frequencies f. The wide tube (Pipe.modes > 1) in blocks of
    VOICED_CHUNK frequencies, each frequency on its own and the head's series sized for the whole grid: the same
    numbers as one solve, in a fraction of the memory. The plain tube: one solve, as always."""
    def one(fb):
        return K.Tract(tract.tube, fb, sub=tract.sub, Zg=None, mode=tract.mode, losses=tract.losses,
                       head=tract.head).build().voiced()
    if getattr(tract.tube, "modes", 1) == 1 or len(f) <= VOICED_CHUNK:
        return one(f)
    K.HEAD_W_TOP[0] = 2 * np.pi * float(np.max(f))
    try:
        parts = [one(f[i:i + VOICED_CHUNK]) for i in range(0, len(f), VOICED_CHUNK)]
    finally:
        K.HEAD_W_TOP[0] = None
    out = {}
    for k, v in parts[0].items():
        if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == min(len(f), VOICED_CHUNK):
            out[k] = np.concatenate([q[k] for q in parts])
        else:
            out[k] = v
    return out


def kernels(tract: "K.Tract", n=1 << 16, fs=FS):
    """From a Tract (not yet built; its f is replaced by the FFT grid): r_up, r_down, the lungs' direct transfer
    kernel, Ze, Zs, and H_tube on the grid."""
    fall = np.fft.rfftfreq(n, 1.0 / fs)
    win = _window(fall)
    use = win > 0                               # the calculator is asked only where the window lets anything through
    f = fall[use]
    r = voiced_on(tract, f)

    def full(x):
        y = np.zeros(len(fall), complex); y[use] = x * win[use]; return y
    Ze = RHO * C / float(max(np.asarray(tract.tube.A)[0], 1e-4))
    Ru = (r["Z_above"] - Ze) / (r["Z_above"] + Ze)
    out = dict(f=fall, win=win, Ze=Ze, H_tube=full(r["H_tube"]), ru=_causal(full(Ru), n))
    if tract.sub is not None:
        sub = tract.sub
        Zs = RHO * C / float(max(np.asarray(sub.A)[0], 1e-4))
        Zb = r["Z_below"]
        Rd = (Zb - Zs) / (Zb + Zs)
        # the lungs' direct transfer: a pressure source P_L behind the far end's own impedance, the glottis end
        # matched (Zs): T = P_glottis / P_L
        b = K.Builder(2 * np.pi * np.maximum(f, 1e-3), "exact", tract.losses)
        M00, M01, M10, M11 = b.chain(sub)
        Zl = b.end_impedance(sub)
        Ul_over_Pl = -(M00 + Zs * M10) / (M01 + Zs * M11)       # U positive from the glottis toward the lungs
        Pl = 1.0 / (1.0 - Zl * Ul_over_Pl)                      # per unit P_L (P_l = P_L + Zl U_l)
        Tl = M00 * Pl + M01 * Ul_over_Pl * Pl
        out.update(Zs=Zs, rd=_causal(full(Rd), n), tl=_causal(full(Tl), n))
    else:   # no windpipe: the folds sit on an ideal pressure source (the lungs' push itself)
        out.update(Zs=0.0, rd=np.zeros(2), tl=np.r_[0.5, 0.0])
    return out


@njit(cache=True)
def _conv_at(r, hist, n):
    """sum_{k>=1} r[k] hist[n-k]."""
    s = 0.0
    m = r.shape[0]
    top = n if n < m - 1 else m - 1
    for k in range(1, top + 1):
        s += r[k] * hist[n - k]
    return s


@njit(cache=True)
def run_lumped_hybrid(nsamp, model, P, inc_lung, eps_t, noise_t, ru, rd, Ze, Zs, flow, out_U, out_Uin, out_g, out_x):
    """folds.run_lumped's folds on the calculator's tube (reflection kernels). inc_lung: the lungs' wave arriving
    at the glottis from below, per sample. Outputs: glottal flow, the flow entering the tube, gaps, displacements."""
    L = P[0]; T1 = P[1]; T2 = P[2]
    m1 = P[3]; m2 = P[4]; mb = P[5]
    k1 = P[6]; k2 = P[7]; kc = P[8]; kb = P[9]
    z1 = P[10]; z2 = P[11]; zb = P[12]
    x01 = P[13]; x02 = P[14]
    eta = P[15]; hcol = P[16]
    asym = P[17]
    leak = P[18]
    leakw = P[19]
    jet = P[20]; Rec = P[21]
    turbf = P[22]
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    nreg = 1 if model == 1 else 2
    body = model >= 3
    if model == 1:
        T1 = T1 + T2
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    J = 2 if leak > 0 else 1
    Kp = 4
    G = np.zeros((J, Kp)); Zz = np.zeros((J, Kp)); W = np.zeros(J)
    Zz[0, 0] = 0.0; Zz[0, 1] = T1; Zz[0, 2] = T1; Zz[0, 3] = T1 + (T2 if nreg == 2 else 0.0)
    W[0] = L
    if J == 2:
        for k in range(Kp):
            G[1, k] = leak
        Zz[1, 0] = 0.0; Zz[1, 1] = T1; Zz[1, 2] = T1; Zz[1, 3] = T1 + T2
        W[1] = leakw
    laws = np.zeros((J, 7)); Us = np.zeros(J); pr = np.zeros(Kp)
    x = np.zeros((2, 3)); v = np.zeros((2, 3))
    mm = np.zeros((2, 3)); kk = np.zeros((2, 4))
    for s in range(2):
        q = 1.0 if s == 0 else (1.0 + asym)
        mm[s, 0] = m1 * q; mm[s, 1] = m2 * q; mm[s, 2] = mb * q
        kk[s, 0] = k1 / q; kk[s, 1] = k2 / q; kk[s, 2] = kc / q; kk[s, 3] = kb / q
    dt = 1.0 / FS
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        e = eps_t[n, 0]
        ex = 1.0 + eps_t[n, 1]
        g1 = 2.0 * x01 * ex + x[0, 0] + x[1, 0]
        g2 = (2.0 * x02 * ex + x[0, 1] + x[1, 1]) if nreg == 2 else g1
        G[0, 0] = g1; G[0, 1] = g1; G[0, 2] = g2; G[0, 3] = g2
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        pn = 0.0
        if jet > 0.0 and laws[0, 5] > 0.0:
            Re = abs(Us[0]) / (L * MU / RHO)
            if Re > Rec:
                pn = jet * (Re * Re - Rec * Rec) * 1e-6 * noise_t[n]
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)          # the wave arriving from above, its instantaneous part included
        fu[n] = bu + Ze * Ut + pn
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
        out_Uin[n] = (fu[n] - bu) / Ze
        out_g[n, 0] = g1; out_g[n, 1] = g2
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
            v[s, 0] += dt * a1; x[s, 0] += dt * v[s, 0]
            if nreg == 2:
                v[s, 1] += dt * a2; x[s, 1] += dt * v[s, 1]
            if body:
                v[s, 2] += dt * ab; x[s, 2] += dt * v[s, 2]
        out_x[n, 0] = x[0, 0]; out_x[n, 1] = x[0, 1]; out_x[n, 2] = x[0, 2]
    return 0


def sound(kern, Uin):
    """The sound at the microphone: the flow entering the tube through the calculator's H_tube (FS, same length)."""
    n = len(kern["f"]) * 2 - 2
    m = len(Uin)
    nfft = 1 << int(np.ceil(np.log2(max(m * 2, n))))
    f = np.fft.rfftfreq(nfft, 1.0 / FS)
    H = np.interp(f, kern["f"], kern["H_tube"].real) + 1j * np.interp(f, kern["f"], kern["H_tube"].imag)
    y = np.fft.irfft(np.fft.rfft(Uin, nfft) * H, nfft)[:m]
    return y


def simulate(model, p, ps, kern, dur=0.30, rise=0.02, eps_sd=0.0, eps_fc=8.0, seed=0, flow=None, ps_t=None,
             epsx_sd=0.0):
    """folds.simulate's arguments, on the calculator's tube (kern from kernels())."""
    rng = np.random.default_rng(seed)
    n = int(dur * FS)
    if ps_t is None:
        t = np.arange(n) / FS
        ps_t = ps * np.clip(t / rise, 0, 1) if rise > 0 else np.full(n, ps)
    eps = np.zeros((n, 3))
    if eps_sd > 0:
        eps[:, 0] = eps_sd * F.lowpass_noise(n, eps_fc, rng)
    if epsx_sd > 0:
        eps[:, 1] = epsx_sd * F.lowpass_noise(n, eps_fc, rng)
    eps[:, 2] = rng.standard_normal(n)
    noi = rng.standard_normal(n)
    fl = dict(F.FLOW); fl.update(flow or {})
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    P = np.array([float(p.get(k, F.HUMAN[k])) for k in F.LUMPED_KEYS])
    inc = np.convolve(ps_t, kern["tl"])[:n] if kern["Zs"] > 0 else 0.5 * ps_t
    U = np.zeros(n); Uin = np.zeros(n); g = np.zeros((n, 2)); x = np.zeros((n, 3))
    run_lumped_hybrid(n, model, P, np.ascontiguousarray(inc), eps, noi, kern["ru"], kern["rd"], kern["Ze"],
                      kern["Zs"], fa, U, Uin, g, x)
    rad = sound(kern, Uin)
    return dict(U=U, Uin=Uin, rad=rad, g=g, x=x, fs=FS)


@njit(cache=True)
def _run3d_hybrid(nsamp, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow,
                  out_U, out_g, out_q0, turbf, noise):
    """folds3d._run3d's 3D folds (r5) on the calculator's tube (reflection kernels); mechanics line for line."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    q = np.zeros(nm); qd = np.zeros(nm)
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    dt = 1.0 / FS
    om = np.sqrt(w2)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        gopen = -1e9
        for j in range(ns):
            gmin = 1e9
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
                if G[j, k] < gmin:
                    gmin = G[j, k]
            if gmin > gopen:
                gopen = gmin
            for k in range(1, K_):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut; out_g[n] = gopen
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
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K_):
                    fi += Fgrid[i, j, k] * pr[j, k]
            a = fi - 2.0 * zeta * om[i] * qd[i] - w2[i] * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
        out_q0[n] = q[0]
    return 0


def simulate3d(model, ps, kern, dur=0.3, rise=0.02, flow=None, zeta=None, ps_t=None, fmax=None, stiff_scale=1.0,
               dx0=0.0, turbf=0.0, seed=0):
    """folds3d.run's arguments (r5), on the calculator's tube (kern from kernels())."""
    g = model["g"]
    n = int(dur * FS)
    if ps_t is None:
        t = np.arange(n) / FS
        ps_t = ps * np.clip(t / rise, 0, 1)
    fl = dict(F.FLOW); fl.update(flow or {})
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    sel = np.arange(len(model["freqs"])) if fmax is None else np.where(model["freqs"] <= fmax)[0]
    w2 = stiff_scale * (2 * np.pi * model["freqs"][sel]) ** 2
    U = np.zeros(n); gm = np.zeros(n); q0 = np.zeros(n)
    noise = np.random.default_rng(seed).standard_normal((n, model["PhiX"].shape[0]))
    inc = np.convolve(ps_t, kern["tl"])[:n] if kern["Zs"] > 0 else 0.5 * ps_t
    _run3d_hybrid(n, w2, g["zeta"] if zeta is None else zeta, np.ascontiguousarray(model["PhiX"][:, :, sel]),
                  np.ascontiguousarray(model["PhiZ"][:, :, sel]), np.ascontiguousarray(model["Fgrid"][sel]),
                  np.ascontiguousarray(model["ftop"][sel]), model["gx"] + dx0, model["gz"], model["w"], g["kc"],
                  np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, U, gm, q0,
                  float(turbf), noise)
    return dict(U=U, Uin=U, rad=sound(kern, U), g=np.c_[gm, gm], fs=FS, q0=q0)
