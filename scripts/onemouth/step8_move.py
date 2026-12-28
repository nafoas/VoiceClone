"""WORKPLAN Step 8, decided by Da Boss 12-24 ("Build the movement"): each sound may move within itself.

Across a sound's frames (his 3-cycle frames, at their own times), a candidate's sound may change smoothly from its
start to its end, along these movements (each one number: its total change over the sound):
  push    the air push from the lungs (log of the lungs' pressure);
  lips    the lips' opening (log area of the region at the lips, c7);
  tongue  the tongue's body forward or back (log areas: the throat's regions c1-c3 one way, the mouth's c4-c6 the
          other, as a tongue body moving forward widens the throat and narrows the mouth);
  velum   the soft palate (the opening into the nose, cm^2 at the template's size);
  all     every width region and the velum free (Step 7.3's two key shapes per sound), for comparison.
The path is a straight line in time from the first frame to the last (the fewest assumptions). Each frame's folds move
against that frame's own tube (its own kernels) at that frame's push; everything else as step8_folds.Sound.

Which movements a sound has is decided by held-back cycles (WORKPLAN 7.3, Da Boss's rule): fitted on every other
frame, judged on the frames between (they share no cycle); a movement is kept only if it predicts them better by
the margin."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import sys
import time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step8_folds as S  # noqa: E402

_E = np.eye(8)
MOVES = {
    "push": dict(n=1, step=[0.01], lo=[-0.7], hi=[0.7]),
    "lips": dict(n=1, step=[0.03], lo=[-2.0], hi=[2.0]),
    "tongue": dict(n=1, step=[0.03], lo=[-1.5], hi=[1.5]),
    "velum": dict(n=1, step=[0.02], lo=[-1.0], hi=[1.0]),
    "all": dict(n=9, step=list(S.X_STEP), lo=[-2.0] * 8 + [-1.0], hi=[2.0] * 8 + [1.0]),
    # B4 (docs/ONE_MOUTH_BUILD.md, Da Boss 12-28 "Build the missing parts"): curved paths. Each a bend added to the
    # straight line, nothing at the sound's ends: "bends" an arch 4 s (1 - s) per width region and the velum (its
    # size: the arch's height at mid-sound), "sbends" an S, s (1 - s) (2 s - 1) x 6 sqrt 3 (its height at its turns),
    # "push_bend" an arch in the log push. Without them a path is the straight line, bit for bit.
    "bends": dict(n=9, step=list(S.X_STEP), lo=[-2.0] * 8 + [-1.0], hi=[2.0] * 8 + [1.0]),
    "sbends": dict(n=9, step=list(S.X_STEP), lo=[-2.0] * 8 + [-1.0], hi=[2.0] * 8 + [1.0]),
    "push_bend": dict(n=1, step=[0.01], lo=[-0.7], hi=[0.7]),
}
S_NORM = 6.0 * np.sqrt(3.0)          # the S's turns at s = 1/2 -+ 1/(2 sqrt 3), height 1/(6 sqrt 3) before this


def arch(s):
    s = np.asarray(s, float)
    return 4.0 * s * (1.0 - s)


def s_bend(s):
    s = np.asarray(s, float)
    return S_NORM * s * (1.0 - s) * (2.0 * s - 1.0)
TONGUE = np.r_[0, 1, 1, 1, -1, -1, -1, 0] / np.sqrt(6)       # unit length: one step moves the same as one region


class MovingSound(S.Sound):
    def __init__(self, model, th, st, sig_w, stiff0=None, idx=None, moves=()):
        super().__init__(model, th, st, sig_w, stiff0, idx)
        self.moves = list(moves)
        self.nm = sum(MOVES[m]["n"] for m in self.moves)
        self.nx = 9 + self.nm
        self.x_step = np.r_[S.X_STEP, sum((MOVES[m]["step"] for m in self.moves), [])]
        self.x_lo = np.r_[S.X_LO, sum((MOVES[m]["lo"] for m in self.moves), [])]
        self.x_hi = np.r_[S.X_HI, sum((MOVES[m]["hi"] for m in self.moves), [])]
        t_all = np.array([fr["t"] for fr in model.data[st]["frames"]])
        self.s = (np.array([fr["t"] for fr in self.frames]) - t_all[0]) / (t_all[-1] - t_all[0])
        self.nk = [len(fr["k"]) for fr in self.frames]
        self._kc = {}
        self._mv_args = moves

    def subset(self, idx):
        sub = MovingSound(*self._args, idx=idx, moves=self._mv_args)
        sub.fmax = self.fmax
        return sub

    def delta(self, x):
        """The total change over the sound: (8 widths, velum, log push)."""
        dc, dv, dp = np.zeros(8), 0.0, 0.0
        m = np.asarray(x[9:], float); i = 0
        for name in self.moves:
            if name == "push":
                dp += m[i]
            elif name == "lips":
                dc[7] += m[i]
            elif name == "tongue":
                dc += m[i] * TONGUE
            elif name == "velum":
                dv += m[i]
            elif name == "all":
                dc += m[i:i + 8]; dv += m[i + 8]
            i += MOVES[name]["n"]
        return dc, dv, dp

    def bends(self, x):
        """The curves' sizes: (arch per width region and velum (9), S per width region and velum (9), push arch); all
        zero without the curved moves."""
        ba, bs, bp = np.zeros(9), np.zeros(9), 0.0
        m = np.asarray(x[9:], float); i = 0
        for name in self.moves:
            if name == "bends":
                ba = ba + m[i:i + 9]
            elif name == "sbends":
                bs = bs + m[i:i + 9]
            elif name == "push_bend":
                bp += m[i]
            i += MOVES[name]["n"]
        return ba, bs, bp

    def curved(self):
        return any(m in ("bends", "sbends", "push_bend") for m in self.moves)

    def path(self, x, s):
        """The shape (8 widths, velum) and the log push's change at progress s along the movement."""
        dc, dv, dp = self.delta(x)
        if not self.curved():
            return np.r_[np.asarray(x[:8], float) + s * dc, max(float(x[8]) + s * dv, 0.0)], s * dp
        ba, bs, bp = self.bends(x)
        a, b = float(arch(s)), float(s_bend(s))
        w = np.asarray(x[:8], float) + s * dc + a * ba[:8] + b * bs[:8]
        return np.r_[w, max(float(x[8]) + s * dv + a * ba[8] + b * bs[8], 0.0)], s * dp + a * bp

    def frame_shape(self, x, j):
        return self.path(x, self.s[j])

    def with_x(self, x):                       # the shape at the sound's start (as the still sound's)
        return super().with_x(np.asarray(x, float)[:9])

    def _th_frame(self, x, j):
        xj, _ = self.frame_shape(x, j)
        return S.Sound.with_x(self, xj), xj

    def tube_db(self, x):
        out = []
        moving = np.any(np.r_[self.delta(x)[:2][0], self.delta(x)[1]] != 0) or (
            self.curved() and np.any(np.r_[self.bends(x)[0], self.bends(x)[1]] != 0))
        cache = {}
        for j, fr in enumerate(self.frames):
            th, xj = self._th_frame(x, j)
            key = tuple(np.round(xj, 12)) if moving else "still"
            if key not in cache:
                cache[key] = self.model.H_shape(th, self.shape, [self.st])
            fs, Hdb = cache[key]
            out.append(np.interp(fr["k"] * fr["f0"], fs, Hdb))
        return np.concatenate(out)

    def kern(self, x, j, fs):
        th, xj = self._th_frame(x, j)
        key = (fs,) + tuple(np.round(xj, 12))
        if key not in self._kc:
            if len(self._kc) > 64:
                self._kc.clear()
            self._kc[key] = S.kernels(self.model, th, self.shape, fs)
        return self._kc[key]

    def frame_inputs(self, x, j):
        """Frame j's own shape along the movement (its th and kernel key) and its push factor. The key is the exact
        shape: two shapes that differ only in the last digits get each its own kernels, so the answer never depends
        on which was built first or when the kept kernels were cleared (with keys rounded to 12 digits it did, by
        the folds' own sensitivity to the last bit: 0.013 dB, found by step8_speed_check)."""
        th, xj = self._th_frame(x, j)
        _, dpj = self.frame_shape(x, j)
        return th, tuple(float(v) for v in xj), np.exp(dpj)

    def kern_for(self, th, key, fs):
        k = (fs,) + key
        if k not in self._kc:
            if len(self._kc) > 64:
                self._kc.clear()
            self._kc[k] = S.kernels(self.model, th, self.shape, fs)
        return self._kc[k]


def sound(mode, anat, moves=(), idx=None):
    import step8_game as G
    from step7_game_lf import SH
    model, th = G._model(mode)
    t = th.copy()
    for k, v in zip(SH, anat):
        t.shared[k] = float(v)
    return MovingSound(model, t, G.ST, S.widened(model, G.ST), S.stiff_start(model, G.ST), idx=idx, moves=moves)


def fit(snd, F0, x0, states=None, iters=12, fs=S.FS_SEARCH, log=None):
    """From a start (the still fit's folds and shape, no movement), moved downhill in folds, shape and movement
    together, every slope by the full pass (step8_folds.full_lm)."""
    x0 = np.r_[np.asarray(x0, float)[:9], np.zeros(snd.nm)] if len(x0) == 9 else np.asarray(x0, float)
    F0 = np.asarray(F0, float)
    r = snd.flow(x0, F0, fs, keep=False, start=states)
    if r is None and states is not None:
        r = snd.flow(x0, F0, fs, keep=False)
    kick = None
    if r is None:                  # silent from rest: start the folds with a harder push, then settle at their own
        for kick in (1.3, 1.6, 2.0):
            Fk = F0.copy(); Fk[1] += np.log(kick)
            rk = snd.flow(x0, Fk, fs, keep=False)
            if rk is not None:
                r = snd.flow(x0, F0, fs, keep=False, start=rk[1])
                if r is not None:
                    break
    if r is None:
        return dict(ok=False, kick=kick)
    res, g = snd.resid(r[0], x0)
    cur = dict(ok=True, F=np.asarray(F0, float), x=x0, chi2=float(res @ res), gain=g, L=r[0], states=r[1], res=res)
    c0 = cur["chi2"]
    cur = S.full_lm(snd, cur, iters, fs=fs, log=log)
    cur["chi2_start"] = c0; cur["kick"] = kick
    return cur


def nearest_states(states_fit, idx_fit, idx_test):
    """Warm starts for held-back frames: each from the nearest fitted frame's settled folds."""
    return [states_fit[int(np.argmin(np.abs(np.asarray(idx_fit) - j)))] for j in idx_test]


def predict(snd_test, F, x, start, fs=S.FS_SEARCH):
    r = snd_test.flow(x, F, fs, keep=False, start=start)
    if r is None:
        r = snd_test.flow(x, F, fs, keep=False)
    if r is None:
        return None
    res, g = snd_test.resid(r[0], x)
    return float(res @ res)


PHYS = ["push", "lips", "tongue", "velum"]


def key(moves):
    return "+".join(moves) if moves else "none"


def next_sets(R, phys=PHYS):
    """One at a time (Da Boss's rule, WORKPLAN Step 8, 12-24): the sets of movements still to fit, given R (key ->
    row with chi2_test) for one subject. Level 1: each movement alone; then each other added to the set that
    predicts the held-back frames best, until all are in. Returns [] when every level is done."""
    sets = [(g,) for g in phys]
    while True:
        missing = [s for s in sets if key(s) not in R]
        if missing:
            return missing
        present = [s for s in sets if R[key(s)].get("chi2_test") is not None]
        if not present:
            return []
        b = min(present, key=lambda s: R[key(s)]["chi2_test"])
        if len(b) == len(phys):
            return []
        sets = [tuple(sorted(b + (g,), key=phys.index)) for g in phys if g not in b]


def path(R, phys=PHYS):
    """The one-at-a-time path through R: [(set, row)] from none, each level's best by the held-back frames."""
    out = [((), R.get("none"))]
    sets = [(g,) for g in phys]
    while sets and all(key(s) in R for s in sets):
        present = [s for s in sets if R[key(s)].get("chi2_test") is not None]
        if not present:
            break
        b = min(present, key=lambda s: R[key(s)]["chi2_test"])
        out.append((b, R[key(b)]))
        sets = [tuple(sorted(b + (g,), key=phys.index)) for g in phys if g not in b]
    return out


def subsets(grain):
    """The sets with one movement fewer ('none' for a single movement or 'all')."""
    if grain in ("none",):
        return []
    if grain == "all" or "+" not in grain:
        return ["none"]
    ms = grain.split("+")
    return ["+".join(m for m in ms if m != g) for g in ms]


def nest(snd, R, grain, r, log=None, states_of=None):
    """A fit with one more movement must fit its own frames at least as well as the same mouth with one fewer (it can
    always do what that one did). If the search came out worse (it got lost), the mouth is fitted again from the best
    fitting such subset (its folds, shape and movements, the new one at zero), and the better of the two BY THE
    FITTED FRAMES ONLY is kept (the held-back frames never choose). r: the search's result (step8_folds.search)."""
    par = [R[k] for k in subsets(grain) if k in R and R[k].get("ok")]
    if not par:
        return r, None
    p = min(par, key=lambda q: q["chi2_fit"])
    if r.get("ok") and r["chi2_search"] <= p["chi2_fit"]:
        return r, None
    pm = [] if p["grain"] == "none" else p["grain"].split("+")
    val = {m: [float(v)] for m, v in zip(pm, p["x"][9:])}
    moves = snd.moves
    x0 = np.r_[np.asarray(p["x"], float)[:9], sum((val.get(m, [0.0] * MOVES[m]["n"]) for m in moves), [])]
    pst = states_of(p["grain"]) if states_of else None
    cur = fit(snd, np.asarray(p["F"], float), x0, states=pst, iters=24, log=log)
    info = dict(parent=p["grain"], parent_fit=p["chi2_fit"], search_fit=r.get("chi2_search"),
                nest_fit=cur.get("chi2") if cur.get("ok") else None, kicked=True, kick=cur.get("kick"),
                warm=pst is not None)
    if cur.get("ok") and (not r.get("ok") or cur["chi2"] < r["chi2_search"]):
        out = dict(r, ok=True, F=[float(v) for v in cur["F"]], x=[float(v) for v in cur["x"]], chi2_search=cur["chi2"],
                   states=cur["states"], judge={})
        info["used"] = "nest"
        return out, info
    info["used"] = "search"
    return r, info


def retry_nest(r):
    """A row to refit by the nesting rule: never tried, or tried before the kick start existed and failed."""
    n = r.get("nest") or {}
    return not n.get("used") or (n.get("nest_fit") is None and not n.get("kicked"))
