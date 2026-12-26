"""The climb's checks on a rung (WORKPLAN Step 8, the climb: a mouth passes rung k only after "its unsteadiness fitted
to his; its levels rechecked, with each bar raised to its own spread where that is larger"), for every sound of the
rungs it has climbed: step8_leader_checks' two checks, made for any stretch of his clip.

For each stretch (the ũ and the four iː's at rung 2), from the climber's point (step8_rungs: one anatomy, the folds'
build, each sound's own push, rest gap, shape and movements):
  1. its unsteadiness: every point of step8_irregular.U_GRID rendered 4 times (seeds 1-4), the stretch rendered moving
     in one piece along his pitch, read through the room and codec as his clip was; its jitter, shimmer and frame
     unsteadiness by band against his same stretch's, each in the spread of the renders; the best 4 confirmed with 8
     more renders each (seeds 5-12). Each sound its own setting, as each sound has its own push and rest gap.
  2. its levels: the stretch rendered steady and with its chosen unsteadiness (8 renders each, his background added,
     read by Step 1's pipeline); the unsteadiness's shift of the averaged levels added to the climber's own steady
     prediction at 176.4 kHz; the overall level refitted; each bar max(his widened bar, the renders' own spread).
A rung's verdict: the sum over its stretches of (2) within the bound for their values together.

On the fake, each stretch's target is its true mouth's own statistics with the known unsteadiness
(step8_round1.FAKE_UNSTEADY, seeds 11-14), as step8_leader_checks.

    python scripts/onemouth/step8_rung_checks.py <mode> <name> <k>
      reads out/onemouth/step8_climb_raw/<mode>_<name>_final.pkl (step8_rungs.rung2's climber point);
      writes analysis/onemouth/step8_climb_<mode>_<name>_checks.json (each stretch's result kept as it is done)
    python scripts/onemouth/step8_rung_checks.py same35
      the generalization's check: mouth 35's ũ through this module against step8_leader_checks' record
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
RAW = SCR / "step8_climb_raw"
TOP = 4
SEEDS_FIT = [1, 2, 3, 4]
SEEDS_CONFIRM = list(range(5, 13))
_SV = {}


def key(s):
    return tuple(None if v is None else float(v) for v in s)


def survivor(spec_path):
    """The stretch's moving survivor from its spec (mode, st, anat, F, x, moves, start: settled at 176.4 kHz)."""
    import step8_moving_render as MR
    if spec_path not in _SV:
        sp = pickle.loads(Path(spec_path).read_bytes())
        model = None
        if sp["mode"] == "fake" and sp["st"] != "6":
            import step8_rungs as R
            model = R.model_for("fake")
        _SV[spec_path] = MR.MovingSurvivor(sp["mode"], sp["anat"], sp["F"], sp["x"], tuple(sp["moves"]),
                                           start=sp.get("start"), st=sp["st"], model=model)
    return _SV[spec_path]


def job(task):
    """One render of one stretch: its statistics (read through the room and codec) or its levels (read without)."""
    kind, spec_path, setting, seed = task
    import step8_irregular as I
    import step8_recheck as RC
    sv = survivor(spec_path)
    a_, b_ = sv.seg
    t, fc, a = setting
    tb = None if t == 0 else (t, fc, seed)
    p, t0 = sv.render(tb, a, seed)
    if kind == "stats":
        return dict(kind=kind, setting=list(setting), seed=seed,
                    stats=I.stats_vec(I.read_segment(p, t0, 48000, seed + 300, True, a=a_, b=b_,
                                                     tag=f"rc{sv.st}_{t}_{fc}_{a}_{seed}_{os.getpid()}")).tolist())
    fr = RC.frames_of(p, t0, 48000, seed + 300, a_, b_)
    tf = np.array([f["t"] for f in fr])
    L = []
    for m in sv.frames:                      # each frame of the stretch: the render's nearest, at his harmonic numbers
        g = fr[int(np.argmin(np.abs(tf - m["t"])))]
        k = np.asarray(m["k"])
        amp = np.where(k <= len(g["amp"]), g["amp"][np.minimum(k, len(g["amp"])) - 1], np.nan)
        L.append(20 * np.log10(np.maximum(amp, 1e-30)))
    return dict(kind=kind, setting=list(setting), seed=seed, L=np.concatenate(L).tolist(),
                dt_ms=[float(1000 * np.min(np.abs(tf - m["t"]))) for m in sv.frames])


def write_spec(path, mode, st, anat, F, x, moves, start):
    Path(path).write_bytes(pickle.dumps(dict(mode=mode, st=st, anat=np.asarray(anat, float), F=np.asarray(F, float),
                                             x=np.asarray(x, float), moves=list(moves), start=start)))
    return str(path)


def specs_from_climber(mode, name, cur, sts):
    """Each stretch's spec from the climber's point: its settled folds carried to 176.4 kHz (the judge's own flow)."""
    import step8_rungs as R
    import step8_folds as S
    cl = R.Climber(mode, R.RUNGS[1] + R.RUNGS[2])
    out = {}
    for st in sts:
        F, x = cl.parts(cur["z"], st)
        snd = cl.sound(cur["z"][:8], st)
        J, r = snd.judge(F, x, start=cur["per"][st]["states"], give_flow=True)
        start = r[1] if r is not None else cur["per"][st]["states"]
        out[st] = write_spec(RAW / f"{mode}_{name}_spec_{st}.pkl", mode, st, cur["z"][:8], F, x, cl.moves, start)
    S.POOL.close() if S.POOL is not None else None
    return out


def target(mode, st, truth_spec=None):
    """His stretch's statistics; on the fake, its true mouth's with the known unsteadiness (seeds 11-14)."""
    import step8_irregular as I
    if mode != "fake":
        return I.stats_vec(I.his_stats(st)), None
    from step8_round1 import FAKE_UNSTEADY
    tv = survivor(truth_spec)
    t, fc, a = FAKE_UNSTEADY
    return np.nanmean(tv.stats((t, fc, 0), a, [11, 12, 13, 14]), 0), list(FAKE_UNSTEADY)


def check_stretch(pool, mode, spec, st, his, truth, lg):
    """step8_leader_checks.main's two checks on one stretch."""
    import step8_irregular as I
    from step7_game_lf import bound
    t0 = time.time()
    grid = [key(s) for s in I.U_GRID]
    res = list(pool.imap_unordered(job, [("stats", spec, s, sd) for s in grid for sd in SEEDS_FIT]))
    rows = []
    for s in grid:
        Sm = np.array([r["stats"] for r in res if key(r["setting"]) == s])
        c, m, sd, z = I.unsteadiness_misfit(Sm, his)
        rows.append(dict(push=s[0], fc=s[1], breath_db=s[2], misfit=c, mean=m.tolist(), sd=sd.tolist(), z=z.tolist()))
    rows.sort(key=lambda r: r["misfit"])
    lg(f"stretch {st}: unsteadiness grid done; best {[(r['push'], r['fc'], r['breath_db'], round(r['misfit'], 1)) for r in rows[:TOP]]}")
    top = [key((r["push"], r["fc"], r["breath_db"])) for r in rows[:TOP]]
    res2 = list(pool.imap_unordered(job, [("stats", spec, s, sd) for s in top for sd in SEEDS_CONFIRM]))
    conf = []
    for s, old in zip(top, rows[:TOP]):
        Sm = np.array([r["stats"] for r in res2 if key(r["setting"]) == s])
        m = np.nanmean(Sm, 0); sd = np.nanstd(Sm, 0, ddof=1); n = np.sum(np.isfinite(Sm), 0)
        z = (his - m) / np.maximum(sd * np.sqrt(1 + 1 / np.maximum(n, 1)), 1e-3)
        conf.append(dict(setting=list(s), misfit_4=old["misfit"], misfit_8=float(np.nansum(z ** 2)), mean=m.tolist(),
                         sd=sd.tolist(), z=z.tolist()))
    conf.sort(key=lambda r: r["misfit_8"])
    best = key(conf[0]["setting"])
    lg(f"stretch {st}: confirmed {best} ({conf[0]['misfit_8']:.1f}); now the levels")
    lv = list(pool.imap_unordered(job, [("levels", spec, s, sd) for s in ((0.0, None, None), best)
                                        for sd in SEEDS_CONFIRM]))
    sv = survivor(spec)
    snd = sv.snd
    res0, g0 = snd.resid(sv.L, sv.x)
    sig = snd.sig_w
    d0 = res0 * sig
    Ls = np.array([r["L"] for r in lv if key(r["setting"]) == (0.0, None, None)])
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
    return dict(st=st, n=n, bound=float(bound(n)), his=np.asarray(his).tolist(), truth=truth, stats=I.U_STATS,
                grid=rows, confirm=conf, chosen=list(best), unsteadiness_misfit=conf[0]["misfit_8"],
                unsteadiness_line=float(bound(6)), chi2_render_steady=sv.chi2,
                chi2_steady=chi(d0, sig), chi2_unsteady_his_bars=chi(d0 + shift, sig),
                chi2_unsteady_bars_raised=chi(d0 + shift, bw), values_without_a_render_frame=int(np.sum(~ok)),
                shift_db_by_band={b: float(np.mean(shift[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
                spread_db_by_band={b: float(np.median(spread[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
                bars_raised=int(np.sum(spread > sig)), frame_match_ms=max(max(r["dt_ms"]) for r in lv),
                seconds=round(time.time() - t0))


def run(mode, name, specs, truths=None, k=2, workers=4, out_name=None):
    """Every stretch of rungs 1..k checked, one after another, all processors on each; then each rung's verdict."""
    import multiprocessing as mp
    import step8_rungs as R
    from step7_game_lf import bound
    t0 = time.time()
    lg = lambda s: print(time.strftime("%H:%M ") + s, flush=True)  # noqa: E731
    path = OUT / f"step8_climb_{mode}_{out_name or name}_checks.json"
    rec = json.loads(path.read_text()) if path.exists() else dict(mode=mode, name=name, stretches={})
    with mp.get_context("spawn").Pool(workers) as pool:
        for r_k in range(1, k + 1):
            for st in R.RUNGS[r_k]:
                if st in rec["stretches"]:
                    lg(f"stretch {st}: kept ({rec['stretches'][st]['chi2_unsteady_bars_raised']:.1f})")
                    continue
                his, truth = target(mode, st, (truths or {}).get(st))
                r = check_stretch(pool, mode, specs[st], st, his, truth, lg)
                rec["stretches"][st] = r
                path.write_text(json.dumps(rec, indent=1, default=float))
                lg(f"stretch {st}: steady {r['chi2_steady']:.1f}, checked {r['chi2_unsteady_bars_raised']:.1f} "
                   f"against {r['bound']:.1f} ({r['seconds']} s)")
    rungs = {}
    for r_k in range(1, k + 1):
        sts = R.RUNGS[r_k]
        n = sum(rec["stretches"][st]["n"] for st in sts)
        c = sum(rec["stretches"][st]["chi2_unsteady_bars_raised"] for st in sts)
        c0 = sum(rec["stretches"][st]["chi2_steady"] for st in sts)
        um = {st: rec["stretches"][st]["unsteadiness_misfit"] for st in sts}
        rungs[str(r_k)] = dict(stretches=sts, n=n, bound=float(bound(n)), chi2_checked=c, chi2_steady=c0,
                               within=bool(c <= bound(n)), unsteadiness_misfit=um,
                               unsteadiness_matched={st: bool(v <= bound(6)) for st, v in um.items()})
    rec["rungs"] = rungs
    rec["passes"] = bool(all(v["within"] for v in rungs.values()))
    rec["seconds_total"] = rec.get("seconds_total", 0) + round(time.time() - t0)
    path.write_text(json.dumps(rec, indent=1, default=float))
    lg(json.dumps({"rungs": {k_: {q: v[q] for q in ("chi2_checked", "bound", "within", "chi2_steady")}
                             for k_, v in rungs.items()}, "passes": rec["passes"]}, default=float))
    return rec


def from_rung2(mode, name, k=2):
    """The checks on step8_rungs.rung2's final point (and, on the fake, its truth's specs for the targets)."""
    import step8_rungs as R
    cur = pickle.loads((RAW / f"{mode}_{name}_final.pkl").read_bytes())
    sts = R.RUNGS[1] + R.RUNGS[2]
    specs = specs_from_climber(mode, name, cur, sts)
    truths = None
    if mode == "fake":
        truths = fake_truth_specs()
    return run(mode, name, specs, truths, k)


def fake_truth_specs():
    """The fake's true mouth for every stretch of rungs 1-2: the loud round-1 fake's ũ, round 2's fake iː's."""
    import step8_game as G
    import step8_rungs as R
    z1 = np.load(G.FAKE)
    zt = np.load(R.FAKE2)["z_true"]
    cl = R.Climber("fake", R.RUNGS[2])                   # round 2's fake was packed with the iː's alone
    out = {"6": write_spec(RAW / "fake_truth_spec_6.pkl", "fake", "6", z1["anat"], z1["F_true"],
                           np.r_[z1["x_true"], np.zeros(len(R.MOVES4))], R.MOVES4, None)}
    for st in R.RUNGS[2]:
        F, x = cl.parts(zt, st)
        out[st] = write_spec(RAW / f"fake_truth_spec_{st}.pkl", "fake", st, zt[:8], F, x, cl.moves, None)
    return out


def same35():
    """This module on mouth 35's refined ũ against step8_leader_checks' record of it, number for number."""
    r = json.loads((OUT / "step8_climb_his_refine_35.json").read_text())
    st = pickle.loads((RAW / "his_r1_35_refined_states.pkl").read_bytes())
    spec = write_spec(RAW / "his_same35_spec_6.pkl", "his", "6", r["anat"], r["F"], r["x"], r["moves"], st)
    path = OUT / "step8_climb_his_same35_checks.json"
    if path.exists():
        path.unlink()
    rec = run("his", "same35", {"6": spec}, k=1)
    old = json.loads((OUT / "step8_climb_his_checks_35.json").read_text())
    new = rec["stretches"]["6"]
    cmp = {q: (old[q], new[q]) for q in ("chosen", "chi2_steady", "chi2_unsteady_his_bars", "chi2_unsteady_bars_raised",
                                         "bars_raised")}
    cmp["same"] = all(np.allclose(np.asarray(a, float), np.asarray(b, float), rtol=0, atol=1e-9)
                      if not isinstance(a, list) else list(a) == list(b) for a, b in cmp.values())
    rec["against_leader_checks"] = cmp
    path.write_text(json.dumps(rec, indent=1, default=float))
    print(json.dumps(cmp, default=float), flush=True)


if __name__ == "__main__":
    if sys.argv[1] == "same35":
        same35()
    else:
        from_rung2(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 2)
