"""docs/L_REVIEW.md. n -> a: what the mouth passes through (FD model): throat area, tongue gap, and the resonances, at fractions of the glide."""
import os, sys, json
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
from scipy.signal import find_peaks
import mouth_inverse as M
z = np.array(json.load(open("models/trial_fixN_mouth.json"))["z"], float); M.body(z)
pn = M.pose_inst(z, "n", M.CTX.get(("n", 0.05))); pa = M.pose_full(z, "ã")
f = np.arange(100, 6000, 5.0)
def res(p, only=None):
    q = pn.copy() if only is not None else p
    if only is not None:
        q[only] = p[only]
    a, L, frac, port = M.area_of(z, q)
    H = M.B.tube_H_nose(a, L, f, frac, port, z[6], z[7]); d = 20 * np.log10(np.abs(H) + 1e-12)
    pk, _ = find_peaks(d, prominence=3); return a, [int(f[i]) for i in pk[:4]]
print("u (0 = n, 1 = a)   throat max (cm2)  narrowest in mouth (cm2)  resonances (Hz)")
for u in (0, 0.1, 0.2, 0.35, 0.5, 0.75, 1.0):
    p = (1 - u) * pn + u * pa; a, pk = res(p)
    print(f"  {u:4.2f}            {a[5:15].max():6.3f}           {a[20:38].min():8.4f}            {pk}")
print("the a's own resonances:", res(pa)[1])
