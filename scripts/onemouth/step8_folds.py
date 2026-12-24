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
import numpy as np  # noqa: E402
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"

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


GRID = os.environ.get("STEP8_GRID", "64")   # Da Boss 12-22: 64 points along the folds ("16": the ledger's r5 as built)


def folds_base():
    if "M" not in _M0:
        if GRID == "64":
            import step8_irregular as R
            _M0["M"] = R.load_k64()
        else:
            import step3a_r5 as R5
            _M0["M"] = R5.load("cover08")
    return _M0["M"]


def scale_folds(M, s):
    """The same folds, every length x s (same tissue): the modes' frequencies / s, the surface x s, mass-normalised
    mode shapes x s^-1.5, the modal forces per pressure x s^0.5. Checked against a mesh rebuilt at x1.25 (frequencies
    to 0.4 %, shapes and forces to ~2 %)."""
    if abs(s - 1.0) < 1e-12:
        return M
    out = dict(M)
    out["freqs"] = M["freqs"] / s
    out["gx"] = M["gx"] * s; out["gz"] = M["gz"] * s; out["w"] = float(M["w"]) * s
    out["PhiX"] = M["PhiX"] * s ** -1.5; out["PhiZ"] = M["PhiZ"] * s ** -1.5
    out["Fgrid"] = M["Fgrid"] * s ** 0.5; out["ftop"] = M["ftop"] * s ** 0.5
    return out


def kernels(model, th, shape, fs):
    import step7_fast_full as FFP
    from prince_voice.onemouth import identify as I
    fr_, fn_ = model.T[shape]
    T = I.build_tract(model.SC, fr_, fn_, np.array([100.0]), th, shape, None, "exact", sub="tree")
    return FFP.kernels_at(T, fs, CUT)


def frame_flow(M, kern, ps, stiff, zeta, dx0, state, target, K, fs, warm=0.2, cold=0.8):
    """One frame: the folds from `state` (or cold), the stiffness corrected to the target pitch. Returns the flow's
    harmonics (dB re the first), the pitch, the settled state and stiffness, or None if the folds do not sing."""
    import step7_fast_full as FFP
    import step7_folds_fisher as FF
    from prince_voice.onemouth import folds as F
    runs = 0
    for it in range(7):
        if state is None:
            U, st = FFP.run(M, ps, kern, stiff, cold, fs, len(M["freqs"]), zeta, dx0); tail = 0.3
        else:
            U, st = FFP.run(M, ps, kern, stiff, warm, fs, len(M["freqs"]), zeta, dx0, state=state); tail = 0.5 * warm
        runs += 1
        if not np.all(np.isfinite(U)):
            return None
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=tail)
        if not m.get("osc"):
            if state is not None and it == 0:          # a warm start that lost the oscillation: try once cold
                state = None
                continue
            return None
        f0 = FF.precise_f0(U, fs, m["f0"], tail=tail)
        state = st
        if abs(f0 / target - 1) < TOL:
            break
        stiff *= (target / f0) ** 2
    if abs(f0 / target - 1) > 10 * TOL:
        return None
    a = FF._amps(U, fs, f0, K, tail=tail)
    return dict(L=20 * np.log10(np.maximum(a, 1e-30) / a[0]), f0=float(f0), state=state, stiff=float(stiff),
                runs=runs)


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
    def flow(self, x, F, fs=FS_SEARCH, keep=True, start=None):
        """Every frame's folds' flow (dB re first harmonic, at his harmonic numbers) on shape x with fold settings F;
        None if any frame's folds do not sing. start: per-frame (state, stiff) to start from."""
        t0 = time.time()
        s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
        M = scale_folds(folds_base(), s_f)
        kern = kernels(self.model, self.with_x(x), self.shape, fs)
        prev = start if start is not None else self.states.get(fs)
        out, new = [], []
        for j, fr in enumerate(self.frames):
            if prev is not None:
                state, stiff, s_prev = prev[j]
                stiff = stiff * (s_f / s_prev) ** 2          # the same pitch from folds of another size
            else:
                state, stiff = None, self.stiff0[j] * s_f ** 2
            r = frame_flow(M, kern, PS0 * push, stiff, zeta, dx0, state, float(fr["f0"]), int(fr["k"].max()), fs,
                           warm=0.2 if prev is not None else 0.2, cold=0.8)
            if r is None:
                self.t_flow += time.time() - t0
                return None
            self.runs += r["runs"]
            out.append(r["L"][fr["k"] - 1]); new.append((r["state"], r["stiff"], s_f))
        self.flow_evals += 1; self.t_flow += time.time() - t0
        if keep:
            self.states[fs] = new
        return np.concatenate(out), new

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

    def judge(self, F, x, start=None):
        """The full pass at 176.4 kHz with these folds and shape: the misfit with his bars widened and plain."""
        r = self.flow(x, F, FS_JUDGE, start=start)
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


def full_lm(snd, cur, iters=12, free_F=True, log=None, tol=0.003, fs=FS_SEARCH):
    """Levenberg-Marquardt on the folds' 4 settings and the shape's 9 unknowns, EVERY slope by the full pass itself
    (one-sided steps, warm from the current point): a change of the tube changes the folds' flow too, and with the
    64-point folds that answer is too large to hold the flow while the shape moves (Step 8, diag19: from the ledger's
    folds and the template's shape to 71 on the fake, the truth itself 76). A rejected try reuses the slopes."""
    nx = getattr(snd, "nx", 9)                 # a moving sound (step8_move) has more shape unknowns
    idx = ([0, 1, 2, 3] if free_F else []) + list(range(4, 4 + nx))
    steps = np.r_[F_STEP_FINE, getattr(snd, "x_step", X_STEP)]
    lo = np.r_[F_LO, getattr(snd, "x_lo", X_LO)]; hi = np.r_[F_HI, getattr(snd, "x_hi", X_HI)]
    lam = 1.0; need = True; small = 0
    for it in range(iters):
        z0 = np.r_[cur["F"], cur["x"]]
        if need:
            J = np.zeros((len(cur["res"]), len(idx)))
            for c, j in enumerate(idx):
                z = z0.copy(); h = steps[j] if z[j] + steps[j] <= hi[j] else -steps[j]
                z[j] += h
                r = snd.flow(z[4:], z[:4], fs, keep=False, start=cur["states"])
                J[:, c] = 0.0 if r is None else (snd.resid(r[0], z[4:])[0] - cur["res"]) / h
            D = steps[idx] * 3
            Js = J * D
            g = Js.T @ cur["res"]; A = Js.T @ Js
            need = False
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = z0.copy(); z[idx] += stp; z = np.clip(z, lo, hi)
        r = snd.flow(z[4:], z[:4], fs, keep=False, start=cur["states"])
        c = np.inf
        if r is not None:
            res, gn = snd.resid(r[0], z[4:]); c = float(res @ res)
        if log:
            log(f"   LM {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f}) F {np.round(z[:4], 3).tolist()}")
        if c < cur["chi2"]:
            rel = (cur["chi2"] - c) / cur["chi2"]
            cur = dict(ok=True, F=z[:4], x=z[4:], chi2=c, gain=gn, L=r[0], states=r[1], res=res)
            lam = max(lam / 3, 1e-3); need = True
            small = small + 1 if rel < tol else 0
            if small >= 2:
                break
        else:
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
    J = snd.judge(best["F"], best["x"], start=best["states"])
    polished = None
    if polish_bound is not None and J.get("ok") and J["chi2"] > polish_bound and \
            (best["chi2"] <= 1.5 * polish_bound or J["chi2"] <= 2 * polish_bound):
        # near the line, the two step rates disagreeing: a few steps downhill at the judge's own rate
        r = snd.flow(best["x"], best["F"], FS_JUDGE, keep=False, start=best["states"])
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
    model, th = S7.setup(grain=None, edge_s=0.02)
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
