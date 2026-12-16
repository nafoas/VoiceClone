"""WORKPLAN Step 7.5, pulse versus tube, with real folds: does the proof's LF pulse family stand in for his folds?

Step 7's fakes and fits all used Fant's LF pulse (the plan's 5.1). Real folds make their own pulse, reshaped by the
tube they push against (Step 4.2). Here the fake's pulse comes from the ledger's folds:
- the known mouth (step7_identify's truth: the stopped model, size x1), every sound with its windpipe and airway
  tree;
- r5 (cover08, Step 3c's settings: 4000 dyn/cm2, zeta 0.06, rest gap +0.016 cm), coupled to that sound's whole
  anatomy by the full pass (hybrid.py), its stiffness tuned per stretch so it sings at his median pitch there;
- the folds' flow, measured harmonic by harmonic over its steady part, is that stretch's pulse;
- the fake = the pulse's harmonics through the same mouth (the calculator), at his own frames, pitches and
  harmonics, a level matched to his, plus noise from his error bars.

Then it is read with Step 7's model, whose pulse is LF (one Rd and level per stretch):
- the true mouth with each stretch's best LF pulse: how far off, in error bars?
- the whole mouth fitted from the truth: does the size move, do the widths?
If the LF family cannot make the folds' pulse within the error bars, a game that judges mouths with LF pulses would
throw out the true mouth, or move it. This bears on the fast pass (Da Boss's call), not decided here.

    python scripts/onemouth/step7_folds_fake.py pulses   -> analysis/onemouth/step7_folds_pulses.json
    python scripts/onemouth/step7_folds_fake.py frames   -> analysis/onemouth/step7_folds_pulses_frames.json
                                                            (every frame's own pulse, at its own pitch)
    python scripts/onemouth/step7_folds_fake.py read [frames] -> analysis/onemouth/step7_folds_fake.json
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
GRAIN = None                     # the engine's 40 sections, as the many-starts test: the fake and the fit share it
FOLDS = dict(case="cover08", ps=4000.0, zeta=0.06, stiff=0.25, dx0=0.016)     # Step 3c's r5 settings
KMAX = 60


def _j(o):
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))


def flow_harmonics(U, fs, f0, tail=0.12, kmax=KMAX):
    """|U_k| of the steady part's harmonics 1..kmax by least squares at exact multiples of f0 (f0 refined first)."""
    y = np.asarray(U[-int(tail * fs):], float)
    y = y - y.mean()
    t = np.arange(len(y)) / fs
    w = np.hanning(len(y))

    def fit(f):
        K = int(min(kmax, (fs / 2 - 1) // f))
        k = np.arange(1, K + 1)
        A = np.concatenate([np.cos(2 * np.pi * np.outer(t, k * f)), np.sin(2 * np.pi * np.outer(t, k * f))], 1)
        c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
        e = np.sum(((A @ c) - y) ** 2 * w)
        return e, np.hypot(c[:K], c[K:])
    best = None
    for f in f0 * (1 + np.linspace(-0.004, 0.004, 41)):
        e, _ = fit(f)
        if best is None or e < best[0]:
            best = (e, f)
    e, a = fit(best[1])
    return best[1], a, float(1 - e / np.sum(y ** 2 * w))


def pulses():
    """Each stretch's folds pulse: r5 on that sound's whole anatomy (windpipe and tree), stiffness tuned to his
    median pitch there."""
    from prince_voice.onemouth import identify as I
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    import step7_identify as S7
    import step3a_r5 as R5
    t00 = time.time()
    model, th = S7.setup(grain=GRAIN)
    M = R5.load(FOLDS["case"])
    z = np.load(OUT / "step1_clip.npz")
    kern = {}
    out = dict(folds=FOLDS, grain=GRAIN, stretches={})
    for st, d in model.data.items():
        sh = d["shape"]
        target = float(np.median([fr["f0"] for fr in d["frames"]]))
        if sh not in kern:
            fr, fn = model.T[sh]
            T = I.build_tract(model.SC, fr, fn, np.array([100.0]), th, sh, GRAIN, "exact", sub="tree")
            t0 = time.time()
            kern[sh] = H.kernels(T, n=1 << 15)
            print(sh, "kernels", round(time.time() - t0, 1), "s", flush=True)
        s = FOLDS["stiff"] * (target / 297.0) ** 2
        ps = FOLDS["ps"]
        tries = []
        res = None
        for it in range(12):       # silent folds: more push (a higher pitch needs more); else the stiffness to pitch
            r = H.simulate3d(M, ps, kern[sh], dur=0.35, zeta=FOLDS["zeta"], stiff_scale=s, dx0=FOLDS["dx0"])
            m = F.measures(r)
            if not m.get("osc"):
                tries.append(dict(stiff=s, ps=ps, osc=False))
                if ps < 4 * FOLDS["ps"]:
                    ps *= 1.3
                    continue
                break
            tries.append(dict(stiff=s, ps=ps, f0=m["f0"]))
            if res is None or abs(m["f0"] / target - 1) < abs(res[1]["f0"] / target - 1):
                res = (r, m, s, ps)
            if abs(m["f0"] / target - 1) < 0.005:
                break
            s *= (target / m["f0"]) ** 2
        if res is None:
            out["stretches"][st] = dict(shape=sh, target_f0=target, osc=False, tries=tries)
            print(st, "no oscillation", tries, flush=True)
            continue
        r, m, s_used, ps_used = res
        f0, a, expl = flow_harmonics(r["U"], r["fs"], m["f0"])
        db = 20 * np.log10(np.maximum(a, 1e-30) / a[0])
        # the same flow's best LF fit (harmonics 1..20 below 5 kHz, equal weights): how far the folds' pulse is from LF
        kk = np.arange(1, min(len(a), int(5000 // f0)) + 1)
        best = None
        for Rd in np.arange(0.3, 2.701, 0.01):
            u = 20 * np.log10(I.lf_flow_harmonics(Rd, len(kk)))
            u = u - u[0]
            dd = db[:len(kk)] - u
            g = float(np.mean(dd)); e = float(np.sqrt(np.mean((dd - g) ** 2)))
            if best is None or e < best[0]:
                best = (e, float(Rd), (dd - g).tolist())
        out["stretches"][st] = dict(shape=sh, target_f0=target, f0=float(f0), stiff=float(s_used), ps=float(ps_used),
                                    tries=tries, explained=expl, harmonics_db=[float(x) for x in db],
                                    measures={k: float(v) for k, v in m.items()
                                              if isinstance(v, (int, float, np.floating)) and not isinstance(v, bool)},
                                    lf_nearest=dict(Rd=best[1], rms_db=best[0],
                                                    gap_db=[round(x, 2) for x in best[2]]))
        print(st, sh, "target", round(target, 1), "f0", round(f0, 1), "stiff", round(s_used, 4), "ps", round(ps_used),
              "H1-H2", round(-db[1], 2), "nearest LF Rd", best[1], "rms", round(best[0], 2), "dB", flush=True)
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_folds_pulses.json").write_text(json.dumps(out, indent=1, default=_j, ensure_ascii=False))


def _frames_job(st):
    """One stretch, every frame the fit sees: the folds tuned to that frame's own pitch (from the stretch's tuning),
    on that sound's whole anatomy; the flow's harmonics."""
    from prince_voice.onemouth import identify as I
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    import step7_identify as S7
    import step3a_r5 as R5
    P = json.loads((OUT / "step7_folds_pulses.json").read_text())["stretches"][st]
    model, th = S7.setup(grain=GRAIN)
    d = model.data[st]; sh = d["shape"]
    fr, fn = model.T[sh]
    kern = H.kernels(I.build_tract(model.SC, fr, fn, np.array([100.0]), th, sh, GRAIN, "exact", sub="tree"), n=1 << 15)
    M = R5.load(FOLDS["case"])
    rows = []
    for i, frm in enumerate(d["frames"]):
        target = frm["f0"]
        s = P["stiff"] * (target / P["f0"]) ** 2; ps = P["ps"]
        best = None; runs = 0
        for it in range(8):
            r = H.simulate3d(M, ps, kern, dur=0.35, zeta=FOLDS["zeta"], stiff_scale=s, dx0=FOLDS["dx0"])
            runs += 1
            m = F.measures(r)
            if not m.get("osc"):
                if ps < 4 * FOLDS["ps"]:
                    ps *= 1.15
                    continue
                break
            if best is None or abs(m["f0"] / target - 1) < abs(best[1]["f0"] / target - 1):
                best = (r, m, s, ps)
            if abs(m["f0"] / target - 1) < 0.005:
                break
            s *= (target / m["f0"]) ** 2
        if best is None:
            rows.append(dict(i=i, target=target, osc=False, runs=runs))
            continue
        r, m, s_used, ps_used = best
        f0, a, expl = flow_harmonics(r["U"], r["fs"], m["f0"])
        db = np.full(KMAX, np.nan); db[:len(a)] = 20 * np.log10(np.maximum(a, 1e-30) / a[0])
        rows.append(dict(i=i, target=target, f0=float(f0), stiff=float(s_used), ps=float(ps_used), runs=runs,
                         explained=float(expl), harmonics_db=[float(x) for x in db]))
    return st, rows


def pulses_frames(workers=4):
    import multiprocessing as mp
    import step7_identify as S7
    t0 = time.time()
    model, _ = S7.setup(grain=GRAIN)
    sts = sorted(model.data, key=lambda s: -len(model.data[s]["frames"]))
    out = dict(folds=FOLDS, grain=GRAIN, stretches={})
    with mp.get_context("spawn").Pool(workers) as pool:
        for st, rows in pool.imap_unordered(_frames_job, sts):
            out["stretches"][st] = rows
            ok = [r for r in rows if "f0" in r]
            print(st, len(rows), "frames,", len(ok), "oscillating; pitch off (median %)",
                  round(float(np.median([100 * abs(r["f0"] / r["target"] - 1) for r in ok])), 2) if ok else None,
                  round(time.time() - t0), "s", flush=True)
    out["seconds"] = round(time.time() - t0)
    (OUT / "step7_folds_pulses_frames.json").write_text(json.dumps(out, default=_j))


class FoldsModel:
    """Step 7's model with each stretch's pulse fixed to the folds' harmonics (the fake's truth)."""

    def __init__(self, model, pulses_db, per_frame=None):
        self.m, self.U, self.Uf = model, pulses_db, per_frame     # per_frame: stretch -> one array per frame

    def predict(self, th):
        from prince_voice.onemouth import identify as I
        m = self.m
        by_shape = {}
        for st, d in m.data.items():
            by_shape.setdefault(d["shape"], []).append(st)
        out = {}
        for shape, sts in by_shape.items():
            fs, Hdb = m.H_shape(th, shape, sts)
            for st in sts:
                rows = []
                for i, fr in enumerate(m.data[st]["frames"]):
                    fk = fr["k"] * fr["f0"]
                    U = self.Uf[st][i] if self.Uf is not None else self.U[st]
                    rows.append(U[fr["k"] - 1] + np.interp(fk, fs, Hdb)
                                + I.mic_db(fk, th.shared["mic_tilt"]) + th.stretches[st]["gain"])
                out[st] = np.concatenate(rows) if rows else np.array([])
        return out


def read(seed_noise=0, max_nfev=200, per_frame=False):
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    import step7_multistart as MS
    t0 = time.time()
    P = json.loads((OUT / "step7_folds_pulses.json").read_text())
    model, th = S7.setup(grain=GRAIN)
    order = list(model.data)
    missing = [st for st in order if not P["stretches"].get(st, {}).get("harmonics_db")]
    if missing:
        raise SystemExit(f"no folds pulse for {missing}")
    Udb = {st: np.array(P["stretches"][st]["harmonics_db"]) for st in order}
    Uf = None
    if per_frame:      # each frame's own folds pulse at its own pitch; a frame whose folds fell silent is left out
        PF = json.loads((OUT / "step7_folds_pulses_frames.json").read_text())["stretches"]
        Uf = {}
        for st in order:
            rows = {r["i"]: r for r in PF[st]}
            keep = [i for i in range(len(model.data[st]["frames"])) if "harmonics_db" in rows.get(i, {})]
            model.data[st]["frames"] = [model.data[st]["frames"][i] for i in keep]
            Uf[st] = [np.array(rows[i]["harmonics_db"]) for i in keep]
        model.freqs = {st: (np.unique(np.concatenate([fr["k"] * fr["f0"] for fr in d["frames"]])) if d["frames"]
                            else np.array([])) for st, d in model.data.items()}
        model._Hcache = {}
    # the truth: the template mouth with the folds' pulses, each stretch's level matched to his clip
    FM = FoldsModel(model, Udb, Uf)
    for st in order:
        th.stretches[st] = dict(Rd=1.0, gain=0.0)
    obs = model.observed()
    P0 = FM.predict(th)
    for st in order:
        yy, ss = obs[st]; w = 1 / ss ** 2
        th.stretches[st]["gain"] = float(np.sum(w * (yy - P0[st])) / np.sum(w))
    truthP = FM.predict(th)
    rng = np.random.default_rng(seed_noise)
    for st in order:
        i = 0
        for fr in model.data[st]["frames"]:
            n = len(fr["level"])
            fr["level"] = truthP[st][i:i + n] + rng.normal(0, fr["sig"])
            i += n
    obs = model.observed()
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    offs = np.cumsum([0] + [len(obs[s][0]) for s in order])
    fk = np.concatenate([np.concatenate([fr["k"] * fr["f0"] for fr in model.data[s]["frames"]]) for s in order])
    kk = np.concatenate([np.concatenate([fr["k"] for fr in model.data[s]["frames"]]) for s in order])

    def report(r):
        return dict(chi2=float(r @ r), chi2_per_value=float(r @ r / len(r)),
                    beyond_3_bars_pct=float(100 * np.mean(np.abs(r) > 3)),
                    by_stretch={s: dict(shape=model.data[s]["shape"], values=int(offs[i + 1] - offs[i]),
                                        chi2_per_value=float(np.mean(r[offs[i]:offs[i + 1]] ** 2)),
                                        beyond_3_pct=float(100 * np.mean(np.abs(r[offs[i]:offs[i + 1]]) > 3)))
                                for i, s in enumerate(order)},
                    by_band={f"{a}-{b}": dict(values=int(np.sum((fk >= a) & (fk < b))),
                                              chi2_per_value=float(np.mean(r[(fk >= a) & (fk < b)] ** 2)),
                                              mean_resid_bars=float(np.mean(r[(fk >= a) & (fk < b)])))
                             for a, b in ((0, 1000), (1000, 2000), (2000, 4000), (4000, 8001))},
                    by_harmonic={str(k): dict(values=int(np.sum(kk == k)), mean_resid_bars=float(np.mean(r[kk == k])))
                                 for k in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20) if np.any(kk == k)})
    out = dict(folds=P["folds"], grain=GRAIN, values=int(len(y)), per_frame=per_frame)
    rt = (np.concatenate([FM.predict(th)[s] for s in order]) - y) / sig
    out["truth_with_folds_pulse"] = dict(chi2=float(rt @ rt), chi2_per_value=float(rt @ rt / len(rt)))
    # the true mouth, each stretch's best LF pulse and level
    th_lf = th.copy()
    fits = S7.fit_pulses(model, th_lf)
    r1 = (np.concatenate([model.predict(th_lf)[s] for s in order]) - y) / sig
    out["true_mouth_best_LF"] = report(r1)
    out["true_mouth_best_LF"]["Rd"] = {s: fits[s]["Rd"] for s in order}
    print("true mouth, best LF:", round(r1 @ r1 / len(r1), 2), "per value,",
          round(100 * np.mean(np.abs(r1) > 3), 1), "% beyond 3 bars", flush=True)
    # the whole mouth fitted from the truth, LF pulses
    names = I.param_names(th_lf)
    lo, hi = MS._vec_bounds(I, th_lf, names)
    thf, sol, c0 = MS.fit_from(I, model, th_lf, y, sig, th_lf, names, lo, hi, max_nfev=max_nfev)
    J, *_ = I.jacobian(model, th_lf, names)
    cr = dict(zip(names, I.fisher_summary(J, names)["cr"]))
    dx = {n: thf.get(n) - th_lf.get(n) for n in names}
    zc = np.array([dx[n] / cr[n] for n in names if n.startswith("c:")])
    r2 = sol.fun
    out["fitted_LF"] = report(r2)
    out["fitted_LF"].update(nfev=int(sol.nfev), status=int(sol.status),
                            size_pct=float(100 * (np.exp(thf.shared["scale"]) - 1)), size_cr_pct=float(100 * cr["g:scale"]),
                            shared={k: dict(shift=float(dx["g:" + k]), cr=float(cr["g:" + k]),
                                            z=float(dx["g:" + k] / cr["g:" + k])) for k in I.SHARED},
                            width_unknowns_beyond_3_bars=int(np.sum(np.abs(zc) > 3)), width_unknowns=int(len(zc)),
                            width_shift_db={sh: [round(8.686 * dx[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)]
                                            for sh in th.shapes},
                            width_cr_db={sh: [round(8.686 * cr[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)]
                                         for sh in th.shapes},
                            velum_shift={sh: float(dx[f"v:{sh}"]) for sh in th.shapes},
                            Rd={s: float(thf.stretches[s]["Rd"]) for s in order})
    out["seconds"] = round(time.time() - t0)
    path = OUT / "step7_folds_fake.json"
    allr = json.loads(path.read_text()) if path.exists() else {}
    if "values" in allr:                       # the first run's file: one pulse per stretch
        allr = {"per_stretch": allr}
    allr["per_frame" if per_frame else "per_stretch"] = out
    path.write_text(json.dumps(allr, indent=1, default=_j, ensure_ascii=False))
    f = out["fitted_LF"]
    print("fitted (LF):", round(f["chi2_per_value"], 2), "per value,", round(f["beyond_3_bars_pct"], 1),
          "% beyond 3 bars; size", round(f["size_pct"], 2), "% (bar", round(f["size_cr_pct"], 2), "%); widths beyond 3 bars",
          f["width_unknowns_beyond_3_bars"], "/", f["width_unknowns"], flush=True)
    print({k: round(v["z"], 1) for k, v in f["shared"].items()})


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(per_frame=len(sys.argv) > 2 and sys.argv[2] == "frames")
    else:
        {"pulses": pulses, "frames": pulses_frames}[sys.argv[1]]()
