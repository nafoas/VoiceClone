"""Da Boss 12-30, "Smooth and finer ee's": the ee's widths at the grain their own held-back cycles choose (Step 7.3's
rule, which was only ever run on fakes), on the game's tube (the smooth wide tube, step8_folds' defaults).

For each ee (iː 8, 11, 14, 17), its middle frames (as B7's C2) are split into two halves that share no cycle:
alternate frames (the game's frames are every 3rd cycle, so neighbours do not overlap).
The class is B7's C2 (the game's 8 width regions):
  - mouth 35's anatomy, its size and length held;
  - the widths and the velum, each with a straight and a curved path across the sound;
  - two level terms; a smooth source (4 numbers); the level fitted on the fitting half;
plus finer detail: K more width bumps (K = 0, 12, 16, 24) along the tube, held through the sound. So each grain holds
the coarser one exactly (its bumps at zero), and a finer fit starts exactly where the 8-region fit ended. (Regions of
different counts do not nest: projecting an 8-region fit onto 12 regions moves its widths by up to 0.37 in log.)
Each fit predicts the held-back half with every number as fitted (the level too).
Starts:
  - K = 0 from every C2 fit there is for the sound (the old tube's, the 40 steps' wide tube's, the smooth tube's,
    carried), each fitted on the fitting half; the best on the fitting half is kept (the held-back half never
    chooses);
  - each K > 0 from that fit, its bumps at zero.
The grain kept (summed over the four ee's): walk up from K = 0, taking a finer grain only when it beats the one kept
so far by more than 80 on the held-back half (Step 7.3's margin). Then each ee is refitted at that grain on all its
middle frames, against its bound.

Each frame's tube is solved at that frame's own harmonics only (exactly the numbers the game's union of frequencies
gives at them: checked 12-30, 0 dB difference, 10x faster).

    python scripts/onemouth/build_grain.py check          the class at K = 0 against B7's Ceiling (the same numbers)
    python scripts/onemouth/build_grain.py run [workers]  the test; analysis/onemouth/build_grain_ee.json
"""
import json
import multiprocessing as mp
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.identify import game_tube_defaults  # noqa: E402
game_tube_defaults()       # the game's tube: smooth and wide (Da Boss 12-30); STEP8_GRAIN / STEP8_WIDE_MODES override
OUT = ROOT / "analysis/onemouth"
EES = tuple(os.environ.get("GRAIN_SOUNDS", "8,11,14,17").split(","))   # 01-01: GRAIN_SOUNDS=6 for his ũ (the mold)
KS = (0, 12, 16, 24)
MARGIN = 80.0
OUT_P = OUT / ("build_grain_ee.json" if EES == ("8", "11", "14", "17") else f"build_grain_{'_'.join(EES)}.json")


def lg(msg):
    print(time.strftime("%H:%M", time.gmtime()) + " " + msg, flush=True)


class GrainFit:
    """B7's C2 class (8 regions with paths, a smooth source; mouth 35's size and length held) plus K finer width
    bumps held through the sound, on one half of a sound's middle frames ("fit", "held") or all of them ("all").
    q = [anatomy 8, widths 8 + velum, straight path 9, curved path 9, levels 2, source 4, bumps K]."""

    def __init__(self, st, K):
        import step8_folds  # noqa: F401  (the game's tube defaults)
        import build_b7 as B
        from prince_voice.onemouth import identify as I
        self.I = I
        base = B._sized_ceiling(st)
        T = base.T
        self.st, self.K, self.T, self.cl, self.shape = st, int(K), T, T.cl, T.shape
        nf = len(T.frames)
        off = np.cumsum([0] + list(T.nk))
        self.js = {"fit": list(range(0, nf, 2)), "held": list(range(1, nf, 2)), "all": list(range(nf))}
        self.sel = {h: np.concatenate([np.arange(off[j], off[j + 1]) for j in js]) for h, js in self.js.items()}
        self.u = np.log2(T.fk / 1000.0)
        self.sv = np.repeat(T.s, T.nk) - 0.5
        self.B8 = I.area_basis(40, 8)
        self.BK = I.area_basis(40, self.K) if self.K else np.zeros((40, 0))
        n0, lo0, hi0 = T.layout("D_all_curves")
        self.lo = np.r_[lo0, np.full(4, -40.0), np.full(self.K, -3.0)]
        self.hi = np.r_[hi0, np.full(4, 40.0), np.full(self.K, 3.0)]
        self.n = len(self.lo)
        self._H = {}

    def tube(self, anat, c40, vel, j):
        f = self.T.frames[j]
        key = (tuple(np.round(anat, 12)), tuple(np.round(c40, 12)), round(float(vel), 12), j)
        if key not in self._H:
            if len(self._H) > 4000:
                self._H.clear()
            snd = self.cl.sound(anat, self.st)
            th = snd.th.copy()
            th.shapes = dict(th.shapes)
            th.shapes[self.shape] = dict(c=np.array(c40, float), velum=max(float(vel), 0.0))   # 40 regions: identity
            m = self.cl.model
            fr, fn = m.T[self.shape]
            Tr = self.I.build_tract(m.SC, fr, fn, f["k"] * f["f0"], th, self.shape, m.grain, m.form).build()
            self._H[key] = 20 * np.log10(np.abs(Tr.voiced()["H_tube"]) + 1e-30)
        return self._H[key]

    def levels(self, q, h):
        q = np.asarray(q, float)
        js, sel = self.js[h], self.sel[h]
        x, m1, m2 = q[8:17], q[17:26], q[26:35]
        l1, l2 = q[35], q[36]
        c = q[37:41]
        fine = self.BK @ q[41:41 + self.K]
        anat = q[:8]
        snd = self.cl.sound(anat, self.st)
        tube = []
        for j in js:
            s = self.T.s[j]
            xj = x + s * m1 + 4 * s * (1 - s) * m2
            tube.append(self.tube(anat, self.B8 @ xj[:8] + fine, xj[8], j) + l1 * (s - 0.5) + l2 * 4 * s * (1 - s))
        u, sv = self.u[sel], self.sv[sel]
        src = c[0] * u + c[1] * u ** 2 + c[2] * u ** 3 + c[3] * sv * u
        return self.T.L[sel] + np.concatenate(tube) + self.I.mic_db(self.T.fk[sel], snd.th.shared["mic_tilt"]) + src

    def gain(self, q, h):
        sel = self.sel[h]
        p = self.levels(q, h); w = 1 / self.T.sw[sel] ** 2
        return float(np.sum(w * (self.T.y[sel] - p)) / np.sum(w))

    def resid(self, q, h, g=None):
        sel = self.sel[h]
        p = self.levels(q, h)
        if g is None:
            w = 1 / self.T.sw[sel] ** 2
            g = float(np.sum(w * (self.T.y[sel] - p)) / np.sum(w))
        return (p + g - self.T.y[sel]) / self.T.sw[sel]

    def chi2(self, q, h, g=None):
        r = self.resid(q, h, g)
        return float(r @ r)

    def held_chi2(self, q):
        """The held-back half predicted with every number as fitted on the fitting half (its level too)."""
        return self.chi2(q, "held", self.gain(q, "fit"))

    def fit(self, q0, h="fit", max_nfev=150):
        from scipy.optimize import least_squares
        q0 = np.clip(np.asarray(q0, float), self.lo + 1e-9, self.hi - 1e-9)
        r = least_squares(lambda q: self.resid(q, h), q0, bounds=(self.lo, self.hi), diff_step=1e-3, x_scale=0.1,
                          max_nfev=max_nfev, method="trf")
        return r.x, int(r.nfev)


def starts_for(st):
    """Every C2 fit there is for the sound (curves, no pair), at K = 8: (label, q of 41 numbers)."""
    out = []
    for lab, suf in (("old tube's C2", ""), ("40 steps' wide C2", "_wide12"), ("smooth carried", "_wide12_g4_carried"),
                     ("smooth C2", "_wide12_g4")):
        p = OUT / f"step8_engine_audit_sized_{st}_1{suf}.json"
        if p.exists():
            d = json.loads(p.read_text())
            if "curves_smooth_source" in d.get("runs", {}):
                out.append((lab, np.asarray(d["runs"]["curves_smooth_source"]["q"], float)))
    return out


def _save(st, row):
    import fcntl
    with open(str(OUT_P) + ".lock", "w") as lk:
        fcntl.flock(lk, fcntl.LOCK_EX)
        d = json.loads(OUT_P.read_text()) if OUT_P.exists() else dict(note=__doc__, sounds={})
        d["sounds"][st] = row
        OUT_P.write_text(json.dumps(d, indent=1, default=float))


def _sound_job(st):
    from step7_game_lf import bound
    t0 = time.time()
    G = {K: GrainFit(st, K) for K in KS}
    G8 = G[0]
    row = dict(st=st, frames=dict(fit=len(G8.js["fit"]), held=len(G8.js["held"])),
               values=dict(fit=int(len(G8.sel["fit"])), held=int(len(G8.sel["held"])), all=int(len(G8.sel["all"]))),
               bound_all=float(bound(len(G8.sel["all"]))), starts={}, grains={})
    best = None
    for lab, q0 in starts_for(st):
        q, nfev = G8.fit(q0)
        cf, ch = G8.chi2(q, "fit"), G8.held_chi2(q)
        row["starts"][lab] = dict(start_fit=round(G8.chi2(q0, "fit"), 1), fit=round(cf, 1), held=round(ch, 1), nfev=nfev)
        lg(f"grain {st}, 8 regions from the {lab}: fitting half {cf:.1f}, held back {ch:.1f}")
        if best is None or cf < best[0]:
            best = (cf, q, lab)
        _save(st, row)
    q8 = best[1]
    row["start_kept"] = best[2]
    for K in KS:
        Gk = G[K]
        if K:
            q0 = np.r_[q8, np.zeros(K)]
            s0 = Gk.chi2(q0, "fit")
            q, nfev = Gk.fit(q0)
        else:
            q, s0, nfev = q8, None, 0
        cf, ch = Gk.chi2(q, "fit"), Gk.held_chi2(q)
        row["grains"][str(K)] = dict(unknowns=Gk.n - 2, fit=round(cf, 1), held=round(ch, 1),
                                     start_fit=None if s0 is None else round(s0, 1), nfev=nfev, q=q.tolist(),
                                     seconds=round(time.time() - t0))
        lg(f"grain {st}, 8 regions + {K} bumps: fitting half {cf:.1f} (from {s0 if s0 is None else round(s0, 1)}), "
           f"held back {ch:.1f} ({Gk.n - 2} unknowns)")
        _save(st, row)
    return st, row


def _final_job(task):
    """One ee refitted at the kept grain on all its middle frames, from its fitting-half fit."""
    from step7_game_lf import bound
    st, K, q0 = task
    t0 = time.time()
    Gk = GrainFit(st, K)
    q, nfev = Gk.fit(q0, h="all")
    c = Gk.chi2(q, "all")
    n = len(Gk.sel["all"])
    lg(f"grain {st}, 8 regions + {K} bumps on all its middle frames: {c:.1f} / {n} values (bound {bound(n):.0f})")
    return st, dict(K=K, chi2=round(c, 1), n=int(n), bound=float(bound(n)), passes=bool(c < bound(n)), nfev=nfev,
                    q=q.tolist(), seconds=round(time.time() - t0))


def run(workers=4):
    t0 = time.time()
    ctx = mp.get_context("spawn")
    rows = {}
    with ctx.Pool(int(workers)) as pool:
        for st, row in pool.imap_unordered(_sound_job, EES):
            rows[st] = row
    held = {K: sum(rows[st]["grains"][str(K)]["held"] for st in EES) for K in KS}
    fitc = {K: sum(rows[st]["grains"][str(K)]["fit"] for st in EES) for K in KS}
    kept = 0
    for K in KS[1:]:
        if held[K] < held[kept] - MARGIN:
            kept = K
    lg(f"grain, summed over the ee's: fitting half {fitc}; held back {held}; kept: 8 regions + {kept} bumps")
    finals = {}
    with ctx.Pool(int(workers)) as pool:
        for st, r in pool.imap_unordered(_final_job, [(st, kept, rows[st]["grains"][str(kept)]["q"]) for st in EES]):
            finals[st] = r
    d = json.loads(OUT_P.read_text())
    d.update(summed=dict(fit={str(k): round(v, 1) for k, v in fitc.items()}, held={str(k): round(v, 1)
                                                                                     for k, v in held.items()}),
             kept_K=kept, margin=MARGIN, final=finals, seconds=round(time.time() - t0),
             tube=dict(grain=os.environ.get("STEP8_GRAIN"), modes=os.environ.get("STEP8_WIDE_MODES")))
    OUT_P.write_text(json.dumps(d, indent=1, default=float))
    lg("grain: final " + ", ".join(f"{st} {r['chi2']} / {r['bound']:.0f}" for st, r in finals.items()))


def check():
    """At K = 0 on all frames, the class must give B7's Ceiling numbers (the 40 steps' wide C2 fits, on that tube);
    with bumps at zero it must give the same again."""
    import step8_folds  # noqa: F401
    import build_b7 as B
    for st in EES:
        q = np.asarray(json.loads((OUT / f"step8_engine_audit_sized_{st}_1_wide12.json").read_text())
                       ["runs"]["curves_smooth_source"]["q"], float)
        C = B._sized_ceiling(st)
        r = C.resid("D_all_curves", q)
        G = GrainFit(st, 0)
        G16 = GrainFit(st, 16)
        print(st, "Ceiling", float(r @ r), "GrainFit", G.chi2(q, "all"), "largest difference",
              float(np.max(np.abs(r - G.resid(q, "all")))), "| with 16 bumps at zero",
              G16.chi2(np.r_[q, np.zeros(16)], "all"), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
