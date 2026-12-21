"""WORKPLAN Step 7.2, blind recovery, played as the elimination game on fake recordings: in the proof's own world
(the LF pulse, Step 7's "the pulse is LF in the proof only"), since the game with the real folds waits on Da Boss's
calls (its fast pass and its size).

Each fake: a known mouth (the template moved: its size, its tube's length, walls, nose, nostrils, sinuses,
microphone tilt and each sound's widths), saying his phrase at his pitches and harmonics with noise from his error
bars, made by the calculator (the engine's 40 sections, for speed, as in 7.4's many starts).

The game, as the workplan's Step 8 (no rules on what he may be):
  - the starting players: N0 anatomies spread evenly (a scrambled Sobol set) over every size (tube 4-20 cm, even in
    log), the tube's length against the size (0.8-1.25x), the walls' mass and loss, the nose's and nostrils' width and
    the sinuses' volume (each 0.22-4.5x) and the microphone's tilt (+-6 dB per octave);
  - each round drops one of his sounds (in the workplan's order: the u, the four ee's, the a, the er and r, the m
    and n's); each candidate makes its own best version of it (its widths, velum, and the pulse and level of each
    stretch of it, by a downhill fit from the template's widths, or from its parent's) and is eliminated if its
    misfit is beyond the 3-sigma bound of the summed misfit (n + 3 sqrt(2n) over the round's n values: the form I
    recommend, pending Da Boss's call);
  - after each round, new candidates are made near the survivors; each must also pass every round already played;
  - the end: the whole clip (every round's misfit summed, the same bound); then the best survivor is fitted with
    everything free and its error bars stated.
The truth never plays; its own misfit in each round (its own widths) is recorded, to check the bound.

Outputs: analysis/onemouth/step7_game_lf.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
TUBE_CM = 9.7
SH = ["scale", "length", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt"]
RANGE = dict(scale=(np.log(4 / TUBE_CM), np.log(20 / TUBE_CM)), length=(np.log(0.8), np.log(1.25)),
             wall_m=(-1.5, 1.5), wall_b=(-1.5, 1.5), nose_A=(-1.5, 1.5), nostril_A=(-1.5, 1.5), sinus_V=(-1.5, 1.5),
             mic_tilt=(-6.0, 6.0))
ROUNDS = [("u", ["6_ũ"]), ("ee", ["8_iː"]), ("a", ["1_ã"]), ("er r", ["3_ɐ˞", "4_ɹ"]),
          ("m n", ["0_n", "2_n", "5_m", "7_n"])]
FAKES = [dict(name="bun x1", size=1.0, length=1.0, seed=11),
         dict(name="bigger x1.6, tube 10 % long", size=1.6, length=1.1, seed=12),
         dict(name="smaller x0.55, tube 10 % short", size=0.55, length=0.9, seed=13)]
N0 = int(os.environ.get("GAME_N0", 300))
N_KEEP = int(os.environ.get("GAME_KEEP", 120))     # refill to this many alive after each round
MAX_NEW = int(os.environ.get("GAME_NEW", 480))     # at most this many new candidates per round
INNER_NFEV = 60
# "refine" (a test of option (a), not adopted): after each round, the best M_REFINE candidates that reached it
# (survivors or near-misses, by misfit over the bound) are moved downhill in their anatomy (the 8 shared numbers)
# together with every played round's sounds, and the moved mouths join the game as new candidates
MODE = os.environ.get("GAME_MODE", "fixed")
M_REFINE = int(os.environ.get("GAME_REFINE", 12))
REFINE_NFEV = 40
_W = {}


def bound(n):
    return n + 3.0 * np.sqrt(2.0 * n)


def _fake(fid):
    if fid in _W:
        return _W[fid]
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    I.FREE_LENGTH = True
    spec = FAKES[fid]
    model, th = S7.setup(grain=None)
    rng = np.random.default_rng(spec["seed"])
    th.shared["scale"] = float(np.log(spec["size"])); th.shared["length"] = float(np.log(spec["length"]))
    for k in ("wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V"):
        th.shared[k] = float(rng.normal(0, 0.4))
    th.shared["mic_tilt"] = float(rng.normal(0, 1.5))
    for sh in th.shapes.values():
        sh["c"] = rng.normal(0, 0.15, len(sh["c"]))
    S7.fit_pulses(model, th)                 # the pulses: his clip's levels and Rd, with this mouth
    truth = th.copy()
    P = model.predict(truth)
    r = np.random.default_rng(5000 + spec["seed"])
    for st, d in model.data.items():
        i = 0
        for fr in d["frames"]:
            n = len(fr["level"]); fr["level"] = P[st][i:i + n] + r.normal(0, fr["sig"]); i += n
    subs = []
    for name, shapes in ROUNDS:
        subs.append(I.Model(model.SC, model.T, {st: d for st, d in model.data.items() if d["shape"] in shapes},
                            grain=None))
    _W[fid] = (I, S7, model, truth, subs)
    return _W[fid]


def inner(fid, x, r, warm=None):
    """Candidate x (shared numbers) makes round r's sounds: its best widths, velum, pulses and levels."""
    import step7_multistart as MS
    I, S7, model, truth, subs = _fake(fid)
    m = subs[r]
    shapes = ROUNDS[r][1]
    th = truth.copy()           # structure only: every number this round uses is set below
    for k, v in zip(SH, x):
        th.shared[k] = float(v)
    for lab in shapes:
        if warm and lab in warm["shapes"]:
            th.shapes[lab] = dict(c=np.array(warm["shapes"][lab]["c"], float), velum=float(warm["shapes"][lab]["velum"]))
        else:
            th.shapes[lab] = dict(c=np.zeros(len(truth.shapes[lab]["c"])), velum=float(model.T[lab][0]["velum"]))
    if warm:
        for st in m.data:
            th.stretches[st] = dict(warm["stretches"][st])
        MS.set_gains(m, th)
    else:
        S7.fit_pulses(m, th)
    names = []
    for lab in shapes:
        names += [f"c:{lab}:{i}" for i in range(len(th.shapes[lab]["c"]))] + [f"v:{lab}"]
    for st in m.data:
        names += [f"s:{st}:Rd", f"s:{st}:gain"]
    lo, hi = MS._vec_bounds(I, th, names)
    obs = m.observed(); order = list(m.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    thf, sol, c0 = MS.fit_from(I, m, th, y, sig, th, names, lo, hi, max_nfev=INNER_NFEV)
    chi2 = float(sol.fun @ sol.fun)
    return dict(chi2=chi2, n=int(len(y)), ok=bool(chi2 <= bound(len(y))),
                warm=dict(shapes={lab: dict(c=[float(v) for v in thf.shapes[lab]["c"]], velum=float(thf.shapes[lab]["velum"]))
                                  for lab in shapes},
                          stretches={st: dict(thf.stretches[st]) for st in m.data}))


def task(t):
    """Play rounds in order for one candidate, stopping at the first it fails."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    fid, cid, x, rounds, warms = t
    out = {}
    for r in rounds:
        res = inner(fid, np.asarray(x, float), r, (warms or {}).get(r))
        out[r] = res
        if not res["ok"]:
            break
    return cid, out


def truth_task(t):
    fid, r = t
    I, S7, model, truth, subs = _fake(fid)
    x = [truth.shared[k] for k in SH]
    warm = dict(shapes={lab: dict(c=list(truth.shapes[lab]["c"]), velum=truth.shapes[lab]["velum"]) for lab in ROUNDS[r][1]},
                stretches={st: dict(truth.stretches[st]) for st in subs[r].data})
    res = inner(fid, np.asarray(x), r, warm)
    # and the truth's own numbers, unfitted
    m = subs[r]; obs = m.observed(); order = list(m.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    P = m.predict(truth); rr = (np.concatenate([P[s] for s in order]) - y) / sig
    return r, dict(chi2_fitted=res["chi2"], chi2_own=float(rr @ rr), n=res["n"], bound=float(bound(res["n"])),
                   ok=res["ok"])


def refine(t):
    """Candidate x moved downhill in its anatomy and in every played round's sounds at once (from its own fits)."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import step7_multistart as MS
    fid, cid, x, rounds, warms = t
    I, S7, model, truth, subs = _fake(fid)
    key = (fid, tuple(rounds))
    if key not in _W:
        sts = [st for r in rounds for st in subs[r].data]
        _W[key] = I.Model(model.SC, model.T, {st: model.data[st] for st in sts}, grain=None)
    m = _W[key]
    th = truth.copy()           # structure only: every number used is set below
    for k, v in zip(SH, x):
        th.shared[k] = float(v)
    names = [f"g:{k}" for k in SH]
    for r in rounds:
        for lab, sh in warms[r]["shapes"].items():
            th.shapes[lab] = dict(c=np.array(sh["c"], float), velum=float(sh["velum"]))
            names += [f"c:{lab}:{i}" for i in range(len(sh["c"]))] + [f"v:{lab}"]
        for st, p in warms[r]["stretches"].items():
            th.stretches[st] = dict(p)
            names += [f"s:{st}:Rd", f"s:{st}:gain"]
    lo, hi = MS._vec_bounds(I, th, names)
    for j, k in enumerate(SH):
        lo[j], hi[j] = RANGE[k]
    obs = m.observed(); order = list(m.data)
    y = np.concatenate([obs[s_][0] for s_ in order]); sig = np.concatenate([obs[s_][1] for s_ in order])
    thf, sol, c0 = MS.fit_from(I, m, th, y, sig, th, names, lo, hi, max_nfev=REFINE_NFEV)
    out = {}
    for r in rounds:
        mr = subs[r]; ob = mr.observed(); od = list(mr.data)
        yr = np.concatenate([ob[s_][0] for s_ in od]); sr = np.concatenate([ob[s_][1] for s_ in od])
        P = mr.predict(thf); rr = (np.concatenate([P[s_] for s_ in od]) - yr) / sr
        c2 = float(rr @ rr)
        out[r] = dict(chi2=c2, n=int(len(yr)), ok=bool(c2 <= bound(len(yr))),
                      warm=dict(shapes={lab: dict(c=[float(v) for v in thf.shapes[lab]["c"]],
                                                  velum=float(thf.shapes[lab]["velum"])) for lab in ROUNDS[r][1]},
                                stretches={st: dict(thf.stretches[st]) for st in mr.data}))
    return cid, [float(thf.shared[k]) for k in SH], out


def final_fit(t):
    """The best survivor, everything free (shared numbers, every sound, every pulse), and its stated error bars."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import step7_multistart as MS
    fid, x, warms = t
    I, S7, model, truth, subs = _fake(fid)
    th = truth.copy()
    for k, v in zip(SH, x):
        th.shared[k] = float(v)
    for r, w in warms.items():
        for lab, s in w["shapes"].items():
            th.shapes[lab] = dict(c=np.array(s["c"], float), velum=float(s["velum"]))
        for st, p in w["stretches"].items():
            th.stretches[st] = dict(p)
    names = I.param_names(th)
    lo, hi = MS._vec_bounds(I, th, names)
    obs = model.observed(); order = list(model.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    thf, sol, c0 = MS.fit_from(I, model, th, y, sig, th, names, lo, hi, max_nfev=150)
    J, *_ = I.jacobian(model, thf, names)
    S = I.fisher_summary(J, names)
    cr = dict(zip(names, S["cr"]))
    P = model.predict(truth); rt = (np.concatenate([P[s] for s in order]) - y) / sig
    rows = {}
    for k in SH:
        f, tv, s = thf.shared[k], truth.shared[k], cr[f"g:{k}"]
        rows[k] = dict(fitted=float(f), truth=float(tv), bar=float(s), off_in_bars=float((f - tv) / s) if s > 0 else None)
    return dict(chi2=float(sol.fun @ sol.fun), chi2_truth=float(rt @ rt), values=int(len(y)), unknowns=len(names),
                start_chi2=float(c0), shared=rows,
                size_pct=float(100 * (np.exp(thf.shared["scale"]) / np.exp(truth.shared["scale"]) - 1)),
                size_bar_pct=float(100 * cr["g:scale"]))


def play(pool, fid, log):
    from scipy.stats import qmc
    t0 = time.time()
    lo = np.array([RANGE[k][0] for k in SH]); hi = np.array([RANGE[k][1] for k in SH])
    span = hi - lo
    I, S7, model, truth, subs = _fake(fid)
    xt = np.array([truth.shared[k] for k in SH])
    rec = dict(fake=FAKES[fid], truth={k: float(v) for k, v in zip(SH, xt)},
               truth_tube_cm=float(TUBE_CM * np.exp(xt[0]) * np.exp(xt[1])), rounds=[])
    tr = dict(pool.imap_unordered(truth_task, [(fid, r) for r in range(len(ROUNDS))]))
    rec["truth_rounds"] = {ROUNDS[r][0]: tr[r] for r in sorted(tr)}
    log(f"fake {fid} ({FAKES[fid]['name']}): the truth's own misfit per round "
        + ", ".join(f"{ROUNDS[r][0]} {tr[r]['chi2_own']:.0f}/{tr[r]['bound']:.0f}" for r in sorted(tr)))
    sob = qmc.Sobol(len(SH), scramble=True, seed=100 + fid).random(N0)
    cands = {i: dict(x=lo + span * sob[i], parent=None, born=0, res={}) for i in range(N0)}
    rng = np.random.default_rng(300 + fid)

    def run(tasks):
        for cid, out in pool.imap_unordered(task, tasks, chunksize=2):
            cands[cid]["res"].update(out)

    def alive(r):
        return [i for i, c in cands.items() if all(c["res"].get(q, {}).get("ok") for q in range(r + 1))]

    for r in range(len(ROUNDS)):
        before = alive(r - 1) if r > 0 else list(cands)
        run([(fid, i, cands[i]["x"].tolist(), [r], None) for i in before])
        passed_first = len(alive(r))
        moved = moved_ok = 0
        if MODE == "refine":
            reached = [i for i in cands if r in cands[i]["res"] and all(cands[i]["res"].get(q, {}).get("ok")
                                                                        for q in range(r))]
            top = sorted(reached, key=lambda i: cands[i]["res"][r]["chi2"] / bound(cands[i]["res"][r]["n"]))[:M_REFINE]
            tasks = [(fid, i, cands[i]["x"].tolist(), list(range(r + 1)),
                      {q: cands[i]["res"][q]["warm"] for q in range(r + 1)}) for i in top]
            for pid, x2, out in pool.imap_unordered(refine, tasks):
                cid = len(cands)
                cands[cid] = dict(x=np.array(x2), parent=pid, born=r, refined=True, res=out)
                moved += 1; moved_ok += all(o["ok"] for o in out.values())
        surv = alive(r)
        made = 0
        while surv and len(surv) < N_KEEP and made < MAX_NEW:
            X = np.array([cands[i]["x"] for i in surv])
            sd = np.maximum(X.std(0) if len(surv) > 1 else 0 * span, 0.02 * span)
            batch = min(max(N_KEEP - len(surv), 24), MAX_NEW - made)
            tasks = []
            for _ in range(batch):
                p = surv[rng.integers(len(surv))]
                x = np.clip(cands[p]["x"] + rng.normal(0, 0.5 * sd), lo, hi)
                cid = len(cands)
                cands[cid] = dict(x=x, parent=p, born=r, res={})
                warms = {q: cands[p]["res"][q]["warm"] for q in range(r + 1)}
                tasks.append((fid, cid, x.tolist(), list(range(r + 1)), warms))
            run(tasks)
            made += batch
            surv = alive(r)
        sizes = np.array([TUBE_CM * np.exp(cands[i]["x"][0] + cands[i]["x"][1]) for i in surv]) if surv else np.array([])
        scl = np.array([np.exp(cands[i]["x"][0]) for i in surv]) if surv else np.array([])
        row = dict(round=ROUNDS[r][0], played=len(before), passed=passed_first, moved_downhill=moved,
                   moved_passed=moved_ok, new_made=made, alive=len(surv),
                   tube_cm=[float(sizes.min()), float(np.median(sizes)), float(sizes.max())] if surv else None,
                   size_x=[float(scl.min()), float(np.median(scl)), float(scl.max())] if surv else None,
                   ranges={k: [float(min(cands[i]["x"][j] for i in surv)), float(max(cands[i]["x"][j] for i in surv))]
                           for j, k in enumerate(SH)} if surv else None,
                   seconds=round(time.time() - t0))
        rec["rounds"].append(row)
        log(f"  round {ROUNDS[r][0]}: {len(before)} played, {passed_first} passed, {moved} moved downhill ({moved_ok} "
            f"then passed), {made} new made, {len(surv)} alive; "
            f"size x{row['size_x']} (truth x{np.exp(xt[0]):.3f}); {row['seconds']} s")
        if not surv:
            rec["ending"] = "none survived"
            return rec, cands
    # the whole clip: every round's misfit summed, the same bound
    surv = alive(len(ROUNDS) - 1)
    tot = {i: (sum(cands[i]["res"][q]["chi2"] for q in range(len(ROUNDS))),
               sum(cands[i]["res"][q]["n"] for q in range(len(ROUNDS)))) for i in surv}
    final = [i for i in surv if tot[i][0] <= bound(tot[i][1])]
    rec["whole_clip"] = dict(alive_before=len(surv), alive=len(final),
                             bound=float(bound(next(iter(tot.values()))[1])) if tot else None)
    if not final:
        rec["ending"] = "none survived the whole clip"
        return rec, cands
    X = np.array([cands[i]["x"] for i in final])
    rec["survivors"] = dict(n=len(final), ranges={k: [float(X[:, j].min()), float(X[:, j].max())] for j, k in enumerate(SH)},
                            truth_inside={k: bool(X[:, j].min() <= xt[j] <= X[:, j].max()) for j, k in enumerate(SH)},
                            size_pct_range=[float(100 * (np.exp(X[:, 0].min() - xt[0]) - 1)),
                                            float(100 * (np.exp(X[:, 0].max() - xt[0]) - 1))])
    best = min(final, key=lambda i: tot[i][0])
    rec["best"] = dict(id=best, x={k: float(v) for k, v in zip(SH, cands[best]["x"])}, chi2=float(tot[best][0]),
                       values=int(tot[best][1]))
    ff = pool.apply(final_fit, ((fid, cands[best]["x"].tolist(), {q: cands[best]["res"][q]["warm"] for q in range(len(ROUNDS))}),))
    rec["final_fit"] = ff
    rec["ending"] = "survivors"
    log(f"  whole clip: {len(final)} of {len(surv)} survive; truth inside every range: {all(rec['survivors']['truth_inside'].values())}; "
        f"final fit size {ff['size_pct']:+.2f} % (bar {ff['size_bar_pct']:.2f} %), misfit {ff['chi2']:.0f} (truth {ff['chi2_truth']:.0f}); "
        f"{round(time.time() - t0)} s")
    return rec, cands


def main(workers=4, fakes=None):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    path = OUT / "step7_game_lf.json"
    res = json.loads(path.read_text()) if path.exists() else {}
    res.update(N0=N0, keep=N_KEEP, max_new=MAX_NEW, rounds=[r[0] for r in ROUNDS],
               ranges={k: list(map(float, v)) for k, v in RANGE.items()})
    key = "fakes" if MODE == "fixed" else "fakes_refine"
    res.setdefault(key, {})
    res["refine_note"] = ("fakes_refine: option (a) as a test (not adopted): after each round the best "
                          f"{M_REFINE} candidates that reached it are moved downhill in their anatomy and every "
                          "played round's sounds, and join as new candidates")
    logf = open(ROOT / "out/onemouth/step7_game_lf.log", "a")

    def log(s):
        print(s, flush=True); logf.write(s + "\n"); logf.flush()
    with mp.get_context("spawn").Pool(workers) as pool:
        for fid in (fakes if fakes is not None else range(len(FAKES))):
            rec, cands = play(pool, fid, log)
            rec["mode"] = MODE
            res[key][FAKES[fid]["name"]] = rec
            path.write_text(json.dumps(res, indent=1, ensure_ascii=False))
            np.savez_compressed(ROOT / f"out/onemouth/step7_game_lf_{MODE}_cands{fid}.npz",
                                x=np.array([c["x"] for c in cands.values()]),
                                chi2=np.array([[c["res"].get(q, {}).get("chi2", np.nan) for q in range(len(ROUNDS))]
                                               for c in cands.values()]))


if __name__ == "__main__":
    w = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    fk = [int(a) for a in sys.argv[2].split(",")] if len(sys.argv) > 2 else None
    main(w, fk)
