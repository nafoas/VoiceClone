"""One mouth Step 3a: how far is each lumped rung from full detail (r5), in his error bars?

For a few r5 voices (3D tissue folds on his tubes, chosen from the r5 scan), each lumped rung (r1, r2, r3) has its
settings fitted to reproduce r5's sound: pitch, and every radiated harmonic's level (relative to the first) up to
8 kHz, weighted by his error bar at that frequency (Step 1). Then the fitted rung is run, unchanged, at other pushes
(x0.7, x1.4) beside r5 at the same pushes: a rung that is only tuned to one sound, not the same mechanism, shows here.

    python scripts/onemouth/step3a_vs_r5.py -> analysis/onemouth/step3a_vs_r5.json
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

import step3a_folds as S  # noqa: E402
import step3a_r5 as R5  # noqa: E402
from prince_voice.onemouth import folds as F  # noqa: E402
from prince_voice.onemouth import folds3d as F3  # noqa: E402

AN = ROOT / "analysis/onemouth"
EB = {int(k): v for k, v in json.loads((AN / "step2_engine_grain.json").read_text())["errbar_by_band"].items()}
EBF = np.array(sorted(EB)); EBV = np.array([EB[k] for k in sorted(EB)])
PUSHES = (0.7, 1.0, 1.4)


def errbar(f):
    return np.interp(f, EBF, EBV)


def harm(res, f0=None, tail=0.12, fmax=8000):
    """f0 and radiated harmonic levels (dB re H1) of the steady part."""
    m = F.measures(res, tail=tail)
    if not m.get("osc"):
        return None
    f0 = m["f0"]; fs = res["fs"]; y = res["rad"][-int(tail * fs):]
    P = fs / f0; nc = int(len(y) // P); N = int(round(nc * P)); y = y[-N:]
    S_ = np.abs(np.fft.rfft(y * np.hanning(N)))
    ks = np.arange(1, int(fmax // f0) + 1)
    H = np.array([S_[max(0, int(round(k * f0 * N / fs)) - 2): int(round(k * f0 * N / fs)) + 3].max() for k in ks])
    return dict(f0=f0, f=ks * f0, dB=20 * np.log10(H / H[0] + 1e-300))


def compare(a, b):
    """Worst and rms gap in error bars over the shared harmonics; pitch gap in %."""
    if a is None or b is None:
        return dict(ok=False)
    n = min(len(a["dB"]), len(b["dB"]))
    d = (a["dB"][1:n] - b["dB"][1:n]) / errbar(a["f"][1:n])
    return dict(ok=True, worst_bars=round(float(np.abs(d).max()), 2), rms_bars=round(float(np.sqrt(np.mean(d ** 2))), 2),
                share_beyond_1=round(float(np.mean(np.abs(d) > 1)), 3), f0_gap_pct=round(100 * (a["f0"] / b["f0"] - 1), 2))


def r5_ref(case):
    M = R5.load(case["shape"])
    out = {}
    for k in PUSHES:
        r = F3.run(M, case["ps"] * k, dur=0.35, zeta=case["zeta"], stiff_scale=case["scale"], dx0=case["dx0"])
        out[k] = harm(r)
    return out


def rung_run(rung, v, ps):
    p, flow = S.settings(rung, v)
    r = F.simulate(S.RUNGS[rung], p, ps, dur=0.35, flow=flow)
    return harm(r)


def fit_job(args):
    from scipy.optimize import minimize
    rung, v0, case, ref = args
    space = S.SPACE
    names = [s[0] for s in space if s[0] != "ps"]
    lo = np.array([np.log(s[1]) if s[3] else s[1] for s in space if s[0] != "ps"])
    hi = np.array([np.log(s[2]) if s[3] else s[2] for s in space if s[0] != "ps"])
    lg = [s[3] for s in space if s[0] != "ps"]

    def unpack(u):
        u = np.clip(u, 0, 1); v = dict(v0)
        for i, nm in enumerate(names):
            x = lo[i] + u[i] * (hi[i] - lo[i]); v[nm] = float(np.exp(x) if lg[i] else x)
        return v
    target = ref[1.0]
    best = [1e9, None]

    def f(u):
        v = unpack(u)
        h = rung_run(rung, v, case["ps"])
        if h is None:
            return 1e4
        n = min(len(h["dB"]), len(target["dB"]))
        d = (h["dB"][1:n] - target["dB"][1:n]) / errbar(target["f"][1:n])
        c = float(np.mean(d ** 2)) + (100 * (h["f0"] / target["f0"] - 1)) ** 2 + 5.0 * abs(len(h["dB"]) - len(target["dB"]))
        if c < best[0]:
            best[:] = [c, v]
        return c
    u0 = np.array([((np.log(v0[nm]) if lg[i] else v0[nm]) - lo[i]) / (hi[i] - lo[i]) for i, nm in enumerate(names)])
    minimize(f, np.clip(u0, 0.02, 0.98), method="Nelder-Mead", options=dict(maxfev=500, adaptive=True))
    v = best[1]
    if v is None:
        return rung, case["name"], None, None, dict(note="never oscillated near r5's sound in 500 tries")
    res = {str(k): compare(rung_run(rung, v, case["ps"] * k), ref[k]) for k in PUSHES}
    return rung, case["name"], best[0], v, res


def strong():
    """The same fits, harder: six starts per rung and case, from the wide search's settings nearest r5's pitch."""
    prev = json.loads((AN / "step3a_vs_r5.json").read_text())
    cases = prev["cases"]
    rows = json.loads((ROOT / "out/onemouth/step3a_search.json").read_text())
    refs = [r5_ref(c) for c in cases]
    jobs = []
    for c, ref in zip(cases, refs):
        if ref[1.0] is None:
            continue
        for rung in ("r1", "r2", "r3"):
            R = [r for r in rows if r["rung"] == rung and not r.get("rabbit") and r.get("osc")]
            R.sort(key=lambda r: abs(np.log(r["f0"] / ref[1.0]["f0"])))
            for r in R[:6]:
                jobs.append((rung, {s_[0]: r[s_[0]] for s_ in S.SPACE}, c, ref))
    best = {}
    with Pool(4) as pool:
        for rung, name, cost, v, r in pool.imap_unordered(fit_job, jobs):
            k = f"{rung}|{name}"
            print(k, cost, r.get("1.0"), flush=True)
            if cost is not None and (k not in best or cost < best[k]["cost"]):
                best[k] = dict(cost=round(cost, 3), by_push=r, settings=v)
            prev["fits_strong"] = best
            (AN / "step3a_vs_r5.json").write_text(json.dumps(prev, indent=1))


def main():
    scan = json.loads((ROOT / "out/onemouth/step3a_r5_scan.json").read_text())
    # r5 voices on his tubes with Chang et al.'s measured stiffness (scale 1 of the base shape) or the nearest,
    # oscillating with a pitch in his range if any, else the lowest
    # r5 voices from the shape that passes the free rabbit test at Chang et al.'s measured stiffness (cover 0.8 mm),
    # on his tubes, with a pitch in his range and ordinary damping
    ok = [r for r in scan if r.get("osc") and not r["bench"] and r["shape"] == "cover08" and 215 <= r["f0"] <= 390
          and r["zeta"] >= 0.06]
    ok.sort(key=lambda r: (abs(r["f0"] - 300), -r["zeta"]))
    cases, used = [], set()
    for r in ok:
        sig = (r["scale"], r["dx0"])
        if sig in used:
            continue
        used.add(sig)
        cases.append(dict(name=f"cover08_s{r['scale']}_z{r['zeta']}_x{r['dx0']}_p{int(r['ps'])}", shape="cover08",
                          scale=r["scale"], zeta=r["zeta"], dx0=r["dx0"], ps=r["ps"], f0=r["f0"]))
        if len(cases) == 2:
            break
    print("cases", cases, flush=True)
    refs = [r5_ref(c) for c in cases]
    opt = json.loads((AN / "step3a_optimise.json").read_text())
    jobs = []
    for c, ref in zip(cases, refs):
        if ref[1.0] is None:
            continue
        for rung in ("r1", "r2", "r3"):
            v0 = {s[0]: opt[f"{rung}_his"]["settings"][s[0]] for s in S.SPACE}
            jobs.append((rung, v0, c, ref))
    out = dict(cases=cases, r5_pushes_reached={c["name"]: {str(k): (ref[k] is not None) for k in PUSHES}
                                                for c, ref in zip(cases, refs)},
               r5_harmonics={c["name"]: {str(k): (dict(f0=ref[k]["f0"], dB=ref[k]["dB"].round(2).tolist())
                                                  if ref[k] is not None else None) for k in PUSHES}
                             for c, ref in zip(cases, refs)}, fits={})
    with Pool(4) as pool:
        for rung, name, cost, v, r in pool.imap_unordered(fit_job, jobs):
            out["fits"][f"{rung}|{name}"] = dict(cost=None if cost is None else round(cost, 3), by_push=r,
                                                 settings=v)
            print(rung, name, cost, r, flush=True)
            (AN / "step3a_vs_r5.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "strong":
        strong()
    else:
        main()
