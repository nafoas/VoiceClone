"""A diagnostic, deciding nothing: a finer unsteadiness grid on one refined climber, to see whether any push
turbulence and breath noise makes its ũ as unsteady as his (jitter, shimmer, frame unsteadiness by band) within the
line for 6 values (bound(6) = 16.4). Asked because mouth 35's checks chose the grid's roughest setting (jitter 1.79 %
against his 0.23 %), whose spread then widened 74 of its 104 bars (12-25).

    python scripts/onemouth/step8_unsteady_fine.py <mode> <cid>
      writes analysis/onemouth/step8_climb_<mode>_unsteady_fine_<cid>.json
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
FINE = ([(t, fc, a) for t in (0.01, 0.03, 0.05) for fc in (500, 2000) for a in (None, -30.0, -26.0, -22.0, -18.0)]
        + [(0.0, None, a) for a in (-26.0, -18.0, -14.0)])


def main(mode, cid):
    import multiprocessing as mp
    import step8_leader_checks as LC
    import step8_irregular as I
    from step7_game_lf import bound
    t0 = time.time()
    his, _ = LC.target_for(mode)
    key = LC.key if hasattr(LC, "key") else (lambda s: tuple(s))
    with mp.get_context("spawn").Pool(4) as pool:
        res = list(pool.imap_unordered(LC.job, [("stats", mode, cid, s, sd) for s in FINE for sd in (1, 2, 3, 4)]))
        rows = []
        for s in FINE:
            Sm = np.array([r["stats"] for r in res if key(r["setting"]) == key(s)])
            c, m, sd, z = I.unsteadiness_misfit(Sm, his)
            rows.append(dict(setting=list(s), misfit_4=c, mean=m.tolist(), sd=sd.tolist(), z=z.tolist()))
        rows.sort(key=lambda r: r["misfit_4"])
        print("best 4:", [(r["setting"], round(r["misfit_4"], 1)) for r in rows[:4]], flush=True)
        top = [r["setting"] for r in rows[:4]]
        res2 = list(pool.imap_unordered(LC.job, [("stats", mode, cid, tuple(s), sd) for s in top for sd in range(5, 13)]))
    conf = []
    for s in top:
        Sm = np.array([r["stats"] for r in res2 if key(r["setting"]) == key(s)])
        m = np.nanmean(Sm, 0); sd = np.nanstd(Sm, 0, ddof=1); n = np.sum(np.isfinite(Sm), 0)
        z = (his - m) / np.maximum(sd * np.sqrt(1 + 1 / np.maximum(n, 1)), 1e-3)
        conf.append(dict(setting=s, misfit_8=float(np.nansum(z ** 2)), mean=m.tolist(), sd=sd.tolist(), z=z.tolist()))
    conf.sort(key=lambda r: r["misfit_8"])
    out = dict(mode=mode, cid=cid, his=np.asarray(his).tolist(), stats=I.U_STATS, line_6=float(bound(6)), grid=rows,
               confirm=conf, any_within_line=bool(conf[0]["misfit_8"] <= bound(6)), seconds=round(time.time() - t0),
               note="diagnostic only; no verdict changed")
    (OUT / f"step8_climb_{mode}_unsteady_fine_{cid}.json").write_text(json.dumps(out, indent=1, default=float))
    print(json.dumps({k: v for k, v in out.items() if k not in ("grid",)}, default=float)[:3000], flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]))
