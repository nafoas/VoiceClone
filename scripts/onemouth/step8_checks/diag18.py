"""At the point the 64-point search found for the truth: the score from a cold start and warm, at 88.2 and 176.4
kHz, frame by frame. Do the folds have more than one way of vibrating there (the search's warm chain in one, the
judge's cold start in another)?"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, copy
import numpy as np
sys.path.insert(0, '/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0, '/home/user/VoiceClone')
import step8_folds as S
res = json.load(open('/home/user/VoiceClone/analysis/onemouth/step8_folds_test_k64.json'))
name = sys.argv[1] if len(sys.argv) > 1 else "truth"
x = np.array(res[name]["x"]); F = np.array(res[name]["F"])
fake = S.make_fake()
model, th = S._setup()
model = copy.copy(model); model.data = copy.deepcopy(model.data)
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
scale = {"truth": 1.0, "size x1.08": 1.08, "size x0.90": 0.90, "size x1.25": 1.25}[name]
th2 = th.copy(); th2.shared["scale"] = float(np.log(scale))
snd = S.Sound(model, th2, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
nk = np.cumsum([0] + [len(fr["k"]) for fr in model.data[S.ST]["frames"]])
for fs in (S.FS_SEARCH, S.FS_JUDGE):
    for k in range(3):
        r = snd.flow(x, F, fs)
        if r is None:
            print(fs, k, "silent"); continue
        q, g = snd.resid(r[0], x)
        per = [round(float(q[nk[j]:nk[j + 1]] @ q[nk[j]:nk[j + 1]]), 1) for j in range(len(nk) - 1)]
        print("RESULT", fs, "run", k, "(0 cold, then warm)", "chi2", round(float(q @ q), 1), "per frame", per,
              "stiff", [round(float(n_[1]), 4) for n_ in r[1]], flush=True)
