"""Method step 3b, capacity test with his full nose (Da Boss 12-10 14:07: "Yes to both- and I want the nose to
incorporate all of that"): can the rebuilt bun mouth with EVERY part of a rabbit's nose make his four held murmurs?

His nose (bun3.py, nose="rabbit_full"): the duct above his soft palate; two passages (left and right of the septum,
the engine's second passage), each 4.6 cm to its own nostril (Xi 2019, 0.037 cm2 a side); the nasal cycle (one side
congested); per side an unequal lateral recess, the olfactory dead-end (Corley's DO2: 0.163 cm3, its folded lining
4.4 x a sphere's surface) behind a thin channel, the dorsal conchal sinus. Fixed from the data: lengths, flow-through
and dead-end volumes and surfaces, nostrils, duct.
His voice (Da Boss's yes, 12-10 14:07): his buzz opening his folds, closing about 1 ms more softly in his m (1.15 ms)
and his last n (1.0 ms) (the voice3.py probe's values); his first and second n as is.
Searched (bounded, inside his anatomy; what the data leave open): the nasal cycle (congested side x0.5-1), each
side's recess (ostium 0.001-0.04 cm2, 0.15-0.45 cm3), the dead-end's channel (0.002-0.012 cm2), the conchal sinus
(0.05-0.14 cm3 a side), and as capacity3c.py: a glottal gap that never shuts (0-1 mm2), cheek space (0-0.6 cm3,
opening 0.02-0.3 cm2), wall thickness ratio (0.15-1). Per murmur: its articulators (closure kept), as capacity3c.
Search: Powell, alternating shared body and poses, from capacity3c's best (rabbit nose); best point kept.
Then the isolating A/B at the best point: each new part taken out alone, and his buzz as is.
BUZZ_AS_IS=1: the fair A/B for the softer closing: his buzz as is in all four, starting from the softer search's best,
shared body and poses re-fitted.
Writes out/rebuild/capacity3d.json (capacity3d_buzzasis.json). Run from the repo root: python scripts/rebuild/capacity3d.py"""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, minimize

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import bun3 as B          # noqa: E402
import capacity3 as C     # noqa: E402
V = B.V

PARTS = dict(B.PARTS, nose="rabbit_full")
T = C.his_targets(); TAGS = [f"{t['lab']}@{t['t0']:.2f}" for t in T]
OPS, _ = B.load_opening(ROOT / "out/rebuild/opening_full.npz")
SOFT_MS = {"m@0.52": 1.15, "n@0.73": 1.0}            # Da Boss 12-10 14:07 (his folds close ~1 ms more softly)
BUZZ_AS_IS = os.environ.get("BUZZ_AS_IS") == "1"     # the fair A/B: his buzz as is everywhere, poses re-fitted
if BUZZ_AS_IS:
    SOFT_MS = {}
OUTNAME = "capacity3d_buzzasis" if BUZZ_AS_IS else "capacity3d"
SH = ["chink_mm2", "ostium_L", "ostium_R", "recess_L", "recess_R", "cheek_vol", "cheek_open", "lambda", "congest",
      "do2_neck", "dcs_vol"]
SLO = np.array([0.0, 0.001, 0.001, 0.15, 0.15, 0.0, 0.02, 0.15, 0.5, 0.002, 0.05])
SHI = np.array([1.0, 0.04, 0.04, 0.45, 0.45, 0.6, 0.3, 1.0, 1.0, 0.012, 0.14])
FREE = ["jaw", "body", "front", "root", "round", "larynx", "velum", "lips", "tip"]
PLO = dict(jaw=0, body=-1, front=0, root=-1, round=0, larynx=0, velum=0.2, lips=0, tip=0.8)
ROUNDS = int(os.environ.get("ROUNDS", 4)); FEV_S = int(os.environ.get("FEV_S", 600)); FEV_P = int(os.environ.get("FEV_P", 700))


class Best:
    """Keeps the best point seen (scipy's bounded Powell can end worse than it started on this score)."""
    def __init__(self, f, x0):
        self.f, self.x, self.v = f, np.array(x0, float), float(f(x0))

    def __call__(self, x):
        v = float(self.f(x))
        if v < self.v:
            self.x, self.v = np.array(x, float), v
        return v


def full_of(s, knock=None):
    """The rabbit_full parts for shared body s; knock: one part taken out (the isolating A/B)."""
    f = dict(congest=s[8], recess_L=(s[1], 0.1, s[3]), recess_R=(s[2], 0.1, s[4]), do2_neck=s[9],
             dcs=(0.04, 0.1, s[10]), cheek=(s[5], s[6]) if s[5] > 1e-3 else None)
    if knock == "equal_sides":
        f["congest"] = 1.0
    elif knock in ("sides_x0.75", "sides_x0.5"):      # his nose kept unequal (the nasal cycle), at the best point
        f["congest"] = float(knock.split("x")[1])
    elif knock == "equal_recesses":
        o, v = 0.5 * (s[1] + s[2]), 0.5 * (s[3] + s[4]); f["recess_L"] = f["recess_R"] = (o, 0.1, v)
    elif knock == "no_recesses":
        f["recess_L"] = f["recess_R"] = (1e-4, 0.01, 1e-4)
    elif knock == "no_deadend":
        f["do2_neck"] = 1e-4
    elif knock == "no_conchal":
        f["dcs"] = (1e-4, 0.01, 1e-4)
    return f


def soften(d, ms):
    n = int(ms * B.SR / 1000)
    return d if n < 2 else np.convolve(d, np.hanning(n) / np.hanning(n).sum(), "same")


def one(s, i, pose, knock=None):
    """Murmur i with shared body s and articulators pose: residual vector and details."""
    t = T[i]; B.LAMBDA = float(s[7])
    fn = B.setup(PARTS, full_of(s, knock))
    if knock == "no_deadend":
        fn["sinuses"][2] = fn["sinuses"][3] = (1e-4, 0.01, 1e-4); B.apply_full_nose(fn)
    d = dict(pose)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    ms = 0.0 if knock == "buzz_as_is" else SOFT_MS.get(TAGS[i], 0.0)
    drive = soften(B.opening_at(OPS, t["f0"], C.DUR), ms) + s[0] / 100.0
    y, U = B.held(B.frame(B.P3(**d), PARTS), drive, C.DUR, PARTS)
    if not np.all(np.isfinite(y)):
        return np.full(40, 60.0), dict(tones_rms=99.0, band_err=[99.0] * 4, failed=True)
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    r = np.r_[e, 2.0 * (bd - np.array(t["bands"]))]
    return r, dict(tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 1), band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])],
                   H2=round(float(lv[1]), 1), H3=round(float(lv[2]), 1), pose={k: round(float(v), 3) for k, v in d.items()})


def cost_one(args):
    s, i, pose = args; return float(np.sum(one(np.asarray(s), i, pose)[0] ** 2))


def detail_one(args):
    s, i, pose, knock = args; return one(np.asarray(s), i, pose, knock)[1]


def bounds(lab):
    ks = [k for k in FREE if not (lab == "m" and k in ("tip", "lips"))]
    return ks, np.array([PLO[k] for k in ks], float), np.ones(len(ks))


def fit_pose(args):
    s, i, pose = args; ks, lo, hi = bounds(T[i]["lab"])
    x0 = np.clip(np.array([pose[k] for k in ks], float), lo, hi)
    f = Best(lambda x: float(np.sum(one(np.asarray(s), i, dict(pose, **dict(zip(ks, x))))[0] ** 2)), x0)
    minimize(f, x0, method="Powell", bounds=Bounds(lo, hi), options=dict(maxfev=FEV_P, xtol=0.01, ftol=1e-3))
    return dict(pose, **{k: float(v) for k, v in zip(ks, f.x)}), f.v


def report(pool, s, poses, knock=None):
    return dict(zip(TAGS, pool.map(detail_one, [(tuple(s), i, poses[i], knock) for i in range(len(T))])))


def brief(d):
    return {k: (v["tones_rms"], v["band_err"]) for k, v in d.items()}


if __name__ == "__main__":
    c3 = json.load(open(ROOT / "out/rebuild/capacity3c_rabbit.json"))
    poses = [{k: float(c3["best"][g]["pose"][k]) for k in FREE} for g in TAGS]
    sh3 = c3["shared"]; F0 = B.FULL
    s = np.array([sh3["chink_mm2"], F0["recess_L"][0], F0["recess_R"][0], F0["recess_L"][2], F0["recess_R"][2],
                  sh3["cheek_vol"], sh3["cheek_open"], sh3["lambda"], F0["congest"], F0["do2_neck"], F0["dcs"][2]])
    if BUZZ_AS_IS:            # start from the softer-closing search's best (body and poses), then re-fit without it
        c4 = json.load(open(ROOT / "out/rebuild/capacity3d.json"))
        s = np.array([c4["shared"][k] for k in SH])
        p4 = [{k: float(c4["best"][g]["pose"][k]) for k in FREE} for g in TAGS]   # per murmur: the better start
        poses = [a if cost_one((tuple(s), i, a)) <= cost_one((tuple(s), i, b)) else b for i, (a, b) in enumerate(zip(p4, poses))]
    s = np.clip(s, SLO, SHI)
    print("his full nose:", B.full_nose(**full_of(s))["info"], flush=True)
    log = []
    with Pool(len(T)) as pool:
        d0 = report(pool, s, poses)
        print("start:", "his buzz as is, from the softer search's best (per murmur the better start)" if BUZZ_AS_IS else
              "capacity3c's rabbit poses and body, full nose, softer m and last n", brief(d0), flush=True)
        for rnd in range(ROUNDS):
            F = Best(lambda x: sum(pool.map(cost_one, [(tuple(x), i, poses[i]) for i in range(len(T))])), s)
            if rnd == 0:
                print(f"start cost {F.v:.0f}", flush=True)
            r = minimize(F, s, method="Powell", bounds=Bounds(SLO, SHI), options=dict(maxfev=FEV_S, xtol=0.01, ftol=1e-3))
            s = F.x; print(f"round {rnd + 1} shared: cost {F.v:.0f} ({r.nfev} evals)", {k: round(float(v), 4) for k, v in zip(SH, s)}, flush=True)
            out = pool.map(fit_pose, [(tuple(s), i, poses[i]) for i in range(len(T))])
            poses = [o[0] for o in out]; cost = sum(o[1] for o in out)
            d = report(pool, s, poses)
            print(f"round {rnd + 1} poses: cost {cost:.0f}", brief(d), flush=True)
            log.append(dict(round=rnd + 1, cost=round(cost), shared={k: round(float(v), 4) for k, v in zip(SH, s)}, result=brief(d)))
        d1 = report(pool, s, poses)
        ab = {k: report(pool, s, poses, k) for k in ("buzz_as_is", "equal_sides", "sides_x0.75", "sides_x0.5",
                                                     "equal_recesses", "no_recesses", "no_deadend", "no_conchal")}
    shared = {k: round(float(v), 4) for k, v in zip(SH, s)}
    print("best shared body:", shared, flush=True)
    print("his full nose at the best:", B.full_nose(**full_of(s))["info"], flush=True)
    for k, v in d1.items():
        print(f"  {k}: tones rms {d0[k]['tones_rms']} -> {v['tones_rms']} dB | bands-his {v['band_err']} | {v['pose']}", flush=True)
    print("isolating A/B at the best point (tones rms dB; bands-his):", flush=True)
    for name, d in ab.items():
        print(f"  {name:15s}", {k: (v["tones_rms"], v["band_err"]) for k, v in d.items()}, flush=True)
    json.dump(dict(nose="rabbit_full", voice=dict(soften_ms=SOFT_MS), method="Powell, alternating shared body and poses",
                   shared=shared, nose_info={k: (v if not isinstance(v, np.floating) else float(v)) for k, v in B.full_nose(**full_of(s))["info"].items()},
                   start=d0, best=d1, ab={k: brief(v) for k, v in ab.items()}, log=log),
              open(ROOT / f"out/rebuild/{OUTNAME}.json", "w"), indent=1, default=float)
