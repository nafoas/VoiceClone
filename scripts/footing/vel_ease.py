"""The velum's closing eased (12-08): VocalTractLab's score brings the velum port to zero at speed (0.043 -> 0.019 -> 0 in
two frames before the "ee"), and the engine clicks there (a broadband stripe 0-8 kHz at 0.823 s in v16-v19a; his clip
has none). A real soft palate decelerates as it meets the throat wall. VELMOD="t0:t1[,t0:t1]": from t0 the velum
falls from its value at t0 to 0 by t1 on a raised cosine (replacing the score's). Env IN, OUT (npz of tube states).
Run from the repo root: IN=a.npz VELMOD=0.800:0.825 OUT=b.npz python scripts/footing/vel_ease.py"""
import os, numpy as np
D = dict(np.load(os.environ["IN"])); DT = 110 / 44100; t = np.arange(len(D["vel"])) * DT; v = D["vel"].copy()
for w in os.environ["VELMOD"].split(","):
    t0, t1 = (float(q) for q in w.split(":")); i0 = int(round(t0 / DT)); v0 = v[i0]
    k = (t >= t0) & (t <= t1); x = (t[k] - t0) / (t1 - t0)
    v[k] = v0 * (0.5 + 0.5 * np.cos(np.pi * x)); v[(t > t1) & (t < t1 + 0.05)] = np.minimum(v[(t > t1) & (t < t1 + 0.05)], 0)
    print(f"velum from {v0:.3f} at {t0} to 0 at {t1}")
D["vel"] = v; np.savez(os.environ["OUT"], **D)
