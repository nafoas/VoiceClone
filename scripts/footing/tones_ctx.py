"""Tone error in context: each voiced sound of phrase 1 in a render, decomposed into its tones exactly as his targets
were (mouth_inverse.targets: ee_decompose over the labelled span, middle 60 %, levels re the 1st tone), compared
with his tone by tone over 150-4000 Hz (floor -58 dB). Advisory numbers (rule 6).
Run from the repo root: python scripts/footing/tones_ctx.py out/footing/a.npy [b.npy ...]"""
import os, sys
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
FILES = sys.argv[1:]
sys.path.insert(0, "scripts/build"); sys.argv = sys.argv[:1]
import numpy as np
import mouth_inverse as M

SR = 48000; LO, HI = 150, 4000


def levels(y, s, e, tag):
    d = M.DC.decompose(y[int((s - 0.015) * SR): int((e + 0.015) * SR)], SR, tag)
    A = d["A"]; ok = ~np.isnan(A[:, 0])
    if ok.sum() < 4:
        return None, None
    n = ok.sum(); mid = slice(n // 5, n - n // 5 or None)
    dB = 20 * np.log10(A[ok][mid] + 1e-12); dB -= dB[:, :1]
    return np.nanmedian(dB, 0)[:M.NH], float(np.median(d["F0"]))


T1 = [t for t in M.T if t["t"][1] <= 1.05]   # phrase 1
print("tone error in context, dB rms over 150-4000 Hz (his targets, phrase 1)")
print(" " * 16 + " ".join(f"{t['lab']:>3}@{t['t'][0]:.2f}" for t in T1) + "   mean")
for fn in FILES:
    y = np.load(fn); errs = []
    for t in T1:
        lv, f0 = levels(y, *t["t"], f"ctx{int(t['t'][0] * 1000)}")
        if lv is None:
            errs.append(np.nan); continue
        k = np.arange(1, M.NH + 1) * t["f0"]; his = t["level"][:M.NH]
        sel = (k >= LO) & (k <= HI) & ~np.isnan(his) & ~np.isnan(lv)
        d = np.maximum(lv[sel], M.FLOOR) - np.maximum(his[sel], M.FLOOR)
        errs.append(float(np.sqrt(np.mean(d ** 2))))
    print(f"{os.path.basename(fn)[:-4]:15} " + " ".join(f"{e:8.1f}" for e in errs) + f"   {np.nanmean(errs):5.1f}")
