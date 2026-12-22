"""A listening file while round 1 plays (Da Boss 12-22 asked to hear the mouth): reference/archive/onemouth1.wav.
Pieces, 0.6 s of silence between:
  1. his clip, whole;
  2. his ũ in its word (his clip 0.56-0.78 s);
  3. the test mouth (the fake round 1 is played on: the template's bun-sized anatomy, a ũ shape near the template's,
     test folds), saying the ũ as one breath with his real folds (64-point r5), steady;
  4. the same mouth with unsteadiness (the jet's turbulent push 0.3, to 0.5 kHz; breath noise at -30 dB);
  5. the game's first survivor on the fake (candidate 12, a 9.8 cm tube), its own ũ, steady.
Each piece of the mouth at his ũ's loudness (one gain each); the whole file one gain to fit. Nothing else is done to
any sound."""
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

x, sr, _ = C.load()
lvl = R.his_level(x, sr)
gap = np.zeros(int(0.6 * sr))
pieces = [x, x[int(0.56 * sr):int(0.78 * sr)]]
z = np.load(ROOT / "out/onemouth/step8_game_fake.npz")
truth = R.Survivor("fake", z["anat"], z["F_true"], z["x_true"])
c12 = json.loads((ROOT / "out/onemouth/step8_game_raw/fake_12.json").read_text())
surv = R.Survivor("fake", c12["anat"], c12["search"]["F"], c12["search"]["x"])
info = {}
for name, sv, turb, asp in (("test mouth, steady", truth, None, None),
                            ("test mouth, unsteady", truth, (0.3, 500, 1), -30.0),
                            ("survivor 12, steady", surv, None, None)):
    p, U = R.render_breath(sv, turb=turb, asp_db=asp)
    mid = slice(int(0.15 * sr), int(0.45 * sr))
    p = p * lvl / np.sqrt(np.mean(p[mid] ** 2))
    pieces.append(p)
    info[name] = dict(seconds=len(p) / sr, finite=bool(np.all(np.isfinite(p))), kick=sv.kick,
                      flow_ac_rms_last=float(np.std(U[-int(0.2 * 176400):-int(0.1 * 176400)])))
    print(name, info[name], flush=True)
y = np.concatenate([np.r_[q, gap] for q in pieces])
y *= 0.9 / np.max(np.abs(y))
out = ROOT / "reference/archive/onemouth1.wav"
sf.write(out, y.astype(np.float32), sr, subtype="PCM_16")
print("written", out, len(y) / sr, "s", flush=True)
(ROOT / "out/onemouth/onemouth1_info.json").write_text(json.dumps(info, indent=1))
