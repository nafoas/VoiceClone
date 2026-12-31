"""The mold's gel trained (the pilot on his ũ): neural posterior estimation (the sbi toolkit, on the processors).

A learned summary of the reader's numbers (a 3-layer network to 64 numbers) feeds a neural spline flow: given a
sound, every mouth that could have made it and how likely each is. Trained on the round's box sounds; checked on
box sounds held back from training (fakes with known mouths): their true mouth must fall inside the gel's stated
regions as often as it says (inside its 90 % region 9 times in 10), and never outside the region a round keeps.

    python scripts/onemouth/mold_train.py train g1 r1           # train gel g1 on round r1's sounds
    python scripts/onemouth/mold_train.py his g1                # his ũ poured in: the mold's answer from g1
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
import mold_run as RN  # noqa: E402

OUT = ROOT / "analysis/onemouth"
GELS = B.SCR / "gels"
HOLD = 0.08                     # the fraction of each round held back as fakes


def _torch(threads=4):
    import torch
    torch.set_num_threads(int(threads))
    return torch


def dataset(tags):
    """The rounds' good sounds (finite, not broken): theta, x, and which were held back (by batch, so a held-back
    sound's tube was never seen in training)."""
    T, X, H = [], [], []
    for tag in tags.split(","):
        files = sorted((B.SCR / tag).glob("b*.npz"))
        import zlib
        rng = np.random.default_rng(zlib.crc32(tag.encode()))
        hold = rng.random(len(files)) < HOLD
        for fn, h in zip(files, hold):
            z = np.load(fn)
            if z["x"].shape[1] == 1:
                continue
            ok = z["ok"] & np.all(np.isfinite(z["x"]), 1)
            T.append(z["theta"][ok]); X.append(z["x"][ok]); H.append(np.full(int(ok.sum()), bool(h)))
    return np.concatenate(T), np.concatenate(X).astype(np.float64), np.concatenate(H)


def train(name, tags, epochs=400, threads=4, hidden=128, transforms=5, emb=64, lo=None, hi=None):
    torch = _torch(threads)
    from sbi.inference import NPE
    from sbi.neural_nets import posterior_nn
    from sbi.neural_nets.embedding_nets import FCEmbedding
    from sbi.utils import BoxUniform
    T, X, H = dataset(tags)
    mu, sd = X[~H].mean(0), X[~H].std(0)
    sd[sd < 1e-6] = 1.0
    Z = (X - mu) / sd
    lo = B.LO if lo is None else np.asarray(lo, float)
    hi = B.HI if hi is None else np.asarray(hi, float)
    prior = BoxUniform(torch.tensor(lo, dtype=torch.float32), torch.tensor(hi, dtype=torch.float32))
    net = posterior_nn(model="nsf", hidden_features=int(hidden), num_transforms=int(transforms), z_score_x="none",
                       z_score_theta="independent",
                       embedding_net=FCEmbedding(Z.shape[1], int(emb), num_layers=3, num_hiddens=256))
    inf = NPE(prior=prior, density_estimator=net)
    th = torch.tensor(T[~H], dtype=torch.float32); xx = torch.tensor(Z[~H], dtype=torch.float32)
    inf.append_simulations(th, xx)
    t0 = time.time()
    est = inf.train(max_num_epochs=int(epochs), stop_after_epochs=25, validation_fraction=0.12,
                    training_batch_size=128, learning_rate=5e-4, show_train_summary=False)
    secs = time.time() - t0
    post = inf.build_posterior(est)
    GELS.mkdir(parents=True, exist_ok=True)
    torch.save(dict(post=post, mu=mu, sd=sd, tags=tags, lo=lo, hi=hi), GELS / f"{name}.pt")
    info = dict(name=name, tags=tags, n_train=int((~H).sum()), n_held=int(H.sum()), seconds=secs,
                epochs=int(inf.summary["epochs_trained"][-1]) if "epochs_trained" in inf.summary else None,
                best_val=float(inf.summary["best_validation_loss"][-1]) if "best_validation_loss" in inf.summary
                else None)
    info["fakes"] = coverage(name, tags)
    B._merge(f"mold_gel_{name}.json", info)
    print(json.dumps(info, indent=1), flush=True)


def load_gel(name):
    torch = _torch()
    return torch.load(GELS / f"{name}.pt", weights_only=False)


def coverage(name, tags, n_samp=400, eps=1e-4):
    """The held-back fakes: for each, the share of the gel's own samples more likely than its true mouth (its true
    mouth's HPD level). Calibrated: these levels are uniform (inside the 90 % region 90 % of the time). And how
    many fall outside the region a round would keep (the eps HPD threshold): must be none."""
    torch = _torch()
    g = load_gel(name)
    T, X, H = dataset(tags)
    T, X = T[H], X[H]
    Z = (X - g["mu"]) / g["sd"]
    levels, outside = [], 0
    marg = []
    for th, z in zip(T, Z):
        xo = torch.tensor(z, dtype=torch.float32)
        s = g["post"].sample((n_samp,), x=xo, show_progress_bars=False)
        lp = g["post"].log_prob(s, x=xo, norm_posterior=False).numpy()
        lt = float(g["post"].log_prob(torch.tensor(th[None], dtype=torch.float32), x=xo, norm_posterior=False).numpy()[0])
        levels.append(float(np.mean(lp > lt)))
        outside += int(lt < np.quantile(lp, eps)) if n_samp * eps >= 1 else int(lt < lp.min())
        sn = s.numpy()
        marg.append(((sn.mean(0) - th) / (B.HI - B.LO), sn.std(0) / (B.HI - B.LO)))
    levels = np.array(levels)
    err = np.array([m[0] for m in marg]); spr = np.array([m[1] for m in marg])
    return dict(n=len(levels), inside_50=float(np.mean(levels < 0.5)), inside_90=float(np.mean(levels < 0.9)),
                inside_99=float(np.mean(levels < 0.99)), outside_kept_region=int(outside),
                per_number=dict(zip(B.NAMES, [dict(rms_err_of_range=float(np.sqrt(np.mean(err[:, i] ** 2))),
                                                   spread_of_range=float(np.mean(spr[:, i])))
                                              for i in range(len(B.NAMES))])))


def his(name, n=20000):
    """His ũ poured in: the gel's samples of every mouth his ũ allows, each number's middle and spread against its
    range (a spread near 0.29 of the range: not set by his ũ, the prior's own)."""
    import mold_gel as G
    torch = _torch()
    g = load_gel(name)
    z = (G.his_features().astype(np.float64) - g["mu"]) / g["sd"]
    xo = torch.tensor(z, dtype=torch.float32)
    s = g["post"].sample((int(n),), x=xo, show_progress_bars=False).numpy()
    lp = g["post"].log_prob(torch.tensor(s, dtype=torch.float32), x=xo, norm_posterior=False).numpy()
    np.savez(GELS / f"{name}_his.npz", s=s, lp=lp)
    rng_ = B.HI - B.LO
    res = {nm: dict(mid=float(np.median(s[:, i])), q05=float(np.quantile(s[:, i], 0.05)),
                    q95=float(np.quantile(s[:, i], 0.95)), spread_of_range=float(s[:, i].std() / rng_[i]))
           for i, nm in enumerate(B.NAMES)}
    # can the box hold him? his reader's numbers against the round's: the share of box sounds farther from the
    # round's centre than he is (in the training set's own standardized units)
    T, X, H = dataset(g["tags"])
    Zt = (X - g["mu"]) / g["sd"]
    d_his = float(np.sqrt(np.mean(z ** 2)))
    d_box = np.sqrt(np.mean(Zt ** 2, 1))
    hold = dict(his_rms_z=d_his, box_rms_z_median=float(np.median(d_box)),
                share_of_box_farther=float(np.mean(d_box > d_his)),
                nearest_box_rms_z=float(np.min(np.sqrt(np.mean((Zt - z) ** 2, 1)))),
                nearest_box_between_median=float(np.median([np.min(np.sqrt(np.mean((Zt[np.arange(len(Zt)) != i] - Zt[i]) ** 2, 1)))
                                                            for i in np.random.default_rng(1).choice(len(Zt), min(50, len(Zt)), replace=False)])))
    out = dict(gel=name, numbers=res, box_holds_him=hold)
    B._merge(f"mold_his_{name}.json", out)
    print(json.dumps(out, indent=1), flush=True)


def region(name, eps=1e-4, n=20000):
    """The region a round keeps: every mouth at least as likely, given his ũ, as the least likely eps of the gel's
    samples (truncated posterior estimation); widened later by the level's measured error. Returns accept(theta)."""
    torch = _torch()
    g = load_gel(name)
    d = np.load(GELS / f"{name}_his.npz")
    thr = float(np.quantile(d["lp"], eps))
    import mold_gel as G
    z = (G.his_features().astype(np.float64) - g["mu"]) / g["sd"]
    xo = torch.tensor(z, dtype=torch.float32)

    def accept(theta):
        th = torch.tensor(np.asarray(theta), dtype=torch.float32)
        out = np.zeros(len(th), bool)
        for i in range(0, len(th), 4096):
            out[i:i + 4096] = g["post"].log_prob(th[i:i + 4096], x=xo, norm_posterior=False).numpy() >= thr
        return out
    return accept, thr


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
