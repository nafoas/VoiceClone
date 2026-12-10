"""Method step 3: which bun part can darken a held n and m the way his murmurs are dark? (capacity3/3b: even the
best pose inside his anatomy stays 7-20 dB too bright at 1-8 kHz). One part changed at a time on the full rebuild
(each an isolating A/B), the hand-set n (at his first n's pitch) and m, his buzz opening his folds (the full
rebuild's opening). All values are bun-plausible ranges, as tests, not adopted:
  velum    the soft palate's opening (x his model's largest port, 0.29 cm2)
  ostium   the two lateral (maxillary) recesses' openings (cm2; built: 0.04) [and their volume]
  cheeks   the cheek spaces beside the cheek teeth: a pair of pockets off the mouth at the cheek teeth, behind the
           tongue's seal (cm3 each; opening 0.05 cm2 x 0.2 cm)
  nostril  the nose's last 5 sections narrowed (slit nostrils)
  walls    the tissue thickness ratio LAMBDA (0.3 built; 1.0 = a human's wall)
Also the n's sound by exit (nostrils / mouth / walls). Writes out/rebuild/structure3.json.
Run from the repo root: python scripts/rebuild/structure3.py"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B          # noqa: E402
import capacity3 as C     # noqa: E402
V = B.V

T = C.his_targets(); T1 = T[0]; T3 = T[3]; TM = T[2]
OPS, _ = B.load_opening(ROOT / "out/rebuild/opening_full.npz")
PARTS = dict(B.PARTS)
CHEEK_AT = 28          # engine section (of 40) at the cheek teeth (s ~ 47 mm of the reference rabbit's 74)


def one(t, pose):
    fr = B.frame(pose, PARTS); y, U = B.held(fr, B.opening_at(OPS, t["f0"], C.DUR), C.DUR, PARTS)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return dict(rms=round(float(np.sqrt(np.mean(e ** 2))), 1), band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])],
                H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1))


def row(tag, n_pose=None, m_pose=None):
    r = {"n@0.05": one(T1, n_pose or C.N_POSE), "n@0.73": one(T3, n_pose or C.N_POSE), "m@0.52": one(TM, m_pose or C.M_POSE)}
    print(f"{tag:34s} " + " | ".join(f"{k}: {v['rms']:5.1f} dB {v['band_err']} H3 {v['H3']:6.1f}" for k, v in r.items()), flush=True)
    return r


out = {}
B.setup(PARTS)
print("his:", {f"{t['lab']}@{t['t0']:.2f}": (t["bands"], t["level"][2]) for t in (T1, T3, TM)})
out["as built"] = row("as built")
for v in (0.1, 0.2, 0.4, 0.7):
    out[f"velum {v}"] = row(f"velum x{v}", B.P3(**{**C.N_POSE.__dict__, "velum": v}), B.P3(**{**C.M_POSE.__dict__, "velum": v}))
S0 = B.sinuses(PARTS)
for a in (0.02, 0.01, 0.005, 0.0025):
    for vol in (0.2125, 0.35):
        s = [(a, 0.1, vol), (a, 0.1, vol)] + S0[2:]; V.set_sinuses(s)
        out[f"recess ostium {a} vol {vol}"] = row(f"recess ostium {a} cm2, {vol} cm3")
V.set_sinuses(S0)
for vol in (0.1, 0.25, 0.5):
    V.set_pockets([CHEEK_AT, CHEEK_AT], [0.05, 0.05], [0.2, 0.2], [vol, vol])
    out[f"cheeks {vol}"] = row(f"cheek spaces 2 x {vol} cm3")
V.set_pockets([], [], [], [])
nl, na, lining = B.nose(PARTS)
for f in (0.5, 0.25):
    na2 = na.copy(); na2[-5:] *= f
    V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], nl, na2, 0.05, 0.3, 1e-4)
    out[f"nostril x{f}"] = row(f"nostril end x{f}")
V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], nl, na, 0.05, 0.3, 1e-4)
lam0 = B.LAMBDA
for lam in (0.15, 0.6, 1.0):
    B.LAMBDA = lam; out[f"walls lambda {lam}"] = row(f"walls, thickness x{lam}")
B.LAMBDA = lam0
# by exit (the first n)
for tag, w in (("nostrils only", (0, 1, 0)), ("mouth exit only", (1, 0, 0)), ("walls only", (0, 0, 1))):
    V.set_path_weights(*w); out[f"exit: {tag}"] = {"n@0.05": one(T1, C.N_POSE)}
    print(f"exit {tag:28s} n@0.05: {out[f'exit: {tag}']['n@0.05']}", flush=True)
V.set_path_weights()
json.dump(out, open(ROOT / "out/rebuild/structure3.json", "w"), indent=1)
