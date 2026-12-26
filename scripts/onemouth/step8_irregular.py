"""WORKPLAN Step 8 (decided 12-22, "Approve both"): his folds with 64 points along them, and their unsteadiness.

1. The folds: the ledger's r5 (cover08), the flow grid along the folds 64 points (n_inf 24, n_med 40) instead of 16
   (Step 8b: 16 was under-resolved, 64 settles). Built once to out/onemouth/r5_cover08_K64.npz.
2. The runner: the full pass at any step rate, warm-startable, with the jet's turbulent push on each strip (as
   hybrid._run3d_hybrid: strength x the jet's dynamic pressure, acting over the jet's region), the push a
   unit-variance noise low-passed at fc (its frequency range), so it means the same at 88.2 and 176.4 kHz.
3. Reading a run as his clip was read (Step 1): 3-cycle frames at every cycle, each harmonic's level; the frames'
   own unsteadiness by Step 1's method (second differences over non-overlapping frames, robust spread / sqrt 6);
   jitter and shimmer (detrended: second differences of the periods and the cycles' peak-to-peak flow).

    python scripts/onemouth/step8_irregular.py build
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.folds import solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
RHO = 1.14e-3
K64 = SCR / "r5_cover08_K64.npz"


def build():
    from prince_voice.onemouth import folds3d as F3
    z = np.load(SCR / "r5_cover08.npz"); g = json.loads(str(z["g"]))
    g.update(n_inf=24, n_med=40)
    t0 = time.time()
    M = F3.build(g); gg = M.pop("g")
    np.savez(K64, g=json.dumps(gg), **M)
    print("built", K64, round(time.time() - t0), "s", M["PhiX"].shape)


def load_k64():
    if not K64.exists():
        build()
    z = np.load(K64)
    M = {k: z[k] for k in z.files if k != "g"}
    M["g"] = json.loads(str(z["g"])); M["w"] = float(M["w"])
    return M


@njit(cache=True)
def _run_t(nsamp, dt, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow, q, qd,
           out_U, turbf, noise, out_A, sfac):
    """step7_fast_full._run with the jet's turbulent push (folds3d._run3d's lines), and the open area out_A (the
    strips' narrowest areas summed: the engine's constriction for its aspiration source); sfac: the stiffness x this
    at each sample (a pitch contour)."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    om = np.sqrt(w2)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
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
            a = fi - 2.0 * zeta * om[i] * sq * qd[i] - w2[i] * sf * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
    return 0


def make_noise(n, ns, fs, fc, seed):
    """Unit-variance noise per strip, low-passed at fc (2nd order), so its spectrum below fc is the same at any step
    rate."""
    from scipy.signal import butter, sosfilt
    e = np.random.default_rng(seed).standard_normal((n + 2000, ns))
    if fc is not None and fc < 0.45 * fs:
        sos = butter(2, fc, fs=fs, output="sos")
        e = sosfilt(sos, e, axis=0)
    e = e[2000:]
    return np.ascontiguousarray(e / e.std(0, keepdims=True))


def run(M, ps, kern, stiff, dur, fs, zeta, dx0, state=None, turb=None, rise=0.02, area=False, sfac=None, env=None):
    """turb: (strength, fc, seed) or None. Returns the flow and the final fold state (and the open area)."""
    from prince_voice.onemouth import folds as F
    n = int(dur * fs)
    t = np.arange(n) / fs
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"]) ** 2
    nm = len(w2); ns = M["PhiX"].shape[0]
    q = np.zeros(nm) if state is None else state[0].copy()
    qd = np.zeros(nm) if state is None else state[1].copy()
    if env is not None:                       # the lungs' pressure over time (a breath: rise, hold, fall)
        inc = np.convolve(ps * np.asarray(env[:n], float), kern["tl"])[:n]
    elif state is None:
        inc = np.convolve(ps * np.clip(t / rise, 0, 1), kern["tl"])[:n]
    else:
        inc = np.full(n, float(np.sum(kern["tl"])) * ps)
    if turb is None or turb[0] == 0:
        tf, noise = 0.0, np.zeros((n, ns))
    else:
        tf, noise = float(turb[0]), make_noise(n, ns, fs, turb[1], turb[2])
    U = np.zeros(n); A = np.zeros(n)
    _run_t(n, 1.0 / fs, w2, zeta, np.ascontiguousarray(M["PhiX"]), np.ascontiguousarray(M["PhiZ"]),
           np.ascontiguousarray(M["Fgrid"]), np.ascontiguousarray(M["ftop"]), M["gx"] + dx0, M["gz"], M["w"],
           M["g"]["kc"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U,
           tf, noise, A, np.ones(n) if sfac is None else np.ascontiguousarray(sfac[:n], float))
    return (U, (q, qd), A) if area else (U, (q, qd))


def cycles(U, fs, f0):
    """Cycle starts: the flow's minima, one per period (searched within +-30 % of the expected period)."""
    T = fs / f0
    i = int(np.argmin(U[:int(T)]))
    marks = [i]
    while True:
        a = int(marks[-1] + 0.7 * T); b = int(marks[-1] + 1.3 * T)
        if b >= len(U):
            break
        marks.append(a + int(np.argmin(U[a:b])))
    return np.array(marks)


def frames(U, fs, f0, K, tail):
    """3-cycle frames at every cycle over the last `tail` seconds: each harmonic's level (dB), the periods (s), each
    cycle's peak-to-peak flow."""
    import step7_folds_fisher as FF
    seg = U[-int(tail * fs):]
    mk = cycles(seg, fs, f0)
    levels = []
    for i in range(len(mk) - 3):
        a, b = mk[i], mk[i + 3]
        w = seg[:b]
        f = 3 * fs / (b - a)
        amp = FF._amps(w, fs, f, K, tail=(b - a) / fs)
        levels.append(20 * np.log10(np.maximum(amp, 1e-30)))
    per = np.diff(mk) / fs
    p2p = np.array([np.ptp(seg[mk[i]:mk[i + 1]]) for i in range(len(mk) - 1)])
    return np.array(levels), per, p2p


def unsteadiness(levels, per, p2p, ncyc=3):
    """Step 1's frame unsteadiness per harmonic (second differences over non-overlapping frames, robust spread /
    sqrt 6), and detrended jitter (%) and shimmer (dB) from second differences of the periods and peak flows."""
    vals = []
    for ph in range(ncyc):
        L = levels[ph::ncyc]
        if len(L) >= 3:
            vals.append(L[:-2] - 2 * L[1:-1] + L[2:])
    d2 = np.vstack(vals)
    sig_irr = np.median(np.abs(d2 - np.median(d2, 0)), 0) * 1.4826 / np.sqrt(6)
    dT = per[:-2] - 2 * per[1:-1] + per[2:]
    jit = float(np.mean(np.abs(dT)) / np.sqrt(6) * np.sqrt(2) / np.mean(per) * 100)
    dA = 20 * np.log10(p2p)
    dA2 = dA[:-2] - 2 * dA[1:-1] + dA[2:]
    shim = float(np.mean(np.abs(dA2)) / np.sqrt(6) * np.sqrt(2))
    return sig_irr, jit, shim


if __name__ == "__main__":
    if sys.argv[1:2] == ["build"]:
        build()


# ---------------------------------------------------------------- the model's ũ read exactly as his clip was
_HC = {}


def _hkey(th, shape, tag):
    sh = th.shapes[shape]
    return (tag, shape, tuple(round(float(v), 12) for v in th.shared.values()),
            tuple(np.round(np.asarray(sh["c"], float), 12)), round(float(sh["velum"]), 12))


def radiate(U, fs, model, th, shape, sr_out=48000, tilt=None):
    """The radiated sound of the flow U through the shape's tube (the calculator's complex transfer, plus the mic's
    tilt), at sr_out."""
    from scipy import signal
    from prince_voice.onemouth import identify as I
    n = len(U)
    F = np.fft.rfftfreq(n, 1 / fs)
    fg = np.linspace(20.0, min(0.5 * sr_out, 24000.0), 3000)
    fr, fn = model.T[shape]
    key = _hkey(th, shape, ("voice", sr_out))
    if key not in _HC:
        _HC[key] = I.build_tract(model.SC, fr, fn, fg, th, shape, model.grain, model.form,
                                 sub="tree").build().voiced()["H_tube"]
    H = _HC[key]
    tilt = th.shared.get("mic_tilt", 0.0) if tilt is None else tilt
    H = H * 10 ** (I.mic_db(fg, tilt) / 20)
    Hf = np.interp(F, fg, H.real, left=0, right=0) + 1j * np.interp(F, fg, H.imag, left=0, right=0)
    p = np.fft.irfft(np.fft.rfft(U - U.mean()) * Hf, n)
    if int(sr_out) == int(fs):
        return p
    g = np.gcd(int(fs), int(sr_out))
    return signal.resample_poly(p, int(sr_out) // g, int(fs) // g)


def aspiration(U, A, fs, model, th, shape, asp_db, seed, sr_out=48000, tilt=None):
    """The engine's aspiration source (TdsModel::calcNoiseSources), scaled to his size as the ledger's hiss rule:
    a pressure source in series with the tube 1.5 cm x size above the folds, strength gain |v| v^2 sqrt(A) (Stevens;
    v = U / A, the open area's mean speed), gain 1e-6 x 10^(asp_db / 20), white noise through a 2nd-order low-pass
    (Q 1/sqrt 2) at 10 kHz / size. Its sound at the microphone, at sr_out."""
    from scipy import signal
    from prince_voice.onemouth import identify as I, calc as K
    s = float(np.exp(th.shared["scale"]))
    n = len(U)
    fc = min(10000.0 / s, 0.45 * fs)
    sos = signal.butter(2, fc, fs=fs, output="sos")
    e = signal.sosfilt(sos, np.random.default_rng(seed).standard_normal(n + 4000))[4000:]
    e /= e.std()
    with np.errstate(divide="ignore", invalid="ignore"):
        v = np.where(A > 1e-9, U / A, 0.0)
    src = 1e-6 * 10 ** (asp_db / 20) * np.abs(v) * v * v * np.sqrt(np.maximum(A, 0.0)) * e
    F = np.fft.rfftfreq(n, 1 / fs)
    fg = np.linspace(20.0, min(0.5 * sr_out, 24000.0), 3000)
    fr, fn = model.T[shape]
    key = _hkey(th, shape, ("asp", sr_out))
    if key not in _HC:
        T = I.build_tract(model.SC, fr, fn, fg, th, shape, model.grain, model.form, sub="tree")
        T.tube.kids.append((1.5 * s, K.Source(name="asp")))
        _HC[key] = T.build().noise("asp")["H"]
    H = _HC[key]
    tilt = th.shared.get("mic_tilt", 0.0) if tilt is None else tilt
    H = H * 10 ** (I.mic_db(fg, tilt) / 20)
    Hf = np.interp(F, fg, H.real, left=0, right=0) + 1j * np.interp(F, fg, H.imag, left=0, right=0)
    p = np.fft.irfft(np.fft.rfft(src) * Hf, n)
    if int(sr_out) == int(fs):
        return p
    g = np.gcd(int(fs), int(sr_out))
    return signal.resample_poly(p, int(sr_out) // g, int(fs) // g)


def background(n, sr, seed):
    """Noise with his pause's spectrum and level (as the engine fake's)."""
    from scipy import signal
    from prince_voice.onemouth import clip as C
    x, sr0, _ = C.load()
    pz = x[int(C.PAUSE[0] * sr0):int(C.PAUSE[1] * sr0)]
    f_w, P = signal.welch(pz, sr0, nperseg=1024)
    rng = np.random.default_rng(seed)
    Wf = np.fft.rfft(rng.normal(0, 1, n)); frq = np.fft.rfftfreq(n, 1 / sr)
    nz = np.fft.irfft(Wf * np.sqrt(np.interp(frq, f_w, P)), n)
    return nz * np.sqrt(np.mean(pz ** 2)) / np.sqrt(np.mean(nz ** 2)), x, sr0


def his_level(x, sr, seg=(0.61, 0.73)):
    return float(np.sqrt(np.mean(x[int(seg[0] * sr):int(seg[1] * sr)] ** 2)))


def read_like_his(p, sr, seed=5, room=None, codec=None, tag="m"):
    """p (his level not yet set): his ũ's level, his background after it (and a pause of background alone), Step 1's
    pipeline. Returns the frames' unsteadiness by band, jitter, shimmer, and the frames."""
    import step1_errorbars as S1
    pause = 0.30
    nz, x, sr0 = background(len(p) + int(pause * sr), sr, seed)
    y = np.r_[p, np.zeros(int(pause * sr))]
    y *= his_level(x, sr0) / np.sqrt(np.mean(p ** 2))
    if room is not None:
        from scipy import signal
        import step7_confounds as CF
        y = signal.fftconvolve(y, CF.room_ir(sr, room, 0.3, seed=107))[:len(y)]
    xx = y + nz
    if codec is not None:
        import step6_measure as S6
        xx, _ = S6._codec_roundtrip(xx, sr, codec, f"step8_irr_{tag}", channels=2)
    dur = len(p) / sr
    res = S1.pipeline(xx, sr, pause=(dur + 0.03, dur + pause - 0.01), segs=[("ũ", 0.0, dur)])
    return summarize(res["frames"], res["marksA"], xx, sr, 0.0, dur)


BANDS = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8001)]


def summarize(frames, marks, x, sr, a, b, edge=0.02):
    """Step 1's frame unsteadiness per band (second differences over non-overlapping 3-cycle frames, robust spread /
    sqrt 6), detrended jitter (%) and shimmer (dB) from the cycle marks and each cycle's peak-to-peak level."""
    import warnings
    fr = [f for f in frames if a + edge <= f["t"] <= b - edge]
    K = min(f["K"] for f in fr)
    f0 = float(np.median([f["f"] for f in fr]))
    vals = []
    for ph in range(3):
        sub = fr[ph::3]
        L = np.array([20 * np.log10(np.maximum(f["amp"][:K], 1e-30)) for f in sub])
        Fl = np.array([f["floor"][:K] for f in sub])
        d2 = L[:-2] - 2 * L[1:-1] + L[2:]
        d2[Fl[:-2] | Fl[1:-1] | Fl[2:]] = np.nan
        vals.append(d2)
    d2 = np.vstack(vals)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        s = np.nanmedian(np.abs(d2 - np.nanmedian(d2, 0)), 0) * 1.4826 / np.sqrt(6)
    s = np.where(np.sum(np.isfinite(d2), 0) >= 3, s, np.nan)
    fk = np.arange(1, K + 1) * f0
    by = {}
    for lo, hi in BANDS:
        m = (fk >= lo) & (fk < hi) & np.isfinite(s)
        by[f"{lo}-{hi}"] = float(np.median(s[m])) if m.any() else None
    mk = np.asarray(marks); mk = mk[(mk >= a) & (mk <= b)]
    per = np.diff(mk); ok = (per > 0.5 / f0) & (per < 1.5 / f0)
    p = per[ok]
    dT = p[:-2] - 2 * p[1:-1] + p[2:]
    jit = float(np.mean(np.abs(dT)) / np.sqrt(6) * np.sqrt(2) / np.mean(p) * 100)
    i0 = (mk * sr).astype(int)
    p2p = np.array([np.ptp(x[i0[i]:i0[i + 1]]) for i in range(len(i0) - 1)])[ok]
    dA = 20 * np.log10(np.maximum(p2p, 1e-12)); dA2 = dA[:-2] - 2 * dA[1:-1] + dA[2:]
    shim = float(np.mean(np.abs(dA2)) / np.sqrt(6) * np.sqrt(2))
    return dict(frames=len(fr), f0=f0, jitter_pct=jit, shimmer_dB=shim, unsteadiness_db=by)


def his_stats(st):
    """Stretch st of his clip read by the same summary (Step 1's frames and marks of his clip); his_u for st 6."""
    from prince_voice.onemouth import clip as C
    z = np.load(OUT / "step1_clip.npz")
    x, sr, _ = C.load()
    lab, a, b = C.SEGMENTS[int(st)]
    frames = [dict(t=z["t"][j], f=z["f"][j], K=int(z["K"][j]), amp=z["amp"][j], floor=z["floor"][j])
              for j in np.where(z["seg"] == int(st))[0]]
    return summarize(frames, z["marks_praat"], x, sr, a, b, edge=0.0)


def his_u():
    """His ũ read by the same summary (Step 1's frames and marks of his clip)."""
    from prince_voice.onemouth import clip as C
    z = np.load(OUT / "step1_clip.npz")
    x, sr, _ = C.load()
    lab, a, b = C.SEGMENTS[6]
    frames = [dict(t=z["t"][j], f=z["f"][j], K=int(z["K"][j]), amp=z["amp"][j], floor=z["floor"][j])
              for j in np.where(z["seg"] == 6)[0]]
    return summarize(frames, z["marks_praat"], x, sr, a, b, edge=0.0)


# ---------------------------------------------------------------- calibration: the push's strength and range
MOUTHS = ("fake", "ledger")


def mouth(which):
    """The tube and folds the calibration runs on: the Step 8b fake's true ũ mouth and folds, or the template ũ with
    the ledger's folds."""
    import step8_folds as S
    model, th = S._setup()
    if which == "fake":
        rng = np.random.default_rng(3)
        x = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
        F = np.array(S.F_TRUE)
    else:
        x = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]
        F = np.array(S.F_LEDGER)
    snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
    return model, snd.with_x(x), F, snd.stiff0[3]


def calib_job(args):
    which, turbf, fc, seed, chain = args[:5]
    asp_dbs = args[5] if len(args) > 5 else [None]
    import step8_folds as S
    t0 = time.time()
    model, thx, F, stiff0 = mouth(which)
    fs = S.FS_JUDGE
    kern = S.kernels(model, thx, "6_ũ", fs)
    s_f = float(np.exp(F[0])); M = S.scale_folds(load_k64(), s_f)
    ps, zeta, dx0 = S.PS0 * np.exp(F[1]), float(np.exp(F[3])), float(F[2])
    r = S.frame_flow(M, kern, ps, stiff0 * s_f ** 2, zeta, dx0, None, 265.8, 32, fs)
    if r is None:
        return [dict(which=which, turbf=turbf, fc=fc, seed=seed, error="no steady pitch")]
    U, _, A = run(M, ps, kern, r["stiff"], 1.3, fs, zeta, dx0, turb=(turbf, fc, seed), area=True)
    i0 = int(0.3 * fs)
    p = radiate(U[i0:], fs, model, thx, "6_ũ")
    outs = []
    for asp_db in asp_dbs:
        pa = p if asp_db is None else p + aspiration(U[i0:], A[i0:], fs, model, thx, "6_ũ", asp_db, seed + 7)
        out = dict(which=which, turbf=turbf, fc=fc, seed=seed, asp_db=asp_db, stiff=r["stiff"])
        if asp_db is not None:
            out["asp_to_voice_db"] = float(20 * np.log10(np.std(pa - p) / np.std(p)))
        out["plain"] = read_like_his(pa, 48000, seed=seed + 100)
        if chain:
            out["room15_codec64"] = read_like_his(pa, 48000, seed=seed + 100, room=15.0, codec="64k",
                                                  tag=f"{which}_{turbf}_{fc}_{seed}_{asp_db}")
        out["seconds"] = round(time.time() - t0)
        print("RESULT", json.dumps(out), flush=True)
        outs.append(out)
    return outs


def calib(grid, workers, name):
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        res = [o for oo in pool.map(calib_job, grid, chunksize=1) for o in (oo if isinstance(oo, list) else [oo])]
    his = his_u()
    (OUT / f"step8_irregular_{name}.json").write_text(json.dumps(dict(his=his, runs=res), indent=1))


if __name__ == "__main__" and sys.argv[1:2] == ["calib1"]:
    grid = [(w, 0.0, None, 1, True) for w in MOUTHS]
    grid += [(w, t, fc, 1, fc == 20000) for w in MOUTHS for t in (0.3, 1.0, 3.0, 10.0) for fc in (500, 2000, 20000)]
    calib(grid, int(sys.argv[2]), "calib1")



# ---------------------------------------------------------------- the ũ as the mouth makes it (his pitch contour)
def render(model, th, shape, x, F, frames, stiffs, states0, t_a, t_b, fs=176400.0, turb=None, asp_db=None, seed=1,
           sr_out=48000):
    """The candidate's ũ from t_a to t_b (s, his clip's time): its folds (64-point) from frame 0's settled state, the
    stiffness following the frames' tuned stiffness (log-interpolated between his frames' times, held beyond), so
    its pitch follows his; the tube's sound (and its breath noise), at sr_out. Returns the sound and its first
    sample's time."""
    import step8_folds as S
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    thx = th.copy(); thx.shapes = dict(th.shapes); thx.shapes[shape] = dict(c=np.asarray(x[:8], float), velum=float(x[8]))
    kern = S.kernels(model, thx, shape, fs)
    pre = 0.05
    n = int((t_b - t_a + pre) * fs)
    t = t_a - pre + np.arange(n) / fs
    tf = np.array([f["t"] for f in frames])
    sfac = np.exp(np.interp(t, tf, np.log(stiffs))) / stiffs[0]
    U, _, A = run(M, S.PS0 * push, kern, stiffs[0], n / fs, fs, zeta, dx0, state=states0, turb=turb, area=True,
                  sfac=sfac)
    i0 = int(pre * fs)
    p = radiate(U, fs, model, thx, shape, sr_out=sr_out)
    if asp_db is not None:
        p = p + aspiration(U, A, fs, model, thx, shape, asp_db, seed + 7, sr_out=sr_out)
    j0 = int(round(pre * sr_out))
    return p[j0:], t_a



# ---------------------------------------------------------------- a survivor's unsteadiness, fitted to his
U_SEG = (0.61, 0.73)          # his ũ (Step 1's segment)
U_STATS = ["jitter_pct", "shimmer_dB", "0-1000", "1000-2000", "2000-4000", "4000-8001"]


def read_segment(p, t0, sr, seed, chain, a=U_SEG[0], b=U_SEG[1], tag="seg"):
    """The rendered sound (starting at his clip's time t0) at his ũ's level, after 1 s of his background alone (the
    pause the pipeline reads it from; the codec aligns on it) and before 0.3 s more, through the room and codec if
    chain, read by Step 1's pipeline; the frames inside his ũ's own span summarized as his."""
    import step1_errorbars as S1
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * sr), int(tail * sr)
    nz, x, sr0 = background(nl + len(p) + nt, sr, seed)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    ia, ib = nl + int((a - t0) * sr), nl + int((b - t0) * sr)
    y *= his_level(x, sr0, (a, b)) / np.sqrt(np.mean(y[ia:ib] ** 2))    # his level in the same stretch (12-26)
    if chain:
        from scipy import signal
        import step7_confounds as CF
        import step6_measure as S6
        y = signal.fftconvolve(y, CF.room_ir(sr, 15.0, 0.3, seed=107))[:len(y)]
        xx, _ = S6._codec_roundtrip(y + nz, sr, "64k", f"step8_seg_{tag}_{seed}", channels=2)
    else:
        xx = y + nz
    dur = len(p) / sr
    res = S1.pipeline(xx, sr, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + dur)])
    return summarize(res["frames"], res["marksA"], xx, sr, lead + a - t0, lead + b - t0, edge=0.0)


def stats_vec(sm):
    return np.array([sm["jitter_pct"], sm["shimmer_dB"]] + [sm["unsteadiness_db"][k] or np.nan for k in
                                                            ("0-1000", "1000-2000", "2000-4000", "4000-8001")])


class Survivor:
    """A survivor of round 1 (its anatomy, folds and ũ shape), ready to render its ũ along his pitch."""

    def __init__(self, mode, anat, F, x, start=None):
        """start: the folds as they settled in the game's search (per frame), to continue the same vibration."""
        import step8_folds as S
        import step8_game as G
        from step7_game_lf import SH
        self.model, th = G._model(mode)
        self.th = th.copy()
        for k, v in zip(SH, anat):
            self.th.shared[k] = float(v)
        self.F, self.x = np.asarray(F, float), np.asarray(x, float)
        snd = S.Sound(self.model, self.th, "6", S.widened(self.model, "6"), S.stiff_start(self.model, "6"))
        r = snd.flow(self.x, self.F, S.FS_JUDGE, start=start)
        self.kick = 1.0
        if r is None:      # folds that keep going but do not start by themselves at this push: started firmer
            for kick in (1.3, 1.6, 2.0):
                Fk = self.F.copy(); Fk[1] += np.log(kick)
                rk = snd.flow(self.x, Fk, S.FS_JUDGE)
                if rk is not None:
                    r = snd.flow(self.x, self.F, S.FS_JUDGE, start=rk[1]); self.kick = kick
                    if r is not None:
                        break
        r = snd.flow(self.x, self.F, S.FS_JUDGE, start=r[1])
        self.frames = self.model.data["6"]["frames"]
        self.states0 = r[1][0][0]
        self.stiffs = np.array([st[1] for st in r[1]])
        self.L = r[0]
        res, _ = snd.resid(self.L, self.x)
        self.chi2 = float(res @ res)          # its misfit on the clip's ũ (the game's, steady, 176.4 kHz)

    def render(self, turb, asp_db, seed, t_a=U_SEG[0] - 0.05, t_b=U_SEG[1] + 0.05):
        return render(self.model, self.th, "6_ũ", self.x, self.F, self.frames, self.stiffs, self.states0, t_a, t_b,
                      turb=turb, asp_db=asp_db, seed=seed)

    def stats(self, turb, asp_db, seeds, chain=True):
        out = []
        for sd in seeds:
            tb = None if turb is None or turb[0] == 0 else (turb[0], turb[1], sd)   # each render its own turbulence
            p, t0 = self.render(tb, asp_db, sd)
            out.append(stats_vec(read_segment(p, t0, 48000, sd + 300, chain, tag=f"{id(self)}")))
        return np.array(out)


def unsteadiness_misfit(S_model, his):
    """His statistics against the candidate's (mean over renders), each in the spread of the candidate's own renders
    (a ũ as short as his)."""
    m = np.nanmean(S_model, 0); sd = np.nanstd(S_model, 0, ddof=1)
    z = (np.asarray(his) - m) / np.maximum(sd, 1e-3)
    return float(np.nansum(z ** 2)), m, sd, z



U_GRID = [(0.0, None, None)] + [(t, fc, a) for t in (0.1, 0.3, 1.0) for fc in (500, 2000) for a in (None, -30.0, -22.0)] \
    + [(0.0, None, -30.0), (0.0, None, -22.0)]


def fit_unsteadiness(sv, his=None, grid=None, seeds=(1, 2, 3, 4), chain=True, log=print):
    """The survivor's push strength, push range and breath noise: the grid point whose renders' statistics (jitter,
    shimmer, frame unsteadiness by band; read through the room and codec as his clip was) are closest to his, each
    in the spread of the candidate's own renders."""
    his = stats_vec(his_u()) if his is None else np.asarray(his, float)
    rows = []
    for (t, fc, a) in (grid or U_GRID):
        Sm = sv.stats(None if t == 0 else (t, fc, 0), a, list(seeds), chain=chain)
        c, m, sd, z = unsteadiness_misfit(Sm, his)
        rows.append(dict(push=t, fc=fc, breath_db=a, misfit=c, mean=m.tolist(), sd=sd.tolist(), z=z.tolist()))
        if log:
            log(f"   push {t} to {fc} Hz, breath {a}: misfit {c:.1f}  mean {np.round(m, 2).tolist()}")
    rows.sort(key=lambda r: r["misfit"])
    return dict(his=his.tolist(), stats=U_STATS, grid=rows, best=rows[0])



def render_breath(sv, dur_hold=0.35, turb=None, asp_db=None, seed=1, fs=176400.0, sr_out=48000, rise=0.02, fall=0.04):
    """A survivor's ũ as one breath, from rest: the lungs' pressure rises over `rise` s, holds, and falls over `fall`
    s; the folds start by themselves; the pitch follows his ũ's frames (held for dur_hold s before the first and after
    the last). Nothing done to the sound after the mouth makes it."""
    import step8_folds as S
    F, x = sv.F, sv.x
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    thx = sv.th.copy(); thx.shapes = dict(sv.th.shapes)
    thx.shapes["6_ũ"] = dict(c=np.asarray(x[:8], float), velum=float(x[8]))
    kern = S.kernels(sv.model, thx, "6_ũ", fs)
    tf = np.array([f["t"] for f in sv.frames])
    t_a, t_b = tf[0] - dur_hold, tf[-1] + dur_hold
    tail = 0.06
    n = int((t_b - t_a + tail) * fs)
    tt = np.arange(n) / fs
    sfac = np.exp(np.interp(t_a + tt, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    T = t_b - t_a
    kick = getattr(sv, "kick", 1.0)    # a firmer start (the lungs' pressure x kick, easing to 1 over ~40 ms)
    env = np.clip(tt / rise, 0, 1) * np.clip((T - tt) / fall, 0, 1) * (1 + (kick - 1) * np.exp(-tt / 0.04))
    U, _, A = run(M, S.PS0 * push, kern, sv.stiffs[0], n / fs, fs, zeta, dx0, state=None, turb=turb, area=True,
                  sfac=sfac, env=env)
    p = radiate(U, fs, sv.model, thx, "6_ũ", sr_out=sr_out)
    if asp_db is not None:
        p = p + aspiration(U, A, fs, sv.model, thx, "6_ũ", asp_db, seed + 7, sr_out=sr_out)
    return p, U
