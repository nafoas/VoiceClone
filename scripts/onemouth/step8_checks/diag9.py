import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, time
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import folds3d as F3
name = sys.argv[1]
SCR = "/home/user/VoiceClone/out/onemouth"
z = np.load('/home/user/VoiceClone/out/onemouth/r5_cover08.npz'); g0 = json.loads(str(z['g']))
var = {"ledger": {}, "strips16": dict(nstrip=16), "grid2x": dict(n_inf=12, n_med=20), "mesh_h02": dict(h=0.02), "modes60": dict(nmodes=60)}[name]
if name == "ledger":
    M = S.folds_base()
else:
    g = dict(g0, **var); t = time.time(); M = F3.build(g); gg = M.pop("g"); M["g"] = gg; M["w"] = float(M["w"])
    print(name, "built", round(time.time() - t), "s", flush=True)
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
F = S.F_TRUE
Ms = S.scale_folds(M, float(np.exp(F[0])))
out = {}
for fs in (176400.0,):
    kern = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
    for j in (0, 3, 6):
        fr = model.data["6"]["frames"][j]
        r = S.frame_flow(Ms, kern, S.PS0 * np.exp(F[1]), snd.stiff0[j] * np.exp(2 * F[0]), np.exp(F[3]), F[2], None, float(fr["f0"]), 32, fs)
        out[j] = None if r is None else [float(v) for v in r["L"]]
json.dump(out, open(f"{SCR}/diag9_{name}.json", "w"))
print(name, "done", flush=True)
