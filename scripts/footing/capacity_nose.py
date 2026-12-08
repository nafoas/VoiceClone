"""Capacity test, part 2: can the bun make his n's and m if his NOSE may also change (one nose for all of them)?
Same frequency-domain model as capacity_bun.py (anatomy only, no bends). Shared: nose length (x nlen), nostril damping,
turbinate surface (wall losses), each from x0.25 to x4 of the current mouth's (a probe: BUILD_RULES caps are x0.5-x2,
reported). Per sound: its 9 articulators inside its bounds. Fitted jointly over his three n's and the m.
Run from the repo root: BUNSIZE=0.8 python scripts/footing/capacity_nose.py"""
import os, sys, json
for p in ("scripts/footing",): sys.path.insert(0, p)
sys.argv = sys.argv[:1] + ["none"]
from capacity_bun import M, B, z, lv_of, anatomy_area, err, band   # noqa: E402
import numpy as np
from scipy.optimize import least_squares

TS = [t for t in M.T if t["lab"] in ("n", "m")]
TAG = os.environ.get("TAG", "")
if os.environ.get("LIPSFREE") == "1":   # probe: may an n keep the lips shut too (as at rest, or after the rounded u)?
    M.BOUNDS["n"] = [b if i != 5 else (0.0, 1.0) for i, b in enumerate(M.BOUNDS["n"])]
base = np.array([z[6], z[7], B.NOSE_SURF]); NSH = 3


def unpack(x):
    nose = base * np.exp(x[:NSH]); poses = x[NSH:].reshape(len(TS), 9); return nose, poses


def resid(x):
    nose, poses = unpack(x); z[6], z[7] = nose[0], nose[1]; B.NOSE_SURF = nose[2]
    return np.concatenate([err(*lv_of(*anatomy_area(p, t["lab"]), t), t)[0] for p, t in zip(poses, TS)])


prev = {(d["lab"], round(d["t"], 2)): d["pose"] for d in json.load(open("out/footing/capacity_bun.json"))}
lo = np.r_[np.full(NSH, np.log(0.25)), np.concatenate([np.array(M.BOUNDS[t["lab"]])[:, 0] for t in TS])]
hi = np.r_[np.full(NSH, np.log(4.0)), np.concatenate([np.array(M.BOUNDS[t["lab"]])[:, 1] for t in TS])]
best = None
for s in range(4):
    x0 = np.r_[np.zeros(NSH) if s == 0 else np.random.default_rng(s).uniform(-1, 1, NSH),
               np.concatenate([prev.get((t["lab"], round(t["t"][0], 2)), M.START[t["lab"]]) for t in TS])]
    r = least_squares(resid, np.clip(x0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), diff_step=0.02, max_nfev=200)
    print(f"start {s}: cost {r.cost:.0f}, nose x {np.round(np.exp(r.x[:NSH]), 2).tolist()}", flush=True)
    if best is None or r.cost < best.cost:
        best = r
nose, poses = unpack(best.x); z[6], z[7] = nose[0], nose[1]; B.NOSE_SURF = nose[2]
print(f"best nose: length x{nose[0] / base[0]:.2f} (nlen {nose[0]:.2f}), nostril damping x{nose[1] / base[1]:.2f}, "
      f"turbinate surface x{nose[2] / base[2]:.2f}")
out = []
for p, t in zip(poses, TS):
    e, k = err(*lv_of(*anatomy_area(p, t["lab"]), t), t)
    print(f"  {t['lab']}@{t['t'][0]:.2f}: rms {np.sqrt(np.mean(e ** 2)):5.1f} dB, 0.7-1.7k {band(e, k, 700, 1700):+5.1f} | pose {np.round(p, 2).tolist()}")
    out.append(dict(lab=t["lab"], t=t["t"][0], pose=p.tolist(), rms=float(np.sqrt(np.mean(e ** 2))), mid=band(e, k, 700, 1700)))
json.dump(dict(nose=nose.tolist(), base=base.tolist(), sounds=out), open(f"out/footing/capacity_nose{TAG}.json", "w"), indent=1)
