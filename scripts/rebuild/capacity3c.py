"""Method step 3, capacity test part 3: can ANY combination of the bun parts tested one at a time (structure3.py and
the night's checks), inside bun-plausible ranges, together with each murmur's articulators (closure kept), make his
four held murmurs? A joint search: if even this misses, the gap is structural beyond the parts we know of.
Shared (one body): nostril end x(0.2-1), a glottal gap that never shuts (0-1 mm2; the recovery cannot see one),
lateral recess ostium (0.0025-0.04 cm2) and volume (0.15-0.45 cm3 each), cheek spaces (pair, 0-0.6 cm3, opening
0.02-0.3 cm2), wall thickness ratio (0.15-1). Per murmur: its 9 articulators (as capacity3b.py).
NOSE: "baseline" (default; the best nose so far) or "rabbit". Writes out/rebuild/capacity3c_<NOSE>.json.
Search: derivative-free (Powell), alternating the shared body (all four murmurs) and each murmur's articulators (in
parallel), from capacity3b.py's best poses. A gradient search (least_squares) stopped after 6 steps on the engine's
non-smooth score (12-10 02:30) and is not used. The best point seen is kept (class Best).
Run from the repo root: python scripts/rebuild/capacity3c.py"""
import json, os, sys
from pathlib import Path

import numpy as np
from multiprocessing import Pool

from scipy.optimize import Bounds, minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B          # noqa: E402
import capacity3 as C     # noqa: E402
V = B.V

NOSE = os.environ.get("NOSE", "baseline")
PARTS = dict(B.PARTS, nose=NOSE)
T = C.his_targets()
OPS, _ = B.load_opening(ROOT / "out/rebuild/opening_full.npz")
B.setup(PARTS)
NL, NA, _ = B.nose(PARTS); S0 = B.sinuses(PARTS)
SH = ["nostril", "chink_mm2", "ostium", "recess_vol", "cheek_vol", "cheek_open", "lambda"]
SLO = np.array([0.2, 0.0, 0.0025, 0.15, 0.0, 0.02, 0.15]); SHI = np.array([1.0, 1.0, 0.04, 0.45, 0.6, 0.3, 1.0])
S_0 = np.array([1.0, 0.0, 0.04, 0.2125, 0.0, 0.05, 0.3])
FREE = ["jaw", "body", "front", "root", "round", "larynx", "velum", "lips", "tip"]
PLO = dict(jaw=0, body=-1, front=0, root=-1, round=0, larynx=0, velum=0.2, lips=0, tip=0.8)
PHI = dict(jaw=1, body=1, front=1, root=1, round=1, larynx=1, velum=1, lips=1, tip=1)


FREE_M = [k for k in FREE if k not in ("tip", "lips")]
BEST3B = ROOT / f"out/rebuild/capacity3b_{'basenose' if NOSE == 'baseline' else 'full'}.json"
ROUNDS = int(os.environ.get("ROUNDS", 3)); FEV_S = int(os.environ.get("FEV_S", 500)); FEV_P = int(os.environ.get("FEV_P", 700))


class Best:
    """Remembers the best point seen: scipy's bounded Powell line search can end worse than it started on a
    non-smooth score (seen 12-10: pose stage 14530 after starting at 8947), so the best point is what is kept."""
    def __init__(self, f, x0):
        self.f, self.x, self.v = f, np.array(x0, float), float(f(x0))

    def __call__(self, x):
        v = float(self.f(x))
        if v < self.v:
            self.x, self.v = np.array(x, float), v
        return v


def free_of(lab):
    return FREE_M if lab == "m" else FREE


def apply_shared(s):
    na = NA.copy(); na[-5:] *= s[0]
    V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], NL, na, 0.05, 0.3, 1e-4)
    V.set_sinuses([(s[2], 0.1, s[3]), (s[2], 0.1, s[3])] + S0[2:])
    if s[4] > 1e-3:
        V.set_pockets([28], [s[5]], [0.2], [s[4]])
    else:
        V.set_pockets([], [], [], [])
    B.LAMBDA = float(s[6])


def one(s, i, pose):
    """Murmur i with shared body s and articulators pose (dict): residual vector and details."""
    t = T[i]; apply_shared(s); d = dict(pose)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    fr = B.frame(B.P3(**d), PARTS); y, U = B.held(fr, B.opening_at(OPS, t["f0"], C.DUR) + s[1] / 100.0, C.DUR, PARTS)
    if not np.all(np.isfinite(y)):
        return np.full(40, 60.0), dict(tones_rms=99.0, band_err=[99.0] * 4, H2=0.0, H3=0.0, pose=d, failed=True)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    r = np.r_[e, 2.0 * (bd - np.array(t["bands"]))]
    return r, dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1), band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])],
                   H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1), pose={k: round(float(v), 3) for k, v in d.items()})


def cost_one(args):
    s, i, pose = args; r, _ = one(np.asarray(s), i, pose); return float(np.sum(r ** 2))


def detail_one(args):
    s, i, pose = args; return one(np.asarray(s), i, pose)[1]


def fit_pose(args):
    """Best articulators for murmur i with the shared body fixed (Powell, inside his anatomy)."""
    s, i, pose = args; lab = T[i]["lab"]; ks = free_of(lab); lo, hi = bounds(lab)
    idx = [FREE.index(k) for k in ks]; lo, hi = lo[idx], hi[idx]
    x0 = np.clip(np.array([pose[k] for k in ks], float), lo, hi)
    f = Best(lambda x: float(np.sum(one(np.asarray(s), i, dict(pose, **dict(zip(ks, x))))[0] ** 2)), x0)
    minimize(f, x0, method="Powell", bounds=Bounds(lo, hi), options=dict(maxfev=FEV_P, xtol=0.01, ftol=1e-3))
    return dict(pose, **{k: float(v) for k, v in zip(ks, f.x)}), f.v


def bounds(lab):
    lo = np.array([PLO[k] for k in FREE], float); hi = np.array([PHI[k] for k in FREE], float)
    if lab == "m":
        for k in ("tip", "lips"):
            lo[FREE.index(k)], hi[FREE.index(k)] = 0.0, 1e-3
    return lo, hi


def start(lab):
    p = (C.N_POSE if lab == "n" else C.M_POSE).__dict__
    lo, hi = bounds(lab); return np.clip(np.array([p[k] for k in FREE], float), lo + 1e-6, hi - 1e-6)


def report(pool, s, poses):
    return dict(zip(TAGS, pool.map(detail_one, [(s, i, poses[i]) for i in range(len(T))])))


if __name__ == "__main__":
    TAGS = [f"{t['lab']}@{t['t0']:.2f}" for t in T]
    b3 = json.load(open(BEST3B))["best"]
    poses = [{k: float(b3[g]["pose"][k]) for k in FREE} for g in TAGS]
    s = S_0.copy()
    with Pool(len(T)) as pool:
        d0 = report(pool, s, poses)
        print("start (capacity3b best poses, shared body as built):", {k: (v["tones_rms"], v["band_err"]) for k, v in d0.items()}, flush=True)
        for rnd in range(ROUNDS):
            F = Best(lambda x: sum(pool.map(cost_one, [(tuple(x), i, poses[i]) for i in range(len(T))])), s)
            if rnd == 0:
                print(f"start cost {F.v:.0f}", flush=True)
            r = minimize(F, s, method="Powell", bounds=Bounds(SLO, SHI), options=dict(maxfev=FEV_S, xtol=0.01, ftol=1e-3))
            s = F.x; print(f"round {rnd + 1} shared: cost {F.v:.0f} ({r.nfev} evals)", {k: round(float(v), 4) for k, v in zip(SH, s)}, flush=True)
            out = pool.map(fit_pose, [(tuple(s), i, poses[i]) for i in range(len(T))])
            poses = [o[0] for o in out]
            d = report(pool, s, poses)
            print(f"round {rnd + 1} poses: cost {sum(o[1] for o in out):.0f}", {k: (v["tones_rms"], v["band_err"]) for k, v in d.items()}, flush=True)
        d1 = report(pool, s, poses)
    shared = {k: round(float(v), 4) for k, v in zip(SH, s)}
    print("best shared body:", shared, flush=True)
    for k, v in d1.items():
        print(f"  {k}: tones rms {d0[k]['tones_rms']} -> {v['tones_rms']} dB | bands-his {v['band_err']} | H2 {v['H2']} H3 {v['H3']} | {v['pose']}", flush=True)
    json.dump(dict(nose=NOSE, method="Powell, alternating shared body and poses", shared=shared, start=d0, best=d1),
              open(ROOT / f"out/rebuild/capacity3c_{NOSE}.json", "w"), indent=1)
