"""A sound's own shape and a new space searched together, under the revamp's test (no sound more than 50 % worse
than at the start of the revamp; the total better). For "ɐ˞": its 12 controls + the space under his tongue (neck,
volume, the tongue-tip height at which it opens): a pocket only does something if the tip lifts to form it.

    START_FROM=models/revamp_mouth.json python scripts/build/joint_fix.py [iterations] -> models/revamp_mouth.json
"""
import json
import os
import sys

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = [sys.argv[0], "ɐ˞"]
import numpy as np  # noqa: E402

import shape_fix as F  # noqa: E402
import space_trial as T  # noqa: E402

AT = int(os.environ.get("AT", 37))
# pocket: neck (log 0.002-0.05 cm2), volume (log 0.1-0.8 cm3; above ~0.3 a hybrid, larger than a bun's), opening tip
PK = [("neck", 0.002, 0.05, True), ("volume", 0.1, 0.8, True), ("lo", 0.4, 0.85, False)]


def pocket(xp):
    v = {}
    for (n, lo, hi, lg), q in zip(PK, np.clip(xp, 0, 1)):
        v[n] = float(np.exp(np.log(lo) + q * (np.log(hi) - np.log(lo)))) if lg else lo + q * (hi - lo)
    return dict(at=AT, neck=v["neck"], neck_len=0.2, volume=v["volume"], open_by="tip", lo=v["lo"], hi=v["lo"] + 0.12)


def evaluate(x):
    if not F._W:
        F.setup()
    import vtl_mouth as VM
    VM.PHYS["pockets"] = [pocket(x[12:])]
    return F.evaluate(x[:12])


if __name__ == "__main__":
    import cma
    from multiprocessing import Pool
    F.setup(); M, idx = F._W["M"], F._W["idx"]
    x0 = np.r_[np.clip((F._W["z0"][idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1), [0.5, 0.5, 0.4]]
    import vtl_mouth as VM
    VM.PHYS["pockets"] = []; S0, g0 = F.evaluate(x0[:12]); S_start = T.start_scores()
    print(f"current total {sum(S0.values()):.2f}, ɐ˞ {S0['ɐ˞@0.38']:.2f}", flush=True)

    def fit(S):
        cap = sum(max(0.0, S[k] - T.CAP * S_start[k] - T.A.eps(S_start[k], k)) for k in S)
        return sum(S.values()) + 1.0 * S["ɐ˞@0.38"] + 3.0 * cap

    es = cma.CMAEvolutionStrategy(x0, 0.15, {"bounds": [0, 1], "popsize": 12, "maxiter": ITERS, "verbose": -9, "seed": 4})
    best = None
    with Pool(4) as pool:
        while not es.stop():
            X = es.ask(); R = pool.map(evaluate, X); Fs = []
            for x, (S, g) in zip(X, R):
                if S is None:
                    Fs.append(1e3); continue
                Fs.append(fit(S))
                ok, gain, tot, why, per = T.judge_cap(S, S0, ["ɐ˞@0.38"], S_start)
                if ok and (best is None or S["ɐ˞@0.38"] + 0.2 * sum(S.values()) < best[1]["ɐ˞@0.38"] + 0.2 * sum(best[1].values())):
                    best = (np.array(x), S, tot, per)
            es.tell(X, Fs)
            if es.countiter % 5 == 0:
                print(f"iter {es.countiter}: " + (f"best allowed ɐ˞ {best[1]['ɐ˞@0.38']:.2f}, total {sum(best[1].values()):.2f}, pocket {pocket(best[0][12:])}" if best else "none allowed yet"), flush=True)
    if best is None:
        print("no allowed combination: the space under his tongue is not added"); sys.exit(0)
    x, S, tot, per = best; z = F.zof(x[:12]); pk = pocket(x[12:])
    print(f"kept: ɐ˞ {S0['ɐ˞@0.38']:.2f} -> {S['ɐ˞@0.38']:.2f}; total {sum(S0.values()):.2f} -> {sum(S.values()):.2f}; pocket {pk}; per-change rule {'met' if per else 'not met'}")
    print("per sound vs start of the revamp: " + " ".join(f"{k} {S[k] / S_start[k] * 100 - 100:+.0f}%" for k in S))
    out = json.load(open(F.A.ROOT / F.A.START)); out["z"] = z.tolist(); out.setdefault("fixes", []).append(dict(sound="ɐ˞ + pocket", pocket=pk,
        score=[S0["ɐ˞@0.38"], S["ɐ˞@0.38"]], total=[sum(S0.values()), sum(S.values())], per_change_rule=per))
    json.dump(out, open(F.A.ROOT / "models/revamp_mouth.json", "w"), indent=1, ensure_ascii=False)
    sp = json.load(open(F.A.ROOT / "models/his_spaces.json")); sp["pockets"] = [pk]
    sp["_pockets"] = f"the space under his tongue (opens as the tip lifts), found with ɐ˞'s shape: ɐ˞ {S0['ɐ˞@0.38']:.2f} -> {S['ɐ˞@0.38']:.2f}"
    json.dump(sp, open(F.A.ROOT / "models/his_spaces.json", "w"), indent=1, ensure_ascii=False)
    print("wrote models/revamp_mouth.json and models/his_spaces.json")
