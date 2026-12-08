"""docs/L_REVIEW.md section 6: the widest throat the articulators can make, against each sound's throat after the
fitted bends (current mouth, trial_fixN). Run from the repo root: BUNSIZE=0.8 python scripts/review/throat.py"""
import os, sys, json
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
import mouth_inverse as M
z = np.array(json.load(open("models/trial_fixN_mouth.json"))["z"], float); M.body(z)
# the widest throat the anatomy alone can make (root fully forward, larynx down), and each sound's throat
best = 0
for root in (1.0,):
    for lar in (0.0, 1.0):
        p = np.r_[0.3, -1, 0, 0, root, 0.7, 0, 0, lar]; a0 = M.tube(p, z[0], z[M.SH["lar"]])[0]; best = max(best, a0[5:15].max())
print(f"widest throat the articulators can make (no bends): {best:.3f} cm2")
for s in M.SOUNDS:
    p = M.pose_full(z, s); a0 = M.tube(p[:9], z[0], z[M.SH["lar"]])[0]; a = M.area_of(z, p)[0]
    print(f"  {s:3}: throat (sections 6-14) articulators {a0[5:15].max():.3f} -> after bends {a[5:15].max():.3f} cm2")
