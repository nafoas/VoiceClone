"""The turbulent push's strength against his own irregularity: jitter, shimmer (Step 3a's measures) on frame 3 of
the fake's ũ, the true folds; and the spread of the 3-cycle frames' harmonics by band."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import hybrid as H, folds as Fo, identify as I
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fr = model.data["6"]["frames"][3]; f0t = float(fr["f0"])
kern_s = S.kernels(model, snd.with_x(x_true), "6_ũ", S.FS_JUDGE)
T = I.build_tract(model.SC, *model.T["6_ũ"], np.array([100.0]), snd.with_x(x_true), "6_ũ", None, "exact", sub="tree")
kern = H.kernels(T, n=1 << 15)
F = S.F_TRUE; s_f = float(np.exp(F[0])); M = S.scale_folds(S.folds_base(), s_f)
r = S.frame_flow(M, kern_s, S.PS0 * np.exp(F[1]), snd.stiff0[3] * s_f ** 2, np.exp(F[3]), F[2], None, f0t, 32, S.FS_JUDGE)
for turbf in (0.0, 0.1, 0.3, 0.5, 1.0):
    sim = H.simulate3d(M, S.PS0 * np.exp(F[1]), kern, dur=1.5, zeta=float(np.exp(F[3])), stiff_scale=r["stiff"], dx0=float(F[2]), turbf=turbf, seed=1)
    m = Fo.measures(dict(U=sim["U"], g=sim["g"], fs=sim["fs"]), tail=1.0)
    print("RESULT turbf", turbf, {k: round(m[k], 3) for k in ("jitter_pct", "shimmer_dB", "H1_H2", "NAQ") if k in m}, flush=True)
