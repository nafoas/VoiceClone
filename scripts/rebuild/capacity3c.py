"""Method step 3, capacity test part 3: can ANY combination of the bun parts tested one at a time (structure3.py and
the night's checks), inside bun-plausible ranges, together with each murmur's articulators (closure kept), make his
four held murmurs? A joint search: if even this misses, the gap is structural beyond the parts we know of.
Shared (one body): nostril end x(0.2-1), a glottal gap that never shuts (0-1 mm2; the recovery cannot see one),
lateral recess ostium (0.0025-0.04 cm2) and volume (0.15-0.45 cm3 each), cheek spaces (pair, 0-0.6 cm3, opening
0.02-0.3 cm2), wall thickness ratio (0.15-1). Per murmur: its 9 articulators (as capacity3b.py).
NOSE: "baseline" (default; the best nose so far) or "rabbit". Writes out/rebuild/capacity3c_<NOSE>.json.
Run from the repo root: python scripts/rebuild/capacity3c.py"""
import json, os, sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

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


def bounds(lab):
    lo = np.array([PLO[k] for k in FREE], float); hi = np.array([PHI[k] for k in FREE], float)
    if lab == "m":
        for k in ("tip", "lips"):
            lo[FREE.index(k)], hi[FREE.index(k)] = 0.0, 1e-3
    return lo, hi


def start(lab):
    p = (C.N_POSE if lab == "n" else C.M_POSE).__dict__
    lo, hi = bounds(lab); return np.clip(np.array([p[k] for k in FREE], float), lo + 1e-6, hi - 1e-6)


def apply_shared(s):
    na = NA.copy(); na[-5:] *= s[0]
    V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], NL, na, 0.05, 0.3, 1e-4)
    V.set_sinuses([(s[2], 0.1, s[3]), (s[2], 0.1, s[3])] + S0[2:])
    if s[4] > 1e-3:
        V.set_pockets([28], [s[5]], [0.2], [s[4]])
    else:
        V.set_pockets([], [], [], [])
    B.LAMBDA = float(s[6])


def resid(x, detail=False):
    s = x[:len(SH)]; apply_shared(s); r = []; det = {}
    for i, t in enumerate(T):
        px = x[len(SH) + 9 * i: len(SH) + 9 * (i + 1)]; d = dict(zip(FREE, px))
        if t["lab"] == "m":
            d.update(tip=0.0, lips=0.0, folds=1.0)
        fr = B.frame(B.P3(**d), PARTS); y, U = B.held(fr, B.opening_at(OPS, t["f0"], C.DUR) + s[1] / 100.0, C.DUR, PARTS)
        lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
        if not np.all(np.isfinite(y)):
            e = np.full_like(e, 60.0); bd = np.full(4, 60.0)
        r += [e, 2.0 * (bd - np.array(t["bands"]))]
        det[f"{t['lab']}@{t['t0']:.2f}"] = dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1), band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])],
                                               H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1), pose={k: round(float(v), 3) for k, v in d.items()})
    return (np.concatenate(r), det) if detail else np.concatenate(r)


x0 = np.r_[S_0, np.concatenate([start(t["lab"]) for t in T])]
lo = np.r_[SLO, np.concatenate([bounds(t["lab"])[0] for t in T])]; hi = np.r_[SHI, np.concatenate([bounds(t["lab"])[1] for t in T])]
x0 = np.clip(x0, lo + 1e-6, hi - 1e-6)
_, d0 = resid(x0, True); print("start:", {k: (v["tones_rms"], v["band_err"]) for k, v in d0.items()}, flush=True)
r = least_squares(resid, x0, bounds=(lo, hi), diff_step=0.05, max_nfev=int(os.environ.get("NFEV", 30)), verbose=1)
_, d1 = resid(r.x, True)
shared = {k: round(float(v), 4) for k, v in zip(SH, r.x[:len(SH)])}
print("best shared body:", shared, flush=True)
for k, v in d1.items():
    print(f"  {k}: tones rms {d0[k]['tones_rms']} -> {v['tones_rms']} dB | bands-his {v['band_err']} | H2 {v['H2']} H3 {v['H3']} | {v['pose']}", flush=True)
json.dump(dict(nose=NOSE, shared=shared, start=d0, best=d1, cost=float(r.cost)), open(ROOT / f"out/rebuild/capacity3c_{NOSE}.json", "w"), indent=1)
