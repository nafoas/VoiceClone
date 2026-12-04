"""Hummy Bnuy H5b fixes (Da Boss 2026-12-04: "begin with all of the fixes"): one sound's own mouth controls searched
(CMA-ES) in the real engine render, scored by scorecard 2 per sound + the Consonant Hardness Scale for the hummy
consonants (n, m, r), under Da Boss's rules. Nothing is done to the sound: only that sound's mouth changes.

Score per sound: scorecard 2 (loudness pattern, his resonances, tone clarity, top octave; each / checkpoint 8's mean)
+ for n, m, r: the Consonant Hardness Scale version 2 (hardness.Hardness.ear: how differently from his the recogniser
hears it + W_EAR x dB brighter than his in the band an "l" carries; / checkpoint 8's mean; models/hardness2.json,
checked against Da Boss's verdicts). Kept only if: every sound within 1.5 x its score in the baseline of 2026-12-04
(+ noise), the served sounds and the total improve, the recogniser hears no sound worse than its allowance (vs the
baseline), no n, m or r gets more "L" (brighter in that band than in the baseline by more than its tolerance; Da
Boss's OK 2026-12-04), and no consonant's hum-through moves more than 1.5 dB further from his than in the baseline
(he hums straight through n, m and r). Reports Da Boss's per-change rule too.

    LAB=ũ SERVED=ũ,m,n@0.73 NAME=fixA python scripts/build/hum_fix.py [iterations]
      START_FROM=<mouth json> (default: the baseline) X0=<mouth json to start the sound's controls from>
      GROUPS=PO,EX,SC (the sound's 9 controls, its 3 anatomical controls, its 6 shape bends)
    -> models/trial_<NAME>_mouth.json (the whole mouth with the fix) + out/vtlmouth/<NAME>.json (the log)
"""
import json
import os
import sys

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 20
LAB = os.environ.get("LAB", "ũ")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

import anatomy_search as A  # noqa: E402
import space_trial as T  # noqa: E402

sys.path.insert(0, str(A.ROOT / "scripts/listen"))
from hardness import Hardness, labelled  # noqa: E402

CARD = json.load(open(A.ROOT / "models/hardness2.json"))   # scripts/build/hardness_calibrate.py

HARD = ("n@", "m@", "ɹ@")
_W = {}


def setup():
    A.setup(); M = A._W["M"]
    groups = os.environ.get("GROUPS", "PO,EX,SC").split(",")
    idx = np.r_[tuple(np.arange(getattr(M, g)[LAB].start, getattr(M, g)[LAB].stop) for g in groups)]
    H = Hardness(A._W["X"], A._W["sr"], labelled())
    _W.update(M=M, idx=idx, z0=A._W["z0"].copy(), H=H, lam=CARD["lam"])


def score(y):
    """Scorecard 2 per sound + hardness (v2) for the hummy consonants; .pron (recogniser), .terms, .hum (hum-through),
    .bright (dB brighter than his in the band an "l" carries)."""
    S = A.score_audio(y); H, lam = _W["H"], _W["lam"]; D = H.distance(H.measure(y)); br = H.bright(y)
    js = {k: S.pron[k] * A._W["lam"]["pron"] for k in S.pron}; e = H.ear(js, br)
    out = A.Scores(S); out.pron, out.terms, out.hum, out.bright = S.pron, S.terms, {}, {}
    for k in S:
        if k.startswith(HARD) and k in e:
            out.terms[k] = dict(out.terms[k], hard=e[k] / lam)
            out[k] = S[k] + e[k] / lam; out.hum[k] = D[k]["hum"]; out.bright[k] = br[k]
    return out


def zof(x):
    z = _W["z0"].copy(); M, idx = _W["M"], _W["idx"]
    z[idx] = M.LO[idx] + np.clip(x, 0, 1) * (M.HI[idx] - M.LO[idx]); return z


def evaluate(x):
    if not _W:
        setup()
    z = zof(x); A._W["z0"] = z
    try:
        y = A.render(A.encode(z, A._W["ph0"], A._W["size0"]))
    except Exception:
        y = None
    A._W["z0"] = _W["z0"]
    if y is None or not np.isfinite(y).all() or np.abs(y).max() > 50:
        return None
    return score(y)


def hum_guard(S, S0):
    return sum(max(0.0, S.hum[k] - S0.hum[k] - 1.5) for k in S.hum)


def l_guard(S, S0):
    """No more "L": dB by which any n, m or r is brighter than in the baseline beyond its tolerance (0 = passes)."""
    return sum(max(0.0, S.bright[k] - S0.bright[k] - CARD["bright_tol"].get(k, 0.3)) for k in S.bright)


def allowed(S, S0, served, SB):
    """Da Boss's rules (T.judge_cap) + hum-through + no more L: (ok, gain, total gain, why, per-change rule)."""
    ok, gain, tot, why, per = T.judge_cap(S, S0, served, SB)
    if hum_guard(S, SB) > 0:
        ok = False; why = why + ["a consonant's hum-through moves away from his"]
    if l_guard(S, SB) > 0:
        ok = False; why = why + ["more L: " + ", ".join(f"{k} +{S.bright[k] - SB.bright[k]:.1f} dB" for k in S.bright
                                                       if S.bright[k] - SB.bright[k] > CARD["bright_tol"].get(k, 0.3))]
    return ok, gain, tot, why, per


BASE = "models/baseline_2026-12-04/revamp_mouth.json"


def base_scores():
    """The baseline's scores (scorecard 2 + hardness, with the recogniser's verdicts and hum-through): the start every
    fix is held to (Da Boss's 1.5 x cap, the recogniser's allowance, hum-through), cached in out/vtlmouth."""
    path = A.ROOT / "out/vtlmouth/hum_fix_base_v2.json"
    if not path.exists():
        if os.environ.get("COART", "0") == "1" or os.environ.get("GEST", "0") == "1":
            raise RuntimeError("the baseline's scores are made without COART/GEST: run once without them first")
        if not _W:
            setup()
        b = json.load(open(A.ROOT / BASE)); z = np.array(b["z"], float); keep = A._W["z0"]; A._W["z0"] = z
        S = score(A.render(A.encode(z, dict(b["phys"]), float(b.get("size", A._W["size0"])))))
        A._W["z0"] = keep
        json.dump(dict(scores=dict(S), pron=S.pron, hum=S.hum, bright=S.bright), open(path, "w"), indent=1, ensure_ascii=False)
    c = json.load(open(path)); S = A.Scores(c["scores"]); S.pron, S.hum, S.bright = c["pron"], c["hum"], c["bright"]; return S


if __name__ == "__main__":
    import cma
    from multiprocessing import Pool
    setup(); M, idx = _W["M"], _W["idx"]
    name = os.environ.get("NAME", f"fix_{LAB}")
    served_p = os.environ.get("SERVED", LAB).split(",")
    x_start = np.clip((_W["z0"][idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1)
    S0 = evaluate(x_start); names = list(S0); SB = base_scores()
    served = [k for k in names if any(k == p or k.startswith(p + "@") for p in served_p)]
    x0 = x_start
    if os.environ.get("X0"):
        zx = np.array(json.load(open(A.ROOT / os.environ["X0"]))["z"]); x0 = np.clip((zx[idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1)
    print(f"{name}: {LAB}'s controls ({len(idx)}), served {served}; start total {sum(S0.values()):.2f}", flush=True)
    print("   start: " + " ".join(f"{k} {v:.2f}" for k, v in S0.items()), flush=True)

    def fit(S):
        cap = sum(max(0.0, S[k] - T.CAP * SB[k] - A.eps(SB[k], k)) for k in S)
        return (sum(S.values()) + sum(S[k] for k in served) + 3.0 * cap + 10.0 * A.guard(S, SB) + 3.0 * hum_guard(S, SB)
                + 3.0 * l_guard(S, SB))

    es = cma.CMAEvolutionStrategy(x0, float(os.environ.get("SIGMA", "0.12")), {"bounds": [0, 1], "popsize": 12, "maxiter": ITERS, "verbose": -9, "seed": 7})
    best, log = None, []
    with Pool(4) as pool:
        while not es.stop():
            X = es.ask(); R = pool.map(evaluate, X); F = []
            for x, S in zip(X, R):
                if S is None:
                    F.append(1e3); continue
                F.append(fit(S))
                ok, gain, tot, why, per = allowed(S, S0, served, SB)
                if ok and (best is None or tot > best[2]):
                    best = (np.array(x), S, tot, per)
            es.tell(X, F); log.append(float(min(F)))
            print(f"iter {es.countiter}: best fit {min(F):.2f}; best allowed " + (f"total {sum(best[1].values()):.2f} (served gain "
                  f"{sum(S0[k] - best[1][k] for k in served):+.2f})" if best else "none yet"), flush=True)
    rec = dict(name=name, sound=LAB, served=served, start=dict(S0), lam_hardness=_W["lam"], fit_log=log)
    if best is None:
        print("no allowed shape found"); json.dump(rec, open(A.ROOT / f"out/vtlmouth/{name}.json", "w"), indent=1, ensure_ascii=False)
        sys.exit(0)
    x, S, tot, per = best; z = zof(x)
    print(f"kept: total {sum(S0.values()):.2f} -> {sum(S.values()):.2f}; per-change rule {'met' if per else 'not met (cap met)'}")
    print("   per sound (+ = better): " + " ".join(f"{k} {S0[k] - S[k]:+.2f}" for k in S))
    out = json.load(open(A.ROOT / A.START)); out["z"] = z.tolist()
    out.setdefault("fixes", []).append(dict(sound=LAB, why="Hummy Bnuy H5b (consonant hardness)", name=name, served=served,
                                            total=[sum(S0.values()), sum(S.values())], per_change_rule=per))
    json.dump(out, open(A.ROOT / f"models/trial_{name}_mouth.json", "w"), indent=1, ensure_ascii=False)
    rec.update(kept=dict(S), pron=S.pron, terms=S.terms, hum=S.hum, bright=S.bright, per_change_rule=per)
    json.dump(rec, open(A.ROOT / f"out/vtlmouth/{name}.json", "w"), indent=1, ensure_ascii=False, default=float)
    print(f"wrote models/trial_{name}_mouth.json")
