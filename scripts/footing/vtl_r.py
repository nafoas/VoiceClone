"""VTL Prince, his ɹ: VocalTractLab has no shape for it, so its ɹ was only the lips closing from "6" into the m
(tone error 12-14 dB). Fit one VocalTractLab shape to his ɹ's resonances (scripts/footing/vowels.py on his clip:
408, 1817, 4448 Hz) at his size, inside VocalTractLab's ranges (as vtl_vowels.py), from START (default "6"), velum
shut, and add it to the speaker file as shape "r". Writes out/footing/prince_vtl_r.speaker.
Run from the repo root: python scripts/footing/vtl_r.py"""
import os, re
import numpy as np
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close
from scipy.optimize import minimize

K = float(os.environ.get("K", 0.6)); LAM = float(os.environ.get("LAM", 0.3)); START = os.environ.get("START", "6")
SPK = os.environ.get("SPEAKER", "models/candidates/prince_vtl.speaker")
_close(); _initialize(SPK)

INFO = v.get_param_info("tract"); NAMES = [p["name"] for p in INFO]
LO = np.array([p["min"] for p in INFO]); HI = np.array([p["max"] for p in INFO]); RNG = HI - LO
FREE = [i for i, n in enumerate(NAMES) if n not in ("VS", "VO")]
F = np.arange(8192) * 44100 / 8192; W = np.array([1.0, 1.0, 0.7])
HIS = np.array([408.0, 1817.0, 4448.0])
from scipy.signal import find_peaks


def formants(s):
    m = v.tract_state_to_transfer_function(s, 8192)["magnitude_spectrum"]
    db = 20 * np.log10(m[F < 5500] + 1e-12); pk, _ = find_peaks(db, prominence=2.0)
    f = F[pk]; return f[f > 120][:3]


def cost(x, p0, tgt):
    s = p0.copy(); s[FREE] = np.clip(x, LO[FREE], HI[FREE]); f = formants(s)
    if len(f) < 3:
        return 50.0
    return float(np.sum(W * (12 * np.log2(f / tgt)) ** 2) + LAM * np.sum(((s - p0) / RNG) ** 2) * 100)


tgt = HIS * K; p0 = v.get_shape(START, "tract"); best = None
for st in range(4):
    x0 = p0[FREE] + (0 if st == 0 else np.random.default_rng(st).normal(0, 0.08, len(FREE)) * RNG[FREE])
    r = minimize(cost, np.clip(x0, LO[FREE], HI[FREE]), args=(p0, tgt), method="Powell", bounds=list(zip(LO[FREE], HI[FREE])),
                 options=dict(maxiter=4000, xtol=1e-3, ftol=1e-4))
    if best is None or r.fun < best.fun:
        best = r
s = p0.copy(); s[FREE] = np.clip(best.x, LO[FREE], HI[FREE]); s = v.tract_state_to_limited_tract_state(s)
print(f"r: his {HIS.astype(int).tolist()} | from {START}: {np.round(formants(p0) / K).astype(int).tolist()} -> {np.round(formants(s) / K).astype(int).tolist()}")
print("params", dict(zip(NAMES, np.round(s, 2))))
spk = open(SPK).read(); i = spk.index(f'<shape name="{START}">'); j = spk.index("</shape>", i) + len("</shape>")
block = spk[i:j].replace(f'<shape name="{START}">', '<shape name="r">')
for n, val in zip(NAMES, s):
    block = re.sub(rf'(<param name="{re.escape(n)}" value=")[^"]*(")', rf"\g<1>{val:.4f}\g<2>", block)
spk = spk[:j] + "\n      " + block + spk[j:]
open("out/footing/prince_vtl_r.speaker", "w").write(spk); print("wrote out/footing/prince_vtl_r.speaker")
