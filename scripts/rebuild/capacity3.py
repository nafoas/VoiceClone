"""Method step 3's capacity test (BUILD_RULES §0 rule 1): can the rebuilt bun mouth (scripts/rebuild/bun3.py) make
his N and M, held, with his buzz opening his folds? Before any fitting.

A ladder from the baseline's parts to the rebuild's, one part per rung (R0 baseline parts, no bends -> + complete
seals -> + rabbit nose -> + rabbit sinuses -> + bun walls), and each part taken back out of the full rebuild alone
(the isolating A/B, rule §0). On every rung the folds' opening is found again in that rung's "a" shape (his airflow
exactly), then the held sounds are made with it:
  n  set by hand: tongue tip sealed on the palate behind the incisors, sides level, soft palate fully open, jaw 0.2,
     lips 0.5 (the rest neutral); at the pitch of each of his three n's
  m  set by hand: lip folds meeting behind the incisors, lips shut, tongue tip down, soft palate fully open, jaw 0.2
Compared with his murmurs (the clip; as the night tests): his tones re the 1st (150 Hz-4 kHz, rms dB) and his band
levels re the 1st tone's band (0.5-1, 1-2, 2-4, 4-8 kHz).
Also: the same n with its tongue sides lowered (an L's side channels): how far it moves toward an L.
Then (BEST=1): the best each sound can do with its articulators free inside his anatomy (the closure kept), on the
full rebuild: the capacity bound.
Writes out/rebuild/capacity3.json. Run from the repo root: python scripts/rebuild/capacity3.py"""
import json, os, sys, time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B   # noqa: E402

OUT = ROOT / "out/rebuild"; OUT.mkdir(parents=True, exist_ok=True)
TJ = OUT / "targets.json"
BANDS = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))


def his_targets():
    """His four murmurs: label start, f0, his tones re the 1st (the build's targets, mouth_inverse), his bands."""
    if TJ.exists():
        return json.load(open(TJ))
    cwd = os.getcwd(); os.chdir(ROOT); os.environ.setdefault("BUNSIZE", "0.8"); argv = sys.argv; sys.argv = sys.argv[:1]
    sys.path.insert(0, str(ROOT / "scripts/footing"))
    g = {}
    exec(open(ROOT / "scripts/footing/engine_nose2.py").read().split('if __name__ == "__main__":')[0], g)
    sys.argv = argv; os.chdir(cwd)
    T = [dict(lab=t["lab"], t0=round(float(t["t"][0]), 3), f0=float(t["f0"]), level=[None if np.isnan(x) else float(x) for x in t["level"][:40]],
              bands=[float(x) for x in g["HISBANDS"][round(t["t"][0], 2)]]) for t in g["TS"]]
    json.dump(T, open(TJ, "w"), indent=1)
    return T


def tones_of(y, f0, a=0.12, b=0.28, sr=B.SR):
    seg = y[int(a * sr): int(b * sr)]; n = len(seg)
    F = np.fft.rfft(seg * np.hanning(n), 1 << 17); f = np.fft.rfftfreq(1 << 17, 1 / sr)
    lv = np.array([20 * np.log10(np.abs(F[(f > (h - 0.3) * f0) & (f < (h + 0.3) * f0)]).max() + 1e-12) for h in range(1, 41)])
    return lv - lv[0]


def bands_of(y, f0, a=0.12, b=0.28, sr=B.SR):
    seg = y[int(a * sr): int(b * sr)]; n = len(seg); P = np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / sr)
    h = P[(f > 0.7 * f0) & (f < 1.3 * f0)].sum()
    return np.array([10 * np.log10(P[(f >= lo) & (f < hi)].sum() / h + 1e-30) for lo, hi in BANDS])


def err(lv, t, lo=150, hi=4000):
    lev = np.array([np.nan if x is None else x for x in t["level"]]); k = np.arange(1, 41) * t["f0"]
    sel = (k >= lo) & (k <= hi) & ~np.isnan(lev)
    return np.maximum(lv[sel], -58) - np.maximum(lev[sel], -58)


A_POSE = B.P3(jaw=1.0, body=-1.0, front=0.74, tip=0.0, root=-1.0, lips=1.0, round=0.6, velum=0.02, larynx=0.79)   # his "a"
N_POSE = B.P3(jaw=0.2, tip=1.0, lips=0.5, velum=1.0)                                                               # by hand
M_POSE = B.P3(jaw=0.2, lips=0.0, folds=1.0, velum=1.0)                                                             # by hand
DUR = 0.3


def measure(T, parts, ops, poses=None):
    poses = poses or {}
    res = {}
    for t in T:
        p = poses.get((t["lab"], t["t0"]), N_POSE if t["lab"] == "n" else M_POSE)
        fr = B.frame(p, parts); y, U = B.held(fr, B.opening_at(ops, t["f0"], DUR), DUR, parts)
        lv = tones_of(y, t["f0"]); bd = bands_of(y, t["f0"]); e = err(lv, t)
        res[f"{t['lab']}@{t['t0']:.2f}"] = dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1), bands=[round(float(x), 1) for x in bd],
                                               his_bands=[round(x, 1) for x in t["bands"]], band_err=[round(float(x - h), 1) for x, h in zip(bd, t["bands"])],
                                               H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1),
                                               his_H2=t["level"][1], his_H3=t["level"][2], flow_rms=round(float(np.std(U[int(0.12 * B.SR):])), 2),
                                               min_mouth_area=float(fr["areas"][16:].min()))
    return res


def rung(T, name, parts, extra=None):
    t0 = time.time(); B.setup(parts)
    ops, hist, amax = B.calibrate(B.frame(A_POSE, parts), parts)
    r = dict(parts=dict(B.PARTS, **parts), calibration_err_pct=hist[-1] if hist else None, best_cal_err_pct=min(hist), peak_opening_mm2=round(100 * amax, 3),
             sounds=measure(T, parts, ops))
    # the n with its tongue sides lowered (an L's side channels), at the second n's pitch
    t = [q for q in T if q["lab"] == "n"][1]
    fr = B.frame(B.P3(**{**N_POSE.__dict__, "sides": 0.0}), parts)
    y, U = B.held(fr, B.opening_at(ops, t["f0"], DUR), DUR, parts)
    bl = bands_of(y, t["f0"]); bn = np.array(r["sounds"][f"n@{t['t0']:.2f}"]["bands"])
    r["n sides lowered: bands minus sealed n (dB)"] = [round(float(x), 1) for x in bl - bn]
    r["n sides lowered: side channel cm2"] = round(float(fr["areas"][16:].min()), 4)
    print(f"== {name} ({time.time() - t0:.0f} s): calibration {min(hist):.2f}%, peak opening {100 * amax:.2f} mm2", flush=True)
    for k, v in r["sounds"].items():
        print(f"   {k}: tones rms {v['tones_rms']:5.1f} dB | bands-his {v['band_err']} | H2 {v['H2']:6.1f} (his {v['his_H2']:.1f}) "
              f"H3 {v['H3']:6.1f} (his {v['his_H3']:.1f}) | flow {v['flow_rms']}", flush=True)
    print(f"   n with sides lowered: bands {r['n sides lowered: bands minus sealed n (dB)']} vs sealed (channel {r['n sides lowered: side channel cm2']} cm2)", flush=True)
    return r, ops


if __name__ == "__main__":
    T = his_targets()
    print("his murmurs:", [(t["lab"], t["t0"], round(t["f0"], 1), [round(x, 1) for x in t["bands"]]) for t in T])
    base = dict(seal="baseline", nose="baseline", sinuses="baseline", walls="baseline")
    ladder = [("R0 baseline parts (no bends)", base),
              ("R1 + complete seals", dict(base, seal="bun")),
              ("R2 + rabbit nose", dict(base, seal="bun", nose="rabbit")),
              ("R3 + rabbit sinuses", dict(base, seal="bun", nose="rabbit", sinuses="rabbit")),
              ("R4 + bun walls (the full rebuild)", dict(seal="bun", nose="rabbit", sinuses="rabbit", walls="bun"))]
    out = {"ladder": {}, "leave_one_out": {}}
    full_ops = None
    for name, parts in ladder:
        out["ladder"][name], ops = rung(T, name, parts)
        full_ops = ops
    for part, old in (("seal", "baseline"), ("nose", "baseline"), ("sinuses", "baseline"), ("walls", "baseline")):
        name = f"full rebuild, {part} back to the baseline's"
        out["leave_one_out"][name], _ = rung(T, name, dict(B.PARTS, **{part: old}))
    json.dump(out, open(OUT / "capacity3.json", "w"), indent=1)
    B.save_opening(full_ops, OUT / "opening_full.npz", dict(parts=B.PARTS, lung=B.LUNG, peak=B.PEAK))
    print("wrote", OUT / "capacity3.json")
