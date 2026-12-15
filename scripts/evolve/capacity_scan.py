"""The capacity scan (capacity.py): each anatomy knob at -2, -1, +1, +2 steps (and none), his vowels re-fitted in each.
Writes out/evolve/capacity_scan.json. Run from the repo root: python scripts/evolve/capacity_scan.py"""
import json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evolve"))
import evolve1 as E, evolve2 as E2, anatomy as A, capacity as K, identity as I, branch as BR   # noqa: E402

M = E._load(); B, P, D = M["B"], M["P"], M["D"]; A.install(B, P); A.set_desc_args(M["sh"], 1.0, M["two"], M["sizes"])
J = I.Identity([(l, s, e) for l, s, e in E.SOUNDS], E.WIN); his = J.his["form"]
gen, best, x, fam = BR.main_state(); at = E2.at_fn(x)
pts = []
for lab, s, e in E.SOUNDS:
    if lab in I.VOWELS:
        d = e - s; pts += [at(s + 0.2 * d), at(s + 0.5 * d), at(e - 0.2 * d)]
out = dict(main_gen=gen, rows=[]); path = ROOT / "out/evolve/capacity_scan.json"
todo = [({}, "none")] + [({k: m * A.STEP.get(k, np.log2(1.25))}, f"{k} {m:+d}") for k in A.KNOBS for m in (-2, -1, 1, 2)
                         if not (k == "vestibule" and m < 0)]
for anat, name in todo:
    t = time.time(); A.set_anatomy(anat)
    c, Ep = K.capacity(B, D, P, his, pts)
    r = dict(name=name, anatomy=anat, capacity=round(c, 3), F1=round(float(np.sqrt(np.mean(Ep[:, 0] ** 2))), 1),
             F2=round(float(np.sqrt(np.mean(Ep[:, 1] ** 2))), 1), F3=round(float(np.sqrt(np.mean(Ep[:, 2] ** 2))), 1),
             small=round(A.smallness(anat), 3), points=Ep.round(1).tolist())
    out["rows"].append(r); json.dump(out, open(path, "w"), indent=1)
    print(f"{name:14s} capacity {c:.2f} (F1 {r['F1']}%, F2 {r['F2']}%, F3 {r['F3']}%) small {r['small']} {time.time() - t:.0f}s", flush=True)
