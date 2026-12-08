"""Bun rebuild under BUILD_RULES §0 (rules 2 and 9): the current mouth (trial_fixN) with EVERY bend removed (the global
shape map, each sound's 3 anatomical controls and 6 smooth shape terms all zero). Each sound's pose is its 9
articulators alone, fitted to his tones in the frequency-domain model (capacity_bun.py): one shared pose for his three
n's (fitted jointly here), the m shut by the lips. Body (neck, larynx, head, mouth width, palate) as the current mouth.
Writes out/footing/bun_anat_mouth.json (z, phys = the current mouth's, size). Render it with checkpoint 8's tissue:
START_FROM=out/footing/bun_anat_mouth.json SHAPES=bun PHYS=neutral [NOSE=...] OUT=bun_anat python scripts/footing/render_footing.py
Run from the repo root: BUNSIZE=0.8 python scripts/footing/bun_anat.py"""
import os, sys, json
sys.argv = sys.argv[:1] + ["none"]
sys.path.insert(0, "scripts/footing")
from capacity_bun import M, z, lv_of, anatomy_area, err   # noqa: E402
import numpy as np
from scipy.optimize import least_squares

cap, vow = {}, {}
for fn in ("out/footing/capacity_bun.log", "out/footing/capacity_bun_vowels.log"):   # capacity_bun.py's printed fits
    for line in open(fn):
        if "pose [" in line:
            lab = line.split("@")[0]; cap.setdefault(lab, []).append(dict(pose=json.loads(line.split("pose ")[1])))
vow = {k: v[0]["pose"] for k, v in cap.items() if k not in ("n", "m", "ã")}
# one n for all three of his n's
TN = [t for t in M.T if t["lab"] == "n"]; bd = np.array(M.BOUNDS["n"])
res = lambda p: np.concatenate([err(*lv_of(*anatomy_area(p, "n"), t), t)[0] for t in TN])
best = None
for d in cap["n"]:
    r = least_squares(res, np.clip(d["pose"], bd[:, 0] + 1e-6, bd[:, 1] - 1e-6), bounds=(bd[:, 0], bd[:, 1]), diff_step=0.02, max_nfev=300)
    if best is None or r.cost < best.cost:
        best = r
print("shared n pose", np.round(best.x, 2).tolist(), "per-n rms", [round(float(np.sqrt(np.mean(err(*lv_of(*anatomy_area(best.x, "n"), t), t)[0] ** 2))), 1) for t in TN])
poses = {"n": best.x.tolist(), "m": cap["m"][0]["pose"], "ã": cap["ã"][0]["pose"]}
poses.update({k: v for k, v in vow.items()})
if "iː" not in poses and "i" in poses:
    poses["iː"] = poses["i"]
zz = z.copy()
zz[M.SH["shape"]] = 0.0
for s in M.SOUNDS:
    if s in poses:
        zz[M.PO[s]] = poses[s]
    zz[M.EX[s]] = 0.0; zz[M.SC[s]] = 0.0
src = json.load(open("models/trial_fixN_mouth.json"))
out = dict(src); out["z"] = zz.tolist(); out["_about"] = ("Bun rebuild (night 12-08): trial_fixN with every bend removed, poses = articulators "
                                                         "alone fitted to his tones (scripts/footing/bun_anat.py). Diagnostic/candidate; not his baseline.")
out["poses"] = {k: list(map(float, v)) for k, v in poses.items()}
json.dump(out, open("out/footing/bun_anat_mouth.json", "w"), indent=1)
for s in M.SOUNDS:
    print(f"  {s}: {np.round(zz[M.PO[s]], 2).tolist()}")
print("wrote out/footing/bun_anat_mouth.json")
