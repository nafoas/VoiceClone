import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import folds as Fo
import step7_fast_full as FFP
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fr = model.data["6"]["frames"][3]; K = 30; tg = float(fr["f0"])
for fs in (88200.0, 176400.0):
    kern = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
    base = None
    print("fs", fs)
    for m in (0, -2, 2, -4, 4):
        F = S.F_TRUE.copy(); F[0] += 0.01 * m
        s_f = np.exp(F[0]); M = S.scale_folds(S.folds_base(), s_f)
        st = None if base is None else base["state"]; stf = (snd.stiff0[3] * s_f**2) if base is None else base["stiff"] * np.exp(2*0.01*m)
        r = S.frame_flow(M, kern, S.PS0*np.exp(F[1]), stf, np.exp(F[3]), F[2], st, tg, K, fs)
        if base is None: base = r
        # open quotient from the run's flow: fraction of cycle with U above 5% of its range
        print(f" size {m:+d}%: L(k=12..30) ", " ".join(f"{v:6.1f}" for v in r["L"][11:30]))
