"""The mold's next round (the pilot on his ũ): box sounds only inside the region the last gel keeps for his ũ
(truncated sequential posterior estimation; MOLD_PLAN, levels and rounds).

1. The region: every mouth at least as likely, given his ũ, as the least likely 1e-4 of the gel's samples
   (mold_train.region); its bounding box from the gel's samples, widened.
2. New fold shapes where the gel puts his folds: n shapes spread over its samples' fold numbers, built once
   (13-16 s each) into the library.
3. The draws: each batch's tube drawn inside the region, then its G settings (and fold shape) drawn inside the region
   given that tube, evenly (Sobol) and kept by the region's test.

    python scripts/onemouth/mold_round.py prepare g1 r2 150 6 32     # gel g1 -> round r2's draws, 32 new folds
    python scripts/onemouth/mold_run.py sims r2 3 150 6 4 2 out/onemouth/mold/r2_draws.npy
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
import mold_box as B  # noqa: E402


def bbox(s, widen=0.25):
    lo, hi = s.min(0), s.max(0)
    w = hi - lo
    return np.maximum(lo - widen * w, B.LO), np.minimum(hi + widen * w, B.HI)


def new_folds(s, n, seed=3, workers=4):
    """n fold shapes spread over the gel's samples' fold numbers (farthest-point picks), built into the library."""
    import multiprocessing as mp
    q = s[:, B.I_FOLD]
    rng = np.random.default_rng(seed)
    q = q[rng.choice(len(q), min(len(q), 4000), replace=False)]
    sc = (B.HI[B.I_FOLD] - B.LO[B.I_FOLD])
    pick = [int(rng.integers(len(q)))]
    d = np.full(len(q), np.inf)
    for _ in range(int(n) - 1):
        d = np.minimum(d, np.sqrt((((q - q[pick[-1]]) / sc) ** 2).sum(1)))
        pick.append(int(np.argmax(d)))
    pts = q[pick]
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        rows = pool.map(B._lib_one, list(pts), chunksize=1)
    print("built", len(rows), "fold shapes in", round(time.time() - t0), "s", flush=True)
    return pts, rows


def prepare(gel, tag, n_tubes, G, n_folds=32, eps=1e-4, seed=2):
    import mold_train as TR
    from scipy.stats import qmc
    n_tubes, G = int(n_tubes), int(G)
    d = np.load(TR.GELS / f"{gel}_his.npz")
    s = d["s"]
    accept, thr = TR.region(gel, float(eps))
    lo, hi = bbox(s)
    pts, rows = new_folds(s, int(n_folds)) if int(n_folds) > 0 else (np.zeros((0, 4)), [])
    lib = np.array([r["q"] for r in B.lib_index()])
    fold_q = np.vstack([lib, pts])
    rng = np.random.default_rng(seed)
    sob = qmc.Sobol(len(B.NAMES) - 4, scramble=True, seed=seed)

    def cand(m, tube=None):
        u = sob.random(m)
        th = np.zeros((m, len(B.NAMES)))
        th[:, B.I_TUBE] = lo[B.I_TUBE] + u[:, :12] * (hi[B.I_TUBE] - lo[B.I_TUBE]) if tube is None else tube
        th[:, B.I_SET] = lo[B.I_SET] + u[:, 12:] * (hi[B.I_SET] - lo[B.I_SET])
        th[:, B.I_FOLD] = fold_q[rng.integers(len(fold_q), size=m)]
        return th
    t0 = time.time()
    groups, tried = [], 0
    while len(groups) < n_tubes:
        c = cand(4096); tried += 4096
        c = c[accept(c)]
        for th0 in c:
            if len(groups) >= n_tubes:
                break
            grp = [th0]
            for _ in range(200):
                cc = cand(512, tube=th0[B.I_TUBE]); tried += 512
                cc = cc[accept(cc)]
                grp.extend(list(cc[:G - len(grp)]))
                if len(grp) >= G:
                    break
            if len(grp) >= G:
                groups.append(np.array(grp[:G]))
        if tried > 5e8:
            raise RuntimeError("the region is too small to draw from")
    D = np.array(groups)
    fn = B.SCR / f"{tag}_draws.npy"
    np.save(fn, D)
    info = dict(gel=gel, tag=tag, eps=float(eps), threshold=thr, n_tubes=n_tubes, G=G, tried=int(tried),
                accepted_share_of_bbox=float(n_tubes * G / tried), bbox_lo=lo.tolist(), bbox_hi=hi.tolist(),
                bbox_share_of_prior=float(np.prod((hi - lo) / (B.HI - B.LO))), new_folds=pts.tolist(),
                seconds=time.time() - t0)
    B._merge(f"mold_round_{tag}.json", info)
    print(json.dumps({k: v for k, v in info.items() if k not in ("bbox_lo", "bbox_hi", "new_folds")}, indent=1),
          flush=True)


def prepare2(gel, tag, n_tubes, G, eps=0.0, seed=5, cwave=None, fold="library", gelmod="train"):
    """Round `tag` (12-31): uniform over the gel's region at his clip (region(gel, eps); eps from the conformal
    cut), candidates uniform over the whole box (no bounding box, so nothing in the region is missed); each batch's
    tube accepted with its first setting, then its other settings drawn inside the region given the tube (each
    sound is then uniform over the region); each setting a fold shape from round 1's library."""
    import mold_train as TR
    from scipy.stats import qmc
    n_tubes, G, seed = int(n_tubes), int(G), int(seed)
    if gelmod == "gelv":                           # 01-01: a views gel (mold_gelv), the second pilot's eyes
        import mold_gelv as GV
        acc_g, thr = GV.region(gel, float(eps))
    else:
        acc_g, thr = TR.region(gel, float(eps))
    if cwave:                                       # and the classifier's calibrated cut (mold_hm.cwave)
        import mold_hm as HMW
        keep_c = HMW.load_cwave(cwave)
        accept = lambda th: acc_g(th) & keep_c(th)
    else:
        accept = acc_g
    fold_q = np.array([r["q"] for r in B.lib_index()])
    rng = np.random.default_rng(seed)
    sob = qmc.Sobol(len(B.NAMES) - 4, scramble=True, seed=seed)
    lo, hi = B.LO, B.HI

    def cand(m, tube=None):
        u = sob.random(m)
        th = np.zeros((m, len(B.NAMES)))
        th[:, B.I_TUBE] = lo[B.I_TUBE] + u[:, :12] * (hi[B.I_TUBE] - lo[B.I_TUBE]) if tube is None else tube
        th[:, B.I_SET] = lo[B.I_SET] + u[:, 12:] * (hi[B.I_SET] - lo[B.I_SET])
        th[:, B.I_FOLD] = fold_q[rng.integers(len(fold_q), size=m)]
        return th
    t0 = time.time()
    groups, tried, first_tried, first_kept = [], 0, 0, 0
    while len(groups) < n_tubes:
        c = cand(1024); tried += 1024; first_tried += 1024
        c = c[accept(c)]; first_kept += len(c)
        for th0 in c:
            if len(groups) >= n_tubes:
                break
            grp = [th0]
            for _ in range(400):
                cc = cand(256, tube=th0[B.I_TUBE]); tried += 256
                cc = cc[accept(cc)]
                grp.extend(list(cc[:G - len(grp)]))
                if len(grp) >= G:
                    break
            if len(grp) >= G:
                grp = np.array(grp[:G])
                if fold == "fresh":                 # the fine cast: one continuous fold shape per batch, uniform
                    grp[:, B.I_FOLD] = B.LO[B.I_FOLD] + rng.random(4) * (B.HI - B.LO)[B.I_FOLD]
                groups.append(grp)
    D = np.array(groups)
    np.save(B.SCR / f"{tag}_draws.npy", D)
    info = dict(gel=gel, cwave=cwave, fold=fold, tag=tag, eps=float(eps), threshold=thr, n_tubes=n_tubes, G=G, tried=int(tried),
                region_share_of_box=float(first_kept / first_tried), seconds=time.time() - t0, seed=seed)
    B._merge(f"mold_round_{tag}.json", info)
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
