"""docs/L_REVIEW.md section 5: the "a" of "nan" in every judged piece. Its first three resonances and their widths over
its middle (0.20-0.28 s; Praat Burg, ceiling 9 kHz, 20 ms window, medians), and its hiss (6-16 kHz relative to
0.15-6 kHz over 0.18-0.29 s). Run from the repo root: python scripts/review/vowel.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts")); sys.path.insert(0, str(ROOT / "scripts/listen"))
import numpy as np, soundfile as sf, parselmouth as pm
from hardness_ear_check import cut

SR = 48000
X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
led = json.load(open(ROOT / "reference/archive/ear_verdicts.json"))


def formants(y, a=0.20, b=0.28):
    fm = pm.Sound(y[: int(0.45 * SR)], SR).to_formant_burg(0.005, 5, 9000, 0.02, 50); ts = np.arange(a, b, 0.005)
    F = [np.nanmedian([fm.get_value_at_time(i, t) for t in ts]) for i in (1, 2, 3)]
    B = [np.nanmedian([fm.get_bandwidth_at_time(i, t) for t in ts]) for i in (1, 2, 3)]
    return F, B


def hiss(y, a=0.18, b=0.29):
    seg = y[int(a * SR): int(b * SR)] * np.hanning(int(b * SR) - int(a * SR))
    P = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR)
    return 10 * np.log10(P[(f > 6000) & (f < 16000)].sum() / P[(f > 150) & (f < 6000)].sum())


print("piece                  F1    F2    F3 | width F1 F2 F3 (Hz) | hiss (dB)")
for name, w in [("his", X)] + [(k, cut(*v, X)) for k, v in led["pieces"].items()]:
    F, B = formants(w)
    print(f"{name:20} {F[0]:5.0f} {F[1]:5.0f} {F[2]:5.0f} | {B[0]:5.0f} {B[1]:5.0f} {B[2]:5.0f} | {hiss(w):6.1f}")
