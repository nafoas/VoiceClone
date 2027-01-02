"""The second pilot's gel: the views kept whole (mold_views), each read by its own network (docs/MOLD_PILOT2.md,
"The gel's new eyes"; Da Boss 01-01 "Rebuild").

The method (docs/MOLD_PLAN.md): the gel learns from the box's own sounds which details of a sound give away which
details of a mouth, from the whole sound, not from measures we chose; his clip is poured in once. Here:
- the views are only scaled, never squeezed (no principal components): the cycles as they are (each band already at
  its own scale), the fine spectrum less its mean shape, the rest per number;
- a small convolution network reads the cycles (the bands as its channels, cycles by points as its picture), another
  the fine spectrum; the sequences, levels and movement go in directly; one learned summary joins them;
- the flow (a neural spline flow, sbi) gives every mouth that could have made the sound, and how likely each is.

Splits by batch, as mold_train (a batch shares its tube): training, validation, fakes (held back entirely; their true
mouths must fall in the gel's regions as often as it says).

    python scripts/onemouth/mold_gelv.py train NAME TAGS [COLS [KIND]]   # e.g. gv1 p2r1 nofold views|old
    python scripts/onemouth/mold_gelv.py fakes NAME                   # coverage, and how much each number is pinned
    python scripts/onemouth/mold_gelv.py his NAME                     # his ũ poured in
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
import mold_train as TR  # noqa: E402

OUT = ROOT / "analysis/onemouth"
GELS = B.SCR / "gels"


def fill_views(X):
    """The views of sounds whose cycles the ruler cannot read (02 Jan, before any gel was trained on round 1): the
    cycles, their mask and the sequences empty (zeros: the mask says no cycle), the levels zero with k/K = 0, and the
    fine spectrum and the movement from the reader's own numbers (identical to what views() takes from them). A
    fixed rule on the sound alone, so the gel may learn from every sound the box made."""
    import mold_views as MV
    lay, _ = MV.layout()
    nv = max(b for _, b in lay.values())
    X = np.asarray(X, np.float32)
    V = np.zeros((len(X), nv), np.float32)
    for i, x in enumerate(X):
        sp, mv = MV.split_reader(x)
        V[i, lay["spec"][0]:lay["spec"][1]] = sp
        V[i, lay["move"][0]:lay["move"][1]] = mv
    return V


def dataset(tags, with_x=False, readable_only=False, train_frac=1.0):
    """The rounds' sounds with views: theta, V (flat views), split (0 train, 1 validation, 2 fake) by batch (the
    same split as mold_train's), and with_x the old reader's numbers for the same hearings (for the comparison)."""
    T, V, P, X = [], [], [], []
    global LAST_IDS
    ids = []                                          # (round, batch) of each row, for subsets (round 2's in-cut)
    for tag in tags.split(","):
        files = sorted((B.SCR / tag).glob("b*.npz"))
        u = np.random.default_rng(zlib.crc32(tag.encode())).random(len(files))
        for fn, uu in zip(files, u):
            z = np.load(fn)
            if "views" not in z.files or z["x"].shape[1] == 1:
                continue
            sp = 2 if uu < TR.FAKE else (1 if uu < TR.FAKE + TR.VAL else 0)
            if sp == 0 and float(train_frac) < 1.0 and \
                    np.random.default_rng(zlib.crc32(fn.name.encode()) + 7).random() >= float(train_frac):
                continue                             # (the seal's half-sounds check: a fixed share of training batches)
            hs = [(z["views"], z["x"])]
            if sp == 0 and "viewsk" in z.files:      # the extra hearings: training only
                hs += [(z["viewsk"][:, k], z["xk"][:, k]) for k in range(z["viewsk"].shape[1])]
            for v, x in hs:
                v = v.astype(np.float32)
                rd = np.all(np.isfinite(v), 1)
                if not readable_only:
                    nr = ~rd & np.all(np.isfinite(x), 1) & z["ok"]
                    if nr.any():
                        v[nr] = fill_views(x[nr])
                ok = z["ok"] & np.all(np.isfinite(v), 1) & np.all(np.isfinite(x), 1)
                T.append(z["theta"][ok]); V.append(v[ok].astype(np.float32)); P.append(np.full(int(ok.sum()), sp))
                X.append(x[ok].astype(np.float32))
                ids += [(tag, int(fn.stem[1:]))] * int(ok.sum())
    LAST_IDS = ids
    T, V, P = np.concatenate(T), np.concatenate(V), np.concatenate(P)
    return (T, V, P, np.concatenate(X)) if with_x else (T, V, P)


def scaler(V, tr):
    """The views' scaling, from the training sounds: cycles as they are; the spectrum less its mean shape, over one
    spread; every other number by its own mean and spread (clipped at 6 spreads)."""
    import mold_views as MV
    lay, _ = MV.layout()
    mu = np.zeros(V.shape[1], np.float32); sd = np.ones(V.shape[1], np.float32)
    a, b = lay["spec"]
    mu[a:b] = V[tr, a:b].mean(0); sd[a:b] = float(V[tr, a:b].std())
    for k in ("seq", "levels", "move"):
        a, b = lay[k]
        mu[a:b] = V[tr, a:b].mean(0); s = V[tr, a:b].std(0); s[s < 1e-6] = 1.0; sd[a:b] = s
    return mu, sd


def scale(g, V):
    Z = (np.asarray(V, np.float32) - g["vmu"]) / g["vsd"]
    return np.clip(Z, -6.0, 6.0)


import torch  # noqa: E402
import torch.nn as nn  # noqa: E402


class ViewsNet(nn.Module):
    """The gel's eyes' network: one part per view, joined (at module level, so a saved gel loads)."""

    def __init__(self, emb=64, drop=0.0):
        super().__init__()
        self.drop = float(drop)                         # 02 Jan: dropout on the summaries (0: as before)
        import mold_views as MV
        lay, shp = MV.layout()
        nb, k, n = shp
        self.lay = {kk: (int(a), int(b)) for kk, (a, b) in lay.items()}
        self.shp = tuple(int(q) for q in shp)
        self.cyc = nn.Sequential(                       # the cycles: bands (and the mask) as channels, cycles x points
            nn.Conv2d(nb, 16, (3, 5), padding=(1, 2)), nn.GELU(), nn.MaxPool2d((1, 2)),
            nn.Conv2d(16, 32, (3, 5), padding=(1, 2)), nn.GELU(), nn.MaxPool2d((2, 2)),
            nn.Conv2d(32, 32, (3, 3), padding=1), nn.GELU(), nn.MaxPool2d((2, 2)),
            nn.Conv2d(32, 32, (3, 3), padding=1), nn.GELU(),
            nn.AdaptiveAvgPool2d((3, 6)), nn.Flatten(), nn.Linear(32 * 18, 64), nn.GELU())
        self.spec = nn.Sequential(                      # the fine spectrum
            nn.Conv1d(1, 16, 7, padding=3), nn.GELU(), nn.MaxPool1d(2),
            nn.Conv1d(16, 32, 7, padding=3), nn.GELU(), nn.MaxPool1d(2),
            nn.Conv1d(32, 32, 5, padding=2), nn.GELU(), nn.AdaptiveAvgPool1d(16), nn.Flatten(),
            nn.Linear(32 * 16, 48), nn.GELU())
        nr = sum(lay[kk][1] - lay[kk][0] for kk in ("seq", "levels", "move"))
        self.rest = nn.Sequential(nn.Linear(nr, 96), nn.GELU(), nn.Linear(96, 48), nn.GELU())
        self.join = nn.Sequential(nn.Linear(64 + 48 + 48, 128), nn.GELU(), nn.Linear(128, int(emb)))

    def forward(self, x):
        L = self.lay
        c = x[:, L["cycles"][0]:L["cycles"][1]].reshape(-1, *self.shp)
        s = x[:, L["spec"][0]:L["spec"][1]].unsqueeze(1)
        r = torch.cat([x[:, L[kk][0]:L[kk][1]] for kk in ("seq", "levels", "move")], 1)
        h = torch.cat([self.cyc(c), self.spec(s), self.rest(r)], 1)
        d = getattr(self, "drop", 0.0)
        if d > 0:
            h = nn.functional.dropout(h, p=d, training=self.training)
        return self.join(h)


def views_net(emb=64, drop=0.0):
    return ViewsNet(int(emb), float(drop))


def gel_input(g, V, X):
    """The gel's input for sounds with views V and the old reader's numbers X: the views scaled (kind "views"), or,
    for the comparison, the first pilot's kind (kind "old": the reader's numbers standardized and squeezed to their
    first principal components, as g3)."""
    if g["kind"] == "views":
        return scale(g, V)
    return TR.gz(g, np.asarray(X, float)).astype(np.float32)


def train(name, tags, cols="nofold", kind="views", epochs=300, threads=4, hidden=64, transforms=5, emb=64, lr=5e-4,
          patience=25, batch=128, seed=0, wd=1e-4, pca=8, train_frac=1.0, drop=0.0):
    """kind "views": the new eyes. kind "old": the first pilot's kind of gel (g3's: 8 principal components of the
    reader, a 2-layer embedding of 48), on exactly the same sounds, for the proof's comparison."""
    torch = TR._torch(int(threads))
    torch.manual_seed(int(seed))
    from sbi.inference import DirectPosterior
    from sbi.neural_nets import posterior_nn
    from sbi.neural_nets.embedding_nets import FCEmbedding
    from sbi.utils import BoxUniform
    cl = TR.columns(cols)
    T, V, P, X = dataset(tags, with_x=True, train_frac=float(train_frac))
    T = T[:, cl]
    tr = P == 0
    g = dict(kind=str(kind), train_frac=float(train_frac))
    if kind == "views":
        g["vmu"], g["vsd"] = scaler(V, tr)
        g["feats"] = "views"
        embn = views_net(int(emb), float(drop))
    else:
        mu, sd = X[tr].mean(0), X[tr].std(0); sd[sd < 1e-9] = 1.0
        g.update(feats="raw", mu=mu, sd=sd)
        g["pm"], g["pW"], _ = TR._pca((X[tr] - mu) / sd, int(pca))
        embn = FCEmbedding(int(pca), 48, num_layers=2, num_hiddens=128)
    Z = gel_input(g, V, X)
    del V, X
    lo, hi = B.LO[cl], B.HI[cl]
    prior = BoxUniform(torch.tensor(lo, dtype=torch.float32), torch.tensor(hi, dtype=torch.float32))
    build = posterior_nn(model="nsf", hidden_features=int(hidden), z_score_x="none",
                         z_score_theta="transform_to_unconstrained", x_dist=prior, embedding_net=embn,
                         num_transforms=int(transforms))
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
            tl.append(float(loss.detach()))
        est.eval()
        with torch.no_grad():
            tv, zv = tt[va], zz[va]
            vl = sum(float(est.loss(tv[i:i + 1024], zv[i:i + 1024]).sum()) for i in range(0, len(tv), 1024))
            vl = float(vl / max(len(tv), 1))
        hist.append((float(np.mean(tl)), vl))
        print(f"{name} epoch {ep + 1}: training {np.mean(tl):.3f}, validation {vl:.3f} (ranges {TR.prior_nll(lo, hi):.3f}), "
              f"{time.time() - t0:.0f} s", flush=True)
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
    info = dict(name=name, kind=str(kind), train_frac=float(train_frac), seed=int(seed), drop=float(drop),
                wd=float(wd), tags=tags, cols=[B.NAMES[i] for i in cl], n_train=int(tr.sum()), n_val=int(va.sum()),
                n_fake=int((P == 2).sum()), seconds=time.time() - t0, epochs=len(hist), best_val=best,
                prior_nll=TR.prior_nll(lo, hi), history=hist)
    B._merge(f"mold_gelv_{name}.json", info)
    print(json.dumps({k: v for k, v in info.items() if k != "history"}, indent=1), flush=True)


def embed(g, Z):
    """The gel's learned summary of sounds Z (its input, scaled): computed once, not once per sample (02 Jan: the
    posterior's own calls run the eyes' network again for every sample)."""
    net = g["post"].posterior_estimator.net
    with torch.no_grad():
        Z = torch.as_tensor(np.asarray(Z, np.float32))
        return torch.cat([net._embedding_net(Z[i:i + 1024]) for i in range(0, len(Z), 1024)])


def fast_sample(g, e, n):
    """n samples of the mouth given one sound's summary e (1, E): the flow's own inverse, as nflows samples."""
    net = g["post"].posterior_estimator.net
    with torch.no_grad():
        noise = net._distribution.sample(int(n), context=e).reshape(int(n), -1)
        s, _ = net._transform.inverse(noise, context=e.repeat(int(n), 1))
    return s


def fast_logp(g, theta, e):
    """log density of mouths theta (n, D) given one sound's summary e (1, E); -inf outside the box."""
    net = g["post"].posterior_estimator.net
    th = torch.as_tensor(np.asarray(theta, np.float32))
    with torch.no_grad():
        out = []
        for i in range(0, len(th), 8192):
            t = th[i:i + 8192]
            noise, lad = net._transform(t, context=e.repeat(len(t), 1))
            out.append(net._distribution.log_prob(noise, context=e.repeat(len(t), 1)) + lad)
        lp = torch.cat(out).numpy()
    lo, hi = np.asarray(g["lo"]), np.asarray(g["hi"])
    inside = np.all((np.asarray(theta) >= lo) & (np.asarray(theta) <= hi), 1)
    return np.where(inside, lp, -np.inf)


def load(name):
    torch = TR._torch()
    return torch.load(GELS / f"{name}.pt", weights_only=False)


LAST_IDS = []


def fakes(name, n_samp=400, tags=None, out=None):
    """The held-back fakes: how often their true mouths fall inside the gel's 50/90/99 % regions (by the rank of
    the true mouth's likelihood among the gel's own samples), and, number by number, how much narrower the gel's
    answer is than the range (its spread over the range's: 0.29 means not pinned at all)."""
    torch = TR._torch()
    g = load(name)
    cl = g["cols"]
    tags = str(tags or g["tags"])
    T, V, P, X = dataset(tags, with_x=True)
    ids = list(LAST_IDS)
    Z = gel_input(g, V, X)
    gel_kind = g["kind"]
    fk = np.where(P == 2)[0]
    ranks, spreads = [], []
    rng_ = np.asarray(g["hi"]) - np.asarray(g["lo"])
    E = embed(g, Z[fk])
    for q, i in enumerate(fk):
        e = E[q:q + 1]
        s = fast_sample(g, e, int(n_samp)).numpy()
        lp_s = fast_logp(g, s, e)
        lp_t = float(fast_logp(g, T[i, cl][None], e)[0])
        ranks.append(float(np.mean(lp_s > lp_t)))
        spreads.append(s.std(0) / rng_)
    ranks = np.array(ranks); spreads = np.array(spreads)
    import mold_views as MV
    lay, _ = MV.layout()
    rd = V[fk, lay["levels"][1] - 1] > 0                    # the fakes whose cycles the ruler reads (his kind)
    res = dict(name=name, kind=gel_kind, n=len(fk), inside_50=float(np.mean(ranks < 0.5)),
               inside_90=float(np.mean(ranks < 0.9)), inside_99=float(np.mean(ranks < 0.99)),
               spread_of_range={B.NAMES[c]: float(np.median(spreads[:, j])) for j, c in enumerate(cl)},
               readable=dict(n=int(rd.sum()), inside_90=float(np.mean(ranks[rd] < 0.9)),
                             spread_of_range={B.NAMES[c]: float(np.median(spreads[rd, j])) for j, c in enumerate(cl)}),
               ranks=ranks.tolist(), readable_mask=rd.tolist(), fake_index=fk.tolist(),
               fake_ids=[ids[i] for i in fk], tags=tags)
    ic, cr = _in_cut(res["fake_ids"], tags)                 # the fakes drawn inside a cut (near him)
    if cr:
        res["in_cut"] = dict(rounds=cr, n=int(ic.sum()), inside_90=float(np.mean(ranks[ic] < 0.9)) if ic.any() else None,
                             spread_of_range={B.NAMES[c]: float(np.median(spreads[ic, j])) for j, c in enumerate(cl)}
                             if ic.any() else None)
    B._merge(out or f"mold_gelv_fakes_{name}.json", res)
    print(f"{name} ({gel_kind}) on {len(fk)} fakes: inside 50 % {res['inside_50']:.2f}, 90 % {res['inside_90']:.2f}, "
          f"99 % {res['inside_99']:.2f}", flush=True)
    print("  each number's spread over its range (0.29: not pinned): " + ", ".join(
        f"{k} {v:.2f}" for k, v in sorted(res["spread_of_range"].items(), key=lambda kv: kv[1])), flush=True)
    return res


def val_loss(name, tags):
    """A gel's held-out loss (mean −log density of the true mouth, nats) on the validation batches of `tags`: to
    compare gels trained on different rounds on the same sounds."""
    g = load(name)
    T, V, P, X = dataset(tags, with_x=True)
    m = P == 1
    Tm, Z = T[m][:, g["cols"]], gel_input(g, V[m], X[m])
    E = embed(g, Z)
    lp = np.array([fast_logp(g, Tm[q:q + 1], E[q:q + 1])[0] for q in range(len(Tm))])
    return float(-np.mean(lp)), int(m.sum())


CUT_ROUNDS = {"p2r2": (1000, 23), "p2r3": (1000, 25)}   # round: (tubes drawn inside the cut, shuffle seed)


def in_cut_mask(tag="p2r2", n_in=None, seed=None):
    """A narrowing round's batches drawn inside the previous gel's cut (the draws were n_in inside then the rest over
    the box, shuffled with rng(seed)): batch index -> True if inside."""
    n0, s0 = CUT_ROUNDS[tag]
    n_in, seed = (n0 if n_in is None else n_in), (s0 if seed is None else seed)
    perm = np.random.default_rng(seed).permutation(len(np.load(B.SCR / f"{tag}_draws.npy")))
    return perm < n_in


def _in_cut(fake_ids, tags):
    """Per fake: True if it came from a narrowing round's in-cut batches."""
    cuts = {t: in_cut_mask(t) for t in tags.split(",") if t in CUT_ROUNDS}
    return np.array([t in cuts and bool(cuts[t][b]) for t, b in fake_ids]), sorted(cuts)


def ens_fakes(names, out, n_samp=400, tags=None):
    """The fake test for gels pooled (an ensemble): each mouth's likelihood the members' average; samples drawn from
    the members in equal shares. Coverage by the true mouth's rank, as fakes()."""
    from scipy.special import logsumexp
    gs = [load(n) for n in names]
    cl = gs[0]["cols"]
    tags = str(tags or gs[0]["tags"])
    T, V, P, X = dataset(tags, with_x=True)
    ids = list(LAST_IDS)
    fk = np.where(P == 2)[0]
    Es = [embed(g, gel_input(g, V[fk], X[fk])) for g in gs]
    K = len(gs)
    rng_ = np.asarray(gs[0]["hi"]) - np.asarray(gs[0]["lo"])
    ranks, spreads = [], []
    for q, i in enumerate(fk):
        es = [E[q:q + 1] for E in Es]
        s = np.concatenate([fast_sample(g, e, int(n_samp) // K + 1).numpy() for g, e in zip(gs, es)])[:int(n_samp)]
        def lp(th):
            return logsumexp(np.stack([fast_logp(g, th, e) for g, e in zip(gs, es)]), 0) - np.log(K)
        lp_s = lp(s); lp_t = float(lp(T[i, cl][None])[0])
        ranks.append(float(np.mean(lp_s > lp_t))); spreads.append(s.std(0) / rng_)
    ranks = np.array(ranks); spreads = np.array(spreads)
    res = dict(names=list(names), n=len(fk), inside_50=float(np.mean(ranks < 0.5)),
               inside_90=float(np.mean(ranks < 0.9)), inside_99=float(np.mean(ranks < 0.99)),
               spread_of_range={B.NAMES[c]: float(np.median(spreads[:, j])) for j, c in enumerate(cl)},
               fake_ids=[ids[i] for i in fk], ranks=ranks.tolist())
    ic, cr = _in_cut(res["fake_ids"], tags)
    if cr:
        res["in_cut"] = dict(rounds=cr, n=int(ic.sum()), inside_90=float(np.mean(ranks[ic] < 0.9)),
                             spread_of_range={B.NAMES[c]: float(np.median(spreads[ic, j])) for j, c in enumerate(cl)})
    B._merge(out, res)
    print(f"{'+'.join(names)} pooled on {len(fk)} fakes: inside 50 % {res['inside_50']:.2f}, 90 % {res['inside_90']:.2f}, "
          f"99 % {res['inside_99']:.2f}", flush=True)
    return res


def ens_val_loss(names, tags):
    """The pooled gels' held-out loss on the validation batches of `tags` (as val_loss)."""
    from scipy.special import logsumexp
    gs = [load(n) for n in names]
    T, V, P, X = dataset(tags, with_x=True)
    m = P == 1
    Tm = T[m][:, gs[0]["cols"]]
    Es = [embed(g, gel_input(g, V[m], X[m])) for g in gs]
    lp = np.array([logsumexp([fast_logp(g, Tm[q:q + 1], E[q:q + 1])[0] for g, E in zip(gs, Es)]) - np.log(len(gs))
                   for q in range(len(Tm))])
    return float(-np.mean(lp)), int(m.sum())


ENSEMBLES = {"gv2e": ["gv2", "gv2s1", "gv2s2", "gv2s3", "gv2s4"],
             "gv3e": ["gv3", "gv3s1", "gv3s2", "gv3s3", "gv3s4"]}


class Pool:
    """Gels pooled (08:20: gv2e, the honest one): every mouth's likelihood the members' average, samples drawn from
    the members in equal shares."""

    def __init__(self, names):
        self.names = list(names)
        self.gs = [load(n) for n in self.names]
        self.cols = self.gs[0]["cols"]
        self.lo, self.hi = self.gs[0]["lo"], self.gs[0]["hi"]

    def embed(self, V, X):
        return [embed(g, gel_input(g, V, X)) for g in self.gs]

    def sample(self, es, n):
        K = len(self.gs)
        s = np.concatenate([fast_sample(g, e, int(n) // K + 1).numpy() for g, e in zip(self.gs, es)])
        return s[np.random.default_rng(0).permutation(len(s))][:int(n)]

    def logp(self, theta, es):
        from scipy.special import logsumexp
        return logsumexp(np.stack([fast_logp(g, theta, e) for g, e in zip(self.gs, es)]), 0) - np.log(len(self.gs))


def pool_his(name, n=40000):
    """His ũ poured into the pooled gels, once: as his(), the samples and their likelihoods saved; and, per member,
    can the box hold him (one hearing per sound: his distance to his nearest box sound in that member's summary,
    ranked among the box sounds' own nearest distances)."""
    import mold_train as TRm
    P_ = Pool(ENSEMBLES[name])
    Vh, Xh = his_views(), TRm.his_x(dict(feats="raw"))
    es = P_.embed(Vh, Xh)
    s = P_.sample(es, n)
    lp = P_.logp(s, es)
    np.savez(GELS / f"{name}_his.npz", s=s, lp=lp, cols=np.array(P_.cols))
    rng_ = np.asarray(P_.hi) - np.asarray(P_.lo)
    res = {B.NAMES[c]: dict(mid=float(np.median(s[:, i])), q05=float(np.quantile(s[:, i], 0.05)),
                            q95=float(np.quantile(s[:, i], 0.95)), spread_of_range=float(s[:, i].std() / rng_[i]))
           for i, c in enumerate(P_.cols)}
    # one hearing per sound, every round the pool learned from
    Vn, Xn = [], []
    for tag in P_.gs[0]["tags"].split(","):
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            if "views" not in z.files or z["x"].shape[1] == 1:
                continue
            v = z["views"].astype(np.float32); x = z["x"]
            rd = np.all(np.isfinite(v), 1); nr = ~rd & np.all(np.isfinite(x), 1) & z["ok"]
            if nr.any():
                v[nr] = fill_views(x[nr])
            ok = z["ok"] & np.all(np.isfinite(v), 1) & np.all(np.isfinite(x), 1)
            Vn.append(v[ok]); Xn.append(x[ok])
    V1, X1 = np.concatenate(Vn), np.concatenate(Xn)
    hold = []
    for g, eh in zip(P_.gs, es):
        E1 = embed(g, gel_input(g, V1, X1)).numpy(); e0 = eh.numpy()[0]
        mu, sd = E1.mean(0), E1.std(0) + 1e-9
        En, ehn = (E1 - mu) / sd, (e0 - mu) / sd
        dh = float(np.sqrt(np.mean((En - ehn) ** 2, 1)).min())
        pick = np.random.default_rng(1).choice(len(En), 400, replace=False)
        nn_ = np.array([np.sort(np.sqrt(np.mean((En - En[i]) ** 2, 1)))[1] for i in pick])
        hold.append(dict(his_nearest=dh, box_nn_p95=float(np.quantile(nn_, 0.95)), his_rank=float(np.mean(nn_ < dh))))
    out = dict(gel=name, members=P_.names, numbers=res, box_holds_him=hold, n_sounds=int(len(V1)))
    B._merge(f"mold_gelv_his_{name}.json", out)
    print(json.dumps(dict(box_holds_him=hold), indent=1), flush=True)
    return out


def pool_conformal(name, keep=0.99, n_samp=4000):
    """As conformal(), for the pooled gels."""
    P_ = Pool(ENSEMBLES[name])
    T, V, P, X = dataset(P_.gs[0]["tags"], with_x=True)
    m = P == 2
    T, V, X = T[m][:, P_.cols], V[m], X[m]
    Es = P_.embed(V, X)
    lev = []
    for q in range(len(T)):
        es = [E[q:q + 1] for E in Es]
        sm = P_.sample(es, n_samp)
        lev.append(float(np.mean(P_.logp(sm, es) > P_.logp(T[q:q + 1], es)[0])))
    lev = np.sort(np.array(lev))
    k = int(np.ceil(float(keep) * (len(lev) + 1))) - 1
    L = 1.0 if k >= len(lev) else float(lev[k])
    eps = max(1.0 - L, 0.0)
    out = dict(gel=name, keep=float(keep), n=int(len(lev)), level=L, eps=eps,
               lev_quantiles={str(q): float(np.quantile(lev, q)) for q in (0.5, 0.9, 0.95, 0.99)})
    B._merge(f"mold_gelv_conformal_{name}.json", out)
    print(json.dumps(out), flush=True)
    return eps


def his_views():
    import mold_texture as T
    import mold_views as MV
    return MV.flat(MV.views(T.his_span()))[None]


def his(name, n=20000):
    """His ũ poured in, once: the gel's samples of every mouth his ũ allows; each number's middle, 90 % range and
    spread over its range. And can the box hold him: his views against the box's own, in the gel's learned
    summary (his distance to the nearest box sounds against the box sounds' own)."""
    torch = TR._torch()
    g = load(name)
    z = gel_input(g, his_views(), TR.his_x(dict(feats="raw")))[0]
    eh_ = embed(g, z[None])
    s = fast_sample(g, eh_, int(n)).numpy()
    lp = fast_logp(g, s, eh_)
    np.savez(GELS / f"{name}_his.npz", s=s, lp=lp, cols=np.array(g["cols"]))
    rng_ = np.asarray(g["hi"]) - np.asarray(g["lo"])
    res = {B.NAMES[c]: dict(mid=float(np.median(s[:, i])), q05=float(np.quantile(s[:, i], 0.05)),
                            q95=float(np.quantile(s[:, i], 0.95)), spread_of_range=float(s[:, i].std() / rng_[i]))
           for i, c in enumerate(g["cols"])}
    # can the box hold him: in the gel's own learned summary of a sound
    T, V, P, X = dataset(g["tags"], with_x=True)
    Zb = gel_input(g, V, X)
    del V, X
    E = embed(g, Zb).numpy()
    eh = eh_.numpy()[0]
    mu, sd = E.mean(0), E.std(0) + 1e-9
    En, eh_n = (E - mu) / sd, (eh - mu) / sd
    d_his = np.sqrt(np.mean((En - eh_n) ** 2, 1))
    pick = np.random.default_rng(1).choice(len(En), min(300, len(En)), replace=False)
    nn_box = [float(np.sort(np.sqrt(np.mean((En - En[i]) ** 2, 1)))[1]) for i in pick]
    hold = dict(his_nearest_box=float(d_his.min()), box_nearest_box_median=float(np.median(nn_box)),
                box_nearest_box_p95=float(np.quantile(nn_box, 0.95)),
                his_rms=float(np.sqrt(np.mean(eh_n ** 2))),
                box_rms_p95=float(np.quantile(np.sqrt(np.mean(En ** 2, 1)), 0.95)))
    out = dict(gel=name, numbers=res, box_holds_him=hold)
    B._merge(f"mold_gelv_his_{name}.json", out)
    print(json.dumps(out, indent=1), flush=True)


def region(name, eps=1e-4):
    """As mold_train.region, for a views gel: every mouth (in the gel's numbers) at least as likely, given his ũ,
    as the least likely eps of the gel's samples for him (from his(name)). Returns accept(theta_full), threshold."""
    torch = TR._torch()
    d = np.load(GELS / f"{name}_his.npz")
    thr = float(np.quantile(d["lp"], float(eps)))
    if name in ENSEMBLES:                              # the pooled gels
        P_ = Pool(ENSEMBLES[name])
        es = P_.embed(his_views(), TR.his_x(dict(feats="raw")))

        def accept(theta):
            return P_.logp(np.asarray(theta)[:, P_.cols], es) >= thr
        return accept, thr
    g = load(name)
    e = embed(g, gel_input(g, his_views(), TR.his_x(dict(feats="raw"))))
    cl = g["cols"]

    def accept(theta):
        return fast_logp(g, np.asarray(theta)[:, cl], e) >= thr
    return accept, thr


def conformal(name, keep=0.99, n_samp=4000):
    """As mold_train.conformal, for a views gel: the cut calibrated on the held-back fakes, so that `keep` of their
    true mouths would have been kept. Returns eps for region(name, eps)."""
    torch = TR._torch()
    g = load(name)
    T, V, P, X = dataset(g["tags"], with_x=True)
    m = P == 2
    T, Z = T[m][:, g["cols"]], gel_input(g, V[m], X[m])
    lev = []
    E = embed(g, Z)
    for q, th in enumerate(T):
        e = E[q:q + 1]
        sm = fast_sample(g, e, int(n_samp)).numpy()
        lp = fast_logp(g, sm, e)
        lt = float(fast_logp(g, th[None], e)[0])
        lev.append(float(np.mean(lp > lt)))
    lev = np.sort(np.array(lev))
    k = int(np.ceil(float(keep) * (len(lev) + 1))) - 1
    L = 1.0 if k >= len(lev) else float(lev[k])
    eps = max(1.0 - L, 0.0)
    out = dict(gel=name, keep=float(keep), n=int(len(lev)), level=L, eps=eps,
               lev_quantiles={str(q): float(np.quantile(lev, q)) for q in (0.5, 0.9, 0.95, 0.99)})
    B._merge(f"mold_gelv_conformal_{name}.json", out)
    print(json.dumps(out), flush=True)
    return eps


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "train":
        train(sys.argv[2], sys.argv[3], *sys.argv[4:6])
    elif cmd == "fakes":
        fakes(sys.argv[2])
    elif cmd == "his":
        his(sys.argv[2])
    elif cmd == "conformal":
        conformal(sys.argv[2], *(float(a) for a in sys.argv[3:4]))
