"""B7, the engine audit again on the finished engine (docs/ONE_MOUTH_BUILD.md).

    python scripts/onemouth/build_b7.py c2 [modes]    the audit's C2 (each voiced sound's tube free at mouth 35's size
                                                      and length, a smooth source, then one free pair) with the wide
                                                      tube on: step8_engine_audit_sized_{st}_1_wide{modes}.json
    python scripts/onemouth/build_b7.py joint [modes] every voiced sound on one anatomy: the eight shared numbers (size
                                                      and length included) one set for all; each sound's tube on its
                                                      curves and its smooth source its own (C's freedoms otherwise);
                                                      analysis/onemouth/build_b7_joint.json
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

C2_STS = ("17", "8", "14", "6", "11", "1", "3")     # the longest first


def lg(msg):
    print(time.strftime("%H:%M ") + msg, flush=True)


def _c2_job(task):
    st, modes = task
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    import step8_engine_audit as A
    t = time.time()
    out = A.sized(st, 1.0, suffix=f"_wide{modes}")
    return st, {k: round(v["best"], 1) for k, v in out["runs"].items()}, out["bound"], round(time.time() - t)


def c2(modes="12", workers=4, sts=None):
    modes = int(modes)
    todo = C2_STS if not sts else tuple(sts.split(","))
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers)) as pool:
        for st, best, bound, sec in pool.imap_unordered(_c2_job, [(st, modes) for st in todo]):
            lg(f"b7 c2 {st} ({modes} modes): {best}, bound {bound:.0f}, {sec} s")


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


def _joint_resid(task):
    st, q = task
    return _ceiling(st).resid("D_all_curves", np.asarray(q, float))


def _joint_jac(task):
    """One sound's rows of the Jacobian over its own 41 unknowns (the 8 shared first), forward differences as the
    audit's fits (diff_step 1e-3, relative)."""
    st, q, lo, hi = task
    C = _ceiling(st)
    q = np.asarray(q, float)
    r0 = C.resid("D_all_curves", q)
    J = np.zeros((len(r0), len(q)))
    for j in range(len(q)):
        h = 1e-3 * max(1.0, abs(q[j]))
        qj = q.copy()
        if qj[j] + h > hi[j]:
            h = -h
        qj[j] += h
        J[:, j] = (C.resid("D_all_curves", qj) - r0) / h
    return J


class Joint:
    """The stacked misfit of every sound, the 8 shared numbers one set; each sound's 33 its own."""

    def __init__(self, sts, pool):
        self.sts, self.pool = list(sts), pool
        C0 = _ceiling(self.sts[0])
        n, lo, hi = C0.layout("D_all_curves")
        self.nb = n - 8
        self.lo = np.r_[lo[:8], np.tile(lo[8:], len(self.sts))]
        self.hi = np.r_[hi[:8], np.tile(hi[8:], len(self.sts))]
        self.rows = None

    def part(self, Q, i):
        return np.r_[Q[:8], Q[8 + i * self.nb: 8 + (i + 1) * self.nb]]

    def resid(self, Q):
        rs = self.pool.map(_joint_resid, [(st, self.part(Q, i)) for i, st in enumerate(self.sts)], chunksize=1)
        self.rows = [len(r) for r in rs]
        return np.concatenate(rs)

    def jac(self, Q):
        lo_i = [self.part(self.lo, i) for i in range(len(self.sts))]
        hi_i = [self.part(self.hi, i) for i in range(len(self.sts))]
        Js = self.pool.map(_joint_jac, [(st, self.part(Q, i), lo_i[i], hi_i[i]) for i, st in enumerate(self.sts)],
                           chunksize=1)
        J = np.zeros((sum(j.shape[0] for j in Js), len(Q)))
        r = 0
        for i, Ji in enumerate(Js):
            m = Ji.shape[0]
            J[r:r + m, :8] = Ji[:, :8]
            J[r:r + m, 8 + i * self.nb: 8 + (i + 1) * self.nb] = Ji[:, 8:]
            r += m
        return J


def joint(modes="12", workers=4, max_nfev=60, sts=None, tag=""):
    """Every voiced sound on one anatomy (B7). Starts: mouth 35's eight shared numbers; each sound's tube and source
    from its C2 fit with the wide tube where there is one (its own block), else the template's still shape."""
    import json
    import pickle
    from scipy.optimize import least_squares
    import step8_engine_audit as A
    from step7_game_lf import bound
    modes = int(modes); t0 = time.time()
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    c = pickle.loads((A.RAW / "his_r2_35_final.pkl").read_bytes())
    out_p = A.OUT / f"build_b7_joint{tag}.json"
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers), initializer=_joint_init, initargs=(modes,)) as pool:
        JF = Joint(JOINT_STS if not sts else sts.split(","), pool)
        Q0 = [np.asarray(c["z"][:8], float)]
        starts = {}
        for st in JF.sts:
            p = A.OUT / f"step8_engine_audit_sized_{st}_1_wide{modes}.json"
            blk = None
            if p.exists():
                run = json.loads(p.read_text())["runs"].get("curves_smooth_source")
                if run is not None:
                    blk = np.asarray(run["q"], float)[8:8 + JF.nb]; starts[st] = "its C2 fit"
            if blk is None:
                C = _ceiling(st)
                n, lo, hi = C.layout("D_all_curves")
                blk = np.r_[C.T.x0, np.zeros(20), np.zeros(4)]; starts[st] = "the template, still"
            Q0.append(blk)
        Q0 = np.clip(np.concatenate(Q0), JF.lo + 1e-9, JF.hi - 1e-9)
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
    out = dict(modes=modes, chi2=float(r @ r), n=len(r), bound_total=float(bound(len(r))), per=per,
               shared=dict(zip(["scale", "length", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt"],
                               map(float, res.x[:8]))),
               size_vs_m35=float(np.exp(res.x[0] - c["z"][0])), q=res.x.tolist(), nfev=int(res.nfev),
               status=int(res.status), starts=starts, seconds=round(time.time() - t0))
    out_p.write_text(json.dumps(out, indent=1))
    lg(f"b7 joint: chi2 {out['chi2']:.1f} / {out['n']} (bound {out['bound_total']:.0f}); per sound {per}; size "
       f"x{out['size_vs_m35']:.2f} mouth 35's")
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
