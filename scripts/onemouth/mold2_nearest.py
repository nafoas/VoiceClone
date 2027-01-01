"""The nearest of round 1's practice sounds to his ũ, for listening only (Da Boss 01-01: "may I hear the closest one
so far"). Nothing is searched or fitted: the round's sounds are random mouths from the whole box; this only ranks
the ones already made on the judging yardstick (the texture measures against his, in the full bars; the tonal
measures, HM.dist), both hearings averaged, and renders the nearest at level 3 as one breath (mold_listen.breath),
after his ũ. Writes reference/archive/mold2_nearest_so_far.wav and analysis/onemouth/mold2_nearest_so_far.json.

    MOLD_TEXBAR=full MOLD_HIGH=1 MOLD_BREATH=onset,jet,open MOLD_MOVE=pbend,tbend python scripts/onemouth/mold2_nearest.py
"""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402
import mold_capacity as CAP  # noqa: E402
import mold_hm as HM  # noqa: E402


def main(tag="p2r1"):
    his, bar, use = CAP._his()
    rows = []
    for fn in sorted((B.SCR / tag).glob("b*.npz")):
        z = np.load(fn)
        if z["x"].shape[1] == 1 or "tex" not in z.files:
            continue
        xs = [z["x"]] + ([z["xk"][:, k] for k in range(z["xk"].shape[1])] if "xk" in z.files else [])
        ts = [z["tex"]] + ([z["texk"][:, k] for k in range(z["texk"].shape[1])] if "texk" in z.files else [])
        for j in np.flatnonzero(z["ok"]):
            X = np.array([x[j] for x in xs], np.float64)
            if not np.all(np.isfinite(X)):
                continue
            D = float(np.mean(HM.dist(X)))
            tex = np.nanmean(np.array([t[j] for t in ts], np.float64), 0)
            g = (tex - his) / bar
            Tt = float(np.sqrt(np.nanmean(g[use] ** 2)))
            if np.isfinite(Tt) and np.isfinite(D):
                rows.append((float(np.sqrt((Tt ** 2 + D ** 2) / 2)), Tt, D, fn.name, int(j), z["theta"][j]))
    rows.sort(key=lambda r: r[0])
    J = np.array([r[0] for r in rows])
    best = rows[0]
    print(f"{len(rows)} sounds ranked; nearest J {best[0]:.2f} (texture {best[1]:.2f}, tone {best[2]:.2f} bars), "
          f"{best[3]} #{best[4]}; the median sound {np.median(J):.2f}", flush=True)
    import soundfile as sf
    import mold_gel as G
    import mold_listen as L
    th = np.asarray(best[5], float)
    tb = B.Tube(th[B.I_TUBE], 3)
    p, t_a = L.breath(tb, th, seed=11)
    h = G.his(); x = h["x"]; lvl = h["lvl"]
    i0 = int((B.SEG[0] - t_a) * G.SR); i1 = int((B.SEG[1] - t_a) * G.SR)
    p = p * lvl / np.sqrt(np.mean(p[i0:i1] ** 2))
    gap = np.zeros(int(0.6 * G.SR))
    y = np.concatenate([x[int(0.56 * G.SR):int(0.78 * G.SR)], gap, p, gap])
    y *= 0.9 / np.max(np.abs(y))
    fn = ROOT / "reference/archive/mold2_nearest_so_far.wav"
    sf.write(fn, y.astype(np.float32), G.SR, subtype="PCM_16")
    f0 = None
    try:
        import mold_views as MV
        v = MV.views(G.chain([p[:]], t_a, seed=5)[0])
        f0 = None if v is None else float(1.0 / (v["levels"][-3] * 4e-3))
    except Exception:
        pass
    out = dict(tag=tag, n_ranked=len(rows), nearest=dict(J=best[0], texture=best[1], tone=best[2], batch=best[3],
               index=best[4], theta=dict(zip(B.NAMES, map(float, th))), pitch_hz=f0),
               J_quantiles={str(q): float(np.quantile(J, q)) for q in (0.001, 0.01, 0.1, 0.5)},
               next5=[dict(J=r[0], texture=r[1], tone=r[2]) for r in rows[1:6]], file=str(fn.relative_to(ROOT)))
    (ROOT / "analysis/onemouth/mold2_nearest_so_far.json").write_text(json.dumps(out, indent=1))
    print(json.dumps({k: v for k, v in out.items() if k != "nearest"} | {"pitch_hz": f0}, indent=1), flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
