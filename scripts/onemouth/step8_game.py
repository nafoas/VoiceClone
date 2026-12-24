"""WORKPLAN Step 8, round 1 (the ũ) with his real folds, in waves (Da Boss 12-22, "Approve both"):
  - the first wave: 256 starting mouths spread evenly (a scrambled Sobol set) over every size (tube 4-20 cm, even in
    log), the tube's length against the size (0.8-1.25x), the walls' mass and loss, the nose's and nostrils' width,
    the sinuses' volume (each 0.22-4.5x) and the microphone's tilt (+-6 dB per octave): Step 7.2's ranges;
  - each makes its own ũ: the 64-point folds (steady) against its own tube, folds and shape searched together with
    every slope from the full pass at 88.2 kHz (step8_folds.search), from the template's shape and folds scaled with
    its size; judged at 176.4 kHz on every value, in the widened bars;
  - eliminated if beyond the summed 3-sigma bound (n + 3 sqrt(2n));
  - then new candidates near the survivors (moved downhill in their anatomy).
The fake first (a known mouth made by the same folds, his frames, noise at his plain bars), then his clip.

    python scripts/onemouth/step8_game.py fake <workers>      -> analysis/onemouth/step8_game_fake_wave1.json
    python scripts/onemouth/step8_game.py his <workers>       -> analysis/onemouth/step8_game_his_wave1.json
"""
import json
import os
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
from step7_game_lf import SH, RANGE, TUBE_CM, bound  # noqa: E402
N0 = int(os.environ.get("GAME8_N0", 256))
ST = "6"
LOUD = os.environ.get("STEP8_LOUD", "1") == "1"            # as step8_folds.LOUD
FAKE = SCR / ("step8_game_fake_loud.npz" if LOUD else "step8_game_fake.npz")   # the fake remade with loudness kept
_W = {}


def make_fake(seed=11):
    """The truth: the template's size and length, walls, nose, nostrils, sinuses and microphone tilt drawn as Step
    7.2's first fake (N(0, 0.4); tilt N(0, 1.5)), its ũ 1.3 dB rms off the template's widths, folds 1.2x larger
    pushed 1.3x harder with a smaller rest gap and more damping (Step 8b's); made by the 64-point folds at 176.4 kHz
    from cold, at his frames' pitches; noise at his plain bars."""
    import step8_folds as S
    model, th = S._setup()
    rng = np.random.default_rng(seed)
    t = th.copy()
    t.shared["scale"] = 0.0; t.shared["length"] = 0.0
    for k in ("wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V"):
        t.shared[k] = float(rng.normal(0, 0.4))
    t.shared["mic_tilt"] = float(rng.normal(0, 1.5))
    x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
    snd = S.Sound(model, t, ST, S.widened(model, ST), S.stiff_start(model, ST))
    r = snd.flow(x_true, S.F_TRUE, S.FS_JUDGE)
    r = snd.flow(x_true, S.F_TRUE, S.FS_JUDGE)
    p = r[0] + snd.tube_db(x_true) + snd.mic
    y = p + np.random.default_rng(5000 + seed).normal(0, 1, len(p)) * snd.sig
    anat = np.array([t.shared[k] for k in SH])
    np.savez(FAKE, y=y, x_true=x_true, F_true=S.F_TRUE, anat=anat, L_true=r[0])
    # the truth's own score against the fake's own levels (its level fitted to them, as Sound.resid does; fitted to his
    # clip's levels, as before 12-24, it was right only while the flow was read re each frame's first harmonic)
    w = 1 / snd.sig_w ** 2
    g = float(np.sum(w * (y - p)) / np.sum(w))
    res_y = ((p + g - y) / snd.sig_w)
    return dict(y=y, anat=anat, own=float(res_y @ res_y))


MOVES4 = ("push", "lips", "tongue", "velum")      # Da Boss 12-24, "Replay with all four"
ITERS_MOVE = int(os.environ.get("GAME8_ITERS", 24))


def _model(mode):
    import copy
    import step8_folds as S
    if mode.endswith("move"):
        return _model(mode[:-4])
    if mode == "smoke":                      # a test of the moving replay on his clip, under its own file names
        return _model("his")
    if mode in _W:
        return _W[mode]
    model, th = S._setup()
    if mode == "fake":
        z = np.load(FAKE)
        model = copy.copy(model); model.data = copy.deepcopy(model.data)
        i = 0
        for fr in model.data[ST]["frames"]:
            n = len(fr["k"]); fr["level"] = z["y"][i:i + n]; i += n
    _W[mode] = (model, th)
    return _W[mode]


def start_folds(anat):
    """The ledger's folds, their size scaled with the candidate's (within the folds' range)."""
    import step8_folds as S
    F = S.F_LEDGER.copy()
    F[0] = float(np.clip(anat[SH.index("scale")], S.F_LO[0], S.F_HI[0]))
    return F


def candidate(task):
    mode, cid, anat = task
    import step8_folds as S
    t0 = time.time()
    model, th = _model(mode)
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    snd = S.Sound(model, t, ST, S.widened(model, ST), S.stiff_start(model, ST))
    x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]
    starts = [start_folds(anat)]
    if abs(starts[0][0] - S.F_LEDGER[0]) > 0.05:
        starts.append(S.F_LEDGER.copy())
    try:
        r = S.search(snd, x0, starts=starts, polish_bound=float(bound(len(snd.y))))
    except Exception as e:                       # a candidate whose folds break (recorded, not hidden)
        r = dict(ok=False, error=repr(e))
    raw = SCR / "step8_game_raw"; raw.mkdir(exist_ok=True)
    st = r.pop("states", None)
    if st is not None:                       # the folds as they settled in the search (refinement continues from them)
        import pickle
        (raw / f"{mode}_{cid}_states.pkl").write_bytes(pickle.dumps(st))
    (raw / f"{mode}_{cid}.json").write_text(json.dumps(dict(anat=[float(v) for v in anat], search=r), default=float))
    n = int(len(snd.y))
    J = r.get("judge") or {}
    chi2 = J.get("chi2") if r.get("ok") and J.get("ok") else None
    out = dict(cid=cid, anat=[float(v) for v in anat], tube_cm=float(TUBE_CM * np.exp(anat[0])), n=n,
               bound=float(bound(n)), chi2=chi2, survives=bool(chi2 is not None and chi2 <= bound(n)),
               seconds=round(time.time() - t0))
    out["search"] = {k: v for k, v in r.items() if k != "seconds"}
    return out


def judge_polish(snd, cur, bnd):
    """The judgement at 176.4 kHz from a point's settled folds, with step8_folds.search's polish near the line."""
    import step8_folds as S
    J, rj = snd.judge(np.asarray(cur["F"]), np.asarray(cur["x"]), start=cur["states"], give_flow=True)
    pol = None
    if J.get("ok") and J["chi2"] > bnd and (cur["chi2"] <= 1.5 * bnd or J["chi2"] <= 2 * bnd):
        r = rj                                     # the judge's own flow: the same inputs, not run twice
        if r is not None:
            res, g = snd.resid(r[0], np.asarray(cur["x"]))
            cj = dict(ok=True, F=np.asarray(cur["F"]), x=np.asarray(cur["x"]), chi2=float(res @ res), gain=g, L=r[0],
                      states=r[1], res=res)
            cj = S.full_lm(snd, cj, 4, fs=S.FS_JUDGE)
            Jp = snd.judge(cj["F"], cj["x"], start=cj["states"])
            pol = dict(before=J["chi2"], after=Jp.get("chi2"))
            if Jp.get("ok") and Jp["chi2"] < J["chi2"]:
                J = Jp; cur = dict(cur, F=cj["F"], x=cj["x"], states=cj["states"])
    return J, cur, pol


def candidate_move(task):
    """Round 1 replayed with movement (Da Boss 12-24): the candidate's still fit (round 1's, or played now), then
    (a) the whole search with the four movements free from the game's starts and (b) a fit continuing from the still
    result (it can only do at least as well as standing still); the better of the two by the judge decides."""
    mode, cid, anat = task
    import pickle
    import step8_folds as S
    import step8_move as MV
    t0 = time.time()
    base = mode[:-4]
    model, th = _model(base)
    raw = SCR / "step8_game_raw"; raw.mkdir(exist_ok=True)
    rs = raw / f"{base}_{cid}.json"
    if rs.exists() and np.allclose(json.loads(rs.read_text())["anat"], anat):
        still = json.loads(rs.read_text())["search"]; played_still = False
    else:                                          # played still now: round 1's own candidate (completes its record)
        r1 = candidate((base, cid, anat))
        with open(SCR / f"step8_game_{base}_wave1.jsonl", "a") as fh:
            fh.write(json.dumps(r1) + "\n")
        still = r1["search"]; played_still = True
    pst = raw / f"{base}_{cid}_states.pkl"
    st_still = pickle.loads(pst.read_bytes()) if pst.exists() else None
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    snd = MV.MovingSound(model, t, ST, S.widened(model, ST), S.stiff_start(model, ST), moves=MOVES4)
    n = int(len(snd.y)); bnd = float(bound(n))
    tries = {}
    # (a) the whole search, movement free from the start
    x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"], np.zeros(snd.nm)]
    starts = [start_folds(anat)]
    if abs(starts[0][0] - S.F_LEDGER[0]) > 0.05:
        starts.append(S.F_LEDGER.copy())
    try:
        ra = S.search(snd, x0, starts=starts, iters=ITERS_MOVE, polish_bound=bnd)
        if ra.get("ok") and (ra.get("judge") or {}).get("ok"):
            tries["search"] = dict(F=ra["F"], x=ra["x"], chi2_search=ra["chi2_search"], chi2=ra["judge"]["chi2"],
                                   judge=ra["judge"], polished=ra.get("polished"), states=ra["states"])
        else:
            tries["search"] = dict(failed=True, error=ra.get("error"))
    except Exception as e:
        tries["search"] = dict(failed=True, error=repr(e))
    # (b) continuing from the still result
    if still.get("ok"):
        try:
            cur = MV.fit(snd, np.array(still["F"]), np.r_[still["x"], np.zeros(snd.nm)], states=st_still,
                         iters=ITERS_MOVE)
            if cur.get("ok"):
                J, cur, pol = judge_polish(snd, cur, bnd)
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
    good = {k: v for k, v in tries.items() if not v.get("failed")}
    which = min(good, key=lambda k: good[k]["chi2"]) if good else None
    if which:
        (raw / f"{mode}_{cid}_states.pkl").write_bytes(pickle.dumps(good[which]["states"]))
    slim = {k: {q: w for q, w in v.items() if q != "states"} for k, v in tries.items()}
    (raw / f"{mode}_{cid}.json").write_text(json.dumps(dict(anat=[float(v) for v in anat], tries=slim,
                                                            which=which), default=float))
    chi2 = good[which]["chi2"] if which else None
    still_j = (still.get("judge") or {}).get("chi2") if still.get("ok") else None
    out = dict(cid=cid, anat=[float(v) for v in anat], tube_cm=float(TUBE_CM * np.exp(anat[0])), n=n, bound=bnd,
               chi2=chi2, survives=bool(chi2 is not None and chi2 <= bnd), which=which, chi2_still=still_j,
               chi2_tries={k: v.get("chi2") for k, v in tries.items()}, played_still=played_still,
               F=good[which]["F"] if which else None, x=good[which]["x"] if which else None,
               move=good[which]["x"][9:] if which else None, seconds=round(time.time() - t0))
    return out


A_STEP = np.array([0.01, 0.01, 0.05, 0.05, 0.05, 0.05, 0.05, 0.1])    # anatomy slopes' steps, in SH's order


def refine(task):
    """A candidate moved downhill in its anatomy (the 8 shared numbers), its folds (4) and its ũ's shape (9) together,
    every slope from the full pass (a change of anatomy changes the tube, so the folds' flow too); from its own
    round-1 result. Judged at 176.4 kHz."""
    mode, cid, anat, F, x, iters = task[:6]
    states0 = task[6] if len(task) > 6 else None   # the search's settled folds, if saved
    import step8_folds as S
    t0 = time.time()
    model, th = _model(mode)
    lo = np.r_[[RANGE[k][0] for k in SH], S.F_LO, S.X_LO]; hi = np.r_[[RANGE[k][1] for k in SH], S.F_HI, S.X_HI]
    steps = np.r_[A_STEP, S.F_STEP_FINE, S.X_STEP]
    sounds = {}

    def snd_for(a):
        key = tuple(np.round(a, 12))
        if key not in sounds:
            t = th.copy()
            for k, v in zip(SH, a):
                t.shared[k] = float(v)
            if len(sounds) > 40:
                sounds.clear()
            sounds[key] = S.Sound(model, t, ST, S.widened(model, ST), S.stiff_start(model, ST))
        return sounds[key]

    def point(z, start):
        a, Fz, xz = z[:8], z[8:12], z[12:]
        snd = snd_for(a)
        r = snd.flow(xz, Fz, keep=False, start=start)
        if r is None:
            return None
        res, g = snd.resid(r[0], xz)
        return dict(z=z.copy(), chi2=float(res @ res), res=res, states=r[1])

    z0 = np.r_[anat, F, x]
    cur = point(z0, states0) if states0 is not None else None
    if cur is None:
        cur = point(z0, None)
    kick = 1.0
    if cur is None:     # folds that keep going at their push but do not start from rest: started firmer, then settled
        for kick in (1.3, 1.6, 2.0):
            zk = z0.copy(); zk[9] += np.log(kick)
            pk = point(zk, None)
            if pk is not None:
                cur = point(z0, pk["states"])
                if cur is not None:
                    break
    if cur is None:
        return dict(cid=cid, ok=False)
    hist = [cur["chi2"]]
    lam = 1.0; need = True; small = 0
    for it in range(iters):
        if need:
            J = np.zeros((len(cur["res"]), len(z0)))
            for j in range(len(z0)):
                z = cur["z"].copy(); h = steps[j] if z[j] + steps[j] <= hi[j] else -steps[j]
                z[j] += h
                p = point(z, cur["states"])
                J[:, j] = 0.0 if p is None else (p["res"] - cur["res"]) / h
            D = steps * 3
            Js = J * D; g = Js.T @ cur["res"]; A = Js.T @ Js
            need = False
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        p = point(np.clip(cur["z"] + stp, lo, hi), cur["states"])
        c = np.inf if p is None else p["chi2"]
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            cur = p; lam = max(lam / 3, 1e-3); need = True; hist.append(c)
            small = small + 1 if rel < 0.003 else 0
            if small >= 2:
                break
        else:
            lam *= 4
            if lam > 1e4:
                break
    a, Fz, xz = cur["z"][:8], cur["z"][8:12], cur["z"][12:]
    Jd = snd_for(a).judge(Fz, xz, start=cur["states"])
    n = len(cur["res"])
    chi2 = Jd.get("chi2") if Jd.get("ok") else None
    return dict(cid=cid, ok=True, anat=a.tolist(), F=Fz.tolist(), x=xz.tolist(), tube_cm=float(TUBE_CM * np.exp(a[0])),
                hist=hist, chi2_search=cur["chi2"], chi2=chi2, n=n, bound=float(bound(n)),
                survives=bool(chi2 is not None and chi2 <= bound(n)), judge={k: v for k, v in Jd.items() if k != "L"},
                kick=kick, seconds=round(time.time() - t0))


def wave1(mode, workers):
    import multiprocessing as mp
    from scipy.stats import qmc
    jl = SCR / f"step8_game_{mode}_wave1.jsonl"
    head = {}
    if mode == "fake":
        if not FAKE.exists():
            f = make_fake()
            head = dict(truth_anat=f["anat"].tolist(), truth_own_chi2=f["own"])
        else:
            z = np.load(FAKE); head = dict(truth_anat=z["anat"].tolist())
    lo = np.array([RANGE[k][0] for k in SH]); hi = np.array([RANGE[k][1] for k in SH])
    U = qmc.Sobol(len(SH), scramble=True, seed=8).random(N0)
    X = lo + U * (hi - lo)
    done = set()
    if jl.exists():
        done = {json.loads(l)["cid"] for l in open(jl) if l.strip()}
    tasks = [(mode, i, X[i]) for i in range(N0) if i not in done]
    print(f"{mode}: {len(done)} done, {len(tasks)} to play", flush=True)
    t0 = time.time()
    fn = candidate_move if mode.endswith("move") else candidate
    with mp.get_context("spawn").Pool(workers) as pool:
        for k, r in enumerate(pool.imap_unordered(fn, tasks)):
            with open(jl, "a") as fh:
                fh.write(json.dumps(r) + "\n")
            print(f"{time.time() - t0:7.0f}s {k + 1}/{len(tasks)} cand {r['cid']} tube {r['tube_cm']:.1f} cm "
                  f"chi2 {r['chi2']} survives {r['survives']} ({r['seconds']} s)", flush=True)
            if (k + 1) % 8 == 0 or k + 1 == len(tasks):
                save(mode, head)
    save(mode, head)


def save(mode, head):
    jl = SCR / f"step8_game_{mode}_wave1.jsonl"
    rows = [json.loads(l) for l in open(jl) if l.strip()]
    rows.sort(key=lambda r: r["cid"])
    slim = [{k: v for k, v in r.items() if k not in ("starts",)} for r in rows]
    (OUT / f"step8_game_{mode}_wave1.json").write_text(json.dumps(dict(head, n0=N0, played=len(rows),
                                                                       survivors=sum(r["survives"] for r in rows),
                                                                       candidates=slim), indent=1))


if __name__ == "__main__":
    if sys.argv[1] in ("fake", "his", "fakemove", "hismove"):
        wave1(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 4)


def smoke(workers=4):
    """Before the wave: the truth's own anatomy as a candidate, the smallest and largest tubes, and one in between."""
    import multiprocessing as mp
    f = make_fake() if not FAKE.exists() else None
    z = np.load(FAKE)
    a = z["anat"]
    lo = np.array([RANGE[k][0] for k in SH]); hi = np.array([RANGE[k][1] for k in SH])
    small = a.copy(); small[0] = lo[0]
    big = a.copy(); big[0] = hi[0]
    mid = lo + 0.37 * (hi - lo)
    tasks = [("fake", -1, a), ("fake", -2, small), ("fake", -3, big), ("fake", -4, mid)]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(candidate, tasks)
    out = dict(truth_own=(f or {}).get("own"), runs=[{k: v for k, v in r.items() if k != "starts"} for r in res])
    (OUT / "step8_game_smoke.json").write_text(json.dumps(out, indent=1))
    for r in res:
        print("RESULT", r["cid"], round(r["tube_cm"], 1), "cm chi2", r["chi2"], "survives", r["survives"],
              r["seconds"], "s", r["search"].get("flow_evals"), "evals", r["search"].get("error", ""), flush=True)


if __name__ == "__main__" and sys.argv[1] == "smoke":
    smoke()
