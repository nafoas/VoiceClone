import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, time, json
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
j = int(sys.argv[1])
model, th = S._setup()
fake = S.make_fake()
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
base = snd.at_folds(S.F_TRUE, fake["x_true"], 0)
bands = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8001)]
unit = [0.01, 0.01, 0.0004, 0.01][j]
rows = {}
for m in (-8, -4, -2, 0, 2, 4, 8):
    F = S.F_TRUE.copy(); F[j] += m * unit
    r = snd.flow(fake["x_true"], F, keep=False, start=base["states"])
    if r is None: rows[m] = "silent"; continue
    res, _ = snd.resid(r[0], fake["x_true"])
    dL = r[0] - fake["L_true"]
    rows[m] = dict(chi2={f"{a}-{b}": round(float(np.sum(res[(snd.fk >= a) & (snd.fk < b)] ** 2)), 1) for a, b in bands},
                   flow_change_db={f"{a}-{b}": round(float(np.sqrt(np.mean(dL[(snd.fk >= a) & (snd.fk < b)] ** 2))), 2) for a, b in bands})
    print(S.F_NAMES[j], m, rows[m], flush=True)
print("values per band", {f"{a}-{b}": int(np.sum((snd.fk >= a) & (snd.fk < b))) for a, b in bands})
print("bars (widened) median per band", {f"{a}-{b}": round(float(np.median(snd.sig_w[(snd.fk >= a) & (snd.fk < b)])), 2) for a, b in bands})
