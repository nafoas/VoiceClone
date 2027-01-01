"""Can the box's tube make his ũ's harmonics? (docs/MOLD_PILOT2.md, C: the folds' diagnosis)

His ũ's harmonics fall very steeply (H2 10 dB under H1, H3 23, H4 35, then H5 back up at 30: a nasal zero near
1.07 kHz and a resonance near 1.33 kHz). The box's nearest mouths miss that fine structure and make up for it with
folds that never close (a nearly sinusoidal flow: H1-H2 19 dB, no strike). This asks the tube alone: a linear fit of
his 16 harmonic peaks (his long-term spectrum) by the tube's transfer at his harmonics (the box's own tube, at the
ũ's first shape) times a smooth source, flow harmonics S_1 = 0, S_k = -h12 - s log2(k/2) for k >= 2, the level free.

    python scripts/onemouth/mold_tubecap.py held      # the 9 tube numbers (8 widths, velum) in the box's ranges
    python scripts/onemouth/mold_tubecap.py free      # and the held anatomy (size, length, walls, nose, nostrils,
                                                      # sinus, mic tilt) free about B7's fit
    ... held_lf | free_lf                             # the source an LF pulse (Ra, Rk, Rg free) instead of smooth:
                                                      # a pulse's spectrum has the dips its open phase puts there
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

OUT = ROOT / "analysis/onemouth"
K = int(os.environ.get("TUBECAP_K", "16"))          # his harmonics fitted (24: to 6.4 kHz)
NB = int(os.environ.get("TUBECAP_BUMPS", "8"))        # the tube's width bumps (16: twice the box's grain)
F0 = 266.4
ANAT = [("scale", 0.5), ("length", 0.3), ("wall_m", 2.0), ("wall_b", 2.0), ("nose_A", 2.0), ("nostril_A", 2.0),
        ("sinus_V", 2.0), ("mic_tilt", 6.0)]          # each free by +- this about B7's fit (its own units)


def his_peaks(floor=False):
    """His harmonic peaks re H1 (dB); with floor, also which stand 10 dB over his background's peak there."""
    from scipy import signal
    import mold_texture as T
    import mold_gel as G
    f, P = signal.welch(T.his_span(), fs=48000, nperseg=4096)
    x = G.his()["x"]; fr = int(0.05 * 48000)
    E = [np.mean(x[i:i + fr] ** 2) for i in range(0, len(x) - fr, fr)]
    bg = np.concatenate([x[i * fr:(i + 1) * fr] for i in np.argsort(E)[:6]])
    _, Pb = signal.welch(bg, fs=48000, nperseg=4096)
    pk, ok = [], []
    for k in range(1, K + 1):
        m = (f > k * F0 - F0 / 4) & (f < k * F0 + F0 / 4)
        pk.append(10 * np.log10(P[m].max())); ok.append(10 * np.log10(P[m].max() / Pb[m].max()) > 10.0)
    pk = np.array(pk)
    return (pk - pk[0], np.array(ok)) if floor else pk - pk[0]


_CTX = {}


def gains(x9, anat=None):
    """The tube's |H| (dB) at his 16 harmonics: x9 the 8 widths and velum, anat the held anatomy's offsets."""
    import mold_box as B
    from prince_voice.onemouth import identify as I, hybrid as H
    x9 = np.asarray(x9, float)
    tvec = np.r_[x9[:8], x9[-1], 0.0, 0.0, 0.0] if len(x9) != 9 else np.r_[x9, 0.0, 0.0, 0.0]
    mt = B.moving_tube(tvec, 2)
    snd = mt.snd
    th = mt.th(0.0)
    if len(x9) != 9:                          # a finer tube: len(x9) - 1 bumps (the basis follows len(c))
        th.shapes[snd.shape]["c"] = np.array(x9[:-1], float)
        th.shapes[snd.shape]["velum"] = max(float(x9[-1]), 0.0)
    if anat is not None:
        for (n, _), d in zip(ANAT, anat):
            th.shared[n] = th.shared.get(n, 0.0) + float(d)
    fr, fn = snd.model.T[snd.shape]
    f = F0 * np.arange(1, K + 1)
    T = I.build_tract(snd.model.SC, fr, fn, f, th, snd.shape, I.engine_grain(), "exact", sub="tree")
    r = H.voiced_on(T, f)
    g = 20 * np.log10(np.abs(np.asarray(r["H_tube"])) + 1e-30)
    g = g + I.mic_db(f, th.shared.get("mic_tilt", 0.0))
    return g


LF_LO = np.array([0.003, 0.05, 0.55]); LF_HI = np.array([0.25, 0.7, 2.5])    # Ra, Rk, Rg


def lf_src(ra, rk, rg):
    from prince_voice.onemouth import identify as I
    if not (1.0 / (2.0 * rg) * (1.0 + rk) < 0.98):
        return None
    try:
        U = I.lf_flow_harmonics_t((ra, rk, rg), K)
    except Exception:
        return None
    return 20 * np.log10(U / U[0])


OK = None                                  # his harmonics over his background (set in run)


def fit_err(g, h12, s, his, lf=None):
    k = np.arange(1, K + 1)
    S = np.where(k == 1, 0.0, -h12 - s * np.log2(np.maximum(k, 2) / 2.0)) if lf is None else lf
    L = S + g
    ok = np.ones(K, bool) if OK is None else OK
    c = np.mean(his[ok] - L[ok])
    d = L + c - his
    e = np.where(ok, d, np.maximum(d, 0.0))      # where he is at his background, only rising over it counts
    return float(np.sqrt(np.mean(e ** 2))), L + c


def run(which, restarts=3, iters=120):
    import cma
    import mold_box as B
    global OK
    his, OK = his_peaks(floor=True)
    if K == 16 and NB == 8:
        OK = None                             # as first run (all 16, before the floor check)
    LF = which.endswith("_lf")
    NT = NB + 1                               # the tube's numbers: bumps and velum
    tlo = np.r_[np.full(NB, -3.0), 0.0] if NB != 8 else B.LO[:9]
    thi = np.r_[np.full(NB, 4.5), 1.0] if NB != 8 else B.HI[:9]
    lo = np.r_[tlo, 0.0, 0.0]; hi = np.r_[thi, 30.0, 24.0]
    if LF:                                   # the two smooth-source numbers stand for Ra, Rk, Rg's first two; Rg after
        lo = np.r_[tlo, LF_LO[:2]]; hi = np.r_[thi, LF_HI[:2]]
    if which.startswith("free"):
        lo = np.r_[lo, [-a for _, a in ANAT]]; hi = np.r_[hi, [a for _, a in ANAT]]
    d7 = B.d7_theta()
    if LF:
        lo = np.r_[lo, LF_LO[2]]; hi = np.r_[hi, LF_HI[2]]
    s0 = [0.05, 0.3] if LF else [10.0, 12.0]
    t0_ = d7[:9] if NB == 8 else np.r_[np.interp(np.linspace(0, 7, NB), np.arange(8), d7[:8]), d7[8]]
    x_d7 = np.r_[t0_, s0] if not which.startswith("free") else np.r_[t0_, s0, np.zeros(len(ANAT))]
    if LF:
        x_d7 = np.r_[x_d7, 1.0]
    FREE = which.startswith("free")
    na = len(ANAT) if FREE else 0

    def parts(x):
        an = x[NT + 2:NT + 2 + na] if FREE else None
        src = lf_src(x[NT], x[NT + 1], x[-1]) if LF else None
        return an, src

    def f(u):
        x = lo + np.clip(u, 0, 1) * (hi - lo)
        an, src = parts(x)
        if LF and src is None:
            return 99.0
        try:
            g = gains(x[:NT], an)
        except Exception:
            return 99.0
        return fit_err(g, x[NT], x[NT + 1], his, src)[0]
    res = dict(his=his.tolist(), runs=[])
    u0 = (x_d7 - lo) / (hi - lo)
    e0 = f(u0)
    print(f"{which}: D7's tube with its best source: {e0:.2f} dB rms over his 16 harmonics", flush=True)
    rng = np.random.default_rng(3)
    for r in range(restarts):
        start = u0 if r == 0 else rng.uniform(0.05, 0.95, len(u0))
        es = cma.CMAEvolutionStrategy(list(np.clip(start, 0.01, 0.99)), 0.2 if r else 0.1,
                                      dict(bounds=[0, 1], popsize=12, seed=10 + r, maxiter=iters, verbose=-9))
        t0 = time.time()
        while not es.stop():
            X = es.ask()
            es.tell(X, [f(np.array(x)) for x in X])
        u = np.array(es.result.xbest); x = lo + u * (hi - lo)
        an, src = parts(x)
        g = gains(x[:NT], an)
        e, L = fit_err(g, x[NT], x[NT + 1], his, src)
        sdesc = (f"LF Ra {x[NT]:.3f} Rk {x[NT + 1]:.2f} Rg {x[-1]:.2f} (open share {(1 + x[NT + 1]) / (2 * x[-1]):.2f})" if LF
                 else f"h12 {x[NT]:.1f} dB, slope {x[NT + 1]:.1f} dB/oct")
        print(f"  restart {r}: {e:.2f} dB rms in {time.time() - t0:.0f} s; source {sdesc};"
              f" tube {np.round(x[:NT], 2).tolist()}" + (f"; anatomy {dict(zip([n for n, _ in ANAT], np.round(an, 2)))}" if FREE else ""), flush=True)
        print("     his   " + " ".join(f"{v:+5.1f}" for v in his), flush=True)
        print("     fit   " + " ".join(f"{v:+5.1f}" for v in L), flush=True)
        res["runs"].append(dict(err=e, x=x.tolist(), fit=L.tolist(), tube_gain=g.tolist(),
                                source=(src.tolist() if src is not None else None)))
    res["d7_err"] = e0
    res.update(K=K, bumps=NB, ok=(OK.tolist() if OK is not None else None))
    tag = which + (f"_k{K}" if K != 16 else "") + (f"_b{NB}" if NB != 8 else "")
    (OUT / f"mold_tubecap_{tag}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 120)
