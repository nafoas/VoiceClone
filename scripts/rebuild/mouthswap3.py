"""Method step 3, part 6 (the reverse swap, labelled as a test): VocalTractLab Prince's own held mouth shapes (the
man's mouth x0.6, out/footing/p1_prince_tubes.npz at each murmur's middle, as engine_nose.py) played in the REBUILT
bun setup (his buzz through his folds, walls for his size, the rebuilt losses), with the first-n nose (noseswap3.py)
or the baseline nose. noseswap3.py found the first-n nose in the bun mouth does not make his first n (9.9 dB, 1-2 kHz
+22); here the mouth is swapped instead: if VocalTractLab's mouth makes it in this setup, the difference is the mouth.
No fitting (VocalTractLab's shapes as they were). Writes out/rebuild/mouthswap3.json.
Run from the repo root: python scripts/rebuild/mouthswap3.py"""
import json, sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import noseswap3 as S   # noqa: E402
B, C, T, TAGS = S.B, S.C, S.T, S.TAGS
D = np.load(ROOT / "out/footing/p1_prince_tubes.npz"); K = 0.6; DT = 110 / 44100
MID = {0.05: 0.12, 0.30: 0.34, 0.52: 0.57, 0.73: 0.76}


def vtl_frame(t):
    i = int(round(t / DT))
    return dict(lengths=D["len"][i] * K, areas=np.maximum(D["area"][i] * K * K, 1e-4), artic=D["art"][i].astype(np.int32),
                incisor=float(D["inc"][i]) * K, velum=float(D["vel"][i]) * K * K, ts3=float(D["tts"][i]))


def run(fr, i, parts):
    t = T[i]; y, U = B.held(fr, B.opening_at(S.N.OPS, t["f0"], C.DUR), C.DUR, parts)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1), band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])],
                H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1))


if __name__ == "__main__":
    out = {}
    for name, spec, f in [("VocalTractLab mouth + first-n nose (x0.19)", "B", float(S.NB["isthmus"])), ("VocalTractLab mouth + first-n nose, no narrowing", "B", 1.0),
                          ("VocalTractLab mouth + baseline nose", dict(nose="baseline"), 1.0)]:
        parts = S.setup(spec); out[name] = {}
        for i, t in enumerate(T):
            fr = S.narrowed(vtl_frame(MID[round(t["t0"], 2)]), f)
            out[name][TAGS[i]] = d = run(fr, i, parts); d["mouth_volume_cm3"] = round(float(np.sum(fr["lengths"] * fr["areas"])), 2)
        m = out[name]
        print(f"{name}: tones rms " + " / ".join(str(m[g]["tones_rms"]) for g in TAGS) + " | 1-2 kHz vs his "
              + " / ".join(f"{m[g]['band_err'][1]:+.0f}" for g in TAGS) + " | bands first n " + str(m[TAGS[0]]["band_err"]), flush=True)
    json.dump(out, open(ROOT / "out/rebuild/mouthswap3.json", "w"), indent=1)
