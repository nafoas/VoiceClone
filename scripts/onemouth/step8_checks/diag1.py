import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, time, json, numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
which = sys.argv[1]
model, th = S._setup()
fake = S.make_fake(); print("fake made", flush=True)
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]
t = time.time()
if which == "truefolds_template":
    r = snd.at_folds(S.F_TRUE, x0, 6); print(which, round(r["chi2"],1), r["hist"], "widths off dB", np.round(8.686*(r["x"][:8]-fake["x_true"][:8]),1), round(time.time()-t), flush=True)
elif which == "truefolds_trueshape":
    r = snd.at_folds(S.F_TRUE, fake["x_true"], 2); print(which, round(r["chi2"],1), r["hist"], round(time.time()-t), flush=True)
elif which == "axes":
    base = snd.at_folds(S.F_TRUE, fake["x_true"], 0); print("base", round(base["chi2"],1), flush=True)
    for j, hs in enumerate([(0.1, 0.3), (0.1, 0.3), (0.002, 0.006), (0.1, 0.3)]):
        row = []
        for h in (-hs[1], -hs[0], hs[0], hs[1]):
            F = S.F_TRUE.copy(); F[j] += h
            r = snd.flow(fake["x_true"], F, keep=False, start=base["states"])
            if r is None: row.append("silent"); continue
            res,_ = snd.resid(r[0], fake["x_true"]); row.append(round(float(res@res),1))
        print(S.F_NAMES[j], "at -big -small +small +big:", row, flush=True)
