"""Clicks: brief spikes (an engine artefact his clip never has). 1.5-ms frames of energy in four bands (0.5-1.5, 1.5-3,
3-6, 6-10 kHz); a click is a frame more than TH dB (10) above both frames 4.5 ms either side, in any band (the 12-08
velum click was +27 dB at 1.5-3 kHz, a band the "ee" leaves nearly empty, and only +5 dB over 1-8 kHz). Prints each
click's time, band and height, his clip first (advisory). Run from the repo root:
python scripts/footing/stripes.py out/footing/a.npy [b.npy ...]"""
import os, sys, numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
SR = 48000; X = sf.read("reference/source/prince_reference.wav")[0].mean(1)
BANDS = [(500, 1500), (1500, 3000), (3000, 6000), (6000, 10000)]
SOS = [butter(6, b, "bp", fs=SR, output="sos") for b in BANDS]; TH = float(os.environ.get("TH", 10))


def stripes(y, a=0.04, b=1.10):
    out = []; n = int(0.0015 * SR)
    for (lo, hi), sos in zip(BANDS, SOS):
        h = sosfiltfilt(sos, y[: int(1.15 * SR)])
        e = 10 * np.log10(np.array([np.mean(h[i: i + n] ** 2) for i in range(0, len(h) - n, n)]) + 1e-14)
        for k in range(3, len(e) - 3):
            d = e[k] - max(e[k - 3], e[k + 3])
            if a <= k * 0.0015 <= b and d > TH and e[k] >= e[k - 1] and e[k] >= e[k + 1]:
                out.append((round(k * 0.0015, 4), f"{lo / 1000:g}-{hi / 1000:g}k", round(float(d), 1)))
    return sorted(out)


if __name__ == "__main__":
    for nm, y in [("his", X)] + [(f.split("/")[-1][:-4], np.load(f)) for f in sys.argv[1:]]:
        s = stripes(y); print(f"{nm:14} {len(s)}: {s}")
