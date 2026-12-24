"""The climb's round 1, step 1 (WORKPLAN Step 8, Da Boss 12-24): the still fits already played on his clip, judged
again with each frame's loudness kept (step8_folds.LOUD), one judge-rate run each from their saved vibrations, and
ranked. The leader is the best.

Also the loudness measure's own check (the climb's build order, 1): the five mouths step8_loudness.py read both ways
must come out at its "absolute" misfits, within the folds' last-bit floor (step8_roundoff_floor.json).

    python scripts/onemouth/step8_rejudge_loud.py   -> analysis/onemouth/step8_rejudge_loud.json
"""
import json
import os
import pickle
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
SCR = ROOT / "out/onemouth"
OUT = ROOT / "analysis/onemouth"


def main():
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
    import numpy as np
    import step8_folds as S
    import step8_game as G
    from step7_game_lf import SH, bound
    assert S.LOUD, "the loudness measure must be on (STEP8_LOUD=1)"
    S.use_pool(4)
    rows = [json.loads(l) for l in open(SCR / "step8_game_his_wave1.jsonl") if l.strip()]
    model, th = G._model("his")
    out = []
    t0 = time.time()
    for r in rows:
        cid = r["cid"]
        raw = json.loads((SCR / f"step8_game_raw/his_{cid}.json").read_text())
        s = raw["search"]
        stf = SCR / f"step8_game_raw/his_{cid}_states.pkl"
        if not s.get("ok") or not stf.exists():
            out.append(dict(cid=cid, chi2=None, why="no search result"))
            continue
        t = th.copy()
        for k, v in zip(SH, raw["anat"]):
            t.shared[k] = float(v)
        snd = S.Sound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST))
        J = snd.judge(np.array(s["F"]), np.array(s["x"]), start=pickle.loads(stf.read_bytes()))
        n = len(snd.y)
        out.append(dict(cid=cid, chi2=J.get("chi2") if J.get("ok") else None, chi2_plain=J.get("chi2_plain"),
                        beyond_3_pct=J.get("beyond_3_pct"), bound=float(bound(n)), round1_chi2=r.get("chi2"),
                        tube_cm=r.get("tube_cm"), anat=raw["anat"], F=s["F"], x=s["x"]))
        print(f"{time.time() - t0:.0f}s mouth {cid}: loud {out[-1]['chi2']} (re H1: {r.get('chi2')})", flush=True)
    ranked = sorted([o for o in out if o.get("chi2") is not None], key=lambda o: o["chi2"])
    check = {}
    lj = OUT / "step8_loudness.json"
    if lj.exists():
        by = {o["cid"]: o for o in out}
        for p in json.loads(lj.read_text()):
            if p.get("kind", "").startswith("round 1 still fit") and p["cid"] in by:
                check[str(p["cid"])] = dict(step8_loudness=p["absolute"]["chi2"], now=by[p["cid"]]["chi2"],
                                            diff=(by[p["cid"]]["chi2"] - p["absolute"]["chi2"])
                                            if by[p["cid"]]["chi2"] is not None else None)
    res = dict(what="his clip's round-1 still fits judged again with each frame's loudness kept (176.4 kHz, "
                    "one run each from the saved vibrations)",
               ranking=[dict(rank=i + 1, cid=o["cid"], chi2=o["chi2"], round1_chi2=o["round1_chi2"],
                             tube_cm=o["tube_cm"]) for i, o in enumerate(ranked)],
               leader=ranked[0]["cid"] if ranked else None, check_against_step8_loudness=check, rows=out,
               seconds=round(time.time() - t0))
    (OUT / "step8_rejudge_loud.json").write_text(json.dumps(res, indent=1, default=float))
    print("leader", res["leader"], "check", check, flush=True)
    S.POOL.close()


if __name__ == "__main__":
    main()
