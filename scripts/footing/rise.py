"""Release abruptness (advisory, rule 6): an n is abrupt at its release, an l glides. Prints, at each nasal release, the 1-2 kHz and 2-4 kHz band rise (dB) from the murmur's last 20 ms
to the vowel 20-40 ms later, and the steepest rise over 10 ms (5-ms hops, 10-ms windows). Run from the repo root: python scripts/footing/rise.py out/footing/p12.npy ... (renders, 48 kHz npy)."""
import sys, numpy as np, soundfile as sf
X = sf.read("reference/source/prince_reference.wav")[0].mean(1); SR = 48000
ys = {"his": X}; ys.update({f.split("/")[-1][:-4]: np.load(f) for f in sys.argv[1:]})
REL = {"n1": 0.155, "n2": 0.375, "m": 0.61, "n3": 0.79}   # his releases (as edges.py)
B = ((1000, 2000), (2000, 4000))
def lev(y, t, w, lo, hi):
    i0 = int(round((t - w / 2) * SR)); n = int(w * SR); seg = y[i0:i0 + n] * np.hanning(n)
    P = np.abs(np.fft.rfft(seg)) ** 2; f = np.fft.rfftfreq(n, 1 / SR); return 10 * np.log10(P[(f >= lo) & (f < hi)].sum() / n + 1e-20)
print("per release: band rise murmur(-30..-10 ms) -> vowel(+20..+40 ms) dB, steepest 10-ms rise dB | 1-2 kHz ; 2-4 kHz")
for k, y in ys.items():
    row = f"{k[:12]:12}"
    for lab, tr in REL.items():
        out = []
        for lo, hi in B:
            pre = lev(y, tr - 0.02, 0.02, lo, hi); post = lev(y, tr + 0.03, 0.02, lo, hi)
            tt = np.arange(tr - 0.04, tr + 0.04, 0.005); L = np.array([lev(y, t, 0.01, lo, hi) for t in tt])
            out.append(f"{post - pre:+4.0f}/{np.max(L[2:] - L[:-2]):3.0f}")
        row += f" | {lab} " + " ".join(out)
    print(row)
