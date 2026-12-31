"""The mold's throwing out, in waves (history matching; Da Boss 12-31: "throws out redundant sounds and box
combinations that won't go anywhere ... start with a very very broad and low definition sort of sounds, and then
chipping away large chunks before getting more specific").

12-31, the pilot: a gel that learns every number at once needs far more box sounds than a round makes (on round 1's
first ~1,000 sounds it over-fitted and could not beat the ranges alone on unseen tubes); one learned per number is
honest but too weak to throw anything out. History matching is the standard method for expensive simulators: for
each robust measure of the sound, a fast stand-in (an emulator) predicts it from the mouth's numbers; a mouth is
ruled out only where his clip's measure lies more than 3 combined error bars from the prediction, the bars being
the emulator's own measured error (on batches it never saw), his chain's noise (the same mouth heard 8 times), the
coarse level's error (level 2 against level 3 on the same mouth) and a margin for what the box may be missing. Each
wave's sounds are made only in what is left; the gel proper then works inside it.

The measures (mold_gel's reader and its pitch-free measures; voiced sounds only, plus whether it is voiced): the
pitch and its movement; the envelope at 12 frequencies (the mouth's resonances); the harmonics over the breath at 6;
each band's cycle-to-cycle unsteadiness, jitter, shimmer; how 4 bands change across the ũ.

    python scripts/onemouth/mold_hm.py noise                  # his chain's noise and level 2's error, on D7's mouth
    python scripts/onemouth/mold_hm.py wave w1 r1             # fit the emulators on r1, rule out, report
    python scripts/onemouth/mold_hm.py draws w1 r2 400 6      # wave w1's region -> round r2's draws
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
import mold_gel as G  # noqa: E402

OUT = ROOT / "analysis/onemouth"
HM = B.SCR / "hm"
CUT = 3.0                    # the implausibility a mouth is ruled out beyond (on its second-worst measure)


def _ix():
    nl = len(np.fft.rfftfreq(2048, 1 / G.SR)[(np.fft.rfftfreq(2048, 1 / G.SR) >= 40) & (np.fft.rfftfreq(2048, 1 / G.SR) <= 12000)])
    f0 = slice(nl + 10 * G.NB, nl + 10 * G.NB + 10)
    vo = slice(nl + 10 * G.NB + 10, nl + 10 * G.NB + 20)
    cyc = nl + 10 * G.NB + 20
    return nl, f0, vo, cyc


def measures(X):
    """X (N, reader) -> voiced (N,), M (N, m) and the measures' names."""
    X = np.atleast_2d(np.asarray(X, float))
    nl, f0s, vos, cyc = _ix()
    D = G.derived(X)
    names, cols = [], []
    f0 = X[:, f0s] * 300.0
    vo = X[:, vos]
    fm = np.array([np.median(r[r > 0]) if np.any(r > 0) else 0.0 for r in f0])
    voiced = (np.median(vo, 1) > 0.5) & (fm > 100.0) & (fm < 880.0)
    lf = np.log(np.maximum(f0, 1.0))
    cols.append(np.log(np.maximum(fm, 1.0))); names.append("log pitch")
    cols.append(np.mean(lf[:, -3:], 1) - np.mean(lf[:, :3], 1)); names.append("pitch's change")
    for i in range(0, 40, 3):
        cols.append(D[:, i]); names.append(f"envelope {G.ENV_F[i]:.0f} Hz")
    for i in range(0, 40, 7):
        cols.append(D[:, 80 + i]); names.append(f"harmonics over breath {G.ENV_F[i]:.0f} Hz")
    for j, (a, b) in enumerate(G.STAB):
        cols.append(np.log(X[:, cyc + 2 * G.NCYC + 2 + j] + 0.05)); names.append(f"unsteadiness {a}-{b}")
    cols.append(np.log(X[:, cyc + 2 * G.NCYC] + 0.05)); names.append("jitter")
    cols.append(np.log(X[:, cyc + 2 * G.NCYC + 1] + 0.02)); names.append("shimmer")
    S = X[:, nl:nl + 10 * G.NB].reshape(len(X), 10, G.NB)
    for a, b in ((0, 8), (8, 16), (16, 24), (24, 32)):
        e = 10 * np.log10(np.mean(10 ** (S[:, :, a:b] / 10), 2))
        cols.append(np.mean(e[:, -3:], 1) - np.mean(e[:, :3], 1))
        names.append(f"change {G.BAND_EDGES[a]:.0f}-{G.BAND_EDGES[b]:.0f} Hz")
    return voiced, np.stack(cols, 1), names


DISC = {"log pitch": 0.03, "pitch's change": 0.03, "envelope": 2.0, "harmonics over breath": 3.0, "unsteadiness": 0.3,
        "jitter": 0.4, "shimmer": 0.4, "change": 2.0}


def disc_of(name):
    for k, v in DISC.items():
        if name.startswith(k):
            return v
    return 1.0


def noise(n=8):
    """His chain's noise (the same mouth, D7's, heard n times with fresh noise in the tones, room, background and
    codec) and level 2's error (level 3 against level 2 on it), on every measure."""
    th = B.d7_theta()
    out = {}
    for lev in (2, 3):
        tb = B.Tube(th[B.I_TUBE], lev)
        snd = []
        for i in range(n):
            p, t_a, sw = B.render(tb, th, seed=500 + i)
            snd.append(p)
        F = np.array([G.read(y) for y in G.chain(snd, t_a, seed=900 + lev)])
        v, M, names = measures(F)
        out[lev] = M
    sd = out[2].std(0, ddof=1)
    dl = out[3].mean(0) - out[2].mean(0)
    res = dict(names=names, chain_sd=sd.tolist(), level_err=dl.tolist(), level3_sd=out[3].std(0, ddof=1).tolist())
    HM.mkdir(parents=True, exist_ok=True)
    (HM / "noise.json").write_text(json.dumps(res, indent=1))
    B._merge("mold_hm_noise.json", res)
    for nm, a, b in zip(names, sd, dl):
        print(f"{nm:32s} chain sd {a:7.3f}  level 3 - 2 {b:+7.3f}")


def load_rounds(tags):
    T, X, Gp = [], [], []
    for tag in tags.split(","):
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            if z["x"].shape[1] == 1:
                continue
            ok = z["ok"] & np.all(np.isfinite(z["x"]), 1)
            T.append(z["theta"][ok]); X.append(z["x"][ok])
            Gp.append(np.full(int(ok.sum()), zlib.crc32(f"{tag}/{fn.name}".encode())))
    return np.concatenate(T), np.concatenate(X).astype(np.float64), np.concatenate(Gp)


def wave(name, tags, prev=None, folds=5):
    """Fit the emulators on the rounds' sounds (inside the previous wave's region if prev), measure their error on
    batches they never saw, and rule out. Saves the emulators and the region's test."""
    import pickle
    from sklearn.ensemble import HistGradientBoostingRegressor, HistGradientBoostingClassifier
    from sklearn.model_selection import GroupKFold
    t0 = time.time()
    T, X, Gp = load_rounds(tags)
    if prev:
        keep = load_wave(prev)(T)
        T, X, Gp = T[keep], X[keep], Gp[keep]
    voiced, M, names = measures(X)
    z_voiced, zM, _ = measures(G.his_features()[None])
    zM = zM[0]
    nz = json.loads((HM / "noise.json").read_text())
    assert nz["names"] == names
    obs2 = np.array(nz["chain_sd"]) ** 2 + np.array(nz["level_err"]) ** 2 + np.array([disc_of(n) for n in names]) ** 2
    reg = dict(max_iter=500, learning_rate=0.05, l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
               random_state=0)
    clf = HistGradientBoostingClassifier(**reg).fit(T, voiced)
    gkf = GroupKFold(n_splits=int(folds))
    pv = np.zeros(len(T))
    for a, b in gkf.split(T, voiced, Gp):
        pv[b] = HistGradientBoostingClassifier(**reg).fit(T[a], voiced[a]).predict_proba(T[b])[:, 1]
    ems, em_sd, cv_r2 = [], [], []
    Tv, Mv, Gv = T[voiced], M[voiced], Gp[voiced]
    for k in range(M.shape[1]):
        y = Mv[:, k]
        res = np.zeros(len(y))
        for a, b in gkf.split(Tv, y, Gv):
            res[b] = y[b] - HistGradientBoostingRegressor(**reg).fit(Tv[a], y[a]).predict(Tv[b])
        ems.append(HistGradientBoostingRegressor(**reg).fit(Tv, y))
        em_sd.append(float(np.std(res))); cv_r2.append(float(1 - np.var(res) / np.var(y)))
    em_sd = np.array(em_sd)
    W = dict(name=name, tags=tags, prev=prev, names=names, clf=clf, ems=ems, em_sd=em_sd, obs2=obs2, z=zM,
             cut=CUT, p_voiced_min=0.01)
    HM.mkdir(parents=True, exist_ok=True)
    (HM / f"{name}.pkl").write_bytes(pickle.dumps(W))
    # the region's size: Sobol points over the box (inside prev's region), the share kept; which measures cut most
    test = load_wave(name, detail=True)
    from scipy.stats import qmc
    U = qmc.Sobol(len(B.NAMES), scramble=True, seed=7).random(1 << 16)
    P = B.LO + U * (B.HI - B.LO)
    lib = np.array([r["q"] for r in B.lib_index()])
    if prev:
        P = P[load_wave(prev)(P)]
    keep, I, pvo = test(P)
    worst = np.argmax(I, 1)
    out = dict(name=name, tags=tags, prev=prev, n_sounds=int(len(T)), n_voiced=int(voiced.sum()),
               his_voiced=bool(z_voiced[0]), seconds=time.time() - t0,
               voiced_classifier_cv_brier=float(np.mean((pv - voiced) ** 2)),
               kept_share=float(np.mean(keep)), kept_share_of_prior=float(np.mean(keep)) * (prev_share(prev) if prev else 1.0),
               ruled_out_by_voicing=float(np.mean(pvo < 0.01)),
               measures={n: dict(his=float(zM[k]), emulator_sd=float(em_sd[k]), emulator_cv_r2=cv_r2[k],
                                 bar=float(np.sqrt(em_sd[k] ** 2 + obs2[k])),
                                 worst_for_share=float(np.mean(worst[~keep] == k)) if np.any(~keep) else 0.0)
                         for k, n in enumerate(names)},
               kept_box_lo=(P[keep].min(0).tolist() if keep.any() else None),
               kept_box_hi=(P[keep].max(0).tolist() if keep.any() else None))
    B._merge(f"mold_hm_{name}.json", out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("kept_box_lo", "kept_box_hi")}, indent=1), flush=True)


def prev_share(name):
    d = json.loads((OUT / f"mold_hm_{name}.json").read_text())
    return float(d["kept_share_of_prior"])


def load_wave(name, detail=False):
    """The wave's test: keep(theta) (and its implausibilities with detail); a mouth must pass every earlier wave."""
    import pickle
    W = pickle.loads((HM / f"{name}.pkl").read_bytes())
    prev = load_wave(W["prev"]) if W["prev"] else None
    var = W["em_sd"] ** 2 + W["obs2"]

    def test(theta):
        th = np.atleast_2d(np.asarray(theta, float))
        pv = W["clf"].predict_proba(th)[:, 1]
        mu = np.stack([e.predict(th) for e in W["ems"]], 1)
        I = np.abs(mu - W["z"]) / np.sqrt(var)
        I2 = np.sort(I, 1)[:, -2]
        keep = (pv >= W["p_voiced_min"]) & (I2 <= W["cut"])
        if prev is not None:
            keep &= prev(th)
        return (keep, I, pv) if detail else keep
    return test


def draws(wave_name, tag, n_tubes, G_, seed=3, fold_fresh=True):
    """Round `tag`'s draws inside the wave's region: each batch's tube and fold shape drawn there (the fold shape
    continuous, built by the worker), then its settings drawn there given them."""
    from scipy.stats import qmc
    n_tubes, G_ = int(n_tubes), int(G_)
    test = load_wave(wave_name)
    d = json.loads((OUT / f"mold_hm_{wave_name}.json").read_text())
    lo, hi = np.array(d["kept_box_lo"]), np.array(d["kept_box_hi"])
    w = hi - lo
    lo, hi = np.maximum(lo - 0.05 * w, B.LO), np.minimum(hi + 0.05 * w, B.HI)
    sob = qmc.Sobol(len(B.NAMES), scramble=True, seed=int(seed))
    groups, tried = [], 0
    t0 = time.time()
    while len(groups) < n_tubes:
        c = lo + sob.random(4096) * (hi - lo); tried += 4096
        c = c[test(c)]
        for th0 in c:
            if len(groups) >= n_tubes:
                break
            grp = [th0]
            for _ in range(100):
                cc = lo + sob.random(1024) * (hi - lo); tried += 1024
                cc[:, B.I_TUBE] = th0[B.I_TUBE]; cc[:, B.I_FOLD] = th0[B.I_FOLD]
                cc = cc[test(cc)]
                grp.extend(list(cc[:G_ - len(grp)]))
                if len(grp) >= G_:
                    break
            if len(grp) >= G_:
                groups.append(np.array(grp[:G_]))
    D = np.array(groups)
    np.save(B.SCR / f"{tag}_draws.npy", D)
    info = dict(wave=wave_name, tag=tag, n_tubes=n_tubes, G=G_, tried=int(tried), seconds=time.time() - t0,
                box_lo=lo.tolist(), box_hi=hi.tolist())
    B._merge(f"mold_round_{tag}.json", info)
    print(json.dumps({k: v for k, v in info.items() if k not in ("box_lo", "box_hi")}), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
