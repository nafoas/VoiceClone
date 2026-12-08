"""Morning listening file: phrase 1 ("Nannarmunis") 0.03-1.00 s, each piece at his voiced loudness (RMS over
0.05-0.99 s), 10 ms fades, 0.6 s gaps; nothing else done to any piece. Pieces: his clip, then each .npy given.
Run from the repo root: python scripts/footing/morning.py reference/archive/NAME.wav out/footing/a.npy out/footing/b.npy ..."""
import sys, numpy as np, soundfile as sf

SR = 48000; A, B = 0.03, 1.00
X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
P = [X] + [np.load(p) for p in sys.argv[2:]]
rms = lambda w: np.sqrt(np.mean(w[int(0.05 * SR): int(0.99 * SR)] ** 2))
ref = rms(X); fade = np.linspace(0, 1, int(0.01 * SR)); out = []
for y in P:
    y = np.r_[y, np.zeros(SR)][: len(X)] * ref / rms(y); seg = y[int(A * SR): int(B * SR)].copy()
    seg[: len(fade)] *= fade; seg[-len(fade):] *= fade[::-1]; out += [seg, np.zeros(int(0.6 * SR))]
y = np.concatenate(out); y *= 0.7 / np.abs(y).max()
sf.write(sys.argv[1], y, SR, subtype="PCM_24")
print("wrote", sys.argv[1], round(len(y) / SR, 2), "s,", len(P), "pieces")
