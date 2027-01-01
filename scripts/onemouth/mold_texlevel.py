"""Level 2's error on the texture measures (docs/MOLD_PILOT2.md, D): the same mouths at level 2 and level 3, the same
seeds, each heard through his corrected chain; the mean gap per measure, against the chain's own spread (the bars).
The texture bars so far are the chain's spread alone; where level 2 is off by more, the bars widen by it (as the
tonal bars already do) or the texture is measured at level 3.

    python scripts/onemouth/mold_texlevel.py run MOUTHS       # e.g. n1128,n1174,D7 (the near json's indices, or D7)
    python scripts/onemouth/mold_texlevel.py report
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ.setdefault("MOLD_BREATH", "onset,jet,open")
os.environ["MOLD_HIGH"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SEEDS = (1, 2, 3)
HEAR = (600, 601)


def run(mouths):
    import mold_box as B
    import mold_gel as G
    import mold_texture as T
    import mold_capacity as C
    rows = []
    for key in mouths.split(","):
        th = C.start_theta(key)
        for lev in (2, 3):
            t0 = time.time()
            tb = B.Tube(th[B.I_TUBE], lev)
            tx = []
            for s in SEEDS:
                p, t_a, sw = B.render(tb, th, seed=s)
                for h in HEAR:
                    y = G.chain([p], t_a, seed=h + 10 * s)[0]
                    tx.append(T.measure(y)[1].tolist())
            rows.append(dict(mouth=key, level=lev, tex=tx))
            print(f"{key} level {lev}: {len(tx)} hearings in {time.time() - t0:.0f} s", flush=True)
            f = OUT / f"mold_texlevel_{mouths.replace(',', '_')}.json"
            f.write_text(json.dumps(dict(names=T.NAMES, rows=rows), indent=0))


def report():
    import mold_texture as T
    d = json.loads((OUT / "mold_diag_near@his84k_all.json").read_text())
    bar = np.array(d["bar"]); use = np.array(d["use"])
    rows = []
    for f in sorted(OUT.glob("mold_texlevel_*.json")):
        if f.name.endswith("report.json"):
            continue
        rows += json.loads(f.read_text())["rows"]
    ms = sorted(set(r["mouth"] for r in rows))
    gaps, sd2, sd3 = [], [], []
    for m in ms:
        a = np.array(next(r for r in rows if r["mouth"] == m and r["level"] == 2)["tex"])
        b = np.array(next(r for r in rows if r["mouth"] == m and r["level"] == 3)["tex"])
        gaps.append(np.nanmean(b, 0) - np.nanmean(a, 0))
        sd2.append(np.nanstd(a, 0, ddof=1)); sd3.append(np.nanstd(b, 0, ddof=1))
    gaps = np.array(gaps)
    le = np.sqrt(np.nanmean(gaps ** 2, 0))
    print(f"level 3 - level 2 on {len(ms)} mouths ({', '.join(ms)}), in the chain's bars; then the widened bar")
    for i, n in enumerate(T.NAMES):
        print(f"  {n:14s} bar {bar[i]:7.3f}  gaps " + " ".join(f"{g / bar[i]:+6.1f}" for g in gaps[:, i])
              + f"   rms {le[i] / bar[i]:5.1f} bars  widened bar {np.hypot(bar[i], le[i]):7.3f}" + ("" if use[i] else "  (unused)"))
    # the full bar: one sound of his against a mouth's mean over renders must allow for the render's own noise (his
    # clip is one realisation of his mouth's turbulence and jitter) and the chain's, both in the spread over renders
    # and hearings (the median over the mouths, never under the chain's alone), and level 2's error
    rc = np.maximum(np.nanmedian(np.array(sd2), 0), bar)
    # level 2's error net of the sampling noise in each mouth's two means (6 hearings each)
    S2, S3 = np.array(sd2), np.array(sd3)
    samp = np.nanmean((S2 ** 2 + S3 ** 2) / (len(SEEDS) * len(HEAR)), 0)
    le_net = np.sqrt(np.maximum(le ** 2 - samp, 0.0))
    full = np.sqrt(rc ** 2 + le_net ** 2)
    print("\nthe full bar (render and chain spread, and level 2's error) over the chain's bar:")
    print("  " + ", ".join(f"{n} {f / b:.1f}" for n, f, b in zip(T.NAMES, full, bar)))
    res = dict(names=T.NAMES, mouths=ms, gaps=gaps.tolist(), level_err=le.tolist(), chain_bar=bar.tolist(),
               widened=np.hypot(bar, le).tolist(), sd2=np.array(sd2).tolist(), sd3=np.array(sd3).tolist(),
               render_chain=rc.tolist(), level_err_net=le_net.tolist(), full_bar=full.tolist())
    (OUT / "mold_texlevel_report.json").write_text(json.dumps(res, indent=0))


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2])
    else:
        report()
