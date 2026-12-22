"""64-point folds: is the search's step rate (88.2 kHz) still a fair stand-in for the judge's (176.4 kHz)? The fake's
truth scored at each rate (the fake made at 176.4 kHz, its noise included), and the levels' difference between the
two rates in his widened bars, by band."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, copy
import numpy as np
sys.path.insert(0, '/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0, '/home/user/VoiceClone')
import step8_folds as S
fake = S.make_fake()
model, th = S._setup()
model = copy.copy(model); model.data = copy.deepcopy(model.data)
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
out = {}
for fs in (S.FS_SEARCH, 132300.0, S.FS_JUDGE):
    r = snd.flow(fake["x_true"], fake["F_true"], fs)
    r = snd.flow(fake["x_true"], fake["F_true"], fs)
    chi = (lambda q: float(q @ q))(snd.resid(r[0], fake["x_true"])[0]) if r is not None else None
    out[fs] = dict(chi2=chi, L=r[0].tolist() if r is not None else None)
    print(fs, "truth chi2", chi, flush=True)
f = np.concatenate([fr["k"] * fr["f0"] for fr in model.data[S.ST]["frames"]])
LJ = np.array(out[S.FS_JUDGE]["L"])
for fs in (S.FS_SEARCH, 132300.0):
    d = (np.array(out[fs]["L"]) - LJ) / snd.sig_w
    print("RESULT", fs, "vs 176.4 kHz, chi2 by band:",
          {b: round(float(np.sum(d[(f >= lo) & (f < hi)] ** 2)), 1) for b, (lo, hi) in {"0-2k": (0, 2000), "2-4k": (2000, 4000), "4-8k": (4000, 8001)}.items()},
          "truth chi2 at this rate", round(out[fs]["chi2"], 1), "at 176.4:", round(out[S.FS_JUDGE]["chi2"], 1), flush=True)
