"""Method step 3, part 7 (a labelled capacity probe, NOT adopted: it changes his buzz, which is Da Boss's call): each
murmur's best articulators together with a softer closing of his folds (his opening smoothed by a Hann window of
0-2.5 ms, his buzz otherwise unchanged), baseline nose, shared body as built. Asks: is his first and last n's 1-2 kHz
darkness reachable through his voice where no part of his head reached it (BUN_REBUILD §7-9)?
Writes out/rebuild/voice3.json. Run from the repo root: python scripts/rebuild/voice3.py"""
import json, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import nasopharynx3 as N   # noqa: E402
B, C, T, TAGS = N.B, N.C, N.T, N.TAGS
PARTS = dict(B.PARTS, nose="baseline")


def soft(d, ms):
    n = int(ms * B.SR / 1000)
    return d if n < 2 else np.convolve(d, np.hanning(n) / np.hanning(n).sum(), "same")


def one(i, pose, ms):
    t = T[i]; d = dict(pose)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    y, U = B.held(B.frame(B.P3(**d), PARTS), soft(B.opening_at(N.OPS, t["f0"], C.DUR), ms), C.DUR, PARTS)
    if not np.all(np.isfinite(y)):
        return np.full(40, 60.0), dict(tones_rms=99.0, band_err=[99.0] * 4, failed=True)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return np.r_[e, 2.0 * (bd - np.array(t["bands"]))], dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1),
                                                           band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])])


def job(i):
    B.setup(PARTS)
    b3 = json.load(open(ROOT / "out/rebuild/capacity3b_basenose.json"))["best"]
    pose = {q: float(b3[TAGS[i]]["pose"][q]) for q in N.FREE}
    ks = [q for q in N.FREE if not (T[i]["lab"] == "m" and q in ("tip", "lips"))]
    lo = np.r_[[N.PLO[q] for q in ks], 0.0]; hi = np.r_[np.ones(len(ks)), 2.5]
    f = lambda x: float(np.sum(one(i, dict(pose, **dict(zip(ks, x[:-1]))), x[-1])[0] ** 2))
    best = None
    for ms0 in (0.0, 0.8, 1.5):      # three starts for the softening (the score is not smooth in it)
        g = N.Best(f, np.r_[np.clip([pose[q] for q in ks], lo[:-1], hi[:-1]), ms0])
        minimize(g, g.x, method="Powell", bounds=Bounds(lo, hi), options=dict(maxfev=N.FEV, xtol=0.01, ftol=1e-3))
        if best is None or g.v < best.v:
            best = g
    p = dict(pose, **dict(zip(ks, map(float, best.x[:-1])))); ms = float(best.x[-1])
    _, d = one(i, p, ms); d.update(soften_ms=round(ms, 2), pose={q: round(v, 3) for q, v in p.items()}, cost=round(best.v))
    _, d0 = one(i, p, 0.0); d["same_pose_his_buzz_as_is"] = d0
    return TAGS[i], d


if __name__ == "__main__":
    with Pool(4) as pool:
        out = dict(pool.map(job, range(len(T))))
    for g in TAGS:
        d = out[g]; print(f"{g}: {d['tones_rms']} dB, softened {d['soften_ms']} ms | bands vs his {d['band_err']} | same pose, his buzz as is: {d['same_pose_his_buzz_as_is']['tones_rms']} dB", flush=True)
    json.dump(out, open(ROOT / "out/rebuild/voice3.json", "w"), indent=1)
