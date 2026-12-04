"""Fix one sound's mouth shape under the revamp's test (ROADMAP "His mouth's missing spaces"): the sound's own 12
controls are searched (CMA-ES) for a better score, with a physical rule for the sound, and the result is kept only
if every sound ends no more than 50 % worse than at the start of the revamp and the total improves.

  ɹ: "an r narrows the mouth but never seals it": its narrowest gap in the mouth >= 0.03 cm2 (the model's r had
     its tongue tip sealing the mouth, 0.000 cm2 at section 36).

    python scripts/build/shape_fix.py ɹ [iterations] -> models/revamp_mouth.json (the mouth with the fix;
    OUT_MOUTH=<json> for a trial)
"""
import json
import os
import sys

LAB = sys.argv[1]; ITERS = int(sys.argv[2]) if len(sys.argv) > 2 else 25
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

import anatomy_search as A  # noqa: E402
import space_trial as T  # noqa: E402

RULES = {"ɹ": dict(min_gap=0.03)}
_W = {}


def setup():
    A.setup(); M = A._W["M"]
    idx = np.r_[np.arange(M.PO[LAB].start, M.PO[LAB].stop), np.arange(M.EX[LAB].start, M.EX[LAB].stop)]
    if os.environ.get("SC", "0") == "1":   # + the sound's 6 smooth shape bends along the tube (approved per-sound terms)
        idx = np.r_[idx, np.arange(M.SC[LAB].start, M.SC[LAB].stop)]
    _W.update(M=M, idx=idx, z0=A._W["z0"].copy(), ph0=A._W["ph0"], size0=A._W["size0"])


def zof(x):
    z = _W["z0"].copy(); M, idx = _W["M"], _W["idx"]
    z[idx] = M.LO[idx] + np.clip(x, 0, 1) * (M.HI[idx] - M.LO[idx]); return z


def gap(z):
    M = _W["M"]; a, L, frac, port = M.area_of(z, M.pose_full(z, LAB))
    return float(a[20:39].min())


def evaluate(x):
    if not _W:
        setup()
    z = zof(x); A._W["z0"] = z            # render this shape (everything else as the current mouth)
    S = A.scores(A.encode(z, _W["ph0"], _W["size0"]))
    A._W["z0"] = _W["z0"]
    return S, gap(z)


if __name__ == "__main__":
    import cma
    from multiprocessing import Pool
    setup(); M, idx = _W["M"], _W["idx"]
    x0 = np.clip((_W["z0"][idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1)
    S0, g0 = evaluate(x0); S_start = T.start_scores(); rule = RULES.get(LAB, {})
    print(f"{LAB}: narrowest gap {g0:.4f} cm2; total {sum(S0.values()):.2f}", flush=True)
    key = [k for k in S0 if k.startswith(LAB + "@")][0]

    def fit(S, g):
        cap = sum(max(0.0, S[k] - T.CAP * S_start[k] - A.eps(S_start[k], k)) for k in S)
        # Da Boss's test for the revamp: no sound more than 50 % worse than at the start, the total better (the sound
        # fixed may itself stay within its cap: an opened "r" first sounds like "l", until it has its r-colouring)
        w = 3.0 if os.environ.get("SERVED_SELF", "0") == "1" else 0.5
        return sum(S.values()) + w * S[key] + 3.0 * cap + 3.0 * A.guard(S, S_start) + 50.0 * max(0.0, rule.get("min_gap", 0) - g)

    es = cma.CMAEvolutionStrategy(x0, 0.15, {"bounds": [0, 1], "popsize": 12, "maxiter": ITERS, "verbose": -9, "seed": 3})
    best = None
    with Pool(4) as pool:
        while not es.stop():
            X = es.ask(); R = pool.map(evaluate, X); F = []
            for x, (S, g) in zip(X, R):
                if S is None:
                    F.append(1e3); continue
                F.append(fit(S, g))
                served = [key] if os.environ.get("SERVED_SELF", "0") == "1" else list(S)   # the sound itself must gain, or the total
                ok, gain, tot, why, per = T.judge_cap(S, S0, served, S_start)
                if ok and g >= rule.get("min_gap", 0) and (best is None or tot > best[2]):
                    best = (np.array(x), S, tot, g, per)
            es.tell(X, F)
            print(f"iter {es.countiter}: best allowed " + (f"{key} {best[1][key]:.2f}, total {sum(best[1].values()):.2f}, gap {best[3]:.3f}" if best else "none yet"), flush=True)
    if best is None:
        print("no allowed shape found"); sys.exit(0)
    x, S, tot, g, per = best; z = zof(x)
    print(f"kept: {key} {S0[key]:.2f} -> {S[key]:.2f}; total {sum(S0.values()):.2f} -> {sum(S.values()):.2f}; gap {g0:.4f} -> {g:.3f} cm2; "
          f"per-change rule {'also met' if per else 'not met (cap met)'}")
    print("per sound vs start of the revamp: " + " ".join(f"{k} {S[k] / S_start[k] * 100 - 100:+.0f}%" for k in S))
    out = json.load(open(A.ROOT / A.START)); out["z"] = z.tolist(); out.setdefault("fixes", []).append(
        dict(sound=LAB, rule=rule, gap=[g0, g], score=[S0[key], S[key]], total=[sum(S0.values()), sum(S.values())], per_change_rule=per))
    dest = os.environ.get("OUT_MOUTH", "models/revamp_mouth.json")   # trials write their own file (the baseline stays)
    json.dump(out, open(A.ROOT / dest, "w"), indent=1, ensure_ascii=False)
    print(f"wrote {dest}")
