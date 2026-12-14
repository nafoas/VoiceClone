"""Listening file for §12 (Da Boss 12-14: "Could I hear how he would sound in both versions?").
The rebuilt mouth so far makes his four held murmurs (n, n, m, n), not yet the whole phrase (its vowels are not fitted
in it), so the file is:
  1. his clip, phrase 1 ("Nannarmunis") 0.03-1.00 s, as morning.py plays it;
  2. version A: his nose at the data's size, each n's own scrunch (the strict search's end,
     models/candidates/hummy_nose_scrunch_strict.json);
  3. version B: §11's smaller nose with each n's own scrunch, its articulators as §11 left them
     (protect4.py's ladder, "compare" row).
Each version: his four murmurs, each held 0.3 s at his pitch with his buzz (exactly what the scores measured), then
resampled to 48 kHz through his head (the same head-baffle filter as every earlier render). Each murmur at the
loudness of his own murmur (RMS of its steady middle in his clip); 10 ms fades; 0.25 s between murmurs, 0.6 s between
pieces. Before writing, each render's score is checked against the saved one.
Run from the repo root: python scripts/rebuild/listen4.py reference/archive/scrunch1_murmurs.wav"""
import json, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild")); sys.path.insert(0, str(ROOT / "scripts/build"))
OUTWAV = sys.argv[1]; sys.argv = sys.argv[:1]
import protect4 as P4     # noqa: E402
D, B, C, T, TAGS = P4.D, P4.B, P4.C, P4.T, P4.TAGS
import bun_vtl as BV      # noqa: E402

SR = 48000
HEAD_CM = float(json.load(open(ROOT / "models/trial_fixN_mouth.json"))["z"][1])
WIN = {0.05: (0.07, 0.14), 0.30: (0.31, 0.365), 0.52: (0.535, 0.60), 0.73: (0.745, 0.785)}


def held(i, pose, sh, two, sizes):
    """Murmur i held, as protect4.sound() renders it: (y at the engine's rate, its score)."""
    t = T[i]; d = dict(pose); s = 10 ** d.pop("lg_scrunch", 0.0)
    B.LAMBDA = P4.FIXED["lam"]; B.setup(D.PARTS, P4.full_of(sh, s, two, sizes))
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    drive = D.soften(B.opening_at(D.OPS, t["f0"], C.DUR), D.SOFT_MS.get(TAGS[i], 0.0)) + P4.FIXED["chink_mm2"] / 100.0
    y, _ = B.held(B.frame(B.P3(**d), D.PARTS), drive, C.DUR, D.PARTS)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return y, float(np.sqrt(np.mean(np.r_[e, 2.0 * (bd - np.array(t["bands"]))] ** 2)))


if __name__ == "__main__":
    A = json.load(open(ROOT / "models/candidates/hummy_nose_scrunch_strict.json"))
    S = json.load(open(ROOT / "models/candidates/full_nose_protected.json"))
    P4.FIXED.update(A["fixed"])
    L = json.load(open(ROOT / "out/rebuild/protect4_strict.json"))["ladder"]
    cmp_ = L[[k for k in L if k.startswith("(compare)")][0]]
    sizes_s = {k: float(S["shared"][k]) for k in P4.SIZES}
    versions = {
        "A: his nose at the data's size + scrunch": [
            (A["poses"][g], A["shared"], True, None, A["scores_final"][g]["score"]) for g in TAGS],
        "B: 12-12's smaller nose + scrunch": [
            (dict({k: S["poses"][g][k] for k in P4.P3.PK[i]}, **({"lg_scrunch": float(np.log10(cmp_[g]["scrunch"]))} if T[i]["lab"] == "n" else {})),
             S["shared"], False, sizes_s, cmp_[g]["score"]) for i, g in enumerate(TAGS)],
    }
    X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
    rms = lambda w: float(np.sqrt(np.mean(w ** 2)))
    his_rms = {round(t["t0"], 2): rms(X[int(WIN[round(t["t0"], 2)][0] * SR): int(WIN[round(t["t0"], 2)][1] * SR)]) for t in T}
    fade = np.linspace(0, 1, int(0.01 * SR))

    def faded(seg):
        seg = seg.copy(); seg[: len(fade)] *= fade; seg[-len(fade):] *= fade[::-1]; return seg

    # piece 1: his clip as morning.py plays it (at its own level)
    out = [faded(X[int(0.03 * SR): int(1.00 * SR)]), np.zeros(int(0.6 * SR))]
    for name, items in versions.items():
        for i, (pose, sh, two, sizes, saved) in enumerate(items):
            y, sc = held(i, pose, sh, two, sizes)
            print(f"{name} | {TAGS[i]}: score {sc:.3f} (saved {saved:.3f})", flush=True)
            assert abs(sc - saved) < 0.01, "the render is not what was measured"
            z = BV.head_baffle_filter(resample_poly(y, 160, 147), SR, HEAD_CM)
            mid = z[int(0.12 * SR): int(0.28 * SR)]
            z = z * his_rms[round(T[i]["t0"], 2)] / rms(mid)
            out += [faded(z), np.zeros(int(0.25 * SR))]
        out[-1] = np.zeros(int(0.6 * SR))
    y = np.concatenate(out); y *= 0.7 / np.abs(y).max()
    sf.write(OUTWAV, y, SR, subtype="PCM_24")
    print("wrote", OUTWAV, round(len(y) / SR, 2), "s")
