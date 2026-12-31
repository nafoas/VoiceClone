"""The mold's chipping by marginals (12-31; truncated marginal inference, the method of swyft's TMNRE, Miller et al.
2021, with posterior estimators): one small gel per number of the box, each trained on every round's sounds (whole
batches held out); his clip poured into each; each number's range shrunk to where his reading allows it (the
highest-density interval holding `level` of that number's posterior, kept whole from its lowest to its highest
point). The shrinks multiply: the next round is drawn uniformly in the shrunk box. Checked on fakes (batches never
trained on): how often a fake's true number falls outside its own interval (must be about 1 - level), and on his
clip: whether D7's mouth and the box sounds nearest him by distance stay inside.

12-31, why: one gel learning all 26 numbers at once over-fitted on ~2,600 sounds and could not beat the ranges; a
classifier over all of them at once kept 78 %. One gel per number is honest (calibrated on fakes) and beats the
ranges on every number tried.

    python scripts/onemouth/mold_marg.py train r1 4          # 26 gels on round 1 (4 at a time)
    python scripts/onemouth/mold_marg.py box m1 r1 0.999      # his box from them, checked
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

OUT = ROOT / "analysis/onemouth"
CFG = dict(model="mdn", hidden=32, comps=3, pca=16, emb=16, emb_layers=1, emb_hidden=32, wd=1e-2, feats="derived")


def _one(args):
    import io
    import contextlib
    import mold_train as TR
    name, tags, col, lo, hi = args
    f = io.StringIO()
    t0 = time.time()
    with contextlib.redirect_stdout(f):
        TR.train(name, tags, cols=col, threads=1, lo=lo, hi=hi, **CFG)
    return name, time.time() - t0


def train(tags, workers=4, prefix=None, box=None):
    """One gel per number on the rounds' sounds; `box` (a box JSON's name) gives the ranges the sounds were drawn
    in (the gels' prior), the box's own by default."""
    import multiprocessing as mp
    prefix = prefix or f"mg_{tags.replace(',', '_')}"
    lo, hi = B.LO.copy(), B.HI.copy()
    if box:
        d = json.loads((OUT / f"mold_marg_{box}.json").read_text())
        lo, hi = np.array(d["lo"]), np.array(d["hi"])
    jobs = [(f"{prefix}_{n}", tags, n, lo.tolist(), hi.tolist()) for n in B.NAMES]
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers), maxtasksperchild=1) as pool:
        for name, sec in pool.imap_unordered(_one, jobs):
            print(f"{name}: {sec:.0f} s", flush=True)
    print(f"26 gels in {time.time() - t0:.0f} s", flush=True)


def _interval(post, z, lo, hi, level, n=600):
    """The highest-density set holding `level` of the 1D posterior at z, on a grid; returned whole (lowest to
    highest point kept)."""
    import torch
    g = np.linspace(lo, hi, n)
    lp = post.log_prob(torch.tensor(g[:, None], dtype=torch.float32), x=torch.tensor(z, dtype=torch.float32),
                       norm_posterior=False).numpy()
    p = np.exp(lp - lp.max()); p /= p.sum()
    o = np.argsort(-p)
    c = np.cumsum(p[o])
    keep = o[:int(np.searchsorted(c, level)) + 1]
    return float(g[keep].min()), float(g[keep].max())


def box(name, tags, level=0.999, prefix=None, prev=None):
    """His box from the per-number gels, checked on the fakes, D7's mouth and the sounds nearest him."""
    import mold_train as TR
    import mold_gel as G
    import mold_hm as H
    TR._torch(4)
    level = float(level)
    prefix = prefix or f"mg_{tags.replace(',', '_')}"
    lo0, hi0 = B.LO.copy(), B.HI.copy()
    if prev:
        d = json.loads((OUT / f"mold_marg_{prev}.json").read_text())
        lo0, hi0 = np.array(d["lo"]), np.array(d["hi"])
    xh = G.his_features()[None].astype(np.float64)
    lo, hi = lo0.copy(), hi0.copy()
    per = {}
    T, X, P = TR.dataset(tags)
    Tf, Xf = T[P == 2], X[P == 2]
    miss = np.zeros((len(Tf), len(B.NAMES)), bool)
    for i, n in enumerate(B.NAMES):
        g = TR.load_gel(f"{prefix}_{n}")
        info = json.loads((OUT / f"mold_gel_{prefix}_{n}.json").read_text())
        a, b = _interval(g["post"], TR.gz(g, xh)[0], lo0[i], hi0[i], level)
        Zf = TR.gz(g, Xf)
        for j in range(len(Tf)):
            fa, fb = _interval(g["post"], Zf[j], lo0[i], hi0[i], level, n=300)
            miss[j, i] = not (fa <= Tf[j, i] <= fb)
        lo[i], hi[i] = a, b
        per[n] = dict(lo=a, hi=b, share=(b - a) / (hi0[i] - lo0[i]), fakes_outside=float(np.mean(miss[:, i])),
                      val_minus_prior=float(info["best_val"] - info["prior_nll"]))
        print(f"{n:11s} [{a:8.3f}, {b:8.3f}] keeps {per[n]['share']:.2f} of its range | fakes outside "
              f"{per[n]['fakes_outside']:.3f} | gel vs ranges {per[n]['val_minus_prior']:+.3f} nats", flush=True)
    inside = lambda th: np.all((np.atleast_2d(th) >= lo) & (np.atleast_2d(th) <= hi), 1)
    Ta, Da, _ = H.load_all(tags)
    best = np.argsort(np.where(np.isfinite(Da), Da, np.inf))[:30]
    vol = float(np.prod((hi - lo) / (B.HI - B.LO)))
    out = dict(name=name, tags=tags, level=level, prev=prev, lo=lo.tolist(), hi=hi.tolist(), numbers=per,
               volume_share_of_prior=vol, n_fakes=int(len(Tf)),
               fakes_any_number_outside=float(np.mean(miss.any(1))),
               d7_inside=bool(inside(B.d7_theta())[0]),
               d7_outside_numbers=[n for i, n in enumerate(B.NAMES) if not (lo[i] <= B.d7_theta()[i] <= hi[i])],
               nearest30_inside=float(np.mean(inside(Ta[best]))),
               nearest30_distance=[float(Da[k]) for k in best[:5]])
    B._merge(f"mold_marg_{name}.json", out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("lo", "hi", "numbers")}, indent=1), flush=True)


def library(name, n=64, workers=4):
    """A fold-shape library spread over the box's fold ranges (for the next round)."""
    import multiprocessing as mp
    from scipy.stats import qmc
    d = json.loads((OUT / f"mold_marg_{name}.json").read_text())
    lo, hi = np.array(d["lo"])[B.I_FOLD], np.array(d["hi"])[B.I_FOLD]
    pts = lo + qmc.Sobol(4, scramble=True, seed=23).random(int(n)) * (hi - lo)
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        rows = pool.map(B._lib_one, list(pts), chunksize=1)
    np.save(B.SCR / f"lib_{name}.npy", np.array([r["q"] for r in rows]))
    print(f"library of {n} fold shapes in the box {name}: {time.time() - t0:.0f} s", flush=True)


def draws(name, tag, n_tubes, G_, seed=4):
    """Round `tag`'s draws: uniform in the box (Sobol), each setting a fold shape from the box's library, each batch
    sharing its first draw's tube (as round 1)."""
    import mold_run as RN
    d = json.loads((OUT / f"mold_marg_{name}.json").read_text())
    fq = np.load(B.SCR / f"lib_{name}.npy")
    groups = RN.draws(int(n_tubes), int(G_), seed=int(seed), lo=np.array(d["lo"]), hi=np.array(d["hi"]), fold_q=fq)
    np.save(B.SCR / f"{tag}_draws.npy", np.array(groups))
    B._merge(f"mold_round_{tag}.json", dict(box=name, tag=tag, n_tubes=int(n_tubes), G=int(G_), seed=int(seed)))
    print(f"{tag}: {len(groups)} batches drawn in box {name}", flush=True)



def shell_draws(tag, G_=12, seed=2):
    """Round `tag`: box v2's shell (v2 outside v1), uniform, at round 1's density (so that round 1 and the shell
    together are uniform over v2). Each batch: a tube drawn uniformly in v2's tube ranges and kept in proportion to
    the share of settings that put the mouth in the shell (all of them if the tube is outside v1's tube ranges);
    then G settings drawn uniformly in that share; each setting a fold shape from round 1's library."""
    from scipy.stats import qmc
    G_, seed = int(G_), int(seed)
    rng = np.random.default_rng(seed)
    n_sounds = int(round(3000 * (np.prod((B.HI - B.LO) / (B.HI1 - B.LO1)) - 1.0)))
    n_b = int(np.ceil(n_sounds / G_))
    fq = np.array([r["q"] for r in B.lib_index()])
    sv2 = np.prod((B.HI - B.LO)[B.I_SET]); sv1 = np.prod((B.HI1 - B.LO1)[B.I_SET])
    share_in = 1.0 - sv1 / sv2                       # the settings' shell share for a tube inside v1's tube ranges
    st = qmc.Sobol(12, scramble=True, seed=seed)
    ss = qmc.Sobol(10, scramble=True, seed=seed + 1)
    lo, hi = B.LO, B.HI
    groups = []
    while len(groups) < n_b:
        for t in lo[B.I_TUBE] + st.random(256) * (hi - lo)[B.I_TUBE]:
            t_in = bool(np.all((t >= B.LO1[B.I_TUBE]) & (t <= B.HI1[B.I_TUBE])))
            if t_in and rng.random() > share_in:
                continue
            grp = []
            while len(grp) < G_:
                for s_ in lo[B.I_SET] + ss.random(64) * (hi - lo)[B.I_SET]:
                    s_in = bool(np.all((s_ >= B.LO1[B.I_SET]) & (s_ <= B.HI1[B.I_SET])))
                    if t_in and s_in:
                        continue
                    th = np.zeros(len(B.NAMES))
                    th[B.I_TUBE] = t; th[B.I_SET] = s_; th[B.I_FOLD] = fq[rng.integers(len(fq))]
                    grp.append(th)
                    if len(grp) >= G_:
                        break
            groups.append(np.array(grp))
            if len(groups) >= n_b:
                break
    D = np.array(groups)
    inside1 = np.all((D >= B.LO1) & (D <= B.HI1), 2)
    assert not inside1.any()
    np.save(B.SCR / f"{tag}_draws.npy", D)
    B._merge(f"mold_round_{tag}.json", dict(tag=tag, kind="box v2's shell", n_batches=int(len(D)), G=G_,
                                            n_sounds=int(D.shape[0] * D.shape[1]), seed=seed, share_in=share_in))
    print(f"{tag}: {len(D)} batches of {G_} in v2's shell ({D.shape[0] * D.shape[1]} sounds); tubes outside v1's "
          f"tube ranges: {np.mean(np.any(D[:, 0, B.I_TUBE] > B.HI1[B.I_TUBE], 1)):.2f}", flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
