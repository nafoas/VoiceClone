"""docs/L_REVIEW.md. The n's shape was fitted in the frequency-domain model (mouth_inverse: tube_H_nose x his buzz tones). Does THAT model
give his n's tones? Per harmonic: his n (targets), the FD model's prediction for the current n shape."""
import os, sys, json
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
import mouth_inverse as M
for fn in ("models/trial_fixN_mouth.json", "models/mouth_inverse_F14.json"):
    z = np.array(json.load(open(fn))["z"], float); z = M.pad(z) if len(z) < M.NP else z
    M.body(z)
    print(f"== {fn}")
    for t in M.T:
        if t["lab"] not in ("n", "m"):
            continue
        Lp = M.tones(z, t)[0]
        k = np.arange(1, len(Lp) + 1) * t["f0"]
        Lh = t["level"][: len(Lp)]
        sel = [(i, f) for i, f in enumerate(k) if 600 <= f <= 3000]
        print(f"  {t['lab']}@{t['t'][0]:.2f} ({t['f0']:.0f} Hz) dB re H1, his / FD model: " + "  ".join(f"{f/1000:.2f}k {Lh[i]:4.0f}/{Lp[i]:4.0f}" for i, f in sel))
