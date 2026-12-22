"""With the ledger's turbulent push on the folds (Step 3a: ~1 % of the jet's dynamic pressure), is the folds' upper
spectrum, read as his clip was (3-cycle frames, averaged), still so sensitive to the fold settings?
Frame 3 of his ũ (266.6 Hz), the fake's true shape and folds; fold size moved 0, ±2, ±4, ±8 %."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, time
import numpy as np
sys.path.insert(0,'/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0,'/home/user/VoiceClone')
import step8_folds as S
import step7_folds_fisher as FF
from prince_voice.onemouth import hybrid as H
turbf = float(sys.argv[1])
model, th = S._setup()
rng = np.random.default_rng(3); x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
fr = model.data["6"]["frames"][3]; f0t = float(fr["f0"]); kk = fr["k"]; sig = snd.sig_w[np.cumsum([0] + [len(f["k"]) for f in model.data["6"]["frames"]])[3]:][:len(kk)]
fs = S.FS_JUDGE
kern_s = S.kernels(model, snd.with_x(x_true), "6_ũ", fs)
from prince_voice.onemouth import identify as I
T = I.build_tract(model.SC, *model.T["6_ũ"], np.array([100.0]), snd.with_x(x_true), "6_ũ", None, "exact", sub="tree")
kern = H.kernels(T, n=1 << 15)
out = {}
for m in (0, -2, 2, -4, 4, -8, 8):
    F = S.F_TRUE.copy(); F[0] += 0.01 * m
    s_f = float(np.exp(F[0])); M = S.scale_folds(S.folds_base(), s_f)
    r = S.frame_flow(M, kern_s, S.PS0 * np.exp(F[1]), snd.stiff0[3] * s_f ** 2, np.exp(F[3]), F[2], None, f0t, 32, fs)
    levels = []
    for seed in range(3):
        sim = H.simulate3d(M, S.PS0 * np.exp(F[1]), kern, dur=1.2, zeta=float(np.exp(F[3])), stiff_scale=r["stiff"], dx0=float(F[2]), turbf=turbf, seed=seed)
        U = sim["U"]; n0 = int(0.3 * fs); W = int(round(3 * fs / f0t))
        for a in range(n0, len(U) - W, W):
            seg = U[:a + W]
            f0 = FF.precise_f0(seg, fs, f0t, tail=W / fs)
            amp = FF._amps(seg, fs, f0, 32, tail=W / fs)
            levels.append(20 * np.log10(np.maximum(amp, 1e-30) / amp[0]))
    Lm = np.mean(levels, 0); Ls = np.std(levels, 0)
    out[m] = dict(mean=Lm[kk - 1].tolist(), sd=Ls[kk - 1].tolist(), frames=len(levels))
    print(turbf, m, "frames", len(levels), flush=True)
f = kk * f0t
base = np.array(out[0]["mean"])
res = {}
for m in out:
    d = (np.array(out[m]["mean"]) - base) / sig
    res[m] = {b: round(float(np.sum(d[(f >= lo) & (f < hi)] ** 2)), 1) for b, (lo, hi) in {"0-2k": (0, 2000), "2-4k": (2000, 4000), "4-8k": (4000, 8001)}.items()}
sd = np.array(out[0]["sd"])
print("RESULT turbf", turbf, "misfit against size 0 by band:", res, "| the model's own frame-to-frame spread (dB) 0-2k/2-4k/4-8k:",
      [round(float(np.mean(sd[(f >= lo) & (f < hi)])), 2) for lo, hi in ((0, 2000), (2000, 4000), (4000, 8001))], flush=True)
json.dump(dict(turbf=turbf, k=kk.tolist(), f0=f0t, out=out, res=res), open(f"/home/user/VoiceClone/out/onemouth/diag13_{turbf}.json", "w"))
