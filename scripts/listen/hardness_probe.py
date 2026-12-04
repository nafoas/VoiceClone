"""Probe (2026-12-04, proposed to Da Boss, not yet in the score): consonant hardness (how distinct his n, m, r are), his clip vs renders.

Per consonant, measured on the level of his mouth's band (0.8-7 kHz) and his hum band (0-500 Hz), 1 ms steps:
  edge in / edge out : steepest change of the mouth band at the boundary (dB per 10 ms, +-25 ms around the label)
  depth              : how far the mouth band sits below the vowels beside it (dB, middles)
  hold               : share of the consonant spent within 3 dB of its deepest point (a held closure vs a dip)
  hum drop           : how far the hum band drops (dB; a hummed nasal keeps its hum)
    python scripts/listen/hardness_probe.py render.wav|.npy [...]
"""
import sys
import numpy as np
import soundfile as sf
from scipy.signal import stft

sys.path.insert(0, "scripts"); sys.path.insert(0, "scripts/build"); sys.path.insert(0, ".")
from build_catalogue import PHRASES

X, SR = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
SEG = [(l, s, e) for l, s, e, _ in PHRASES[0] if l not in ("_",)]
CONS = {"n", "m", "ɹ"}
WIN = int(0.008 * SR); HOP = int(0.001 * SR)


def bands(y):
    f, t, Z = stft(y, SR, nperseg=WIN, noverlap=WIN - HOP, nfft=2048, boundary=None, padded=False)
    P = np.abs(Z) ** 2; t = t
    db = lambda lo, hi: 10 * np.log10(P[(f >= lo) & (f < hi)].sum(0) + 1e-12)
    return t, db(800, 7000), db(0, 500)


def med(t, v, a, b):
    m = (t >= a) & (t < b); return float(np.median(v[m]))


def measure(y):
    t, mo, hu = bands(y); out = {}
    for i, (l, s, e) in enumerate(SEG):
        if l not in CONS:
            continue
        nb = [SEG[j] for j in (i - 1, i + 1) if 0 <= j < len(SEG) and SEG[j][0] not in CONS | {"ɕ"}]
        mid = lambda a, b: (a + 0.2 * (b - a), b - 0.2 * (b - a))
        vm = np.mean([med(t, mo, *mid(a, b)) for _, a, b in nb]); vh = np.mean([med(t, hu, *mid(a, b)) for _, a, b in nb])
        cm = med(t, mo, *mid(s, e)); ch = med(t, hu, *mid(s, e))
        d = lambda tt: np.interp(tt + 0.005, t, mo) - np.interp(tt - 0.005, t, mo)
        def edge(b, sign):
            tt = np.arange(b - 0.025, b + 0.025, 0.001); v = sign * d(tt)
            return float(v.max())
        ein = edge(s, -1) if i > 0 else np.nan     # the mouth band falls into the consonant
        eout = edge(e, +1)                           # and rises out of it
        m = (t >= s) & (t < e); lo = mo[m].min(); hold = float(np.mean(mo[m] <= lo + 3))
        out[f"{l}@{s:.2f}"] = dict(edge_in=ein, edge_out=eout, depth=vm - cm, hold=hold, hum_drop=vh - ch)
    return out


if __name__ == "__main__":
    rows = [("his", measure(X))]
    for p in sys.argv[1:]:
        y = np.load(p) if p.endswith(".npy") else sf.read(p)[0]
        y = y.mean(1) if y.ndim > 1 else y
        rows.append((p.rsplit("/", 1)[-1].rsplit(".", 1)[0][-10:], measure(y)))
    keys = list(rows[0][1])
    for q in ("edge_in", "edge_out", "depth", "hold", "hum_drop"):
        print(f"\n{q}:{'':6}" + "".join(f"{k:>10}" for k in keys))
        for nm, m in rows:
            print(f"{nm:12}" + "".join(f"{m[k][q]:10.2f}" for k in keys))
