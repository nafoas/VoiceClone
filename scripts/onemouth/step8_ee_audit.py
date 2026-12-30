"""The audit of rung 2 (Da Boss 12-27, "Check the ee's first"; the climb's safeguard, WORKPLAN Step 8): why every mouth
that reached the iː's fails them the same way.

  free <st> [start]   the best ANY mouth can do on one iː alone: its anatomy (8), the folds' size and damping, and the
                      iː's own push, rest gap, shape and movements all free together (25 unknowns), moved downhill to
                      its end from `start` (m35: mouth 35's rung-2 point; default), judged at 176.4 kHz; its misfit
                      split into the edge frames (within 20 ms of the stretch's ends) and the middle, and into the
                      mean shape and the frame-to-frame part. Writes analysis/onemouth/step8_ee_audit_free_<st>_<start>.json.

  tube <st> [n_starts]  the tube alone: mouth 35's folds' flow at each harmonic held (its source), and the tube made
                      as free as the test asks, in four nested steps: (A) still (the anatomy 8 and the iː's shape 9);
                      (B) the climb's movements (lips, tongue, velum: straight lines); (C) every region and the velum
                      moving in a straight line, and the level too; (D) every region on a curve (start, middle, end),
                      and the level on a curve. Each on all its frames and on its middle (the edges' 20 ms left out),
                      from several starts, least squares within the ranges (the widths' ±3, the 1-D tube's limit) and
                      once more with the widths' range opened (to see whether that limit binds). Writes
                      analysis/onemouth/step8_ee_audit_tube_<st>.json. A diagnostic: the real folds' flow would change
                      with the tube; holding it asks only what the tube can make.

  held <st> [start]   the search's own question for one mouth (start: m35 or a variation's name): its anatomy and
                      folds held, the iː's shape and the climb's movements (lips, tongue, velum) found on the tube
                      alone (its flow held) from several starts; then the real folds run at the best shape (the true
                      misfit at 88.2 kHz), and the iː's own unknowns moved downhill from there as the climb does.
                      Writes analysis/onemouth/step8_ee_audit_held_<st>_<start>.json.

  branch <st>         the side-branch test: the best tube (D, the iː's middle) with one more resonance and
                      anti-resonance pair (the mark a side branch leaves: a zero and a pole, each its frequency and
                      width, free within 1.5-7 kHz), the same for all its frames. Writes ..._branch_<st>.json.

If a free mouth makes the iː within its bound, the iː's failure is the mouth fitted on the ũ (another mouth could
pass). If not even a free mouth can, the cause is not the mouth: the physics, the measurement or the method
(brought to Da Boss before anything changes, RULE ZERO).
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
RAW = ROOT / "out/onemouth/step8_climb_raw"


def split(cl, z, st, res):
    """The misfit split: the edge frames (within 20 ms of the stretch's ends) and the middle; the mean shape (each
    harmonic's mean over the frames) and the frame-to-frame part."""
    from prince_voice.onemouth import clip as C
    from step7_game_lf import bound
    snd = cl.sound(z[:8], st); fr = snd.frames
    off = np.cumsum([0] + [len(f["k"]) for f in fr])
    a, b = C.SEGMENTS[int(st)][1:]
    edge = [(f["t"] - a) < 0.02 or (b - f["t"]) < 0.02 for f in fr]
    ce = float(sum(res[off[j]:off[j + 1]] @ res[off[j]:off[j + 1]] for j in range(len(fr)) if edge[j]))
    ne = int(sum(off[j + 1] - off[j] for j in range(len(fr)) if edge[j]))
    ks = np.concatenate([f["k"] for f in fr])
    mean_part = float(sum(np.sum(ks == k) * np.mean(res[ks == k]) ** 2 for k in np.unique(ks)))
    n = len(res); c = float(res @ res)
    return dict(chi2=c, n=n, bound=float(bound(n)), edge_frames=int(sum(edge)), chi2_edges=ce, n_edges=ne,
                chi2_middle=c - ce, n_middle=n - ne, bound_middle=float(bound(n - ne)),
                chi2_mean_shape=mean_part, chi2_frame_to_frame=c - mean_part,
                per_frame=[float(res[off[j]:off[j + 1]] @ res[off[j]:off[j + 1]] / (off[j + 1] - off[j]))
                           for j in range(len(fr))])


def free(st, start="m35", iters=80):
    import step8_rungs as R
    t0 = time.time()
    S.use_pool(4)
    cl2 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    cl = R.Climber("his", [st])
    if start == "m35":
        c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    else:
        c = pickle.loads((RAW / f"his_{start}_final.pkl").read_bytes())
    F, x = cl2.parts(c["z"], st)
    z = cl.pack(c["z"][:8], c["z"][8], c["z"][9], {st: (F, x)})
    p = R.start_point(cl, z, {st: c["per"][st]["states"]}, sts=[st])
    assert p.get("ok"), "silent at its start"
    s0 = split(cl, p["z"], st, p["per"][st]["res"])
    lg = lambda s: print(time.strftime("%H:%M ") + s, flush=True)  # noqa: E731
    lg(f"iː {st} from {start}: {p['chi2']:.1f} (edges {s0['chi2_edges']:.0f}, middle {s0['chi2_middle']:.0f})")
    cur = R.lm(cl, p, list(range(cl.n)), iters=iters, log=lg)
    s1 = split(cl, cur["z"], st, cur["per"][st]["res"])
    lg(f"iː {st}: free mouth {cur['chi2']:.1f} (edges {s1['chi2_edges']:.0f}, middle {s1['chi2_middle']:.0f} against "
       f"{s1['bound_middle']:.0f}); judging")
    J = R.judge(cl, cur)
    out = dict(st=st, start=start, before=s0, after=s1, hist=cur.get("hist"), judged=J["rungs"],
               mouth=R.describe(cl, cur), at_range_edges=[int(j) for j in range(cl.n)
                                                          if min(cur["z"][j] - cl.lo[j], cl.hi[j] - cur["z"][j])
                                                          < 0.01 * (cl.hi[j] - cl.lo[j])],
               seconds=round(time.time() - t0))
    (RAW / f"his_ee_audit_free_{st}_{start}.pkl").write_bytes(pickle.dumps(cur))
    (OUT / f"step8_ee_audit_free_{st}_{start}.json").write_text(json.dumps(out, indent=1, default=float))
    lg(f"iː {st}: judged {json.dumps({k: v['chi2'] for k, v in J['rungs'].items()}, default=float)} "
       f"({out['seconds']} s)")
    S.close_pool()
    return out


VARIANTS = ("A_still", "B_climb_moves", "C_all_lines", "D_all_curves")


PER_FRAME = True    # a moving shape: each frame's tube solved at its own harmonics (TubeFit._frame_db; the same numbers)


class TubeFit:
    """The iː's misfit with the source (mouth 35's flow at each harmonic) held and the tube free."""

    def __init__(self, cl, st, L, anat0, x0, middle=False, wide=False):
        from prince_voice.onemouth import clip as C
        import step8_move as MV
        self.cl, self.st, self.MV = cl, st, MV
        snd = cl.sound(anat0, st)
        fr = snd.frames
        a, b = C.SEGMENTS[int(st)][1:]
        keep = [j for j, f in enumerate(fr) if not middle or not ((f["t"] - a) < 0.02 or (b - f["t"]) < 0.02)]
        off = np.cumsum([0] + [len(f["k"]) for f in fr])
        self.keep = keep
        self.frames = [fr[j] for j in keep]
        sel = np.concatenate([np.arange(off[j], off[j + 1]) for j in keep])
        self.y, self.sw, self.L = snd.y[sel], snd.sig_w[sel], np.asarray(L, float)[sel]
        self.fk = snd.fk[sel]
        self.s = np.asarray(snd.s)[keep]
        self.nk = [len(f["k"]) for f in self.frames]
        self.shape = snd.shape
        import step8_rungs as R
        self.alo, self.ahi = cl.lo[:8], cl.hi[:8]
        w = 6.0 if wide else 0.0
        self.xlo = np.r_[S.X_LO[:8] - w, S.X_LO[8]]; self.xhi = np.r_[S.X_HI[:8] + w, S.X_HI[8]]
        self.anat0, self.x0 = np.asarray(anat0, float), np.asarray(x0, float)

    def layout(self, v):
        n = dict(A_still=0, B_climb_moves=3, C_all_lines=9 + 1, D_all_curves=18 + 2)[v]
        lo = np.r_[self.alo, self.xlo]; hi = np.r_[self.ahi, self.xhi]
        if v == "B_climb_moves":
            lo = np.r_[lo, -2.0, -1.5, -1.0]; hi = np.r_[hi, 2.0, 1.5, 1.0]
        elif v == "C_all_lines":
            lo = np.r_[lo, [-3.0] * 8, -1.0, -20.0]; hi = np.r_[hi, [3.0] * 8, 1.0, 20.0]
        elif v == "D_all_curves":
            lo = np.r_[lo, [-3.0] * 8, -1.0, [-3.0] * 8, -1.0, -20.0, -20.0]
            hi = np.r_[hi, [3.0] * 8, 1.0, [3.0] * 8, 1.0, 20.0, 20.0]
        return 17 + n, lo, hi

    def shapes(self, v, q):
        """Each frame's shape (8 widths, velum) and level offset (dB) along the path."""
        x = q[8:17]; m = q[17:]
        out = []
        for s in self.s:
            xj = x.copy(); lev = 0.0
            if v == "B_climb_moves":
                xj[7] += s * m[0]; xj[:8] += s * m[1] * self.MV.TONGUE; xj[8] += s * m[2]
            elif v == "C_all_lines":
                xj += s * m[:9]; lev = m[9] * (s - 0.5)
            elif v == "D_all_curves":
                xj += s * m[:9] + 4 * s * (1 - s) * m[9:18]; lev = m[18] * (s - 0.5) + m[19] * 4 * s * (1 - s)
            xj[8] = max(xj[8], 0.0)
            out.append((xj, lev))
        return out

    def _frame_db(self, th, f):
        """One frame's tube (dB) at its own harmonics: the numbers Model.H_shape gives there on the stretch's union of
        frequencies (each frequency solved on its own; the head's series sized for the union's top, as there), in a
        fraction of the time when each frame has its own shape."""
        from prince_voice.onemouth import calc as K
        from prince_voice.onemouth import identify as I
        m = self.cl.model
        fr, fn = m.T[self.shape]
        top = 2 * np.pi * float(np.max(m.freqs[self.st]))
        K.HEAD_W_TOP[0] = top
        try:
            Tr = I.build_tract(m.SC, fr, fn, f["k"] * f["f0"], th, self.shape, m.grain, m.form).build()
            H = Tr.voiced()["H_tube"]
        finally:
            K.HEAD_W_TOP[0] = None
        return 20 * np.log10(np.abs(H) + 1e-30)

    def tube_db(self, v, q, snd):
        """Every frame's tube (dB) at its harmonics, its level offset added, concatenated. A still shape: one solve
        on the stretch's union of frequencies (Model.H_shape, cached); a moving one (PER_FRAME): each frame at its own
        harmonics (the same numbers)."""
        own = PER_FRAME and self.cl.model.form != "engine" and v != "A_still"
        cache, tube = {}, []
        for (xj, lev), f in zip(self.shapes(v, q), self.frames):
            if own:
                tube.append(self._frame_db(S.Sound.with_x(snd, xj), f) + lev)
                continue
            key = tuple(np.round(xj, 12))
            if key not in cache:
                cache[key] = self.cl.model.H_shape(S.Sound.with_x(snd, xj), self.shape, [self.st])
            fs, Hdb = cache[key]
            tube.append(np.interp(f["k"] * f["f0"], fs, Hdb) + lev)
        return tube

    def resid(self, v, q):
        from prince_voice.onemouth import identify as I
        snd = self.cl.sound(q[:8], self.st)
        tube = self.tube_db(v, q, snd)
        mic = I.mic_db(self.fk, snd.th.shared["mic_tilt"])
        p = self.L + np.concatenate(tube) + mic
        w = 1 / self.sw ** 2
        g = float(np.sum(w * (self.y - p)) / np.sum(w))
        return (p + g - self.y) / self.sw

    def lift(self, v_from, q, v_to):
        """A fit of one variant as the same tube in the next (nested exactly: the same frames' shapes and levels)."""
        q = np.asarray(q, float); base = q[:17]
        if v_from == "A_still":
            m = np.zeros(0); d1 = np.zeros(9); lev1 = 0.0
        elif v_from == "B_climb_moves":
            d1 = np.r_[np.zeros(7), q[17], 0.0] + np.r_[q[18] * self.MV.TONGUE, 0.0] + np.r_[np.zeros(8), q[19]]
            lev1 = 0.0
        elif v_from == "C_all_lines":
            d1 = q[17:26]; lev1 = q[26]
        else:
            return q
        if v_to == "B_climb_moves":
            assert v_from == "A_still"; return np.r_[base, 0.0, 0.0, 0.0]
        if v_to == "C_all_lines":
            return np.r_[base, d1, lev1]
        if v_to == "D_all_curves":
            return np.r_[base, d1, np.zeros(9), lev1, 0.0]
        return base

    def fit(self, v, q0, max_nfev=150):
        from scipy.optimize import least_squares
        n, lo, hi = self.layout(v)
        assert len(q0) == n, (v, len(q0), n)
        q0 = np.clip(q0, lo + 1e-9, hi - 1e-9)
        r = least_squares(lambda q: self.resid(v, q), q0, bounds=(lo, hi), diff_step=1e-3, x_scale=0.1,
                          max_nfev=max_nfev, method="trf")
        rr = self.resid(v, r.x)
        return dict(chi2=float(rr @ rr), q=r.x.tolist(), nfev=int(r.nfev), status=int(r.status),
                    at_edges=[int(j) for j in range(n) if min(r.x[j] - lo[j], hi[j] - r.x[j]) < 1e-3])


def pz_db(f, fz, bz, fp, bp):
    """A zero and a pole (second-order sections, 0 dB at low frequency), in dB."""
    def sec(f0, b):
        return 10 * np.log10((1 - (f / f0) ** 2) ** 2 + (f * b / f0 ** 2) ** 2 + 1e-12)
    return sec(fz, bz) - sec(fp, bp)


def branch(st, n_starts=8):
    import step8_rungs as R
    from scipy.optimize import least_squares
    from scipy.stats import qmc
    from step7_game_lf import bound
    t0 = time.time()
    cl = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    F, x = cl.parts(c["z"], st)
    d = json.loads((OUT / f"step8_ee_audit_tube_{st}.json").read_text())
    T = TubeFit(cl, st, c["per"][st]["L"], c["z"][:8], x[:9], middle=True)
    qD = np.asarray(d["runs"]["middle"]["D_all_curves"]["q"])
    n, lo, hi = T.layout("D_all_curves")
    plo, phi = np.r_[1500, 50, 1500, 50], np.r_[7000, 2000, 7000, 2000]
    sc = np.r_[np.full(n, 0.1), 100, 50, 100, 50]
    f = lambda q: T.resid("D_all_curves", q[:n]) + pz_db(T.fk, *q[n:]) / T.sw  # noqa: E731
    lg = lambda s: print(time.strftime("%H:%M ") + f"iː {st}: " + s, flush=True)  # noqa: E731
    fits = []
    for i, u in enumerate(qmc.Sobol(2, scramble=True, seed=3).random(n_starts)):
        fz, fp = 1500 + u * 5500
        q0 = np.r_[qD, fz, 300, fp, 300]
        r = least_squares(f, q0, bounds=(np.r_[lo, plo], np.r_[hi, phi]), diff_step=1e-3, x_scale=sc, max_nfev=150,
                          method="trf")
        rr = f(r.x)
        fits.append(dict(start=[float(fz), float(fp)], chi2=float(rr @ rr), pz=r.x[n:].tolist(), q=r.x.tolist()))
        lg(f"branch from zero {fz:.0f}, pole {fp:.0f}: {rr @ rr:.1f} (zero {r.x[n]:.0f} Hz w {r.x[n+1]:.0f}, pole "
           f"{r.x[n+2]:.0f} Hz w {r.x[n+3]:.0f})")
    b = min(fits, key=lambda q: q["chi2"])
    rD = T.resid("D_all_curves", qD)
    out = dict(st=st, n=len(T.y), bound=float(bound(len(T.y))), chi2_D=float(rD @ rD), chi2_branch=b["chi2"],
               best=b, fits=[{k: q[k] for k in ("start", "chi2", "pz")} for q in fits], seconds=round(time.time() - t0))
    (OUT / f"step8_ee_audit_branch_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    lg(f"middle: D {rD @ rD:.1f} -> with one branch {b['chi2']:.1f} (bound {bound(len(T.y)):.0f})")
    return out


def tube(st, n_starts=6):
    """The four nested tube fits, on all frames and on the middle, from several starts (see the module's note)."""
    import step8_rungs as R
    from step7_game_lf import bound
    from scipy.stats import qmc
    t0 = time.time()
    cl2 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    F, x = cl2.parts(c["z"], st)
    anat0 = c["z"][:8]; L = c["per"][st]["L"]
    lg = lambda s: print(time.strftime("%H:%M ") + f"iː {st}: " + s, flush=True)  # noqa: E731
    out = dict(st=st, note="source held (mouth 35's flow at each harmonic); the tube as free as each variant",
               runs={})
    tmpl = np.r_[np.zeros(8), cl2.th.shapes[cl2.model.data[st]["shape"]]["velum"]]
    for part in ("all", "middle"):
        T = TubeFit(cl2, st, L, anat0, x[:9], middle=(part == "middle"))
        n = len(T.y)
        # the starts: mouth 35's (its anatomy and this iː's start shape), the template iː with its anatomy, and
        # space-filling anatomies and shapes about mouth 35's (within the ranges)
        q35 = np.r_[anat0, x[:9]]
        starts = [("m35", q35), ("template_shape", np.r_[anat0, tmpl])]
        u = qmc.Sobol(17, scramble=True, seed=1).random(max(n_starts - 2, 0))
        _, lo, hi = T.layout("A_still")
        for i, uu in enumerate(u):
            starts.append((f"spread{i}", lo + uu * (hi - lo)))
        best = None
        res = {}
        prev = None
        for v in VARIANTS:
            fits = []
            if prev is not None:
                q_in = T.lift(prev, best, v)
                r_in = T.resid(v, q_in)
                lg(f"{part} {v}: starts at {prev}'s best ({r_in @ r_in:.1f}, nested)")
            for name, q0 in (starts if v == "A_still" else [("nested", q_in)]):
                f = T.fit(v, q0); f["start"] = name; fits.append(f)
                lg(f"{part} {v} from {name}: {f['chi2']:.1f} / {n} (bound {bound(n):.0f}; {f['nfev']} evaluations)")
            b = min(fits, key=lambda f: f["chi2"])
            best = np.asarray(b["q"]); prev = v
            res[v] = dict(best=b["chi2"], n=n, bound=float(bound(n)), fits=[{k: f[k] for k in
                                                                              ("start", "chi2", "nfev", "at_edges")}
                                                                             for f in fits], q=b["q"])
        Tw = TubeFit(cl2, st, L, anat0, x[:9], middle=(part == "middle"), wide=True)
        fw = Tw.fit("D_all_curves", best)
        lg(f"{part} D with the widths' range opened: {fw['chi2']:.1f}")
        res["D_widths_opened"] = dict(best=fw["chi2"], at_edges=fw["at_edges"], q=fw["q"])
        out["runs"][part] = res
        (OUT / f"step8_ee_audit_tube_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_ee_audit_tube_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def held(st, start="m35", n_spread=6, iters=40):
    import step8_rungs as R
    from scipy.optimize import least_squares
    from scipy.stats import qmc
    t0 = time.time()
    cl = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    src = "his_r2_35_final.pkl" if start == "m35" else f"his_{start}_final.pkl"
    c = pickle.loads((RAW / src).read_bytes())
    F, x = cl.parts(c["z"], st)
    anat = c["z"][:8]
    lg = lambda s: print(time.strftime("%H:%M ") + f"iː {st} ({start}): " + s, flush=True)  # noqa: E731
    T = TubeFit(cl, st, c["per"][st]["L"], anat, x[:9])
    _, lo, hi = T.layout("B_climb_moves"); lo, hi = lo[8:], hi[8:]
    f = lambda q: T.resid("B_climb_moves", np.r_[anat, q])  # noqa: E731
    tmpl = np.r_[np.zeros(8), cl.th.shapes[cl.model.data[st]["shape"]]["velum"]]
    starts = [("climb", np.r_[x[:9], x[10:13]]), ("template_shape", np.r_[tmpl, 0, 0, 0])]
    for i, u in enumerate(qmc.Sobol(12, scramble=True, seed=2).random(n_spread)):
        starts.append((f"spread{i}", lo + u * (hi - lo)))
    fits = []
    for name, q0 in starts:
        r = least_squares(f, np.clip(q0, lo + 1e-9, hi - 1e-9), bounds=(lo, hi), diff_step=1e-3, x_scale=0.1,
                          max_nfev=300, method="trf")
        rr = f(r.x); fits.append(dict(start=name, chi2=float(rr @ rr), q=r.x.tolist(), nfev=int(r.nfev)))
        lg(f"tube alone from {name}: {rr @ rr:.1f} ({r.nfev})")
    b = min(fits, key=lambda d: d["chi2"])
    q = np.asarray(b["q"])
    # the real folds at that shape: the iː's block with its shape and movements replaced (push, rest gap and the
    # push's movement kept)
    S.use_pool(4)
    z = c["z"].copy(); bl = cl.block(st)
    x_new = x.copy(); x_new[:9] = q[:9]; x_new[10:13] = q[9:12]
    z[bl[2]:bl[2] + len(x_new)] = x_new
    assert np.allclose(cl.parts(z, st)[1], x_new)
    p = R.start_point(cl, z, {st: c["per"][st]["states"]}, sts=[st])
    real0 = p.get("chi2")
    lg(f"the real folds at the tube's best: {real0} (the climb's own: {c['per'][st]['chi2']:.1f})")
    out = dict(st=st, start=start, climb_chi2=c["per"][st]["chi2"], tube_fits=[{k: d[k] for k in
                                                                                 ("start", "chi2", "nfev")}
                                                                                for d in fits],
               tube_best=b["chi2"], real_at_tube_best=real0)
    if p.get("ok"):
        cur = R.lm(cl, p, cl.block(st), iters=iters)
        out.update(real_after_refit=cur["chi2"], refit_hist=cur.get("hist"))
        lg(f"refitted as the climb does: {cur['chi2']:.1f}")
        cur.pop("states", None)
        (RAW / f"his_ee_audit_held_{st}_{start}.pkl").write_bytes(pickle.dumps(dict(z=cur["z"], chi2=cur["chi2"])))
    S.close_pool()
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_ee_audit_held_{st}_{start}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


if __name__ == "__main__":
    if sys.argv[1] == "branch":
        branch(sys.argv[2])
    elif sys.argv[1] == "held":
        for st in sys.argv[2].split(","):
            held(st, sys.argv[3] if len(sys.argv) > 3 else "m35")
    elif sys.argv[1] == "tube":
        tube(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    elif sys.argv[1] == "free":
        for st in sys.argv[2].split(","):
            free(st, sys.argv[3] if len(sys.argv) > 3 else "m35")
