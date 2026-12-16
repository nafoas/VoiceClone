"""Could the full pass itself be made faster? (Da Boss's call on the game's size, option (c).)

The full pass (hybrid.py: the r5 folds, 40 modes, on the calculator's exact tube through reflection kernels) steps at
176.4 kHz. Its folds' modes lie at 140-610 Hz at his stiffness, and the game reads harmonics only up to 8 kHz. So
two numerical savings are open, each a choice of numerics (not of physics) whose error can be measured:
  - a lower step rate: 88.2 kHz (the kernels' cut at 20-30 kHz kept), 44.1 kHz (the cut moved to 12-18 kHz);
  - fewer of the folds' modes (the lowest 20 or 10 of the 40).
Each is run on one frame of six sounds, the folds' stiffness retuned to the frame's pitch (as the game does), and
its flow's harmonics (dB re the first) compared with the full pass's in his error bars. Its time per 0.2 s of steady
singing (a warm-started frame) is measured on a quiet machine (`timing`).

Outputs: analysis/onemouth/step7_fast_full.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np
from numba import njit

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.folds import solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SOUNDS = ["6_ũ", "8_iː", "5_m", "1_ã", "0_n", "2_n"]
VARIANTS = {            # name: (step rate, kernels' cut (Hz), modes kept)
    "full pass": (176400.0, (20000.0, 30000.0), 40),
    "88.2 kHz": (88200.0, (20000.0, 30000.0), 40),
    "cut 12-18 kHz": (176400.0, (12000.0, 18000.0), 40),
    "44.1 kHz (cut 12-18)": (44100.0, (12000.0, 18000.0), 40),
    "20 modes": (176400.0, (20000.0, 30000.0), 20),
    "10 modes": (176400.0, (20000.0, 30000.0), 10),
    "44.1 kHz, 20 modes": (44100.0, (12000.0, 18000.0), 20),
    "full pass, read 0.3 s later": (176400.0, (20000.0, 30000.0), 40, 1.1),   # the full pass's own repeatability
}
TOL = 2e-4
_W = {}


@njit(cache=True)
def _run(nsamp, dt, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow, q, qd, out_U):
    """step7_warm_start._run3d_state line for line, the step dt an argument."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    om = np.sqrt(w2)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for j in range(ns):
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
            for k in range(1, K_):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
        for j in range(ns):
            strip_pressures(G[j], Zz[j], W[j], Us[j], psub, psup, k_l, k_ex, t_visc, laws[j], prow)
            for k in range(K_):
                pk = prow[k]
                if G[j, k] < 0.0:
                    pk += kc * (-0.5 * G[j, k])
                pr[j, k] = pk
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K_):
                    fi += Fgrid[i, j, k] * pr[j, k]
            a = fi - 2.0 * zeta * om[i] * qd[i] - w2[i] * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
    return 0


def kernels_at(tract, fs, cut):
    """hybrid.kernels at step rate fs with the cut moved (the same 0.186 s of kernel)."""
    from prince_voice.onemouth import hybrid as H
    orig = H._window
    H._window = lambda f: orig(f, cut[0], cut[1])
    try:
        n = int(2 ** round(np.log2(fs * (1 << 15) / 176400.0)))
        k = H.kernels(tract, n=n, fs=fs)
    finally:
        H._window = orig
    return {x: k[x] for x in ("ru", "rd", "tl", "Ze", "Zs")}


def run(M, ps, kern, stiff, dur, fs, nmodes, zeta, dx0, state=None, rise=0.02):
    from prince_voice.onemouth import folds as F
    n = int(dur * fs)
    t = np.arange(n) / fs
    sel = np.argsort(M["freqs"])[:nmodes]
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"][sel]) ** 2
    q = np.zeros(nmodes) if state is None else state[0].copy()
    qd = np.zeros(nmodes) if state is None else state[1].copy()
    if state is None:
        inc = np.convolve(ps * np.clip(t / rise, 0, 1), kern["tl"])[:n]
    else:
        inc = np.full(n, float(np.sum(kern["tl"])) * ps)
    U = np.zeros(n)
    _run(n, 1.0 / fs, w2, zeta, np.ascontiguousarray(M["PhiX"][:, :, sel]), np.ascontiguousarray(M["PhiZ"][:, :, sel]),
         np.ascontiguousarray(M["Fgrid"][sel]), np.ascontiguousarray(M["ftop"][sel]), M["gx"] + dx0, M["gz"], M["w"],
         M["g"]["kc"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U)
    return U, (q, qd)


def _init():
    import step7_folds_fisher as FF
    FF._init()
    _W.update(FF=FF)


def _tract(shape):
    FF = _W["FF"]; W = FF._W
    model, th, I = W["model"], W["th"], W["I"]
    fr, fn = model.T[shape]
    return I.build_tract(model.SC, fr, fn, np.array([100.0]), th, shape, FF.GRAIN, "exact", sub="tree")


def _frame(shape):
    FF = _W["FF"]
    frames = FF._frames_of(shape=shape)
    return frames[len(frames) // 2]


def job(task):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    if not _W:
        _init()
    from prince_voice.onemouth import folds as F
    shape, vname = task
    FF = _W["FF"]; W = FF._W
    fs, cut, nm = VARIANTS[vname][:3]
    dur = VARIANTS[vname][3] if len(VARIANTS[vname]) > 3 else 0.8
    st, i, row, frm = _frame(shape)
    target = float(frm["f0"]); K = int(frm["k"].max())
    kern = kernels_at(_tract(shape), fs, cut)
    fold = W["PF"]["folds"]
    stiff = row["stiff"]; ps = row["ps"]
    t0 = time.time(); runs = 0; f0 = None
    for it in range(8):
        U, stt = run(W["M"], ps, kern, stiff, dur, fs, nm, fold["zeta"], fold["dx0"]); runs += 1
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=0.3)
        if not m.get("osc"):
            return dict(shape=shape, variant=vname, ok=False, runs=runs)
        f0 = FF.precise_f0(U, fs, m["f0"], tail=0.3)
        if abs(f0 / target - 1) < TOL:
            break
        stiff *= (target / f0) ** 2
    a = FF._amps(U, fs, f0, K, tail=0.3)
    L = 20 * np.log10(np.maximum(a, 1e-30) / a[0])
    return dict(shape=shape, variant=vname, ok=True, f0=f0, target=target, stiff=stiff, stiff0=row["stiff"], runs=runs,
                seconds=round(time.time() - t0, 1), k=[int(x) for x in frm["k"]], sig=[float(x) for x in frm["sig"]],
                L=[float(x) for x in L], jitter_pct=float(m.get("jitter_pct", np.nan)))


WIDE_VARIANTS = {
    "full pass": (176400.0, (20000.0, 30000.0), 40),
    "88.2 kHz": (88200.0, (20000.0, 30000.0), 40),
    "88.2 kHz, cut 12-18": (88200.0, (12000.0, 18000.0), 40),
    "44.1 kHz (cut 12-18)": (44100.0, (12000.0, 18000.0), 40),
    "44.1 kHz, cut 15-21": (44100.0, (15000.0, 21000.0), 40),
}


def job_wide(task):
    """One frame (stretch st, frame i) under one variant; as job()."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    if not _W:
        _init()
    from prince_voice.onemouth import folds as F
    shape, st_want, i_want, vname = task
    FF = _W["FF"]; W = FF._W
    fs, cut, nm = WIDE_VARIANTS[vname]
    st, i, row, frm = next(f for f in FF._frames_of(shape=shape) if f[0] == st_want and f[1] == i_want)
    target = float(frm["f0"]); K = int(frm["k"].max())
    kern = kernels_at(_tract(shape), fs, cut)
    fold = W["PF"]["folds"]
    stiff = row["stiff"]; ps = row["ps"]; runs = 0
    for it in range(8):
        U, stt = run(W["M"], ps, kern, stiff, 0.8, fs, nm, fold["zeta"], fold["dx0"]); runs += 1
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=0.3)
        if not m.get("osc"):
            return dict(shape=shape, st=st, i=i, variant=vname, ok=False, runs=runs)
        f0 = FF.precise_f0(U, fs, m["f0"], tail=0.3)
        if abs(f0 / target - 1) < TOL:
            break
        stiff *= (target / f0) ** 2
    a = FF._amps(U, fs, f0, K, tail=0.3)
    # the full pass's own spread: the same run read over the 0.3 s before
    n3 = int(0.3 * fs)
    a2 = FF._amps(U[:-n3], fs, f0, K, tail=0.3)
    return dict(shape=shape, st=st, i=i, variant=vname, ok=True, f0=f0, stiff=stiff, runs=runs,
                k=[int(x) for x in frm["k"]], sig=[float(x) for x in frm["sig"]],
                L=[float(x) for x in 20 * np.log10(np.maximum(a, 1e-30) / a[0])],
                L_before=[float(x) for x in 20 * np.log10(np.maximum(a2, 1e-30) / a2[0])])


def wide(workers=1):
    """More frames: the first, middle and last frame of every steady stretch (the er, r and a are irregular here)."""
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    _init()
    FF = _W["FF"]
    tasks = []
    for shape in ["6_ũ", "8_iː", "5_m", "0_n", "2_n", "7_n"]:
        fr = FF._frames_of(shape=shape)
        by = {}
        for f in fr:
            by.setdefault(f[0], []).append(f[1])
        for st, ii in by.items():
            for i in sorted({ii[0], ii[len(ii) // 2], ii[-1]}):
                tasks += [(shape, st, i, v) for v in WIDE_VARIANTS]
    t0 = time.time(); rows = []
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(job_wide, tasks):
            rows.append(r)
            if len(rows) % 10 == 0:
                print(f"{time.time() - t0:.0f} s  {len(rows)}/{len(tasks)}", flush=True)
                (ROOT / "out/onemouth/step7_fast_full_wide_rows.json").write_text(json.dumps(rows))
    (ROOT / "out/onemouth/step7_fast_full_wide_rows.json").write_text(json.dumps(rows))
    summ = {}
    for v in WIDE_VARIANTS:
        per = []
        for ref in [r for r in rows if r["variant"] == "full pass" and r["ok"]]:
            k = np.array(ref["k"]); sig = np.array(ref["sig"]); Lr = np.array(ref["L"])[k - 1]
            r = next((q for q in rows if q["variant"] == v and q["st"] == ref["st"] and q["i"] == ref["i"]), None)
            if r is None or not np.any(k > 1):          # a frame with only its first harmonic above the floor
                continue
            if not r["ok"]:
                per.append(dict(shape=ref["shape"], st=ref["st"], i=ref["i"], ok=False)); continue
            d = ((np.array(r["L"])[k - 1] - Lr) / sig)[k > 1]
            if v == "full pass":       # its own spread: read over the 0.3 s before
                d = ((np.array(r["L_before"])[k - 1] - Lr) / sig)[k > 1]
            per.append(dict(shape=ref["shape"], st=ref["st"], i=ref["i"], ok=True, rms=float(np.sqrt(np.mean(d ** 2))),
                            worst=float(np.abs(d).max())))
        ok = [q for q in per if q["ok"]]
        summ[v] = dict(frames=len(per), silent=len(per) - len(ok),
                       rms_median=float(np.median([q["rms"] for q in ok])) if ok else None,
                       rms_max=float(max(q["rms"] for q in ok)) if ok else None,
                       worst_max=float(max(q["worst"] for q in ok)) if ok else None,
                       frames_worst_over_1=int(sum(q["worst"] > 1 for q in ok)), per_frame=per)
        print(v, {k: summ[v][k] for k in ("frames", "silent", "rms_median", "rms_max", "worst_max", "frames_worst_over_1")})
    old = json.loads((OUT / "step7_fast_full.json").read_text())
    old["wide"] = dict(variants={k: dict(fs=x[0], cut=x[1], modes=x[2]) for k, x in WIDE_VARIANTS.items()},
                       summary=summ, rows=rows, seconds=round(time.time() - t0),
                       note="'full pass' row: its own spread, the same run read over the 0.3 s before the last 0.3 s")
    (OUT / "step7_fast_full.json").write_text(json.dumps(old, indent=1, ensure_ascii=False))


def main(workers=1):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    t0 = time.time()
    only = os.environ.get("FF_ONLY")
    prev = json.loads((OUT / "step7_fast_full.json").read_text()).get("rows", []) if (only and (OUT / "step7_fast_full.json").exists()) else []
    tasks = [(s, v) for s in SOUNDS for v in VARIANTS if (not only or v == only)]
    rows = [r for r in prev if r["variant"] != only]
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(job, tasks):
            rows.append(r)
            print(f"{time.time() - t0:.0f} s  {r['shape']} {r['variant']}: ok {r['ok']} runs {r['runs']}", flush=True)
    summary = {}
    for s in SOUNDS:
        ref = next((r for r in rows if r["shape"] == s and r["variant"] == "full pass" and r["ok"]), None)
        if ref is None:
            continue
        k = np.array(ref["k"]); sig = np.array(ref["sig"]); Lr = np.array(ref["L"])[k - 1]
        for r in rows:
            if r["shape"] != s or r["variant"] == "full pass":
                continue
            if not r["ok"]:
                summary.setdefault(r["variant"], {})[s] = dict(ok=False); continue
            d = (np.array(r["L"])[k - 1] - Lr) / sig
            d = d[k > 1]
            summary.setdefault(r["variant"], {})[s] = dict(ok=True, rms_bars=float(np.sqrt(np.mean(d ** 2))),
                                                           worst_bars=float(np.abs(d).max()),
                                                           stiff_change_pct=float(100 * (r["stiff"] / ref["stiff"] - 1)))
    old = json.loads((OUT / "step7_fast_full.json").read_text()) if (OUT / "step7_fast_full.json").exists() else {}
    old.update(variants={k: dict(fs=v[0], cut=v[1], modes=v[2], dur=(v[3] if len(v) > 3 else 0.8)) for k, v in VARIANTS.items()}, rows=rows,
               summary=summary, seconds=round(time.time() - t0))
    (OUT / "step7_fast_full.json").write_text(json.dumps(old, indent=1, ensure_ascii=False))
    for v, d in summary.items():
        print(v, {s: (round(x["rms_bars"], 2), round(x["worst_bars"], 2)) if x["ok"] else "silent" for s, x in d.items()})


def timing(reps=3):
    """Seconds per 0.2 s of steady singing (a warm-started frame), per variant, on the ũ; run on a quiet machine."""
    _init()
    FF = _W["FF"]; W = FF._W
    st, i, row, frm = _frame("6_ũ")
    fold = W["PF"]["folds"]
    out = {}
    for vname, v in VARIANTS.items():
        fs, cut, nm = v[:3]
        if len(v) > 3:
            continue
        kern = kernels_at(_tract("6_ũ"), fs, cut)
        U, state = run(W["M"], row["ps"], kern, row["stiff"], 0.3, fs, nm, fold["zeta"], fold["dx0"])
        ts = []
        for _ in range(reps):
            t = time.time()
            run(W["M"], row["ps"], kern, row["stiff"], 0.2, fs, nm, fold["zeta"], fold["dx0"], state=state)
            ts.append(time.time() - t)
        out[vname] = dict(seconds_per_frame=float(np.min(ts)), kernel_taps=[len(kern["ru"]), len(kern["rd"])])
        print(vname, out[vname], flush=True)
    old = json.loads((OUT / "step7_fast_full.json").read_text()) if (OUT / "step7_fast_full.json").exists() else {}
    old["timing"] = out
    (OUT / "step7_fast_full.json").write_text(json.dumps(old, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "timing":
        timing()
    elif len(sys.argv) > 1 and sys.argv[1] == "wide":
        wide(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
