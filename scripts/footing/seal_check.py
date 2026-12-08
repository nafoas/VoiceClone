"""Seal continuity (12-08): for each nasal in a tube-state file, the closing articulator's narrowest area every frame from
its first seal to its release. A seal that opens and re-closes in between (a blend's ramp passing through an unsealed
shape) is a flap: an extra release. Prints any such reopening. Run from the repo root:
python scripts/footing/seal_check.py out/footing/p1_prince_v19c_tubes.npz [...]"""
import sys, numpy as np
DT = 110 / 44100; SEAL = 0.002
NAS = [("n1", 1, 0.03, 0.17), ("n2", 1, 0.28, 0.40), ("m", 3, 0.48, 0.63), ("n3", 1, 0.71, 0.82)]
for f in sys.argv[1:]:
    D = dict(np.load(f)); t = np.arange(len(D["area"])) * DT; print(f.split("/")[-1])
    for nm, ar, a, b in NAS:
        idx = np.flatnonzero((t >= a) & (t <= b))
        g = np.array([D["area"][i][D["art"][i] == ar].min() if (D["art"][i] == ar).any() else 9 for i in idx])
        sealed = np.flatnonzero(g <= SEAL)
        if not len(sealed):
            print(f"  {nm}: never sealed by articulator {ar}"); continue
        s0, s1 = sealed[0], sealed[-1]; gaps = [(round(float(t[idx[k]]), 4), round(float(g[k]), 4)) for k in range(s0, s1 + 1) if g[k] > SEAL]
        print(f"  {nm}: sealed {t[idx[s0]]:.4f}-{t[idx[s1]]:.4f}" + (f"  REOPENS: {gaps}" if gaps else "  (continuous)"))
