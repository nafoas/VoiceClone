"""WORKPLAN Step 7.4 (far from the answer): are there look-alike mouths?

A fake recording's numbers are made from a known mouth (the stopped model with each stretch's pulse fitted to his
clip: the same truth as step7_identify), with noise drawn from his own error bars, at his own pitches and harmonics.
Then the mouth is fitted from many very different starting mouths: every tube length from 4 to 20 cm (sizes 0.41x-2.06x, the game's spread), random widths along
the tube, random walls, nose, nostrils, sinuses, velum, pulses and microphone tilt. If every fit that matches the
fake within its noise lands on the true mouth, there is one mouth; if two different mouths match equally well, they
are look-alikes and are reported.

The tube here is the engine's 40 sections (grain None), for speed: the question is whether the family has look-alikes,
and the fake is made by the same calculator.

Outputs: analysis/onemouth/step7_multistart.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))

OUT = ROOT / "analysis/onemouth"
GRAIN = None
TUBE_CM = 9.7            # the template's tube (glottis to lips) at size x1
MAX_NFEV = int(os.environ.get("MS_NFEV", 300))
FREE_LENGTH = os.environ.get("MS_LENGTH", "0") == "1"     # the tube's length as its own unknown (Step 7.5)


def _make(seed_noise=0):
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    model, th = S7.setup(grain=GRAIN)
    S7.fit_pulses(model, th)
    truth = th.copy()
    P = model.predict(truth)
    rng = np.random.default_rng(seed_noise)
    for st, d in model.data.items():
        i = 0
        for fr in d["frames"]:
            n = len(fr["level"])
            fr["level"] = P[st][i:i + n] + rng.normal(0, fr["sig"])
            i += n
    return model, truth


def _vec_bounds(I, th, names):
    lo, hi = [], []
    for n in names:
        kind, *rest = n.split(":")
        if n == "g:scale":
            lo.append(np.log(0.3)); hi.append(np.log(4.0))
        elif n == "g:length":
            lo.append(np.log(0.5)); hi.append(np.log(2.0))
        elif kind == "g":
            lo.append(-4.0 if rest[0] != "mic_tilt" else -12.0); hi.append(4.0 if rest[0] != "mic_tilt" else 12.0)
        elif kind == "c":
            lo.append(-4.0); hi.append(4.0)
        elif kind == "v":
            lo.append(0.0); hi.append(2.0)
        elif rest[1] == "Rd":
            lo.append(0.3); hi.append(2.7)
        else:
            lo.append(-200.0); hi.append(100.0)
    return np.array(lo), np.array(hi)


def _start(I, truth, rng):
    th = truth.copy()
    th.shared["scale"] = float(np.log(rng.uniform(4.0, 20.0) / TUBE_CM))     # tube 4-20 cm, as the game's spread
    if FREE_LENGTH:                                   # and the tube 20 % shorter to 25 % longer than the size says
        th.shared["length"] = float(np.log(rng.uniform(0.8, 1.25)))
    for k in ("wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V"):
        th.shared[k] = float(rng.normal(0, 0.5))
    th.shared["mic_tilt"] = float(rng.normal(0, 2.0))
    for sh in th.shapes.values():
        sh["c"] = rng.normal(0, 0.7, len(sh["c"]))
        sh["velum"] = float(sh["velum"] * rng.uniform(0.3, 3.0)) if sh["velum"] > 0 else float(rng.uniform(0, 0.05))
    for st in th.stretches.values():
        st["Rd"] = float(rng.uniform(0.5, 2.5)); st["gain"] = -60.0
    return th


def fit_from(I, model, truth, y, sig, th0, names, lo, hi, max_nfev=MAX_NFEV, verbose=0):
    """Least squares in error bars from th0 over the unknowns `names` (the rest stay as in th0)."""
    from scipy.optimize import least_squares
    order = list(model.data)
    x0 = np.clip(th0.vector(names), lo + 1e-9, hi - 1e-9)

    def unpack(x):
        th = th0.copy()
        for n, v in zip(names, x):
            th.set(n, v)
        return th

    def resid(x):
        P = model.predict(unpack(x))
        return (np.concatenate([P[s] for s in order]) - y) / sig

    def jac(x):
        J, *_ = I.jacobian(model, unpack(x), names, one_sided=True)
        return J
    r0 = resid(x0)
    sol = least_squares(resid, x0, jac=jac, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=max_nfev,
                        ftol=1e-6, xtol=1e-8, verbose=verbose)
    return unpack(sol.x), sol, float(r0 @ r0)


def set_gains(model, th):
    """Each stretch's level set to match (closed form), the rest as in th."""
    obs = model.observed()
    P0 = model.predict(th)
    for st in model.data:
        yy, ss = obs[st]; w = 1 / ss ** 2
        th.stretches[st]["gain"] += float(np.sum(w * (yy - P0[st])) / np.sum(w))


def _job(seed):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from scipy.optimize import least_squares
    from prince_voice.onemouth import identify as I
    I.FREE_LENGTH = FREE_LENGTH
    t0 = time.time()
    model, truth = _make()
    names = I.param_names(truth)
    obs = model.observed(); order = list(model.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    lo, hi = _vec_bounds(I, truth, names)
    rng = np.random.default_rng(1000 + seed)
    th0 = _start(I, truth, rng) if seed >= 0 else truth.copy()
    if seed >= 0:                                   # each stretch's level set to match at the start (closed form)
        P0 = model.predict(th0)
        for st in order:
            yy, ss = obs[st]; w = 1 / ss ** 2
            th0.stretches[st]["gain"] += float(np.sum(w * (yy - P0[st])) / np.sum(w))
    x0 = np.clip(th0.vector(names), lo + 1e-9, hi - 1e-9)

    def unpack(x):
        th = truth.copy()
        for n, v in zip(names, x):
            th.set(n, v)
        return th

    def resid(x):
        P = model.predict(unpack(x))
        return (np.concatenate([P[s] for s in order]) - y) / sig

    def jac(x):
        J, *_ = I.jacobian(model, unpack(x), names, one_sided=True)
        return J
    r0 = resid(x0)
    sol = least_squares(resid, x0, jac=jac, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=MAX_NFEV,
                        ftol=1e-6, xtol=1e-8, verbose=int(os.environ.get("MS_VERBOSE", 0)))
    thf = unpack(sol.x)
    rt = resid(truth.vector(names))
    return dict(seed=seed, seconds=round(time.time() - t0), nfev=int(sol.nfev), status=int(sol.status),
                chi2_start=float(r0 @ r0), chi2_end=float(sol.fun @ sol.fun), chi2_truth=float(rt @ rt),
                values=int(len(y)), scale_start=float(np.exp(th0.shared["scale"])),
                scale_end=float(np.exp(thf.shared["scale"])),
                shared_end={k: float(v) for k, v in thf.shared.items()},
                shared_true={k: float(v) for k, v in truth.shared.items()},
                shapes_rms_err_db={sh: float(8.686 * np.sqrt(np.mean((thf.shapes[sh]["c"] - truth.shapes[sh]["c"]) ** 2)))
                                   for sh in truth.shapes},
                names=names, x_true=[float(v) for v in truth.vector(names)], x_end=[float(v) for v in sol.x],
                x_start=[float(v) for v in x0],
                Rd_err={st: float(thf.stretches[st]["Rd"] - truth.stretches[st]["Rd"]) for st in truth.stretches})


def main(n=40, workers=4, first=0):
    """Seeds first..first+n-1 (and the fit from the truth, seed -1, with the first batch); several batches may run
    at once, each adding its rows to the same file."""
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    t0 = time.time()
    rows = []
    seeds = ([-1] if first == 0 else []) + list(range(first, first + n))
    if os.environ.get("MS_SEEDS"):                     # rerun only these (e.g. ones a stopped run left out)
        seeds = [int(x) for x in os.environ["MS_SEEDS"].split(",")]
    path = OUT / "step7_multistart.json"
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_job, seeds):
            rows.append(r)
            print(f"{time.time() - t0:.0f} s seed {r['seed']}: chi2 {r['chi2_start']:.0f} -> {r['chi2_end']:.0f} "
                  f"(truth {r['chi2_truth']:.0f}, {r['values']} values); size {r['scale_start']:.2f} -> "
                  f"{r['scale_end']:.3f}", flush=True)
            old = json.load(open(path))["rows"] if path.exists() else []
            if old and json.load(open(path)).get("free_length") != FREE_LENGTH:
                old = []                                    # an earlier run of another family: replaced
            mine = {q["seed"] for q in rows}
            allrows = [q for q in old if q["seed"] not in mine] + rows
            json.dump(dict(rows=sorted(allrows, key=lambda q: q["seed"]), grain=GRAIN, free_length=FREE_LENGTH,
                           max_nfev=MAX_NFEV), open(path, "w"), indent=1, ensure_ascii=False)


def summary():
    """Each fit's end, classified against the fit from the truth (seed -1, the best the noise allows):
    the true mouth (as good, and the same mouth), a look-alike (as good within what a reading could notice, ~200,
    but a different mouth), or a worse mouth (the fit stuck somewhere the clip rules out)."""
    from prince_voice.onemouth import identify as I
    path = OUT / "step7_multistart.json"
    D = json.load(open(path))
    I.FREE_LENGTH = D.get("free_length", False)
    rows = D["rows"]
    ref = [r for r in rows if r["seed"] == -1][0]
    model, truth = _make()
    names = ref["names"]
    J, *_ = I.jacobian(model, truth, names)
    cr = dict(zip(names, I.fisher_summary(J, names)["cr"]))
    pinned = [n for n in names if n.startswith("c:") and 8.686 * cr[n] < 3.0]
    from scipy.stats import chi2 as _chi2
    joint95 = float(_chi2.ppf(0.95, len(names)))
    lim_size = 300 * float(cr["g:scale"])                      # 3 error bars, in %
    lim_len = 300 * float(cr["g:length"]) if "g:length" in cr else 1e9
    xr = dict(zip(names, ref["x_end"]))
    out = []
    for r in rows:
        if r["seed"] < 0:
            continue
        x = dict(zip(r["names"], r["x_end"]))
        d = r["chi2_end"] - ref["chi2_end"]
        size = float(100 * (np.exp(x["g:scale"] - xr["g:scale"]) - 1))
        length = float(100 * (np.exp(x.get("g:length", 0) - xr.get("g:length", 0)) - 1))
        wbad = int(sum(abs(x[n] - xr[n]) / cr[n] > 3 for n in pinned))
        wrms = float(8.686 * np.sqrt(np.mean([(x[n] - xr[n]) ** 2 for n in pinned])))
        # the true mouth: inside its own joint 95 % region (all unknowns together: misfit within chi2_p(0.95) of
        # the fit from the truth; single widths may then be past 3 bars, as noise allows); a near miss: not
        # inside it, but within what a reading could notice (200); a look-alike: a near miss of another size
        # (beyond 1 %) or another tube length; worse: beyond 200
        if d <= joint95:
            cls = "true mouth"
        elif d < 200:
            cls = "look-alike" if (abs(size) > lim_size or abs(length) > lim_len) else "near miss"
        else:
            cls = "worse"
        out.append(dict(seed=r["seed"], start_size=r["scale_start"], delta_chi2=d, size_pct=size, length_pct=length,
                        pinned_widths_off=wbad, pinned_width_rms_db=wrms, status=r["status"], nfev=r["nfev"],
                        stalled=r["status"] != 0, cls=cls))
    counts = {c: sum(o["cls"] == c for o in out) for c in ("true mouth", "near miss", "look-alike", "worse")}
    by_start = {}
    for a, b in ((0.4, 0.7), (0.7, 0.9), (0.9, 1.1), (1.1, 1.4), (1.4, 2.1)):
        sel = [o for o in out if a <= o["start_size"] < b]
        if sel:
            by_start[f"{a}-{b}"] = dict(starts=len(sel), within_200=sum(o["delta_chi2"] < 200 for o in sel),
                                        size_within_1pct=sum(abs(o["size_pct"]) < 1 for o in sel),
                                        median_delta=float(np.median([o["delta_chi2"] for o in sel])),
                                        hit_step_cap=sum(not o["stalled"] for o in sel))
    D["summary"] = dict(reference_chi2=ref["chi2_end"], values=ref["values"], unknowns=len(names),
                        another_mouth_beyond_pct=dict(size=lim_size, length=lim_len),
                        joint_95_region=joint95, pinned_width_unknowns=len(pinned), counts=counts,
                        by_start_size=by_start, rows=out)
    text = json.dumps(D, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o))
    open(path, "w").write(text)                       # written whole, so a failure cannot leave half a file
    print(json.dumps(counts), "joint 95 % region:", round(joint95))
    print(json.dumps(by_start))
    for o in sorted(out, key=lambda q: q["delta_chi2"])[:15]:
        print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in o.items()}))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summary(); sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "one":
        r = _job(int(sys.argv[2]))
        print(json.dumps({k: v for k, v in r.items() if k not in ("shared_end", "shared_true", "names", "x_true",
                                                                  "x_end", "x_start")}, ensure_ascii=False))
        print("shared end:", {k: round(v, 3) for k, v in r["shared_end"].items()})
    else:
        a = [int(x) for x in sys.argv[1:]]
        main(*a) if a else main()
