"""The climb's rungs beyond the ũ (WORKPLAN Step 8, the climb, Da Boss 12-24): one mouth playing several sounds.

One mouth (ONE_MOUTH_PLAN 6.1: "a candidate is an anatomy: the mouth itself and his folds, shared by every sound;
each sound is a shape of that mouth, including what his folds do in it"):
  shared by every sound: the anatomy (8: size, length, walls, nose, nostrils, sinuses, microphone tilt) and the folds'
    own build (their size, and their damping: how lossy the tissue is);
  each sound's own (as plan 3.3, "what his folds do in each sound"): how hard the lungs push, how far apart the folds
    are held (the rest gap), the tube's shape (8 widths and the soft palate), and its movements across the sound
    (push, lips, tongue, soft palate, Da Boss 12-24); its pitch is his, frame by frame (the folds' stretch).
Each stretch of his clip is its own sound here: the four iː's are fitted each on its own, and the plan's check
(8.7, "the four iː's come out as the same shape") then compares them. Each stretch gets one overall level
(the measure decided 12-24: the flow in dB of itself, one overall level per sound).

A rung: its sounds' summed misfit at 176.4 kHz in the widened bars within its bound (n + 3 sqrt(2n), n its values).

    python scripts/onemouth/step8_rungs.py make_fake2          (round 2's fake: the loud fake's mouth saying four iː's)
"""
import copy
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
import step8_folds as S  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
RUNGS = {1: ["6"], 2: ["8", "11", "14", "17"]}       # the stretches of each rung (his clip's numbering)
MOVES4 = ("push", "lips", "tongue", "velum")
NS = 10                                              # shared: anatomy (8), log fold size, log fold damping
FAKE2 = SCR / "step8_round2_fake_loud.npz"
_W = {}


def model_for(mode):
    """His clip, or the fake: the loud round-1 fake's ũ and, once made, round 2's fake iː's."""
    import step8_game as G
    if mode != "fake":
        return G._model(mode)
    if "fake" not in _W:
        model, th = G._model("fake")
        model = copy.copy(model); model.data = copy.deepcopy(model.data)
        if FAKE2.exists():
            z = np.load(FAKE2)
            for st in RUNGS[2]:
                y = z[f"y_{st}"]; i = 0
                for fr in model.data[st]["frames"]:
                    n = len(fr["k"]); fr["level"] = y[i:i + n]; i += n
        _W["fake"] = (model, th)
    return _W["fake"]


class Climber:
    """One mouth's sounds, any anatomy near it: z = [anatomy 8, log fold size, log fold damping, then per stretch:
    log push, rest gap, shape 9, movements]. A MovingSound per (anatomy, stretch), kept while used; one pitch guide
    per stretch (its frames' own), shared across anatomies."""

    def __init__(self, mode, sts, moves=MOVES4):
        import step8_move as MV
        self.mode, self.sts, self.moves = mode, list(sts), tuple(moves)
        self.model, self.th = model_for(mode)
        self.guides = {st: S.PitchGuide() for st in self.sts}
        self._snd = {}
        nm = sum(MV.MOVES[m]["n"] for m in self.moves)
        self.np = 2 + 9 + nm
        self.n = NS + self.np * len(self.sts)
        from step7_game_lf import SH, RANGE
        import step8_game as G
        x_lo = np.r_[S.X_LO, sum((MV.MOVES[m]["lo"] for m in self.moves), [])]
        x_hi = np.r_[S.X_HI, sum((MV.MOVES[m]["hi"] for m in self.moves), [])]
        x_st = np.r_[S.X_STEP, sum((MV.MOVES[m]["step"] for m in self.moves), [])]
        p_lo = np.r_[S.F_LO[1], S.F_LO[2], x_lo]; p_hi = np.r_[S.F_HI[1], S.F_HI[2], x_hi]
        p_st = np.r_[S.F_STEP_FINE[1], S.F_STEP_FINE[2], x_st]
        self.lo = np.r_[[RANGE[k][0] for k in SH], S.F_LO[0], S.F_LO[3], np.tile(p_lo, len(self.sts))]
        self.hi = np.r_[[RANGE[k][1] for k in SH], S.F_HI[0], S.F_HI[3], np.tile(p_hi, len(self.sts))]
        self.steps = np.r_[G.A_STEP, S.F_STEP_FINE[0], S.F_STEP_FINE[3], np.tile(p_st, len(self.sts))]

    def sound(self, anat, st):
        import step8_move as MV
        from step7_game_lf import SH
        key = (tuple(float(v) for v in anat), st)
        if key not in self._snd:
            if len(self._snd) > 96:
                self._snd.clear()
            t = self.th.copy()
            for k, v in zip(SH, anat):
                t.shared[k] = float(v)
            snd = MV.MovingSound(self.model, t, st, S.widened(self.model, st), S.stiff_start(self.model, st),
                                 moves=self.moves)
            snd.guide = self.guides[st]
            self._snd[key] = snd
        return self._snd[key]

    def block(self, st):
        i = NS + self.np * self.sts.index(st)
        return list(range(i, i + self.np))

    def owner(self, j):
        return None if j < NS else self.sts[(j - NS) // self.np]

    def parts(self, z, st):
        """A stretch's fold settings (step8_folds' F: log size, log push, rest gap, log damping) and shape x."""
        b = self.block(st)
        p = z[b[0]:b[-1] + 1]
        return np.array([z[8], p[0], p[1], z[9]]), np.asarray(p[2:], float)

    def pack(self, anat, size, damp, per):
        """per: {stretch: (F, x)} (F's size and damping are the shared ones; its push and rest gap the sound's)."""
        z = np.r_[np.asarray(anat, float), size, damp, np.zeros(self.np * len(self.sts))]
        for st, (F, x) in per.items():
            b = self.block(st)
            z[b[0]:b[-1] + 1] = np.r_[F[1], F[2], np.asarray(x, float)]
        return z

    def affects(self, j):
        o = self.owner(j)
        return list(self.sts) if o is None else [o]


def _score(cl, z, st, r):
    snd = cl.sound(z[:8], st)
    F, x = cl.parts(z, st)
    res, g = snd.resid(r[0], x)
    return dict(res=res, chi2=float(res @ res), gain=g, L=r[0], states=r[1])


def flows(cl, z, sts, starts, fs=S.FS_SEARCH, shifts=None, aim=False):
    """The flows of these stretches at z, side by side on the pool: {stretch: scored flow or None}."""
    items = []
    for st in sts:
        F, x = cl.parts(z, st)
        items.append((cl.sound(z[:8], st), x, F, (starts or {}).get(st), (shifts or {}).get(st), aim))
    import step8_refine_move as RM
    rs, _ = RM.flows_across(items, fs)
    return {st: (None if r is None else _score(cl, z, st, r)) for st, r in zip(sts, rs)}


def start_point(cl, z, states=None, fs=S.FS_SEARCH):
    """The point z scored on all its stretches; a stretch silent from its start is started with a harder push
    (1.3, 1.6, 2x) and settled back at its own (as step8_move.fit)."""
    per = flows(cl, z, cl.sts, states, fs)
    kicks = {}
    for st in cl.sts:
        if per[st] is None and states and states.get(st) is not None:
            per[st] = flows(cl, z, [st], None, fs)[st]
        if per[st] is None:
            b = cl.block(st)
            for kick in (1.3, 1.6, 2.0):
                zk = z.copy(); zk[b[0]] += np.log(kick)
                rk = flows(cl, zk, [st], None, fs)[st]
                if rk is not None:
                    per[st] = flows(cl, z, [st], {st: rk["states"]}, fs)[st]
                    if per[st] is not None:
                        kicks[st] = kick
                        break
    if any(per[st] is None for st in cl.sts):
        return dict(ok=False, silent=[st for st in cl.sts if per[st] is None])
    return dict(ok=True, z=np.asarray(z, float).copy(), per=per, chi2=sum(p["chi2"] for p in per.values()),
                kicks=kicks)


def lm(cl, cur, free, iters=24, fs=S.FS_SEARCH, tol=0.003, lam0=1.0, log=None, checkpoint=None):
    """Levenberg-Marquardt on the unknowns `free` (indices of z), every slope by the full pass (one-sided, warm from
    the current point), each slope measured only on the stretches it changes; all of a step's slopes side by side
    on the pool. The pitch guide as step8_folds.full_lm (each stretch's own)."""
    import step8_refine_move as RM
    free = list(free)
    act = [st for st in cl.sts if any(st in cl.affects(j) for j in free)]
    offs = {}; o = 0
    for st in act:
        offs[st] = (o, o + len(cur["per"][st]["res"])); o += len(cur["per"][st]["res"])
    lam, need, small = lam0, True, 0
    guide_on = S.GUIDE
    hist = [cur["chi2"]]
    for it in range(iters):
        zc = cur["z"]
        if need:
            items, meta = [], []
            for c, j in enumerate(free):
                z = zc.copy(); h = cl.steps[j] if z[j] + cl.steps[j] <= cl.hi[j] else -cl.steps[j]
                z[j] += h
                for st in cl.affects(j):
                    F, x = cl.parts(z, st)
                    sh = cl.guides[st].col_pred(fs, j, h) if guide_on else None
                    items.append((cl.sound(z[:8], st), x, F, cur["per"][st]["states"], sh, guide_on))
                    meta.append((c, j, h, st))
            rs, infs = RM.flows_across(items, fs)
            J = np.zeros((o, len(free)))
            for (c, j, h, st), r, inf, it_ in zip(meta, rs, infs, items):
                if guide_on:
                    cl.guides[st].learn_col(fs, j, h, inf)
                if r is not None:
                    a, b = offs[st]
                    J[a:b, c] = (it_[0].resid(r[0], it_[1])[0] - cur["per"][st]["res"]) / h
            res = np.concatenate([cur["per"][st]["res"] for st in act])
            D = cl.steps[free] * 3
            Js = J * D; g = Js.T @ res; A = Js.T @ Js
            need = False
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = zc.copy(); z[free] = np.clip(zc[free] + stp, cl.lo[free], cl.hi[free])
        moved = [j for j in free if z[j] != zc[j]]
        sts = sorted({st for j in moved for st in cl.affects(j)}, key=cl.sts.index)
        shifts = None
        if guide_on:
            shifts = {st: cl.guides[st].step_pred(fs, {j: float(z[j] - zc[j]) for j in moved if st in cl.affects(j)})
                      for st in sts}
        new = flows(cl, z, sts, {st: cur["per"][st]["states"] for st in sts}, fs, shifts)
        c = np.inf
        if all(new[st] is not None for st in sts):
            per = dict(cur["per"]); per.update(new)
            c = sum(p["chi2"] for p in per.values())
        if log:
            log(f"   LM {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f})")
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            cur = dict(cur, z=z, per=per, chi2=c); hist.append(c)
            lam = max(lam / 3, 1e-3); need = True
            if checkpoint is not None:
                checkpoint(cur, lam, it)
            small = small + 1 if rel < tol else 0
            if small >= 2:
                break
        else:
            lam *= 4
            if lam > 1e4:
                break
    cur = dict(cur); cur["hist"] = cur.get("hist", []) + hist
    return cur


def judge(cl, cur):
    """Each stretch at 176.4 kHz from its settled folds, in the widened bars (and plain), summed by rung."""
    from step7_game_lf import bound
    out = {}
    for st in cl.sts:
        F, x = cl.parts(cur["z"], st)
        out[st] = cl.sound(cur["z"][:8], st).judge(F, x, start=cur["per"][st]["states"])
        out[st].pop("L", None)
    rungs = {}
    for k, sts in RUNGS.items():
        if all(st in out for st in sts):
            ok = all(out[st].get("ok") for st in sts)
            n = sum(out[st]["values"] for st in sts) if ok else None
            c = sum(out[st]["chi2"] for st in sts) if ok else None
            rungs[k] = dict(ok=ok, chi2=c, n=n, bound=None if n is None else float(bound(n)),
                            within=bool(ok and c <= bound(n)))
    return dict(stretches=out, rungs=rungs)


def make_fake2(seed=21):
    """Round 2's fake: the loud round-1 fake's mouth (its anatomy, fold size and damping) saying the four iː's: one
    iː shape (the template's widths 1.3 dB rms off, as the ũ's), each stretch's push 1.3x the ledger's with its own
    0.1 spread, the fake's rest gap; the last and longest iː moving (lips +0.3, push +0.15: smaller than his ũ's);
    at his frames' pitches, by the 64-point folds at 176.4 kHz from cold, settled once more; noise at his plain
    bars. Every truth saved beside it."""
    import step8_game as G
    S.use_pool(4)
    z1 = np.load(G.FAKE)
    rng = np.random.default_rng(seed)
    cl = Climber("fake", RUNGS[2])
    x_shape = np.r_[rng.normal(0, 0.15, 8), cl.th.shapes["8_iː"]["velum"]]
    per = {}
    for st in RUNGS[2]:
        F = np.array(S.F_TRUE, float); F[1] = S.F_TRUE[1] + rng.normal(0, 0.1)
        mv = np.zeros(cl.np - 11)
        if st == "17":
            mv[cl.moves.index("push")] = 0.15; mv[cl.moves.index("lips")] = 0.3
        per[st] = (F, np.r_[x_shape, mv])
    z = cl.pack(z1["anat"], S.F_TRUE[0], S.F_TRUE[3], per)
    t0 = time.time()
    a = flows(cl, z, cl.sts, None, S.FS_JUDGE)
    if any(v is None for v in a.values()):
        raise SystemExit(f"silent: {[st for st, v in a.items() if v is None]}")
    b = flows(cl, z, cl.sts, {st: a[st]["states"] for st in cl.sts}, S.FS_JUDGE)
    out = dict(z_true=z, anat=z1["anat"], seed=seed)
    own = {}
    for st in cl.sts:
        snd = cl.sound(z[:8], st)
        F, x = cl.parts(z, st)
        p = b[st]["L"] + snd.tube_db(x) + snd.mic
        y = p + np.random.default_rng(7000 + seed + int(st)).normal(0, 1, len(p)) * snd.sig
        out[f"y_{st}"] = y; out[f"L_true_{st}"] = b[st]["L"]
        w = 1 / snd.sig_w ** 2; g = float(np.sum(w * (y - p)) / np.sum(w))
        own[st] = float(np.sum(((p + g - y) / snd.sig_w) ** 2))
    np.savez(FAKE2, **out)
    info = dict(truth_own_misfit=own, values={st: len(out[f"y_{st}"]) for st in cl.sts},
                seconds=round(time.time() - t0))
    print(json.dumps(info), flush=True)
    S.POOL.close()
    return info


if __name__ == "__main__":
    if sys.argv[1] == "make_fake2":
        make_fake2()
