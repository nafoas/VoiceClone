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
K = 16
F0 = 266.4
ANAT = [("scale", 0.5), ("length", 0.3), ("wall_m", 2.0), ("wall_b", 2.0), ("nose_A", 2.0), ("nostril_A", 2.0),
        ("sinus_V", 2.0), ("mic_tilt", 6.0)]          # each free by +- this about B7's fit (its own units)


def his_peaks():
    from scipy import signal
    import mold_texture as T
    f, P = signal.welch(T.his_span(), fs=48000, nperseg=4096)
    pk = []
    for k in range(1, K + 1):
        m = (f > k * F0 - F0 / 4) & (f < k * F0 + F0 / 4)
        pk.append(10 * np.log10(P[m].max()))
    pk = np.array(pk)
    return pk - pk[0]


_CTX = {}


def gains(x9, anat=None):
    """The tube's |H| (dB) at his 16 harmonics: x9 the 8 widths and velum, anat the held anatomy's offsets."""
    import mold_box as B
    from prince_voice.onemouth import identify as I, hybrid as H
    tvec = np.r_[x9, 0.0, 0.0, 0.0]
    mt = B.moving_tube(tvec, 2)
    snd = mt.snd
    th = mt.th(0.0)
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


def fit_err(g, h12, s, his, lf=None):
    k = np.arange(1, K + 1)
    S = np.where(k == 1, 0.0, -h12 - s * np.log2(np.maximum(k, 2) / 2.0)) if lf is None else lf
    L = S + g
    c = np.mean(his - L)
    e = L + c - his
    return float(np.sqrt(np.mean(e ** 2))), L + c


def run(which, restarts=3, iters=120):
    import cma
    import mold_box as B
    his = his_peaks()
    LF = which.endswith("_lf")
    lo = np.r_[B.LO[:9], 0.0, 0.0]; hi = np.r_[B.HI[:9], 30.0, 24.0]
    if LF:                                   # the two smooth-source numbers stand for Ra, Rk, Rg's first two; Rg after
        lo = np.r_[B.LO[:9], LF_LO[:2]]; hi = np.r_[B.HI[:9], LF_HI[:2]]
    if which.startswith("free"):
        lo = np.r_[lo, [-a for _, a in ANAT]]; hi = np.r_[hi, [a for _, a in ANAT]]
    d7 = B.d7_theta()
    if LF:
        lo = np.r_[lo, LF_LO[2]]; hi = np.r_[hi, LF_HI[2]]
    s0 = [0.05, 0.3] if LF else [10.0, 12.0]
    x_d7 = np.r_[d7[:9], s0] if not which.startswith("free") else np.r_[d7[:9], s0, np.zeros(len(ANAT))]
    if LF:
        x_d7 = np.r_[x_d7, 1.0]
    FREE = which.startswith("free")
    na = len(ANAT) if FREE else 0

    def parts(x):
        an = x[11:11 + na] if FREE else None
        src = lf_src(x[9], x[10], x[-1]) if LF else None
        return an, src

    def f(u):
        x = lo + np.clip(u, 0, 1) * (hi - lo)
        an, src = parts(x)
        if LF and src is None:
            return 99.0
        try:
            g = gains(x[:9], an)
        except Exception:
            return 99.0
        return fit_err(g, x[9], x[10], his, src)[0]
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
        g = gains(x[:9], an)
        e, L = fit_err(g, x[9], x[10], his, src)
        sdesc = (f"LF Ra {x[9]:.3f} Rk {x[10]:.2f} Rg {x[-1]:.2f} (open share {(1 + x[10]) / (2 * x[-1]):.2f})" if LF
                 else f"h12 {x[9]:.1f} dB, slope {x[10]:.1f} dB/oct")
        print(f"  restart {r}: {e:.2f} dB rms in {time.time() - t0:.0f} s; source {sdesc};"
              f" tube {np.round(x[:9], 2).tolist()}" + (f"; anatomy {dict(zip([n for n, _ in ANAT], np.round(an, 2)))}" if FREE else ""), flush=True)
        print("     his   " + " ".join(f"{v:+5.1f}" for v in his), flush=True)
        print("     fit   " + " ".join(f"{v:+5.1f}" for v in L), flush=True)
        res["runs"].append(dict(err=e, x=x.tolist(), fit=L.tolist(), tube_gain=g.tolist(),
                                source=(src.tolist() if src is not None else None)))
    res["d7_err"] = e0
    (OUT / f"mold_tubecap_{which}.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 3, int(sys.argv[3]) if len(sys.argv) > 3 else 120)
