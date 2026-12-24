"""Movement within a sound, tested on fakes first (Da Boss 12-24, "Build the movement").

Fakes (the round-1 fake's true anatomy, folds and ũ shape; 64-point folds at 176.4 kHz; noise at his plain bars):
  fake       the round-1 fake: nothing moves;
  movefake   the same mouth, but across the ũ the lips open (+0.6 in log area), the soft palate lowers (+0.08 cm^2)
             and the air push rises (+0.2 in log pressure);
  still1/2   the round-1 fake's sound with two other noise draws (how much a needless movement wins by chance).
For each: the still fit on every other frame (0, 2, 4, 6) from the game's start (the ledger's folds, the template's
shape), then each movement added alone from there; every fit judged on the frames between (1, 3, 5).
    python scripts/onemouth/step8_move_test.py stage1|stage2 [workers]"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import copy, json, pickle, sys, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SCR = ROOT / "out/onemouth"; OUT = ROOT / "analysis/onemouth"
MF = SCR / "step8_move_fake.npz"
M_TRUE = dict(lips=0.6, velum=0.08, push=0.2)
FIT, TEST = [0, 2, 4, 6], [1, 3, 5]
GRAINS = ["push", "lips", "tongue", "velum", "all"]
FAKES = ["fake", "movefake", "still1", "still2"]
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
    if mode == "movefake":
        y = np.load(MF)["y"]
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


def make_movefake():
    import step8_folds as S
    import step8_game as G
    z = np.load(G.FAKE)
    moves = ("push", "lips", "velum")
    snd = sound_for("fake", z["anat"], moves)
    x = np.r_[z["x_true"], M_TRUE["push"], M_TRUE["lips"], M_TRUE["velum"]]
    r = snd.flow(x, z["F_true"], S.FS_JUDGE)
    r = snd.flow(x, z["F_true"], S.FS_JUDGE, start=r[1])
    p = r[0] + snd.tube_db(x) + snd.mic
    y = p + np.random.default_rng(6011).normal(0, 1, len(p)) * snd.sig
    res, g = snd.resid(r[0], x)
    own = float(np.sum(((p + g - y) / snd.sig_w) ** 2))
    np.savez(MF, y=y, x=x, moves=np.array(moves), F_true=z["F_true"], anat=z["anat"], L=r[0], own=own)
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
    (SCR / f"step8_move_{mode}_still_states.pkl").write_bytes(pickle.dumps(st))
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
    st = pickle.loads((SCR / f"step8_move_{mode}_still_states.pkl").read_bytes())
    snd = sound_for(mode, z["anat"], (grain,), idx=FIT)
    cur = MV.fit(snd, still["F"], still["x"], states=st)
    if not cur.get("ok"):
        return dict(mode=mode, grain=grain, ok=False)
    test = sound_for(mode, z["anat"], (grain,), idx=TEST)
    c_test = MV.predict(test, cur["F"], cur["x"], MV.nearest_states(cur["states"], FIT, TEST))
    return dict(mode=mode, grain=grain, ok=True, F=cur["F"].tolist(), x=cur["x"].tolist(), move=cur["x"][9:].tolist(),
                chi2_fit_start=cur["chi2_start"], chi2_fit=cur["chi2"], chi2_test=c_test,
                seconds=round(time.time() - t0))


def run(fn, tasks, workers, jl):
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(fn, tasks):
            with open(jl, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in r.items()
                              if k not in ("x", "F")}), flush=True)


if __name__ == "__main__":
    what = sys.argv[1]; w = int(sys.argv[2]) if len(sys.argv) > 2 else 4
    jl = SCR / "step8_move_test.jsonl"
    done = {(r["mode"], r["grain"]) for r in map(json.loads, filter(str.strip, open(jl)))} if jl.exists() else set()
    if what == "stage1":
        if not MF.exists():
            print("movefake: the truth's own misfit", make_movefake(), flush=True)
        run(stage1_job, [m for m in FAKES if (m, "still") not in done], w, jl)
    elif what == "stage2":
        rows = {r["mode"]: r for r in map(json.loads, filter(str.strip, open(jl))) if r["grain"] == "still"}
        tasks = [(m, g, rows[m]) for m in FAKES for g in GRAINS if (m, g) not in done and m in rows]
        run(stage2_job, tasks, w, jl)
    rows = [json.loads(l) for l in open(jl) if l.strip()]
    (OUT / "step8_move_test.json").write_text(json.dumps(rows, indent=1))
