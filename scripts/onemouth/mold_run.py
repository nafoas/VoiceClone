"""The mold's runs (the pilot on his ũ): box sounds made in batches on every processor, each batch saved as it
finishes (MOLD_AUDIT 18: a restart loses nothing; the driver skips what is done).

A batch is one tube (its widths, velum and movement) with G settings of everything else (MOLD_AUDIT 4: the tube's
echoes are the dearest part and depend only on the tube); each setting its own fold shape from the library, or from
the round's own shapes. The batch's sounds go through his chain in one codec call and are read by the gel's reader.

    python scripts/onemouth/mold_run.py sims r1 2 500 6        # round r1 at level 2: 500 tubes x 6 settings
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

SCR = B.SCR
# 01-01 (the second pilot, docs/MOLD_PILOT2.md): MOLD_TEX=1 also stores each hearing's texture measures
# (mold_texture: the grain between and within the cycles, not only the harmonics' levels), as tex (G, 35) and, for
# the extra hearings, texk (G, chains - 1, 35). Off: the batches as before.
TEX = os.environ.get("MOLD_TEX", "0") == "1"
# 01-01 (Da Boss "Rebuild"): MOLD_VIEWS=1 stores each hearing's views (mold_views: the fine material kept whole, the
# gel's eyes) as views (G, V) float16 and, for the extra hearings, viewsk (G, chains - 1, V). Off: as before.
VIEWS = os.environ.get("MOLD_VIEWS", "0") == "1"


def _views(heard):
    import mold_views as MV
    lay, _ = MV.layout()
    nv = max(b for _, b in lay.values())
    out = np.full((len(heard), nv), np.nan, np.float16)
    for i, y in enumerate(heard):
        if y is None:
            continue
        v = MV.views(y)
        if v is not None:
            out[i] = MV.flat(v).astype(np.float16)
    return out


def _tex(heard):
    import mold_texture as T
    return np.array([T.measure(y)[1] if y is not None else np.full(len(T.NAMES), np.nan) for y in heard], np.float32)


def _task(args):
    tag, level, i, tvec, thetas, seeds = args[:6]
    chains = int(args[6]) if len(args) > 6 else 1      # 12-31: extra hearings through his chain (fresh room, noise)
    fn = SCR / tag / f"b{i:05d}.npz"
    if fn.exists():
        return str(fn)
    import mold_gel as G
    t0 = time.time()
    try:
        tb = B.Tube(np.asarray(tvec, float), int(level))
    except Exception as e:                      # a tube the calculator cannot build: every setting broken
        np.savez(fn, theta=np.asarray(thetas), x=np.full((len(thetas), 1), np.nan), swing=np.full(len(thetas), np.nan),
                 ok=np.zeros(len(thetas), bool), seconds=time.time() - t0, err=str(e)[:300])
        return str(fn)
    t1 = time.time()
    sounds, swing, ok = [], [], []
    t_a = B.SEG[0] - B.LEAD
    for th, sd in zip(thetas, seeds):
        try:
            p, t_a, sw = B.render(tb, np.asarray(th, float), seed=int(sd))
        except Exception:
            p, sw = None, float("nan")
        sounds.append(p); swing.append(sw); ok.append(p is not None and np.all(np.isfinite(p)))
    t2 = time.time()
    extra = {}
    if not any(ok):
        X = np.full((len(thetas), G.features_names()), np.nan, np.float32)
        if TEX:
            import mold_texture as T
            extra["tex"] = np.full((len(thetas), len(T.NAMES)), np.nan, np.float32)
        if VIEWS:
            extra["views"] = _views([None] * len(thetas))
    else:
        heard = G.chain([p if o else None for p, o in zip(sounds, ok)], t_a, seed=int(seeds[0]) + 99991)
        X = np.array([G.read(y) for y in heard], np.float32)
        if TEX:
            extra["tex"] = _tex([y if o else None for y, o in zip(heard, ok)])
        if VIEWS:
            extra["views"] = _views([y if o else None for y, o in zip(heard, ok)])
    if chains > 1 and any(ok):
        xk, tk, vk = [], [], []
        for k in range(1, chains):
            hk = G.chain([p if o else None for p, o in zip(sounds, ok)], t_a, seed=int(seeds[0]) + 99991 + 7919 * k)
            xk.append(np.array([G.read(y) for y in hk], np.float32))
            if TEX:
                tk.append(_tex([y if o else None for y, o in zip(hk, ok)]))
            if VIEWS:
                vk.append(_views([y if o else None for y, o in zip(hk, ok)]))
        extra["xk"] = np.stack(xk, 1)                    # (G, chains - 1, F)
        if TEX:
            extra["texk"] = np.stack(tk, 1)
        if VIEWS:
            extra["viewsk"] = np.stack(vk, 1)
    np.savez(fn, theta=np.asarray(thetas, float), x=X, swing=np.asarray(swing, float), ok=np.asarray(ok, bool),
             seconds=np.array([t1 - t0, t2 - t1, time.time() - t2]), seeds=np.asarray(seeds), **extra)
    return str(fn)


def draws(n_tubes, G, seed=1, lo=None, hi=None, accept=None, fold_q=None):
    """The round's mouths: n_tubes tubes (Sobol over the tube's numbers), each with G settings (Sobol over the
    settings; each a fold shape from fold_q, the library by default). lo, hi: the round's box (the prior's by
    default); accept(theta) -> bool mask: the round's region inside it (truncation)."""
    from scipy.stats import qmc
    lo = B.LO.copy() if lo is None else np.asarray(lo, float)
    hi = B.HI.copy() if hi is None else np.asarray(hi, float)
    if fold_q is None:
        fold_q = np.array([r["q"] for r in B.lib_index()])
    rng = np.random.default_rng(seed)
    st = qmc.Sobol(len(B.NAMES) - 4, scramble=True, seed=seed)
    out = []
    while len(out) < n_tubes * G:
        u = st.random(4096)
        th = np.zeros((len(u), len(B.NAMES)))
        th[:, B.I_TUBE] = lo[B.I_TUBE] + u[:, :12] * (hi[B.I_TUBE] - lo[B.I_TUBE])
        th[:, B.I_SET] = lo[B.I_SET] + u[:, 12:] * (hi[B.I_SET] - lo[B.I_SET])
        th[:, B.I_FOLD] = fold_q[rng.integers(len(fold_q), size=len(u))]
        if accept is not None:
            th = th[accept(th)]
        out.extend(list(th))
    out = np.array(out[:n_tubes * G])
    tubes = []
    for i in range(n_tubes):
        grp = out[i * G:(i + 1) * G].copy()
        grp[:, B.I_TUBE] = grp[0, B.I_TUBE]         # the batch shares its first draw's tube
        tubes.append(grp)
    return tubes


def sims(tag, level, n_tubes, G, workers=4, seed=1, draws_file=None, chains=1):
    """Make the round's box sounds (draws from draws_file, an .npy of (n_tubes, G, 26), or the prior)."""
    import multiprocessing as mp
    (SCR / tag).mkdir(parents=True, exist_ok=True)
    n_tubes, G = int(n_tubes), int(G)
    if draws_file:
        groups = list(np.load(draws_file))
    else:
        groups = draws(n_tubes, G, seed=int(seed))
    np.save(SCR / tag / "draws.npy", np.array(groups))
    tasks = [(tag, int(level), i, g[0, B.I_TUBE], g, [int(seed) * 1000003 + i * 97 + j for j in range(len(g))],
              int(chains)) for i, g in enumerate(groups)]
    todo = [t for t in tasks if not (SCR / tag / f"b{t[2]:05d}.npz").exists()]
    t0 = time.time()
    print(f"{tag}: {len(todo)} of {len(tasks)} batches to make, level {level}", flush=True)
    with mp.get_context("spawn").Pool(int(workers), maxtasksperchild=40) as pool:
        for k, _ in enumerate(pool.imap_unordered(_task, todo, chunksize=1)):
            if (k + 1) % 10 == 0 or k + 1 == len(todo):
                el = time.time() - t0
                print(f"{tag}: {k + 1}/{len(todo)} batches, {el / 60:.1f} min, ~{el / (k + 1) * (len(todo) - k - 1) / 60:.0f} "
                      f"min left", flush=True)


def load(tag):
    """Every batch of a round: theta (N, 26), x (N, F), swing (N), ok (N)."""
    T, X, S, O = [], [], [], []
    for fn in sorted((SCR / tag).glob("b*.npz")):
        z = np.load(fn)
        if z["x"].shape[1] == 1:
            continue
        T.append(z["theta"]); X.append(z["x"]); S.append(z["swing"]); O.append(z["ok"])
    return np.concatenate(T), np.concatenate(X), np.concatenate(S), np.concatenate(O)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
