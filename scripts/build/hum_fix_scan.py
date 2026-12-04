"""Hummy Bnuy H5b fix (c): his nose's own settings tried at a few values on a mouth (default: the current trial),
judged as hum_fix.py judges (scorecard 2 + the Consonant Hardness Scale, Da Boss's cap and per-change rule, the
recogniser check, hum-through). Only his nose changes; nothing is done to the sound.

    START_FROM=models/trial_fixA_mouth.json SCAN='nose_loss=3.0;nose_loss=4.0;nostril=1.2' SERVED=n,m NAME=fixC \
        python scripts/build/hum_fix_scan.py
    (each setting: name=value[,name=value]; names from the search's settings: nose_loss, nostril, loss_q, nose_mass, ...)
"""
import json
import os
import sys

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

import anatomy_search as A  # noqa: E402
import hum_fix as F  # noqa: E402
import space_trial as T  # noqa: E402


def run(setting):
    if not F._W:
        F.setup()
    ph = dict(A._W["ph0"]); ph.update(setting)
    y = A.render(A.encode(A._W["z0"], ph, A._W["size0"]))
    if not np.isfinite(y).all() or np.abs(y).max() > 50:
        return None
    return F.score(y)


if __name__ == "__main__":
    from multiprocessing import Pool
    scan = [dict((kv.split("=")[0], float(kv.split("=")[1])) for kv in s.split(",")) for s in os.environ["SCAN"].split(";")]
    F.setup(); name = os.environ.get("NAME", "fixC")
    with Pool(4) as pool:
        R = pool.map(run, [dict()] + scan)
    S0 = R[0]; SB = F.base_scores(); served = [k for k in S0 if any(k == p or k.startswith(p + "@") for p in os.environ.get("SERVED", "n,m").split(","))]
    print(f"{name}: on {A.START}; served {served}; current total {sum(S0.values()):.2f}")
    res = []
    for st, S in zip(scan, R[1:]):
        if S is None:
            print(f"   {st}: unstable"); continue
        ok, gain, tot, why, per = T.judge_cap(S, S0, served, SB)
        hg = F.hum_guard(S, SB)
        if hg > 0:
            ok = False; why = why + ["a consonant's hum-through moves away from his"]
        print(f"   {st}: {'ALLOWED' if ok else 'refused'}  served gain {gain:+.2f}, total {tot:+.2f}, per-change rule "
              f"{'met' if per else 'not met'}" + ("" if ok else "  <- " + "; ".join(why[:3])))
        print("      per sound (+ = better): " + " ".join(f"{k} {S0[k] - S[k]:+.2f}" for k in S))
        res.append(dict(setting=st, allowed=ok, gain=gain, total_gain=tot, per_change_rule=per, why=why, scores=dict(S)))
    allowed = [r for r in res if r["allowed"]]
    best = max(allowed, key=lambda r: r["total_gain"]) if allowed else None
    print("best allowed:", best["setting"] if best else "none")
    json.dump(dict(start=A.START, S0=dict(S0), trials=res, best=best), open(A.ROOT / f"out/vtlmouth/{name}.json", "w"),
              indent=1, ensure_ascii=False, default=float)
    if best and os.environ.get("WRITE", "1") == "1":
        out = json.load(open(A.ROOT / A.START)); out["phys"].update(best["setting"])
        out.setdefault("fixes", []).append(dict(sound="nose", why="Hummy Bnuy H5b fix (c)", setting=best["setting"],
                                                total=[sum(S0.values()), sum(best["scores"].values())], per_change_rule=best["per_change_rule"]))
        json.dump(out, open(A.ROOT / f"models/trial_{name}_mouth.json", "w"), indent=1, ensure_ascii=False)
        print(f"wrote models/trial_{name}_mouth.json")
