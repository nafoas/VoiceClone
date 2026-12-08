"""Isolating A/B for the L (BUILD_RULES §0 rule 5; diagnostic rungs, rule 3: never his voice).
Swap ONLY the nasal murmurs (his labels: n .05-.155, n .30-.375, m .52-.61, n .73-.79) between his clip and our current
mouth (bun_fixN = nan2's "now"), and then the murmurs plus 40 ms of the vowel after each release. Both are first set to
his voiced loudness (RMS over 0.05-0.99 s); each segment keeps its own level; 6 ms raised-cosine crossfades.
    1 his clip
    2 his clip with OUR murmurs              -> L if the murmur is what makes the L
    3 ours with HIS murmurs                  -> N if the murmur is enough to make an N
    4 ours with his murmurs + his 40 ms after each release (the onset of the vowel)
    5 his clip with our murmurs + our 40 ms after each release
Writes reference/archive/splice1.wav (or OUTWAV=...). Run from the repo root: python scripts/footing/splice.py [ours.npy]"""
import os
import sys, numpy as np, soundfile as sf

SR = 48000; A, B = 0.03, 1.00
X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
OURS = sys.argv[1] if len(sys.argv) > 1 else "out/footing/bun_fixN.npy"
Y = np.load(OURS); Y = np.r_[Y, np.zeros(SR)][: len(X)]
rms = lambda w: np.sqrt(np.mean(w[int(0.05 * SR): int(0.99 * SR)] ** 2))
Y = Y * rms(X) / rms(Y)
NAS = [(0.05, 0.155), (0.30, 0.375), (0.52, 0.61), (0.73, 0.79)]
XF = int(0.006 * SR)


def mask(segs):
    """1 inside the segments, 0 outside, raised-cosine ramps of XF centred on each boundary."""
    m = np.zeros(len(X)); r = 0.5 - 0.5 * np.cos(np.linspace(0, np.pi, XF))
    for s, e in segs:
        i, j = int(s * SR) - XF // 2, int(e * SR) - XF // 2
        m[i: i + XF] = np.maximum(m[i: i + XF], r); m[i + XF: j] = 1; m[j: j + XF] = np.maximum(m[j: j + XF], r[::-1])
    return m


def swap(base, donor, segs):
    m = mask(segs); return base * (1 - m) + donor * m


after = [(s, e + 0.04) for s, e in NAS]
P = [X, swap(X, Y, NAS), swap(Y, X, NAS), swap(Y, X, after), swap(X, Y, after)]
fade = np.linspace(0, 1, int(0.01 * SR)); out = []
for y in P:
    seg = y[int(A * SR): int(B * SR)].copy(); seg[: len(fade)] *= fade; seg[-len(fade):] *= fade[::-1]
    out += [seg, np.zeros(int(0.6 * SR))]
y = np.concatenate(out); y *= 0.7 / np.abs(y).max()
OW = os.environ.get("OUTWAV", "reference/archive/splice1.wav"); sf.write(OW, y, SR, subtype="PCM_24")
print("wrote", OW, round(len(y) / SR, 2), "s")
