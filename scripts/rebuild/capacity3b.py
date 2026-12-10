"""Method step 3, capacity test part 2 (after capacity3.py): the best each of his murmurs can do with its articulators
free inside his anatomy (closure kept: the tip >= 0.8 for an n; lip folds and lips shut for the m), and where a held
n's extra brightness comes from (diagnostic switches, each alone, labelled as tests: BUILD_RULES §0 rule 3).
Uses the opening found on the full rebuild (out/rebuild/opening_full.npz, capacity3.py).
CONFIG: "full" (the rebuild) or "basenose" (the rebuild with the baseline's nose). Writes out/rebuild/capacity3b_<CONFIG>.json.
Run from the repo root: CONFIG=full python scripts/rebuild/capacity3b.py"""
import json, os, sys
from pathlib import Path

import numpy as np
from scipy.optimize import least_squares

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B                       # noqa: E402
import capacity3 as C                  # noqa: E402
V = B.V

CONFIG = os.environ.get("CONFIG", "full")
PARTS = dict(B.PARTS) if CONFIG == "full" else dict(B.PARTS, nose="baseline")
T = C.his_targets()
B.setup(PARTS)
ops, info = B.load_opening(ROOT / "out/rebuild/opening_full.npz")
FREE = ["jaw", "body", "front", "root", "round", "larynx", "velum", "lips", "tip"]
LO = dict(jaw=0, body=-1, front=0, root=-1, round=0, larynx=0, velum=0.2, lips=0, tip=0.8)
HI = dict(jaw=1, body=1, front=1, root=1, round=1, larynx=1, velum=1, lips=1, tip=1)


def pose_of(x, lab):
    d = dict(zip(FREE, x))
    if lab == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    return B.P3(**d)


def resid(x, t):
    fr = B.frame(pose_of(x, t["lab"]), PARTS)
    y, U = B.held(fr, B.opening_at(ops, t["f0"], C.DUR), C.DUR, PARTS)
    return np.r_[C.err(C.tones_of(y, t["f0"]), t), 2.0 * (C.bands_of(y, t["f0"]) - np.array(t["bands"]))]


out = {"config": CONFIG, "best": {}, "diagnostics": {}}
for t in T:
    x0 = np.array([C.N_POSE.__dict__[k] if t["lab"] == "n" else C.M_POSE.__dict__[k] for k in FREE], float)
    lo = np.array([LO[k] for k in FREE], float); hi = np.array([HI[k] for k in FREE], float)
    if t["lab"] == "m":
        lo[FREE.index("tip")], hi[FREE.index("tip")] = 0.0, 1e-3; lo[FREE.index("lips")], hi[FREE.index("lips")] = 0.0, 1e-3
        x0[FREE.index("tip")] = 0.0; x0[FREE.index("lips")] = 0.0
    x0 = np.clip(x0, lo + 1e-6, hi - 1e-6)
    r0 = resid(x0, t); r = least_squares(resid, x0, args=(t,), bounds=(lo, hi), diff_step=0.05, max_nfev=int(os.environ.get("NFEV", 80)))
    fr = B.frame(pose_of(r.x, t["lab"]), PARTS); y, U = B.held(fr, B.opening_at(ops, t["f0"], C.DUR), C.DUR, PARTS)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    key = f"{t['lab']}@{t['t0']:.2f}"
    out["best"][key] = dict(pose={k: round(float(v), 3) for k, v in zip(FREE, r.x)}, tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1),
                            tones_rms_hand=round(float(np.sqrt(np.mean(r0[:len(e)] ** 2))), 1),
                            band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])], H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1))
    print(f"{CONFIG} best {key}: tones rms {out['best'][key]['tones_rms_hand']} -> {out['best'][key]['tones_rms']} dB | bands-his "
          f"{out['best'][key]['band_err']} | H2 {lv[1]:.1f} H3 {lv[2]:.1f} | pose {out['best'][key]['pose']}", flush=True)

# where the held n's brightness comes from (the first n, hand-set; each switch alone)
t = T[0]; fr = B.frame(C.N_POSE, PARTS); d = B.opening_at(ops, t["f0"], C.DUR)


def meas(tag):
    y, U = B.held(fr, d, C.DUR, PARTS); bd = C.bands_of(y, t["f0"]); lv = C.tones_of(y, t["f0"])
    out["diagnostics"][tag] = dict(bands=[round(float(x), 1) for x in bd], H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1))
    print(f"  diag n@0.05 {tag:38s}: bands {np.round(bd, 1).tolist()} H2 {lv[1]:.1f} H3 {lv[2]:.1f}", flush=True)


meas("as built")
V.set_options(noise=False); meas("no turbulence noise"); V.set_options(noise=True)
V.set_wall_radiation(False); meas("no sound from the walls"); V.set_wall_radiation(True)
V.set_path_weights(mouth=0.0); meas("nostrils only (mouth exit unheard)"); V.set_path_weights(nostrils=0.0); meas("mouth exit only")
V.set_path_weights(mouth=0.0, nostrils=0.0, walls=1.0); meas("walls only"); V.set_path_weights()
print(f"his n@0.05 bands {t['bands']} H2 {t['level'][1]:.1f} H3 {t['level'][2]:.1f}")
json.dump(out, open(ROOT / f"out/rebuild/capacity3b_{CONFIG}.json", "w"), indent=1)
