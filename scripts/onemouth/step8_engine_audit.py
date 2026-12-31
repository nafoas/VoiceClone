"""The engine audit (Da Boss 12-27): "a full audit to ensure we're not wasting time with something that can never
actually produce these bnuy sounds due to the limitations of the engine itself".

Every test here is on his clip, not on a fake: a fake is made by the engine itself, so it can never show what the
engine cannot make. For each property his clip has, three questions:
  - is its mechanism in the engine at all;
  - can any setting of the engine reach his measured value (a ceiling: the engine made as free as it can be);
  - does the game's comparison see the engine's real sound (its forecast against the engine's own render).

    python scripts/onemouth/step8_engine_audit.py forecast [sts]
        A. The game's forecast against the engine's own sound. Mouth 35's point on rung 2 (step8_rungs: its five
           sounds, each moving), rendered in time as the rung checks render it (steady: no unsteadiness), read by
           Step 1's pipeline (his background added, 4 seeds; and nearly clean), each frame against the game's own
           forecast of it (the folds settled frame by frame on a frozen tube). Writes ..._forecast.json.
    python scripts/onemouth/step8_engine_audit.py onset
        B. Can the engine start and stop a voice as he does (Step 6.3)? The folds from rest, the push rising over
           several times, and falling into silence; read by Step 1's pipeline and measured by Step 6's own rules.
           Writes ..._onset.json.
    python scripts/onemouth/step8_engine_audit.py onset2
        B2. The same with the folds' stiffness moving too (the pitch is set by it): extra stiffness at the start,
           fading over 8 ms (his voice starts sharp), and rising through the fall (his pitch holds or rises as he
           fades). Push rise 40 ms, fall 160 ms. Writes ..._onset2.json.
    python scripts/onemouth/step8_engine_audit.py gap
        B3. His fades end rounder (H1-H2 rising 2-13 dB); the engine's get sharper (B, B2). Can the engine's folds
           round off at all? Mouth 35's iː 14 (its tube, anatomy and folds), held steady at its middle frame's pitch,
           the push lowered and the rest gap opened (the folds drawn apart, as a voice stops): the flow's H1-H2.
           Writes ..._gap.json.
    python scripts/onemouth/step8_engine_audit.py ceiling <st>
        C. The tube's ceiling, on every voiced sound of his clip (its middle frames: no voice starting or fading).
           Each sound on its own: its anatomy free, its tube free and moving on curves in every region
           (step8_ee_audit.TubeFit's D), the source any smooth spectrum (a cubic in log frequency, its tilt moving in
           time) on top of mouth 35's flow where it has one (else a plain -12 dB/octave), then one and two free
           resonance-and-anti-resonance pairs (a side branch's mark). If a sound fails even this, no mouth in the
           engine's tube can make it. Writes ..._ceiling_<st>.json.
    python scripts/onemouth/step8_engine_audit.py sized <st> <factor>
        C2. C's ceiling with his size held: C's per-sound fits wandered to mouths up to 3x mouth 35's size (and
           microphone tilts of +5 to +8 dB/octave), and one anatomy must make every sound. Here the overall size is
           held at mouth 35's x factor and the tube's length at mouth 35's (the rest of the anatomy free per sound):
           the still tube, curves, and curves with one free pair, each with the smooth source. Writes
           ..._sized_<st>_<factor>.json.
    python scripts/onemouth/step8_engine_audit.py branches <st>
        C3. Would real side pockets do what C's free pairs did? C's most generous tube (curves, smooth source) with two
           side pockets of the kind the detail ledger chose and the game's mouth never got (a neck into a cavity:
           its width, length and volume free): one beside the larynx (on the tube just above it, section 4) and one
           under the front of the tongue (section 34, or 31). Their sizes at the best fit, for plausibility at his
           size. Writes ..._branches_<st>.json.
    python scripts/onemouth/step8_engine_audit.py branches2 <st>
        C3b. As C3, on C2's fit at mouth 35's size (its size and length held), the pockets started where C2's free
           pair put its anti-resonance (a pocket's own resonance makes the tube's anti-resonance): the front one
           tuned to it with the back one out of the band, the back one tuned with the front one out, and both.
           Writes ..._branches2_<st>.json.
    python scripts/onemouth/step8_engine_audit.py hiss
        E. The hiss and bursts (ɕ, p, t): the game's time-domain engine has neither a source at a narrowing in the
           mouth nor a closure and release, so these are tested in the calculator, which can put the engine's noise
           source (a pressure source in series, Stevens' dipole, through the engine's low-pass rule) anywhere. Each of
           his hiss windows' third-octave bands (Step 6.5, 0.8-15.5 kHz; the 0.4 kHz band holds his voicing) against
           the source's sound at the microphone: (i) the template's own shape, the source's place and corner free;
           (ii) the shape's widths and velum free too. Mouth 35's anatomy. Writes ..._hiss.json.
    python scripts/onemouth/step8_engine_audit.py reach
        D. Can the folds make the source the tube's ceiling asked for? For each sound C fitted, the source it needed
           at its middle frame (the base plus its smooth correction), against the real folds' flow (64-point,
           cold start, settled at his pitch) on C's own tube and anatomy, at 48 fold settings spread over the climb's
           ranges (and mouth 35's own): the best one's leftover in his bars. Writes ..._reach.json.
    python scripts/onemouth/step8_engine_audit.py refine <sts>
        D2. From D's three best singing settings, the folds' 4 settings fitted to that source by least squares
           (each evaluation a cold run of the folds; a level and a tilt fitted too, the tilt being the microphone's,
           which C left free). Writes ..._reach_refined.json.
"""
import json
import os
import pickle
import sys
import time
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.identify import game_tube_defaults  # noqa: E402
game_tube_defaults()       # the game's tube: smooth and wide (Da Boss 12-30); STEP8_GRAIN / STEP8_WIDE_MODES override
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
RAW = SCR / "step8_climb_raw"
SR = 48000
STS = ("6", "8", "11", "14", "17")


def lg(s):
    print(time.strftime("%H:%M ") + s, flush=True)


def read(p, t0, seed, a, b, background=1.0):
    """The render read like his clip (step8_recheck.frames_of), his background scaled by `background`."""
    import step1_errorbars as S1
    import step8_irregular as I
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * SR), int(tail * SR)
    nz, x, sr0 = I.background(nl + len(p) + nt, SR, seed)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    ia, ib = nl + int((a - t0) * SR), nl + int((b - t0) * SR)
    y *= I.his_level(x, sr0, (a, b)) / np.sqrt(np.mean(y[ia:ib] ** 2))
    res = S1.pipeline(y + background * nz, SR, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / SR)])
    return [dict(t=f["t"] - lead + t0, amp=np.asarray(f["amp"]), K=int(f["K"])) for f in res["frames"]]


def _forecast_job(task):
    spec, seed, bg = task
    import step8_rung_checks as RC
    sv = RC.survivor(spec)
    a, b = sv.seg
    p, t0 = sv.render(None, None, seed)
    fr = read(p, t0, seed + 300, a, b, bg)
    tf = np.array([f["t"] for f in fr])
    L, dt = [], []
    for m in sv.frames:
        j = int(np.argmin(np.abs(tf - m["t"])))
        g = fr[j]; k = np.asarray(m["k"])
        amp = np.where(k <= len(g["amp"]), g["amp"][np.minimum(k, len(g["amp"])) - 1], np.nan)
        L.append(20 * np.log10(np.maximum(amp, 1e-30))); dt.append(float(1000 * abs(tf[j] - m["t"])))
    return dict(seed=seed, bg=bg, L=np.concatenate(L).tolist(), dt_ms=dt)


def forecast(sts=STS, workers=4, suffix=""):
    _old_name_ok(suffix)
    import multiprocessing as mp
    from prince_voice.onemouth import clip as C
    from step7_game_lf import bound
    import step8_rung_checks as RC
    t0 = time.time()
    out = {}
    tasks = [(str(RAW / f"his_r2_35_spec_{st}.pkl"), sd, bg) for st in sts for (sd, bg) in
             ((1, 0.01), (1, 1.0), (2, 1.0), (3, 1.0), (4, 1.0))]
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        # a sound's five renders to one worker: its survivor (each frame settled at 176.4 kHz) is built once
        res = pool.map(_forecast_job, tasks, chunksize=5)
    for st in sts:
        spec = str(RAW / f"his_r2_35_spec_{st}.pkl")
        sv = RC.survivor(spec)
        snd = sv.snd
        r0, g0 = snd.resid(sv.L, sv.x)
        sig = snd.sig_w
        fc = snd.y + r0 * sig                     # the game's forecast, in his units (its level fitted to his)
        a, b = C.SEGMENTS[int(st)][1:]
        nk = [len(f["k"]) for f in sv.frames]
        fid = np.repeat(np.arange(len(nk)), nk)
        edge = np.array([(f["t"] - a) < 0.02 or (b - f["t"]) < 0.02 for f in sv.frames])[fid]
        rows = {}
        for lab, sel in (("nearly clean", lambda r: r["bg"] < 0.5), ("his background, 4 seeds", lambda r: r["bg"] >= 0.5)):
            Ls = np.array([r["L"] for r, (sp, _, _) in zip(res, tasks) if sp == spec and sel(r)])
            Lm = np.nanmean(Ls, 0)
            d = Lm - fc
            ok = np.isfinite(d)
            w = 1 / sig ** 2
            g = float(np.sum((w * d)[ok]) / np.sum(w[ok]))
            z = np.where(ok, (d - g) / sig, 0.0)
            # his own misfit against the render (what the game would score if it scored the real sound)
            dh = Lm - snd.y
            gh = float(np.sum((w * dh)[ok]) / np.sum(w[ok]))
            zh = np.where(ok, (dh - gh) / sig, 0.0)
            fk = snd.fk
            rows[lab] = dict(
                render_vs_forecast=float(z @ z), middle=float(z[~edge] @ z[~edge]), edges=float(z[edge] @ z[edge]),
                his_vs_render=float(zh @ zh), his_vs_forecast=float(r0 @ r0),
                per_frame=[round(float(z[fid == j] @ z[fid == j]), 1) for j in range(len(nk))],
                by_band={f"{lo // 1000}-{hi // 1000}k": round(float(np.mean(np.abs(d - g)[ok & (fk >= lo) & (fk < hi)])), 2)
                         for lo, hi in ((0, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))
                         if np.any(ok & (fk >= lo) & (fk < hi))},
                missing=int(np.sum(~ok)))
        n = len(fc)
        out[st] = dict(n=n, bound=float(bound(n)), frames=len(nk), rows=rows,
                       frame_match_ms=max(max(r["dt_ms"]) for r, (sp, _, _) in zip(res, tasks) if sp == spec))
        r = rows["his background, 4 seeds"]; c = rows["nearly clean"]
        lg(f"{st}: render vs forecast {c['render_vs_forecast']:.1f} clean, {r['render_vs_forecast']:.1f} with his "
           f"background (bound {bound(n):.0f}; edges {r['edges']:.1f}, middle {r['middle']:.1f}); his vs render "
           f"{r['his_vs_render']:.1f}, his vs forecast {r['his_vs_forecast']:.1f}")
    (OUT / f"step8_engine_audit_forecast{suffix}.json").write_text(json.dumps(dict(
        note="Mouth 35's rung-2 point, each sound rendered steady in time and read by Step 1's pipeline, against the "
             "game's frame-by-frame forecast; chi2 in his widened bars, one level fitted",
        stretches=out, seconds=round(time.time() - t0)), indent=1))
    return out


class Ceiling:
    """step8_ee_audit.TubeFit (middle frames) with a smooth source and npz resonance-and-anti-resonance pairs free."""
    NSRC = 4

    def __init__(self, cl, st, L, anat0, x0, npz=0):
        import step8_ee_audit as EA
        self.EA = EA
        self.T = EA.TubeFit(cl, st, L, anat0, x0, middle=True)
        self.u = np.log2(self.T.fk / 1000.0)
        self.sv = np.repeat(self.T.s, self.T.nk) - 0.5
        self.npz = npz

    def layout(self, v):
        n, lo, hi = self.T.layout(v)
        lo = np.r_[lo, [-40.0] * self.NSRC]; hi = np.r_[hi, [40.0] * self.NSRC]
        for _ in range(self.npz):
            lo = np.r_[lo, 1500.0, 40.0, 1500.0, 40.0]; hi = np.r_[hi, 7500.0, 2500.0, 7500.0, 2500.0]
        return n + self.NSRC + 4 * self.npz, lo, hi

    def resid(self, v, q):
        import step8_folds as S
        from prince_voice.onemouth import identify as I
        T = self.T
        n0 = T.layout(v)[0]
        snd = T.cl.sound(q[:8], T.st)
        tube = T.tube_db(v, q[:n0], snd)
        c = q[n0:n0 + self.NSRC]
        src = c[0] * self.u + c[1] * self.u ** 2 + c[2] * self.u ** 3 + c[3] * self.sv * self.u
        for j in range(self.npz):
            src = src + self.EA.pz_db(T.fk, *q[n0 + self.NSRC + 4 * j:n0 + self.NSRC + 4 * j + 4])
        p = T.L + np.concatenate(tube) + I.mic_db(T.fk, snd.th.shared["mic_tilt"]) + src
        w = 1 / T.sw ** 2
        g = float(np.sum(w * (T.y - p)) / np.sum(w))
        return (p + g - T.y) / T.sw

    def fit(self, v, q0, max_nfev=150):
        from scipy.optimize import least_squares
        n, lo, hi = self.layout(v)
        assert len(q0) == n, (v, len(q0), n)
        q0 = np.clip(q0, lo + 1e-9, hi - 1e-9)
        sc = np.r_[np.full(n - 4 * self.npz, 0.1), np.tile([100.0, 50.0, 100.0, 50.0], self.npz)]
        r = least_squares(lambda q: self.resid(v, q), q0, bounds=(lo, hi), diff_step=1e-3, x_scale=sc,
                          max_nfev=max_nfev, method="trf")
        rr = self.resid(v, r.x)
        return dict(chi2=float(rr @ rr), q=r.x.tolist(), nfev=int(r.nfev), p=n,
                    at_edges=[int(j) for j in range(n) if min(r.x[j] - lo[j], hi[j] - r.x[j]) < 1e-3])

    def band_misfit(self, v, q):
        r = self.resid(v, np.asarray(q, float)); fk = self.T.fk
        return {f"{lo / 1000:g}-{hi / 1000:g}k": [round(float(r[(fk >= lo) & (fk < hi)] @ r[(fk >= lo) & (fk < hi)]), 1),
                                                  int(np.sum((fk >= lo) & (fk < hi)))]
                for lo, hi in ((0, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 6000), (6000, 9000),
                               (9000, 16000)) if np.any((fk >= lo) & (fk < hi))}



def _old_name_ok(suffix=""):
    """Files without a tube tag hold the old tube's fits; refuse to overwrite them with another tube's."""
    from prince_voice.onemouth import identify as I
    if not suffix and not I.plain_tube():
        raise ValueError("this tube is not the old one (STEP8_GRAIN / STEP8_WIDE_MODES): name it in the suffix")

def sized(st, factor, n_spread=2, n_pz=4, suffix=""):
    import step8_rungs as R
    from scipy.stats import qmc
    from step7_game_lf import bound
    _old_name_ok(suffix)
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", [st])
    anat0 = np.asarray(c["z"][:8], float).copy()
    anat0[0] += np.log(factor)
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    if st in c["per"]:
        cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
        x35 = np.asarray(cl35.parts(c["z"], st)[1][:9], float)
        L = np.asarray(c["per"][st]["L"], float)
    else:
        x35 = None
        L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(anat0, st).frames]))
    tag = f"{st}_{factor:g}{suffix}"
    lgs = lambda s_: lg(f"{st} ({shape}) at x{factor:g} mouth 35's size: " + s_)  # noqa: E731
    out = dict(st=st, shape=shape, factor=factor, scale=float(anat0[0]), length=float(anat0[1]), runs={})

    def held(C):
        for j in (0, 1):
            C.T.alo = C.T.alo.copy(); C.T.ahi = C.T.ahi.copy()
            C.T.alo[j] = anat0[j] - 1e-4; C.T.ahi[j] = anat0[j] + 1e-4
        return C
    C0 = held(Ceiling(cl, st, L, anat0, x35 if x35 is not None else tmpl))
    n = len(C0.T.y)
    out.update(n=n, bound=float(bound(n)))
    starts = [("template", np.r_[anat0, tmpl])] + ([("m35", np.r_[anat0, x35])] if x35 is not None else [])
    _, lo, hi = C0.T.layout("A_still")
    for i, uu in enumerate(qmc.Sobol(9, scramble=True, seed=1).random(n_spread)):
        starts.append((f"spread{i}", np.r_[anat0, lo[8:17] + uu * (hi[8:17] - lo[8:17])]))

    def keep(name, C, v, fits):
        b = min(fits, key=lambda f: f["chi2"])
        out["runs"][name] = dict(best=b["chi2"], p=b["p"], q=b["q"], by_band=C.band_misfit(v, b["q"]),
                                 fits=[{k: f[k] for k in ("chi2", "nfev", "at_edges")} for f in fits])
        (OUT / f"step8_engine_audit_sized_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
        lgs(f"{name}: {b['chi2']:.1f} / {n} values (bound {bound(n):.0f}; {b['p']} unknowns, 2 of them held)")
        return np.asarray(b["q"])
    fits = [C0.fit("A_still", np.r_[q0, np.zeros(4)]) for _, q0 in starts]
    qA = keep("still_smooth_source", C0, "A_still", fits)
    qD = keep("curves_smooth_source", C0, "D_all_curves",
              [C0.fit("D_all_curves", np.r_[C0.T.lift("A_still", qA[:17], "D_all_curves"), qA[17:]])])
    C1 = held(Ceiling(cl, st, L, anat0, tmpl, npz=1))
    fits = []
    for uu in qmc.Sobol(2, scramble=True, seed=3).random(n_pz):
        fz, fp = 1500 + uu * 6000
        fits.append(C1.fit("D_all_curves", np.r_[qD, fz, 300.0, fp, 300.0]))
    keep("curves_smooth_source_one_pair", C1, "D_all_curves", fits)
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_engine_audit_sized_{tag}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def H_with(model, th, shape, stretches, extra):
    """model.H_shape (the game's tube, 'exact' form) with extra side pockets [(host section, neck area cm2, neck
    length cm, volume cm3)] in the template's sizes (build_tract scales them with his size)."""
    import copy
    from prince_voice.onemouth import identify as I
    fs = np.unique(np.concatenate([model.freqs[s_] for s_ in stretches]))
    fr, fn = model.T[shape]
    fn2 = copy.deepcopy(fn)
    fn2["pockets"] = list(fn2["pockets"]) + [tuple(float(v) if i else int(v) for i, v in enumerate(e)) for e in extra]
    T = I.build_tract(model.SC, fr, fn2, fs, th, shape, model.grain, model.form).build()
    return fs, 20 * np.log10(np.abs(T.voiced()["H_tube"]) + 1e-30)


BR_LO = np.log([0.003, 0.05, 0.003]); BR_HI = np.log([0.4, 1.5, 0.8])


class CeilingBranch(Ceiling):
    """Ceiling with two real side pockets (log neck area, log neck length, log volume each) at fixed hosts."""

    def __init__(self, cl, st, L, anat0, x0, hosts=(4, 34)):
        super().__init__(cl, st, L, anat0, x0, npz=0)
        self.hosts = hosts

    def layout(self, v):
        n, lo, hi = super().layout(v)
        return n + 3 * len(self.hosts), np.r_[lo, np.tile(BR_LO, len(self.hosts))], np.r_[hi, np.tile(BR_HI, len(self.hosts))]

    def resid(self, v, q):
        import step8_folds as S
        from prince_voice.onemouth import identify as I
        T = self.T
        n0 = T.layout(v)[0]
        b = np.exp(np.asarray(q[n0 + self.NSRC:], float)).reshape(len(self.hosts), 3)
        extra = [(h, *bb) for h, bb in zip(self.hosts, b)]
        snd = T.cl.sound(q[:8], T.st)
        cache, tube = {}, []
        for (xj, lev), f in zip(T.shapes(v, q[:n0]), T.frames):
            key = tuple(np.round(xj, 12))
            if key not in cache:
                cache[key] = H_with(T.cl.model, S.Sound.with_x(snd, xj), T.shape, [T.st], extra)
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


def branches(st, n_starts=4):
    import step8_rungs as R
    from scipy.stats import qmc
    from step7_game_lf import bound
    _old_name_ok()
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    d = json.loads((OUT / f"step8_engine_audit_ceiling_{st}.json").read_text())
    qC = np.asarray(d["runs"]["curves_smooth_source"]["q"], float)
    cl = R.Climber("his", [st])
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    if st in c["per"]:
        L = np.asarray(c["per"][st]["L"], float)
    else:
        L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(qC[:8], st).frames]))
    out = dict(st=st, shape=shape, n=d["n"], bound=d["bound"], C=d["runs"]["curves_smooth_source"]["best"],
               C_one_pair=d["runs"].get("curves_smooth_source_one_pair", {}).get("best"),
               C_two_pairs=d["runs"].get("curves_smooth_source_two_pairs", {}).get("best"), runs={})
    scale = float(np.exp(qC[0]))
    for hosts in ((4, 34), (4, 31)):
        CB = CeilingBranch(cl, st, L, qC[:8], tmpl, hosts=hosts)
        fits = []
        for i, uu in enumerate(qmc.Sobol(6, scramble=True, seed=7).random(n_starts)):
            q0 = np.r_[qC, np.tile(BR_LO, 2) + uu * np.tile(BR_HI - BR_LO, 2)]
            f = CB.fit("D_all_curves", q0); fits.append(f)
            lg(f"{st} ({shape}), pockets at sections {hosts}, start {i}: {f['chi2']:.1f} (bound {d['bound']:.0f}; C "
               f"without them {d['runs']['curves_smooth_source']['best']:.1f})")
        b = min(fits, key=lambda f: f["chi2"])
        br = np.exp(np.asarray(b["q"][-6:])).reshape(2, 3)
        sizes = []
        for h, (a, l_, v) in zip(hosts, br):
            A_, L_, V_ = a * scale ** 2, l_ * scale, v * scale ** 3                 # at his size (build_tract's scale)
            sizes.append(dict(host=h, neck_cm2=A_, neck_cm=L_, volume_cm3=V_,
                              helmholtz_hz=35000.0 / (2 * np.pi) * np.sqrt(A_ / ((L_ + 0.85 * np.sqrt(A_ / np.pi)) * V_))))
        out["runs"][str(hosts)] = dict(best=b["chi2"], p=b["p"], fits=[{k: f[k] for k in ("chi2", "nfev", "at_edges")}
                                                                       for f in fits], q=b["q"], pockets=sizes,
                                       by_band=CB.band_misfit("D_all_curves", b["q"]))
        lg(f"{st}: best with pockets at {hosts}: {b['chi2']:.1f}; " + "; ".join(
            f"section {z['host']}: neck {z['neck_cm2']:.3f} cm2 x {z['neck_cm']:.2f} cm, {z['volume_cm3']:.3f} cm3, "
            f"~{z['helmholtz_hz']:.0f} Hz" for z in sizes))
        (OUT / f"step8_engine_audit_branches_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_engine_audit_branches_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def _tuned(f_hz, scale, A=0.03, L=0.3):
    """A pocket (template sizes: neck area, neck length, volume; log) whose resonance is f_hz at his size."""
    A_, L_ = A * scale ** 2, L * scale
    V_ = A_ / ((L_ + 0.85 * np.sqrt(A_ / np.pi)) * (2 * np.pi * f_hz / 35000.0) ** 2)
    return np.clip(np.log([A, L, V_ / scale ** 3]), BR_LO + 1e-6, BR_HI - 1e-6)


def branches2(st, suffix=""):
    """suffix: which C2 fit to start from (and the file it writes), e.g. "_wide12" for B7's wide-tube C2; the tube
    itself is whatever the environment sets (STEP8_WIDE_MODES, STEP8_GRAIN)."""
    import step8_rungs as R
    from step7_game_lf import bound
    _old_name_ok(suffix)
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    d = json.loads((OUT / f"step8_engine_audit_sized_{st}_1{suffix}.json").read_text())
    qC = np.asarray(d["runs"]["curves_smooth_source"]["q"], float)
    qP = np.asarray(d["runs"]["curves_smooth_source_one_pair"]["q"], float)
    fz = float(qP[41])
    cl = R.Climber("his", [st])
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    L = np.asarray(c["per"][st]["L"], float) if st in c["per"] else \
        -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(qC[:8], st).frames]))
    scale = float(np.exp(qC[0]))
    out = dict(st=st, shape=shape, n=d["n"], bound=d["bound"], C2=d["runs"]["curves_smooth_source"]["best"],
               C2_one_pair=d["runs"]["curves_smooth_source_one_pair"]["best"], pair_zero_hz=fz, runs={})
    off = np.log([0.4, 0.05, 0.003])                    # a pocket whose resonance is far above the band
    for hosts in ((4, 34), (4, 31), (4, 28)):
        CB = CeilingBranch(cl, st, L, qC[:8], tmpl, hosts=hosts)
        for j in (0, 1):
            CB.T.alo = CB.T.alo.copy(); CB.T.ahi = CB.T.ahi.copy()
            CB.T.alo[j] = qC[j] - 1e-4; CB.T.ahi[j] = qC[j] + 1e-4
        fits = []
        for lab, b0 in (("front tuned", np.r_[off, _tuned(fz, scale)]), ("back tuned", np.r_[_tuned(fz, scale), off]),
                        ("both tuned", np.r_[_tuned(fz, scale), _tuned(fz * 1.2, scale)])):
            f = CB.fit("D_all_curves", np.r_[qC, b0]); f["start"] = lab; fits.append(f)
            lg(f"{st} ({shape}), pockets at {hosts}, {lab} ({fz:.0f} Hz): {f['chi2']:.1f} (bound {d['bound']:.0f}; "
               f"without {out['C2']:.1f}, free pair {out['C2_one_pair']:.1f})")
        b = min(fits, key=lambda f: f["chi2"])
        br = np.exp(np.asarray(b["q"][-6:])).reshape(2, 3)
        sizes = []
        for h, (a, l_, v) in zip(hosts, br):
            A_, L_, V_ = a * scale ** 2, l_ * scale, v * scale ** 3
            sizes.append(dict(host=h, neck_cm2=A_, neck_cm=L_, volume_cm3=V_,
                              helmholtz_hz=35000.0 / (2 * np.pi) * np.sqrt(A_ / ((L_ + 0.85 * np.sqrt(A_ / np.pi)) * V_))))
        out["runs"][str(hosts)] = dict(best=b["chi2"], start=b["start"], q=b["q"], pockets=sizes,
                                       fits=[{k: f[k] for k in ("start", "chi2", "nfev", "at_edges")} for f in fits],
                                       by_band=CB.band_misfit("D_all_curves", b["q"]))
        lg(f"{st}: best with pockets at {hosts}: {b['chi2']:.1f}; " + "; ".join(
            f"section {z['host']}: neck {z['neck_cm2']:.3f} cm2 x {z['neck_cm']:.2f} cm, {z['volume_cm3']:.3f} cm3, "
            f"~{z['helmholtz_hz']:.0f} Hz" for z in sizes))
        (OUT / f"step8_engine_audit_branches2_{st}{suffix}.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_engine_audit_branches2_{st}{suffix}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


ALL_VOICED = ("0", "1", "2", "3", "4", "5", "6", "7", "8", "11", "14", "17")


def ceiling(st, n_spread=4, n_pz=6):
    import step8_rungs as R
    from scipy.stats import qmc
    from step7_game_lf import bound
    _old_name_ok()
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", [st])
    anat0 = np.asarray(c["z"][:8], float)
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    if st in c["per"]:
        cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
        x35 = np.asarray(cl35.parts(c["z"], st)[1][:9], float)
        L = np.asarray(c["per"][st]["L"], float); base = "mouth 35's flow"
    else:
        x35 = None
        snd = cl.sound(anat0, st)
        k = np.concatenate([f["k"] for f in snd.frames])
        L = -12.0 * np.log2(k); base = "-12 dB/octave"
    lgs = lambda s: lg(f"{st} ({shape}): " + s)  # noqa: E731
    C0 = Ceiling(cl, st, L, anat0, x35 if x35 is not None else tmpl)
    n = len(C0.T.y)
    out = dict(st=st, shape=shape, n=n, bound=float(bound(n)), frames=len(C0.T.frames), source_base=base, runs={})
    if n == 0:
        out["note"] = "no middle frames"
        (OUT / f"step8_engine_audit_ceiling_{st}.json").write_text(json.dumps(out, indent=1, default=float))
        return out
    starts = [("template", np.r_[anat0, tmpl])] + ([("m35", np.r_[anat0, x35])] if x35 is not None else [])
    _, lo, hi = C0.T.layout("A_still")
    for i, uu in enumerate(qmc.Sobol(17, scramble=True, seed=1).random(n_spread)):
        starts.append((f"spread{i}", lo + uu * (hi - lo)))

    def keep(name, C, v, fits):
        b = min(fits, key=lambda f: f["chi2"])
        out["runs"][name] = dict(best=b["chi2"], p=b["p"], fits=[{k: f[k] for k in ("start", "chi2", "nfev", "at_edges")}
                                                                 for f in fits], q=b["q"],
                                 by_band=C.band_misfit(v, b["q"]))
        (OUT / f"step8_engine_audit_ceiling_{st}.json").write_text(json.dumps(out, indent=1, default=float))
        lgs(f"{name}: {b['chi2']:.1f} / {n} values (bound {bound(n):.0f}; {b['p']} unknowns)")
        return np.asarray(b["q"])

    fits = []
    for name, q0 in starts:
        f = C0.fit("A_still", np.r_[q0, np.zeros(4)]); f["start"] = name; fits.append(f)
        lgs(f"still, smooth source, from {name}: {f['chi2']:.1f}")
    qA = keep("still_smooth_source", C0, "A_still", fits)
    qD0 = np.r_[C0.T.lift("A_still", qA[:17], "D_all_curves"), qA[17:]]
    f = C0.fit("D_all_curves", qD0); f["start"] = "nested"
    qD = keep("curves_smooth_source", C0, "D_all_curves", [f])
    C1 = Ceiling(cl, st, L, anat0, tmpl, npz=1)
    fits = []
    for i, uu in enumerate(qmc.Sobol(2, scramble=True, seed=3).random(n_pz)):
        fz, fp = 1500 + uu * 6000
        f = C1.fit("D_all_curves", np.r_[qD, fz, 300.0, fp, 300.0]); f["start"] = f"pair {fz:.0f}/{fp:.0f}"
        fits.append(f)
        lgs(f"curves, smooth source, one pair from {fz:.0f}/{fp:.0f}: {f['chi2']:.1f}")
    q1 = keep("curves_smooth_source_one_pair", C1, "D_all_curves", fits)
    C2 = Ceiling(cl, st, L, anat0, tmpl, npz=2)
    fits = []
    for i, uu in enumerate(qmc.Sobol(2, scramble=True, seed=4).random(max(n_pz // 2, 2))):
        fz, fp = 1500 + uu * 6000
        f = C2.fit("D_all_curves", np.r_[q1, fz, 300.0, fp, 300.0]); f["start"] = f"second pair {fz:.0f}/{fp:.0f}"
        fits.append(f)
        lgs(f"curves, smooth source, two pairs (second from {fz:.0f}/{fp:.0f}): {f['chi2']:.1f}")
    keep("curves_smooth_source_two_pairs", C2, "D_all_curves", fits)
    out["seconds"] = round(time.time() - t0)
    (OUT / f"step8_engine_audit_ceiling_{st}.json").write_text(json.dumps(out, indent=1, default=float))
    return out


HISS = {"ɕ": "9_ɕ", "ɕ first third": "9_ɕ", "ɕ middle third": "9_ɕ", "ɕ last third": "9_ɕ", "p": "5_m",
        "t1": "2_n", "t2": "2_n"}


class HissFit:
    def __init__(self, model, th, anat, shape, rows, bands):
        from step7_game_lf import SH
        self.model, self.shape = model, shape
        self.th = th.copy()
        for k, v in zip(SH, anat):
            self.th.shared[k] = float(v)
        keep = [j for j, r in enumerate(rows) if j > 0 and r["level_db"] is not None]
        self.y = np.array([rows[j]["level_db"] for j in keep]); self.sig = np.array([rows[j]["errbar_db"] for j in keep])
        self.bands = [bands[j] for j in keep]
        self.f = np.concatenate([np.geomspace(a, b, 24, endpoint=False) for a, b in self.bands])
        self.x0 = np.r_[np.zeros(8), float(model.T[shape][0]["velum"])]
        g = self.th.shared
        fr, _ = model.T[shape]
        self.total = float(np.sum(fr["lengths"])) * float(np.exp(g["scale"])) * float(np.exp(g.get("length", 0.0)))

    def levels(self, x, pos, lc):
        import step8_folds as S
        from prince_voice.onemouth import identify as I, calc as K
        thx = self.th.copy(); thx.shapes = dict(self.th.shapes)
        thx.shapes[self.shape] = dict(c=np.asarray(x[:8], float), velum=max(float(x[8]), 0.0))
        fr, fn = self.model.T[self.shape]
        T = I.build_tract(self.model.SC, fr, fn, self.f, thx, self.shape, self.model.grain, self.model.form, sub="tree")
        T.tube.kids.append((float(pos) * self.total, K.Source(name="fric")))
        H = T.build().noise("fric", corner=10 ** lc)["H"]
        P = np.abs(H) ** 2 * 10 ** (I.mic_db(self.f, self.th.shared["mic_tilt"]) / 10)
        return 10 * np.log10(P.reshape(len(self.bands), 24).mean(1) + 1e-300)

    def resid(self, q, free_shape):
        x = q[2:] if free_shape else self.x0
        p = self.levels(x, q[0], q[1])
        w = 1 / self.sig ** 2
        g = float(np.sum(w * (self.y - p)) / np.sum(w))
        return (p + g - self.y) / self.sig

    def fit(self, q0, free_shape):
        import step8_folds as S
        from scipy.optimize import least_squares
        lo = np.r_[0.02, 2.5]; hi = np.r_[0.999, 4.6]
        if free_shape:
            lo = np.r_[lo, S.X_LO]; hi = np.r_[hi, S.X_HI]
        q0 = np.clip(q0, lo + 1e-9, hi - 1e-9)
        r = least_squares(lambda q: self.resid(q, free_shape), q0, bounds=(lo, hi), diff_step=1e-3, x_scale=0.1,
                          max_nfev=200, method="trf")
        rr = self.resid(r.x, free_shape)
        return dict(chi2=float(rr @ rr), q=r.x.tolist(), resid=rr.round(2).tolist(),
                    place_cm_from_folds=float(r.x[0] * self.total), corner_hz=float(10 ** r.x[1]))


def hiss():
    import step8_rungs as R
    from step7_game_lf import bound
    t0 = time.time()
    d = json.loads((OUT / "step6_shape.json").read_text())["hiss"]
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", ["6"])
    out = dict(note="his hiss windows' third-octave bands (Step 6.5) against the engine's noise source in the "
                    "calculator; mouth 35's anatomy", windows={})
    for win, shape in HISS.items():
        H = HissFit(cl.model, cl.th, c["z"][:8], shape, d[win], d["bands_Hz"])
        n = len(H.y)
        res = {}
        for free in (False, True):
            fits = []
            for pos in (0.5, 0.7, 0.85, 0.95):
                for lc in (3.3, 3.8, 4.3):
                    q0 = np.r_[pos, lc, H.x0] if free else np.r_[pos, lc]
                    if free and res:              # from the held shape's best, and a few places
                        q0 = np.r_[pos, lc, H.x0] if (pos, lc) != (0.85, 3.8) else np.r_[res["template_shape"]["q"], H.x0]
                    fits.append(H.fit(q0, free))
            b = min(fits, key=lambda f: f["chi2"])
            key = "widths_free" if free else "template_shape"
            res[key] = dict(b, unknowns=(11 if free else 2) + 1)
            lg(f"{win} ({shape}), {key}: {b['chi2']:.1f} / {n} bands (bound {bound(n):.0f}; {res[key]['unknowns']} "
               f"unknowns); source {b['place_cm_from_folds']:.2f} cm from the folds of {H.total:.2f}, corner "
               f"{b['corner_hz']:.0f} Hz")
        out["windows"][win] = dict(shape=shape, n=n, bound=float(bound(n)), his=H.y.tolist(), bars=H.sig.tolist(),
                                   bands=H.bands, **res)
        (OUT / "step8_engine_audit_hiss.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (OUT / "step8_engine_audit_hiss.json").write_text(json.dumps(out, indent=1, default=float))
    return out


_RC = {}


def _reach_job(task):
    st, anat, x9, F, j, fs = task
    import step8_rungs as R
    import step8_folds as S
    if st not in _RC:
        _RC[st] = R.Climber("his", [st])
    cl = _RC[st]
    snd = cl.sound(np.asarray(anat, float), st)
    th = S.Sound.with_x(snd, np.asarray(x9, float))
    kern = S.kernels(cl.model, th, snd.shape, fs)
    fr = snd.frames[j]
    M = S.scaled_folds(float(np.exp(F[0])))
    stiff = S.stiff_start(cl.model, st)[j] * float(np.exp(F[0])) ** 2   # the same pitch from folds of another size
    r = S.frame_flow(M, kern, S.PS0 * float(np.exp(F[1])), stiff, float(np.exp(F[3])), float(F[2]), None,
                     float(fr["f0"]), int(fr["k"].max()), fs)
    if r is None:
        return dict(st=st, F=list(map(float, F)), La=None)
    return dict(st=st, F=list(map(float, F)), La=r["La"][fr["k"] - 1].tolist(), f0=r["f0"])


def reach(sts=("6", "8", "11", "14", "17", "1", "3", "0"), n_grid=48, workers=4, fs=88200.0):
    import multiprocessing as mp
    from scipy.stats import qmc
    import step8_refine_move as RM
    import step8_rungs as R
    from step7_game_lf import bound
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    lo, hi = RM.fold_range_climb()
    grid = [lo + u * (hi - lo) for u in qmc.Sobol(4, scramble=True, seed=5).random(n_grid)]
    jobs, need = [], {}
    for st in sts:
        p = OUT / f"step8_engine_audit_ceiling_{st}.json"
        if not p.exists():
            continue
        d = json.loads(p.read_text())
        run = d["runs"].get("curves_smooth_source")
        if run is None:
            continue
        q = np.asarray(run["q"], float)
        cl = R.Climber("his", [st])
        shape = cl.model.data[st]["shape"]
        tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
        if st in c["per"]:
            L = np.asarray(c["per"][st]["L"], float)
        else:
            L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(q[:8], st).frames]))
        C0 = Ceiling(cl, st, L, q[:8], tmpl)
        T = C0.T
        j = int(np.argmin(np.abs(T.s - 0.5)))              # the middle frame of the middle frames
        off = np.cumsum([0] + T.nk)
        sel = slice(off[j], off[j + 1])
        k = T.frames[j]["k"]
        Lj = T.L[sel]
        u = C0.u[sel]; sv = C0.sv[sel]
        cs = q[37:41]
        corr = cs[0] * u + cs[1] * u ** 2 + cs[2] * u ** 3 + cs[3] * sv * u
        sh = T.shapes("D_all_curves", q[:37])[j][0]
        jj = T.keep[j]                                       # its index among the stretch's frames
        need[st] = dict(frame=jj, t=float(T.frames[j]["t"]), f0=float(T.frames[j]["f0"]), k=k.tolist(),
                        need=(Lj + corr).tolist(), corr=corr.tolist(), sig=T.sw[sel].tolist(),
                        anat=q[:8].tolist(), x9=list(map(float, sh)))
        Fs = list(grid)
        if st in c["per"]:
            Fs = [np.asarray(cl35.parts(c["z"], st)[0], float)] + Fs
        jobs += [(st, q[:8].tolist(), list(map(float, sh)), list(map(float, F)), jj, fs) for F in Fs]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_reach_job, jobs, chunksize=1)
    pth = OUT / "step8_engine_audit_reach.json"
    out = json.loads(pth.read_text()) if pth.exists() else dict(
        note="the source C's ceiling needed at each sound's middle frame, against the real folds' flow at 48 spread "
             "settings (and mouth 35's own) on C's own tube and anatomy", stretches={})
    for st, nd in need.items():
        y = np.asarray(nd["need"]); sg = np.asarray(nd["sig"]); w = 1 / sg ** 2
        rows = []
        for r in res:
            if r["st"] != st or r["La"] is None:
                continue
            d_ = np.asarray(r["La"]) - y
            g = float(np.sum(w * d_) / np.sum(w))
            z = (d_ - g) / sg
            rows.append(dict(F=r["F"], chi2=float(z @ z), resid=z.round(2).tolist()))
        rows.sort(key=lambda r: r["chi2"])
        cz = np.asarray(nd["corr"]); gc = float(np.sum(w * cz) / np.sum(w)); zc = (cz - gc) / sg
        n = len(y)
        out["stretches"][st] = dict(nd, n=n, bound=float(bound(n)), correction_chi2=float(zc @ zc),
                                    sang=len(rows), tried=sum(1 for r in res if r["st"] == st), best=rows[:5])
        lg(f"{st}: the source needed at {nd['t']:.3f} s ({n} values, bound {bound(n):.0f}): its smooth correction "
           f"alone {zc @ zc:.1f}; the folds' best of {len(rows)} singing settings {rows[0]['chi2'] if rows else None}")
    out["seconds"] = out.get("seconds", 0) + round(time.time() - t0)
    pth.write_text(json.dumps(out, indent=1, default=float))
    return out


def _refine_job(task):
    st, nd, starts = task
    from scipy.optimize import least_squares
    import step8_refine_move as RM
    lo, hi = RM.fold_range_climb()
    sc = np.array([1.0, 1.0, 100.0, 1.0])               # the gap in units of 0.01 cm
    y = np.asarray(nd["need"]); sg = np.asarray(nd["sig"]); w = 1 / sg ** 2
    u = np.log2(np.asarray(nd["k"]) * nd["f0"] / 1000.0)
    A = np.c_[np.ones(len(y)), u]
    calls = []

    def resid(v):
        F = v / sc
        r = _reach_job((st, nd["anat"], nd["x9"], F, nd["frame"], 88200.0))
        if r["La"] is None:
            calls.append(None)
            return np.full(len(y), 30.0)
        d = y - np.asarray(r["La"])
        c, *_ = np.linalg.lstsq(A * np.sqrt(w)[:, None], d * np.sqrt(w), rcond=None)
        z = (np.asarray(r["La"]) + A @ c - y) / sg
        calls.append(float(z @ z))
        return z
    out = []
    for F0 in starts:
        q0 = np.clip(np.asarray(F0, float), lo + 1e-6, hi - 1e-6) * sc
        r = least_squares(resid, q0, bounds=(lo * sc, hi * sc), diff_step=0.03, max_nfev=40, method="trf")
        z = resid(r.x)
        out.append(dict(start=list(map(float, F0)), F=(r.x / sc).tolist(), chi2=float(z @ z), nfev=int(r.nfev)))
    return dict(st=st, fits=out, evaluations=len(calls), silent=sum(1 for c in calls if c is None))


def refine(sts, workers=4):
    import multiprocessing as mp
    t0 = time.time()
    d = json.loads((OUT / "step8_engine_audit_reach.json").read_text())
    tasks = []
    for st in sts:
        r = d["stretches"][st]
        nd = {k: r[k] for k in ("frame", "t", "f0", "k", "need", "sig", "anat", "x9")}
        tasks.append((st, nd, [b["F"] for b in r["best"][:3]]))
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_refine_job, tasks, chunksize=1)
    pth = OUT / "step8_engine_audit_reach_refined.json"
    out = json.loads(pth.read_text()) if pth.exists() else dict(note="D2: the folds' settings fitted to the source "
                                                                     "C needed (level and tilt fitted)", stretches={})
    for r in res:
        st = r["st"]; b = min(r["fits"], key=lambda f: f["chi2"])
        out["stretches"][st] = dict(r, n=d["stretches"][st]["n"], bound=d["stretches"][st]["bound"], best=b)
        lg(f"{st}: the folds fitted to the needed source: {b['chi2']:.1f} / {d['stretches'][st]['n']} values (bound "
           f"{d['stretches'][st]['bound']:.0f}) at F {np.round(b['F'], 3).tolist()}; {r['silent']} of "
           f"{r['evaluations']} runs silent")
    out["seconds"] = out.get("seconds", 0) + round(time.time() - t0)
    pth.write_text(json.dumps(out, indent=1, default=float))


def gap():
    import step8_rungs as R
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    F35, x = cl35.parts(c["z"], "14")
    F35 = np.asarray(F35, float)
    snd = cl35.sound(np.asarray(c["z"][:8], float), "14")
    j = len(snd.frames) // 2
    rows = []
    for pf in (1.0, 0.7, 0.5, 0.35):
        for dg in (0.0, 0.01, 0.02, 0.04):
            F = F35.copy(); F[1] += np.log(pf); F[2] += dg
            r = _reach_job(("14", c["z"][:8], list(map(float, x[:9])), F, j, 88200.0))
            h12 = None if r["La"] is None else float(r["La"][0] - r["La"][1])
            lev = None if r["La"] is None else float(10 * np.log10(np.sum(10 ** (np.asarray(r["La"]) / 10))))
            rows.append(dict(push_x=pf, gap_plus_cm=dg, gap_cm=float(F[2]), sings=r["La"] is not None, h1_h2_flow_db=h12,
                             level_db=lev))
            lg(f"push x{pf}, gap {F[2]:.3f} cm: " + ("silent" if h12 is None else f"flow H1-H2 {h12:.1f} dB, level "
                                                                                 f"{lev:.1f} dB"))
    (OUT / "step8_engine_audit_gap.json").write_text(json.dumps(dict(
        note="mouth 35's iː 14, its middle frame, steady (64-point folds, 88.2 kHz, cold start, tuned to his pitch): "
             "the flow's H1-H2 as the push falls and the rest gap opens", F35=F35.tolist(), rows=rows,
        seconds=round(time.time() - t0)), indent=1, default=float))


def _levels(frames):
    amp = [np.asarray(f["amp"]) for f in frames]; fl = [np.asarray(f["floor"], bool) for f in frames]
    lev = np.array([10 * np.log10(np.sum(np.where(q, 0.0, a ** 2)) + 1e-30) for a, q in zip(amp, fl)])
    h1 = np.array([20 * np.log10(max(a[0], 1e-12)) for a in amp])
    h2 = np.array([20 * np.log10(max(a[1], 1e-12)) if len(a) > 1 else np.nan for a in amp])
    h2f = np.array([bool(q[1]) if len(q) > 1 else True for q in fl])
    return dict(t=np.array([f["t"] for f in frames]), f=np.array([f["f"] for f in frames]), lev=lev, H1=h1, H2=h2,
                H2_floor=h2f)


def step6_rules(F, a, b):
    """Step 6.3's onset and offset measures (step6_measure.starts_stops) on frames F of one voiced run a..b."""
    js = np.where((F["t"] >= a) & (F["t"] <= b))[0]
    t = F["t"][js]
    on = js[t <= a + 0.06]; st_on = js[(t > a + 0.03) & (t <= a + 0.06)]
    off = js[t >= b - 0.08]; st_off = js[(t >= b - 0.13) & (t < b - 0.08)]
    ref_on = float(np.median(F["lev"][st_on])); ref_off = float(np.median(F["lev"][st_off]))
    reach = next((float(F["t"][j] - a) for j in on if F["lev"][j] >= ref_on - 3), None)
    n5 = on[:5]; n10 = off[-10:]
    rise = float(np.polyfit(np.arange(len(n5)), F["lev"][n5], 1)[0]) if len(n5) >= 3 else None
    fall = float(np.polyfit(np.arange(len(n10)), F["lev"][n10], 1)[0]) if len(n10) >= 3 else None

    def h12(js_):
        ok = ~F["H2_floor"][js_]
        return float(np.median((F["H1"] - F["H2"])[js_][ok])) if ok.any() else None
    return dict(onset=dict(first_frame_re_steady_db=float(F["lev"][on[0]] - ref_on),
                           ms_to_within_3db=None if reach is None else 1000 * reach, rise_db_per_cycle_first5=rise,
                           f0_first_hz=float(F["f"][on[0]]), f0_steady_hz=float(np.median(F["f"][st_on])),
                           h1_h2_first_db=h12(on[:3]), h1_h2_steady_db=h12(st_on)),
                offset=dict(last_frame_re_steady_db=float(F["lev"][off[-1]] - ref_off), fall_db_per_cycle_last10=fall,
                            f0_last_hz=float(F["f"][off[-1]]), f0_before_hz=float(np.median(F["f"][st_off])),
                            h1_h2_last_db=h12(off[-3:]), h1_h2_before_db=h12(st_off)))


ONSETS = [(0.0005, 0.005), (0.002, 0.01), (0.005, 0.02), (0.01, 0.04), (0.02, 0.08), (0.04, 0.16)]


def _onset_job(task):
    rise, fall, seed = task
    import step1_errorbars as S1
    import step8_irregular as I
    import step8_moving_render as MR
    import step8_rung_checks as RC
    from prince_voice.onemouth import clip as C
    sv = RC.survivor(str(RAW / "his_r2_35_spec_14.pkl"))
    p, _ = MR.render_breath_moving(sv, dur_hold=0.12, rise=rise, fall=fall)
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * SR), int(tail * SR)
    nz, x, sr0 = I.background(nl + len(p) + nt, SR, seed + 300)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    mid = slice(nl + int(0.1 * SR), nl + len(p) - int(0.1 * SR))
    y *= I.his_level(x, sr0, C.SEGMENTS[14][1:]) / np.sqrt(np.mean(y[mid] ** 2))
    res = S1.pipeline(y + nz, SR, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / SR)])
    run = max(res["runs"], key=len)
    F = _levels(res["frames"])
    out = step6_rules(F, float(run[0]), float(run[-1]))
    out.update(rise_s=rise, fall_s=fall, seed=seed, runs=len(res["runs"]), run_ms=1000 * float(run[-1] - run[0]))
    return out


def render_shaped(sv, k_on, k_off, rise=0.04, fall=0.16, dur_hold=0.12, fs=176400.0, tau=0.008):
    """step8_moving_render.render_breath_moving, the stiffness also shaped: x k_on at the start (fading over 8 ms),
    rising to x k_off over the fall."""
    import step8_folds as S
    import step8_moving_render as MR
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    tf = np.array([f["t"] for f in sv.frames])
    t_a, t_b = tf[0] - dur_hold, tf[-1] + dur_hold
    n = int((t_b - t_a + 0.06) * fs)
    tt = np.arange(n) / fs
    T = t_b - t_a
    sfac = np.exp(np.interp(t_a + tt, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    sfac = sfac * (1 + (k_on - 1) * np.exp(-tt / tau)) * (1 + (k_off - 1) * np.clip((tt - (T - fall)) / fall, 0, 1))
    kick = getattr(sv, "kick", 1.0)
    env = np.clip(tt / rise, 0, 1) * np.clip((T - tt) / fall, 0, 1) * (1 + (kick - 1) * np.exp(-tt / 0.04))
    U, _, A = MR.run_moving(M, S.PS0 * push, sv.tube, sv.stiffs[0], n, fs, zeta, dx0, MR.progress(t_a + tt, tf),
                            state=None, turb=None, env=env, sfac=sfac, kern=sv.kern(fs))
    t_out = t_a + np.arange(int(round(n * SR / fs))) / SR
    return MR.radiate_moving(U, fs, sv.tube, MR.progress(t_out, tf), SR)


def onset2(tau=0.008, sets=((1.0, 1.0), (1.25, 1.3), (1.5, 1.6), (1.8, 2.0)), tag=""):
    import step1_errorbars as S1
    import step8_irregular as I
    import step8_rung_checks as RC
    from prince_voice.onemouth import clip as C
    t0 = time.time()
    sv = RC.survivor(str(RAW / "his_r2_35_spec_14.pkl"))
    res = []
    for k_on, k_off in sets:
        p = render_shaped(sv, k_on, k_off, tau=tau)
        lead, tail = 1.0, 0.30
        nl, nt = int(lead * SR), int(tail * SR)
        nz, x, sr0 = I.background(nl + len(p) + nt, SR, 301)
        y = np.r_[np.zeros(nl), p, np.zeros(nt)]
        mid = slice(nl + int(0.1 * SR), nl + len(p) - int(0.1 * SR))
        y *= I.his_level(x, sr0, C.SEGMENTS[14][1:]) / np.sqrt(np.mean(y[mid] ** 2))
        rr = S1.pipeline(y + nz, SR, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / SR)])
        run = max(rr["runs"], key=len)
        o = step6_rules(_levels(rr["frames"]), float(run[0]), float(run[-1]))
        o.update(k_on=k_on, k_off=k_off, tau_s=tau)
        res.append(o)
        a, f = o["onset"], o["offset"]
        lg(f"stiffness x{k_on} at the start (fading over {1000 * tau:.0f} ms), x{k_off} at the end: onset first {a['first_frame_re_steady_db']:.1f} dB, "
           f"{a['rise_db_per_cycle_first5']:.2f} dB/cycle, within 3 dB {a['ms_to_within_3db']:.1f} ms, f0 "
           f"{a['f0_first_hz']:.0f} -> {a['f0_steady_hz']:.0f}; offset last {f['last_frame_re_steady_db']:.1f} dB, "
           f"{f['fall_db_per_cycle_last10']:.2f} dB/cycle, f0 {f['f0_before_hz']:.0f} -> {f['f0_last_hz']:.0f}, "
           f"H1-H2 {f['h1_h2_before_db']:.1f} -> {f['h1_h2_last_db']:.1f}")
    (OUT / f"step8_engine_audit_onset2{tag}.json").write_text(json.dumps(dict(
        note="as onset (push rise 40 ms, fall 160 ms), the folds' stiffness also shaped (x k_on at the start, fading "
             "over 8 ms; rising to x k_off over the fall)", runs=res, seconds=round(time.time() - t0)), indent=1,
        default=float))


def onset(workers=4):
    import multiprocessing as mp
    t0 = time.time()
    his = json.loads((OUT / "step6_chain.json").read_text()) if False else None
    tasks = [(r, f, sd) for (r, f) in ONSETS for sd in (1, 2)]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_onset_job, tasks, chunksize=1)
    for r in res:
        o, f = r["onset"], r["offset"]
        lg(f"push rise {1000 * r['rise_s']:.1f} ms, fall {1000 * r['fall_s']:.0f} ms (seed {r['seed']}): onset first "
           f"{o['first_frame_re_steady_db']:.1f} dB, {o['rise_db_per_cycle_first5']:.2f} dB/cycle, within 3 dB "
           f"{o['ms_to_within_3db']} ms, f0 {o['f0_first_hz']:.0f} -> {o['f0_steady_hz']:.0f}; offset last "
           f"{f['last_frame_re_steady_db']:.1f} dB, {f['fall_db_per_cycle_last10']:.2f} dB/cycle, f0 "
           f"{f['f0_before_hz']:.0f} -> {f['f0_last_hz']:.0f}, H1-H2 {f['h1_h2_before_db']} -> {f['h1_h2_last_db']}")
    (OUT / "step8_engine_audit_onset.json").write_text(json.dumps(dict(
        note="Mouth 35's iː 14 (its tube and folds) from rest: the push rising and falling over the times given; read "
             "by Step 1's pipeline with his background; Step 6.3's rules. His (Step 6.3, after the t's): first frame "
             "-17.2 to -17.6 dB, 4.4 dB/cycle, within 3 dB in 7.9-11.2 ms, pitch 4-16 % sharp; last frame -24 to -27 "
             "dB, 1.3 dB/cycle, H1-H2 rising 2-9 dB", runs=res, seconds=round(time.time() - t0)), indent=1,
        default=float))
    return res


if __name__ == "__main__":
    if sys.argv[1] == "onset":
        onset()
    if sys.argv[1] == "sized":
        sized(sys.argv[2], float(sys.argv[3]))
    if sys.argv[1] == "branches2":
        branches2(sys.argv[2], *sys.argv[3:4])
    if sys.argv[1] == "branches":
        branches(sys.argv[2])
    if sys.argv[1] == "gap":
        gap()
    if sys.argv[1] == "refine":
        refine(tuple(sys.argv[2].split(",")))
    if sys.argv[1] == "onset2":
        onset2()
    if sys.argv[1] == "onset2b":
        onset2(tau=0.025, sets=((1.3, 1.6), (1.6, 1.8), (2.0, 2.0)), tag="b")
    if sys.argv[1] == "reach":
        reach(tuple(sys.argv[2].split(",")), workers=int(sys.argv[3]) if len(sys.argv) > 3 else 4)
    if sys.argv[1] == "hiss":
        hiss()
    if sys.argv[1] == "ceiling":
        ceiling(sys.argv[2])
    if sys.argv[1] == "forecast":
        forecast(tuple(sys.argv[2].split(",")) if len(sys.argv) > 2 and sys.argv[2] != "all" else STS,
                 *sys.argv[3:5])
