"""Listening file: his phrase as his clip | checkpoint 8 | checkpoint 8's mouth with VocalTractLab's physics added
(vtl_mouth.py), per phrase, equal loudness over his voiced sounds (one gain per piece, nothing else done).

    python scripts/build/vtl_mouth_listen.py ck8.npy engine.npy [more.npy ...] reference/archive/NAME.wav
(any number of renders, each .npy or .wav at 48 kHz, played after his clip in the order given)
"""
import sys
from pathlib import Path

import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from build_catalogue import PHRASES  # noqa: E402

*INS, OUT = sys.argv[1:]
SR = 48000
X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
ys = [np.load(f) if f.endswith(".npy") else sf.read(f)[0] for f in INS]
VOICED = {"n", "ã", "ɐ˞", "ɹ", "m", "ũ", "i", "iː"}
gap = np.zeros(int(0.6 * SR)); pieces = []
for ph in PHRASES:
    a, b = ph[0][1] - 0.02, ph[-1][2] + 0.03
    vs = [(s, e) for l, s, e, _ in ph if l in VOICED]
    rx = np.sqrt(np.mean(np.concatenate([X[int(s * SR): int(e * SR)] for s, e in vs]) ** 2))
    segs = [X[int(a * SR): int(b * SR)]]
    for y in ys:
        ry = np.sqrt(np.mean(np.concatenate([y[int(s * SR): int(e * SR)] for s, e in vs]) ** 2))
        segs.append(y[int(a * SR): int(b * SR)] * rx / ry)
    k = 0.7 / max(np.abs(s_).max() for s_ in segs)
    for s_ in segs:
        pieces += [s_ * k, gap]
    pieces += [gap]
sf.write(ROOT / OUT, np.concatenate(pieces), SR)
print("wrote", OUT)
