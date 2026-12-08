"""VTL Prince, step 1: fit VocalTractLab's own vowel shapes (its human 3D tongue, jaw, lips, hyoid) to HIS vowel
resonances at his size, inside VocalTractLab's own parameter ranges (no free bends: every shape stays one its 3D
model can make, BUILD_RULES §0 rule 2 by construction). A shape shrunk by K has resonances / K, so the target for the
human-size shape is his resonance x K. Velum closed for the fit (VO, VS fixed).
Writes out/footing/prince_vtl.speaker (JD3 with the fitted "a", "6", "u", "i") and out/footing/vtl_vowels.json.
Run from the repo root: K=0.6 python scripts/footing/vtl_vowels.py"""
import os, re, json
import numpy as np
import vocaltractlab_cython as v
from scipy.optimize import minimize
from scipy.signal import find_peaks

K = float(os.environ.get("K", 0.6)); LAM = float(os.environ.get("LAM", 0.3))
SRC = os.path.join(os.path.dirname(v.__file__), "resources", "JD3.speaker")
# his vowels, phrase 1 (scripts/footing/vowels.py on his clip: F1 F2 F3, Hz)
HIS = {"a": [1080, 2118, 3724], "6": [826, 1972, 3206], "6_low": [826, 1972, 3206], "u": [372, 1319, 4116], "i": [362, 3342, 4274]}
W = np.array([1.0, 1.0, 0.7])
INFO = v.get_param_info("tract"); NAMES = [p["name"] for p in INFO]
LO = np.array([p["min"] for p in INFO]); HI = np.array([p["max"] for p in INFO]); RNG = HI - LO
FREE = [i for i, n in enumerate(NAMES) if n not in ("VS", "VO")]
F = np.arange(8192) * 44100 / 8192


def formants(s):
    m = v.tract_state_to_transfer_function(s, 8192)["magnitude_spectrum"]
    db = 20 * np.log10(m[F < 5500] + 1e-12); pk, _ = find_peaks(db, prominence=2.0)
    f = F[pk]; f = f[f > 120]
    return f[:3]


def cost(x, p0, tgt):
    s = p0.copy(); s[FREE] = np.clip(x, LO[FREE], HI[FREE])
    f = formants(s)
    if len(f) < 3:
        return 50.0
    e = 12 * np.log2(f / tgt)
    return float(np.sum(W * e ** 2) + LAM * np.sum(((s - p0) / RNG) ** 2) * 100)


out = {}
for name, his in HIS.items():
    tgt = np.array(his) * K; p0 = v.get_shape(name, "tract")
    best = None
    for start in range(3):
        x0 = p0[FREE] + (0 if start == 0 else np.random.default_rng(start).normal(0, 0.08, len(FREE)) * RNG[FREE])
        r = minimize(cost, np.clip(x0, LO[FREE], HI[FREE]), args=(p0, tgt), method="Powell",
                     bounds=list(zip(LO[FREE], HI[FREE])), options=dict(maxiter=4000, xtol=1e-3, ftol=1e-4))
        if best is None or r.fun < best.fun:
            best = r
    s = p0.copy(); s[FREE] = np.clip(best.x, LO[FREE], HI[FREE]); s = v.tract_state_to_limited_tract_state(s)
    f0, f1 = formants(p0), formants(s)
    out[name] = dict(params=s.tolist(), start=p0.tolist(), his=his, target=tgt.tolist(), before=(f0 / K).tolist(), after=(f1 / K).tolist())
    print(f"{name}: his {his} | VTL shrunk before {np.round(f0 / K).astype(int).tolist()} -> fitted {np.round(f1 / K).astype(int).tolist()}"
          f" | moved {np.round((s - p0)[FREE] / RNG[FREE], 2).tolist()}", flush=True)

spk = open(SRC).read()
for name, d in out.items():
    i = spk.index(f'<shape name="{name}">'); j = spk.index("</shape>", i)
    block = spk[i:j]
    for n, val in zip(NAMES, d["params"]):
        block = re.sub(rf'(<param name="{re.escape(n)}" value=")[^"]*(")', rf"\g<1>{val:.4f}\g<2>", block)
    spk = spk[:i] + block + spk[j:]
os.makedirs("out/footing", exist_ok=True)
open("out/footing/prince_vtl.speaker", "w").write(spk)
json.dump(dict(K=K, LAM=LAM, vowels=out), open("out/footing/vtl_vowels.json", "w"), indent=1)
print("wrote out/footing/prince_vtl.speaker")
