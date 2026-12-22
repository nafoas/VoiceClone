"""Can a refined fold model make the ledger model's flow with other fold settings? (frames 0, 3, 6; his bars widened)"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, time
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
from prince_voice.onemouth import folds3d as F3
from scipy.optimize import least_squares
name = sys.argv[1]
SCR = "/home/user/VoiceClone/out/onemouth"
z = np.load('/home/user/VoiceClone/out/onemouth/r5_cover08.npz'); g0 = json.loads(str(z['g']))
var = {"strips16": dict(nstrip=16), "grid2x": dict(n_inf=12, n_med=20), "grid4x": dict(n_inf=24, n_med=40), "strips32": dict(nstrip=32)}[name]
g = dict(g0, **var); M = F3.build(g); gg = M.pop("g"); M["g"] = gg; M["w"] = float(M["w"])
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fs = 176400.0
kern = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
J = (0, 3, 6)
frs = [model.data["6"]["frames"][j] for j in J]
offs = np.cumsum([0] + [len(fr["k"]) for fr in model.data["6"]["frames"]])
sigw = np.concatenate([snd.sig_w[offs[j]:offs[j + 1]] for j in J])
base = json.load(open(f"{SCR}/diag9_ledger.json"))
target = np.concatenate([np.array(base[str(j)])[fr["k"] - 1] for j, fr in zip(J, frs)])
states = {}
def flow(F, keep=True):
    Ms = S.scale_folds(M, float(np.exp(F[0])))
    out = []
    for j, fr in zip(J, frs):
        st, stf = states.get(j, (None, snd.stiff0[j] * np.exp(2 * F[0])))
        r = S.frame_flow(Ms, kern, S.PS0 * np.exp(F[1]), stf, np.exp(F[3]), F[2], st, float(fr["f0"]), int(fr["k"].max()), fs)
        if r is None: return None
        if keep: states[j] = (r["state"], r["stiff"])
        out.append(r["L"][fr["k"] - 1])
    return np.concatenate(out)
def res(F):
    L = flow(F, keep=False)
    return np.full(len(target), 30.0) if L is None else (L - target) / sigw
r0 = res(S.F_TRUE); flow(S.F_TRUE)
print(name, "at the same settings: misfit", round(float(r0 @ r0), 1), "values", len(r0), flush=True)
# 1-D sweep along the push, then local least squares over all four
best = (float(r0 @ r0), S.F_TRUE.copy())
for d in np.arange(-0.30, 0.301, 0.015):
    F = S.F_TRUE.copy(); F[1] += d
    r = res(F); c = float(r @ r)
    if c < best[0]: best = (c, F)
print(name, "push sweep best", round(best[0], 1), np.round(best[1], 3).tolist(), flush=True)
for sweep_axis in (3, 0):
    F0 = best[1]
    for d in np.arange(-0.2, 0.201, 0.02):
        F = F0.copy(); F[sweep_axis] += d
        r = res(F); c = float(r @ r)
        if c < best[0]: best = (c, F)
    print(name, f"sweep {S.F_NAMES[sweep_axis]} best", round(best[0], 1), np.round(best[1], 3).tolist(), flush=True)
sol = least_squares(res, best[1], x_scale=np.array([0.01, 0.01, 0.0005, 0.01]), diff_step=np.array([0.005, 0.005, 0.0003, 0.005]) / np.maximum(np.abs(best[1]), 1e-3), max_nfev=40, bounds=(S.F_LO, S.F_HI))
c = float(sol.fun @ sol.fun)
f = np.concatenate([fr["k"] * fr["f0"] for fr in frs])
print("RESULT", name, "same settings", round(float(r0 @ r0), 1), "-> refitted settings", round(c, 1), "of", len(r0), "values;",
      "settings", np.round(sol.x, 3).tolist(), "vs", np.round(S.F_TRUE, 3).tolist(),
      "per band after refit:", {f"{lo//1000}-{hi//1000}k": round(float(np.mean(sol.fun[(f >= lo) & (f < hi)] ** 2)), 2) for lo, hi in ((0, 2000), (2000, 4000), (4000, 8001))}, flush=True)
