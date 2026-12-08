"""docs/L_REVIEW.md, Finding 1: how much brighter than his each judged piece's n's and m are in the "l" band.

Every piece in the verdict ledger (reference/archive/ear_verdicts.json) is cut to his clip's timeline. For each nasal,
over its middle: the level of each 1/2-octave band (centres 500 Hz x 2^(k/4)) relative to the same stretch's own
hum (0.2-0.5 kHz). Printed: his levels, then each piece minus his, as the mean over 0.7-1.7 kHz / at 1.4 kHz (dB).
Then the second resonance (F2) of the "a" after the first n, every 10 ms (Praat Burg, ceiling 9 kHz, 20 ms window).
Run from the repo root: python scripts/review/excess.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts/listen"))
import numpy as np, soundfile as sf, parselmouth as pm
from hardness_ear_check import cut

SR = 48000
X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
C = 500 * 2 ** (np.arange(0, 11) / 4)
SEL, I14 = (C >= 700) & (C <= 1700), int(np.argmin(abs(C - 1414)))
SPANS = {"1st n": (0.07, 0.14), "2nd n": (0.31, 0.365), "m": (0.535, 0.60), "last n": (0.745, 0.785)}


def prof(y, s, e):
    n = int(e * SR) - int(s * SR); seg = y[int(s * SR): int(s * SR) + n] * np.hanning(n)
    P = np.abs(np.fft.rfft(seg, 2 ** 15)) ** 2; f = np.fft.rfftfreq(2 ** 15, 1 / SR)
    hum = P[(f >= 200) & (f < 500)].sum()
    return np.array([10 * np.log10(P[(f >= x / 2 ** (1 / 8)) & (f < x * 2 ** (1 / 8))].sum() / hum) for x in C])


H = {k: prof(X, *v) for k, v in SPANS.items()}
print("his levels re his hum (dB), band centres " + " ".join(f"{x:.0f}" for x in C))
for k in SPANS:
    print(f"  {k:7}" + " ".join(f"{v:6.0f}" for v in H[k]) + f"   0.7-1.7 kHz mean {H[k][SEL].mean():.1f}")
led = json.load(open(ROOT / "reference/archive/ear_verdicts.json"))
print("\npiece minus his: mean over 0.7-1.7 kHz / at 1.4 kHz (dB)\n" + " " * 22 + "".join(f"{k:>16}" for k in SPANS))
Y = {}
for name, (file, piece) in led["pieces"].items():
    y = Y[name] = cut(file, piece, X)
    row = []
    for k, v in SPANS.items():
        p = prof(y, *v); row.append(f"{np.mean(p[SEL] - H[k][SEL]):+5.1f} / {p[I14] - H[k][I14]:+4.0f}")
    print(f"{name:22}" + "".join(f"{r:>16}" for r in row))
ts = np.arange(0.155, 0.31, 0.01)
print("\nF2 (Hz) of the 'a' after the first n, at " + " ".join(f"{t:.3f}" for t in ts))
for name, w in [("his", X)] + [(k, Y[k]) for k in ("ck8", "baseline_2026-12-04", "nan2_now", "nan2_coart")]:
    fm = pm.Sound(w[: int(0.45 * SR)], SR).to_formant_burg(0.005, 5, 9000, 0.02, 50)
    print(f"  {name:20}" + " ".join(f"{fm.get_value_at_time(2, t):5.0f}" for t in ts))
