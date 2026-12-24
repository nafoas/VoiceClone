"""Movement within his ũ, decided by held-back cycles (Da Boss 12-24, "Build the movement"), on the best mouths of
his clip's paused round 1 (one fixed shape, steady air).

For each mouth (its anatomy fixed; folds, shape and level free): the still fit on frames 0, 2, 4, 6 (from its round-1
folds, shape and settled folds), then each movement added alone (push, lips, tongue, velum, and every width free for
comparison), then, one at a time, each other on top of the one that predicts frames 1, 3, 5 best, until all four
are in. Everything is recorded; the margin decides afterwards which are kept.
    python scripts/onemouth/step8_move_his.py [workers] [cid ...]"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, pickle, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SCR = ROOT / "out/onemouth"; OUT = ROOT / "analysis/onemouth"; RAW = SCR / "step8_game_raw"
FIT, TEST = [0, 2, 4, 6], [1, 3, 5]
PHYS = ["push", "lips", "tongue", "velum"]
CIDS = [18, 40, 35, 51, 0]


def job(cid):
    import step8_folds as S
    import step8_move as MV
    jl = SCR / f"step8_move_his_{cid}.jsonl"
    rows = {r["grain"]: r for r in map(json.loads, filter(str.strip, open(jl)))} if jl.exists() else {}
    saved = {}
    cand = json.loads((RAW / f"his_{cid}.json").read_text())
    anat = np.array(cand["anat"]); srch = cand["search"]
    st_all = pickle.loads((RAW / f"his_{cid}_states.pkl").read_bytes())

    def record(grain, cur, t0):
        test = MV.sound("his", anat, tuple(grain.split("+")) if grain not in ("still", "none") else (), idx=TEST)
        c_test = MV.predict(test, cur["F"], cur["x"], MV.nearest_states(cur["states"], FIT, TEST))
        r = dict(cid=cid, grain=grain, ok=True, F=list(map(float, cur["F"])), x=list(map(float, cur["x"])),
                 move=list(map(float, cur["x"][9:])), chi2_fit_start=float(cur.get("chi2_start", np.nan)),
                 chi2_fit=float(cur["chi2"]), chi2_test=c_test, seconds=round(time.time() - t0))
        with open(jl, "a") as fh:
            fh.write(json.dumps(r) + "\n")
        rows[grain] = r; saved[grain] = cur
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items() if k not in ("x", "F")}),
              flush=True)

    def run(moves, F0, x_prev, states, prev_moves=()):
        """moves: the movements now (PHYS order, or 'all'); x_prev: the previous fit's numbers, with prev_moves."""
        grain = "+".join(moves) if moves else "still"
        if grain in rows:
            return rows[grain]
        t0 = time.time()
        snd = MV.sound("his", anat, tuple(moves), idx=FIT)
        val = {m: [float(v)] for m, v in zip(prev_moves, np.asarray(x_prev, float)[9:])}
        x0 = np.r_[np.asarray(x_prev, float)[:9], sum((val.get(m, [0.0] * MV.MOVES[m]["n"]) for m in moves), [])]
        cur = MV.fit(snd, F0, x0, states=states)
        if not cur.get("ok"):
            r = dict(cid=cid, grain=grain, ok=False)
            with open(jl, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            rows[grain] = r
            return r
        record(grain, cur, t0)
        return rows[grain]

    def states_of(r):
        return saved[r["grain"]]["states"] if r["grain"] in saved else [st_all[j] for j in FIT]

    still = run((), np.array(srch["F"]), np.array(srch["x"]), [st_all[j] for j in FIT])
    if not still.get("ok"):
        return cid
    # the still fit given the same further steps as every movement fit (the fair baseline)
    if "none" not in rows:
        t0 = time.time()
        cur = MV.fit(MV.sound("his", anat, (), idx=FIT), np.array(still["F"]), np.array(still["x"]),
                     states=states_of(still))
        if cur.get("ok"):
            record("none", cur, t0)
    for g in PHYS + ["all"]:
        run((g,), np.array(still["F"]), np.array(still["x"]), states_of(still))
    kept = []
    best = still
    while len(kept) < len(PHYS):
        tries = []
        for g in PHYS:
            if g in kept:
                continue
            moves = tuple(sorted(kept + [g], key=PHYS.index))
            r = run(moves, np.array(best["F"]), np.array(best["x"]), states_of(best), tuple(kept)) if kept \
                else rows.get(g)
            if r is not None and r.get("ok") and r.get("chi2_test") is not None:
                tries.append((r["chi2_test"], g, r))
        if not tries:
            break
        _, g, best = min(tries, key=lambda t: t[0])
        kept = sorted(kept + [g], key=PHYS.index)      # best["x"] holds its moves in this order
    return cid


if __name__ == "__main__":
    import multiprocessing as mp
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    cids = [int(c) for c in sys.argv[2:]] or CIDS
    with mp.get_context("spawn").Pool(w) as pool:
        for c in pool.imap_unordered(job, cids):
            print("done", c, flush=True)
    rows = []
    for c in cids:
        jl = SCR / f"step8_move_his_{c}.jsonl"
        if jl.exists():
            rows += [json.loads(l) for l in open(jl) if l.strip()]
    (OUT / "step8_move_his.json").write_text(json.dumps(rows, indent=1))
