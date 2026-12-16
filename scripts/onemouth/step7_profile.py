"""WORKPLAN Step 7.4 (far from the answer), by size: the profile over every size of mouth.

The same fake as step7_multistart (the known mouth at size x1, his pitches and harmonics, noise from his error
bars). The size is fixed at each of 25 values spanning the game's tube lengths (4-20 cm; the true tube is 9.7 cm),
and everything else is fitted: every width of every sound, the velum, walls, nose, nostrils, sinuses, the
microphone's tilt, each stretch's pulse and level. Starts at each size:
  - "scaled": the true mouth's shapes at that size (what a candidate built from the template would start from);
  - "path up" / "path down": the best fit at the next size towards x1 (following one family of mouths);
  - two random mouths (widths, walls, nose, pulses all drawn at random).
The best misfit at each size is the profile (Raue et al. 2009). One clear dip at the true size, with every other
size worse by far more than the noise, means the clip fixes his size; a second dip as low would be a look-alike.

Outputs: analysis/onemouth/step7_profile.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
TUBE_CM = 9.7
SIZES = sorted(set(np.round(np.geomspace(4.0 / TUBE_CM, 20.0 / TUBE_CM, 24), 4).tolist()) | {1.0})
NFEV = int(os.environ.get("PR_NFEV", 150))


def _ctx():
    from prince_voice.onemouth import identify as I
    import step7_multistart as MS
    model, truth = MS._make()
    order = list(model.data)
    obs = model.observed()
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    names_all = I.param_names(truth)
    names = [n for n in names_all if n != "g:scale"]
    lo, hi = MS._vec_bounds(I, truth, names)
    return I, MS, model, truth, y, sig, names, lo, hi


def _row(I, size, start, th, sol, chi2_0, truth, t0):
    return dict(size=size, tube_cm=round(size * TUBE_CM, 2), start=start, chi2_start=chi2_0,
                chi2=float(sol.fun @ sol.fun), nfev=int(sol.nfev), status=int(sol.status),
                seconds=round(time.time() - t0),
                shared={k: float(v) for k, v in th.shared.items()},
                Rd={st: float(v["Rd"]) for st, v in th.stretches.items()},
                width_rms_db_vs_truth={sh: float(8.686 * np.sqrt(np.mean((th.shapes[sh]["c"] - truth.shapes[sh]["c"]) ** 2)))
                                       for sh in th.shapes},
                x={n: float(th.get(n)) for n in I.param_names(th)})


def _scaled(I, MS, model, truth, size):
    th = truth.copy(); th.shared["scale"] = float(np.log(size))
    MS.set_gains(model, th)
    return th


def _random(I, MS, model, truth, size, seed):
    rng = np.random.default_rng(5000 + seed)
    th = MS._start(I, truth, rng)
    th.shared["scale"] = float(np.log(size))
    MS.set_gains(model, th)
    return th


def job(task):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    I, MS, model, truth, y, sig, names, lo, hi = _ctx()
    kind = task[0]
    rows = []
    if kind == "path":                      # follow one family of mouths outwards from x1
        sizes = [s for s in SIZES if s >= 1.0] if task[1] == "up" else [s for s in SIZES if s <= 1.0][::-1]
        prev = None
        for s in sizes:
            t0 = time.time()
            th0 = _scaled(I, MS, model, truth, s) if prev is None else prev.copy()
            th0.shared["scale"] = float(np.log(s))
            if prev is not None:
                MS.set_gains(model, th0)
            th, sol, c0 = MS.fit_from(I, model, truth, y, sig, th0, names, lo, hi, max_nfev=NFEV)
            rows.append(_row(I, s, f"path {task[1]}", th, sol, c0, truth, t0))
            prev = th
    elif kind == "scaled":
        s = task[1]; t0 = time.time()
        th, sol, c0 = MS.fit_from(I, model, truth, y, sig, _scaled(I, MS, model, truth, s), names, lo, hi,
                                  max_nfev=NFEV)
        rows.append(_row(I, s, "scaled", th, sol, c0, truth, t0))
    else:
        s, seed = task[1], task[2]; t0 = time.time()
        th, sol, c0 = MS.fit_from(I, model, truth, y, sig, _random(I, MS, model, truth, s, seed), names, lo, hi,
                                  max_nfev=NFEV)
        rows.append(_row(I, s, f"random {seed}", th, sol, c0, truth, t0))
    return rows


def main(workers=4):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    tasks = [("path", "up"), ("path", "down")] + [("scaled", s) for s in SIZES] + \
            [("random", s, k) for k in range(2) for s in SIZES]
    t0 = time.time()
    rows = []
    with mp.get_context("spawn").Pool(workers) as p:
        for rr in p.imap_unordered(job, tasks):
            rows += rr
            for r in rr:
                print(f"{time.time() - t0:.0f} s  size {r['size']:.3f} ({r['tube_cm']} cm) {r['start']}: chi2 "
                      f"{r['chi2_start']:.0f} -> {r['chi2']:.0f} ({r['nfev']} steps)", flush=True)
            json.dump(dict(sizes=SIZES, rows=sorted(rows, key=lambda q: (q["size"], q["start"]))),
                      open(OUT / "step7_profile.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
