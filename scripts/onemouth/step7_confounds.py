"""WORKPLAN Step 7.5: the confounds, tested on purpose.

A fake recording is made from the known mouth (the stopped model with each stretch's LF pulse fitted to his clip,
as in step7_identify / step7_multistart), with ONE thing changed that the fitted mouth does not contain, or contains
as an unknown:
  - the pulse off Fant's Rd line (LF with one timing ratio moved): pulse versus tube;
  - a room 20 or 15 dB below the direct sound (Step 6's bound; T60 0.3 s), its response at each harmonic: room
    versus tube;
  - a microphone that is not a smooth tilt (a 3 dB bump at 3 kHz; Step 6's 80 Hz low cut): microphone versus mouth;
  - walls 2x heavier, sinuses 2x bigger, nose 1.5x wider (inside the family: recovered, or taken by the size?);
  - the tube 10 % longer or shorter with the same widths (outside the family: taken by the size?).
The same noise draw as the unchanged fake. The mouth is then fitted from the true mouth (the bias question: where
does the change go?). The fit's misfit says whether the clip would show the change; the shifts, in each unknown's
Cramér-Rao error bars, say what it would be mistaken for.

Outputs: analysis/onemouth/step7_confounds.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
GRAIN = None
SR = 48000

CONFOUNDS = [
    ("none", {}),
    ("pulse: Ra x2 (a softer closure, off Fant's line)", dict(pulse=(0, 2.0))),
    ("pulse: Ra x0.5 (a sharper closure)", dict(pulse=(0, 0.5))),
    ("pulse: Rk x1.3 (a more symmetric pulse)", dict(pulse=(1, 1.3))),
    ("pulse: Rg x0.85 (a slower opening)", dict(pulse=(2, 0.85))),
    ("room 20 dB below the direct sound (T60 0.3 s)", dict(room=(20.0, 0.3))),
    ("room 15 dB below the direct sound (T60 0.3 s)", dict(room=(15.0, 0.3))),
    ("microphone: a 3 dB bump at 3 kHz, one octave wide", dict(bump=(3000.0, 3.0, 1.0))),
    ("microphone: Step 6's low cut (80 Hz, 2nd order)", dict(lowcut=80.0)),
    ("walls 2x heavier (inside the family)", dict(theta={"g:wall_m": float(np.log(2.0))})),
    ("sinuses 2x bigger (inside the family)", dict(theta={"g:sinus_V": float(np.log(2.0))})),
    ("nose 1.5x wider (inside the family)", dict(theta={"g:nose_A": float(np.log(1.5))})),
    ("tube 10 % longer, same widths (outside the family)", dict(len_x=1.10)),
    ("tube 10 % shorter, same widths (outside the family)", dict(len_x=0.90)),
]


def room_ir(sr, drr_db, t60, seed=7, pre_ms=1.0):
    """As step6_measure.room_ir: a direct sound plus a diffuse tail drr_db below it."""
    rng = np.random.default_rng(seed)
    n = int(t60 * 1.2 * sr)
    t = np.arange(n) / sr
    tail = rng.normal(0, 1, n) * np.exp(-6.91 * t / t60)
    tail[: int(pre_ms * 1e-3 * sr)] = 0
    tail *= np.sqrt(10 ** (-drr_db / 10) / np.sum(tail ** 2))
    h = tail; h[0] = 1.0
    return h


def _setup():
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    model, th = S7.setup(grain=GRAIN)
    S7.fit_pulses(model, th)
    return I, model, th


def _frames_f(model):
    return {st: [fr["k"] * fr["f0"] for fr in d["frames"]] for st, d in model.data.items()}


def change_db(I, model, truth, spec):
    """The change's effect on every used harmonic (dB), stretch by stretch."""
    order = list(model.data)
    P0 = model.predict(truth)
    out = {st: np.zeros_like(P0[st]) for st in order}
    ff = _frames_f(model)
    if "pulse" in spec:
        which, x = spec["pulse"]
        for st in order:
            Rd = truth.stretches[st]["Rd"]
            tm = list(I.lf_rd(Rd)); tm[which] *= x
            i = 0
            for fr in model.data[st]["frames"]:
                k = fr["k"]; n = len(k)
                u0 = I.lf_flow_harmonics(Rd, int(k.max()))[k - 1]
                u1 = I.lf_flow_harmonics_t(tuple(tm), int(k.max()))[k - 1]
                out[st][i:i + n] = 20 * np.log10(u1 / u0)
                i += n
    if "room" in spec:
        drr, t60 = spec["room"]
        h = room_ir(SR, drr, t60, seed=107)
        tt = np.arange(len(h)) / SR
        for st in order:
            f = np.concatenate(ff[st]) if ff[st] else np.array([])
            for j0 in range(0, len(f), 256):
                fj = f[j0:j0 + 256]
                H = np.exp(-2j * np.pi * np.outer(fj, tt)) @ h
                out[st][j0:j0 + 256] += 20 * np.log10(np.abs(H))
    if "bump" in spec:
        f0, a, w = spec["bump"]
        for st in order:
            f = np.concatenate(ff[st]) if ff[st] else np.array([])
            out[st] += a * np.exp(-0.5 * (np.log2(f / f0) / (w / 2)) ** 2)
    if "lowcut" in spec:
        fc = spec["lowcut"]
        for st in order:
            f = np.concatenate(ff[st]) if ff[st] else np.array([])
            r = (f / fc) ** 4
            out[st] += 10 * np.log10(r / (1 + r))
    if "theta" in spec:
        t2 = truth.copy()
        for n, v in spec["theta"].items():
            t2.set(n, t2.get(n) + v)
        P1 = model.predict(t2)
        for st in order:
            out[st] += P1[st] - P0[st]
    if "len_x" in spec:
        orig = I.build_tract

        def longer(SC, fr, fn, f, th, shape, grain=4):
            fr2 = dict(fr); fr2["lengths"] = np.asarray(fr["lengths"], float) * spec["len_x"]
            return orig(SC, fr2, fn, f, th, shape, grain)
        model._Hcache.clear(); I.build_tract = longer
        try:
            P1 = model.predict(truth)
        finally:
            I.build_tract = orig; model._Hcache.clear()
        for st in order:
            out[st] += P1[st] - P0[st]
    return out


def _job(args):
    idx, cr = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    from scipy.optimize import least_squares
    t0 = time.time()
    label, spec = CONFOUNDS[idx]
    I, model, truth = _setup()
    order = list(model.data)
    names = I.param_names(truth)
    P0 = model.predict(truth)
    D = change_db(I, model, truth, spec)
    rng = np.random.default_rng(0)                 # the same noise draw for every change
    obs0 = model.observed()
    y = np.concatenate([P0[s] + D[s] for s in order])
    sig = np.concatenate([obs0[s][1] for s in order])
    y = y + rng.normal(0, sig)
    x0 = truth.vector(names)
    import step7_multistart as MS
    lo, hi = MS._vec_bounds(I, truth, names)
    x0 = np.clip(x0, lo + 1e-9, hi - 1e-9)

    def unpack(x):
        th = truth.copy()
        for n, v in zip(names, x):
            th.set(n, v)
        return th

    def resid(x):
        P = model.predict(unpack(x))
        return (np.concatenate([P[s] for s in order]) - y) / sig

    def jac(x):
        # the model's Jacobian over the observed values' order; I.jacobian divides by the stored error bars, which
        # are the same as sig here
        J, *_ = I.jacobian(model, unpack(x), names, one_sided=True)
        return J
    sol = least_squares(resid, x0, jac=jac, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=200,
                        ftol=1e-7, xtol=1e-9)
    r = sol.fun
    dx = sol.x - truth.vector(names)
    z = dx / np.maximum(np.array([cr[n] for n in names]), 1e-12)
    ix = {n: i for i, n in enumerate(names)}
    shapes = sorted({model.data[s]["shape"] for s in order})
    out = dict(index=idx, label=label, seconds=round(time.time() - t0), nfev=int(sol.nfev), values=int(len(y)),
               change_rms_db=float(np.sqrt(np.mean(np.concatenate([D[s] for s in order]) ** 2))),
               chi2_before_fit=float(np.sum(((np.concatenate([P0[s] for s in order]) - y) / sig) ** 2)),
               chi2_fit=float(r @ r), beyond_3_bars_pct=float(100 * np.mean(np.abs(r) > 3)),
               size_pct=float(100 * (np.exp(sol.x[ix["g:scale"]] - x0[ix["g:scale"]]) - 1)),
               shared_shift={n[2:]: float(dx[ix[n]]) for n in names if n.startswith("g:")},
               shared_z={n[2:]: float(z[ix[n]]) for n in names if n.startswith("g:")},
               width_shift_db={sh: [round(8.686 * float(dx[ix[f"c:{sh}:{i}"]]), 2) for i in range(I.K_REGIONS)]
                               for sh in shapes},
               width_z={sh: [round(float(z[ix[f"c:{sh}:{i}"]]), 2) for i in range(I.K_REGIONS)] for sh in shapes},
               velum_shift={sh: float(dx[ix[f"v:{sh}"]]) for sh in shapes},
               Rd_shift={st: float(dx[ix[f"s:{st}:Rd"]]) for st in order},
               names=names, x_fit=[float(v) for v in sol.x])
    zc = np.array([z[ix[n]] for n in names if n.startswith("c:")])
    out["width_unknowns_beyond_3_bars"] = int(np.sum(np.abs(zc) > 3))
    out["width_unknowns"] = int(len(zc))
    return out


def main(workers=4):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    I, model, truth = _setup()
    names = I.param_names(truth)
    J, *_ = I.jacobian(model, truth, names)
    cr = dict(zip(names, (float(v) for v in I.fisher_summary(J, names)["cr"])))     # by name: never by position
    t0 = time.time()
    rows = []
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_job, [(i, cr) for i in range(len(CONFOUNDS))]):
            rows.append(r)
            print(f"{time.time() - t0:.0f} s  {r['label']}: change {r['change_rms_db']:.2f} dB rms; chi2 "
                  f"{r['chi2_before_fit']:.0f} -> {r['chi2_fit']:.0f}; size {r['size_pct']:+.2f} %; widths beyond "
                  f"3 bars {r['width_unknowns_beyond_3_bars']}/{r['width_unknowns']}", flush=True)
            json.dump(dict(rows=sorted(rows, key=lambda q: q["index"]), cr=cr, grain=GRAIN),
                      open(OUT / "step7_confounds.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
