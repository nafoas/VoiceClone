"""The leader's refine for a moving ũ (WORKPLAN Step 8, the climb: a mouth passes a rung only after its own checks,
the first of them "refined: its anatomy, folds, and every played sound's shape and movement moved downhill together").

step8_game.refine moved a still candidate's anatomy (8), folds (4) and shape (9) downhill, one slope at a time. Here
the shape carries its movements too (step8_move.MovingSound: push, lips, tongue, soft palate), and every slope of a
step is measured side by side on the pool (all four processors on the one mouth, Da Boss 12-24): each anatomy slope
is its own candidate (its own tube), so the frames of every slope, of every candidate, go out together
(flows_across). Every slope by the full pass, as before; the pitch guide (ONE_MOUTH_SPEED.md C, kept 12-24) predicts
where each slope's first run lands, as in step8_folds.full_lm.

    python scripts/onemouth/step8_refine_move.py check            (flows_across against flow, to the last bit)
    python scripts/onemouth/step8_refine_move.py fake_test        (the known-answer test on the loud fake)
    python scripts/onemouth/step8_refine_move.py climb <mode> <cid>  (the climb's round-1 result for this mouth)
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
import step8_folds as S  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"


def range_climb():
    """The anatomy's ranges for the refine (Da Boss 12-25, "Widen the ranges", after mouth 18's refine reached the
    shortest tube and the largest sinuses allowed): Step 7.2's ranges (step7_game_lf.RANGE, the search's own settings,
    not his) twice as wide in log about each centre. Every one is a factor on the template (lengths, areas, volumes,
    the walls' mass and loss) or the microphone's tilt, so the physics is the same at any of them. The starting mouths
    keep Step 7.2's spread."""
    from step7_game_lf import SH, RANGE
    out = {}
    for k in SH:
        lo, hi = RANGE[k]
        c, h = (lo + hi) / 2, (hi - lo) / 2
        out[k] = (c - 2 * h, c + 2 * h)
    return out


def fold_range_climb():
    """The folds' ranges for the refine (Da Boss 12-25, "Widen the ranges", taken to every range a refine reached:
    mouth 35's push reached the bottom of its range): their size, push and damping twice as wide in log about each
    centre; the rest gap 0-0.08 (folds closed at rest are left out: a regime the folds have not been tested in)."""
    lo, hi = S.F_LO.copy(), S.F_HI.copy()
    for i in (0, 1, 3):
        c, h = (S.F_LO[i] + S.F_HI[i]) / 2, (S.F_HI[i] - S.F_LO[i]) / 2
        lo[i], hi[i] = c - 2 * h, c + 2 * h
    hi[2] = 2 * S.F_HI[2]
    return lo, hi


def x_range_climb(snd):
    """The shape's and movements' ranges for the refine: the movements twice as wide (mouth 35's tongue reached the end
    of its range); the shape's widths and soft palate as before (0.05-20x the template's areas; wider, a region would
    be wide enough for the tube's one-dimensional sound to fail within his band: brought to Da Boss)."""
    import step8_move as MV
    lo = np.r_[S.X_LO, sum((MV.MOVES[m]["lo"] for m in snd.moves), [])] * np.r_[np.ones(9), np.full(snd.nm, 2.0)]
    hi = np.r_[S.X_HI, sum((MV.MOVES[m]["hi"] for m in snd.moves), [])] * np.r_[np.ones(9), np.full(snd.nm, 2.0)]
    return lo, hi


def flows_across(items, fs=S.FS_SEARCH):
    """items: [(snd, x, F, start, shift, aim_start)], the sounds possibly different candidates. With the pool, every
    frame of every item side by side; each item's answer is what snd.flow_many([(x, F)], fs, start, [shift],
    aim_start)[0] gives (the same tasks, so the same to the last bit, checked by check()). Every item's start is set
    before any guide learns from these runs, as flow_many does for its points. Returns (answers, each item's frame
    infos)."""
    if S.POOL is None:
        out, infos = [], []
        for snd, x, F, start, sh, aim in items:
            out.append(snd.flow_many([(x, F)], fs, start=start, shifts=[sh], aim_start=aim)[0])
            infos.append(snd.last_infos[0])
        return out, infos
    t0 = time.time()
    kd, need, rows = {}, {}, []
    for snd, x, F, start, sh, aim in items:
        if not hasattr(snd, "_kc"):
            snd._kc = {}
        row = []
        for j in range(len(snd.frames)):
            th, key, fac = snd.frame_inputs(x, j)
            k = (id(snd), (fs,) + key)
            if k not in kd:
                if k[1] in snd._kc:
                    kd[k] = snd._kc[k[1]]
                elif k not in need:
                    need[k] = (snd, th)
            row.append((k, fac))
        rows.append(row)
    if need:
        built = S.POOL.kernels([(th, snd.shape, fs) for snd, th in need.values()])
        for (k, (snd, th)), kern in zip(need.items(), built):
            kd[k] = kern
            if len(snd._kc) > 256:
                snd._kc.clear()
            snd._kc[k[1]] = kern
    tasks, starts = [], []
    for (snd, x, F, start, sh, aim), row in zip(items, rows):
        prev = start if start is not None else snd.states.get(fs)
        s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
        st_p = snd._starts(F, prev, fs, sh, aim); starts.append(st_p)
        for sj, fr, (k, fac) in zip(st_p, snd.frames, row):
            tasks.append((s_f, S.PS0 * push * fac, kd[k], sj["stiff"], zeta, dx0, sj["state"], float(fr["f0"]),
                          int(fr["k"].max()), fs, sj["alpha"]))
    res = S.POOL.frames(tasks)
    out, infos_all, pos = [], [], 0
    for (snd, x, F, start, sh, aim), st_p in zip(items, starts):
        nf = len(snd.frames); rs = res[pos:pos + nf]; pos += nf
        snd.runs += sum(r["runs"] for r in rs if r is not None)
        if any(r is None for r in rs):
            out.append(None); infos_all.append(None)
            continue
        s_f = float(np.exp(F[0]))
        out.append((np.concatenate([r[S.LKEY][fr["k"] - 1] for r, fr in zip(rs, snd.frames)]),
                    [(r["state"], r["stiff"], s_f, r["f0"], fs) for r in rs]))
        infos = [dict(sj, used=sj["stiff"], f0_first=r["f0_first"], trace=r["trace"], runs=r["runs"])
                 for sj, r in zip(st_p, rs)]
        snd._learn(infos, fs, False)
        infos_all.append(infos)
        snd.flow_evals += 1
    dt = (time.time() - t0) / max(len(items), 1)
    for snd, *_ in items:
        snd.t_flow += dt
    return out, infos_all


class Mouth:
    """One mouth's moving ũ at any anatomy near it: a MovingSound per anatomy (kept while used), all sharing one
    pitch guide (how each frame's pitch follows its stiffness is the folds' own, the same for a slightly other tube)."""

    def __init__(self, mode, moves):
        import step8_game as G
        self.mode, self.moves = mode, tuple(moves)
        self.model, self.th = G._model(mode)
        self.guide = S.PitchGuide()
        self._snd = {}

    def sound(self, anat):
        import step8_move as MV
        from step7_game_lf import SH
        key = tuple(float(v) for v in anat)
        if key not in self._snd:
            if len(self._snd) > 48:
                self._snd.clear()
            t = self.th.copy()
            for k, v in zip(SH, anat):
                t.shared[k] = float(v)
            snd = MV.MovingSound(self.model, t, "6", S.widened(self.model, "6"), S.stiff_start(self.model, "6"),
                                 moves=self.moves)
            snd.guide = self.guide
            snd.F_lo, snd.F_hi = fold_range_climb()          # the refine's ranges, the polish's too (full_lm)
            snd.x_lo, snd.x_hi = x_range_climb(snd)
            self._snd[key] = snd
        return self._snd[key]


def refine_move(mouth, anat, F, x, states, iters=24, fs=S.FS_SEARCH, tol=0.003, log=None, checkpoint=None,
                lam0=1.0):
    """Levenberg-Marquardt on the anatomy (8), the folds (4), the shape (9) and its movements together, every slope
    by the full pass (one-sided steps, warm from the current point), as step8_game.refine and step8_folds.full_lm.
    Returns the best point (its flow, settled folds, misfit at the search's rate)."""
    import step8_game as G
    from step7_game_lf import SH
    RANGE = range_climb()
    snd0 = mouth.sound(anat)
    nx = snd0.nx
    F_lo, F_hi = fold_range_climb()
    x_lo, x_hi = x_range_climb(snd0)
    lo = np.r_[[RANGE[k][0] for k in SH], F_lo, x_lo]
    hi = np.r_[[RANGE[k][1] for k in SH], F_hi, x_hi]
    steps = np.r_[G.A_STEP, S.F_STEP_FINE, snd0.x_step]
    keys = [("anat", i) for i in range(8)] + list(range(4 + nx))      # the guide's slope names (full_lm's for F, x)
    guide = mouth.guide if S.GUIDE else None

    def point(z, r):
        snd = mouth.sound(z[:8])
        res, g = snd.resid(r[0], z[12:])
        return dict(ok=True, z=z.copy(), chi2=float(res @ res), gain=g, L=r[0], states=r[1], res=res)

    z0 = np.r_[anat, F, x].astype(float)
    (r0,), _ = flows_across([(snd0, z0[12:], z0[8:12], states, None, False)], fs)
    if r0 is None:
        return dict(ok=False)
    cur = point(z0, r0)
    hist = [cur["chi2"]]
    lam, need, small = lam0, True, 0
    n = len(z0)
    for it in range(iters):
        zc = cur["z"]
        if need:
            items, hs = [], []
            for j in range(n):
                z = zc.copy(); h = steps[j] if z[j] + steps[j] <= hi[j] else -steps[j]
                z[j] += h; hs.append(h)
                sh = None if guide is None else guide.col_pred(fs, keys[j], h)
                items.append((mouth.sound(z[:8]), z[12:], z[8:12], cur["states"], sh, guide is not None))
            rs, infs = flows_across(items, fs)
            if guide is not None:
                for j, h, inf in zip(range(n), hs, infs):
                    guide.learn_col(fs, keys[j], h, inf)
            J = np.zeros((len(cur["res"]), n))
            for j, (r, h, it_) in enumerate(zip(rs, hs, items)):
                J[:, j] = 0.0 if r is None else (it_[0].resid(r[0], it_[1])[0] - cur["res"]) / h
            D = steps * 3
            Js = J * D; g = Js.T @ cur["res"]; A = Js.T @ Js
            need = False
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = np.clip(zc + stp, lo, hi)
        sh = None if guide is None else guide.step_pred(fs, {keys[j]: float(z[j] - zc[j]) for j in range(n)})
        (r,), _ = flows_across([(mouth.sound(z[:8]), z[12:], z[8:12], cur["states"], sh, False)], fs)
        c = np.inf
        if r is not None:
            p = point(z, r); c = p["chi2"]
        if log:
            log(f"   refine {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f})")
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            cur = p; lam = max(lam / 3, 1e-3); need = True; hist.append(c)
            if checkpoint is not None:
                checkpoint(cur, lam, it)
            small = small + 1 if rel < tol else 0
            if small >= 2:
                break
        else:
            lam *= 4
            if lam > 1e4:
                break
    cur["hist"] = hist
    return cur


def refine_and_judge(mode, cid, anat, F, x, states, moves, iters=60, log=print, ckpt=None):
    """The refine, resumable from its last accepted step (ckpt: a pickle path), then judged at 176.4 kHz from its
    settled folds (with step8_game.judge_polish's polish near the line)."""
    import step8_game as G
    from step7_game_lf import TUBE_CM, bound
    t0 = time.time()
    mouth = Mouth(mode, moves)
    lam0, start = 1.0, dict(anat=np.asarray(anat, float), F=np.asarray(F, float), x=np.asarray(x, float),
                           states=states)
    if ckpt is not None and Path(ckpt).exists():
        c = pickle.loads(Path(ckpt).read_bytes())
        start = dict(anat=c["z"][:8], F=c["z"][8:12], x=c["z"][12:], states=c["states"]); lam0 = c["lam"]
        log(f"   resumed from its last accepted step ({c['chi2']:.1f})")

    def checkpoint(cur, lam, it):
        if ckpt is not None:
            Path(ckpt).write_bytes(pickle.dumps(dict(z=cur["z"], states=cur["states"], chi2=cur["chi2"], lam=lam)))

    cur = refine_move(mouth, start["anat"], start["F"], start["x"], start["states"], iters=iters, log=log,
                      checkpoint=checkpoint, lam0=lam0)
    if not cur.get("ok"):
        return dict(cid=cid, ok=False)
    a = cur["z"][:8]
    snd = mouth.sound(a)
    n = len(snd.y); bnd = float(bound(n))
    pt = dict(F=cur["z"][8:12], x=cur["z"][12:], states=cur["states"], chi2=cur["chi2"])
    J, pt, pol = G.judge_polish(snd, pt, bnd)
    chi2 = J.get("chi2") if J.get("ok") else None
    rng = range_climb()
    from step7_game_lf import SH
    edges = [k for k, v in zip(SH, a) if v <= rng[k][0] + 1e-9 or v >= rng[k][1] - 1e-9]
    F_lo, F_hi = fold_range_climb(); x_lo, x_hi = x_range_climb(snd)
    Fz, xz = np.asarray(pt["F"], float), np.asarray(pt["x"], float)
    names = ["fold_size", "push", "rest_gap", "damping"]
    edges += [n_ for n_, v, l_, h_ in zip(names, Fz, F_lo, F_hi) if v <= l_ + 1e-9 or v >= h_ - 1e-9]
    xn = [f"width_{i + 1}" for i in range(8)] + ["velum"] + [f"move_{m}" for m in moves]
    edges += [n_ for n_, v, l_, h_ in zip(xn, xz, x_lo, x_hi) if v <= l_ + 1e-9 or v >= h_ - 1e-9]
    from step7_game_lf import RANGE as R72
    past = [k for k, v in zip(SH, a) if v < R72[k][0] or v > R72[k][1]]     # outside Step 7.2's ranges (recorded)
    return dict(cid=cid, ok=True, anat=a.tolist(), F=np.asarray(pt["F"]).tolist(), x=np.asarray(pt["x"]).tolist(),
                ranges="wide (12-25): anatomy, folds, movements", iters=iters, at_range_edges=edges, past_step72_ranges=past, moves=list(moves), tube_cm=float(TUBE_CM * np.exp(a[0])), hist=cur["hist"],
                chi2_search=cur["chi2"], chi2=chi2, n=n, bound=bnd, within_bound=bool(chi2 is not None and chi2 <= bnd),
                polished=pol, judge={k: v for k, v in J.items() if k != "L"}, states=pt["states"],
                seconds=round(time.time() - t0))


def check():
    """flows_across against flow, to the last bit: fresh sounds (fresh guides) each way; one item per sound (against
    flow), and several items of one sound (against flow_many), on his ũ with the four movements, mouth 18's still fit."""
    import step8_game as G
    S.use_pool(4)
    raw = json.loads((SCR / "step8_game_raw/his_18.json").read_text())
    st = pickle.loads((SCR / "step8_game_raw/his_18_states.pkl").read_bytes())
    anat = np.array(raw["anat"]); F = np.array(raw["search"]["F"])
    x = np.r_[raw["search"]["x"], 0.05, 0.1, -0.1, 0.03]
    moves = ("push", "lips", "tongue", "velum")
    a2 = anat.copy(); a2[2] += G.A_STEP[2]
    F2 = F.copy(); F2[1] += 0.01
    x2 = x.copy(); x2[10] += 0.03
    pts = [(anat, x, F), (a2, x, F), (anat, x, F2), (anat, x2, F)]
    t0 = time.time()
    one = []
    for a, xx, FF in pts:
        snd = Mouth("his", moves).sound(a)
        one.append(snd.flow(xx, FF, keep=False, start=st))
    t1 = time.time()
    m = Mouth("his", moves)
    many, _ = flows_across([(m.sound(a), xx, FF, st, None, False) for a, xx, FF in pts])
    t2 = time.time()
    same1 = [bool(np.array_equal(p[0], q[0])) and all(sa[1:] == sb[1:] for sa, sb in zip(p[1], q[1]))
             for p, q in zip(one, many)]          # the levels, and each frame's settled stiffness and pitch
    # several items of one sound, against flow_many on a fresh sound with the same points
    sm = Mouth("his", moves).sound(anat)
    fm = sm.flow_many([(x, F), (x, F2), (x2, F)], start=st)
    m2 = Mouth("his", moves); s2 = m2.sound(anat)
    fa, _ = flows_across([(s2, x, F, st, None, False), (s2, x, F2, st, None, False), (s2, x2, F, st, None, False)])
    same2 = [bool(np.array_equal(p[0], q[0])) for p, q in zip(fm, fa)]
    out = dict(one_item_per_sound_vs_flow=same1, several_items_one_sound_vs_flow_many=same2,
               seconds_one_by_one=round(t1 - t0, 1), seconds_side_by_side=round(t2 - t1, 1))
    print(json.dumps(out), flush=True)
    (OUT / "step8_refine_move_check.json").write_text(json.dumps(out, indent=1))
    S.POOL.close()


def fake_test(iters=16):
    """The known-answer test: the loud fake's true mouth, its anatomy and folds moved off (size +5 %, length +3 %, the
    walls, nose and nostrils by 0.15, the push +10 %), the four movements free; refined from there. It should come
    back near the truth, to a misfit near the truth's own."""
    import step8_game as G
    from step7_game_lf import SH
    S.use_pool(4)
    z = np.load(G.FAKE)
    moves = ("push", "lips", "tongue", "velum")
    a_true, F_true = np.array(z["anat"], float), np.array(z["F_true"], float)
    x_true = np.r_[z["x_true"], np.zeros(4)]
    off = np.zeros(8); off[0] = np.log(1.05); off[1] = np.log(1.03); off[2:6] = [0.15, -0.15, 0.15, -0.15]
    a0 = a_true + off; F0 = F_true.copy(); F0[1] += np.log(1.1)
    lg = lambda s_: print(time.strftime("%H:%M ") + s_, flush=True)  # noqa: E731
    m = Mouth("fake", moves)
    (rt,), _ = flows_across([(m.sound(a_true), x_true, F_true, None, None, False)])
    c_true = float(np.sum(m.sound(a_true).resid(rt[0], x_true)[0] ** 2))
    lg(f"the truth's own misfit at the search's rate: {c_true:.1f}")
    t0 = time.time()
    cur = refine_move(m, a0, F0, x_true, None, iters=iters, log=lg)
    a1 = cur["z"][:8]
    out = dict(truth_chi2=c_true, start_chi2=cur["hist"][0], end_chi2=cur["chi2"], hist=cur["hist"],
               anat_off_start=dict(zip(SH, off.tolist())), anat_off_end=dict(zip(SH, (a1 - a_true).tolist())),
               F_end_minus_truth=(cur["z"][8:12] - F_true).tolist(), moves_end=cur["z"][21:].tolist(),
               seconds=round(time.time() - t0))
    print(json.dumps(out), flush=True)
    (OUT / "step8_refine_move_fake_test.json").write_text(json.dumps(out, indent=1))
    S.POOL.close()


if __name__ == "__main__":
    if sys.argv[1] == "check":
        check()
    elif sys.argv[1] == "fake_test":
        fake_test()
    elif sys.argv[1] == "climb":
        mode, cid = sys.argv[2], int(sys.argv[3])
        S.use_pool(4)
        r1 = {json.loads(l)["cid"]: json.loads(l) for l in open(SCR / f"step8_climb_{mode}.jsonl") if l.strip()}[cid]
        st = pickle.loads((SCR / f"step8_climb_raw/{mode}_r1_{cid}_states.pkl").read_bytes())
        ck = SCR / f"step8_climb_raw/{mode}_r1_{cid}_refine_ckpt.pkl"
        lg = lambda s: print(time.strftime("%H:%M ") + s, flush=True)  # noqa: E731
        r = refine_and_judge(mode, cid, r1["anat"], r1["F"], r1["x"], st, ("push", "lips", "tongue", "velum"),
                             log=lg, ckpt=ck)
        stt = r.pop("states", None)
        if stt is not None:
            (SCR / f"step8_climb_raw/{mode}_r1_{cid}_refined_states.pkl").write_bytes(pickle.dumps(stt))
        (OUT / f"step8_climb_{mode}_refine_{cid}.json").write_text(json.dumps(r, indent=1, default=float))
        print(json.dumps({k: v for k, v in r.items() if k not in ("judge",)}, default=float), flush=True)
        S.POOL.close()
