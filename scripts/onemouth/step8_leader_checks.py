"""The climb's leader, its own checks after the refine (WORKPLAN Step 8, the climb: "its unsteadiness fitted to his;
its levels rechecked, with each bar raised to its own spread where that is larger"), for a moving ũ.

The same two checks as step8_round1's unsteadiness fit and step8_recheck (Da Boss 12-22, "Approve both"), with the
ũ rendered moving in one piece (step8_moving_render.MovingSurvivor, checked against the game's frames):
  1. the unsteadiness: every point of step8_irregular.U_GRID (push turbulence strength and range, breath noise)
     rendered 4 times (seeds 1-4) and read through the room and codec as his clip was; its jitter, shimmer and frame
     unsteadiness by band against his, each in the spread of the mouth's own renders; the best 4 confirmed with 8
     more renders each (seeds 5-12), counting the uncertainty of the renders' mean too;
  2. the levels: the ũ rendered steady and with the chosen unsteadiness (8 renders each, his background added, read by
     Step 1's pipeline); the unsteadiness's shift of the averaged levels added to the game's own steady prediction
     (the full pass at 176.4 kHz); the overall level refitted; each bar max(his widened bar, the renders' own spread
     of that value).
All four processors on the one mouth: the renders side by side.

    python scripts/onemouth/step8_leader_checks.py <mode> <cid>
    python scripts/onemouth/step8_leader_checks.py fake_truth      (the known-answer test, on the fake's true mouth)
      reads analysis/onemouth/step8_climb_<mode>_refine_<cid>.json and its settled folds;
      writes analysis/onemouth/step8_climb_<mode>_checks_<cid>.json
"""
import json
import os
import pickle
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
TOP = 4
SEEDS_FIT = [1, 2, 3, 4]
SEEDS_CONFIRM = list(range(5, 13))
_SV = {}


def survivor(mode, cid):
    import step8_moving_render as MR
    if (mode, cid) not in _SV:
        r = json.loads((OUT / f"step8_climb_{mode}_refine_{cid}.json").read_text())
        stf = SCR / f"step8_climb_raw/{mode}_r1_{cid}_refined_states.pkl"
        st = pickle.loads(stf.read_bytes()) if stf.exists() else None
        _SV[(mode, cid)] = MR.MovingSurvivor(mode, r["anat"], r["F"], r["x"], tuple(r["moves"]), start=st)
    return _SV[(mode, cid)]


def job(task):
    """One render: its statistics (read through the room and codec) or its levels (read without them)."""
    kind, mode, cid, setting, seed = task
    import step8_irregular as I
    import step8_recheck as RC
    sv = survivor(mode, cid)
    t, fc, a = setting
    tb = None if t == 0 else (t, fc, seed)
    p, t0 = sv.render(tb, a, seed)
    if kind == "stats":
        return dict(kind=kind, setting=list(setting), seed=seed,
                    stats=I.stats_vec(I.read_segment(p, t0, 48000, seed + 300, True,
                                                     tag=f"lc{cid}_{t}_{fc}_{a}_{seed}")).tolist())
    fr = RC.frames_of(p, t0, 48000, seed + 300, *I.U_SEG)
    tf = np.array([f["t"] for f in fr])
    L = []
    for m in sv.frames:                      # the ũ's 7 frames: the render's nearest frame, at his harmonic numbers
        g = fr[int(np.argmin(np.abs(tf - m["t"])))]
        k = np.asarray(m["k"])
        amp = np.where(k <= len(g["amp"]), g["amp"][np.minimum(k, len(g["amp"])) - 1], np.nan)
        L.append(20 * np.log10(np.maximum(amp, 1e-30)))
    return dict(kind=kind, setting=list(setting), seed=seed, L=np.concatenate(L).tolist(),
                dt_ms=[float(1000 * np.min(np.abs(tf - m["t"]))) for m in sv.frames])


def target_for(mode):
    """His ũ's statistics; on the fake, its true mouth's own with a known unsteadiness (as step8_round1.unsteady), so
    the fit has a known answer (step8_round1.FAKE_UNSTEADY)."""
    import step8_irregular as I
    if mode != "fake":
        return I.stats_vec(I.his_u()), None
    import step8_game as G
    import step8_moving_render as MR
    from step8_round1 import FAKE_UNSTEADY
    z = np.load(G.FAKE)
    tv = MR.MovingSurvivor("fake", z["anat"], z["F_true"], np.r_[z["x_true"], np.zeros(len(MOVES4))], MOVES4)
    t, fc, a = FAKE_UNSTEADY
    return np.nanmean(tv.stats((t, fc, 0), a, [11, 12, 13, 14]), 0), list(FAKE_UNSTEADY)


MOVES4 = ("push", "lips", "tongue", "velum")


def write_fake_truth():
    """The fake's true mouth as a refine record (cid -1, no movement): the checks' known-answer test."""
    import step8_game as G
    z = np.load(G.FAKE)
    r = dict(cid=-1, ok=True, anat=z["anat"].tolist(), F=z["F_true"].tolist(),
             x=np.r_[z["x_true"], np.zeros(len(MOVES4))].tolist(), moves=list(MOVES4), note="the fake's true mouth")
    (OUT / "step8_climb_fake_refine_-1.json").write_text(json.dumps(r, indent=1))


def key(s):
    return tuple(None if v is None else float(v) for v in s)


def main(mode, cid, workers=4):
    import multiprocessing as mp
    import step8_irregular as I
    from step7_game_lf import bound
    t0 = time.time()
    lg = lambda s: print(time.strftime("%H:%M ") + s, flush=True)  # noqa: E731
    his, truth = target_for(mode)
    grid = [key(s) for s in I.U_GRID]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = list(pool.imap_unordered(job, [("stats", mode, cid, s, sd) for s in grid for sd in SEEDS_FIT]))
        rows = []
        for s in grid:
            Sm = np.array([r["stats"] for r in res if key(r["setting"]) == s])
            c, m, sd, z = I.unsteadiness_misfit(Sm, his)
            rows.append(dict(push=s[0], fc=s[1], breath_db=s[2], misfit=c, mean=m.tolist(), sd=sd.tolist(),
                             z=z.tolist()))
        rows.sort(key=lambda r: r["misfit"])
        lg(f"mouth {cid}: unsteadiness grid done; best {[(r['push'], r['fc'], r['breath_db'], round(r['misfit'], 1)) for r in rows[:TOP]]}")
        top = [key((r["push"], r["fc"], r["breath_db"])) for r in rows[:TOP]]
        res2 = list(pool.imap_unordered(job, [("stats", mode, cid, s, sd) for s in top for sd in SEEDS_CONFIRM]))
        conf = []
        for s, old in zip(top, rows[:TOP]):
            Sm = np.array([r["stats"] for r in res2 if key(r["setting"]) == s])
            m = np.nanmean(Sm, 0); sd = np.nanstd(Sm, 0, ddof=1); n = np.sum(np.isfinite(Sm), 0)
            z = (his - m) / np.maximum(sd * np.sqrt(1 + 1 / np.maximum(n, 1)), 1e-3)
            conf.append(dict(setting=list(s), misfit_4=old["misfit"], misfit_8=float(np.nansum(z ** 2)), mean=m.tolist(),
                             sd=sd.tolist(), z=z.tolist()))
        conf.sort(key=lambda r: r["misfit_8"])
        best = key(conf[0]["setting"])
        lg(f"mouth {cid}: confirmed {best} ({conf[0]['misfit_8']:.1f}); now the levels")
        lv = list(pool.imap_unordered(job, [("levels", mode, cid, s, sd) for s in ((0.0, None, None), best)
                                            for sd in SEEDS_CONFIRM]))
    sv = survivor(mode, cid)
    snd = sv.snd
    res0, g0 = snd.resid(sv.L, sv.x)
    sig = snd.sig_w
    d0 = res0 * sig                                    # the game's steady prediction minus his values (level fitted)
    Ls = np.array([r["L"] for r in lv if key(r["setting"]) == (0.0, None, None)])   # steady (a breath-only best has
    # no push turbulence either, so it is told apart by its whole setting)
    Lu = np.array([r["L"] for r in lv if key(r["setting"]) == best])
    shift = np.nanmean(Lu, 0) - np.nanmean(Ls, 0)
    spread = np.nanstd(Lu, 0, ddof=1)
    ok = np.isfinite(shift)
    shift = np.where(ok, shift, 0.0); spread = np.where(np.isfinite(spread), spread, 0.0)
    bw = np.maximum(sig, spread)

    def chi(d, b):
        w = 1 / b ** 2; d = d - np.sum(d * w) / np.sum(w)
        return float(np.sum((d / b) ** 2))
    n = len(d0)
    fk = snd.fk
    bands = {"0-1k": (0, 1000), "1-2k": (1000, 2000), "2-4k": (2000, 4000), "4-8k": (4000, 8001)}
    out = dict(mode=mode, cid=cid, moves=list(snd.moves), n=n, bound=float(bound(n)), his=his.tolist(), truth=truth,
               stats=I.U_STATS, grid=rows, confirm=conf, chosen=list(best),
               chi2_steady=chi(d0, sig), chi2_unsteady_his_bars=chi(d0 + shift, sig),
               chi2_unsteady_bars_raised=chi(d0 + shift, bw), values_without_a_render_frame=int(np.sum(~ok)),
               shift_db_by_band={b: float(np.mean(shift[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
               spread_db_by_band={b: float(np.median(spread[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
               bars_raised=int(np.sum(spread > sig)), frame_match_ms=max(max(r["dt_ms"]) for r in lv),
               seconds=round(time.time() - t0))
    out["passes"] = out["chi2_unsteady_bars_raised"] <= out["bound"]
    (OUT / f"step8_climb_{mode}_checks_{cid}.json").write_text(json.dumps(out, indent=1, default=float))
    lg(json.dumps({k: v for k, v in out.items() if k not in ("grid", "confirm")}, default=float))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "fake_truth":           # the known-answer test: the fake's true mouth
        write_fake_truth()
        main("fake", -1, int(sys.argv[2]) if len(sys.argv) > 2 else 4)
    else:
        main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 4)
