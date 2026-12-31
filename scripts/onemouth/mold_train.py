"""The mold's gel trained (the pilot on his ũ): neural posterior estimation (sbi's networks, on the processors).

A fixed linear map compresses the reader's numbers (their principal components on the training sounds: part of the
reader, applied the same to his clip); a small network summarizes them; a neural spline flow gives, for a sound,
every mouth that could have made it and how likely each is.

Splits by batch, never by sound (12-31: a batch's sounds share one tube, so a random split lets the gel memorize
tubes it has seen and still pass validation): training, validation (early stopping) and the fakes (held back
entirely; their true mouths must fall inside the gel's stated regions as often as it says, and never outside the
region a round keeps).

cols: the numbers the gel learns (the rest are averaged over: a gel without them only keeps a wider region). Round
1's gel leaves out the fold shape: the library's 64 shapes are 64 exact values, which a flow turns into spikes.

    python scripts/onemouth/mold_train.py train g1 r1 nofold
    python scripts/onemouth/mold_train.py his g1
"""
import json
import os
import sys
import time
import zlib
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402

OUT = ROOT / "analysis/onemouth"
GELS = B.SCR / "gels"
FAKE, VAL = 0.08, 0.12          # shares of a round's batches held back as fakes, and for validation


def _torch(threads=4):
    import torch
    torch.set_num_threads(int(threads))
    return torch


def columns(spec):
    if spec in (None, "", "all"):
        return list(range(len(B.NAMES)))
    if spec == "nofold":
        return [i for i in range(len(B.NAMES)) if not (B.I_FOLD.start <= i < B.I_FOLD.stop)]
    return [B.NAMES.index(n) for n in spec.split(",")]


def dataset(tags):
    """The rounds' good sounds (finite, not broken): theta, x, the split (0 train, 1 validation, 2 fake) by batch."""
    T, X, P = [], [], []
    for tag in tags.split(","):
        files = sorted((B.SCR / tag).glob("b*.npz"))
        u = np.random.default_rng(zlib.crc32(tag.encode())).random(len(files))
        for fn, uu in zip(files, u):
            z = np.load(fn)
            if z["x"].shape[1] == 1:
                continue
            ok = z["ok"] & np.all(np.isfinite(z["x"]), 1)
            T.append(z["theta"][ok]); X.append(z["x"][ok])
            P.append(np.full(int(ok.sum()), 2 if uu < FAKE else (1 if uu < FAKE + VAL else 0)))
    return np.concatenate(T), np.concatenate(X).astype(np.float64), np.concatenate(P)


def prior_nll(lo, hi):
    return float(np.sum(np.log(np.asarray(hi) - np.asarray(lo))))


def _pca(Z, k):
    m = Z.mean(0)
    U, S, Vt = np.linalg.svd(Z - m, full_matrices=False)
    k = int(min(k, len(S)))
    W = Vt[:k].T / (S[:k] / np.sqrt(len(Z) - 1))
    return m, W, float(np.sum(S[:k] ** 2) / np.sum(S ** 2))


def gz(g, X):
    """Reader numbers -> the gel's input (standardized, then the fixed linear map); with feats "derived", the
    pitch-free measures (mold_gel.derived, standardized) ahead of the raw numbers' map."""
    Z = (np.asarray(X, float) - g["mu"]) / g["sd"]
    R = (Z - g["pm"]) @ g["pW"]
    if g.get("feats") == "derived":
        import mold_gel as G
        D = (G.derived(X) - g["dmu"]) / g["dsd"]
        return np.c_[D, R]
    return R


def train(name, tags, cols="all", epochs=600, threads=4, hidden=64, transforms=5, emb=48, pca=96, emb_hidden=128,
          lr=5e-4, patience=30, batch=128, lo=None, hi=None, seed=0, model="nsf", wd=0.0, emb_layers=2, comps=5,
          feats="raw"):
    torch = _torch(threads)
    torch.manual_seed(int(seed))
    from sbi.inference import DirectPosterior
    from sbi.neural_nets import posterior_nn
    from sbi.neural_nets.embedding_nets import FCEmbedding
    from sbi.utils import BoxUniform
    cl = columns(cols)
    T, X, P = dataset(tags)
    T = T[:, cl]
    tr = P == 0
    mu, sd = X[tr].mean(0), X[tr].std(0)
    sd[sd < 1e-6] = 1.0
    g = dict(mu=mu, sd=sd, feats=str(feats))
    g["pm"], g["pW"], pvar = _pca((X[tr] - mu) / sd, int(pca))
    if feats == "derived":
        import mold_gel as G
        D = G.derived(X[tr])
        g["dmu"], g["dsd"] = D.mean(0), D.std(0)
        g["dsd"][g["dsd"] < 1e-6] = 1.0
    Z = gz(g, X)
    lo = B.LO[cl] if lo is None else np.asarray(lo, float)[cl]
    hi = B.HI[cl] if hi is None else np.asarray(hi, float)[cl]
    prior = BoxUniform(torch.tensor(lo, dtype=torch.float32), torch.tensor(hi, dtype=torch.float32))
    embn = (FCEmbedding(Z.shape[1], int(emb), num_layers=int(emb_layers), num_hiddens=int(emb_hidden))
            if int(emb_layers) > 0 else torch.nn.Identity())
    kw = dict(num_components=int(comps)) if model == "mdn" else dict(num_transforms=int(transforms))
    build = posterior_nn(model=str(model), hidden_features=int(hidden), z_score_x="none",
                         z_score_theta="transform_to_unconstrained", x_dist=prior, embedding_net=embn, **kw)
    tt = torch.tensor(T, dtype=torch.float32); zz = torch.tensor(Z, dtype=torch.float32)
    est = build(tt[tr], zz[tr])
    opt = torch.optim.AdamW(est.parameters(), lr=float(lr), weight_decay=float(wd))
    va = P == 1
    best, best_state, bad, hist = np.inf, None, 0, []
    idx = np.where(tr)[0]
    rng = np.random.default_rng(int(seed))
    t0 = time.time()
    for ep in range(int(epochs)):
        est.train()
        rng.shuffle(idx)
        tl = []
        for i in range(0, len(idx), int(batch)):
            b = idx[i:i + int(batch)]
            opt.zero_grad()
            loss = est.loss(tt[b], zz[b]).mean()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(est.parameters(), 5.0)
            opt.step()
            tl.append(float(loss))
        est.eval()
        with torch.no_grad():
            vl = float(est.loss(tt[va], zz[va]).mean())
        hist.append((float(np.mean(tl)), vl))
        if vl < best - 1e-4:
            best, bad = vl, 0
            best_state = {k: v.clone() for k, v in est.state_dict().items()}
        else:
            bad += 1
            if bad >= int(patience):
                break
    est.load_state_dict(best_state)
    est.eval()
    post = DirectPosterior(posterior_estimator=est, prior=prior)
    GELS.mkdir(parents=True, exist_ok=True)
    g.update(post=post, tags=tags, cols=cl, lo=lo, hi=hi)
    torch.save(g, GELS / f"{name}.pt")
    info = dict(name=name, tags=tags, cols=[B.NAMES[i] for i in cl], n_train=int(tr.sum()), n_val=int(va.sum()),
                n_fake=int((P == 2).sum()), seconds=time.time() - t0, epochs=len(hist),
                best_val=best, prior_nll=prior_nll(lo, hi), pca=int(pca), pca_variance=pvar,
                history=hist[::max(1, len(hist) // 40)])
    info["fakes"] = coverage(name)
    B._merge(f"mold_gel_{name}.json", info)
    print(json.dumps({k: v for k, v in info.items() if k != "history"}, indent=1), flush=True)


def load_gel(name):
    torch = _torch()
    return torch.load(GELS / f"{name}.pt", weights_only=False)


def coverage(name, n_samp=500, eps=1e-3):
    """The fakes (batches never seen in training): each true mouth's HPD level among the gel's own samples (the
    share of samples more likely than it). Calibrated: uniform (inside the 90 % region 90 % of the time). Also how
    many fall outside the region a round keeps (below the eps quantile of the samples' densities): must be ~none."""
    torch = _torch()
    g = load_gel(name)
    T, X, P = dataset(g["tags"])
    T, X = T[P == 2][:, g["cols"]], X[P == 2]
    Z = gz(g, X)
    lev, outside, err, spr = [], 0, [], []
    rng_ = np.asarray(g["hi"]) - np.asarray(g["lo"])
    for th, z in zip(T, Z):
        xo = torch.tensor(z, dtype=torch.float32)
        s = g["post"].sample((n_samp,), x=xo, show_progress_bars=False)
        lp = g["post"].log_prob(s, x=xo, norm_posterior=False).numpy()
        lt = float(g["post"].log_prob(torch.tensor(th[None], dtype=torch.float32), x=xo,
                                      norm_posterior=False).numpy()[0])
        lev.append(float(np.mean(lp > lt)))
        outside += int(lt < np.quantile(lp, eps))
        sn = s.numpy()
        err.append((np.median(sn, 0) - th) / rng_); spr.append(sn.std(0) / rng_)
    lev, err, spr = np.array(lev), np.array(err), np.array(spr)
    names = [B.NAMES[i] for i in g["cols"]]
    return dict(n=len(lev), inside_50=float(np.mean(lev < 0.5)), inside_90=float(np.mean(lev < 0.9)),
                inside_99=float(np.mean(lev < 0.99)), outside_kept_region=int(outside), eps=eps,
                per_number={nm: dict(rms_err_of_range=float(np.sqrt(np.mean(err[:, i] ** 2))),
                                     spread_of_range=float(np.mean(spr[:, i]))) for i, nm in enumerate(names)})


def his(name, n=20000, wave=None):
    """His ũ poured in: the gel's samples of every mouth his ũ allows; each number's middle, 90 % range and spread
    against its range (near 0.29: not set by his ũ). And can the box hold him: his reader numbers against the
    box's own, in the gel's input units."""
    import mold_gel as G
    torch = _torch()
    g = load_gel(name)
    z = gz(g, G.his_features().astype(np.float64)[None])[0]
    xo = torch.tensor(z, dtype=torch.float32)
    s = g["post"].sample((int(n),), x=xo, show_progress_bars=False).numpy()
    n_all = len(s)
    if wave:                                  # only mouths inside the last wave's region (the truncated prior)
        import mold_hm as HMW
        full = np.tile(B.d7_theta(), (len(s), 1)); full[:, g["cols"]] = s
        s = s[HMW.load_wave(wave)(full)]
    lp = g["post"].log_prob(torch.tensor(s, dtype=torch.float32), x=xo, norm_posterior=False).numpy()
    np.savez(GELS / f"{name}_his.npz", s=s, lp=lp, cols=np.array(g["cols"]))
    rng_ = np.asarray(g["hi"]) - np.asarray(g["lo"])
    res = {B.NAMES[c]: dict(mid=float(np.median(s[:, i])), q05=float(np.quantile(s[:, i], 0.05)),
                            q95=float(np.quantile(s[:, i], 0.95)), spread_of_range=float(s[:, i].std() / rng_[i]))
           for i, c in enumerate(g["cols"])}
    T, X, P = dataset(g["tags"])
    Zt = gz(g, X)
    d_box = np.sqrt(np.mean(Zt ** 2, 1)); d_his = float(np.sqrt(np.mean(z ** 2)))
    near = np.sqrt(np.mean((Zt - z) ** 2, 1))
    pick = np.random.default_rng(1).choice(len(Zt), min(200, len(Zt)), replace=False)
    nn_box = [float(np.min(np.sqrt(np.mean((np.delete(Zt, i, 0) - Zt[i]) ** 2, 1)))) for i in pick]
    hold = dict(his_rms=d_his, box_rms_median=float(np.median(d_box)), box_rms_p95=float(np.quantile(d_box, 0.95)),
                share_of_box_farther=float(np.mean(d_box > d_his)), his_nearest_box=float(near.min()),
                box_nearest_box_median=float(np.median(nn_box)), box_nearest_box_p95=float(np.quantile(nn_box, 0.95)))
    out = dict(gel=name, wave=wave, kept_of_samples=float(len(s) / n_all), numbers=res, box_holds_him=hold)
    B._merge(f"mold_his_{name}.json", out)
    print(json.dumps(out, indent=1), flush=True)


def region(name, eps=1e-4):
    """The region a round keeps: every mouth (in the gel's numbers) at least as likely, given his ũ, as the least
    likely eps of the gel's samples for him. Returns accept(theta_full) and the threshold."""
    torch = _torch()
    import mold_gel as G
    g = load_gel(name)
    d = np.load(GELS / f"{name}_his.npz")
    thr = float(np.quantile(d["lp"], float(eps)))
    z = gz(g, G.his_features().astype(np.float64)[None])[0]
    xo = torch.tensor(z, dtype=torch.float32)
    cl = g["cols"]

    def accept(theta):
        th = torch.tensor(np.asarray(theta)[:, cl], dtype=torch.float32)
        out = np.zeros(len(th), bool)
        with torch.no_grad():
            for i in range(0, len(th), 8192):
                out[i:i + 8192] = g["post"].log_prob(th[i:i + 8192], x=xo, norm_posterior=False).numpy() >= thr
        return out
    return accept, thr


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
