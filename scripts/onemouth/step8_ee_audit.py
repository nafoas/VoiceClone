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

    def resid(self, v, q):
        from prince_voice.onemouth import identify as I
        snd = self.cl.sound(q[:8], self.st)
        cache = {}
        tube = []
        for (xj, lev), f, nk in zip(self.shapes(v, q), self.frames, self.nk):
            key = tuple(np.round(xj, 12))
            if key not in cache:
                cache[key] = self.cl.model.H_shape(S.Sound.with_x(snd, xj), self.shape, [self.st])
            fs, Hdb = cache[key]
            tube.append(np.interp(f["k"] * f["f0"], fs, Hdb) + lev)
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


if __name__ == "__main__":
    if sys.argv[1] == "tube":
        tube(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 6)
    elif sys.argv[1] == "free":
        for st in sys.argv[2].split(","):
            free(st, sys.argv[3] if len(sys.argv) > 3 else "m35")
