"""The speed-ups checked on the fake (docs/ONE_MOUTH_SPEED.md, build order 4-5): round 1's own searches played again
on the faster code, one mouth at a time on all four processors, and compared with round 1's records.

Variants (each its own process: the switches are read when step8_folds is imported):
  exact          the old arithmetic throughout (the compiled tube products and pitch off): round 1's own searches,
                 which must come back to the last bit
  nudge1         exact, with every tube kernel nudged in its last bit: how far a last-bit difference alone moves a
                 search (the chance spread the others are judged against)
  base           every speed-up that keeps the same computations (A, B, D, E, F, G): the search must end where round 1's
                 did, within the folds' own last-bit floor (step8_roundoff_floor.json) as it grows along a search
  guide          + the pitch guide (C): each frame's first run aimed at his pitch
  guide_broyden  + the slope reuse (Broyden updates between measured slopes)
The guide and the slope reuse are kept only if their searches end at the same misfit as base's or better, within the
chance spread (search sd 1.8, Step 8).

    python scripts/onemouth/step8_speed_fake.py <variant> [cid ...]   -> out/onemouth/step8_speed_fake_<variant>.jsonl
    python scripts/onemouth/step8_speed_fake.py summary                -> analysis/onemouth/step8_speed_fake.json
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
SCR = ROOT / "out/onemouth"
OUT = ROOT / "analysis/onemouth"
CIDS = [109, 51, 189, 179, 18, 243]       # round 1's best, a polished one, two near the line, one far above it
VARIANTS = dict(exact=dict(STEP8_PITCH_GUIDE="0", STEP8_BROYDEN="0", STEP8_FAST_KERNELS="0", STEP8_FAST_F0="0"),
                nudge1=dict(STEP8_PITCH_GUIDE="0", STEP8_BROYDEN="0", STEP8_FAST_KERNELS="0", STEP8_FAST_F0="0",
                            STEP8_KERNEL_NUDGE="1"),
                base=dict(STEP8_PITCH_GUIDE="0", STEP8_BROYDEN="0"),
                guide=dict(STEP8_PITCH_GUIDE="1", STEP8_BROYDEN="0"),
                guide_broyden=dict(STEP8_PITCH_GUIDE="1", STEP8_BROYDEN="1"))


def records():
    return {json.loads(l)["cid"]: json.loads(l) for l in open(SCR / "step8_game_fake_wave1.jsonl")}


def play(variant, cids):
    os.environ.update(VARIANTS[variant])
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
    import numpy as np
    import step8_folds as S
    import step8_game as G
    from step7_game_lf import SH, bound
    S.use_pool(4)
    rec = records()
    path = SCR / f"step8_speed_fake_{variant}.jsonl"
    done = {json.loads(l)["cid"] for l in open(path)} if path.exists() else set()
    model, th = G._model("fake")
    for cid in cids:
        if cid in done:
            continue
        anat = rec[cid]["anat"]
        t0 = time.time()
        t = th.copy()
        for k, v in zip(SH, anat):
            t.shared[k] = float(v)
        snd = S.Sound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST))
        x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]          # as step8_game.candidate
        starts = [G.start_folds(anat)]
        if abs(starts[0][0] - S.F_LEDGER[0]) > 0.05:
            starts.append(S.F_LEDGER.copy())
        r = S.search(snd, x0, starts=starts, polish_bound=float(bound(len(snd.y))))
        r.pop("states", None)
        J = r.get("judge") or {}
        out = dict(cid=cid, variant=variant, chi2=J.get("chi2") if r.get("ok") and J.get("ok") else None,
                   chi2_search=r.get("chi2_search"), seconds=round(time.time() - t0), flow_evals=r.get("flow_evals"),
                   runs=r.get("runs"), runs_per_frame=(r["runs"] / (7 * r["flow_evals"]) if r.get("flow_evals") else None),
                   polished=r.get("polished"), F=r.get("F"), x=r.get("x"),
                   round1=dict(chi2=rec[cid]["chi2"], chi2_search=rec[cid]["search"]["chi2_search"],
                               seconds=rec[cid]["seconds"], flow_evals=rec[cid]["search"].get("flow_evals"),
                               runs=rec[cid]["search"].get("runs")))
        with open(path, "a") as fh:
            fh.write(json.dumps(out, default=float) + "\n")
        print(time.strftime("%H:%M"), variant, cid, "judge", out["chi2"], "(round 1:", rec[cid]["chi2"], ") seconds",
              out["seconds"], "(round 1:", rec[cid]["seconds"], ") runs/frame", out["runs_per_frame"], flush=True)
    S.POOL.close()


def summary():
    import numpy as np
    out = {}
    for v in VARIANTS:
        p = SCR / f"step8_speed_fake_{v}.jsonl"
        if not p.exists():
            continue
        rows = [json.loads(l) for l in open(p)]
        d = [r["chi2"] - r["round1"]["chi2"] for r in rows if r["chi2"] is not None and r["round1"]["chi2"] is not None]
        out[v] = dict(mouths=len(rows), judge_minus_round1=[round(x, 2) for x in d],
                      mean_change=float(np.mean(d)) if d else None, worst=float(max(d)) if d else None,
                      seconds=sum(r["seconds"] for r in rows), round1_seconds=sum(r["round1"]["seconds"] for r in rows),
                      runs_per_frame=float(np.mean([r["runs_per_frame"] for r in rows if r["runs_per_frame"]])),
                      round1_runs_per_frame=float(np.mean([r["round1"]["runs"] / (7 * r["round1"]["flow_evals"])
                                                           for r in rows if r["round1"].get("runs")])),
                      rows=rows)
    (OUT / "step8_speed_fake.json").write_text(json.dumps(out, indent=1, default=float))
    for v, s in out.items():
        print(v, {k: s[k] for k in s if k != "rows"})


if __name__ == "__main__":
    if sys.argv[1] == "summary":
        summary()
    else:
        play(sys.argv[1], [int(c) for c in sys.argv[2:]] or CIDS)
