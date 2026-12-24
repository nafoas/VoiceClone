"""Movement within a sound, tested on fakes first (Da Boss 12-24, "Build the movement").

Fakes (the round-1 fake's true anatomy, folds and ũ shape; 64-point folds at 176.4 kHz; noise at his plain bars):
  fake       the round-1 fake: nothing moves;
  movefake   the same mouth, but across the ũ the lips open (+0.6 in log area), the soft palate lowers (+0.08 cm^2)
             and the air push rises (+0.2 in log pressure);
  still1/2   the round-1 fake's sound with two other noise draws (how much a needless movement wins by chance).
For each: the still fit on every other frame (0, 2, 4, 6) from the game's start (the ledger's folds, the template's
shape), then each movement added alone from there; every fit judged on the frames between (1, 3, 5).
    python scripts/onemouth/step8_move_test.py stage1|stage2|joint|forward [workers; 0 = one at a time on all four]
Since 12-24 the fakes and records carry "_loud" (each frame's loudness kept; STEP8_LOUD=0 for the first test's)."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import copy, json, pickle, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SCR = ROOT / "out/onemouth"; OUT = ROOT / "analysis/onemouth"
# Da Boss 12-24 ("yes"): the movement test redone on fakes remade with each frame's loudness kept (step8_folds.LOUD);
# their files and records carry "_loud", and the first test's stay as they were
LOUD = os.environ.get("STEP8_LOUD", "1") == "1"
TAG = "_loud" if LOUD else ""
MF = SCR / f"step8_move_fake{TAG}.npz"
M_TRUE = dict(lips=0.6, velum=0.08, push=0.2)
# a movement his ũ's size (his 5th harmonic moves 15 dB; the soft palate closing 0.15 cm^2 moves the fake's 3rd-4th
# harmonics 14 dB): the soft palate closes, the lips open, the push rises
MF2 = SCR / f"step8_move_fake2{TAG}.npz"
M_TRUE2 = dict(push=0.2, lips=0.6, velum=-0.1)
MOVEFAKES = {"movefake": (MF, M_TRUE, 6011), "movefake2": (MF2, M_TRUE2, 6012)}
FIT, TEST = [0, 2, 4, 6], [1, 3, 5]
GRAINS = ["none", "push", "lips", "tongue", "velum", "all"]   # none: the still fit given the same further steps
PHYS = ["push", "lips", "tongue", "velum"]
FAKES = ["fake", "movefake", "still1", "still2", "movefake2"]
NOISE = dict(still1=6101, still2=6102)
_W = {}


def model_for(mode):
    import step8_folds as S
    import step8_game as G
    if mode in ("fake", "his"):
        return G._model(mode)
    if mode in _W:
        return _W[mode]
    model, th = S._setup()
    model = copy.copy(model); model.data = copy.deepcopy(model.data)
    if mode in MOVEFAKES:
        y = np.load(MOVEFAKES[mode][0])["y"]
    else:
        z = np.load(G.FAKE)
        mf, _ = G._model("fake")
        snd = sound_for("fake", z["anat"], ())
        p = z["L_true"] + snd.tube_db(z["x_true"]) + snd.mic
        y = p + np.random.default_rng(NOISE[mode]).normal(0, 1, len(p)) * snd.sig
    i = 0
    for fr in model.data[G.ST]["frames"]:
        n = len(fr["k"]); fr["level"] = y[i:i + n]; i += n
    _W[mode] = (model, th)
    return _W[mode]


def sound_for(mode, anat, moves, idx=None):
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    from step7_game_lf import SH
    model, th = model_for(mode)
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    return MV.MovingSound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST), idx=idx, moves=moves)


def make_movefake(mode="movefake"):
    import step8_folds as S
    import step8_game as G
    MFx, MT, seed = MOVEFAKES[mode]
    z = np.load(G.FAKE)
    moves = ("push", "lips", "velum")
    snd = sound_for("fake", z["anat"], moves)
    x = np.r_[z["x_true"], MT["push"], MT["lips"], MT["velum"]]
    r = snd.flow(x, z["F_true"], S.FS_JUDGE)
    r = snd.flow(x, z["F_true"], S.FS_JUDGE, start=r[1])
    p = r[0] + snd.tube_db(x) + snd.mic
    y = p + np.random.default_rng(seed).normal(0, 1, len(p)) * snd.sig
    w = 1 / snd.sig_w ** 2                       # the truth's own score against its own levels (step8_game.make_fake)
    g = float(np.sum(w * (y - p)) / np.sum(w))
    own = float(np.sum(((p + g - y) / snd.sig_w) ** 2))
    np.savez(MFx, y=y, x=x, moves=np.array(moves), F_true=z["F_true"], anat=z["anat"], L=r[0], own=own)
    return own


def stage1_job(mode):
    import step8_folds as S
    import step8_game as G
    z = np.load(G.FAKE)
    t0 = time.time()
    snd = sound_for(mode, z["anat"], (), idx=FIT)
    x0 = np.r_[np.zeros(8), model_for(mode)[1].shapes["6_ũ"]["velum"]]
    r = S.search(snd, x0, starts=[G.start_folds(z["anat"]), S.F_LEDGER.copy()])
    st = r.pop("states", None)
    (SCR / f"step8_move_{mode}_still_states{TAG}.pkl").write_bytes(pickle.dumps(st))
    test = sound_for(mode, z["anat"], (), idx=TEST)
    import step8_move as MV
    c_test = MV.predict(test, np.array(r["F"]), np.array(r["x"]), MV.nearest_states(st, FIT, TEST)) if st else None
    return dict(mode=mode, grain="still", ok=bool(r.get("ok")), F=list(map(float, r["F"])), x=list(map(float, r["x"])),
                chi2_fit=r.get("chi2_search"), chi2_test=c_test, seconds=round(time.time() - t0))


def stage2_job(task):
    mode, grain, still = task
    import step8_game as G
    import step8_move as MV
    z = np.load(G.FAKE)
    t0 = time.time()
    st = pickle.loads((SCR / f"step8_move_{mode}_still_states{TAG}.pkl").read_bytes())
    moves = () if grain == "none" else (grain,)
    snd = sound_for(mode, z["anat"], moves, idx=FIT)
    cur = MV.fit(snd, still["F"], still["x"], states=st)
    if not cur.get("ok"):
        return dict(mode=mode, grain=grain, ok=False)
    test = sound_for(mode, z["anat"], moves, idx=TEST)
    c_test = MV.predict(test, cur["F"], cur["x"], MV.nearest_states(cur["states"], FIT, TEST))
    return dict(mode=mode, grain=grain, ok=True, F=cur["F"].tolist(), x=cur["x"].tolist(), move=cur["x"][9:].tolist(),
                chi2_fit_start=cur["chi2_start"], chi2_fit=cur["chi2"], chi2_test=c_test,
                seconds=round(time.time() - t0))


def stage3_job(task):
    """Movements `base` already kept, plus `grain`: fitted from the fit with `base` alone."""
    mode, base, grain, prev = task
    import step8_game as G
    import step8_move as MV
    z = np.load(G.FAKE)
    t0 = time.time()
    moves = tuple(base) + (grain,)
    snd = sound_for(mode, z["anat"], moves, idx=FIT)
    x0 = np.r_[prev["x"], np.zeros(MV.MOVES[grain]["n"])]
    st = pickle.loads((SCR / f"step8_move_{mode}_still_states{TAG}.pkl").read_bytes())
    cur = MV.fit(snd, prev["F"], x0, states=st)
    if not cur.get("ok"):
        return dict(mode=mode, grain="+".join(moves), ok=False)
    test = sound_for(mode, z["anat"], moves, idx=TEST)
    c_test = MV.predict(test, cur["F"], cur["x"], MV.nearest_states(cur["states"], FIT, TEST))
    return dict(mode=mode, grain="+".join(moves), ok=True, F=cur["F"].tolist(), x=cur["x"].tolist(),
                move=cur["x"][9:].tolist(), chi2_fit_start=cur["chi2_start"], chi2_fit=cur["chi2"], chi2_test=c_test,
                seconds=round(time.time() - t0))


JOINT = ["none", "push", "lips", "tongue", "velum", "push+lips+velum", "all"]


def joint_job(task):
    """The whole inner search (step8_folds.search: the game's starts, then downhill in folds, shape and movement
    together, 24 steps) on the fitted frames, with these movements free from the start; judged on the frames
    between. starts: 'game' (the game's own starting folds) or 'truth' (the fake's true folds; the search's reach
    set aside)."""
    mode, grain, starts = task
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    z = np.load(G.FAKE)
    t0 = time.time()
    moves = () if grain == "none" else tuple(grain.split("+"))
    snd = sound_for(mode, z["anat"], moves, idx=FIT)
    x0 = np.r_[np.zeros(8), model_for(mode)[1].shapes["6_ũ"]["velum"], np.zeros(snd.nm)]
    F0 = [G.start_folds(z["anat"]), S.F_LEDGER.copy()] if starts == "game" else [np.array(z["F_true"])]
    r = S.search(snd, x0, starts=F0, iters=24)
    nest = None
    if starts == "game":
        jj = SCR / f"step8_move_joint{TAG}.jsonl"
        R = {q["grain"]: q for q in map(json.loads, filter(str.strip, open(jj)))
             if q["mode"] == mode and q["starts"] == "game" and q.get("ok")} if jj.exists() else {}
        r, nest = MV.nest(snd, R, grain, r)
    if not r.get("ok"):
        return dict(mode=mode, grain=grain, starts=starts, ok=False, nest=nest)
    st = r.pop("states")
    test = sound_for(mode, z["anat"], moves, idx=TEST)
    c_test = MV.predict(test, np.array(r["F"]), np.array(r["x"]), MV.nearest_states(st, FIT, TEST))
    return dict(mode=mode, grain=grain, starts=starts, ok=True, F=r["F"], x=r["x"], move=r["x"][9:],
                chi2_fit=r["chi2_search"], chi2_test=c_test, judge_fit=r["judge"].get("chi2"), nest=nest,
                seconds=round(time.time() - t0))


def renest_job(task):
    """The nesting rule (step8_move.nest) on a joint row made without it: no new search, only the refit from the
    best-fitting subset, kept if it fits the fitted frames better."""
    mode, grain = task
    import step8_game as G
    import step8_move as MV
    t0 = time.time()
    jj = SCR / f"step8_move_joint{TAG}.jsonl"
    rows = [q for q in map(json.loads, filter(str.strip, open(jj))) if q["mode"] == mode and q["starts"] == "game"]
    R = {q["grain"]: q for q in rows if q.get("ok")}
    old = [q for q in rows if q["grain"] == grain][-1]
    z = np.load(G.FAKE)
    moves = () if grain == "none" else tuple(grain.split("+"))
    snd = sound_for(mode, z["anat"], moves, idx=FIT)
    r0 = dict(ok=bool(old.get("ok")), chi2_search=old.get("chi2_fit"), F=old.get("F"), x=old.get("x"))
    r, nest = MV.nest(snd, R, grain, r0)
    if nest is None or nest.get("used") != "nest":
        return dict(old, nest=nest or dict(used="search"), seconds=round(time.time() - t0))
    st = r.pop("states")
    test = sound_for(mode, z["anat"], moves, idx=TEST)
    c_test = MV.predict(test, np.array(r["F"]), np.array(r["x"]), MV.nearest_states(st, FIT, TEST))
    return dict(mode=mode, grain=grain, starts="game", ok=True, F=r["F"], x=r["x"], move=r["x"][9:],
                chi2_fit=r["chi2_search"], chi2_test=c_test, judge_fit=None, nest=nest,
                seconds=round(time.time() - t0))


def worse_than_subset(R):
    import step8_move as MV
    out = []
    for g, r in R.items():
        par = [R[k]["chi2_fit"] for k in MV.subsets(g) if k in R and R[k].get("ok")]
        if par and (not r.get("ok") or r["chi2_fit"] > min(par)) and MV.retry_nest(r):
            out.append(g)
    return out


def run(fn, tasks, workers, jl):
    """workers 0: one task at a time, all four processors on it (Da Boss 12-24, one mouth at a time; the speed
    audit's A); otherwise tasks side by side on that many processes (the first test's way)."""
    def write(r):
        with open(jl, "a") as fh:
            fh.write(json.dumps(r) + "\n")
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                          if k not in ("x", "F")}), flush=True)
    if workers == 0:
        import step8_folds as S
        S.use_pool(4)
        for t in tasks:
            write(fn(t))
        return
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(fn, tasks):
            write(r)


if __name__ == "__main__":
    what = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    jl = SCR / f"step8_move_test{TAG}.jsonl"
    done = {(r["mode"], r["grain"]) for r in map(json.loads, filter(str.strip, open(jl)))} if jl.exists() else set()
    if what == "make":            # the fakes (remade with each frame's loudness kept, 12-24): the round-1 fake, then the moving
        import step8_game as G
        if not G.FAKE.exists():
            f = G.make_fake()
            print(G.FAKE.name, ": the truth's own misfit", f["own"], flush=True)
        for mf, (path, _, _) in MOVEFAKES.items():
            if not path.exists():
                print(mf, ": the truth's own misfit", make_movefake(mf), flush=True)
        sys.exit(0)
    if what == "stage1":
        for mf, (path, _, _) in MOVEFAKES.items():
            if not path.exists():
                print(mf, ": the truth's own misfit", make_movefake(mf), flush=True)
        run(stage1_job, [m for m in FAKES if (m, "still") not in done], w, jl)
    elif what == "stage2":
        rows = {r["mode"]: r for r in map(json.loads, filter(str.strip, open(jl))) if r["grain"] == "still"}
        tasks = [(m, g, rows[m]) for m in FAKES for g in GRAINS if (m, g) not in done and m in rows]
        run(stage2_job, tasks, w, jl)
    elif what == "stage3":
        # for each fake: the single movement that predicts the held-back frames best, then each other on top
        rows = [r for r in map(json.loads, filter(str.strip, open(jl))) if r.get("ok")]
        tasks = []
        for m in FAKES:
            single = [r for r in rows if r["mode"] == m and r["grain"] in PHYS and r.get("chi2_test") is not None]
            if not single:
                continue
            b = min(single, key=lambda r: r["chi2_test"])
            for g in PHYS:
                key = "+".join((b["grain"], g))
                if g != b["grain"] and (m, key) not in done:
                    tasks.append((m, (b["grain"],), g, b))
        run(stage3_job, tasks, w, jl)
    elif what == "joint":
        jj = SCR / f"step8_move_joint{TAG}.jsonl"
        dj = {(r["mode"], r["grain"], r["starts"]) for r in map(json.loads, filter(str.strip, open(jj)))} \
            if jj.exists() else set()
        tasks = [(m, g, "truth") for m in ("movefake2",) for g in ("none", "velum", "push+lips+velum")]
        tasks += [(m, g, "game") for m in ("movefake2", "movefake", "fake", "still1", "still2") for g in JOINT]
        run(joint_job, [t for t in tasks if t not in dj], w, jj)
        rows = [json.loads(l) for l in open(jj) if l.strip()]
        (OUT / f"step8_move_joint{TAG}.json").write_text(json.dumps(rows, indent=1))
        sys.exit(0)
    elif what == "forward":
        # one at a time with the whole search, on every fake, level by level (the joint run's rows are level 0-1)
        import step8_move as MV
        jj = SCR / f"step8_move_joint{TAG}.jsonl"
        while True:
            rows = [json.loads(l) for l in open(jj) if l.strip()]
            tasks, ren = [], []
            for m in FAKES:
                R = {r["grain"]: r for r in rows if r["mode"] == m and r["starts"] == "game"}
                ren += [(m, g) for g in worse_than_subset(R)]
                R = {g: r for g, r in R.items() if r.get("ok")}
                if "none" not in R:
                    continue
                tasks += [(m, MV.key(s), "game") for s in MV.next_sets(R)]
            if ren:
                run(renest_job, ren, w, jj)
                continue
            if not tasks:
                break
            run(joint_job, tasks, w, jj)
        rows = [json.loads(l) for l in open(jj) if l.strip()]
        (OUT / f"step8_move_joint{TAG}.json").write_text(json.dumps(rows, indent=1))
        sys.exit(0)
    rows = [json.loads(l) for l in open(jl) if l.strip()]
    (OUT / f"step8_move_test{TAG}.json").write_text(json.dumps(rows, indent=1))
