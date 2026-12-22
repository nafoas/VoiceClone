"""What makes the mouth "just tones"? (Da Boss 12-22, on onemouth1.wav) An isolating listening test:
reference/archive/onemouth2.wav. Three pieces of the same length (his ũ, 0.61-0.73 s of his clip), 0.5 s of silence
between; the three played twice:
  1. his ũ as it is;
  2. his ũ made perfectly regular: one of his own cycles (the one at the middle of his ũ, from one closing to the
     next by Step 1's marks) repeated, nothing changing from cycle to cycle (his background in that cycle repeats
     with it);
  3. the test mouth's ũ (piece 3 of onemouth1: the fake's true mouth, his real folds, steady), along his ũ's own
     timing and pitch (his seven frames), from its settled vibration.
Each piece cut at the zero crossing nearest its ends, at his ũ's loudness (one gain each); the file one gain to fit.
His clip is used here only as a test, never in the mouth."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step8_irregular as R
from prince_voice.onemouth import clip as C

A, B = 0.61, 0.73


def zc(y, i, w=96):
    """The upward zero crossing nearest sample i (within w samples)."""
    lo, hi = max(i - w, 1), min(i + w, len(y) - 1)
    c = np.flatnonzero((y[lo - 1:hi - 1] < 0) & (y[lo:hi] >= 0)) + lo
    return int(c[np.argmin(np.abs(c - i))]) if len(c) else i


x, sr, _ = C.load()
z = np.load(ROOT / "analysis/onemouth/step1_clip.npz")
lvl = R.his_level(x, sr, (A, B))
i0, i1 = zc(x, int(A * sr)), zc(x, int(B * sr))
his = x[i0:i1]
mk = z["marks_praat"]; mid = 0.5 * (A + B)
j = int(np.argmin(np.abs(mk - mid)))
c0, c1 = zc(x, int(mk[j] * sr), 24), zc(x, int(mk[j + 1] * sr), 24)
cyc = x[c0:c1]
reg = np.tile(cyc, int(round(len(his) / len(cyc))))
zt = np.load(ROOT / "out/onemouth/step8_game_fake.npz")
sv = R.Survivor("fake", zt["anat"], zt["F_true"], zt["x_true"])
p, t0 = sv.render(None, None, 1, t_a=A - 0.01, t_b=B + 0.01)
k0 = zc(p, int(0.01 * 48000)); k1 = zc(p, k0 + len(his))
mouth = p[k0:k1]
pieces = [q * lvl / np.sqrt(np.mean(q ** 2)) for q in (his, reg, mouth)]
gap = np.zeros(int(0.5 * sr))
y = np.concatenate([np.r_[q, gap] for q in pieces * 2])
y *= 0.9 / np.max(np.abs(y))
out = ROOT / "reference/archive/onemouth2.wav"
sf.write(out, y.astype(np.float32), sr, subtype="PCM_16")
info = dict(his_ms=1000 * len(his) / sr, cycle=dict(t=[c0 / sr, c1 / sr], samples=len(cyc), f0=sr / len(cyc),
            repeats=int(round(len(his) / len(cyc)))), regular_ms=1000 * len(reg) / sr, mouth_ms=1000 * len(mouth) / 48000)
(ROOT / "out/onemouth/onemouth2_info.json").write_text(json.dumps(info, indent=1))
print(info, "written", out, len(y) / sr, "s")
