"""VTL Prince: move one release in time without touching the shapes. Piecewise-linear time map of the tubes over a
window A..B: the instant R_OLD (VTL Prince's release) lands at R_NEW (his acoustic release, which can differ from his
label); everything outside A..B is untouched. Every tube array (and the motor parameters) is interpolated in time
(the articulator codes taken from the nearest frame).
Env: TUBES (in), OUT (npz), WARP ("A:R_OLD:R_NEW:B", s; several joined by ","), or KNOTS ("src:out,src:out,...":
any increasing piecewise-linear map, e.g. to make a release faster as well as later; identity outside the knots).
Run from the repo root: TUBES=... OUT=... WARP=0.74:0.80:0.81:0.90 python scripts/footing/vtl_warp.py"""
import os
import numpy as np

D = dict(np.load(os.environ["TUBES"])); DT = 110 / 44100; n = len(D["len"]); t = np.arange(n) * DT
src = t.copy()
if os.environ.get("KNOTS"):
    kn = np.array([[float(v) for v in w.split(":")] for w in os.environ["KNOTS"].split(",")])
    m = (t >= kn[0, 1]) & (t <= kn[-1, 1]); src[m] = np.interp(t[m], kn[:, 1], kn[:, 0])
for w in [w for w in os.environ.get("WARP", "").split(",") if w]:
    a, r0, r1, b = (float(q) for q in w.split(":"))
    m1 = (t >= a) & (t < r1); m2 = (t >= r1) & (t <= b)
    src[m1] = a + (t[m1] - a) * (r0 - a) / (r1 - a)
    src[m2] = r0 + (t[m2] - r1) * (b - r0) / (b - r1)
q = np.clip(src / DT, 0, n - 1); i = np.floor(q).astype(int); f = q - i; j = np.minimum(i + 1, n - 1)
out = {}
for k, x in D.items():
    x = np.asarray(x)
    if k == "art":
        out[k] = x[np.rint(q).astype(int)]
    else:
        ff = f.reshape((-1,) + (1,) * (x.ndim - 1)); out[k] = (1 - ff) * x[i] + ff * x[j]
np.savez(os.environ["OUT"], **out)
print("warped", os.environ.get("WARP") or os.environ.get("KNOTS"), "->", os.environ["OUT"])
