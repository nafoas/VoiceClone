"""WORKPLAN Step 7.2 (blind recovery), round 1 only, as a feasibility test: can the game's inner search, with the
folds in it, find a candidate's ũ, and how long does it take?

The plan (6.1): "for each candidate and each sound, the candidate gets to find its best shape for that sound (a
quick inner search)", its own folds vibrating in it. Step 7.5b showed the folds' pulse depends on the tube, so the
inner search must move the folds against each shape it tries (the full pass). Here, on a fake made by the folds:
- the fake: the known mouth's ũ (the template), r5 folds tuned to his pitch at each of the ũ's 11 frames (settled
  runs, 0.8 s, read over 0.3 s), his harmonics, his level, noise from his error bars;
- a candidate: an anatomy (size and the shared parts fixed); its inner search moves the ũ's 8 width regions, the
  velum, and its folds (push, rest gap, damping; each frame's stiffness is whatever makes his pitch there);
- each try: the full pass at every frame, the folds started from the last try's settled state (0.2 s,
  step7_warm_start), the stiffness corrected to his pitch;
- least squares with finite-difference slopes taken in coarse steps (the full pass is rough at fine steps, 7.5b);
- the levels: per frame relative to the first harmonic, one level per stretch (as the fake).

Candidates: the true anatomy started from a wrong ũ (widths ±2.6 dB, folds' settings off), and a wrong anatomy
(size x1.08) started from the truth's ũ. The first must reach the fake's noise (chi2 per value ~1); the second is
what an elimination would judge.

    python scripts/onemouth/step7_inner_search.py [workers] -> analysis/onemouth/step7_inner_search.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
STRETCH = "6"
SHAPE = "6_ũ"
FOLDS0 = dict(zeta=0.06, dx0=0.016)
TOL = 2e-4               # the folds' pitch to 0.02 % of his (0.1 % moved harmonics as much as a width step)
_W = {}


def _init():
    import step3a_r5 as R5
    _W["M"] = R5.load("cover08")


def frame_job(task):
    """One frame on one tube: the folds from `state` (or cold), the stiffness corrected to the target pitch.
    Returns the pitch, the flow's harmonics (dB re the first), the settled state and the stiffness used."""
    if not _W:
        _init()
    import step7_warm_start as WS
    import step7_folds_fisher as FF
    from prince_voice.onemouth import folds as F
    kern, ps, stiff, zeta, dx0, state, target, K, tol = task
    M = _W["M"]
    runs = 0
    for it in range(6):
        if state is None:
            U, st = WS.run(M, ps, kern, stiff, 0.8, zeta=zeta, dx0=dx0); tail = 0.3
        else:
            U, st = WS.run(M, ps, kern, stiff, 0.2, state=state, zeta=zeta, dx0=dx0); tail = 0.1
        runs += 1
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=F.FS), tail=tail)
        if not m.get("osc"):
            return dict(ok=False, runs=runs)
        f0 = FF.precise_f0(U, F.FS, m["f0"], tail=tail)
        state = st
        if abs(f0 / target - 1) < tol:
            break
        stiff *= (target / f0) ** 2
    a = FF._amps(U, F.FS, f0, K, tail=tail)
    return dict(ok=True, f0=f0, L=20 * np.log10(np.maximum(a, 1e-30) / a[0]), state=state, stiff=stiff, runs=runs,
                pitch_off=f0 / target - 1)


class Candidate:
    """An anatomy (th's shared parts) and its ũ: x = 8 width coefficients, velum, log push scale, rest gap, log
    damping."""

    def __init__(self, pool, model, th, frames, data_levels, sig):
        self.pool, self.model, self.th = pool, model, th
        self.frames, self.y, self.sig = frames, data_levels, sig
        self.states = [None] * len(frames)
        self.stiff = [fr["stiff"] for fr in frames]
        self.evals = 0; self.runs = 0; self.seconds_folds = 0.0

    def unpack(self, x):
        th = self.th.copy()
        th.shapes[SHAPE]["c"] = np.array(x[:8], float)
        th.shapes[SHAPE]["velum"] = max(float(x[8]), 0.0)
        return th, dict(ps=float(np.exp(x[9])), dx0=float(x[10]), zeta=float(np.exp(x[11])))

    def levels(self, x, keep_state=True):
        """Every frame's predicted levels (before the stretch's level), and the pitch offsets."""
        from prince_voice.onemouth import identify as I
        from prince_voice.onemouth import hybrid as H
        th, fo = self.unpack(x)
        model = self.model
        fr_, fn_ = model.T[SHAPE]
        T = I.build_tract(model.SC, fr_, fn_, np.array([100.0]), th, SHAPE, None, "exact", sub="tree")
        kern = H.kernels(T, n=1 << 15)
        kern = {k: kern[k] for k in ("ru", "rd", "tl", "Ze", "Zs")}
        tasks = [(kern, f["ps"] * fo["ps"], self.stiff[j], fo["zeta"], fo["dx0"], self.states[j], f["target"],
                  int(f["k"].max()), TOL) for j, f in enumerate(self.frames)]
        t0 = time.time()
        res = self.pool.map(frame_job, tasks)
        self.seconds_folds += time.time() - t0
        self.evals += 1; self.runs += sum(r["runs"] for r in res)
        out = []
        for j, (f, r) in enumerate(zip(self.frames, res)):
            if not r["ok"]:
                out.append(None)
                continue
            if keep_state:
                self.states[j] = r["state"]; self.stiff[j] = r["stiff"]
            fk = f["k"] * r["f0"]
            Tk = I.build_tract(model.SC, fr_, fn_, fk, th, SHAPE, None, "exact", sub="tree").build()
            Hdb = 20 * np.log10(np.abs(Tk.voiced()["H_tube"]) + 1e-30)
            out.append(r["L"][f["k"] - 1] + Hdb)
        return out

    def resid(self, x, keep_state=True):
        L = self.levels(x, keep_state)
        if any(v is None for v in L):
            return np.full(len(self.y), 30.0)          # silent folds: as bad as 30 error bars everywhere
        p = np.concatenate(L)
        w = 1 / self.sig ** 2
        g = float(np.sum(w * (self.y - p)) / np.sum(w))
        return (p + g - self.y) / self.sig


def make_fake(pool, model, th, seed=0):
    """The ũ's frames from the folds on the known mouth (settled, tuned to his pitch), with his noise."""
    import step7_folds_fisher as FF
    PF = json.loads((OUT / "step7_folds_pulses_frames.json").read_text())["stretches"][STRETCH]
    byi = {r["i"]: r for r in PF}
    frames = []
    for i, frm in enumerate(model.data[STRETCH]["frames"]):
        r = byi[i]
        frames.append(dict(i=i, k=frm["k"], sig=frm["sig"], target=frm["f0"], ps=r["ps"], stiff=r["stiff"]))
    cand = Candidate(pool, model, th, frames, None, None)
    x_true = np.r_[th.shapes[SHAPE]["c"], th.shapes[SHAPE]["velum"], 0.0, FOLDS0["dx0"], np.log(FOLDS0["zeta"])]
    # settle cold on the true tube, then once more warm at the corrected stiffness
    L = cand.levels(x_true); L = cand.levels(x_true)
    rng = np.random.default_rng(seed)
    y = np.concatenate([l + rng.normal(0, f["sig"]) for l, f in zip(L, frames)])
    sig = np.concatenate([f["sig"] for f in frames])
    for f, s in zip(frames, cand.stiff):
        f["stiff"] = s
    return frames, y, sig, x_true, cand


def search(cand, x0, lo, hi, max_nfev, label):
    from scipy.optimize import least_squares
    t0 = time.time()
    steps = np.r_[np.full(8, 0.05), 0.01, 0.05, 0.001, 0.05]        # coarse: the full pass is rough at fine steps
    hist = []

    def fun(x):                 # a trial point: its folds' state is not kept (it may be rejected)
        r = cand.resid(x, keep_state=False)
        hist.append(float(r @ r))
        return r

    def jac(x):                 # an accepted point: its settled folds become the next tries' start
        r0 = cand.resid(x, keep_state=True)
        J = np.zeros((len(r0), len(x)))
        for j in range(len(x)):
            xp = x.copy(); h = steps[j] if x[j] + steps[j] <= hi[j] else -steps[j]
            xp[j] += h
            J[:, j] = (cand.resid(xp, keep_state=False) - r0) / h
        return J
    sol = least_squares(fun, np.clip(x0, lo + 1e-9, hi - 1e-9), jac=jac, bounds=(lo, hi), method="trf",
                        x_scale=steps, max_nfev=max_nfev, ftol=1e-4, xtol=1e-6)
    r = sol.fun
    out = dict(label=label, chi2_start=hist[0], chi2_end=float(r @ r), values=len(r),
               chi2_per_value_end=float(r @ r / len(r)), beyond_3_bars_pct=float(100 * np.mean(np.abs(r) > 3)),
               nfev=int(sol.nfev), status=int(sol.status), seconds=round(time.time() - t0),
               evaluations=cand.evals, folds_runs=cand.runs, x_end=[float(v) for v in sol.x], history=hist)
    print(label, json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items()
                             if k not in ("x_end", "history")}), flush=True)
    return out, sol.x


def main(workers=4):
    import multiprocessing as mp
    import step7_identify as S7
    from prince_voice.onemouth import identify as I
    t00 = time.time()
    model, th = S7.setup(grain=None)
    out = dict(stretch=STRETCH, shape=SHAPE)
    with mp.get_context("spawn").Pool(workers, initializer=_init) as pool:
        frames, y, sig, x_true, cand0 = make_fake(pool, model, th)
        out["fake"] = dict(frames=len(frames), values=int(len(y)), seconds=round(time.time() - t00))
        print("fake made:", out["fake"], flush=True)
        lo = np.r_[np.full(8, -3.0), 0.0, np.log(0.5), 0.0, np.log(0.02)]
        hi = np.r_[np.full(8, 3.0), 1.0, np.log(2.5), 0.05, np.log(0.3)]
        # the truth itself (its chi2 should be ~ values: noise only)
        c = Candidate(pool, model, th, frames, y, sig)
        c.states = list(cand0.states); c.stiff = list(cand0.stiff)
        r = c.resid(x_true)
        out["truth"] = dict(chi2=float(r @ r), chi2_per_value=float(r @ r / len(r)))
        print("truth:", out["truth"], flush=True)
        rng = np.random.default_rng(11)
        # 1. the true anatomy, a wrong start
        x0 = x_true.copy()
        x0[:8] = rng.normal(0, 0.3, 8); x0[9] = np.log(1.2); x0[10] = 0.018; x0[11] = np.log(0.072)
        c1 = Candidate(pool, model, th, frames, y, sig)
        res1, x1 = search(c1, x0, lo, hi, 40, "true anatomy, wrong start")
        res1["x_true"] = [float(v) for v in x_true]
        res1["widths_off_db"] = [round(8.686 * (a - b), 2) for a, b in zip(x1[:8], x_true[:8])]
        out["true_anatomy"] = res1
        # 2. a wrong anatomy: size x1.08, started from the truth's ũ
        th2 = th.copy(); th2.shared["scale"] = float(np.log(1.08))
        c2 = Candidate(pool, model, th2, frames, y, sig)
        res2, _ = search(c2, x_true.copy(), lo, hi, 40, "size x1.08, true start")
        out["wrong_size"] = res2
    out["seconds"] = round(time.time() - t00)
    out["fixes"] = ("trial points do not overwrite the folds' warm state; the pitch tuned to 0.02 % (the first run, "
                    "step7_inner_search_first.json, kept every trial's state and tuned to 0.1 %)")
    (OUT / "step7_inner_search.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


def basin(workers=4):
    """How close must a start be? The true anatomy from starts with only the widths off (rms 0.9 and 1.7 dB), and
    with only the folds' settings off."""
    import multiprocessing as mp
    import step7_identify as S7
    t00 = time.time()
    model, th = S7.setup(grain=None)
    out = {}
    with mp.get_context("spawn").Pool(workers, initializer=_init) as pool:
        frames, y, sig, x_true, cand0 = make_fake(pool, model, th)
        lo = np.r_[np.full(8, -3.0), 0.0, np.log(0.5), 0.0, np.log(0.02)]
        hi = np.r_[np.full(8, 3.0), 1.0, np.log(2.5), 0.05, np.log(0.3)]
        rng = np.random.default_rng(23)
        starts = []
        for sd_db in (0.9, 1.7):
            x0 = x_true.copy(); x0[:8] = rng.normal(0, sd_db / 8.686, 8); starts.append((f"widths off {sd_db} dB rms", x0))
        x0 = x_true.copy(); x0[9] = np.log(1.2); x0[10] = 0.018; x0[11] = np.log(0.072)
        starts.append(("folds' settings off (push x1.2, gap +0.002 cm, damping x1.2)", x0))
        for lab, x0 in starts:
            c = Candidate(pool, model, th, frames, y, sig)
            res, x1 = search(c, x0, lo, hi, 40, lab)
            res["widths_off_db_start"] = [round(8.686 * (a - b), 2) for a, b in zip(x0[:8], x_true[:8])]
            res["widths_off_db_end"] = [round(8.686 * (a - b), 2) for a, b in zip(x1[:8], x_true[:8])]
            out[lab] = res
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_inner_search_basin.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "basin":
        basin()
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
