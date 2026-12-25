"""The climb (WORKPLAN Step 8, Da Boss 12-24), round 1: the ũ, best first, one mouth at a time.

Round 1, best first (the workplan's "Round 1, best first"):
  1. the still fits already played, judged again with each frame's loudness kept, and ranked
     (step8_rejudge_loud.py -> analysis/onemouth/step8_rejudge_loud.json);
  2. the best of them, the leader, played with the four movements (push, lips, tongue, soft palate):
     (a) the whole search from the game's starts, (b) a fit from its still result; the better at 176.4 kHz counts;
  3. if it is within the bound, its own checks (refine, unsteadiness, levels recheck) decide whether it passes;
     the climb stops there for them (they are run by their own step);
  4. if not, the next in the ranking; one mouth at a time, all four processors on it (Da Boss 12-24).
Each mouth's result is one line of out/onemouth/step8_climb_<mode>.jsonl, written as soon as it is done (a restart
loses at most the mouth being played), its settled folds beside it in step8_climb_raw/.

    python scripts/onemouth/step8_climb.py round1 his [max_mouths]   (play the next mouths of the ranking)
    python scripts/onemouth/step8_climb.py loop his                  (play, refine, check, one mouth at a time, to a pass)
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
RAW = SCR / "step8_climb_raw"
MOVES4 = ("push", "lips", "tongue", "velum")      # Da Boss 12-24, "Replay with all four"
ITERS_MOVE = int(os.environ.get("GAME8_ITERS", 24))


def log(msg):
    with open(SCR / "step8_climb.log", "a") as fh:
        fh.write(time.strftime("%m-%d %H:%M ") + msg + "\n")
    print(msg, flush=True)


def play_moving(mode, cid, anat, still, st_still):
    """One mouth's ũ with the four movements (step8_game.candidate_move's play, under the loudness measure and the
    climb's own record): (a) the whole search from the game's starts, (b) a fit from the still result."""
    import numpy as np
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    from step7_game_lf import SH, TUBE_CM, bound
    t0 = time.time()
    model, th = G._model(mode)
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    snd = MV.MovingSound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST), moves=MOVES4)
    n = int(len(snd.y)); bnd = float(bound(n))
    tries = {}
    x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"], np.zeros(snd.nm)]
    starts = [G.start_folds(anat)]
    if abs(starts[0][0] - S.F_LEDGER[0]) > 0.05:
        starts.append(S.F_LEDGER.copy())
    try:                                            # (a)
        ra = S.search(snd, x0, starts=starts, iters=ITERS_MOVE, polish_bound=bnd)
        if ra.get("ok") and (ra.get("judge") or {}).get("ok"):
            tries["search"] = dict(F=ra["F"], x=ra["x"], chi2_search=ra["chi2_search"], chi2=ra["judge"]["chi2"],
                                   judge=ra["judge"], polished=ra.get("polished"), states=ra["states"])
        else:
            tries["search"] = dict(failed=True, error=ra.get("error"))
    except Exception as e:
        tries["search"] = dict(failed=True, error=repr(e))
    log(f"   mouth {cid} (a) the whole search: {tries['search'].get('chi2')} ({time.time() - t0:.0f} s)")
    if still is not None and still.get("ok"):       # (b)
        try:
            cur = MV.fit(snd, np.array(still["F"]), np.r_[still["x"], np.zeros(snd.nm)], states=st_still,
                         iters=ITERS_MOVE)
            if cur.get("ok"):
                J, cur, pol = G.judge_polish(snd, cur, bnd)
                if J.get("ok"):
                    tries["from_still"] = dict(F=[float(v) for v in cur["F"]], x=[float(v) for v in cur["x"]],
                                               chi2_search=cur["chi2"], chi2=J["chi2"],
                                               judge={k: v for k, v in J.items() if k != "L"}, polished=pol,
                                               states=cur["states"], kick=cur.get("kick"))
                else:
                    tries["from_still"] = dict(failed=True, error="judge silent")
            else:
                tries["from_still"] = dict(failed=True, error="silent", kick=cur.get("kick"))
        except Exception as e:
            tries["from_still"] = dict(failed=True, error=repr(e))
        log(f"   mouth {cid} (b) from its still fit: {tries['from_still'].get('chi2')} ({time.time() - t0:.0f} s)")
    good = {k: v for k, v in tries.items() if not v.get("failed")}
    which = min(good, key=lambda k: good[k]["chi2"]) if good else None
    RAW.mkdir(exist_ok=True)
    if which:
        (RAW / f"{mode}_r1_{cid}_states.pkl").write_bytes(pickle.dumps(good[which]["states"]))
    slim = {k: {q: w for q, w in v.items() if q != "states"} for k, v in tries.items()}
    (RAW / f"{mode}_r1_{cid}.json").write_text(json.dumps(dict(anat=[float(v) for v in anat], tries=slim,
                                                               which=which), default=float))
    chi2 = good[which]["chi2"] if which else None
    return dict(cid=cid, anat=[float(v) for v in anat], tube_cm=float(TUBE_CM * np.exp(anat[0])), n=n, bound=bnd,
                chi2=chi2, within_bound=bool(chi2 is not None and chi2 <= bnd), which=which,
                chi2_tries={k: v.get("chi2") for k, v in tries.items()},
                F=good[which]["F"] if which else None, x=good[which]["x"] if which else None,
                move=good[which]["x"][9:] if which else None, seconds=round(time.time() - t0))


def round1(mode, max_mouths=None):
    import numpy as np
    import step8_folds as S
    assert S.LOUD, "the climb is played with each frame's loudness kept (STEP8_LOUD=1)"
    rank = json.loads((OUT / "step8_rejudge_loud.json").read_text())
    S.use_pool(4)
    jl = SCR / f"step8_climb_{mode}.jsonl"
    done = {json.loads(l)["cid"]: json.loads(l) for l in open(jl) if l.strip()} if jl.exists() else {}
    played = 0
    for row in rank["ranking"]:
        cid = row["cid"]
        if cid in done:
            continue
        if max_mouths is not None and played >= max_mouths:
            break
        raw = json.loads((SCR / f"step8_game_raw/{mode}_{cid}.json").read_text())
        stf = SCR / f"step8_game_raw/{mode}_{cid}_states.pkl"
        st = pickle.loads(stf.read_bytes()) if stf.exists() else None
        log(f"round 1, rank {row['rank']}: mouth {cid} (tube {row['tube_cm']:.2f} cm; still, loud {row['chi2']:.1f})")
        out = play_moving(mode, cid, np.array(raw["anat"]), raw["search"], st)
        out.update(rank=row["rank"], still_loud=row["chi2"])
        with open(jl, "a") as fh:
            fh.write(json.dumps(out, default=float) + "\n")
        played += 1
        log(f"mouth {cid}: {out['chi2']} against the bound {out['bound']:.1f} ({out['which']}); {out['seconds']} s")
    S.POOL.close()


def verdict(mode, cid):
    """A played mouth's round-1 verdict, once its own checks are done: it passes when its refined ũ, with its
    unsteadiness fitted, is within the bound with each bar raised to its own spread (step8_leader_checks)."""
    rf = OUT / f"step8_climb_{mode}_refine_{cid}.json"
    ck = OUT / f"step8_climb_{mode}_checks_{cid}.json"
    if not (rf.exists() and ck.exists()):
        return None
    r, c = json.loads(rf.read_text()), json.loads(ck.read_text())
    return dict(cid=cid, refined=r.get("chi2"), bound=c["bound"], checked=c["chi2_unsteady_bars_raised"],
                steady=c["chi2_steady"], unsteadiness=c["chosen"], passes=bool(c["passes"]), tube_cm=r.get("tube_cm"))


def loop(mode):
    """Round 1, best first, one mouth at a time (each stage its own process, all four processors): the next mouth in
    the ranking played with the four movements, refined, checked; the first that passes is the first climber, and
    the climb stops there (the first ũ pass: sealed predictions, the ABX, then Da Boss's go)."""
    import subprocess
    py = sys.executable
    rank = json.loads((OUT / "step8_rejudge_loud.json").read_text())["ranking"]
    jl = SCR / f"step8_climb_{mode}.jsonl"
    for row in rank:
        cid = row["cid"]
        done = {json.loads(l)["cid"]: json.loads(l) for l in open(jl) if l.strip()} if jl.exists() else {}
        if cid not in done:
            subprocess.run([py, str(ROOT / "scripts/onemouth/step8_climb.py"), "round1", mode, "1"], check=False)
            done = {json.loads(l)["cid"]: json.loads(l) for l in open(jl) if l.strip()}
        if cid not in done or done[cid].get("which") is None:
            log(f"mouth {cid}: no moving fit sang; out of round 1 (both fits failed)")
            continue
        if not (OUT / f"step8_climb_{mode}_refine_{cid}.json").exists():
            with open(SCR / f"step8_climb_{mode}_refine_{cid}.log", "w") as fh:
                subprocess.run([py, str(ROOT / "scripts/onemouth/step8_refine_move.py"), "climb", mode, str(cid)],
                               stdout=fh, stderr=subprocess.STDOUT, check=False)
        if not (OUT / f"step8_climb_{mode}_checks_{cid}.json").exists():
            with open(SCR / f"step8_climb_{mode}_checks_{cid}.log", "w") as fh:
                subprocess.run([py, str(ROOT / "scripts/onemouth/step8_leader_checks.py"), mode, str(cid)],
                               stdout=fh, stderr=subprocess.STDOUT, check=False)
        v = verdict(mode, cid)
        if v is None:
            log(f"mouth {cid}: its refine or checks did not finish; see its logs")
            continue
        rec = OUT / f"step8_climb_{mode}_round1.json"
        R = json.loads(rec.read_text()) if rec.exists() else {}
        R[str(cid)] = dict(v, rank=row["rank"], moving=done[cid]["chi2"], still_loud=row["chi2"])
        rec.write_text(json.dumps(R, indent=1, default=float))
        log(f"mouth {cid}: refined {v['refined']}, checked {v['checked']:.1f} against {v['bound']:.1f}: "
            + ("PASSES round 1" if v["passes"] else "out"))
        if v["passes"]:
            log(f"mouth {cid} is the first climber: the climb stops for the sealed predictions, the ABX and Da Boss's go")
            return cid
    log("no mouth of the ranking passes round 1: to Da Boss (nothing is loosened)")
    return None


if __name__ == "__main__":
    if sys.argv[1] == "round1":
        round1(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "loop":
        loop(sys.argv[2])
