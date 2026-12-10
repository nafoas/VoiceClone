"""Method step 3, part 4: the rabbit-sized nose WITH its nasopharyngeal duct. Corley 2009 measured the nasal cavity
only (nasopharynx excluded), so bun3's "rabbit" nose (4.6 cm) attached straight at the port beside the larynx was
missing the duct above his long soft palate (1.6 cm at his size; the baseline's 58 mm nose counts both).
Each configuration gets each murmur's best articulators (Powell, inside his anatomy, closure kept; from
capacity3b.py's best poses); the shared body as built. Labelled tests: the labyrinth k times longer at the same
volume, which is acoustically the same as sound k times slower in its narrow channels (the engine's plane-wave nose
has no such slowing; this asks whether it would matter before anything is built).
Writes out/rebuild/nasopharynx3.json. Run from the repo root: python scripts/rebuild/nasopharynx3.py"""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B          # noqa: E402
import capacity3 as C     # noqa: E402

T = C.his_targets(); TAGS = [f"{t['lab']}@{t['t0']:.2f}" for t in T]
OPS, _ = B.load_opening(ROOT / "out/rebuild/opening_full.npz")
FREE = ["jaw", "body", "front", "root", "round", "larynx", "velum", "lips", "tip"]
PLO = dict(jaw=0, body=-1, front=0, root=-1, round=0, larynx=0, velum=0.2, lips=0, tip=0.8)
FEV = int(os.environ.get("FEV", 300))
CONFIGS = [("rabbit nose as built (no duct)", "rabbit", 1.0), ("baseline nose", "baseline", 1.0), ("rabbit nose + duct", "rabbit_np", 1.0)] + \
          [(f"rabbit nose + duct, labyrinth x{k} (test: sound x{k} slower)", "rabbit_np", k) for k in (1.25, 1.5, 1.75, 2.0)]


class Best:
    def __init__(self, f, x0):
        self.f, self.x, self.v = f, np.array(x0, float), float(f(x0)); self.v0 = self.v

    def __call__(self, x):
        v = float(self.f(x))
        if v < self.v:
            self.x, self.v = np.array(x, float), v
        return v


def one(i, pose, parts):
    t = T[i]; d = dict(pose)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    y, U = B.held(B.frame(B.P3(**d), parts), B.opening_at(OPS, t["f0"], C.DUR), C.DUR, parts)
    if not np.all(np.isfinite(y)):
        return np.full(40, 60.0), dict(tones_rms=99.0, band_err=[99.0] * 4, failed=True)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return np.r_[e, 2.0 * (bd - np.array(t["bands"]))], dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1),
                                                           band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])])


def job(args):
    name, nose, k, i = args
    B.LAB_STRETCH = k; parts = dict(B.PARTS, nose=nose); B.setup(parts)
    b3 = json.load(open(ROOT / f"out/rebuild/capacity3b_{'basenose' if nose == 'baseline' else 'full'}.json"))["best"]
    pose = {q: float(b3[TAGS[i]]["pose"][q]) for q in FREE}
    ks = [q for q in FREE if not (T[i]["lab"] == "m" and q in ("tip", "lips"))]
    lo = np.array([PLO[q] for q in ks], float); hi = np.ones(len(ks))
    f = Best(lambda x: float(np.sum(one(i, dict(pose, **dict(zip(ks, x))), parts)[0] ** 2)), np.clip([pose[q] for q in ks], lo, hi))
    minimize(f, f.x, method="Powell", bounds=Bounds(lo, hi), options=dict(maxfev=FEV, xtol=0.01, ftol=1e-3))
    best = dict(pose, **dict(zip(ks, map(float, f.x))))
    _, d = one(i, best, parts); d["pose"] = {q: round(v, 3) for q, v in best.items()}; d["cost"] = round(f.v); d["cost_start"] = round(f.v0)
    nl, na, lin = B.nose(parts)
    return name, TAGS[i], d, dict(length_cm=round(float(np.sum(nl)), 2), volume_cm3=round(float(np.sum(nl * na)), 3), lining=round(float(lin), 2))


if __name__ == "__main__":
    jobs = [(n, nose, k, i) for n, nose, k in CONFIGS for i in range(len(T))]
    out = {}
    with Pool(4) as pool:
        for name, tag, d, geo in pool.imap(job, jobs):
            out.setdefault(name, dict(nose=geo, murmurs={}))["murmurs"][tag] = d
            if len(out[name]["murmurs"]) == len(T):
                m = out[name]["murmurs"]
                print(f"{name} [{geo['length_cm']} cm, {geo['volume_cm3']} cm3]: tones rms " + " / ".join(str(m[g]["tones_rms"]) for g in TAGS)
                      + " | 1-2 kHz vs his " + " / ".join(f"{m[g]['band_err'][1]:+.0f}" for g in TAGS) + f" | cost {sum(m[g]['cost'] for g in TAGS)}", flush=True)
    json.dump(out, open(ROOT / "out/rebuild/nasopharynx3.json", "w"), indent=1)
