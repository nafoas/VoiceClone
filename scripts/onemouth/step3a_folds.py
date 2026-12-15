"""One mouth Step 3a: his folds, the rung search (WORKPLAN 3a; ONE_MOUTH_PLAN 3b, 3b.3c).

For each lumped rung (r1 one mass, r2 two masses, r3 body-cover, r4 = r3 + leak, left-right difference, tissue
irregularity, jet noise) its settings are searched widely (Latin hypercube, log-uniform), each setting run on the
same plain tubes at his size (windpipe 6 cm x 0.33 cm^2, mouth 9 cm x 0.5 cm^2), and measured the same way:
- his fold properties (Step 1 and HIS_BUZZ): pitch 215-390 Hz; source H1-H2 13-17 dB; fall 11-13 dB/oct;
  NAQ 0.19-0.21; jitter 0.2-0.5 % and shimmer 0.2-0.7 dB in steady sounds; HNR 25-34 dB;
- the free rabbit test: at rabbit size (fold 3.7-4.5 mm) and the in vivo pushes (0.72-1.05 kPa, Chang et al.),
  rabbit pitch 419-728 Hz, flow 33-50 cm^3/s, opening 7.6-9.8 % of the fold length (+-20 %), open quotient
  0.83-1 (Doellinger et al. 2018).

    python scripts/onemouth/step3a_folds.py search [N]   -> out/onemouth/step3a_search.npz
    python scripts/onemouth/step3a_folds.py summary       -> analysis/onemouth/step3a_search.json
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from prince_voice.onemouth import folds as F  # noqa: E402

OUT = ROOT / "out/onemouth"
AN = ROOT / "analysis/onemouth"

HIS = dict(f0=(215, 390), H1_H2=(13, 17), slope_dB_oct=(-13, -11), NAQ=(0.19, 0.21), jitter_pct=(0.2, 0.5),
           shimmer_dB=(0.2, 0.7), HNR=(25, 34))
RABBIT = dict(f0=(419, 728), U_mean=(33, 50), open_frac=(0.076 * 0.8, 0.098 * 1.2), OQ=(0.83, 1.0))

# name, lo, hi, log   (factors are on the scaled human value)
SPACE = [("s", 0.2, 0.75, True), ("mass", 0.3, 3, True), ("stiff", 0.3, 3, True), ("k2r", 0.3, 3, True),
         ("kcr", 0.3, 3, True), ("kbr", 0.3, 3, True), ("mbr", 0.3, 3, True), ("Tr", 0.5, 2, True),
         ("x01", -0.005, 0.03, False), ("x02", -0.005, 0.03, False), ("z1", 0.05, 0.5, True), ("z2", 0.1, 1.0, True),
         ("ps", 2000, 30000, True),
         ("k_l", 0.3, 0.9, False), ("t_visc", 0.4, 1.0, False), ("ks", 1.05, 2.24, False)]
SPACE4 = [("eps_sd", 0.001, 0.05, True), ("eps_fc", 2, 400, True), ("asym", -0.3, 0.3, False),
          ("leak", 0.0, 0.02, False), ("jet", 1, 1000, True), ("Rec", 200, 1200, True),
          ("epsx_sd", 0.001, 0.1, True), ("turbf", 0.001, 0.3, True)]
RUNGS = {"r1": 1, "r2": 2, "r3": 3, "r4": 3}


def lhs(n, space, rng):
    X = {}
    for name, lo, hi, lg in space:
        u = (rng.permutation(n) + rng.random(n)) / n
        X[name] = np.exp(np.log(lo) + u * (np.log(hi) - np.log(lo))) if lg else lo + u * (hi - lo)
    return X


def settings(rung, v, rabbit=False):
    s = v["s"]
    p = F.scaled(s)
    for k in ("m1", "m2"):
        p[k] *= v["mass"]
    p["mb"] *= v["mass"] * v["mbr"]
    p["k1"] *= v["stiff"]; p["k2"] *= v["stiff"] * v["k2r"]; p["kc"] *= v["stiff"] * v["kcr"]
    p["kb"] *= v["stiff"] * v["kbr"]
    p["T1"] *= v["Tr"]; p["T2"] /= v["Tr"]
    p["x01"] = v["x01"] * s / 0.3; p["x02"] = v["x02"] * s / 0.3
    p["z1"] = v["z1"]; p["z2"] = v["z2"]
    if rung == "r4":
        p["asym"] = v["asym"]; p["leak"] = v["leak"] * s / 0.3; p["leakw"] = 0.25 * p["L"]
        p["jet"] = v["jet"]; p["Rec"] = v["Rec"]; p["turbf"] = v.get("turbf", 0.0)
    flow = dict(k_l=v["k_l"], k_ex=F.FLOW["k_ex"], t_visc=v["t_visc"], ks=v["ks"])
    return p, flow


def hnr_praat(rad, fs):
    import parselmouth
    from scipy.signal import resample_poly
    y = resample_poly(rad, 1, 4)
    y = y / (np.abs(y).max() + 1e-30) * 0.5
    snd = parselmouth.Sound(y, sampling_frequency=fs / 4)
    h = snd.to_harmonicity_cc(time_step=0.01, minimum_pitch=150)
    v = h.values[h.values > -199]
    return float(np.mean(v)) if len(v) else np.nan


def one(args):
    rung, v, seed = args
    p, flow = settings(rung, v)
    eps_sd = v.get("eps_sd", 0.0) if rung == "r4" else 0.0
    try:
        r = F.simulate(RUNGS[rung], p, v["ps"], dur=0.40, eps_sd=eps_sd, eps_fc=v.get("eps_fc", 8.0), seed=seed,
                       flow=flow, epsx_sd=v.get("epsx_sd", 0.0) if rung == "r4" else 0.0)
        if not np.all(np.isfinite(r["U"])):
            return dict(osc=False, bad=True)
        m = F.measures(r, tail=0.2)
        m.pop("harm_dB", None)
        if m.get("osc"):
            m["HNR"] = hnr_praat(r["rad"][-int(0.2 * F.FS):], F.FS)
            # jitter and shimmer read from the radiated sound with Praat, as his were (the source's kept aside)
            m["jitter_src"], m["shimmer_src"] = m.get("jitter_pct"), m.get("shimmer_dB")
            m["jitter_pct"], m["shimmer_dB"] = F.praat_jitter_shimmer(r["rad"][-int(0.25 * F.FS):], F.FS)
            m["open_frac"] = m["g_max"] / p["L"]
        return m
    except Exception as e:  # noqa: BLE001
        return dict(osc=False, err=str(e)[:80])


def search(n):
    rng = np.random.default_rng(3)
    jobs, meta = [], []
    for rung in RUNGS:
        space = SPACE + (SPACE4 if rung == "r4" else [])
        X = lhs(n, space, rng)
        for i in range(n):
            v = {k: float(X[k][i]) for k in X}
            jobs.append((rung, v, i)); meta.append((rung, v))
        # the free rabbit test: rabbit size and in vivo pushes, the rest as wide
        Xr = lhs(n // 2, space, rng)
        Xr["s"] = rng.uniform(0.37, 0.45, n // 2) / 1.4
        Xr["ps"] = rng.uniform(7200, 10500, n // 2)
        for i in range(n // 2):
            v = {k: float(Xr[k][i]) for k in Xr}
            v["rabbit"] = 1.0
            jobs.append((rung, v, 10000 + i)); meta.append((rung, v))
    with Pool(4) as pool:
        res = pool.map(one, jobs, chunksize=8)
    OUT.mkdir(parents=True, exist_ok=True)
    rows = [dict(rung=m[0], **m[1], **r) for m, r in zip(meta, res)]
    (OUT / "step3a_search.json").write_text(json.dumps(rows))
    print("done", len(rows))


def inband(r, bands, keys=None):
    keys = keys or list(bands)
    return all((k in r and r[k] is not None and np.isfinite(r[k]) and bands[k][0] <= r[k] <= bands[k][1]) for k in keys)


def summary():
    rows = json.loads((OUT / "step3a_search.json").read_text())
    out = {}
    for rung in RUNGS:
        R = [r for r in rows if r["rung"] == rung and not r.get("rabbit")]
        Rr = [r for r in rows if r["rung"] == rung and r.get("rabbit")]
        osc = [r for r in R if r.get("osc")]
        d = dict(settings=len(R), oscillating=len(osc))
        d["each_property_reached"] = {k: int(sum(inband(r, HIS, [k]) for r in osc)) for k in HIS}
        d["range_seen"] = {k: [round(float(np.nanpercentile([r[k] for r in osc if k in r], q)), 3) for q in (1, 50, 99)]
                           for k in list(HIS) + ["OQ", "U_mean", "open_frac"] if any(k in r for r in osc)}
        src = ["f0", "H1_H2", "slope_dB_oct", "NAQ"]
        d["source_shape_together"] = int(sum(inband(r, HIS, src) for r in osc))
        d["all_his_together"] = int(sum(inband(r, HIS) for r in osc))
        # widened by the stated accuracy of his source estimates (HIS_BUZZ: ~2-3 dB, NAQ +-0.02)
        wide = dict(HIS, H1_H2=(11, 19), slope_dB_oct=(-15, -9), NAQ=(0.17, 0.23))
        d["source_shape_together_widened"] = int(sum(inband(r, wide, src) for r in osc))
        d["all_his_together_widened"] = int(sum(inband(r, wide) for r in osc))
        oscr = [r for r in Rr if r.get("osc")]
        d["rabbit"] = dict(settings=len(Rr), oscillating=len(oscr),
                           each={k: int(sum(inband(r, RABBIT, [k]) for r in oscr)) for k in RABBIT},
                           all_together=int(sum(inband(r, RABBIT) for r in oscr)))
        best = sorted(osc, key=lambda r: sum(
            0 if (k in r and np.isfinite(r[k]) and HIS[k][0] <= r[k] <= HIS[k][1]) else
            min(abs(r.get(k, 1e9) - HIS[k][0]), abs(r.get(k, 1e9) - HIS[k][1])) / (HIS[k][1] - HIS[k][0] + 1e-9)
            for k in HIS))[:3]
        d["closest_to_his"] = [{k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items()} for r in best]
        out[rung] = d
        print(rung, json.dumps({k: v for k, v in d.items() if k != "closest_to_his"}))
    AN.mkdir(parents=True, exist_ok=True)
    (AN / "step3a_search.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "search"
    if cmd == "search":
        search(int(sys.argv[2]) if len(sys.argv) > 2 else 1200)
    elif cmd == "summary":
        summary()


# ------------------------------------------------------------------ settled by optimisation, not by luck
SRC = ["f0", "H1_H2", "slope_dB_oct", "NAQ"]
RAB = ["f0", "U_mean", "open_frac", "OQ"]


def miss(m, bands, keys):
    """Sum of squared distances outside each band, in band widths (0 = all inside)."""
    if not m.get("osc"):
        return 50.0
    t = 0.0
    for k in keys:
        v = m.get(k, np.nan)
        lo, hi = bands[k]
        if not np.isfinite(v):
            t += 25.0
        elif v < lo:
            t += ((lo - v) / (hi - lo)) ** 2
        elif v > hi:
            t += ((v - hi) / (hi - lo)) ** 2
    return t


def _opt_job(args):
    from scipy.optimize import minimize
    rung, v0, target, fixed = args
    space = SPACE + (SPACE4 if rung == "r4" else [])
    names = [s[0] for s in space if s[0] not in fixed]
    lo = np.array([np.log(s[1]) if s[3] else s[1] for s in space if s[0] not in fixed])
    hi = np.array([np.log(s[2]) if s[3] else s[2] for s in space if s[0] not in fixed])
    lg = [s[3] for s in space if s[0] not in fixed]

    def unpack(u):
        u = np.clip(u, 0, 1)
        v = dict(v0); v.update(fixed)
        for i, nm in enumerate(names):
            x = lo[i] + u[i] * (hi[i] - lo[i])
            v[nm] = float(np.exp(x) if lg[i] else x)
        return v
    u0 = np.array([((np.log(v0[nm]) if lg[i] else v0[nm]) - lo[i]) / (hi[i] - lo[i]) for i, nm in enumerate(names)])
    bands, keys = {"his": (HIS, SRC), "rabbit": (RABBIT, RAB), "his_all": (HIS, list(HIS))}[target]
    best = [1e9, None, None]

    def f(u):
        v = unpack(u)
        m = one((rung, v, 0))
        c = miss(m, bands, keys) + 10.0 * np.sum(np.clip(-u, 0, None) + np.clip(u - 1, 0, None))
        if c < best[0]:
            best[:] = [c, v, m]
        return c
    minimize(f, np.clip(u0, 0.02, 0.98), method="Nelder-Mead",
             options=dict(maxfev=int(os.environ.get("MAXFEV", "260")), initial_simplex=None, xatol=1e-3, fatol=1e-4, adaptive=True))
    return rung, target, best[0], best[1], best[2]


def optimise(nstart=4):
    rows = json.loads((OUT / "step3a_search.json").read_text())
    jobs = []
    for rung in RUNGS:
        for target in ("his", "rabbit"):
            R = [r for r in rows if r["rung"] == rung and bool(r.get("rabbit")) == (target == "rabbit") and r.get("osc")]
            bands, keys = (HIS, SRC) if target == "his" else (RABBIT, RAB)
            R.sort(key=lambda r: miss(r, bands, keys))
            space = SPACE + (SPACE4 if rung == "r4" else [])
            for r in R[:nstart]:
                v0 = {s[0]: r.get(s[0], 0.002) for s in space}
                fixed = {}
                if target == "rabbit":
                    fixed = dict(s=v0["s"], ps=v0["ps"])     # rabbit size and in vivo push stay as drawn
                jobs.append((rung, v0, target, fixed))
    with Pool(4) as pool:
        res = pool.map(_opt_job, jobs, chunksize=1)
    out = json.loads((AN / "step3a_optimise.json").read_text()) if (AN / "step3a_optimise.json").exists() else {}
    seen = set()
    for rung, target, c, v, m in res:
        if f"{rung}_{target}" not in seen:
            out.pop(f"{rung}_{target}", None); seen.add(f"{rung}_{target}")
    for rung, target, c, v, m in res:
        key = f"{rung}_{target}"
        if key not in out or c < out[key]["miss"]:
            out[key] = dict(miss=round(float(c), 4), settings={k: float(f"{x:.9g}") for k, x in v.items()},
                            measures={k: (round(x, 4) if isinstance(x, float) else x) for k, x in m.items()})
        print(key, round(c, 4), {k: round(m.get(k, np.nan), 3) for k in {"his": SRC, "rabbit": RAB, "his_all": list(HIS)}[target]}, flush=True)
    (AN / "step3a_optimise.json").write_text(json.dumps(out, indent=1))


def optimise_all():
    """r4 on all of his fold properties at once (shape + jitter + shimmer + purity), from its best shape matches."""
    prev = json.loads((AN / "step3a_optimise.json").read_text())
    rows = json.loads((OUT / "step3a_search.json").read_text())
    R = [r for r in rows if r["rung"] == "r4" and not r.get("rabbit") and r.get("osc")]
    R.sort(key=lambda r: miss(r, HIS, list(HIS)))
    space = SPACE + SPACE4
    starts = [dict(prev["r4_his"]["settings"]), dict(prev["r4_his"]["settings"])] + [{s[0]: r.get(s[0], 0.01) for s in space} for r in R[:2]]
    starts[0].update(turbf=0.7, epsx_sd=0.002, eps_fc=8.0); starts[1].update(turbf=0.05, epsx_sd=0.04, eps_fc=200.0)
    for v in starts:
        v.setdefault("turbf", 0.01); v.setdefault("epsx_sd", 0.002)
    jobs = [("r4", {s[0]: v[s[0]] for s in space}, "his_all", {}) for v in starts]
    with Pool(4) as pool:
        res = pool.map(_opt_job, jobs, chunksize=1)
    best = min(res, key=lambda x: x[2])
    for rung, target, c, v, m in res:
        print(rung, target, round(c, 4), {k: round(m.get(k, np.nan), 3) for k in HIS}, flush=True)
    prev["r4_his_all"] = dict(miss=round(float(best[2]), 4), settings={k: float(f"{x:.9g}") for k, x in best[3].items()},
                              measures={k: (round(x, 4) if isinstance(x, float) else x) for k, x in best[4].items()})
    (AN / "step3a_optimise.json").write_text(json.dumps(prev, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "optimise":
    optimise(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "optimise_all":
    optimise_all()


def _robust_job(args):
    key, v, seed = args
    rng = np.random.default_rng(seed)
    rung = key.split("_")[0]
    target = key[len(rung) + 1:]
    bands, keys = {"his": (HIS, SRC), "rabbit": (RABBIT, RAB), "his_all": (HIS, list(HIS))}[target]
    w = {k: (x * np.exp(0.01 * rng.standard_normal()) if isinstance(x, float) and k not in ("rabbit",) else x)
         for k, x in v.items()}
    m = one((rung, w, 0))
    return key, miss(m, bands, keys)


def robust(n=24):
    """Is each found match robust? Every setting nudged at random by ~1 % (n times): how often does it stay a match
    (miss < 0.05), and the median miss."""
    opt = json.loads((AN / "step3a_optimise.json").read_text())
    jobs = [(k, d["settings"], i) for k, d in opt.items() if not k.startswith("robust") for i in range(n)]
    with Pool(4) as pool:
        res = pool.map(_robust_job, jobs, chunksize=2)
    rob = {}
    for k in opt:
        if k.startswith("robust"):
            continue
        mm = np.array([c for kk, c in res if kk == k])
        rob[k] = dict(found_miss=opt[k]["miss"], nudged_still_match=round(float(np.mean(mm < 0.05)), 2),
                      nudged_median_miss=round(float(np.median(mm)), 3))
        print(k, rob[k], flush=True)
    opt["robustness_1pct"] = rob
    (AN / "step3a_optimise.json").write_text(json.dumps(opt, indent=1))


if __name__ == "__main__" and len(sys.argv) > 1 and sys.argv[1] == "robust":
    robust()
