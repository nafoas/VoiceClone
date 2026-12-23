"""Da Boss 12-23 asked to hear the best mouth so far on his clip: reference/archive/onemouth4.wav. Round 1 plays his ũ
only (0.61-0.73 s of his clip); the best so far is candidate 18 of wave 1 (an 8.87 cm tube, misfit 402 against the
bound 147: eliminated, not a survivor), its own folds, settled as in the game's search, steady (no unsteadiness
fitted). Pieces, 0.6 s of silence between:
  1. his ũ in its word (his clip 0.56-0.78 s);
  2. his ũ (0.61-0.73 s);
  3. candidate 18's ũ along his ũ's own timing and pitch, as long as piece 2;
  4. = 2;  5. = 3;
  6. candidate 18's ũ as one breath (from rest, its pitch along his ũ's frames, held 0.35 s before and after).
Each piece of the mouth at his ũ's loudness (one gain each); the file one gain to fit. Nothing else is done to any
sound; nothing from his clip is in 3, 5, 6."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, pickle, sys
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step8_irregular as R
from prince_voice.onemouth import clip as C


def zc(y, i, w=96):
    """The upward zero crossing nearest sample i (within w samples)."""
    lo, hi = max(i - w, 1), min(i + w, len(y) - 1)
    c = np.flatnonzero((y[lo - 1:hi - 1] < 0) & (y[lo:hi] >= 0)) + lo
    return int(c[np.argmin(np.abs(c - i))]) if len(c) else i


CID = int(sys.argv[1]) if len(sys.argv) > 1 else 18
A, B = 0.61, 0.73
x, sr, _ = C.load()
lvl = R.his_level(x, sr, (A, B))
row = next(r for r in map(json.loads, filter(str.strip, open(ROOT / "out/onemouth/step8_game_his_wave1.jsonl")))
           if r["cid"] == CID)
st = pickle.loads((ROOT / f"out/onemouth/step8_game_raw/his_{CID}_states.pkl").read_bytes())
sv = R.Survivor("his", row["anat"], row["search"]["F"], row["search"]["x"], start=st)
print("candidate", CID, "tube", round(row["tube_cm"], 2), "game's misfit", round(row["chi2"], 1),
      "this render's", round(sv.chi2, 1), "kick", sv.kick, flush=True)
i0, i1 = zc(x, int(A * sr)), zc(x, int(B * sr))
word = x[int(0.56 * sr):int(0.78 * sr)]
his = x[i0:i1]
p, t0 = sv.render(None, None, 1, t_a=A - 0.01, t_b=B + 0.01)
k0 = zc(p, int(0.01 * 48000)); k1 = zc(p, k0 + len(his))
mouth = p[k0:k1]
breath, U = R.render_breath(sv)
g = lambda q, m=slice(None): q * lvl / np.sqrt(np.mean(q[m] ** 2))
pieces = [word, his, g(mouth), his, g(mouth), g(breath, slice(int(0.15 * sr), int(0.45 * sr)))]
gap = np.zeros(int(0.6 * sr))
y = np.concatenate([np.r_[q, gap] for q in pieces])
y *= 0.9 / np.max(np.abs(y))
out = ROOT / "reference/archive/onemouth4.wav"
sf.write(out, y.astype(np.float32), sr, subtype="PCM_16")
info = dict(cid=CID, tube_cm=row["tube_cm"], chi2_game=row["chi2"], chi2_render=sv.chi2, kick=sv.kick,
            finite=bool(np.all(np.isfinite(y))), seconds=len(y) / sr)
(ROOT / "out/onemouth/onemouth4_info.json").write_text(json.dumps(info, indent=1))
print(info, "written", out, flush=True)
