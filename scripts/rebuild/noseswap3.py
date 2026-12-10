"""Method step 3, part 5 (an isolating swap, labelled as a test): VTL Prince's nose fitted to his first n (12-08,
models/candidates/night_nose_n1.json, "nose B": 9.15 cm, a narrowing mid-passage, big lateral recesses 0.78 cm3 each,
the way into the mouth narrowed x0.19 as the soft palate opens) made his first n in VocalTractLab's mouth (4.4 dB).
Put into the rebuilt bun mouth: if it makes his first n here too, what is missing is inside the nose; if not, it is in
the mouth. Each configuration gets each murmur's best articulators (as nasopharynx3.py).
Writes out/rebuild/noseswap3.json. Run from the repo root: python scripts/rebuild/noseswap3.py"""
import json, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import nasopharynx3 as N   # noqa: E402
B, C, V, T, TAGS = N.B, N.C, N.B.V, N.T, N.TAGS
NB = json.load(open(ROOT / "models/candidates/night_nose_n1.json"))
XB = np.exp(NB["x"])            # [profile x4 (log), length, lining, nostril, recess vol, recess neck, olfactory vol, isthmus]
NB_LINING = B.NOSE_SURF0 * XB[5]; NB_NOSTRIL = 0.0504 * XB[6]      # VTL Prince: nose_factor = NOSE_SURF x nose_loss; nostril = ck8's x
IS0, IS1, VREF = 16, 20, 0.33   # the 4 sections in front of the velum (as engine_nose2.isthmus)
CONFIGS = [("baseline nose", dict(nose="baseline"), 1.0),
           ("first-n nose, whole (x0.19 narrowing)", "B", float(NB["isthmus"])),
           ("first-n nose, narrowing x0.35", "B", 0.35),
           ("first-n nose, no narrowing", "B", 1.0),
           ("baseline nose + the first-n nose's recesses and x0.19 narrowing", "base+B", float(NB["isthmus"]))]


def setup(spec):
    if spec == "B":
        B.setup(dict(B.PARTS, nose="baseline"))
        V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], np.array(NB["nose_len"]), np.array(NB["nose_area"]), 0.05, 0.3, 1e-4)
        V.set_losses(True, q=4.0, ref_area=3.0, nose_factor=float(NB_LINING), nostril_damping=float(NB_NOSTRIL))
        V.set_sinuses([tuple(s) for s in NB["sinuses"]]); return dict(B.PARTS, nose="baseline")
    if spec == "base+B":
        p = dict(B.PARTS, nose="baseline"); B.setup(p); V.set_sinuses([tuple(s) for s in NB["sinuses"]]); return p
    p = dict(B.PARTS, **spec); B.setup(p); return p


def narrowed(fr, f):
    if f == 1.0:
        return fr
    fr = dict(fr); a = fr["areas"].copy(); a[IS0:IS1] *= np.exp(np.log(f) * np.clip(fr["velum"] / VREF, 0, 1)); fr["areas"] = a; return fr


def one(i, pose, parts, f):
    t = T[i]; d = dict(pose)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    y, U = B.held(narrowed(B.frame(B.P3(**d), parts), f), B.opening_at(N.OPS, t["f0"], C.DUR), C.DUR, parts)
    if not np.all(np.isfinite(y)):
        return np.full(40, 60.0), dict(tones_rms=99.0, band_err=[99.0] * 4, failed=True)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    return np.r_[e, 2.0 * (bd - np.array(t["bands"]))], dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1),
                                                           band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])])


def job(args):
    name, spec, f, i = args; parts = setup(spec)
    b3 = json.load(open(ROOT / "out/rebuild/capacity3b_basenose.json"))["best"]
    pose = {q: float(b3[TAGS[i]]["pose"][q]) for q in N.FREE}
    ks = [q for q in N.FREE if not (T[i]["lab"] == "m" and q in ("tip", "lips"))]
    lo = np.array([N.PLO[q] for q in ks], float); hi = np.ones(len(ks))
    g = N.Best(lambda x: float(np.sum(one(i, dict(pose, **dict(zip(ks, x))), parts, f)[0] ** 2)), np.clip([pose[q] for q in ks], lo, hi))
    minimize(g, g.x, method="Powell", bounds=Bounds(lo, hi), options=dict(maxfev=N.FEV, xtol=0.01, ftol=1e-3))
    best = dict(pose, **dict(zip(ks, map(float, g.x))))
    _, d = one(i, best, parts, f); d["pose"] = {q: round(v, 3) for q, v in best.items()}; d["cost"] = round(g.v)
    return name, TAGS[i], d


if __name__ == "__main__":
    out = {}
    with Pool(4) as pool:
        for name, tag, d in pool.imap(job, [(n, s, f, i) for n, s, f in CONFIGS for i in range(len(T))]):
            out.setdefault(name, {})[tag] = d
            if len(out[name]) == len(T):
                m = out[name]
                print(f"{name}: tones rms " + " / ".join(str(m[g]["tones_rms"]) for g in TAGS) + " | 1-2 kHz vs his "
                      + " / ".join(f"{m[g]['band_err'][1]:+.0f}" for g in TAGS) + f" | cost {sum(m[g]['cost'] for g in TAGS)}", flush=True)
    json.dump(out, open(ROOT / "out/rebuild/noseswap3.json", "w"), indent=1)
