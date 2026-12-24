"""The held-back predictions of the movement test again at the judge's step rate (176.4 kHz).

For each row (a fit on frames 0, 2, 4, 6): its folds are found again on the fitted frames at 88.2 kHz from cold, and
checked to be the same vibration (the fitted misfit within 1 % of the row's); from those settled folds the frames
between are predicted at 88.2 kHz (as the row) and at 176.4 kHz.
    python scripts/onemouth/step8_move_rejudge.py his|fakes [workers]"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SCR = ROOT / "out/onemouth"; OUT = ROOT / "analysis/onemouth"; RAW = SCR / "step8_game_raw"
FIT, TEST = [0, 2, 4, 6], [1, 3, 5]


def job(row):
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    import step8_move_test as T
    t0 = time.time()
    moves = () if row["grain"] == "none" else tuple(row["grain"].split("+"))
    if "cid" in row:
        anat = np.array(json.loads((RAW / f"his_{row['cid']}.json").read_text())["anat"])
        mk = lambda idx: MV.sound("his", anat, moves, idx=idx)
    else:
        anat = np.load(G.FAKE)["anat"]
        mk = lambda idx: T.sound_for(row["mode"], anat, moves, idx=idx)
    F, x = np.array(row["F"]), np.array(row["x"])
    fit = mk(FIT)
    out = dict({k: row[k] for k in ("cid", "mode", "grain", "starts") if k in row}, chi2_fit=row["chi2_fit"],
               chi2_test=row["chi2_test"])
    r = fit.flow(x, F, S.FS_SEARCH, keep=False)
    if r is None:
        out.update(ok=False, why="silent from cold"); return out
    c = fit.resid(r[0], x)[0]; c = float(c @ c)
    out["chi2_fit_again"] = c
    out["same"] = bool(abs(c / row["chi2_fit"] - 1) < 0.01)
    test = mk(TEST)
    st = MV.nearest_states(r[1], FIT, TEST)
    for nm, fs in (("search", S.FS_SEARCH), ("judge", S.FS_JUDGE)):
        q = test.flow(x, F, fs, keep=False, start=st)
        if q is None:
            out[f"test_{nm}"] = None; continue
        rr = test.resid(q[0], x)[0]; out[f"test_{nm}"] = float(rr @ rr)
    out.update(ok=True, seconds=round(time.time() - t0))
    return out


if __name__ == "__main__":
    import multiprocessing as mp
    what = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    src = SCR / ("step8_move_his.jsonl" if what == "his" else "step8_move_joint.jsonl")
    last = {}
    for r in map(json.loads, filter(str.strip, open(src))):       # a fit's latest row (a refit overrides)
        if r.get("starts", "game") == "game":
            last[(r.get("cid", r.get("mode")), r["grain"])] = r
    rows = [r for r in last.values() if r.get("ok")]
    jl = SCR / f"step8_move_rejudge_{what}.jsonl"
    done = {(r.get("cid", r.get("mode")), r["grain"], round(r["chi2_fit"], 3))
            for r in map(json.loads, filter(str.strip, open(jl)))} if jl.exists() else set()
    rows = [r for r in rows if (r.get("cid", r.get("mode")), r["grain"], round(r["chi2_fit"], 3)) not in done]
    with mp.get_context("spawn").Pool(w) as pool:
        for r in pool.imap_unordered(job, rows):
            with open(jl, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(json.dumps({k: (round(v, 2) if isinstance(v, float) else v) for k, v in r.items()}), flush=True)
    allr = [json.loads(l) for l in open(jl) if l.strip()]
    (OUT / f"step8_move_rejudge_{what}.json").write_text(json.dumps(allr, indent=1))
