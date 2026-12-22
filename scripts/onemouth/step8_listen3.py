"""Is "just tones" in each cycle's levels or in its timing? (Da Boss 12-22, after onemouth2.wav: his own cycle
repeated is organic, the test mouth is "very bad and tonal".) reference/archive/onemouth3.wav. Four pieces, each one
cycle repeated 32 times (0.12 s, 268 Hz, all equally regular), 0.5 s of silence between; the four played twice:
  A. his cycle (onemouth2's piece 2);
  B. his cycle's harmonic levels with the test mouth's timing within the cycle (its harmonics' phases);
  C. the test mouth's harmonic levels with his cycle's timing;
  D. the test mouth's cycle (taken where it says the same instant of his ũ, 0.67 s).
Harmonic k of each cycle (the cycle's exact Fourier series, all 89 harmonics to 24 kHz) is swapped as a whole: its
level from one, its phase from the other. Each piece at his ũ's loudness. Diagnostic signals only: none of it is the
mouth, and his clip is used here only as a test."""
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
z = np.load(ROOT / "out/onemouth/onemouth2_cycles.npz")
ch, cm, sr = z["his"], z["mouth"], int(z["sr"])
n = len(ch)
Xh = np.fft.rfft(ch - ch.mean())
Xm = np.fft.rfft(cm - cm.mean())
K = n // 2
Hh, Hm = Xh[1:K + 1], Xm[1:K + 1]                    # harmonic k of each (the mouth's cycle may be a little longer)


def cyc(mag, ph):
    X = np.zeros(n // 2 + 1, complex); X[1:K + 1] = mag * np.exp(1j * ph)
    return np.fft.irfft(X, n)


pieces = dict(A=cyc(np.abs(Hh), np.angle(Hh)), B=cyc(np.abs(Hh), np.angle(Hm)),
              C=cyc(np.abs(Hm), np.angle(Hh)), D=cyc(np.abs(Hm), np.angle(Hm)))
ref = np.std(pieces["A"])
gap = np.zeros(int(0.5 * sr))
seq = [np.tile(pieces[k] * ref / np.std(pieces[k]), 32) for k in "ABCD"]
y = np.concatenate([np.r_[q, gap] for q in seq * 2])
y *= 0.9 / np.max(np.abs(y))
out = ROOT / "reference/archive/onemouth3.wav"
sf.write(out, y.astype(np.float32), sr, subtype="PCM_16")
cf = {k: float(np.max(np.abs(v)) / np.std(v)) for k, v in pieces.items()}
info = dict(n=n, mouth_cycle=len(cm), f0=sr / n, harmonics=K, peak_over_rms=cf)
(ROOT / "out/onemouth/onemouth3_info.json").write_text(json.dumps(info, indent=1))
print(info, "written", out, len(y) / sr, "s")
