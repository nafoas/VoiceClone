"""Footing ladder listening file: phrase 1 ("Nannarmunis"), 0.03-1.00 s (up to the end of the "ee"; the final hiss is
left out because only VocalTractLab's own synthesizer makes it). Each piece at his voiced loudness (RMS over
0.05-0.99 s), 10 ms fades, 0.6 s gaps. Nothing else is done to any piece.
    1 his clip
    2 VocalTractLab's own full human synthesizer, its own pitch (out/footing/p1_human.wav)
    3 the same, at his pitch (p1_human_hi.wav)
    4 VocalTractLab's human articulation shrunk to his size (x0.6), in his engine: his buzz, his nose, his head
      (vtl_neutral.npy, render_footing.py SHAPES=vtl PHYS=neutral)
    5 our current mouth (bun_fixN.npy = nan2's "now")
Run from the repo root after vtl_human.py and the two renders: python scripts/footing/ladder.py"""
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

SR = 48000; A, B = 0.03, 1.00
X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
def wav44(p): y, sr = sf.read(p); return resample_poly(y, 160, 147)
P = [X, wav44("out/footing/p1_human.wav"), wav44("out/footing/p1_human_hi.wav"),
     np.load("out/footing/vtl_neutral.npy"), np.load("out/footing/bun_fixN.npy")]
rms = lambda w: np.sqrt(np.mean(w[int(0.05 * SR): int(0.99 * SR)] ** 2))
ref = rms(X); fade = np.r_[np.linspace(0, 1, int(0.01 * SR))]
out = []
for y in P:
    y = np.r_[y, np.zeros(SR)][: len(X)] * ref / rms(y); seg = y[int(A * SR): int(B * SR)].copy()
    seg[: len(fade)] *= fade; seg[-len(fade):] *= fade[::-1]; out += [seg, np.zeros(int(0.6 * SR))]
y = np.concatenate(out); y *= 0.7 / np.abs(y).max()
sf.write("reference/archive/footing1.wav", y, SR, subtype="PCM_24")
print("wrote reference/archive/footing1.wav", round(len(y) / SR, 2), "s")
