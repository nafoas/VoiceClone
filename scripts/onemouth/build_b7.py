"""B7, the engine audit again on the finished engine (docs/ONE_MOUTH_BUILD.md).

    python scripts/onemouth/build_b7.py c2 [modes]    the audit's C2 (each voiced sound's tube free at mouth 35's size
                                                      and length, a smooth source, then one free pair) with the wide
                                                      tube on: step8_engine_audit_sized_{st}_1_wide{modes}.json
    python scripts/onemouth/build_b7.py joint [modes] every voiced sound on one anatomy: the eight shared numbers (size
                                                      and length included) one set for all; each sound's tube on its
                                                      curves and its smooth source its own (C's freedoms otherwise);
                                                      analysis/onemouth/build_b7_joint.json
    python scripts/onemouth/build_b7.py d7 [modes]    the folds (D) on the one-anatomy tubes: one fold shape (its four
                                                      numbers) and one fold size for every sound, each sound's push, gap
                                                      and damping its own; each sound's middle frame against the source
                                                      its joint fit needed (a level and a tilt free, as the audit's D2)
"""
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import multiprocessing as mp
import time

import numpy as np
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.identify import game_tube_defaults  # noqa: E402
game_tube_defaults()       # the game's tube: smooth and wide (Da Boss 12-30); STEP8_GRAIN / STEP8_WIDE_MODES override

C2_STS = ("17", "8", "14", "6", "11", "1", "3")     # the longest first


def lg(msg):
    print(time.strftime("%H:%M ") + msg, flush=True)


def _c2_job(task):
    st, modes = task
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    import step8_engine_audit as A
    from prince_voice.onemouth import identify as I
    t = time.time()
    g = I.engine_grain()                                   # the smooth tube (STEP8_GRAIN) gets its own files
    out = A.sized(st, 1.0, suffix=f"_wide{modes}" + ("" if g is None else f"_g{g}"))
    return st, {k: round(v["best"], 1) for k, v in out["runs"].items()}, out["bound"], round(time.time() - t)


def c2(modes="12", workers=4, sts=None):
    modes = int(modes)
    todo = C2_STS if not sts else tuple(sts.split(","))
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers)) as pool:
        for st, best, bound, sec in pool.imap_unordered(_c2_job, [(st, modes) for st in todo]):
            lg(f"b7 c2 {st} ({modes} modes, grain {os.environ.get('STEP8_GRAIN', 'none')}): {best}, bound {bound:.0f}, "
               f"{sec} s")


# ---- C2 again from a carried start -------------------------------------------------------------------------------
def _sized_ceiling(st, npz=0):
    """The ceiling class exactly as step8_engine_audit.sized builds it at x1 (mouth 35's size and length held)."""
    import pickle
    import step8_engine_audit as A
    import step8_rungs as R
    c = pickle.loads((A.RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", [st])
    anat0 = np.asarray(c["z"][:8], float).copy()
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    if st in c["per"]:
        L = np.asarray(c["per"][st]["L"], float)
    else:
        L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(anat0, st).frames]))
    C = A.Ceiling(cl, st, L, anat0, tmpl, npz=npz)
    for j in (0, 1):
        C.T.alo = C.T.alo.copy(); C.T.ahi = C.T.ahi.copy()
        C.T.alo[j] = anat0[j] - 1e-4; C.T.ahi[j] = anat0[j] + 1e-4
    return C


def _carry_job(task):
    """The plain tube's best curves fit carried onto this tube: first the tube asked to make that fit's sound (its
    levels as the target), then fitted to his clip from there; then one free pair, as sized()."""
    import json
    from scipy.stats import qmc
    import step8_engine_audit as A
    from prince_voice.onemouth import identify as I
    from step7_game_lf import bound
    st, modes, target, q0 = task
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    t = time.time()
    g = I.engine_grain()
    tag = f"{st}_1_wide{modes}" + ("" if g is None else f"_g{g}") + "_carried"
    C = _sized_ceiling(st)
    y = C.T.y.copy()
    C.T.y = np.asarray(target, float)
    m = C.fit("D_all_curves", np.asarray(q0, float))
    C.T.y = y
    r0 = C.resid("D_all_curves", np.asarray(m["q"]))
    out = dict(st=st, modes=modes, grain=g, n=len(y), bound=float(bound(len(y))), runs={},
               carried=dict(match_to_plain_fit=round(m["chi2"], 1), chi2_at_carried=round(float(r0 @ r0), 1)))
    d = C.fit("D_all_curves", np.asarray(m["q"]))
    out["runs"]["curves_smooth_source"] = dict(best=d["chi2"], q=d["q"], nfev=d["nfev"], at_edges=d["at_edges"],
                                               by_band=C.band_misfit("D_all_curves", d["q"]))
    (A.OUT / f"step8_engine_audit_sized_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    lg(f"b7 carried {st}: the plain fit matched to {m['chi2']:.1f}; at it {float(r0 @ r0):.1f}; curves {d['chi2']:.1f}"
       f" / bound {bound(len(y)):.0f}")
    C1 = _sized_ceiling(st, npz=1)
    fits = []
    for uu in qmc.Sobol(2, scramble=True, seed=3).random(4):
        fz, fp = 1500 + uu * 6000
        fits.append(C1.fit("D_all_curves", np.r_[d["q"], fz, 300.0, fp, 300.0]))
    b = min(fits, key=lambda f: f["chi2"])
    out["runs"]["curves_smooth_source_one_pair"] = dict(best=b["chi2"], q=b["q"], fits=[f["chi2"] for f in fits])
    out["seconds"] = round(time.time() - t)
    (A.OUT / f"step8_engine_audit_sized_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    return st, {k: round(v["best"], 1) for k, v in out["runs"].items()}, out["bound"], out["seconds"]


def carry(modes="12", grain="none", workers=4, sts=None):
    """C2's curves fit again on the wide tube (grain: none = the 40 steps, 4 = the smooth tube), started from the plain
    tube's own best fit carried over. The targets are made here on the plain tube (set explicitly), then the workers
    get the new tube."""
    import json
    os.environ["STEP8_GRAIN"] = "none"; os.environ["STEP8_WIDE_MODES"] = "1"   # the targets: the old tube's fits
    import step8_engine_audit as A
    from prince_voice.onemouth import identify as I
    assert I.plain_tube()
    todo = C2_STS if not sts else tuple(sts.split(","))
    tasks = []
    for st in todo:
        q = np.asarray(json.loads((A.OUT / f"step8_engine_audit_sized_{st}_1.json").read_text())
                       ["runs"]["curves_smooth_source"]["q"], float)
        C = _sized_ceiling(st)
        target = C.resid("D_all_curves", q) * C.T.sw + C.T.y
        tasks.append((st, int(modes), target.tolist(), q.tolist()))
    os.environ["STEP8_GRAIN"] = str(grain); os.environ["STEP8_WIDE_MODES"] = str(modes)
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers)) as pool:
        for st, best, bound, sec in pool.imap_unordered(_carry_job, tasks):
            lg(f"b7 carried {st} ({modes} modes, grain {grain}): {best}, bound {bound:.0f}, {sec} s")


# ---- C3b: closed side tubes (the audit's open candidate) --------------------------------------------------------
ST_LO = np.log([0.003, 0.3]); ST_HI = np.log([0.6, 6.0])    # a side tube's area (cm2) and length (cm), template sizes


def H_sidetubes(model, th, shape, stretches, tubes):
    """model.H_shape with closed side tubes [(host template section, log area, log length)] in the template's sizes
    (scaled with his size as build_tract scales the pockets), each joined at the end of its host section on the
    plane wave, its walls the main tube's there, its losses the main tube's law."""
    from prince_voice.onemouth import identify as I, calc as K
    fs = np.unique(np.concatenate([model.freqs[s_] for s_ in stretches]))
    fr, fn = model.T[shape]
    T = I.build_tract(model.SC, fr, fn, fs, th, shape, model.grain, model.form)
    sc = float(np.exp(th.shared["scale"]))
    ends = np.cumsum(np.asarray(fr["lengths"], float) * sc * float(np.exp(th.shared.get("length", 0.0))))
    nsl = len(np.asarray(T.tube.A))
    per = nsl // len(ends)
    for j, (h, la, ll) in enumerate(tubes):
        a, l = float(np.exp(la)) * sc * sc, float(np.exp(ll)) * sc
        n = max(2, int(np.ceil(l / 0.3)))
        wall = None
        if T.tube.wall is not None:
            i = min(nsl - 1, (int(h) + 1) * per - 1)
            wall = tuple(float(np.broadcast_to(np.asarray(v, float), (nsl,))[i]) for v in T.tube.wall)
        T.tube.kids.append((float(ends[int(h)]), K.Pipe(np.full(n, a), np.full(n, l / n), wall=wall,
                                                        loss=T.tube.loss, end="closed", name=f"sidetube{j}")))
    B = T.build()
    return fs, 20 * np.log10(np.abs(B.voiced()["H_tube"]) + 1e-30)


def _ceiling_sidetubes_cls():
    import step8_engine_audit as A

    class CeilingSideTubes(A.Ceiling):
        """The ceiling class with closed side tubes (log area, log length each) at fixed host sections."""

        def __init__(self, cl, st, L, anat0, x0, hosts=(4,)):
            super().__init__(cl, st, L, anat0, x0, npz=0)
            self.hosts = tuple(hosts)

        def layout(self, v):
            n, lo, hi = super().layout(v)
            k = len(self.hosts)
            return n + 2 * k, np.r_[lo, np.tile(ST_LO, k)], np.r_[hi, np.tile(ST_HI, k)]

        def resid(self, v, q):
            import step8_folds as S
            from prince_voice.onemouth import identify as I
            T = self.T
            n0 = T.layout(v)[0]
            b = np.asarray(q[n0 + self.NSRC:], float).reshape(len(self.hosts), 2)
            tubes = [(h, *bb) for h, bb in zip(self.hosts, b)]
            snd = T.cl.sound(q[:8], T.st)
            cache, tube = {}, []
            for (xj, lev), f in zip(T.shapes(v, q[:n0]), T.frames):
                key = tuple(np.round(xj, 12))
                if key not in cache:
                    cache[key] = H_sidetubes(T.cl.model, S.Sound.with_x(snd, xj), T.shape, [T.st], tubes)
                fs, Hdb = cache[key]
                tube.append(np.interp(f["k"] * f["f0"], fs, Hdb) + lev)
            c = q[n0:n0 + self.NSRC]
            src = c[0] * self.u + c[1] * self.u ** 2 + c[2] * self.u ** 3 + c[3] * self.sv * self.u
            p = T.L + np.concatenate(tube) + I.mic_db(T.fk, snd.th.shared["mic_tilt"]) + src
            w = 1 / T.sw ** 2
            g = float(np.sum(w * (T.y - p)) / np.sum(w))
            return (p + g - T.y) / T.sw

        def fit(self, v, q0, max_nfev=150):
            from scipy.optimize import least_squares
            n, lo, hi = self.layout(v)
            q0 = np.clip(q0, lo + 1e-9, hi - 1e-9)
            r = least_squares(lambda q: self.resid(v, q), q0, bounds=(lo, hi), diff_step=1e-3, x_scale=0.1,
                              max_nfev=max_nfev, method="trf")
            rr = self.resid(v, r.x)
            return dict(chi2=float(rr @ rr), q=r.x.tolist(), nfev=int(r.nfev), p=n,
                        at_edges=[int(j) for j in range(n) if min(r.x[j] - lo[j], hi[j] - r.x[j]) < 1e-3])
    return CeilingSideTubes


def _tuned_tube(f_hz, scale, a=0.05):
    """A closed side tube (template sizes, log) whose quarter-wave resonance is f_hz at his size (its open end's
    correction 0.6 x its radius)."""
    A_ = a * scale ** 2
    l_ = 35000.0 / (4 * f_hz) - 0.6 * np.sqrt(A_ / np.pi)
    return np.clip(np.log([a, max(l_, 0.31 * scale) / scale]), ST_LO + 1e-6, ST_HI - 1e-6)


def sidetubes(st="8", suffix="_wide12", hosts="4,20,34"):
    """C3b: one closed side tube (above the larynx, mid-mouth, or under the front of the tongue), started tuned to
    the free pair's dip (and at 1.2x it, and at two widths), on C2's fit (`suffix`: which C2). The tube itself is
    whatever the environment sets (STEP8_WIDE_MODES, STEP8_GRAIN)."""
    import json
    import step8_engine_audit as A
    from step7_game_lf import bound
    t0 = time.time()
    d = json.loads((A.OUT / f"step8_engine_audit_sized_{st}_1{suffix}.json").read_text())
    qC = np.asarray(d["runs"]["curves_smooth_source"]["q"], float)
    qP = np.asarray(d["runs"]["curves_smooth_source_one_pair"]["q"], float)
    fz = float(qP[41]); scale = float(np.exp(qC[0]))
    C0 = _sized_ceiling(st)
    Cls = _ceiling_sidetubes_cls()
    out = dict(st=st, suffix=suffix, n=d["n"], bound=d["bound"], C2=d["runs"]["curves_smooth_source"]["best"],
               C2_one_pair=d["runs"]["curves_smooth_source_one_pair"]["best"], pair_zero_hz=fz, runs={})
    hl = [int(h) for h in str(hosts).split(",")]
    tag = f"{st}{suffix}" + ("" if hl == [4, 20, 34] else "_h" + "_".join(map(str, hl)))
    for hosts in [(h,) for h in hl]:
        CB = Cls(C0.T.cl, st, C0.T.L, C0.T.anat0, C0.T.x0, hosts=hosts)
        CB.T.alo, CB.T.ahi = C0.T.alo, C0.T.ahi                     # mouth 35's size and length held, as C2
        fits = []
        # the starts' lengths by the rigid quarter-wave rule: a thin tube's soft walls stiffen its air and damp its
        # ring (0.01-0.05 cm2: a dip of 0.5-4 dB, moved up ~18 %); a 0.2 cm2 tube rings where the rule says
        for lab, f0, a in (("tuned, wide", fz, 0.2), ("tuned", fz, 0.05), ("tuned x1.2, wide", 1.2 * fz, 0.2),
                           ("tuned, widest", fz, 0.5)):
            q0 = _tuned_tube(f0, scale, a)
            f = CB.fit("D_all_curves", np.r_[qC, q0]); f["start"] = lab; f["start_q"] = q0.tolist(); fits.append(f)
            lg(f"b7 c3b {st}, a side tube at section {hosts[0]}, {lab} ({f0:.0f} Hz): {f['chi2']:.1f} (bound "
               f"{d['bound']:.0f}; without {out['C2']:.1f}, free pair {out['C2_one_pair']:.1f})")
        b = min(fits, key=lambda f: f["chi2"])
        la, ll = b["q"][-2:]
        A_, L_ = float(np.exp(la)) * scale ** 2, float(np.exp(ll)) * scale
        out["runs"][str(hosts)] = dict(best=b["chi2"], start=b["start"], q=b["q"],
                                       tube=dict(host=hosts[0], area_cm2=A_, length_cm=L_,
                                                 quarter_wave_hz=35000.0 / (4 * (L_ + 0.6 * np.sqrt(A_ / np.pi)))),
                                       fits=[{k: f[k] for k in ("start", "start_q", "chi2", "nfev", "at_edges")}
                                             for f in fits],
                                       by_band=CB.band_misfit("D_all_curves", b["q"]))
        lg(f"b7 c3b {st}: best with a side tube at {hosts[0]}: {b['chi2']:.1f}; {A_:.3f} cm2 x {L_:.2f} cm, "
           f"~{out['runs'][str(hosts)]['tube']['quarter_wave_hz']:.0f} Hz")
        (A.OUT / f"build_b7_sidetubes_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (A.OUT / f"build_b7_sidetubes_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


# ---- one dip-and-peak shared by every sound ---------------------------------------------------------------------
def shared_pair(suffix="_wide12", sts="6,1,11,14,8,17,3"):
    """Each sound's tube held at its C2 curves fit (`suffix`), its smooth source (4 numbers) and level refitted (linear),
    and one resonance pair (zero and pole, each a frequency and a width) the same for every sound; against each sound's
    own pair on the same held tubes. The tube is whatever the environment sets (it must match the C2 fits')."""
    import json
    from scipy.optimize import least_squares
    from scipy.stats import qmc
    import step8_engine_audit as A
    import step8_ee_audit as EA
    t0 = time.time()
    sts = sts.split(",")
    S_ = {}
    for st in sts:
        d = json.loads((A.OUT / f"step8_engine_audit_sized_{st}_1{suffix}.json").read_text())
        q = np.asarray(d["runs"]["curves_smooth_source"]["q"], float)
        C = _sized_ceiling(st)
        r = C.resid("D_all_curves", q)
        base = r * C.T.sw + C.T.y                     # the fit's levels, its source and level included
        c = q[37:41]
        src = c[0] * C.u + c[1] * C.u ** 2 + c[2] * C.u ** 3 + c[3] * C.sv * C.u
        S_[st] = dict(p0=base - src, y=C.T.y, sw=C.T.sw, fk=C.T.fk,
                      M=np.c_[C.u, C.u ** 2, C.u ** 3, C.sv * C.u, np.ones(len(C.u))], chi2=float(r @ r),
                      bound=float(d["bound"]), n=int(d["n"]))
        lg(f"b7 shared pair: {st} held at {S_[st]['chi2']:.1f}")

    def one(st, pz):
        z = S_[st]
        t = z["p0"] + (EA.pz_db(z["fk"], *pz) if pz is not None else 0.0)
        Mw = z["M"] / z["sw"][:, None]
        b, *_ = np.linalg.lstsq(Mw, (z["y"] - t) / z["sw"], rcond=None)
        return (t + z["M"] @ b - z["y"]) / z["sw"]
    lo = np.array([1500.0, 40.0, 1500.0, 40.0]); hi = np.array([7500.0, 2500.0, 7500.0, 2500.0])
    sc = np.array([100.0, 50.0, 100.0, 50.0])

    def best_pair(stl, starts):
        fits = []
        for p0 in starts:
            r = least_squares(lambda v: np.concatenate([one(st, v * sc) for st in stl]), np.clip(p0, lo, hi) / sc,
                              bounds=(lo / sc, hi / sc), diff_step=1e-3, max_nfev=400, method="trf")
            fits.append((float(r.fun @ r.fun), (r.x * sc).tolist()))
        return min(fits)
    starts = [np.r_[fz, 120.0, fz * 1.1, 250.0] for fz in (2600.0, 2800.0, 3000.0)]
    starts += [lo + u * (hi - lo) for u in qmc.Sobol(4, scramble=True, seed=5).random(8)]
    out = dict(suffix=suffix, sounds={}, note=shared_pair.__doc__)
    tot0 = tot_own = 0.0
    for st in sts:
        r0 = one(st, None)
        c_own, p_own = best_pair([st], starts)
        out["sounds"][st] = dict(n=S_[st]["n"], bound=S_[st]["bound"], held=round(float(r0 @ r0), 1),
                                 own_pair=round(c_own, 1), own_pair_at=[round(v) for v in p_own])
        tot0 += float(r0 @ r0); tot_own += c_own
        lg(f"b7 shared pair: {st} its source refitted {r0 @ r0:.1f}; its own pair {c_own:.1f} at {np.round(p_own)}")
    c_sh, p_sh = best_pair(sts, starts)
    for st in sts:
        r = one(st, p_sh); out["sounds"][st]["shared_pair"] = round(float(r @ r), 1)
    out.update(total_held=round(tot0, 1), total_own_pairs=round(tot_own, 1), total_shared_pair=round(c_sh, 1),
               shared_pair_at=[round(v) for v in p_sh],
               share_of_own_gain=round((tot0 - c_sh) / max(tot0 - tot_own, 1e-9), 3), seconds=round(time.time() - t0))
    lg(f"b7 shared pair: total {tot0:.1f} held; own pairs {tot_own:.1f}; one shared pair {c_sh:.1f} at "
       f"{np.round(p_sh)} ({out['share_of_own_gain']:.0%} of the own pairs' gain); " +
       ", ".join(f"{st} {v['held']} -> {v['shared_pair']} (own {v['own_pair']})" for st, v in out["sounds"].items()))
    (A.OUT / f"build_b7_shared_pair{suffix}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


# ---- every sound on one anatomy --------------------------------------------------------------------------------
JOINT_STS = ("0", "1", "2", "3", "5", "6", "7", "8", "11", "14", "17")   # every voiced sound with middle frames
_JC = {}


def _ceiling(st):
    """The audit's Ceiling for one sound (its middle frames, D_all_curves, a smooth source), built once per worker."""
    if st not in _JC:
        import pickle
        import step8_engine_audit as A
        import step8_rungs as R
        c = pickle.loads((A.RAW / "his_r2_35_final.pkl").read_bytes())
        cl = R.Climber("his", [st])
        anat0 = np.asarray(c["z"][:8], float)
        shape = cl.model.data[st]["shape"]
        tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
        if st in c["per"]:
            L = np.asarray(c["per"][st]["L"], float)
        else:
            L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(anat0, st).frames]))
        _JC[st] = A.Ceiling(cl, st, L, anat0, tmpl)
    return _JC[st]


def _joint_init(modes):
    os.environ["STEP8_WIDE_MODES"] = str(modes)


_GF = {}


def _sound_resid(st, K):
    """One sound's misfit as a function of its numbers: the audit's Ceiling (8 regions with paths, a smooth source;
    41 numbers), or with K finer width bumps (build_grain.GrainFit on all its middle frames; 41 + K numbers)."""
    if not K:
        C = _ceiling(st)
        return lambda q: C.resid("D_all_curves", q)
    if (st, K) not in _GF:
        import build_grain as BG
        _GF[(st, K)] = BG.GrainFit(st, K)
    G = _GF[(st, K)]
    return lambda q: G.resid(q, "all")


def _joint_resid(task):
    st, q, K = task
    return _sound_resid(st, K)(np.asarray(q, float))


def _joint_jac(task):
    """One sound's rows of the Jacobian over its own unknowns (the 8 shared first), forward differences as the
    audit's fits (diff_step 1e-3, relative)."""
    st, q, lo, hi, K = task
    f = _sound_resid(st, K)
    q = np.asarray(q, float)
    r0 = f(q)
    J = np.zeros((len(r0), len(q)))
    for j in range(len(q)):
        h = 1e-3 * max(1.0, abs(q[j]))
        qj = q.copy()
        if qj[j] + h > hi[j]:
            h = -h
        qj[j] += h
        J[:, j] = (f(qj) - r0) / h
    return J


class Joint:
    """The stacked misfit of every sound, the 8 shared numbers one set; each sound's own block (33 numbers, or 33 + K
    with K finer width bumps, `bumps` {sound: K})."""

    def __init__(self, sts, pool, bumps=None):
        self.sts, self.pool = list(sts), pool
        self.K = [int((bumps or {}).get(st, 0)) for st in self.sts]
        C0 = _ceiling(self.sts[0])
        n, lo, hi = C0.layout("D_all_curves")                  # 41: the anatomy, the tube's 29, the source's 4
        self.nbs = [n - 8 + k for k in self.K]
        self.off = np.r_[8, 8 + np.cumsum(self.nbs)]
        self.lo = np.concatenate([lo[:8]] + [np.r_[lo[8:], np.full(k, -3.0)] for k in self.K])
        self.hi = np.concatenate([hi[:8]] + [np.r_[hi[8:], np.full(k, 3.0)] for k in self.K])
        self.rows = None

    def part(self, Q, i):
        return np.r_[Q[:8], Q[self.off[i]:self.off[i + 1]]]

    def resid(self, Q):
        rs = self.pool.map(_joint_resid, [(st, self.part(Q, i), self.K[i]) for i, st in enumerate(self.sts)],
                           chunksize=1)
        self.rows = [len(r) for r in rs]
        return np.concatenate(rs)

    def jac(self, Q):
        lo_i = [self.part(self.lo, i) for i in range(len(self.sts))]
        hi_i = [self.part(self.hi, i) for i in range(len(self.sts))]
        Js = self.pool.map(_joint_jac, [(st, self.part(Q, i), lo_i[i], hi_i[i], self.K[i])
                                        for i, st in enumerate(self.sts)], chunksize=1)
        J = np.zeros((sum(j.shape[0] for j in Js), len(Q)))
        r = 0
        for i, Ji in enumerate(Js):
            m = Ji.shape[0]
            J[r:r + m, :8] = Ji[:, :8]
            J[r:r + m, self.off[i]:self.off[i + 1]] = Ji[:, 8:]
            r += m
        return J


JOINT_FROM = (("smooth C2", "_wide12_g4"), ("smooth carried", "_wide12_g4_carried"), ("40 steps' wide C2", "_wide12"),
              ("old tube's C2", ""))


def _joint_candidates(st, K=0):
    """Every fit there is of one sound at mouth 35's anatomy (curves, a smooth source): (label, its 41 + K numbers;
    a fit without bumps gets its K bumps at zero, which is the same fit)."""
    import json
    import step8_engine_audit as A
    out = []
    for lab, suf in JOINT_FROM:
        p = A.OUT / f"step8_engine_audit_sized_{st}_1{suf}.json"
        if p.exists():
            run = json.loads(p.read_text())["runs"].get("curves_smooth_source")
            if run is not None:
                out.append((lab, np.r_[np.asarray(run["q"], float)[:41], np.zeros(K)]))
    g = A.OUT / "build_grain_ee.json"
    if g.exists():
        d = json.loads(g.read_text())
        f = d.get("final", {}).get(st)
        if f is not None and int(f.get("K", -1)) == K:
            out.append((f"the ee grain test's final fit ({K} bumps, all frames)", np.asarray(f["q"], float)))
        r = d.get("sounds", {}).get(st, {}).get("grains", {}).get(str(K))
        if r is not None:
            out.append((f"the ee grain test's fitting-half fit ({K} bumps)", np.asarray(r["q"], float)))
    return out


def _joint_score(task):
    st, q, K = task
    r = _sound_resid(st, K)(np.asarray(q, float))
    return float(r @ r)


def joint(modes="12", workers=4, max_nfev=60, sts=None, tag="", bumps="", size="", start=""):
    """Every voiced sound on one anatomy (B7). Starts: mouth 35's eight shared numbers; each sound's tube and source
    from whichever of its fits at mouth 35's anatomy fits it best on this tube (its own block), else the template's
    still shape. The tube is the environment's (the game's: the smooth wide tube); its file is named for it.
    bumps: "8:16,11:16,..." the sounds given K finer width bumps (build_grain), held through each sound.
    size: his size held at this factor of mouth 35's (as the C2 rounds hold it); start: another joint fit's tag on
    this tube to start from (its numbers, the size then set), for a size profile walked a step at a time."""
    import json
    import pickle
    from scipy.optimize import least_squares
    import step8_engine_audit as A
    from step7_game_lf import bound
    from prince_voice.onemouth import identify as I
    modes = int(modes); t0 = time.time()
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    g = I.engine_grain()
    c = pickle.loads((A.RAW / "his_r2_35_final.pkl").read_bytes())
    out_p = A.OUT / f"build_b7_joint{'' if g is None else f'_g{g}'}{tag}.json"
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers), initializer=_joint_init, initargs=(modes,)) as pool:
        bmp = {k: int(v) for k, v in (x.split(":") for x in bumps.split(",") if x)} if bumps else {}
        JF = Joint(JOINT_STS if not sts else sts.split(","), pool, bmp)
        Q0 = [np.asarray(c["z"][:8], float)]
        starts, own8 = {}, []
        for i_st, st in enumerate(JF.sts):
            K = JF.K[i_st]
            cands = _joint_candidates(st, K) if not start else []
            blk = None
            if cands:
                sc_ = pool.map(_joint_score, [(st, q, K) for _, q in cands], chunksize=1)
                i = int(np.argmin(sc_))
                blk = cands[i][1][8:]; own8.append(cands[i][1][:8])
                starts[st] = f"{cands[i][0]} ({sc_[i]:.1f}; " + ", ".join(f"{l} {v:.1f}" for (l, _), v in
                                                                          zip(cands, sc_)) + ")"
            if blk is None:
                C = _ceiling(st)
                n, lo, hi = C.layout("D_all_curves")
                blk = np.r_[C.T.x0, np.zeros(20), np.zeros(4), np.zeros(K)]; starts[st] = "the template, still"
            if not start:
                lg(f"b7 joint: {st} starts from {starts[st]}")
            Q0.append(blk)
        Q0 = np.clip(np.concatenate(Q0), JF.lo + 1e-9, JF.hi - 1e-9)

        def resize(V, d, velum=True):
            """The same tube in cm at a size e^d bigger: the length, every width, the nose's areas and the sinus's
            volume set back by d (log), 2d and 3d; the velum's opening by e^-2d. (The head, the nose's length and
            the side spaces still grow with him: the fit decides the rest.)"""
            V = V.copy(); V[1] -= d; V[4] -= 2 * d; V[6] -= 3 * d
            for i in range(len(JF.sts)):
                V[JF.off[i]:JF.off[i] + 8] -= 2 * d
                if velum:
                    V[JF.off[i] + 8] *= np.exp(-2 * d)
            return V
        if size:                                   # his size held; every range kept the same in cm
            D = np.log(float(size))
            s0 = float(c["z"][0]) + D
            JF.lo, JF.hi = resize(JF.lo, D, False), resize(JF.hi, D, False)
            JF.lo[0], JF.hi[0] = s0 - 1e-4, s0 + 1e-4
        if start:                                  # another joint fit on this tube: its numbers, resized
            Js = json.loads((A.OUT / f"build_b7_joint{'' if g is None else f'_g{g}'}{start}.json").read_text())
            if list(Js["per"]) != JF.sts or Js.get("blocks") != JF.off.tolist() or Js.get("grain") != g:
                raise ValueError("the start was fitted with other sounds, blocks or tube")
            Q0 = np.asarray(Js["q"], float).copy()
            if size:
                Q0 = resize(Q0, s0 - float(Q0[0]))
                Q0[0] = s0
            Q0 = np.clip(Q0, JF.lo + 1e-9, JF.hi - 1e-9)
            starts = {"all": f"the joint fit {start} (size x{np.exp(Js['q'][0] - c['z'][0]):.3f}), size set"}
            own8 = []
        elif size:
            Q0[0] = s0
        # the shared start: mouth 35's eight, or the mean or median of the sounds' own fits' (size and length are
        # mouth 35's in all of them); the one the sounds fit best, before the search
        if own8:
            sh = {"mouth 35's": Q0[:8].copy(), "the fits' mean": np.mean(own8, 0), "the fits' median": np.median(own8, 0)}
            tot = {}
            for lab, v in sh.items():
                Qv = Q0.copy(); Qv[:8] = np.clip(v, JF.lo[:8] + 1e-9, JF.hi[:8] - 1e-9)
            if size:
                Qv[0] = s0
                rv = JF.resid(Qv); tot[lab] = float(rv @ rv)
            best = min(tot, key=tot.get)
            Q0[:8] = np.clip(sh[best], JF.lo[:8] + 1e-9, JF.hi[:8] - 1e-9)
            if size:
                Q0[0] = s0
            starts["shared"] = f"{best} (" + ", ".join(f"{k} {v:.1f}" for k, v in tot.items()) + ")"
            lg(f"b7 joint: the shared start: {starts['shared']}")
        r0 = JF.resid(Q0)
        lg(f"b7 joint ({modes} modes): start chi2 {r0 @ r0:.1f} over {len(r0)} values; starts {starts}")
        sc = np.full(len(Q0), 0.1)
        it = [0]

        def fun(Q):
            r = JF.resid(Q); it[0] += 1
            if it[0] % 5 == 0:
                lg(f"b7 joint: evaluation {it[0]}, chi2 {r @ r:.1f}")
            return r
        res = least_squares(fun, Q0, jac=JF.jac, bounds=(JF.lo, JF.hi), x_scale=sc, max_nfev=int(max_nfev),
                            method="trf")
        r = JF.resid(res.x)
    per, k = {}, 0
    for st, m in zip(JF.sts, JF.rows):
        rr = r[k:k + m]; k += m
        per[st] = dict(chi2=round(float(rr @ rr), 1), n=m, bound=round(float(bound(m)), 1))
    out = dict(modes=modes, grain=g, bumps=dict(zip(JF.sts, JF.K)), blocks=JF.off.tolist(), size_held=size or None,
               start=start or None, chi2=float(r @ r),
               n=len(r), bound_total=float(bound(len(r))), per=per,
               shared=dict(zip(["scale", "length", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt"],
                               map(float, res.x[:8]))),
               size_vs_m35=float(np.exp(res.x[0] - c["z"][0])), q=res.x.tolist(), nfev=int(res.nfev),
               status=int(res.status), starts=starts, seconds=round(time.time() - t0))
    out_p.write_text(json.dumps(out, indent=1))
    lg(f"b7 joint: chi2 {out['chi2']:.1f} / {out['n']} (bound {out['bound_total']:.0f}); per sound {per}; size "
       f"x{out['size_vs_m35']:.2f} mouth 35's")
    return out


def joint_profile(base="_ee16", up="1.15,1.32,1.52,1.75,2.01,2.31,2.66,3.06", down="0.87,0.76,0.66",
                  bumps="8:16,11:16,14:16,17:16", max_nfev=60, workers=4, modes="12"):
    """The one-anatomy test at a row of fixed sizes (his size, a factor of mouth 35's), walked a step at a time from
    the free fit `base`: each size starts from the fit at the size before it, every other number refitted."""
    for row in (up, down):
        prev = base
        for f in [x for x in row.split(",") if x]:
            tag = f"{base}_x{float(f):g}"
            joint(modes, workers, max_nfev, "", tag, bumps, f, prev)
            prev = tag


# ---- D7: the folds on the one-anatomy tubes ------------------------------------------------------------------------
COVER08 = dict(T=0.1, hc=0.08, th_inf=40.0, ratio=8.0)      # the game's folds (r5 cover08)
_KC, _SHAPE_NOW = {}, [None]


def need_from_joint(st, q_st):
    """The source one sound's joint fit needed at its middle frame (as step8_engine_audit.reach takes it from C).
    q_st past its 41 numbers: K finer width bumps (build_grain), then the frame's shape is given as its 40 widths
    (c40, the template's sections; area_basis(40, 40) is the identity) and the velum."""
    from prince_voice.onemouth import identify as I
    C = _ceiling(st); T = C.T
    q_st = np.asarray(q_st, float)
    j = int(np.argmin(np.abs(T.s - 0.5)))
    off = np.cumsum([0] + T.nk); sel = slice(off[j], off[j + 1])
    cs = q_st[37:41]; u = C.u[sel]; sv = C.sv[sel]
    corr = cs[0] * u + cs[1] * u ** 2 + cs[2] * u ** 3 + cs[3] * sv * u
    sh = T.shapes("D_all_curves", q_st[:37])[j][0]
    nd = dict(frame=int(T.keep[j]), t=float(T.frames[j]["t"]), f0=float(T.frames[j]["f0"]),
              k=[int(x) for x in T.frames[j]["k"]], need=(T.L[sel] + corr).tolist(), sig=T.sw[sel].tolist(),
              anat=q_st[:8].tolist(), x9=list(map(float, sh)))
    K = len(q_st) - 41
    if K:
        nd["c40"] = (I.area_basis(40, 8) @ np.asarray(sh[:8]) + I.area_basis(40, K) @ q_st[41:]).tolist()
    return nd


def _set_shape(shape):
    import json
    import step8_folds as S
    key = json.dumps(shape, sort_keys=True)
    if _SHAPE_NOW[0] != key:
        if shape == COVER08:
            os.environ.pop("STEP8_FOLD_SHAPE", None)
        else:
            os.environ["STEP8_FOLD_SHAPE"] = json.dumps(shape)
        S._M0.clear(); S._SCALED.clear(); _SHAPE_NOW[0] = key


def _flow(st, nd, F):
    """The folds' harmonic levels at the frame (step8_engine_audit._reach_job), the tube's kernels kept per worker."""
    import step8_folds as S
    import step8_rungs as R
    key = (st, tuple(np.round(nd["anat"], 12)), tuple(np.round(nd["x9"], 12)),
           tuple(np.round(nd.get("c40", []), 12)))
    if key not in _KC:
        cl = R.Climber("his", [st])
        snd = cl.sound(np.asarray(nd["anat"], float), st)
        if "c40" in nd:                       # finer widths: the 40 sections' own (the template's)
            th = snd.th.copy(); th.shapes = dict(th.shapes)
            th.shapes[snd.shape] = dict(c=np.asarray(nd["c40"], float), velum=max(float(nd["x9"][8]), 0.0))
        else:
            th = S.Sound.with_x(snd, np.asarray(nd["x9"], float))
        if len(_KC) >= 16:
            _KC.clear()
        # kept per sound (the tubes are the joint's, fixed): the frame, its stiffness, the tube's kernels
        _KC[key] = (snd.frames[nd["frame"]], float(S.stiff_start(cl.model, st)[nd["frame"]]),
                    S.kernels(cl.model, th, snd.shape, 88200.0))
        del cl, snd
    fr, stiff0, kern = _KC[key]
    M = S.scaled_folds(float(np.exp(F[0])))
    stiff = stiff0 * float(np.exp(F[0])) ** 2
    r = S.frame_flow(M, kern, S.PS0 * float(np.exp(F[1])), stiff, float(np.exp(F[3])), float(F[2]), None,
                     float(fr["f0"]), int(fr["k"].max()), 88200.0)
    return None if r is None else r["La"][np.asarray(nd["k"]) - 1]


def _d7_job(task):
    """One sound's push, gap and damping fitted (the fold shape and size given), a level and a tilt free."""
    from scipy.optimize import least_squares
    import step8_refine_move as RM
    st, nd, shape, F0, start, modes, nfev = task[:7]
    others = task[7] if len(task) > 7 else []       # the other sounds' settings, tried when this one is silent
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    _set_shape(shape)
    lo, hi = RM.fold_range_climb()
    lo, hi = lo[1:], hi[1:]
    sc = np.array([1.0, 100.0, 1.0])
    y = np.asarray(nd["need"]); sg = np.asarray(nd["sig"]); w = 1 / sg ** 2
    u = np.log2(np.asarray(nd["k"]) * nd["f0"] / 1000.0)
    Am = np.c_[np.ones(len(y)), u]
    silent = [0]

    def resid(v):
        La = _flow(st, nd, np.r_[F0, v / sc])
        if La is None:
            silent[0] += 1
            return np.full(len(y), 30.0)
        d = y - La
        c, *_ = np.linalg.lstsq(Am * np.sqrt(w)[:, None], d * np.sqrt(w), rcond=None)
        return (La + Am @ c - y) / sg
    q0 = np.clip(np.asarray(start, float), lo + 1e-6, hi - 1e-6) * sc
    z0 = resid(q0)
    if silent[0]:                 # the start does not voice: the best voicing one of the other sounds' settings,
        from scipy.stats import qmc   # then of 32 spread over the ranges (12-30: 8 alone left sounds silent by luck)
        best = None
        tries = [np.clip(np.asarray(o, float), lo + 1e-6, hi - 1e-6) * sc for o in others]
        tries += [(lo + uu * (hi - lo)) * sc for uu in qmc.Sobol(3, scramble=True, seed=7).random(32)]
        for k, qq in enumerate(tries):
            zz = resid(qq)
            if not np.all(zz == 30.0) and (best is None or zz @ zz < best[0]):
                best = (float(zz @ zz), qq)
            if best is not None and k >= len(others) - 1 and k >= 7:
                break                 # voiced: past the others' settings and 8 spread ones, keep the best so far
        if best is not None:
            q0 = best[1]
    r = least_squares(resid, q0, bounds=(lo * sc, hi * sc), diff_step=0.03, max_nfev=int(nfev), method="trf")
    z = resid(r.x)
    return st, float(z @ z), (r.x / sc).tolist(), silent[0]


def d7(modes="12", workers=4, maxfev=40, nfev=12, tag=""):
    """The folds' shape and size (shared) by Nelder-Mead from the game's own (cover08, mouth 35's fold size), each
    sound's push, gap and damping fitted inside; the score is the sum over sounds of each one's chi2 (its bound's
    units are his error bars)."""
    import json
    import pickle
    from scipy.optimize import minimize
    import build_engine as E
    import step8_engine_audit as A
    import step8_rungs as R
    from step7_game_lf import bound
    from prince_voice.onemouth import identify as I
    modes = int(modes); t0 = time.time()
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    gtag = "" if I.engine_grain() is None else f"_g{I.engine_grain()}"
    J = json.loads((A.OUT / f"build_b7_joint{gtag}{tag}.json").read_text())
    if J.get("grain") != I.engine_grain() or int(J.get("modes", 0)) != modes:
        raise ValueError("the joint fit was made on another tube")

    Q = np.asarray(J["q"], float); sts = list(J["per"])
    nb = (len(Q) - 8) // len(sts)
    off = J.get("blocks") or [8 + i * nb for i in range(len(sts) + 1)]       # each sound's block (bumps: longer)
    nds = {st: need_from_joint(st, np.r_[Q[:8], Q[off[i]:off[i + 1]]]) for i, st in enumerate(sts)}
    c = pickle.loads((A.RAW / "his_r2_35_final.pkl").read_bytes())
    cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    F35 = {st: np.asarray(cl35.parts(c["z"], st)[0], float) for st in c["per"]}
    F0_35 = float(np.mean([F[0] for F in F35.values()]))
    refined = json.loads((A.OUT / "step8_engine_audit_reach_refined.json").read_text())["stretches"]
    warm = {st: (list(F35[st][1:]) if st in F35 else list(refined[st]["best"]["F"][1:]) if st in refined
                 else [0.0, 0.02, -2.0]) for st in sts}
    lo5 = np.array([np.log(0.05), np.log(0.02), 15.0, np.log(2.0), -1.38]); hi5 = np.array([np.log(0.2), np.log(0.15), 70.0, np.log(30.0), 1.38])
    hist = []
    out_p = A.OUT / f"build_b7_d7{gtag}{tag}.json"
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers)) as pool:
        def score(v):
            v = np.clip(v, lo5, hi5)
            shape = dict(T=round(float(np.exp(v[0])), 5), hc=round(float(np.exp(v[1])), 5), th_inf=round(float(v[2]), 3),
                         ratio=round(float(np.exp(v[3])), 4))
            if shape != COVER08:
                E.fold_shape(**shape)                     # built once, here, before the workers use it
            res = pool.map(_d7_job, [(st, nds[st], shape, float(v[4]), warm[st], modes, nfev,
                                      [warm[o] for o in sts if o != st]) for st in sts], chunksize=1)
            tot = 0.0; per = {}
            for st, chi2, F, sil in res:
                per[st] = dict(chi2=round(chi2, 1), F=[float(v[4])] + F, silent=sil)
                tot += chi2
                warm[st] = F
            hist.append(dict(shape=shape, fold_size=float(np.exp(v[4])), total=tot, per=per))
            lg(f"b7 d7: {shape}, fold size x{np.exp(v[4]):.3f}: total {tot:.1f}; " +
               ", ".join(f"{st} {p['chi2']}" for st, p in per.items()))
            best = min(hist, key=lambda h: h["total"])
            out_p.write_text(json.dumps(dict(modes=modes, sounds={st: dict(n=len(nds[st]["need"]),
                                                                           bound=float(bound(len(nds[st]["need"]))))
                                                                  for st in sts}, need=nds, best=best, history=hist,
                                             seconds=round(time.time() - t0)), indent=1))
            return tot
        v0 = np.array([np.log(0.1), np.log(0.08), 40.0, np.log(8.0), F0_35])
        simplex = [v0] + [v0 + d for d in np.diag([0.3, 0.3, 12.0, 0.6, 0.25])]
        minimize(score, v0, method="Nelder-Mead", options=dict(maxfev=int(maxfev), initial_simplex=np.array(simplex),
                                                               xatol=1e-3, fatol=1.0, adaptive=True))
    return json.loads(out_p.read_text())["best"]


# ---------------------------------------------------------------- E: his hiss on the one anatomy
HISS7 = {"ɕ": "9_ɕ", "ɕ first third": "9_ɕ", "ɕ middle third": "9_ɕ", "ɕ last third": "9_ɕ", "p": "5_m",
         "t1": "2_n", "t2": "2_n"}


class Hiss7:
    """One hiss window on a given anatomy (the joint fit's shared numbers): its tube's shape free (8 widths and the
    velum, as every sound's), the source's place, its spectrum (the engine's low-pass rule, its corner free; or a
    jet's broad peak, peak and width free; both are in the engine, noise_signal), the narrowing's kinetic loss (the
    new engine's: a resistance rho U (1/Amin^2 - 1/Ain^2) at the entry of the narrowest place behind the source, the
    flow U free; build_checks.b3_noise checked the engine's hiss against exactly this, to 0.3 dB), and the level.
    grain "step6": Step 6.5's third-octave bands and bars (the audit's and B3's, like for like); "fine": the fine
    bands (step6_hiss_fine.json), the bars widened by the recording chain's share (step6_hiss_fine_chain.json)."""

    def __init__(self, anat, win, grain="fine", kind="jet", kinetic=True, ppb=None):
        import json
        import step8_rungs as R
        import step8_engine_audit as A
        from step7_game_lf import SH
        self.win, self.grain, self.kind, self.kinetic = win, grain, kind, kinetic
        self.shape = HISS7[win]
        cl = R.Climber("his", ["6"])
        self.model = cl.model
        self.th = cl.th.copy()
        for k, v in zip(SH, anat):
            self.th.shared[k] = float(v)
        if grain == "fine":
            d = json.loads((A.OUT / "step6_hiss_fine.json").read_text())["windows"][win]["rows"]
            wid = json.loads((A.OUT / "step6_hiss_fine_chain.json").read_text())["widened"][win]
            keep = [j for j, r in enumerate(d) if r["level_db"] is not None]
            self.y = np.array([d[j]["level_db"] for j in keep]); self.sig = np.array([wid[j] for j in keep])
            self.bands = [tuple(d[j]["band"]) for j in keep]
            ppb = ppb or 8
        else:
            dd = json.loads((A.OUT / "step6_shape.json").read_text())["hiss"]
            rows = dd[win]
            keep = [j for j, r in enumerate(rows) if j > 0 and r["level_db"] is not None]
            self.y = np.array([rows[j]["level_db"] for j in keep]); self.sig = np.array([rows[j]["errbar_db"] for j in keep])
            self.bands = [tuple(dd["bands_Hz"][j]) for j in keep]
            ppb = ppb or 24
        self.ppb = ppb
        self.f = np.concatenate([np.geomspace(a, b, ppb, endpoint=False) for a, b in self.bands])
        self.x0 = np.r_[np.zeros(8), float(self.model.T[self.shape][0]["velum"])]
        g = self.th.shared
        fr, _ = self.model.T[self.shape]
        self.total = float(np.sum(fr["lengths"])) * float(np.exp(g["scale"])) * float(np.exp(g.get("length", 0.0)))
        self.lo, self.hi = self.bounds()

    def bounds(self):
        import step8_folds as S
        src_lo = [2.5] if self.kind == "lowpass" else [np.log10(800.0), np.log10(0.3)]
        src_hi = [4.6] if self.kind == "lowpass" else [np.log10(15000.0), np.log10(10.0)]
        lo = np.r_[0.02, S.X_LO, src_lo, [np.log(5.0)] if self.kinetic else []]
        hi = np.r_[0.999, S.X_HI, src_hi, [np.log(500.0)] if self.kinetic else []]
        return lo, hi

    def levels(self, q):
        import copy
        import build_engine as E
        import build_checks as BC
        from prince_voice.onemouth import identify as I, calc as K
        pos, x9 = float(q[0]), np.asarray(q[1:10], float)
        thx = self.th.copy(); thx.shapes = dict(self.th.shapes)
        thx.shapes[self.shape] = dict(c=x9[:8], velum=max(float(x9[8]), 0.0))
        T0 = E._base_tract(self.model, thx, self.shape, self.f)
        tube = copy.deepcopy(T0.tube)
        xs = float(pos) * float(np.sum(tube.L))
        tube.kids.append((xs, K.Source(name="fric")))
        R = 0.0
        if self.kinetic:
            # the narrowing as the engine cuts it (build_engine.Cut(at, 1), its hiss at the cut's exit): the template
            # section just behind the source; Amin its narrowest slice, A_in the slice just before it
            A_ = np.asarray(tube.A, float); X = np.r_[0.0, np.cumsum(tube.L)]
            SE = np.r_[0.0, np.cumsum(T0.sec_L)] * (X[-1] / float(np.sum(T0.sec_L)))
            mid = 0.5 * (X[:-1] + X[1:])
            sec = int(np.clip(np.searchsorted(SE, xs - 1e-9, side="right") - 1, 1, len(T0.sec_L) - 1))
            inside = np.nonzero((mid >= SE[sec]) & (mid < SE[sec + 1]))[0]
            first = int(inside[0])
            Amin, Ain = float(A_[inside].min()), float(A_[max(first - 1, 0)])
            U = float(np.exp(q[-1]))
            R = K.RHO * U * max(1.0 / Amin ** 2 - 1.0 / Ain ** 2, 0.0)
            self.narrowing = dict(section=sec, slices=[int(inside[0]), int(inside[-1])], A_min=Amin, A_in=Ain)
            if R > 0:
                tube.kids.append((float(X[first]), K.Source(name="kinetic")))
        tube.kids.sort(key=lambda k: k[0])
        T = K.Tract(tube, self.f, sub=T0.sub, Zg=None, mode=T0.mode, losses=T0.losses, head=T0.head).build()
        if R > 0:
            e = T.net.sources["kinetic"]
            a, b, c, d = T.net.e_K[e]
            T.net.e_K[e] = (a, b + R, c, d)
        corner = 10 ** q[10] if self.kind == "lowpass" else None
        H = T.noise("fric", corner=corner)["H"]
        P = np.abs(H) ** 2 * 10 ** (I.mic_db(self.f, self.th.shared["mic_tilt"]) / 10)
        if self.kind == "jet":
            P = P * BC.jet_spectrum(self.f, 10 ** q[10], 10 ** q[11]) ** 2
        return 10 * np.log10(P.reshape(len(self.bands), self.ppb).mean(1) + 1e-300), R

    def resid(self, q):
        p, _ = self.levels(q)
        w = 1 / self.sig ** 2
        g = float(np.sum(w * (self.y - p)) / np.sum(w))
        return (p + g - self.y) / self.sig

    def fit(self, q0, free_shape, nfev=200):
        from scipy.optimize import least_squares
        q0 = np.clip(np.asarray(q0, float), self.lo + 1e-9, self.hi - 1e-9)
        fixed = q0.copy()
        idx = np.arange(len(q0)) if free_shape else np.r_[0, np.arange(10, len(q0))]

        def r_(v):
            q = fixed.copy(); q[idx] = v
            return self.resid(q)
        r = least_squares(r_, q0[idx], bounds=(self.lo[idx], self.hi[idx]), diff_step=1e-3, x_scale=0.1,
                          max_nfev=nfev, method="trf")
        q = fixed.copy(); q[idx] = r.x
        z = self.resid(q)
        R = float(self.levels(q)[1])
        return dict(chi2=float(z @ z), q=q.tolist(), resid=np.round(z, 2).tolist(), nfev=int(r.nfev),
                    place_cm_from_folds=float(q[0] * self.total), resistance=R,
                    narrowing=dict(getattr(self, "narrowing", {})), unknowns=int(len(idx) + 1))


def _hiss7_job(task):
    """One window, grain and source kind: the template shape (place, source, flow) from a few starts, then the shape
    free from the best three."""
    anat, win, grain, kind, kinetic, modes, grain_env = task
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    os.environ["STEP8_GRAIN"] = grain_env
    from step7_game_lf import bound
    H = Hiss7(anat, win, grain, kind, kinetic)
    t0 = time.time()
    src0 = [[3.3], [3.8], [4.3]] if kind == "lowpass" else [[np.log10(2500.0), 0.0], [np.log10(4000.0), 0.0],
                                                             [np.log10(7000.0), 0.0], [np.log10(4000.0), 0.5],
                                                             [np.log10(7000.0), 0.5]]
    held = []
    # places: the engine's breath noise (1.5 cm x size above the folds: a stop's aspiration), then along the tube
    asp = 1.5 * float(np.exp(H.th.shared["scale"])) / H.total
    places = (asp, 0.3, 0.5, 0.7, 0.85, 0.95)
    for pos in places:
        for sp in src0:
            q0 = np.r_[pos, H.x0, sp, [np.log(60.0)] if kinetic else []]
            held.append(dict(H.fit(q0, False, nfev=60), start_place=float(pos)))
    held.sort(key=lambda r: r["chi2"])
    per_place = []                       # the best at each place, so the shape-free stage starts from 4 places
    for h in held:
        if h["start_place"] not in [g["start_place"] for g in per_place]:
            per_place.append(h)
    free = [dict(H.fit(h["q"], True, nfev=150), start_place=h["start_place"]) for h in per_place[:4]]
    best = min(free, key=lambda r: r["chi2"])
    n = len(H.y)
    return dict(win=win, grain=grain, kind=kind, kinetic=kinetic, n=n, bound=float(bound(n)), shape=H.shape,
                template_shape=held[0], shape_free=best, shape_free_all=[r["chi2"] for r in free],
                his=H.y.tolist(), bars=H.sig.tolist(), bands=[list(b) for b in H.bands], seconds=round(time.time() - t0))


def hiss7(modes="12", workers=4, tag="_ee16", grains="fine,step6", kinds="jet,lowpass", kinetic="1", wins=None):
    """B7's E: his hiss windows on the one anatomy (the joint fit's shared numbers), each window's shape free."""
    import json
    import multiprocessing as mp
    import step8_engine_audit as A
    from prince_voice.onemouth import identify as I
    modes = int(modes); t0 = time.time()
    gtag = "" if I.engine_grain() is None else f"_g{I.engine_grain()}"
    J = json.loads((A.OUT / f"build_b7_joint{gtag}{tag}.json").read_text())
    if J.get("grain") != I.engine_grain() or int(J.get("modes", 0)) != modes:
        raise ValueError("the joint fit was made on another tube")
    anat = list(map(float, J["q"][:8]))
    wins = list(HISS7) if wins is None else wins.split(",")
    tasks = [(anat, w, g, k, kinetic == "1", modes, os.environ.get("STEP8_GRAIN", "none"))
             for g in grains.split(",") for k in kinds.split(",") for w in wins]
    out_p = A.OUT / f"build_b7_hiss{gtag}{tag}.json"
    out = dict(note=Hiss7.__doc__, anatomy=anat, size_vs_m35=J.get("size_vs_m35"), grain=I.engine_grain(),
               modes=modes, runs=[])
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        for r in pool.imap_unordered(_hiss7_job, tasks):
            out["runs"].append(r)
            lg(f"b7 hiss: {r['win']} ({r['grain']}, {r['kind']}): template shape {r['template_shape']['chi2']:.1f}, "
               f"shape free {r['shape_free']['chi2']:.1f} / {r['n']} bands (bound {r['bound']:.0f}; "
               f"{r['shape_free']['unknowns']} unknowns); source {r['shape_free']['place_cm_from_folds']:.2f} cm, "
               f"resistance {r['shape_free']['resistance']:.0f}; {r['seconds']} s")
            out["seconds"] = round(time.time() - t0)
            out_p.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
