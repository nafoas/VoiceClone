"""WORKPLAN Step 8.2, round 1 after its first wave (Da Boss 12-22):
  rejudge  - candidates the 176.4 kHz judge could not score (their folds silent there from the search's states) but
             whose search came within twice the bound: judged from cold, polished at 176.4 kHz if near the line;
  refine   - the best candidates (survivors and near misses) moved downhill in their anatomy, folds and shape together
             (step8_game.refine): the new candidates near the survivors;
  unsteady - the best survivor's unsteadiness fitted (step8_irregular.fit_unsteadiness); on the fake, against a
             known unsteadiness rendered from the fake's own true mouth (the test), on his clip against his.

    python scripts/onemouth/step8_round1.py rejudge|refine|unsteady fake|his [workers]
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
M_REFINE = int(os.environ.get("ROUND1_REFINE", 12))
FAKE_UNSTEADY = (0.3, 500, -30.0)     # the fake's own unsteadiness for the test (push, its range, breath dB)


def rows(mode):
    return [json.loads(l) for l in open(SCR / f"step8_game_{mode}_wave1.jsonl") if l.strip()]


def _snd(mode, anat):
    import step8_folds as S
    import step8_game as G
    from step7_game_lf import SH
    model, th = G._model(mode)
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    return S.Sound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST))


def rejudge_job(r):
    import step8_folds as S
    s = r["search"]
    snd = _snd(r["mode"], r["anat"])
    F, x = np.array(s["F"]), np.array(s["x"])
    J = snd.judge(F, x)                          # from cold
    out = dict(cid=r["cid"], cold=J.get("chi2"))
    if J.get("ok") and J["chi2"] > r["bound"] and J["chi2"] <= 2 * r["bound"]:
        rr = snd.flow(x, F, S.FS_JUDGE, keep=False)
        res, g = snd.resid(rr[0], x)
        cj = dict(ok=True, F=F, x=x, chi2=float(res @ res), gain=g, L=rr[0], states=rr[1], res=res)
        cj = S.full_lm(snd, cj, 4, fs=S.FS_JUDGE)
        Jp = snd.judge(cj["F"], cj["x"], start=cj["states"])
        out.update(polished=Jp.get("chi2"), F=cj["F"].tolist(), x=cj["x"].tolist())
        if Jp.get("ok") and Jp["chi2"] < J["chi2"]:
            J = Jp
    out["chi2"] = J.get("chi2") if J.get("ok") else None
    out["survives"] = bool(out["chi2"] is not None and out["chi2"] <= r["bound"])
    return out


def pool_map(fn, tasks, workers):
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        return list(pool.imap_unordered(fn, tasks))


def rejudge(mode, workers):
    R = rows(mode)
    todo = [dict(r, mode=mode) for r in R if r["chi2"] is None and r["search"].get("ok")
            and r["search"].get("chi2_search", np.inf) <= 2 * r["bound"]]
    print(f"{len(todo)} to rejudge of {sum(r['chi2'] is None for r in R)} unscored", flush=True)
    res = pool_map(rejudge_job, todo, workers) if todo else []
    (OUT / f"step8_round1_{mode}_rejudge.json").write_text(json.dumps(res, indent=1))
    print(res, flush=True)


def scored(mode):
    """The wave's candidates with their final scores (the rejudged where that was needed)."""
    R = rows(mode)
    f = OUT / f"step8_round1_{mode}_rejudge.json"
    if f.exists():
        rj = {r["cid"]: r for r in json.loads(f.read_text())}
        for r in R:
            if r["cid"] in rj:
                r["chi2"] = rj[r["cid"]]["chi2"]; r["survives"] = rj[r["cid"]]["survives"]
                if "F" in rj[r["cid"]]:
                    r["search"]["F"], r["search"]["x"] = rj[r["cid"]]["F"], rj[r["cid"]]["x"]
    return R


def refine(mode, workers):
    import step8_game as G
    R = [r for r in scored(mode) if r["search"].get("ok")]
    key = lambda r: r["chi2"] if r["chi2"] is not None else r["search"]["chi2_search"] * 1.5
    best = sorted(R, key=key)[:M_REFINE]
    import pickle

    def states(cid):
        f = SCR / "step8_game_raw" / f"{mode}_{cid}_states.pkl"
        return pickle.loads(f.read_bytes()) if f.exists() else None
    tasks = [(mode, r["cid"], np.array(r["anat"]), np.array(r["search"]["F"]), np.array(r["search"]["x"]), 8,
              states(r["cid"])) for r in best]
    print("refining", [(r["cid"], round(r["tube_cm"], 1), round(key(r), 1)) for r in best], flush=True)
    t0 = time.time()
    jl = SCR / f"step8_round1_{mode}_refine.jsonl"          # resumable: one line per refined candidate
    done = {r["cid"] for r in map(json.loads, filter(str.strip, open(jl))) if r.get("ok")} if jl.exists() else set()
    tasks = [t for t in tasks if t[1] not in done]
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(G.refine, tasks):
            with open(jl, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(f"{time.time() - t0:.0f}s cand {r['cid']}: tube {r.get('tube_cm', 0):.2f} cm, chi2 {r.get('chi2')}, "
                  f"survives {r.get('survives')}, hist {[round(v, 1) for v in r.get('hist', [])]}", flush=True)
    res = {}
    for l in open(jl):
        if l.strip():
            r = json.loads(l)
            if r.get("ok") or r["cid"] not in res:
                res[r["cid"]] = r                      # a later successful try replaces a failed one
    res = list(res.values())
    (OUT / f"step8_round1_{mode}_refine.json").write_text(json.dumps(res, indent=1))


def unsteady(mode, workers):
    """The best survivor's unsteadiness, on the grid, one grid point per worker."""
    import step8_irregular as I
    ref = OUT / f"step8_round1_{mode}_refine.json"
    cands = [r for r in json.loads(ref.read_text()) if r.get("survives")] if ref.exists() else []
    if not cands:
        cands = [dict(anat=r["anat"], F=r["search"]["F"], x=r["search"]["x"], chi2=r["chi2"], cid=r["cid"])
                 for r in scored(mode) if r["survives"]]
    best = min(cands, key=lambda r: r["chi2"])
    if mode == "fake":
        z = np.load(SCR / "step8_game_fake.npz")
        tv = I.Survivor("fake", z["anat"], z["F_true"], z["x_true"])
        t, fc, a = FAKE_UNSTEADY
        target = np.nanmean(tv.stats((t, fc, 0), a, [11, 12, 13, 14]), 0)
    else:
        target = I.stats_vec(I.his_u())
    tasks = [(mode, best, g, target.tolist()) for g in I.U_GRID]
    res = pool_map(_unsteady_job, tasks, workers)
    res.sort(key=lambda r: r["misfit"])
    out = dict(candidate=best["cid"], target=target.tolist(), stats=I.U_STATS, grid=res,
               truth=list(FAKE_UNSTEADY) if mode == "fake" else None)
    (OUT / f"step8_round1_{mode}_unsteady.json").write_text(json.dumps(out, indent=1))
    for r in res[:6]:
        print(r["push"], r["fc"], r["breath_db"], round(r["misfit"], 1), np.round(r["mean"], 2).tolist(), flush=True)


_SV = {}


def _unsteady_job(task):
    import step8_irregular as I
    mode, best, (t, fc, a), target = task
    key = best["cid"]
    if key not in _SV:
        _SV[key] = I.Survivor(mode, best["anat"], best["F"], best["x"])
    Sm = _SV[key].stats(None if t == 0 else (t, fc, 0), a, [1, 2, 3, 4])
    c, m, sd, z = I.unsteadiness_misfit(Sm, target)
    return dict(push=t, fc=fc, breath_db=a, misfit=c, mean=m.tolist(), sd=sd.tolist(), z=z.tolist())


if __name__ == "__main__":
    what, mode = sys.argv[1], sys.argv[2]
    w = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    dict(rejudge=rejudge, refine=refine, unsteady=unsteady)[what](mode, w)
