"""His clip, read for analysis only (never changed for playing), and its segments (analysis/IPA_TRANSCRIPTION.md)."""
from pathlib import Path
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
CLIP = ROOT / "reference/source/prince_reference.wav"

# (label, start s, end s): the 19 segments of analysis/IPA_TRANSCRIPTION.md (fades kept as their own stretches)
SEGMENTS = [
    ("nː", 0.05, 0.16), ("ã", 0.16, 0.30), ("n", 0.30, 0.38), ("ɐ˞", 0.38, 0.47), ("ɹ", 0.47, 0.52),
    ("m", 0.52, 0.61), ("ũ", 0.61, 0.73), ("n", 0.73, 0.79), ("iː", 0.79, 0.99), ("ɕ", 1.02, 1.11),
    ("p", 1.47, 1.52), ("iː", 1.52, 1.60), ("fade", 1.60, 1.70), ("t", 1.72, 1.76), ("iː", 1.77, 1.90),
    ("fade", 1.90, 2.00), ("t", 2.04, 2.08), ("iː", 2.09, 2.30), ("fade", 2.30, 2.40),
]
PAUSE = (1.15, 1.44)          # the background, nothing of his voice (ONE_MOUTH_PLAN 3.4)
NOISY = {"ɕ", "p", "t"}       # hiss and bursts (measured as noise spectra)


def load():
    """Mono mix of the two channels (as all earlier analyses), at 48 kHz, plus how the two channels differ."""
    X, sr = sf.read(CLIP)
    a, b = X[:, 0], X[:, 1]
    m = X.mean(1)
    diff_db = 20 * np.log10(np.sqrt(np.mean((a - b) ** 2)) / np.sqrt(np.mean(m ** 2)))
    return m, sr, {"channels": int(X.shape[1]), "sr": int(sr), "dur_s": len(m) / sr,
                   "corr": float(np.corrcoef(a, b)[0, 1]), "diff_re_mix_db": float(diff_db)}


def segment_of(t):
    for i, (lab, a, b) in enumerate(SEGMENTS):
        if a <= t < b:
            return i
    return -1
