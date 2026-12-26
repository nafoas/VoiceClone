"""WORKPLAN Step 8.2 after the refinement (Da Boss 12-22, "Approve both"): a survivor's unsteadiness fitted, then its
levels rechecked with each bar raised to the survivor's own spread where that is larger (raised, not added).
  1. the best grid points of step8_round1's unsteadiness fit confirmed with 8 more renders each (seeds 5-12), the
     misfit counting the uncertainty of the renders' mean too (each z over sd * sqrt(1 + 1/n));
  2. the levels: the survivor's ũ rendered steady and with the chosen unsteadiness (8 renders each, his background
     added, read by Step 1's pipeline); each of the ũ's 7 frames' values matched to the render's nearest frame; the
     unsteadiness's shift of the averaged levels added to the steady prediction (the game's own, from the full pass at
     176.4 kHz); the overall level refitted; each bar max(his widened bar, the renders' own spread of that value).
    python scripts/onemouth/step8_recheck.py fake|his <cid> [workers]"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
TOP = 4
SEEDS = list(range(5, 13))
_SV = {}


def survivor(mode, cid):
    import step8_irregular as I
    if (mode, cid) not in _SV:
        ref = {r["cid"]: r for r in json.loads((OUT / f"step8_round1_{mode}_refine.json").read_text())}
        r = ref[cid]
        _SV[(mode, cid)] = I.Survivor(mode, r["anat"], r["F"], r["x"])
    return _SV[(mode, cid)]


def frames_of(p, t0, sr, seed, a, b):
    """The render read like his clip, without the room and codec (as read_segment, chain off): Step 1's frames."""
    import step1_errorbars as S1
    import step8_irregular as I
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * sr), int(tail * sr)
    nz, x, sr0 = I.background(nl + len(p) + nt, sr, seed)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    ia, ib = nl + int((a - t0) * sr), nl + int((b - t0) * sr)
    y *= I.his_level(x, sr0, (a, b)) / np.sqrt(np.mean(y[ia:ib] ** 2))    # his level in the same stretch (12-26)
    res = S1.pipeline(y + nz, sr, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / sr)])
    return [dict(t=f["t"] - lead + t0, amp=np.asarray(f["amp"]), K=int(f["K"])) for f in res["frames"]]


def job(task):
    kind, mode, cid, setting, seed = task
    import step8_irregular as I
    sv = survivor(mode, cid)
    t, fc, a = setting
    tb = None if t == 0 else (t, fc, seed)
    if kind == "stats":
        p, t0 = sv.render(tb, a, seed)
        return dict(kind=kind, setting=list(setting), seed=seed,
                    stats=I.stats_vec(I.read_segment(p, t0, 48000, seed + 300, True, tag=f"rc{cid}_{t}_{fc}_{a}")).tolist())
    p, t0 = sv.render(tb, a, seed)
    fr = frames_of(p, t0, 48000, seed + 300, *I.U_SEG)
    tf = np.array([f["t"] for f in fr])
    L = []
    for m in sv.frames:                      # the ũ's 7 frames: the render's nearest frame, at his harmonic numbers
        g = fr[int(np.argmin(np.abs(tf - m["t"])))]
        k = np.asarray(m["k"])
        amp = np.where(k <= len(g["amp"]), g["amp"][np.minimum(k, len(g["amp"])) - 1], np.nan)
        L.append(20 * np.log10(np.maximum(amp, 1e-30)))
    return dict(kind=kind, setting=list(setting), seed=seed, L=np.concatenate(L).tolist(),
                dt_ms=[float(1000 * np.min(np.abs(tf - m["t"]))) for m in sv.frames])


def main(mode, cid, workers):
    import multiprocessing as mp
    import step8_folds as S
    import step8_irregular as I
    from step7_game_lf import bound
    un = json.loads((OUT / f"step8_round1_{mode}_unsteady.json").read_text())
    target = np.array(un["target"])
    top = [tuple(r[k] for k in ("push", "fc", "breath_db")) for r in un["grid"][:TOP]]
    tasks = [("stats", mode, cid, s, sd) for s in top for sd in SEEDS]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = list(pool.imap_unordered(job, tasks))
        conf = []
        for s in top:
            old = next(r for r in un["grid"] if tuple(r[k] for k in ("push", "fc", "breath_db")) == s)
            Sm = np.array([r["stats"] for r in res if tuple(r["setting"]) == s])
            Sm = np.vstack([Sm, np.full((0, Sm.shape[1]), np.nan)])
            m = np.nanmean(Sm, 0); sd = np.nanstd(Sm, 0, ddof=1); n = np.sum(np.isfinite(Sm), 0)
            z = (target - m) / np.maximum(sd * np.sqrt(1 + 1 / n), 1e-3)
            conf.append(dict(setting=list(s), misfit_4=old["misfit"], misfit_8=float(np.nansum(z ** 2)), mean=m.tolist(),
                             sd=sd.tolist(), z=z.tolist()))
            print("confirm", s, round(old["misfit"], 1), "->", round(conf[-1]["misfit_8"], 1), np.round(m, 2).tolist(),
                  flush=True)
        conf.sort(key=lambda r: r["misfit_8"])
        best = tuple(conf[0]["setting"])
        tasks = [("levels", mode, cid, s, sd) for s in ((0.0, None, None), best) for sd in SEEDS]
        lv = list(pool.imap_unordered(job, tasks))
    sv = survivor(mode, cid)
    snd = S.Sound(sv.model, sv.th, "6", S.widened(sv.model, "6"), S.stiff_start(sv.model, "6"))
    res0, g0 = snd.resid(sv.L, sv.x)
    sig = snd.sig_w
    d0 = res0 * sig                                           # the steady prediction minus his values (level fitted)
    Ls = np.array([r["L"] for r in lv if list(r["setting"]) == [0.0, None, None]])   # (a breath-only best has push 0
    # too; mouth 115's chosen (0.3, 2000, -30) was not affected)
    Lu = np.array([r["L"] for r in lv if tuple(r["setting"]) == best])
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
    out = dict(mode=mode, cid=cid, n=n, bound=float(bound(n)), confirm=conf, chosen=list(best),
               chi2_steady=chi(d0, sig), chi2_unsteady_his_bars=chi(d0 + shift, sig),
               chi2_unsteady_bars_raised=chi(d0 + shift, bw), values_without_a_render_frame=int(np.sum(~ok)),
               shift_db_by_band={b: float(np.mean(shift[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
               spread_db_by_band={b: float(np.median(spread[(fk >= lo) & (fk < hi)])) for b, (lo, hi) in bands.items()},
               bars_raised=int(np.sum(spread > sig)),
               frame_match_ms=max(max(r["dt_ms"]) for r in lv))
    out["survives"] = out["chi2_unsteady_bars_raised"] <= out["bound"]
    (OUT / f"step8_recheck_{mode}_{cid}.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "confirm"}, indent=1), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 2)
