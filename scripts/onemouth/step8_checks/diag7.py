import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import folds as Fo
import step7_fast_full as FFP
import step7_folds_fisher as FF
ax = int(sys.argv[1])
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fr = model.data["6"]["frames"][3]; K = 32; tg = float(fr["f0"]); fs = 88200.0
kern = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
base = None; rows = []
unit = [0.01, 0.01, 0.0004, 0.01][ax]
for m in (0, -1, -2, -3, -4, -6, -8, -12, 1, 2, 3, 4, 6, 8, 12):
    F = S.F_TRUE.copy(); F[ax] += unit * m
    s_f = np.exp(F[0]); M = S.scale_folds(S.folds_base(), s_f)
    stf = snd.stiff0[3] * s_f**2 if base is None else base["stiff"] * (s_f / np.exp(S.F_TRUE[0]))**2
    st = None if base is None else base["state"]
    # the run itself, to measure the pulse
    r = S.frame_flow(M, kern, S.PS0*np.exp(F[1]), stf, np.exp(F[3]), F[2], st, tg, K, fs)
    if r is None: rows.append((m, None)); print(m, "silent", flush=True); continue
    if base is None: base = r
    U, _ = FFP.run(M, S.PS0*np.exp(F[1]), kern, r["stiff"], 0.2, fs, 40, np.exp(F[3]), F[2], state=r["state"])
    me = Fo.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=0.1)
    L = r["L"]; kd = int(np.argmin(L[13:31])) + 14
    rows.append(dict(m=m, OQ=round(me.get("OQ", np.nan), 4), NAQ=round(me.get("NAQ", np.nan), 4), H1H2=round(me.get("H1_H2", np.nan), 2),
                     slope=round(me.get("slope_dB_oct", np.nan), 2), dip_k=kd, L15=round(float(L[14]), 1), L25=round(float(L[24]), 1)))
    print(S.F_NAMES[ax], rows[-1], flush=True)
