"""WORKPLAN Step 8: a candidate makes its own sound with his real folds (the game's inner search, as decided 12-22).

A candidate is an anatomy (the shared numbers: size, length, walls, nose, nostrils, sinuses, microphone tilt). For a
sound (here one stretch of his clip), it gets to find:
  - its best shape for the sound: 8 width regions and the velum;
  - its folds: the ledger's r5 folds (cover08) at any SIZE (every length x s_f; the modes scale exactly, checked
    against a rebuilt mesh), any PUSH (the lungs' pressure x p), REST GAP (dx0) and DAMPING (zeta); at every frame
    the folds' stiffness is whatever makes his pitch there (to 0.02 %);
  - the stretch's level (closed form).
Its folds move against its own tube (the full pass, Sondhi & Schroeter kernels), stepped at 88.2 kHz for the search
(Step 7: under 1 error bar rms) and at 176.4 kHz for the judgement. Each frame's folds start from the last settled
state (warm starts, Step 7).

The search (Step 7 found plain downhill fails here: from wrong fold settings the widths bend to make up for them):
  1. the fold settings are SPREAD (a space-filling set over the whole box, plus the ledger's settings);
  2. at each fold setting the shape is found by alternation: the full pass gives the folds' flow on the current
     shape; holding that flow, the calculator fits the shape (exact, fast); again with the new shape. The flow
     depends only weakly on the shape (Step 7.5b: a 2.6 dB change of the widths moves the pulse 0.45 error bars),
     so this settles in a few rounds;
  3. the best fold settings are then moved downhill (least squares over the 4 fold settings, each try with the
     shape refitted by alternation);
  4. the judgement: the full pass at 176.4 kHz with the found folds and shape; the misfit against his error bars,
     widened by the recording chain's share (step8_yardstick). Nothing is judged with the calculator alone.

    python scripts/onemouth/step8_folds.py test [workers] -> analysis/onemouth/step8_folds_test.json
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
# The game's tube (Da Boss 12-30, "Smooth and finer ee's"): the ledger's smooth mouth (160 slices, Step 4) with the
# wide tube (12 round modes, 12-29), for every Step 8 script and its pool workers. STEP8_GRAIN=none and
# STEP8_WIDE_MODES=1 give the old 40-step plain tube, bit for bit. (Step 7's proof scripts do not load this module
# and keep their own world.)
os.environ.setdefault("STEP8_GRAIN", "4")
os.environ.setdefault("STEP8_WIDE_MODES", "12")
import numpy as np  # noqa: E402
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"

# Da Boss 12-24 ("yes"): each frame's loudness counts. The flow is read in dB of the flow itself (LOUD), not re each
# frame's own first harmonic; one overall level for the sound stays fitted (Sound.resid). STEP8_LOUD=0: the old measure.
LOUD = os.environ.get("STEP8_LOUD", "1") == "1"
LKEY = "La" if LOUD else "L"
FS_SEARCH = 88200.0
FS_JUDGE = 176400.0
CUT = (20000.0, 30000.0)
TOL = 2e-4
PS0 = 4000.0                      # Step 3c's push (dyn/cm^2)
# the fold settings: log size, log push, rest gap (cm), log damping
F_NAMES = ["log_size", "log_push", "rest_gap", "log_damping"]
F_LEDGER = np.array([0.0, 0.0, 0.016, np.log(0.06)])
F_LO = np.array([np.log(0.5), np.log(0.5), 0.0, np.log(0.02)])
F_HI = np.array([np.log(2.0), np.log(2.5), 0.04, np.log(0.3)])
F_STEP = np.array([0.05, 0.05, 0.002, 0.08])       # coarse: the full pass is rough at fine steps (7.5b)
X_LO = np.r_[np.full(8, -3.0), 0.0]
X_HI = np.r_[np.full(8, 3.0), 1.0]
TR = np.r_[np.full(8, 0.3), 0.1]              # an alternation moves each width at most 2.6 dB, the velum 0.1
_M0 = {}


import step8_engine  # noqa: E402,F401  (the faster engine; sets the compiled tube products)

GRID = os.environ.get("STEP8_GRID", "64")   # Da Boss 12-22: 64 points along the folds ("16": the ledger's r5 as built)


def folds_base():
    if "M" not in _M0:
        shape = os.environ.get("STEP8_FOLD_SHAPE")       # B2 (build_engine.fold_shape): unset = the game's own folds
        if shape:
            import json as _json
            import build_engine as E
            _M0["M"] = E.fold_shape(**_json.loads(shape))
        elif GRID == "64":
            import step8_irregular as R
            _M0["M"] = R.load_k64()
        else:
            import step3a_r5 as R5
            _M0["M"] = R5.load("cover08")
    return _M0["M"]


_SCALED = {}


def scaled_folds(s):
    """scale_folds(folds_base(), s), kept for the last few sizes (the same arrays; their fast layout kept with them)."""
    if s not in _SCALED:
        if len(_SCALED) > 8:
            _SCALED.clear()
        _SCALED[s] = scale_folds(folds_base(), s)
    return _SCALED[s]


def scale_folds(M, s):
    """The same folds, every length x s (same tissue): the modes' frequencies / s, the surface x s, mass-normalised
    mode shapes x s^-1.5, the modal forces per pressure x s^0.5. Checked against a mesh rebuilt at x1.25 (frequencies
    to 0.4 %, shapes and forces to ~2 %)."""
    if abs(s - 1.0) < 1e-12:
        return M
    out = {k: v for k, v in M.items() if not (isinstance(k, tuple) and k and k[0] == "_layout")}   # not M's layout
    out["freqs"] = M["freqs"] / s
    out["gx"] = M["gx"] * s; out["gz"] = M["gz"] * s; out["w"] = float(M["w"]) * s
    out["PhiX"] = M["PhiX"] * s ** -1.5; out["PhiZ"] = M["PhiZ"] * s ** -1.5
    out["Fgrid"] = M["Fgrid"] * s ** 0.5; out["ftop"] = M["ftop"] * s ** 0.5
    return out


NUDGE = os.environ.get("STEP8_KERNEL_NUDGE")   # a test only: every kernel nudged in its last bit (seeded by its content)


def kernels(model, th, shape, fs):
    import step7_fast_full as FFP
    from prince_voice.onemouth import identify as I
    fr_, fn_ = model.T[shape]
    T = I.build_tract(model.SC, fr_, fn_, np.array([100.0]), th, shape, I.engine_grain(), "exact", sub="tree")
    k = FFP.kernels_at(T, fs, CUT)
    if NUDGE:                    # how much a last-bit difference alone moves a search (step8_speed_fake.py)
        k = dict(k)
        for q in ("ru", "rd", "tl"):
            v = np.asarray(k[q], float)
            rng = np.random.default_rng([int(NUDGE)] + np.frombuffer(v[:4].tobytes(), np.uint32).tolist())
            k[q] = v * (1 + 1e-15 * rng.standard_normal(len(v)))
    return k


POOL = None        # a FramePool while the game plays one mouth on all processors (the speed audit's A)


class FramePool:
    """Worker processes for one mouth's frames and tubes. Each task is pure arithmetic on its arguments, so a frame
    computed here is the same to the last bit as the same frame computed in the main process."""

    def __init__(self, workers=4):
        import multiprocessing as mp
        self.workers = workers
        self.pool = mp.get_context("spawn").Pool(workers)

    def kernels(self, tasks):
        return self.pool.map(_w_kernels, tasks, chunksize=1)

    def frames(self, tasks):
        return self.pool.map(_w_frame, tasks, chunksize=1)

    def close(self):
        self.pool.close(); self.pool.join()


def use_pool(workers=4):
    """Start the pool (call from a script's __main__; never from stdin: spawned workers re-import the script)."""
    global POOL
    if POOL is None:
        POOL = FramePool(workers)
    return POOL


def close_pool():
    """Close the pool and forget it, so use_pool can start another (a stage that needs the processors for its own
    pool in between, as the rung checks)."""
    global POOL
    if POOL is not None:
        POOL.close()
        POOL = None


GUIDE = os.environ.get("STEP8_PITCH_GUIDE", "1") == "1"   # ONE_MOUTH_SPEED.md C: on since its check on the fake (12-24)
BROYDEN = os.environ.get("STEP8_BROYDEN", "0") == "1"     # the slope reuse: dropped (the fake showed a loss, 12-24)
BROYDEN_MAX = 3                                             # accepted steps on updated slopes before measuring again


class PitchGuide:
    """Predicts each frame's stiffness before its first run (ONE_MOUTH_SPEED.md C), so that run lands on his pitch:
    how the pitch follows the stiffness (each frame's exponent, measured from its own corrections), how each slope's
    step moved the pitch last time (and so how an accepted step will), and the pitch's shift between the two step
    rates. Only where the first run lands changes: every frame still ends within TOL of his pitch."""

    def __init__(self):
        self.obs = {}        # frame -> recent measured exponents
        self.col = {}        # (fs, unknown) -> (its step, per-frame log pitch shift at the start's stiffness)
        self.rate = {}       # (fs_from, fs_to) -> per-frame log pitch shift

    def alpha(self, j):
        o = self.obs.get(j)
        return 0.5 if not o else float(np.clip(np.median(o[-9:]), 0.3, 0.7))

    def learn_trace(self, j, trace):
        for (s1, f1), (s2, f2) in zip(trace[:-1], trace[1:]):
            ds = np.log(s2 / s1)
            if abs(ds) > 1e-4:
                o = self.obs.setdefault(j, [])
                o.append(float(np.log(f2 / f1) / ds)); del o[:-20]

    def shift_of(self, inf, j):
        """The frame's pitch shift at the start's own stiffness (the stiffness's own part taken out)."""
        if inf is None or inf["f0_first"] is None:
            return None
        f0s = inf["f0s"] if inf["f0s"] is not None else inf["target"]
        return float(np.log(inf["f0_first"] / f0s) - self.alpha(j) * np.log(inf["used"] / inf["base"]))

    def learn_col(self, fs, u, h, infos):
        if infos is None:
            return
        self.col[(fs, u)] = (h, np.array([np.nan if v is None else v
                                          for v in (self.shift_of(inf, j) for j, inf in enumerate(infos))]))

    def col_pred(self, fs, u, h):
        c = self.col.get((fs, u))
        return None if c is None else c[1] * (h / c[0])

    def step_pred(self, fs, dz):
        """dz: {unknown: its change}: the shift each frame's pitch will take (linear in the slopes' shifts)."""
        tot = None
        for u, d in dz.items():
            if d == 0:
                continue
            c = self.col.get((fs, u))
            if c is None:
                return None
            v = np.nan_to_num(c[1]) * (d / c[0])
            tot = v if tot is None else tot + v
        return tot

    def rate_pred(self, fs_from, fs_to, j):
        r = self.rate.get((fs_from, fs_to))
        return 0.0 if r is None or not np.isfinite(r[j]) else float(r[j])


def _w_kernels(task):
    th, shape, fs = task
    model, _ = _setup()                          # the tube's structure is the same for every mode
    return kernels(model, th, shape, fs)


def _w_frame(task):
    s_f, ps, kern, stiff, zeta, dx0, state, target, K, fs, alpha = task
    return frame_flow(scaled_folds(s_f), kern, ps, stiff, zeta, dx0, state, target, K, fs, warm=0.2, cold=0.8,
                      alpha=alpha)


def frame_flow(M, kern, ps, stiff, zeta, dx0, state, target, K, fs, warm=0.2, cold=0.8, alpha=0.5):
    """One frame: the folds from `state` (or cold), the stiffness corrected to the target pitch. Returns the flow's
    harmonics (L: dB re the first; La: dB of the flow itself, the measure since 12-24), the pitch, the settled state
    and stiffness, or None if the folds do not sing.
    alpha: how the pitch follows the stiffness (pitch ~ stiffness^alpha; 0.5, the old rule, unless the pitch guide
    has measured it). Also returned: the first run's pitch (at the stiffness given; None if that run fell silent)
    and each run's (stiffness, pitch), for the pitch guide (ONE_MOUTH_SPEED.md C)."""
    import step7_folds_fisher as FF
    import step8_engine as E                   # step7_fast_full.run and folds.measures' answers, faster (speed audit)
    runs = 0
    trace = []; f0_first = None
    for it in range(7):
        if state is None:
            U, st = E.run(M, ps, kern, stiff, cold, fs, len(M["freqs"]), zeta, dx0); tail = 0.3
        else:
            U, st = E.run(M, ps, kern, stiff, warm, fs, len(M["freqs"]), zeta, dx0, state=state); tail = 0.5 * warm
        runs += 1
        if not np.all(np.isfinite(U)):
            return None
        osc, f0m = E.osc_f0(U, fs, tail)
        if not osc:
            if state is not None and it == 0:          # a warm start that lost the oscillation: try once cold
                state = None
                continue
            return None
        f0 = E.precise_f0(U, fs, f0m, tail=tail)
        if it == 0:
            f0_first = float(f0)
        trace.append((float(stiff), float(f0)))
        state = st
        if abs(f0 / target - 1) < TOL:
            break
        if alpha == 0.5:
            stiff *= (target / f0) ** 2
        else:
            stiff *= (target / f0) ** (1.0 / alpha)
    if abs(f0 / target - 1) > 10 * TOL:
        return None
    a = FF._amps(U, fs, f0, K, tail=tail)
    return dict(L=20 * np.log10(np.maximum(a, 1e-30) / a[0]), La=20 * np.log10(np.maximum(a, 1e-30)), f0=float(f0),
                state=state, stiff=float(stiff), runs=runs, f0_first=f0_first, trace=trace)


class Sound:
    """One candidate anatomy (th's shared numbers, fixed) making one stretch `st` of his clip."""

    def __init__(self, model, th, st, sig_w, stiff0=None, idx=None):
        """sig_w: the widened bars for all the stretch's values; idx: use only these frames (None: all)."""
        from prince_voice.onemouth import identify as I
        self.model, self.th, self.st = model, th.copy(), st
        d = model.data[st]
        self.shape = d["shape"]
        n_all = len(d["frames"])
        self.idx = list(range(n_all)) if idx is None else list(idx)
        offs = np.cumsum([0] + [len(fr["k"]) for fr in d["frames"]])
        sel = np.concatenate([np.arange(offs[j], offs[j + 1]) for j in self.idx])
        self.frames = [d["frames"][j] for j in self.idx]
        self.y = np.concatenate([fr["level"] for fr in self.frames])
        self.sig_w = np.asarray(sig_w, float)[sel]                 # the widened bars
        self.sig = np.concatenate([fr["sig"] for fr in self.frames])
        self.fk = np.concatenate([fr["k"] * fr["f0"] for fr in self.frames])
        self.mic = I.mic_db(self.fk, self.th.shared["mic_tilt"])
        # the folds' starting stiffness per frame (Step 3c's tuning at the nearest pitch)
        self.stiff0 = None if stiff0 is None else [stiff0[j] for j in self.idx]
        self.states = {}               # fs -> per-frame (state, stiff, fold size): the last settled folds (warm starts)
        self.flow_evals = 0; self.runs = 0; self.t_flow = 0.0; self.t_fit = 0.0
        self.fmax = None               # judge only the values below this frequency (None: all)
        self._args = (model, th, st, sig_w, stiff0)
        self.guide = PitchGuide()      # used only with GUIDE on
        self.last_info = None; self.last_infos = []

    def subset(self, idx):
        sub = Sound(*self._args, idx=idx)
        sub.fmax = self.fmax
        return sub

    # --- the shape ----------------------------------------------------------------------------------------------
    def with_x(self, x):
        th = self.th.copy()
        th.shapes[self.shape] = dict(c=np.array(x[:8], float), velum=max(float(x[8]), 0.0))
        return th

    def tube_db(self, x):
        fs, Hdb = self.model.H_shape(self.with_x(x), self.shape, [self.st])
        return np.interp(self.fk, fs, Hdb)

    def resid(self, Lcat, x, sig=None):
        """The misfit, in error bars, of the values below self.fmax (all if None), the level fitted on them."""
        sig = self.sig_w if sig is None else sig
        p = Lcat + self.tube_db(x) + self.mic
        m = np.ones(len(p), bool) if self.fmax is None else self.fk < self.fmax
        w = 1 / sig[m] ** 2
        g = float(np.sum(w * (self.y[m] - p[m])) / np.sum(w))
        return ((p + g - self.y) / sig)[m], g

    def rescore(self, cur):
        """cur (a point with its flow) scored again under the current frequency limit."""
        res, g = self.resid(cur["L"], cur["x"])
        out = dict(cur); out.update(res=res, chi2=float(res @ res), gain=g)
        return out

    def fit_shape(self, Lcat, x0, nfev=60, tr=None):
        """The shape (8 widths, velum) that best fits his levels with the folds' flow held (the calculator); tr: the
        most each unknown may move from x0 (the held flow is only right near the shape it was made on)."""
        from scipy.optimize import least_squares
        t0 = time.time()
        lo, hi = X_LO.copy(), X_HI.copy()
        if tr is not None:
            lo = np.maximum(lo, x0 - tr); hi = np.minimum(hi, x0 + tr)
        sol = least_squares(lambda x: self.resid(Lcat, x)[0], np.clip(x0, lo + 1e-9, hi - 1e-9),
                            bounds=(lo, hi), method="trf", x_scale=np.r_[np.full(8, 0.1), 0.05],
                            max_nfev=nfev, ftol=1e-6, xtol=1e-6, diff_step=1e-3)
        self.t_fit += time.time() - t0
        return sol.x, float(sol.fun @ sol.fun)

    def jac_shape(self, Lcat, x, h=1e-3):
        """d(residual)/d(shape) with the flow held: the calculator (the flow's own change with the shape is small,
        Step 7.5b, and left out)."""
        r0, _ = self.resid(Lcat, x)
        J = np.zeros((len(r0), len(x)))
        for j in range(len(x)):
            xp = x.copy(); xp[j] += h
            J[:, j] = (self.resid(Lcat, xp)[0] - r0) / h
        return J

    # --- the folds ----------------------------------------------------------------------------------------------
    def frame_inputs(self, x, j):
        """Frame j's tube (its shape's th, and a key for its kernels) and its push factor: one shape and the push
        itself for a still sound (step8_move.MovingSound moves both)."""
        x = np.asarray(x, float)
        return self.with_x(x), tuple(float(v) for v in x[:9]), 1.0

    def kern_for(self, th, key, fs):
        """The tube's reflection kernels for this shape, kept while the shape is unchanged (the same kernels)."""
        k = (fs,) + key
        if not hasattr(self, "_kc"):
            self._kc = {}
        if k not in self._kc:
            if len(self._kc) > 64:
                self._kc.clear()
            self._kc[k] = kernels(self.model, th, self.shape, fs)
        return self._kc[k]

    def _starts(self, F, prev, fs=None, shift=None, aim_start=False):
        """Each frame's start: its settled folds (or cold) and the stiffness to start from. A settled state is
        (state, stiffness, fold size[, pitch, step rate]). With the pitch guide (ONE_MOUTH_SPEED.md C), the stiffness
        is moved by the pitch shift it predicts (shift: per frame, in log pitch), aimed at his pitch or, for a slope's
        step (aim_start), at the start's own pitch, so the slope compares like with like."""
        s_f = float(np.exp(F[0]))
        g = self.guide if GUIDE else None
        out = []
        for j, fr in enumerate(self.frames):
            target = float(fr["f0"])
            if prev is not None:
                p = prev[j]
                state, stiff = p[0], p[1] * (s_f / p[2]) ** 2          # the same pitch from folds of another size
                f0s = p[3] if len(p) > 3 else None
                fs_s = p[4] if len(p) > 4 else None
            else:
                state, stiff, f0s, fs_s = None, self.stiff0[j] * s_f ** 2, None, None
            base, a = stiff, 0.5
            if g is not None:
                a = g.alpha(j)
                if state is not None:
                    d = 0.0
                    if shift is not None and np.isfinite(shift[j]):
                        d += float(shift[j])
                    if fs is not None and fs_s is not None and fs_s != fs:
                        d += g.rate_pred(fs_s, fs, j)
                    aim = 0.0 if (aim_start or f0s is None) else float(np.log(target / f0s))
                    stiff = base * float(np.exp((aim - d) / a))
            out.append(dict(state=state, stiff=stiff, base=base, f0s=f0s, fs_s=fs_s, alpha=a, target=target))
        return out

    def _learn(self, infos, fs, pure):
        """The pitch guide learns from each frame's runs: the exponent from its corrections, and (pure: a flow at
        the same point as its start, at another step rate: the judge) the shift between the step rates."""
        if not GUIDE:
            return
        for j, inf in enumerate(infos):
            self.guide.learn_trace(j, inf["trace"])
        if pure:
            sh = [self.guide.shift_of(inf, j) for j, inf in enumerate(infos)]
            fs_s = infos[0]["fs_s"]
            if fs_s is not None and fs_s != fs:
                self.guide.rate[(fs_s, fs)] = np.array([np.nan if v is None else v for v in sh])

    def flow(self, x, F, fs=FS_SEARCH, keep=True, start=None, shift=None, aim_start=False, pure=False):
        """Every frame's folds' flow (dB of the flow, or re each frame's first harmonic if not LOUD; at his harmonic
        numbers) on shape x with fold settings F;
        None if any frame's folds do not sing. start: per-frame settled folds to start from. shift, aim_start, pure:
        the pitch guide's (_starts, _learn); self.last_info: each frame's start and runs."""
        if POOL is not None:
            r = self.flow_many([(x, F)], fs, start, shifts=[shift], aim_start=aim_start, pure=pure)[0]
            self.last_info = self.last_infos[0]
            if keep and r is not None:
                self.states[fs] = r[1]
            return r
        t0 = time.time()
        s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
        M = scaled_folds(s_f)
        prev = start if start is not None else self.states.get(fs)
        out, new, infos = [], [], []
        self.last_info = None
        for j, (sj, fr) in enumerate(zip(self._starts(F, prev, fs, shift, aim_start), self.frames)):
            th, key, fac = self.frame_inputs(x, j)
            kern = self.kern_for(th, key, fs)
            r = frame_flow(M, kern, PS0 * push * fac, sj["stiff"], zeta, dx0, sj["state"], float(fr["f0"]),
                           int(fr["k"].max()), fs, warm=0.2, cold=0.8, alpha=sj["alpha"])
            if r is None:
                self.t_flow += time.time() - t0
                return None
            self.runs += r["runs"]
            out.append(r[LKEY][fr["k"] - 1]); new.append((r["state"], r["stiff"], s_f, r["f0"], fs))
            infos.append(dict(sj, used=sj["stiff"], f0_first=r["f0_first"], trace=r["trace"], runs=r["runs"]))
        self.flow_evals += 1; self.t_flow += time.time() - t0
        self._learn(infos, fs, pure)
        self.last_info = infos
        if keep:
            self.states[fs] = new
        return np.concatenate(out), new

    def flow_many(self, pts, fs=FS_SEARCH, start=None, shifts=None, aim_start=False, pure=False):
        """Several points' flows [(x, F), ...] from the same start, every frame of every point side by side on the
        pool (the speed audit's A: the same answers as flow, one by one). Each distinct tube is built once.
        shifts: per point, the pitch guide's predicted shift (or None); self.last_infos: per point, as last_info."""
        shifts = [None] * len(pts) if shifts is None else shifts
        if POOL is None:
            out, infos = [], []
            for (x, F), sh in zip(pts, shifts):
                out.append(self.flow(x, F, fs, keep=False, start=start, shift=sh, aim_start=aim_start, pure=pure))
                infos.append(self.last_info)
            self.last_infos = infos
            return out
        t0 = time.time()
        prev = start if start is not None else self.states.get(fs)
        if not hasattr(self, "_kc"):
            self._kc = {}
        kd, need, rows = {}, {}, []
        for x, F in pts:
            row = []
            for j in range(len(self.frames)):
                th, key, fac = self.frame_inputs(x, j)
                k = (fs,) + key
                if k in self._kc:
                    kd[k] = self._kc[k]
                elif k not in need:
                    need[k] = th
                row.append((k, fac))
            rows.append(row)
        if need:
            built = POOL.kernels([(th, self.shape, fs) for th in need.values()])
            kd.update(zip(need.keys(), built))
            if len(self._kc) + len(need) > 256:
                self._kc.clear()
            self._kc.update(zip(need.keys(), built))
        tasks, starts = [], []
        for (x, F), row, sh in zip(pts, rows, shifts):
            s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
            st_p = self._starts(F, prev, fs, sh, aim_start); starts.append(st_p)
            for (sj, fr, (k, fac)) in zip(st_p, self.frames, row):
                tasks.append((s_f, PS0 * push * fac, kd[k], sj["stiff"], zeta, dx0, sj["state"], float(fr["f0"]),
                              int(fr["k"].max()), fs, sj["alpha"]))
        res = POOL.frames(tasks)
        nf = len(self.frames); out = []; self.last_infos = []
        for p, (x, F) in enumerate(pts):
            rs = res[p * nf:(p + 1) * nf]
            self.runs += sum(r["runs"] for r in rs if r is not None)
            if any(r is None for r in rs):
                out.append(None); self.last_infos.append(None)
                continue
            s_f = float(np.exp(F[0]))
            out.append((np.concatenate([r[LKEY][fr["k"] - 1] for r, fr in zip(rs, self.frames)]),
                        [(r["state"], r["stiff"], s_f, r["f0"], fs) for r in rs]))
            infos = [dict(sj, used=sj["stiff"], f0_first=r["f0_first"], trace=r["trace"], runs=r["runs"])
                     for sj, r in zip(starts[p], rs)]
            self._learn(infos, fs, pure)
            self.last_infos.append(infos)
            self.flow_evals += 1
        self.t_flow += time.time() - t0
        return out

    def at_folds(self, F, x0, alternations=3, fs=FS_SEARCH, start=None, tr0=4.0):
        """Alternation at fixed fold settings: the flow on the shape (honest misfit), then the shape with that flow
        held, moved at most tr x TR (a trust region: x1.5 after a step that helped, /3 after one that did not);
        repeated. Returns the best honest point (its flow, states and misfit, widened bars)."""
        x = np.array(x0, float)
        best = dict(ok=False, F=np.array(F, float), x=x, chi2=np.inf)
        st0 = start
        hist = []
        tr = tr0
        Lbest = None
        for a in range(alternations + 1):
            r = self.flow(x, F, fs, start=st0); st0 = None
            if r is None:
                if Lbest is None:
                    break
                tr /= 3
            else:
                res, g = self.resid(r[0], x)
                c = float(res @ res); hist.append(round(c, 1))
                if c < best["chi2"]:
                    best = dict(ok=True, F=np.array(F, float), x=x.copy(), chi2=c, gain=g, L=r[0], states=r[1],
                                res=res)
                    Lbest = r[0]; tr *= 1.5
                else:
                    tr /= 3
            if a == alternations:
                break
            x, c_held = self.fit_shape(Lbest, best["x"], tr=tr * TR)
        best["hist"] = hist
        return best

    def judge(self, F, x, start=None, give_flow=False):
        """The full pass at 176.4 kHz with these folds and shape: the misfit with his bars widened and plain.
        give_flow: also return the flow itself (levels, settled folds), the very one a polish would start from (the
        same inputs give the same answer to the last bit; ONE_MOUTH_SPEED.md G)."""
        r = self.flow(x, F, FS_JUDGE, start=start, pure=True)
        if give_flow:
            return self.judge_of(r, x), r
        return self.judge_of(r, x)

    def judge_of(self, r, x):
        if r is None:
            return dict(ok=False)
        keep, self.fmax = self.fmax, None
        rw, g = self.resid(r[0], x)
        rp, _ = self.resid(r[0], x, sig=self.sig)
        self.fmax = keep
        return dict(ok=True, chi2=float(rw @ rw), chi2_plain=float(rp @ rp), values=int(len(rw)), gain=g,
                    beyond_3_pct=float(100 * np.mean(np.abs(rw) > 3)), L=r[0])


def sobol_folds(n, seed):
    from scipy.stats import qmc
    u = qmc.Sobol(4, scramble=True, seed=seed).random(n)
    return F_LO + u * (F_HI - F_LO)


F_STEP_FINE = np.array([0.01, 0.01, 0.0004, 0.01])   # near the answer (Step 8b: smooth at 1 % steps)


def joint_lm(snd, cur, iters=8, log=None, fstep=None):
    """Levenberg-Marquardt on the folds' 4 settings and the shape's 9 unknowns together. The slopes: for the folds,
    the full pass (one-sided steps F_STEP, warm); for the shape, the calculator with the flow held. Every try is
    judged honestly (the full pass on the tried folds and shape). A rejected try reuses the slopes."""
    fstep = F_STEP if fstep is None else fstep
    D = np.r_[fstep, np.full(8, 0.1), 0.05]
    lo = np.r_[F_LO, X_LO]; hi = np.r_[F_HI, X_HI]
    lam = 1.0
    need_J = True
    for it in range(iters):
        if need_J:
            JF = np.zeros((len(cur["res"]), 4))
            for j in range(4):
                Fp = cur["F"].copy(); h = fstep[j] if Fp[j] + fstep[j] <= F_HI[j] else -fstep[j]
                Fp[j] += h
                r = snd.flow(cur["x"], Fp, keep=False, start=cur["states"])
                if r is None:
                    JF[:, j] = 0.0
                    continue
                JF[:, j] = (snd.resid(r[0], cur["x"])[0] - cur["res"]) / h
            J = np.hstack([JF, snd.jac_shape(cur["L"], cur["x"])]) * D     # scaled unknowns
            g = J.T @ cur["res"]; A = J.T @ J
            need_J = False
        step = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = np.clip(np.r_[cur["F"], cur["x"]] + step, lo, hi)
        Ft, xt = z[:4], z[4:]
        r = snd.flow(xt, Ft, keep=False, start=cur["states"])
        c = np.inf
        if r is not None:
            res, gn = snd.resid(r[0], xt); c = float(res @ res)
        if log:
            log(f"   LM {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f})")
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            cur = dict(ok=True, F=Ft, x=xt, chi2=c, gain=gn, L=r[0], states=r[1], res=res)
            lam = max(lam / 3, 1e-3); need_J = True
            if rel < 0.003:
                break
        else:
            lam *= 4
            if lam > 1e4:
                break
    return cur


def scan(snd, F0, x0, axis=1, lo=None, hi=None, step=0.03, fine=0.01, n_best=3, log=None):
    """A sweep along one fold setting (default: the push), the others held: at each step the folds' flow (warm from
    the last step), the shape refitted with that flow held (moved at most TR from the best shape so far), the
    misfit. Step 8b found the folds' settings act on his sound mainly through one combination (how abruptly the
    folds close: the spectral slope), whose misfit is a narrow hole (~2 % wide); a sweep along any setting that moves
    it crosses the hole. Coarse steps, then fine steps around the n_best lowest. Returns the points, best first."""
    lo = F_LO[axis] if lo is None else lo
    hi = F_HI[axis] if hi is None else hi
    pts = {}
    xs = np.array(x0, float)

    def visit(v, start):
        F = np.array(F0, float); F[axis] = v
        r = snd.flow(xs, F, keep=False, start=start)
        if r is None:
            pts[round(v, 6)] = dict(F=F, chi2=np.inf, ok=False)
            return None
        x, c = snd.fit_shape(r[0], xs, tr=2 * TR)
        pts[round(v, 6)] = dict(F=F, x=x, chi2=c, ok=True, states=r[1], L=r[0])
        return r[1]

    # coarse, outward from F0 in both directions (warm-chained); stop a direction after 3 silent steps
    v0 = float(np.clip(F0[axis], lo, hi))
    st0 = visit(v0, None)
    for sgn in (+1, -1):
        st, silent, v = st0, 0, v0
        while True:
            v = v + sgn * step
            if v < lo or v > hi:
                break
            r = visit(v, st)
            if r is None:
                silent += 1
                if silent >= 3:
                    break
            else:
                silent, st = 0, r
    ok = sorted([p for p in pts.values() if p["ok"]], key=lambda p: p["chi2"])
    # fine around the best few
    for p in ok[:n_best]:
        v = p["F"][axis]
        for d in (-2, -1, 1, 2):
            w = v + d * fine
            if lo <= w <= hi and round(w, 6) not in pts:
                visit(w, p["states"])
    ok = sorted([p for p in pts.values() if p["ok"]], key=lambda p: p["chi2"])
    if log:
        log(f"   scan {F_NAMES[axis]}: {len(pts)} points, best " + ", ".join(f"{p['F'][axis]:.3f}:{p['chi2']:.0f}" for p in ok[:5]))
    return ok


SPREAD_FRAMES = (0, 2, 4, 6)


F_LOW = 4000.0      # the first stages judge the harmonics below this (smooth in the folds' settings, Step 8b)


def search_lowfirst(snd, x0, n_spread=8, seed=0, lm_iters=6, alternations=2, extra=None, log=None):
    """The inner search, low frequencies first (the folds' settings move the harmonics above 4 kHz in a narrow,
    bumpy way, and those below smoothly: Step 8b):
    1. the fold settings spread (`extra`, e.g. a neighbour's best; the ledger's; n_spread space-filling ones), each
       with the shape found by alternation, on 4 frames, judged below 4 kHz;
    2. the best, on all frames, moved downhill jointly in folds and shape, below 4 kHz (coarse steps);
    3. then on every value (fine steps);
    4. judged at 176.4 kHz from its settled folds, on every value."""
    t0 = time.time()
    pts = ([np.asarray(e, float) for e in extra] if extra else []) + [F_LEDGER.copy()] + list(sobol_folds(n_spread, seed))
    snd.fmax = F_LOW
    sub = snd.subset([j for j in SPREAD_FRAMES if j < len(snd.idx)]) if len(snd.idx) > len(SPREAD_FRAMES) else snd
    tried = []
    xs = np.array(x0, float); cbest = np.inf
    for F in pts:
        r = sub.at_folds(F, xs, alternations)
        tried.append(r)
        if r["ok"] and r["chi2"] < cbest:
            cbest = r["chi2"]; xs = r["x"]
        if log:
            log(f"   folds {np.round(F, 3).tolist()} -> {r['chi2']:.1f} {r.get('hist')}")
    ok = sorted([r for r in tried if r["ok"]], key=lambda r: r["chi2"])
    if not ok:
        snd.fmax = None
        return dict(ok=False, seconds=round(time.time() - t0), tried=len(tried), flow_evals=sub.flow_evals)
    t1 = time.time()
    cur = snd.at_folds(ok[0]["F"], ok[0]["x"], 1, tr0=1.0)
    if not cur["ok"]:
        snd.fmax = None
        return dict(ok=False, seconds=round(time.time() - t0), tried=len(tried), flow_evals=sub.flow_evals)
    stages = dict(spread_low=float(ok[0]["chi2"]), all_frames_low=float(cur["chi2"]))
    cur = joint_lm(snd, cur, lm_iters, log, fstep=F_STEP)
    stages["lm_low"] = float(cur["chi2"])
    snd.fmax = None
    cur = snd.rescore(cur)
    stages["lm_low_on_all_values"] = float(cur["chi2"])
    cur = joint_lm(snd, cur, lm_iters, log, fstep=F_STEP_FINE)
    stages["lm_all"] = float(cur["chi2"])
    t_lm = time.time() - t1
    J = snd.judge(cur["F"], cur["x"], start=cur["states"])
    out = dict(ok=True, F=[float(v) for v in cur["F"]], x=[float(v) for v in cur["x"]], chi2_search=cur["chi2"],
               stages=stages, spread=[dict(F=[float(v) for v in r["F"]], chi2=float(r["chi2"])) for r in tried],
               judge={k: v for k, v in J.items() if k != "L"}, values=int(len(snd.y)),
               flow_evals=snd.flow_evals + sub.flow_evals * len(sub.idx) / len(snd.idx), runs=snd.runs + sub.runs,
               seconds=round(time.time() - t0), seconds_lm=round(t_lm), t_flow=round(snd.t_flow + sub.t_flow),
               t_fit=round(snd.t_fit + sub.t_fit), states=cur["states"])
    return out


X_STEP = np.r_[np.full(8, 0.03), 0.02]     # the shape's slopes: one-sided steps in the widths (ln) and the velum


def full_lm(snd, cur, iters=12, free_F=True, log=None, tol=0.003, fs=FS_SEARCH, lam0=1.0, checkpoint=None):
    """Levenberg-Marquardt on the folds' 4 settings and the shape's 9 unknowns, EVERY slope by the full pass itself
    (one-sided steps, warm from the current point): a change of the tube changes the folds' flow too, and with the
    64-point folds that answer is too large to hold the flow while the shape moves (Step 8, diag19: from the ledger's
    folds and the template's shape to 71 on the fake, the truth itself 76). A rejected try reuses the slopes.
    checkpoint(cur, lam, it): called after every accepted step (the speed audit's H: a restart resumes from the last
    one, passing it back as cur with lam0=lam)."""
    nx = getattr(snd, "nx", 9)                 # a moving sound (step8_move) has more shape unknowns
    idx = ([0, 1, 2, 3] if free_F else []) + list(range(4, 4 + nx))
    steps = np.r_[F_STEP_FINE, getattr(snd, "x_step", X_STEP)]
    lo = np.r_[getattr(snd, "F_lo", F_LO), getattr(snd, "x_lo", X_LO)]       # a sound may carry its own ranges
    hi = np.r_[getattr(snd, "F_hi", F_HI), getattr(snd, "x_hi", X_HI)]       # (the climb's refine, 12-25)
    lam = lam0; need = True; small = 0
    guide = snd.guide if GUIDE else None
    fresh, nb, n_jac = False, 0, 0             # the slopes measured (not updated), updates since, slope passes
    for it in range(iters * (2 if BROYDEN else 1)):
        z0 = np.r_[cur["F"], cur["x"]]
        if need:
            if BROYDEN and n_jac >= iters:
                break
            J = np.zeros((len(cur["res"]), len(idx)))
            pts, hs = [], []
            for c, j in enumerate(idx):
                z = z0.copy(); h = steps[j] if z[j] + steps[j] <= hi[j] else -steps[j]
                z[j] += h
                pts.append((z[4:], z[:4])); hs.append(h)
            shifts = None if guide is None else [guide.col_pred(fs, j, h) for j, h in zip(idx, hs)]
            rs = snd.flow_many(pts, fs, start=cur["states"], shifts=shifts, aim_start=guide is not None)
            if guide is not None:
                for j, h, inf in zip(idx, hs, snd.last_infos):
                    guide.learn_col(fs, j, h, inf)
            for c, (r, h, (zx, _)) in enumerate(zip(rs, hs, pts)):
                J[:, c] = 0.0 if r is None else (snd.resid(r[0], zx)[0] - cur["res"]) / h
            D = steps[idx] * 3
            Js = J * D
            g = Js.T @ cur["res"]; A = Js.T @ Js
            need = False; fresh = True; nb = 0; n_jac += 1
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = z0.copy(); z[idx] += stp; z = np.clip(z, lo, hi)
        shift = None if guide is None else guide.step_pred(fs, {j: float(z[j] - z0[j]) for j in idx})
        r = snd.flow(z[4:], z[:4], fs, keep=False, start=cur["states"], shift=shift)
        c = np.inf
        if r is not None:
            res, gn = snd.resid(r[0], z[4:]); c = float(res @ res)
        if log:
            log(f"   LM {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f}) F {np.round(z[:4], 3).tolist()}"
                + ("" if fresh else " (updated slopes)"))
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            res_old = cur["res"]
            cur = dict(ok=True, F=z[:4], x=z[4:], chi2=c, gain=gn, L=r[0], states=r[1], res=res)
            lam = max(lam / 3, 1e-3); need = True
            if checkpoint is not None:
                checkpoint(cur, lam, it)
            small = small + 1 if rel < tol else 0
            if small >= 2:
                if fresh or not BROYDEN:
                    break
                small = 1                       # it ends only on measured slopes: measure them, one more try
                continue
            if BROYDEN and nb < BROYDEN_MAX:
                # the slope reuse (ONE_MOUTH_SPEED.md): Broyden's update of the slopes by the step just taken
                ds = (z - z0)[idx] / D
                if ds @ ds > 0:
                    Js = Js + np.outer((res - res_old) - Js @ ds, ds) / (ds @ ds)
                    g = Js.T @ cur["res"]; A = Js.T @ Js
                    need = False; fresh = False; nb += 1
        else:
            if BROYDEN and not fresh:
                need = True                     # the updated slopes may be what failed: measure them first
                continue
            lam *= 4
            if lam > 1e4:
                break
    return cur


def search(snd, x0, starts=None, iters=12, log=None, polish_bound=None):
    """The inner search (Step 8, 64-point folds): each start (default: the ledger's folds) with the given shape is
    tried once; the best that sings (space-filling fold settings are tried if none does) is moved downhill in folds and
    shape together with every slope from the full pass, on every value at 88.2 kHz; the end judged at 176.4 kHz from
    its settled folds."""
    t0 = time.time()
    starts = [F_LEDGER.copy()] if starts is None else [np.asarray(F, float) for F in starts]
    x0 = np.asarray(x0, float)
    tried = []; best = None

    def tryF(F):
        r = snd.flow(x0, F, keep=False)
        if r is None:
            tried.append(dict(F=[float(v) for v in F], chi2=None)); return None
        res, g = snd.resid(r[0], x0)
        cur = dict(ok=True, F=np.asarray(F, float), x=x0.copy(), chi2=float(res @ res), gain=g, L=r[0],
                   states=r[1], res=res)
        tried.append(dict(F=[float(v) for v in F], chi2=cur["chi2"]))
        return cur

    for F in starts:
        cur = tryF(F)
        if cur is not None and (best is None or cur["chi2"] < best["chi2"]):
            best = cur
    if best is None:            # the folds silent at every start on this tube: space-filling fold settings
        for F in sobol_folds(16, 0):
            cur = tryF(F)
            if cur is not None and (best is None or cur["chi2"] < best["chi2"]):
                best = cur
            if best is not None and len(tried) >= len(starts) + 4:
                break
    if best is None:
        return dict(ok=False, seconds=round(time.time() - t0), starts=tried, flow_evals=snd.flow_evals)
    c0 = best["chi2"]
    best = full_lm(snd, best, iters, log=log)
    J, rj = snd.judge(best["F"], best["x"], start=best["states"], give_flow=True)
    polished = None
    if polish_bound is not None and J.get("ok") and J["chi2"] > polish_bound and \
            (best["chi2"] <= 1.5 * polish_bound or J["chi2"] <= 2 * polish_bound):
        # near the line, the two step rates disagreeing: a few steps downhill at the judge's own rate, from the
        # judge's own flow (the same inputs; not run twice)
        r = rj
        if r is not None:
            res, g = snd.resid(r[0], best["x"])
            cj = dict(ok=True, F=best["F"], x=best["x"], chi2=float(res @ res), gain=g, L=r[0], states=r[1], res=res)
            cj = full_lm(snd, cj, 4, log=log, fs=FS_JUDGE)
            Jp = snd.judge(cj["F"], cj["x"], start=cj["states"])
            polished = dict(before=J["chi2"], after=Jp.get("chi2"))
            if Jp.get("ok") and Jp["chi2"] < J["chi2"]:
                J = Jp; best = dict(best, F=cj["F"], x=cj["x"], states=cj["states"])
    return dict(ok=True, F=[float(v) for v in best["F"]], x=[float(v) for v in best["x"]], chi2_start=c0,
                chi2_search=best["chi2"], starts=tried, judge={k: v for k, v in J.items() if k != "L"}, polished=polished,
                values=int(len(snd.y)), flow_evals=snd.flow_evals, runs=snd.runs, seconds=round(time.time() - t0),
                t_flow=round(snd.t_flow), states=best["states"])


# ---------------------------------------------------------------------------------------------------------------
# the test: a folds-made fake of his ũ, the truth's anatomy and wrong ones searched blind
# ---------------------------------------------------------------------------------------------------------------
ST = "6"
F_TRUE = np.array([np.log(1.2), np.log(1.3), 0.010, np.log(0.08)])
_W = {}


def _setup():
    if "model" in _W:
        return _W["model"], _W["th"]
    import step7_identify as S7
    from prince_voice.onemouth import identify as I
    model, th = S7.setup(grain=I.engine_grain(), edge_s=0.02)
    _W["model"], _W["th"] = model, th
    return model, th


def stiff_start(model, st):
    """Each frame's starting stiffness: Step 3c's tuned stiffness at the nearest pitch on this stretch."""
    PF = json.loads((OUT / "step7_folds_pulses_frames.json").read_text())["stretches"][st]
    f = np.array([r["target"] for r in PF]); s = np.array([r["stiff"] for r in PF])
    return [float(s[np.argmin(np.abs(f - fr["f0"]))]) for fr in model.data[st]["frames"]]


def widened(model, st):
    import step8_yardstick as Y
    d = model.data[st]
    sig = np.concatenate([fr["sig"] for fr in d["frames"]]); fk = np.concatenate([fr["k"] * fr["f0"] for fr in d["frames"]])
    return Y.widen(sig, fk, d["shape"], Y.load_table())


def make_fake(seed=3):
    """The truth: the template anatomy, a ũ 1.3 dB rms off the template's, folds 1.2x larger pushed 1.3x harder with a
    smaller rest gap and more damping; made at 176.4 kHz from cold; his frames, his noise (plain bars)."""
    model, th = _setup()
    rng = np.random.default_rng(seed)
    x_true = np.r_[rng.normal(0, 0.15, 8), th.shapes["6_ũ"]["velum"]]
    snd = Sound(model, th, ST, widened(model, ST), stiff_start(model, ST))
    r = snd.flow(x_true, F_TRUE, FS_JUDGE)
    r = snd.flow(x_true, F_TRUE, FS_JUDGE)          # settled once more, warm
    p = r[0] + snd.tube_db(x_true) + snd.mic
    y = p + rng.normal(0, 1, len(p)) * snd.sig
    return dict(y=y, x_true=x_true, F_true=F_TRUE, L_true=r[0])


def _test_job(task):
    name, scale, fake = task
    model, th = _setup()
    import copy
    model = copy.copy(model)
    model.data = copy.deepcopy(model.data)
    i = 0
    for fr in model.data[ST]["frames"]:
        n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
    th2 = th.copy(); th2.shared["scale"] = float(np.log(scale))
    snd = Sound(model, th2, ST, widened(model, ST), stiff_start(model, ST))
    lines = []
    res = search(snd, np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]], log=lines.append)
    res["name"] = name; res["log"] = lines
    if name == "truth":
        J = snd.judge(fake["F_true"], fake["x_true"])
        res["truth_itself"] = {k: v for k, v in J.items() if k != "L"}
    return res


def test(workers=4):
    import multiprocessing as mp
    t0 = time.time()
    fake = make_fake()
    print("fake made", round(time.time() - t0), "s", flush=True)
    tasks = [("truth", 1.0, fake), ("size x1.08", 1.08, fake), ("size x0.90", 0.90, fake), ("size x1.25", 1.25, fake)]
    out = dict(fake=dict(F_true=[float(v) for v in F_TRUE], x_true=[float(v) for v in fake["x_true"]]))
    with mp.get_context("spawn").Pool(workers) as pool:
        for r in pool.imap_unordered(_test_job, tasks):
            r.pop("states", None)
            out[r["name"]] = r
            print(r["name"], json.dumps({k: v for k, v in r.items() if k not in ("spread", "log", "x")}), flush=True)
            (SCR / f"step8_folds_test_k{GRID}_partial.json").write_text(json.dumps(out, indent=1))
    out["seconds"] = round(time.time() - t0)
    out["grid"] = GRID
    (OUT / ("step8_folds_test.json" if GRID == "16" else f"step8_folds_test_k{GRID}.json")).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    if sys.argv[1:2] == ["test"]:
        test(int(sys.argv[2]) if len(sys.argv) > 2 else 4)
