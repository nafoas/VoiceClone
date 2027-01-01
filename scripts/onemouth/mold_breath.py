"""The breath's missing physics (docs/MOLD_PILOT2.md, B; Da Boss 01-01, "build this"): three parts, each an option of
the box (MOLD_BREATH, a comma list; unset: the box exactly as before).

  onset: the jet's noise starts only above a critical Reynolds number. Flanagan and Cherry's (1969) source grows as
         Re^2 - Re_c^2 above it; here that onset, (1 - Re_c^2 / Re^2) for Re > Re_c, multiplies the engine's own
         Stevens strength law (|v| v^2 sqrt(A)), which it equals far above the onset. Re = U / (L nu), the slit's.
         New number: lg_rec (log10 of Re_c).
  jet:   the noise's spectrum follows the jet where it meets the tissue above the folds, at the noise source's place
         (x = 1.5 cm x size, step8_irregular.aspiration). A plane jet leaving the slit (width h = A / L, speed
         v = U / A) spreads to b = h + SPREAD x and slows to u = v sqrt(h / b) (its momentum flux kept); its eddies
         there set the corner St u / b. The engine's spectrum shape (white noise through a 2nd-order low-pass) is
         kept; its corner now moves with the flow, sample by sample (a bank of low-passes on the same noise, the
         two nearest blended). New number: lg_st (log10 of the Strouhal number).
  open:  the noise heard through the open glottis. The box's breath transfer is the tube's with the folds shut (no
         flow at the glottis), which is right for the part of the noise that leaves through the mouth, but the noise's
         pressure also reaches the folds, and while they are open it drives a flow through them. Now that pressure
         wave enters the folds' simulation (the tube's response to the source with the glottis end matched, so the
         tube's echoes of it are the simulation's own), and the sound is, by superposition, the tube driven by the
         true glottal flow plus the source with no flow at the glottis (the old breath transfer). No new number.
"""
import os
import sys
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from prince_voice.onemouth.folds import solve_glottis, strip_pressures, RHO, MU
from prince_voice.onemouth.hybrid import _conv_at

OPTS = frozenset(x.strip() for x in os.environ.get("MOLD_BREATH", "").split(",") if x.strip())
assert OPTS <= {"onset", "jet", "open"}, OPTS
NU = MU / RHO                  # cm2/s
X_SRC = 1.5                    # cm x size: the noise source above the folds (step8_irregular.aspiration)
SPREAD = 0.2                   # a plane turbulent jet's width grows ~0.2 per unit distance (half-velocity
                               # half-width ~0.1 x: Gutmark and Wygnanski 1976)
K_BANK = 56                    # low-passes in the bank, from F_LO to 0.45 fs (about a fifth of an octave apart)
F_LO = 50.0
KB_KEEP = 1e-4                 # the noise's wave kept until 1e-4 of its energy is left (D7: 15 ms; the rest lies
                               # 40 dB down, far under his chain's noise)


def new_numbers():
    """The box's new numbers for the options on (name, lo, hi)."""
    out = []
    if "onset" in OPTS:
        out.append(("lg_rec", float(np.log10(100.0)), float(np.log10(4000.0))))
    if "jet" in OPTS:
        out.append(("lg_st", float(np.log10(0.03)), float(np.log10(1.0))))
    return out


def fold_length(M):
    """The folds' length along the glottis (cm): the strips' count x their width."""
    return float(M["PhiX"].shape[0] * float(M["w"]))


# ---- the noise ----------------------------------------------------------------------------------------------------
def white(n, seed):
    return np.random.default_rng(seed).standard_normal(n + 4000)


def fixed(n, fs, s, seed):
    """The engine's noise exactly (mold_box._asp_source): a 2nd-order low-pass at 10 kHz / size, unit variance."""
    from scipy import signal
    fc = min(10000.0 / s, 0.45 * fs)
    sos = signal.butter(2, fc, fs=fs, output="sos")
    e = signal.sosfilt(sos, white(n, seed))[4000:]
    return e / e.std()


def bank(n, fs, seed):
    """The same white noise through K_BANK low-passes (2nd order, the engine's shape), each at unit variance (the
    strength law sets the power; the corner only shares it out). Returns log F0, log step, E (K, n)."""
    from scipy import signal
    F = np.geomspace(F_LO, 0.45 * fs, K_BANK)
    w = white(n, seed)
    E = np.empty((K_BANK, n))
    for k, fc in enumerate(F):
        e = signal.sosfilt(signal.butter(2, fc, fs=fs, output="sos"), w)[4000:]
        E[k] = e / e.std()
    return float(np.log(F[0])), float(np.log(F[1] / F[0])), np.ascontiguousarray(E)


@njit(cache=True)
def _pn(Ut, At, n, g0, Lf, rec2, st, xb, E, lF0, lrat):
    """The source's pressure at sample n from the flow Ut and open area At."""
    if At <= 1e-9:
        return 0.0
    v = Ut / At
    s0 = g0 * abs(v) * v * v * np.sqrt(At)
    if rec2 > 0.0:
        Re = abs(Ut) / (Lf * (1.81e-4 / 1.14e-3))
        if Re <= 0.0:
            return 0.0
        f = 1.0 - rec2 / (Re * Re)
        if f <= 0.0:
            return 0.0
        s0 *= f
    if st > 0.0:
        h = At / Lf
        b = h + xb
        u = abs(v) * np.sqrt(h / b)
        fc = st * u / b
        K = E.shape[0]
        li = (np.log(max(fc, 1e-3)) - lF0) / lrat
        if li < 0.0:
            li = 0.0
        if li > K - 1.000001:
            li = K - 1.000001
        i = int(li)
        w = li - i
        e = (1.0 - w) * E[i, n] + w * E[i + 1, n]
    else:
        e = E[0, n]
    return s0 * e


@njit(cache=True)
def _pn_all(U, A, g0, Lf, rec2, st, xb, E, lF0, lrat, out):
    for n in range(U.shape[0]):
        out[n] = _pn(U[n], A[n], n, g0, Lf, rec2, st, xb, E, lF0, lrat)
    return 0


def params(v, fs, s, n, seed, M):
    """The source's settings for one sound: v the box's settings by name, s the anatomy's scale."""
    g0 = 1e-6 * 10 ** (float(v["asp_db"]) / 20)
    rec2 = float(10 ** v["lg_rec"]) ** 2 if "onset" in OPTS else 0.0
    st = float(10 ** v["lg_st"]) if "jet" in OPTS else 0.0
    if st > 0:
        lF0, lrat, E = bank(n, fs, seed)
    else:
        lF0, lrat, E = 0.0, 1.0, np.ascontiguousarray(fixed(n, fs, s, seed)[None, :])
    return dict(g0=g0, Lf=fold_length(M), rec2=rec2, st=st, xb=SPREAD * X_SRC * s, E=E, lF0=lF0, lrat=lrat)


def source(U, A, P):
    """The source's pressure from a finished simulation (onset and jet without open)."""
    out = np.zeros(len(U))
    _pn_all(np.ascontiguousarray(U, float), np.ascontiguousarray(A, float), P["g0"], P["Lf"], P["rec2"], P["st"],
            P["xb"], P["E"], P["lF0"], P["lrat"], out)
    return out


# ---- open: the noise's path to the folds ----------------------------------------------------------------------------
def asp_parts(model, th, shape, fg):
    """mold_box.asp_transfer's transfer H (the same solve), and the noise's pressure at the shut glottis's end
    P_g and the tube's impedance there Z_up (seen from the glottis, the source shorted), and the tube's own
    impedance at its first section Ze, all per unit source on fg."""
    from prince_voice.onemouth import identify as I, calc as K, hybrid as Hy
    s = float(np.exp(th.shared["scale"]))
    fr, fn = model.T[shape]
    T = I.build_tract(model.SC, fr, fn, fg, th, shape, model.grain, model.form, sub="tree")
    T.tube.kids.append((1.5 * s, K.Source(name="asp")))
    T.build()
    net = T.net
    U, (P1, f1, w1), (P2, f2, w2) = net.gap_solve(net.sources["asp"], np.ones(len(T.w), complex))
    flows = {k: f1.get(k, 0.0) + f2.get(k, 0.0) for k in set(f1) | set(f2)}      # calc.Tract.noise's own lines
    H = T._heard(flows, w1 + w2)
    ga = net.e_n[T.glottis][1]
    assert net.nm[ga] == 1, "the glottis's end is a plane wave's (the wide tube's modes start above it)"
    Pg = P1[ga] if ga in P1 else P2[ga]
    Y_up, _ = net.admittance(ga, T.glottis)
    assert np.ndim(Pg) == 1 and np.ndim(Y_up) == 1
    Ze = Hy.RHO * Hy.C / float(max(np.asarray(T.tube.A)[0], 1e-4))
    return H, np.asarray(Pg, complex), 1.0 / np.asarray(Y_up, complex), Ze


def incoming_kernel(fg, Pg, Zup, Ze, n, fs):
    """The noise's wave arriving at the glottis with the glottis end matched (the simulation's own echoes then do the
    rest): P_g Ze / (Z_up + Ze), as a causal kernel on the simulation's grid (n samples at fs)."""
    from prince_voice.onemouth import hybrid as Hy
    B = Pg * Ze / (Zup + Ze)
    fall = np.fft.rfftfreq(n, 1.0 / fs)
    win = Hy._window(fall, 20000.0, min(24000.0, float(fg[-1])))
    m = (fall >= fg[0]) & (fall <= fg[-1])
    R = np.zeros(len(fall), complex)
    R[m] = (np.interp(fall[m], fg, B.real) + 1j * np.interp(fall[m], fg, B.imag)) * win[m]
    return Hy._causal(R, n, keep=KB_KEEP)


@njit(cache=True)
def _run_tv_open(nsamp, dt, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, RU, rd, ZE, Zs, flow, q, qd,
                 out_U, turbf, noise, out_A, sfac, ka, wa, KB, kaA, waA, g0, Lf, rec2, st, xb, E, lF0, lrat, out_pn):
    """step8_moving_render._run_tv (its lines unchanged) with the breath noise's pressure wave arriving at the glottis
    (KB, the incoming kernels at the breath's key shapes, blended by kaA, waA): the source's pressure is made from
    each sample's flow and open area (_pn) and its history drives the wave."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0d = rd[0]
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    om = np.sqrt(w2)
    for n in range(nsamp):
        a = ka[n]; b = wa[n]
        if b < 1e-12:
            hu = _conv_at(RU[a], fu, n)
            r0u = RU[a, 0]; Ze = ZE[a]
        else:
            hu = (1.0 - b) * _conv_at(RU[a], fu, n) + b * _conv_at(RU[a + 1], fu, n)
            r0u = (1.0 - b) * RU[a, 0] + b * RU[a + 1, 0]; Ze = (1.0 - b) * ZE[a] + b * ZE[a + 1]
        aA = kaA[n]; bA = waA[n]
        if bA < 1e-12:
            hu += _conv_at(KB[aA], out_pn, n)
        else:
            hu += (1.0 - bA) * _conv_at(KB[aA], out_pn, n) + bA * _conv_at(KB[aA + 1], out_pn, n)
        Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for j in range(ns):
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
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
        out_U[n] = Ut
        At = 0.0
        for j in range(ns):
            At += laws[j, 5]
        out_A[n] = At
        out_pn[n] = _pn(Ut, At, n, g0, Lf, rec2, st, xb, E, lF0, lrat)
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


def run_open(M, ps, tube, stiff, n, fs, zeta, dx0, s_t, P, turb=None, env=None, sfac=None):
    """step8_moving_render.run_moving (the same setup) with the breath's wave at the glottis. Returns U, A, p_n."""
    import step8_irregular as I
    import step8_moving_render as MR
    from prince_voice.onemouth import folds as F
    RU, ZE, k0 = tube.kern()
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"]) ** 2
    nm = len(w2); ns = M["PhiX"].shape[0]
    q = np.zeros(nm); qd = np.zeros(nm)
    p_t = ps * np.exp(tube.mt.log_push(s_t)) * (1.0 if env is None else np.asarray(env[:n], float))
    inc = np.convolve(p_t, k0["tl"])[:n]
    if turb is None or turb[0] == 0:
        tf_, noise = 0.0, np.zeros((n, ns))
    else:
        tf_, noise = float(turb[0]), I.make_noise(n, ns, fs, turb[1], turb[2])
    ka, wa = MR.key_weights(s_t, tube.mt.nkey)
    kaA, waA = MR.key_weights(s_t, len(tube.s_asp))
    U = np.zeros(n); A = np.zeros(n); pn = np.zeros(n)
    _run_tv_open(n, 1.0 / fs, w2, zeta, np.ascontiguousarray(M["PhiX"]), np.ascontiguousarray(M["PhiZ"]),
                 np.ascontiguousarray(M["Fgrid"]), np.ascontiguousarray(M["ftop"]), M["gx"] + dx0, M["gz"], M["w"],
                 M["g"]["kc"], np.ascontiguousarray(inc), np.ascontiguousarray(RU), k0["rd"], ZE, k0["Zs"], fa, q, qd,
                 U, tf_, noise, A, np.ones(n) if sfac is None else np.ascontiguousarray(sfac[:n], float),
                 np.ascontiguousarray(ka), np.ascontiguousarray(wa), np.ascontiguousarray(tube.KB),
                 np.ascontiguousarray(kaA), np.ascontiguousarray(waA), P["g0"], P["Lf"], P["rec2"], P["st"], P["xb"],
                 P["E"], P["lF0"], P["lrat"], pn)
    return U, A, pn
