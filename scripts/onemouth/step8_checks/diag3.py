import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, time, json
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
j = int(sys.argv[1]); mode = sys.argv[2]
model, th = S._setup()
fake = S.make_fake()
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
base = snd.at_folds(S.F_TRUE, fake["x_true"], 0)
unit = [0.01, 0.01, 0.0004, 0.01][j]
row = []
for m in (-8, -4, -2, -1, 1, 2, 4, 8):
    F = S.F_TRUE.copy(); F[j] += m * unit
    if mode == "fixed":
        r = snd.flow(fake["x_true"], F, keep=False, start=base["states"])
        if r is None: row.append((m, "silent")); continue
        res, _ = snd.resid(r[0], fake["x_true"]); row.append((m, round(float(res @ res), 1)))
    else:
        r = snd.at_folds(F, fake["x_true"], 2, start=base["states"], tr0=1.0)
        row.append((m, round(r["chi2"], 1)))
    print(S.F_NAMES[j], mode, row[-1], flush=True)
print("RESULT", S.F_NAMES[j], mode, "unit", unit, "base", round(base["chi2"], 1), row, flush=True)
