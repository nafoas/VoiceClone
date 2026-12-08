"""Murmur cues per render, against his clip: (1) each nasal's band levels re its 1st tone (0.5-1, 1-2, 2-4, 4-8 kHz);
(2) the 2-8 kHz jump at each release (murmur 20-30 ms before vs the vowel 60 ms after). Run from the repo root:
python scripts/footing/edges.py out/footing/a.npy ..."""
import sys, numpy as np, soundfile as sf
SR = 48000; X = sf.read("reference/source/prince_reference.wav")[0].mean(1)
W = {"n1": ((0.08, 0.14), 258), "n2": ((0.31, 0.365), 215), "m": ((0.535, 0.60), 220), "n3": ((0.745, 0.785), 264)}
REL = {"n1": 0.155, "n2": 0.375, "m": 0.61, "n3": 0.79}
BANDS = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))


def bands(y, a, b, f0):
    seg = y[int(a * SR): int(b * SR)]; n = len(seg); P = np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / SR)
    h = P[(f > 0.7 * f0) & (f < 1.3 * f0)].sum(); return np.array([10 * np.log10(P[(f >= lo) & (f < hi)].sum() / h + 1e-30) for lo, hi in BANDS])


def bl(y, t, w=0.01):
    seg = y[int((t - w / 2) * SR): int((t + w / 2) * SR)]; P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR)
    return 10 * np.log10(P[(f >= 2000) & (f < 8000)].sum() + 1e-20)


def row(y):
    b = {k: bands(y, *w[0], w[1]) for k, w in W.items()}
    j = {k: bl(y, r - 0.025) - bl(y, r + 0.06) for k, r in REL.items()}
    return b, j


H = row(X)
if __name__ == "__main__":
    print("bands re 1st tone (0.5-1/1-2/2-4/4-8 kHz) minus his; release jump 2-8 kHz (murmur - vowel)")
    for nm in ["his"] + sys.argv[1:]:
        b, j = H if nm == "his" else row(np.load(nm))
        lab = nm.split("/")[-1].replace(".npy", "")
        print(f"{lab:16}" + " | ".join(f"{k} " + ("" if nm == "his" else " ".join(f"{v:+4.0f}" for v in b[k] - H[0][k])) + f" jump {j[k]:+4.0f}" for k in W))
