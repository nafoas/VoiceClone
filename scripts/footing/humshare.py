"""Hummy Bnuy numbers (advisory, rule 6) per murmur (ROADMAP H table): loudness share < 500 Hz (the hum), > 4 kHz (bright part),
and the loudness centre (Hz), for his n, n, m, n vs each file. Run from the repo root: python scripts/footing/humshare.py out/footing/p13b.npy ..."""
import os, sys, numpy as np
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json"); FILES = sys.argv[1:]; sys.path.insert(0, "scripts/build"); sys.argv = ["x"]
import anatomy_search as A
A.setup(); LD = A._W["LD"]; X = A._W["X"]; sr = A._W["sr"]
from loudness import EDGES
fc = np.sqrt(EDGES[:-1] * EDGES[1:])
from build_catalogue import PHRASES
segs = [(l, s, e) for l, s, e, _ in PHRASES[0] if l in ("n", "m")]
print("per murmur: hum share < 500 Hz % / bright > 4 kHz % / centre Hz")
for nm in ["his"] + FILES:
    y = X if nm == "his" else np.load(nm); row = []
    for l, s, e in segs:
        p = LD.pattern(y[int(s * sr): int(e * sr)]); t = p.sum()
        row.append(f"{l}@{s:.2f} {100 * p[fc < 500].sum() / t:4.0f} {100 * p[fc >= 4000].sum() / t:4.1f} {np.sum(p * fc) / t:4.0f}")
    print(f"  {nm.split(chr(47))[-1][:12]:12}", " | ".join(row))
