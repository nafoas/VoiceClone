"""Is the joint downhill step (joint_lm) itself weak? The true anatomy, judged below 4 kHz, from (a) the true folds and
a wrong (template) shape, (b) the ledger folds and the template shape; 15 iterations, every try printed."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, time
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
which = sys.argv[1]
model, th = S._setup()
fake = S.make_fake()
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
snd.fmax = 4000.0
x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]
t = snd.at_folds(S.F_TRUE, fake["x_true"], 0)
print("truth itself below 4 kHz:", round(t["chi2"], 1), "values", len(t["res"]), flush=True)
F0 = {"truefolds": S.F_TRUE, "ledger": S.F_LEDGER}[which]
cur = snd.at_folds(F0, x0, 3)
print(which, "after alternation", round(cur["chi2"], 1), cur["hist"], flush=True)
t0 = time.time()
for fstep, name in ((S.F_STEP, "coarse"), (S.F_STEP_FINE, "fine")):
    cur = S.joint_lm(snd, cur, 10, lambda s: print(s, flush=True), fstep=fstep)
    print(which, name, "->", round(cur["chi2"], 1), "F", np.round(cur["F"], 3).tolist(), "true", np.round(S.F_TRUE, 3).tolist(),
          "widths off dB", np.round(8.686 * (cur["x"][:8] - fake["x_true"][:8]), 1).tolist(), round(time.time() - t0), "s", flush=True)
