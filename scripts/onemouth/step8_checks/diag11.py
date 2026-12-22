"""The folds' flow grid: does the sound settle as the grid is refined? Same fold settings, frames 0, 3, 6; pairwise
misfit over his values (widened bars) and per-run cost."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, time
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import folds3d as F3
SCR = "/home/user/VoiceClone/out/onemouth"
z = np.load('/home/user/VoiceClone/out/onemouth/r5_cover08.npz'); g0 = json.loads(str(z['g']))
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fs = 176400.0
kern = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
J = (0, 3, 6); frs = [model.data["6"]["frames"][j] for j in J]
offs = np.cumsum([0] + [len(fr["k"]) for fr in model.data["6"]["frames"]])
sigw = np.concatenate([snd.sig_w[offs[j]:offs[j + 1]] for j in J])
F = S.F_TRUE
flows = {}; cost = {}
for name, var in (("K16 (ledger)", {}), ("K32", dict(n_inf=12, n_med=20)), ("K64", dict(n_inf=24, n_med=40)), ("K128", dict(n_inf=48, n_med=80))):
    if var:
        M = F3.build(dict(g0, **var)); M["g"] = M.pop("g"); M["w"] = float(M["w"])
    else:
        M = S.folds_base()
    Ms = S.scale_folds(M, float(np.exp(F[0])))
    out = []; t = time.time(); runs = 0
    for j, fr in zip(J, frs):
        r = S.frame_flow(Ms, kern, S.PS0 * np.exp(F[1]), snd.stiff0[j] * np.exp(2 * F[0]), np.exp(F[3]), F[2], None, float(fr["f0"]), int(fr["k"].max()), fs)
        out.append(None if r is None else r["L"][fr["k"] - 1]); runs += 0 if r is None else r["runs"]
    cost[name] = round((time.time() - t) / max(runs, 1), 2)
    flows[name] = None if any(o is None for o in out) else np.concatenate(out)
    print(name, "seconds per 0.8 s run", cost[name], flush=True)
names = list(flows)
for i in range(len(names)):
    for j in range(i + 1, len(names)):
        a, b = flows[names[i]], flows[names[j]]
        if a is None or b is None: print(names[i], names[j], "silent"); continue
        d = (a - b) / sigw
        print("RESULT", names[i], "vs", names[j], "misfit", round(float(d @ d), 1), "of", len(d), flush=True)
