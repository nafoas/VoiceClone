"""Can the box's folds make the source his ũ needs? (docs/MOLD_PILOT2.md, C: the folds' diagnosis)

The tube is held at one that, with a suitable smooth source, makes his harmonics within 4.4 dB (mold_tubecap's
best box-valid tube); the folds' ten numbers (ln_T, ln_hc, th_inf, ln_ratio, ln_size, ln_push, gap, ln_damp,
ln_stiff, d_ln_stiff) are spread over their whole ranges (a Sobol set), the breath off. For each: the pitch, the
flow's harmonics, how long the folds close, and the output's harmonics against his (at his pitch, the tube's own
coupling included: the real render).

    python scripts/onemouth/mold_foldcap.py run N WORKERS [TUBE]   # TUBE: held (the tubecap fit) or n1128
    python scripts/onemouth/mold_foldcap.py report
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ["MOLD_BREATH"] = ""
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

OUT = ROOT / "analysis/onemouth"
FOLDN = ["ln_T", "ln_hc", "th_inf", "ln_ratio", "ln_size", "ln_push", "gap", "ln_damp", "ln_stiff", "d_ln_stiff"]
KH = 12
HIS_OK = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9]     # his harmonics 1-10 stand above his background (11, 12 do not)


def tube_numbers(which):
    import mold_box as B
    if which == "held":
        d = json.loads((OUT / "mold_tubecap_held.json").read_text())
        r = min(d["runs"], key=lambda r: r["err"])
        return np.r_[r["x"][:9], 0.0, 0.0, 0.0]
    import mold_capacity as C
    return C.start_theta(which)[B.I_TUBE]


def base_theta(which):
    import mold_box as B
    import mold_capacity as C
    th = C.start_theta("n1128").copy()
    th[B.I_TUBE] = tube_numbers(which)
    th[B.NAMES.index("mv_push")] = 0.0
    return th


def harm(x, fs, f0, K=KH):
    from scipy import signal
    f, P = signal.welch(x - np.mean(x), fs=fs, nperseg=min(len(x), int(fs * 0.06)))
    out = []
    for k in range(1, K + 1):
        m = (f > k * f0 - f0 / 3) & (f < k * f0 + f0 / 3)
        out.append(10 * np.log10(P[m].max() + 1e-30) if m.any() else np.nan)
    out = np.array(out)
    return out - out[0]


_TB = {}


def _job(args):
    th, which = args
    import mold_box as B
    if which not in _TB:
        _TB[which] = B.Tube(th[B.I_TUBE], 2)
    tb = _TB[which]
    t0 = time.time()
    try:
        r = B.render(tb, th, seed=1, parts=True)
    except Exception as e:
        return dict(ok=False, err=repr(e))
    if not isinstance(r, dict) or r.get("voice") is None:
        return dict(ok=False, err="silent")
    fs = tb.L["fs"]
    i0 = int(B.LEAD * fs)
    U = np.asarray(r["U"][i0:], float); A = np.asarray(r["A"][i0:], float)
    if len(U) < 1000 or not np.all(np.isfinite(U)) or np.std(U) < 1e-3 * (abs(np.mean(U)) + 1e-9):
        return dict(ok=False, err="no swing")
    # the pitch: the flow's strongest spectral line between 80 Hz and 1.2 kHz, refined by its harmonics (the folds'
    # own cycle; a missing second harmonic must not halve or double it)
    from scipy import signal
    f, P = signal.welch(U - U.mean(), fs=fs, nperseg=min(len(U), int(fs * 0.1)))
    cand = f[(f > 80) & (f < 1200)]
    sc = [np.sum([np.log(np.interp(k * c, f, P) + 1e-30) for k in (1, 2, 3)]) for c in cand]
    c0 = cand[int(np.argmax(sc))]
    m = (f > 0.8 * c0) & (f < 1.2 * c0)
    f0 = float(f[m][np.argmax(P[m])])
    # each cycle from the opening's rising crossings, for the period's spread
    a = A - A.mean()
    up = np.flatnonzero((a[:-1] < 0) & (a[1:] >= 0))
    per = np.diff(up) / fs
    if len(per) > 4:
        f0 = float(1.0 / np.median(per)) if abs(np.log(np.median(per) * f0)) < 0.2 else f0
    Hf = harm(U, fs, f0)
    y = np.asarray(r["voice"], float)
    Ho = harm(y, 48000, f0)
    closed = float(np.mean(A < 0.02 * A.max()))
    return dict(ok=True, f0=float(f0), flow=Hf.tolist(), out=Ho.tolist(), closed=closed,
                Amin=float(A.min()), Amax=float(A.max()), Umean=float(U.mean()), Uswing=float(np.ptp(U)),
                dt=time.time() - t0)


def run(n=512, workers=2, which="held"):
    import multiprocessing as mp
    from scipy.stats import qmc
    import mold_box as B
    th0 = base_theta(which)
    ix = [B.NAMES.index(k) for k in FOLDN]
    S = qmc.Sobol(len(ix), seed=7).random(int(n))
    TH = np.repeat(th0[None], len(S), 0)
    TH[:, ix] = B.LO[ix] + S * (B.HI[ix] - B.LO[ix])
    rows = []
    f = OUT / f"mold_foldcap_{which}.json"
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        for i, r in enumerate(pool.imap(_job, [(th, which) for th in TH], chunksize=4)):
            r["theta"] = TH[i].tolist()
            rows.append(r)
            if (i + 1) % 32 == 0:
                f.write_text(json.dumps(dict(which=which, names=B.NAMES, fold=FOLDN, rows=rows), indent=0))
                ok = [q for q in rows if q["ok"]]
                print(f"{i + 1} of {len(TH)}: {len(ok)} voiced", flush=True)
    f.write_text(json.dumps(dict(which=which, names=B.NAMES, fold=FOLDN, rows=rows), indent=0))


def report(which="held"):
    from scipy import signal  # noqa: F401
    import mold_tubecap as TC
    his = TC.his_peaks()[:KH]
    d = json.loads((OUT / f"mold_foldcap_{which}.json").read_text())
    rows = [r for r in d["rows"] if r["ok"]]
    print(f"{len(rows)} of {len(d['rows'])} fold settings voiced")
    f0 = np.array([r["f0"] for r in rows]); cl = np.array([r["closed"] for r in rows])
    Ho = np.array([r["out"] for r in rows]); Hf = np.array([r["flow"] for r in rows])
    print(f"pitch: 5/50/95 % {np.percentile(f0, [5, 50, 95]).round(0)} Hz; his 266. Closing at all: "
          f"{np.mean(cl > 0.01) * 100:.0f} % of settings (closed share 50/95 % {np.percentile(cl, [50, 95]).round(2)})")
    near = np.abs(np.log(f0 / 266.4)) < np.log(1.12)
    print(f"{near.sum()} within 12 % of his pitch")
    e = np.sqrt(np.nanmean((Ho[:, HIS_OK] - his[HIS_OK]) ** 2, 1))
    h12 = -Ho[:, 1]
    print(f"output H1-H2: his {-his[1]:.1f} dB; the settings' 5/50/95 %: {np.percentile(h12, [5, 50, 95]).round(1)}; "
          f"near his pitch {np.percentile(h12[near], [5, 50, 95]).round(1) if near.any() else '-'}")
    fh12 = -Hf[:, 1]
    print(f"flow H1-H2 5/50/95 %: {np.percentile(fh12, [5, 50, 95]).round(1)} (the smooth fit wanted 0.7-15)")
    o = np.argsort(np.where(near, e, np.inf))[:6]
    print("the nearest near his pitch (output harmonics 1-10 against his, rms dB):")
    for i in o:
        if not near[i]:
            continue
        th = np.array(rows[i]["theta"])
        print(f"  {e[i]:.2f} dB  f0 {f0[i]:.0f}  closed {cl[i]:.2f}  H1-H2 {h12[i]:.1f}  out " +
              " ".join(f"{v:+5.1f}" for v in Ho[i][:10]) + "  folds " +
              " ".join(f"{k}={th[d['names'].index(k)]:.2f}" for k in d["fold"]))
    print("  his                                              " + " ".join(f"{v:+5.1f}" for v in his[:10]))
    (OUT / f"mold_foldcap_{which}_report.json").write_text(json.dumps(dict(
        n=len(rows), f0=np.percentile(f0, [5, 50, 95]).tolist(), closing=float(np.mean(cl > 0.01)),
        h12=np.percentile(h12, [5, 50, 95]).tolist(), best=[dict(err=float(e[i]), f0=float(f0[i]), out=Ho[i].tolist(),
                                                               theta=rows[i]["theta"]) for i in o if near[i]]), indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4] if len(sys.argv) > 4 else "held")
    else:
        report(sys.argv[2] if len(sys.argv) > 2 else "held")
