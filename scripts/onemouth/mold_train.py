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


def tex_use():
    """The texture measures a gel reads: those his chain lets through (docs/MOLD_DIAGNOSIS.md)."""
    import mold_texture as T
    return np.array([n not in ("ap_6-8k", "ap_8-12k", "vo_6-8k", "vo_8-12k") for n in T.NAMES])


def dataset(tags, tex=False):
    """The rounds' good sounds (finite, not broken): theta, x, the split (0 train, 1 validation, 2 fake) by batch.
    With tex (01-01, the second pilot), x carries each hearing's texture measures after the reader's numbers (the
    ones his chain lets through), and a sound the texture cannot read is left out."""
    T, X, P = [], [], []
    use = tex_use() if tex else None
    for tag in tags.split(","):
        files = sorted((B.SCR / tag).glob("b*.npz"))
        u = np.random.default_rng(zlib.crc32(tag.encode())).random(len(files))
        for fn, uu in zip(files, u):
            z = np.load(fn)
            if z["x"].shape[1] == 1:
                continue
            x = z["x"]
            if tex:
                if "tex" not in z.files:
                    continue
                x = np.c_[x, z["tex"][:, use]]
            ok = z["ok"] & np.all(np.isfinite(x), 1)
            sp = 2 if uu < FAKE else (1 if uu < FAKE + VAL else 0)
            T.append(z["theta"][ok]); X.append(x[ok])
            P.append(np.full(int(ok.sum()), sp))
            if sp == 0 and "xk" in z.files:          # the extra hearings (training only; checks use the first)
                for k in range(z["xk"].shape[1]):
                    xk = z["xk"][:, k]
                    if tex:
                        xk = np.c_[xk, z["texk"][:, k][:, use]]
                    okk = z["ok"] & np.all(np.isfinite(xk), 1)
                    T.append(z["theta"][okk]); X.append(xk[okk]); P.append(np.zeros(int(okk.sum()), int))
    return np.concatenate(T), np.concatenate(X).astype(np.float64), np.concatenate(P)


def is_tex(g):
    return str(g.get("feats", "")).endswith("_tex")


def his_x(g):
    """His ũ as the gel reads it: the reader's numbers, and with a texture gel his texture measures too."""
    import mold_gel as G
    x = G.his_features().astype(np.float64)
    if is_tex(g):
        import mold_texture as T
        x = np.r_[x, T.measure(T.his_span())[1][tex_use()]]
    return x[None]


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
    pitch-free measures (mold_gel.derived, standardized) ahead of the raw numbers' map. With feats "..._tex" the
    texture measures (after the reader's numbers in X) go in too, standardized, ahead of everything."""
    X = np.asarray(X, float)
    if is_tex(g):
        nf = len(g["mu"])
        TX = (X[:, nf:] - g["tmu"]) / g["tsd"]
        X = X[:, :nf]
        g2 = dict(g); g2["feats"] = g["feats"][:-4]
        return np.c_[TX, gz(g2, X)]
    Z = (np.asarray(X, float) - g["mu"]) / g["sd"]
    R = (Z - g["pm"]) @ g["pW"]
    if g.get("feats") == "derived":
        import mold_gel as G
        D = (G.derived(X) - g["dmu"]) / g["dsd"]
        return np.c_[D, R]
    if g.get("feats") in ("measures", "measures_hi"):
        import mold_hm as HMM
        D = (HMM.measures(np.asarray(X, float), high=g["feats"] == "measures_hi")[1] - g["dmu"]) / g["dsd"]
        return np.c_[D, R]
    return R


def train(name, tags, cols="all", epochs=600, threads=4, hidden=64, transforms=5, emb=48, pca=96, emb_hidden=128,
          lr=5e-4, patience=30, batch=128, lo=None, hi=None, seed=0, model="nsf", wd=0.0, emb_layers=2, comps=5,
          feats="raw", balance=0.0, init=None):
    torch = _torch(threads)
    torch.manual_seed(int(seed))
    from sbi.inference import DirectPosterior
    from sbi.neural_nets import posterior_nn
    from sbi.neural_nets.embedding_nets import FCEmbedding
    from sbi.utils import BoxUniform
    cl = columns(cols)
    TEXG = str(feats).endswith("_tex")
    T, X, P = dataset(tags, tex=TEXG)
    T = T[:, cl]
    tr = P == 0
    g = dict(feats=str(feats))
    if TEXG:                                 # the texture measures: their own standardization, the rest as before
        import mold_gel as G0
        nf = G0.features_names() if isinstance(G0.features_names(), int) else len(G0.features_names())
        TXx = X[:, nf:]
        g["tmu"], g["tsd"] = TXx[tr].mean(0), TXx[tr].std(0)
        g["tsd"][g["tsd"] < 1e-9] = 1.0
        X = X[:, :nf]
        feats = str(feats)[:-4]
    mu, sd = X[tr].mean(0), X[tr].std(0)
    sd[sd < 1e-6] = 1.0
    g.update(mu=mu, sd=sd)
    g["pm"], g["pW"], pvar = _pca((X[tr] - mu) / sd, int(pca))
    g0 = None
    if init:                       # fine-tuning (12-31, the levels: pre-trained on the coarse level's many sounds)
        g0 = load_gel(init)
        assert [int(c) for c in g0["cols"]] == list(cl), "fine-tuning needs the same numbers"
        for k in ("mu", "sd", "pm", "pW", "dmu", "dsd", "feats", "tmu", "tsd"):
            if k in g0:
                g[k] = g0[k]
        feats = g["feats"]
        pvar = float("nan")
    if feats in ("derived", "measures", "measures_hi") and g0 is None:
        import mold_gel as G
        import mold_hm as HMM
        D = G.derived(X[tr]) if feats == "derived" else HMM.measures(X[tr], high=feats == "measures_hi")[1]
        g["dmu"], g["dsd"] = D.mean(0), D.std(0)
        g["dsd"][g["dsd"] < 1e-6] = 1.0
    if TEXG:
        X = np.c_[X, TXx]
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
    if g0 is not None:
        est.load_state_dict(g0["post"].posterior_estimator.state_dict())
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
            lj = est.loss(tt[b], zz[b])
            loss = lj.mean()
            if float(balance) > 0 and len(b) > 1:
                # balanced NPE (Delaunoy et al. 2023): the posterior-to-prior ratio as a classifier between joint and
                # shuffled pairs must be balanced (d_joint + d_marginal = 1 on average): conservative posteriors
                pn = float(prior_nll(lo, hi))
                lm = est.loss(tt[b][torch.randperm(len(b))], zz[b])
                dj = torch.sigmoid(pn - lj); dm = torch.sigmoid(pn - lm)
                loss = loss + float(balance) * (dj.mean() + dm.mean() - 1.0) ** 2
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
    T, X, P = dataset(g["tags"], tex=is_tex(g))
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
    z = gz(g, his_x(g))[0]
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
    T, X, P = dataset(g["tags"], tex=is_tex(g))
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
    z = gz(g, his_x(g))[0]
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


def conformal(name, keep=0.99, n_samp=4000, use="fakes"):
    """The cut, calibrated on sounds the gel never trained on (12-31: the gels are overconfident, so a fixed 99.9 %
    region would throw out true mouths): for each held-out sound, the share of the gel's own samples (given that
    sound) more likely than its true mouth; the cut keeps the region whose share reaches the `keep` quantile of
    those, so that `keep` of the held-out true mouths would have been kept (conformal prediction; for his clip this
    holds only as far as the box can make sounds like his). Returns eps for region(name, eps)."""
    torch = _torch()
    g = load_gel(name)
    T, X, P = dataset(g["tags"], tex=is_tex(g))
    m = (P == 2) if use == "fakes" else (P >= 1)
    T, Z = T[m][:, g["cols"]], gz(g, X[m])
    lev = []
    with torch.no_grad():
        for th, z in zip(T, Z):
            xo = torch.tensor(z, dtype=torch.float32)
            sm = g["post"].sample((int(n_samp),), x=xo, show_progress_bars=False)
            lp = g["post"].log_prob(sm, x=xo, norm_posterior=False).numpy()
            lt = float(g["post"].log_prob(torch.tensor(th[None], dtype=torch.float32), x=xo,
                                          norm_posterior=False).numpy()[0])
            lev.append(float(np.mean(lp > lt)))
    lev = np.sort(np.array(lev))
    k = int(np.ceil(float(keep) * (len(lev) + 1))) - 1          # the conformal quantile
    L = 1.0 if k >= len(lev) else float(lev[k])
    eps = max(1.0 - L, 0.0)
    out = dict(gel=name, keep=float(keep), n=int(len(lev)), level=L, eps=eps,
               lev_quantiles={str(q): float(np.quantile(lev, q)) for q in (0.5, 0.9, 0.95, 0.99)})
    B._merge(f"mold_conformal_{name}.json", out)
    print(json.dumps(out), flush=True)
    return eps


def kept_share(name, eps, n=1 << 15, lo=None, hi=None):
    """The share of the box (lo..hi, the gel's prior by default) inside region(name, eps), by Sobol points."""
    from scipy.stats import qmc
    acc, thr = region(name, eps)
    g = load_gel(name)
    lo = np.asarray(g["lo"] if lo is None else lo, float); hi = np.asarray(g["hi"] if hi is None else hi, float)
    full_lo, full_hi = B.LO.copy(), B.HI.copy()
    full_lo[g["cols"]], full_hi[g["cols"]] = lo, hi
    U = qmc.Sobol(len(B.NAMES), scramble=True, seed=9).random(int(n))
    P_ = full_lo + U * (full_hi - full_lo)
    k = acc(P_)
    return float(np.mean(k)), P_[k]


def marginal_box(name, level=0.999, n_fake=2000, n_his=40000, widen=0.0):
    """The cut (12-31: the joint gels' per-number intervals are calibrated on the fakes, their joint ranking over 22
    numbers is not): each number's central `level` interval from the gel's samples at his clip, widened by `widen`
    of its own width on each side; checked on the fakes (each fake's true number against its own interval). The
    round's region is the box of these intervals."""
    torch = _torch()
    import mold_gel as G
    g = load_gel(name)
    names = [B.NAMES[i] for i in g["cols"]]
    a = (1.0 - float(level)) / 2
    T, X, P = dataset(g["tags"], tex=is_tex(g))
    Tf, Zf = T[P == 2][:, g["cols"]], gz(g, X[P == 2])
    with torch.no_grad():
        z = gz(g, his_x(g))[0]
        sm = g["post"].sample((int(n_his),), x=torch.tensor(z, dtype=torch.float32), show_progress_bars=False).numpy()
        lo, hi = np.quantile(sm, a, axis=0), np.quantile(sm, 1 - a, axis=0)
        w = hi - lo
        lo, hi = np.maximum(lo - widen * w, g["lo"]), np.minimum(hi + widen * w, g["hi"])
        miss = np.zeros((len(Tf), len(names)), bool)
        for j, (th, zf) in enumerate(zip(Tf, Zf)):
            sf = g["post"].sample((int(n_fake),), x=torch.tensor(zf, dtype=torch.float32),
                                  show_progress_bars=False).numpy()
            fl, fh = np.quantile(sf, a, axis=0), np.quantile(sf, 1 - a, axis=0)
            fw = fh - fl
            fl, fh = fl - widen * fw, fh + widen * fw
            miss[j] = (th < fl) | (th > fh)
    share = (hi - lo) / (np.asarray(g["hi"]) - np.asarray(g["lo"]))
    out = dict(gel=name, level=float(level), widen=float(widen), n_fakes=int(len(Tf)),
               volume_share=float(np.prod(share)), fakes_any_outside=float(np.mean(miss.any(1))),
               numbers={n: dict(lo=float(lo[i]), hi=float(hi[i]), share=float(share[i]),
                                fakes_outside=float(miss[:, i].mean())) for i, n in enumerate(names)})
    B._merge(f"mold_mbox_{name}.json", out)
    for n, v in out["numbers"].items():
        print(f"  {n:11s} [{v['lo']:8.3f}, {v['hi']:8.3f}] keeps {v['share']:.2f} | fakes outside {v['fakes_outside']:.3f}")
    print(json.dumps({k: v for k, v in out.items() if k != "numbers"}), flush=True)
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
