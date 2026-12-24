"""Movement within his ũ, decided by held-back cycles (Da Boss 12-24, "Build the movement"), on the best mouths of
his clip's paused round 1 (one fixed shape, steady air).

As on the fakes (step8_move_test.py joint/forward): for each mouth (its anatomy fixed), the whole inner search
(step8_folds.search: the game's starting folds and shape, then downhill in folds, shape and movement together, 24
steps) on frames 0, 2, 4, 6, with these movements free from the start; judged on frames 1, 3, 5. First nothing
moving ('none', the baseline), each movement alone, and every width free (for comparison); then, one at a time, each
other added to the set that predicts frames 1, 3, 5 best, until all four are in. Everything is recorded; the margin
decides afterwards which are kept.
    python scripts/onemouth/step8_move_his.py [workers] [cid ...]"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SCR = ROOT / "out/onemouth"; OUT = ROOT / "analysis/onemouth"; RAW = SCR / "step8_game_raw"
JL = SCR / "step8_move_his.jsonl"
ST_DIR = SCR / "step8_move_raw"


def save_states(cid, grain, st):
    import pickle
    ST_DIR.mkdir(exist_ok=True)
    (ST_DIR / f"his_{cid}_{grain}.pkl").write_bytes(pickle.dumps(st))


def states_for(cid):
    import pickle

    def f(grain):
        q = ST_DIR / f"his_{cid}_{grain}.pkl"
        return pickle.loads(q.read_bytes()) if q.exists() else None
    return f
FIT, TEST = [0, 2, 4, 6], [1, 3, 5]
CIDS = [18, 40, 35, 51, 0]          # the paused round's best five (402, 422, 426, 443, 449)


def job(task):
    cid, grain = task
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    t0 = time.time()
    anat = np.array(json.loads((RAW / f"his_{cid}.json").read_text())["anat"])
    moves = () if grain == "none" else tuple(grain.split("+"))
    model, th = G._model("his")
    snd = MV.sound("his", anat, moves, idx=FIT)
    x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"], np.zeros(snd.nm)]
    r = S.search(snd, x0, starts=[G.start_folds(anat), S.F_LEDGER.copy()], iters=24)
    R = {q["grain"]: q for q in map(json.loads, filter(str.strip, open(JL))) if q["cid"] == cid and q.get("ok")} \
        if JL.exists() else {}
    r, nest = MV.nest(snd, R, grain, r, states_of=states_for(cid))
    if not r.get("ok"):
        return dict(cid=cid, grain=grain, ok=False, nest=nest, seconds=round(time.time() - t0))
    st = r.pop("states")
    save_states(cid, grain, st)
    test = MV.sound("his", anat, moves, idx=TEST)
    c_test = MV.predict(test, np.array(r["F"]), np.array(r["x"]), MV.nearest_states(st, FIT, TEST))
    return dict(cid=cid, grain=grain, ok=True, F=r["F"], x=r["x"], move=r["x"][9:], chi2_fit=r["chi2_search"],
                chi2_test=c_test, judge_fit=r["judge"].get("chi2"), nest=nest, seconds=round(time.time() - t0))


def worse_than_subset(R):
    """Rows (grains) that fit their own frames worse than the same mouth with one movement fewer."""
    import step8_move as MV
    out = []
    for g, r in R.items():
        par = [R[k]["chi2_fit"] for k in MV.subsets(g) if k in R and R[k].get("ok")]
        if par and (not r.get("ok") or r["chi2_fit"] > min(par)) and MV.retry_nest(r):
            out.append(g)
    return out


def renest_job(task):
    """The nesting rule (step8_move.nest) on a row made without it: no new search, only the refit from the subset."""
    cid, grain = task
    import step8_move as MV
    t0 = time.time()
    rows = [q for q in map(json.loads, filter(str.strip, open(JL))) if q["cid"] == cid]
    R = {q["grain"]: q for q in rows if q.get("ok")}
    old = [q for q in rows if q["grain"] == grain][-1]
    anat = np.array(json.loads((RAW / f"his_{cid}.json").read_text())["anat"])
    moves = () if grain == "none" else tuple(grain.split("+"))
    snd = MV.sound("his", anat, moves, idx=FIT)
    r0 = dict(ok=bool(old.get("ok")), chi2_search=old.get("chi2_fit"), F=old.get("F"), x=old.get("x"),
              judge=dict(chi2=old.get("judge_fit")))
    r, nest = MV.nest(snd, R, grain, r0, states_of=states_for(cid))
    if nest is None or nest.get("used") != "nest":
        return dict(old, nest=nest or dict(used="search"), seconds=round(time.time() - t0))
    st = r.pop("states")
    save_states(cid, grain, st)
    test = MV.sound("his", anat, moves, idx=TEST)
    c_test = MV.predict(test, np.array(r["F"]), np.array(r["x"]), MV.nearest_states(st, FIT, TEST))
    return dict(cid=cid, grain=grain, ok=True, F=r["F"], x=r["x"], move=r["x"][9:], chi2_fit=r["chi2_search"],
                chi2_test=c_test, judge_fit=None, nest=nest, seconds=round(time.time() - t0))


def at_bound(R):
    """Rows whose movement sits at the edge of its range (the range is a search setting, not a rule of his mouth):
    refitted with the range doubled, up to 4 times the first."""
    import step8_move as MV
    out = []
    for g, r in R.items():
        if g == "none" or not r.get("ok") or r.get("range", 1) >= 4:
            continue
        f = r.get("range", 1)
        moves = g.split("+")
        lo = np.array(sum((MV.MOVES[m]["lo"] for m in moves), [])) * f
        hi = np.array(sum((MV.MOVES[m]["hi"] for m in moves), [])) * f
        v = np.array(r["move"])
        if np.any(v <= lo + 1e-3) or np.any(v >= hi - 1e-3):
            out.append((g, 2 * f))
    return out


def widen_job(task):
    cid, grain, f = task
    import copy
    import step8_move as MV
    t0 = time.time()
    if not hasattr(MV, "_MOVES0"):
        MV._MOVES0 = copy.deepcopy(MV.MOVES)
    MV.MOVES = copy.deepcopy(MV._MOVES0)            # a pool's worker is reused: start from the first ranges
    for m in grain.split("+"):
        MV.MOVES[m] = dict(MV.MOVES[m], lo=[v * f for v in MV.MOVES[m]["lo"]], hi=[v * f for v in MV.MOVES[m]["hi"]])
    old = [q for q in map(json.loads, filter(str.strip, open(JL))) if q["cid"] == cid and q["grain"] == grain][-1]
    anat = np.array(json.loads((RAW / f"his_{cid}.json").read_text())["anat"])
    moves = tuple(grain.split("+"))
    snd = MV.sound("his", anat, moves, idx=FIT)
    cur = MV.fit(snd, np.array(old["F"]), np.array(old["x"]), states=states_for(cid)(grain), iters=24)
    if not cur.get("ok") or cur["chi2"] >= old["chi2_fit"]:
        return dict(old, range=f, widen=dict(fit=cur.get("chi2"), used="old"), seconds=round(time.time() - t0))
    save_states(cid, grain, cur["states"])
    test = MV.sound("his", anat, moves, idx=TEST)
    c_test = MV.predict(test, cur["F"], cur["x"], MV.nearest_states(cur["states"], FIT, TEST))
    return dict(cid=cid, grain=grain, ok=True, F=cur["F"].tolist(), x=cur["x"].tolist(), move=cur["x"][9:].tolist(),
                chi2_fit=cur["chi2"], chi2_test=c_test, judge_fit=None, nest=old.get("nest"), range=f,
                widen=dict(old_fit=old["chi2_fit"], old_test=old["chi2_test"], used="widened"),
                seconds=round(time.time() - t0))


def run(tasks, w, fn=None):
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(w) as pool:
        for r in pool.imap_unordered(fn or job, tasks):
            with open(JL, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                              if k not in ("x", "F")}), flush=True)


if __name__ == "__main__":
    import step8_move as MV
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    cids = [int(c) for c in sys.argv[2:]] or CIDS
    rows = lambda: [json.loads(l) for l in open(JL) if l.strip()] if JL.exists() else []
    done = {(r["cid"], r["grain"]) for r in rows()}
    first = [(c, g) for c in cids for g in ["none"] + MV.PHYS + ["all"] if (c, g) not in done]
    if first:
        run(first, w)
    while True:
        tasks, ren, wid = [], [], []
        for c in cids:
            R = {r["grain"]: r for r in rows() if r["cid"] == c}
            ren += [(c, g) for g in worse_than_subset(R)]
            wid += [(c, g, f) for g, f in at_bound(R)]
            R = {g: r for g, r in R.items() if r.get("ok")}
            if "none" in R:
                tasks += [(c, MV.key(s)) for s in MV.next_sets(R)]
        if ren:
            run(ren, w, renest_job)
            continue
        if wid:
            run(wid, w, widen_job)
            continue
        if not tasks:
            break
        run(tasks, w)
    (OUT / "step8_move_his.json").write_text(json.dumps(rows(), indent=1))
