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
# 2027-01-01: the high band. The 33 measures stop at 8 kHz, but his ũ stands 11-16 dB over his background at 8-14 kHz
# (the codec cuts only past 16 kHz), and the box's breath is mostly there. With MOLD_HIGH=1 (or high=True) the
# measures add the reader's 8-12 kHz band in 3 parts; the chain's noise and the distances then use their own file.
# Off (the default), everything is as before, bit for bit.
MEAS_HIGH = os.environ.get("MOLD_HIGH", "0") == "1"
HIGH_BANDS = ((8000.0, 9500.0), (9500.0, 11000.0), (11000.0, 12000.0))


def _ix():
    nl = len(np.fft.rfftfreq(2048, 1 / G.SR)[(np.fft.rfftfreq(2048, 1 / G.SR) >= 40) & (np.fft.rfftfreq(2048, 1 / G.SR) <= 12000)])
    f0 = slice(nl + 10 * G.NB, nl + 10 * G.NB + 10)
    vo = slice(nl + 10 * G.NB + 10, nl + 10 * G.NB + 20)
    cyc = nl + 10 * G.NB + 20
    return nl, f0, vo, cyc


HIS_F0 = 268.0
F0_GRID = np.geomspace(HIS_F0 / 1.15, HIS_F0 * 1.15, 60)


def sieve_pitch(X, grid=None):
    """How clearly a sound carries harmonics at his pitch (12-31: many box mouths sing at 1-2 kHz and more, past the
    reader's 900 Hz autocorrelation ceiling, which then reports a false lower pitch; a sieve over all pitches is
    fooled by smeared, noisy spectra): for each candidate f0 within 15 % of his 268 Hz, the mean of the reader's
    fine long-term spectrum at its harmonics minus at their midpoints (up to 8 kHz, at most 30); the best f0 and
    that contrast in dB (the harmonicity). A sound at half or double his pitch scores about 0."""
    grid = F0_GRID if grid is None else np.asarray(grid, float)
    X = np.atleast_2d(np.asarray(X, float))
    nl = _ix()[0]
    f = np.fft.rfftfreq(2048, 1 / G.SR)
    f = f[(f >= 40) & (f <= 12000)]
    K = np.arange(1, 31)
    hp = grid[:, None] * K[None, :]
    mp_ = grid[:, None] * (K[None, :] - 0.5)
    use = (hp <= 8000.0) & (mp_ >= 60.0)
    out = np.zeros((len(X), 2))
    for i, x in enumerate(X):
        lt = x[:nl]
        a = np.interp(hp, f, lt); b = np.interp(mp_, f, lt)
        sc = np.where(use, a - b, 0.0).sum(1) / np.maximum(use.sum(1), 1)
        j = int(np.argmax(sc))
        out[i] = grid[j], sc[j]
    return out


def measures(X, high=None):
    """X (N, reader) -> voiced (N,), M (N, m) and the measures' names (with high: the 8-12 kHz band too)."""
    high = MEAS_HIGH if high is None else bool(high)
    X = np.atleast_2d(np.asarray(X, float))
    nl, f0s, vos, cyc = _ix()
    D = G.derived(X)
    names, cols = [], []
    f0 = X[:, f0s] * 300.0
    vo = X[:, vos]
    sp = sieve_pitch(X)
    voiced = sp[:, 1] > HARM_MIN
    lf = np.log(np.maximum(f0, 1.0))
    cols.append(np.log(sp[:, 0])); names.append("log pitch")
    cols.append(sp[:, 1]); names.append("harmonicity")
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
    if high:
        f = np.fft.rfftfreq(2048, 1 / G.SR)
        f = f[(f >= 40) & (f <= 12000)]
        for a, b in HIGH_BANDS:
            m = (f >= a) & (f <= b)
            cols.append(10 * np.log10(np.sum(10 ** (X[:, :nl][:, m] / 10), 1)))
            names.append(f"high band {a / 1e3:.1f}-{b / 1e3:.1f} kHz")
    return voiced, np.stack(cols, 1), names


HARM_MIN = 3.0               # dB of harmonics over midpoints: a sound with less is not voiced for these measures
DISC = {"harmonicity": 2.0, "log pitch": 0.03, "pitch's change": 0.03, "envelope": 2.0, "harmonics over breath": 3.0, "unsteadiness": 0.3,
        "jitter": 0.4, "shimmer": 0.4, "change": 2.0, "high band": 3.0}


def disc_of(name):
    for k, v in DISC.items():
        if name.startswith(k):
            return v
    return 1.0


FT = np.geomspace(100.0, 8000.0, 120)       # the tube features' frequencies
S_T = (0.0, 0.5, 1.0)                        # where along the movement


def tube_features(tvec):
    """A tube's own acoustics, cheaply (12-31: the stand-ins could not learn how 12 tube numbers shape the sound from
    500 tubes; the tube's transfer and its input impedance seen by the folds are what the sound follows): the exact
    tube solve (hybrid.voiced_on, the box's own tube) on 120 frequencies at the start, middle and end of the
    movement. -> (3, 2, 120): dB of the transfer and of the impedance above the folds."""
    from prince_voice.onemouth import identify as I, hybrid as HY
    mt = B.moving_tube(tvec, 3)
    snd = mt.snd
    fr_, fn_ = snd.model.T[snd.shape]
    out = np.zeros((len(S_T), 2, len(FT)))
    for i, s_ in enumerate(S_T):
        T = I.build_tract(snd.model.SC, fr_, fn_, np.array([100.0]), mt.th(s_), snd.shape, I.engine_grain(), "exact",
                          sub="tree")
        r = HY.voiced_on(T, FT)
        out[i, 0] = 20 * np.log10(np.abs(np.asarray(r["H_tube"])) + 1e-12)
        out[i, 1] = 20 * np.log10(np.abs(np.asarray(r["Z_above"])) + 1e-12)
    return out


def _tf_one(t):
    try:
        return tube_features(t)
    except Exception:
        return np.full((len(S_T), 2, len(FT)), np.nan)


def tube_feature_table(tubes, workers=4):
    """tube_features for many tubes (rows of the 12 tube numbers), in a pool."""
    import multiprocessing as mp
    tubes = np.atleast_2d(np.asarray(tubes, float))
    with mp.get_context("spawn").Pool(int(workers), maxtasksperchild=50) as pool:
        return np.array(pool.map(_tf_one, list(tubes), chunksize=4))


def tubes_of(tag):
    """Round `tag`'s tubes (one per batch file) -> (crc32 group ids, tube numbers)."""
    ids, tb = [], []
    for fn in sorted((B.SCR / tag).glob("b*.npz")):
        z = np.load(fn)
        ids.append(zlib.crc32(f"{tag}/{fn.name}".encode())); tb.append(z["theta"][0][B.I_TUBE])
    return np.array(ids), np.array(tb)


def tubefeat(tag, workers=4):
    """Compute and save round `tag`'s tube features."""
    t0 = time.time()
    ids, tb = tubes_of(tag)
    F = tube_feature_table(tb, int(workers))
    np.savez(B.SCR / f"{tag}_tubefeat.npz", ids=ids, tubes=tb, F=F)
    print(f"{tag}: {len(ids)} tubes' features in {time.time() - t0:.0f} s; broken {int(np.isnan(F).any((1, 2, 3)).sum())}")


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
    (HM / _noise_file()).write_text(json.dumps(res, indent=1))
    B._merge("mold_hm_noise_hi.json" if MEAS_HIGH else "mold_hm_noise.json", res)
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



# ---- the chipping, as classifier truncation in waves (12-31, replacing the stand-ins' cut: his harmonics at his
# pitch stand 11.6 dB clear; only 0.2 % of round 1's sounds reach 9 dB, so a stand-in predicting each measure's mean
# can never predict his value, and would rule him out; what can be learned is WHERE the closer sounds come from) ------
def _noise_file():
    return "noise_hi.json" if MEAS_HIGH else "noise.json"


def bars():
    nz = json.loads((HM / _noise_file()).read_text())
    names = nz["names"]
    return names, np.sqrt(np.array(nz["chain_sd"]) ** 2 + np.array(nz["level_err"]) ** 2 +
                          np.array([disc_of(n) for n in names]) ** 2)


def dist(X):
    """Each sound's distance to his clip: the root mean square, over the measures, of the gap in his error bars
    (his chain's noise, level 2's error, the box's margin)."""
    names, bar = bars()
    _, M, nm = measures(X)
    assert nm == names
    _, Z, _ = measures(G.his_features()[None])
    return np.sqrt(np.mean(((M - Z[0]) / bar) ** 2, 1))


def load_all(tags):
    """Every sound of the rounds, broken ones included (distance infinite): theta, distance, group."""
    T, D, Gp = [], [], []
    for tag in tags.split(","):
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            th = z["theta"]
            d = np.full(len(th), np.inf)
            ok = z["ok"] & np.all(np.isfinite(z["x"]), 1) if z["x"].shape[1] > 1 else np.zeros(len(th), bool)
            if ok.any():
                d[ok] = dist(z["x"][ok].astype(np.float64))
            T.append(th); D.append(d)
            Gp.append(np.full(len(th), zlib.crc32(f"{tag}/{fn.name}".encode())))
    return np.concatenate(T), np.concatenate(D), np.concatenate(Gp)


def cwave(name, tags, prev=None, q=0.2, recall=0.98, folds=5):
    """Wave `name`: the closer sounds (distance under the q quantile of the sounds inside prev's region), a classifier
    for where they come from, and the cut: the probability under which only 1 - recall of the held-out closer sounds
    fall (each held-out fold's batches never seen in training). Saves the classifier; reports the region's share."""
    import pickle
    from sklearn.ensemble import HistGradientBoostingClassifier
    from sklearn.model_selection import GroupKFold
    from sklearn.metrics import roc_auc_score
    from scipy.stats import qmc
    t0 = time.time()
    T, D, Gp = load_all(tags)
    if prev:
        k = load_cwave(prev)(T)
        T, D, Gp = T[k], D[k], Gp[k]
    eps = float(np.quantile(D[np.isfinite(D)], q))
    y = D <= eps
    reg = dict(max_iter=600, learning_rate=0.05, l2_regularization=1.0, early_stopping=True, validation_fraction=0.15,
               random_state=0)
    pr = np.zeros(len(T))
    for a, b in GroupKFold(n_splits=int(folds)).split(T, y, groups=Gp):
        pr[b] = HistGradientBoostingClassifier(**reg).fit(T[a], y[a]).predict_proba(T[b])[:, 1]
    tau = float(np.quantile(pr[y], 1.0 - float(recall)))
    clf = HistGradientBoostingClassifier(**reg).fit(T, y)
    W = dict(name=name, tags=tags, prev=prev, eps=eps, tau=tau, clf=clf, q=q, recall=recall)
    HM.mkdir(parents=True, exist_ok=True)
    (HM / f"c_{name}.pkl").write_bytes(pickle.dumps(W))
    U = qmc.Sobol(len(B.NAMES), scramble=True, seed=7).random(1 << 16)
    P = B.LO + U * (B.HI - B.LO)
    share_prev = 1.0
    if prev:
        kp = load_cwave(prev)(P)
        share_prev = float(json.loads((OUT / f"mold_cwave_{prev}.json").read_text())["kept_share_of_prior"])
        P = P[kp]
    kept = load_cwave(name)(P)
    d7 = B.d7_theta()[None]
    out = dict(name=name, tags=tags, prev=prev, n_sounds=int(len(T)), n_broken=int(np.sum(~np.isfinite(D))),
               eps=eps, n_closer=int(y.sum()), auc_unseen=float(roc_auc_score(y, pr)), tau=tau,
               held_out_closer_kept=float(np.mean(pr[y] >= tau)), held_out_sounds_kept=float(np.mean(pr >= tau)),
               kept_share=float(np.mean(kept)), kept_share_of_prior=float(np.mean(kept)) * share_prev,
               d7_kept=bool(load_cwave(name)(d7)[0]), d7_p=float(clf.predict_proba(d7)[0, 1]),
               dist_quantiles={str(p): float(np.quantile(D[np.isfinite(D)], p)) for p in (0.001, 0.01, 0.05, 0.2, 0.5)},
               kept_box_lo=P[kept].min(0).tolist(), kept_box_hi=P[kept].max(0).tolist(), seconds=time.time() - t0)
    B._merge(f"mold_cwave_{name}.json", out)
    print(json.dumps({k: v for k, v in out.items() if k not in ("kept_box_lo", "kept_box_hi")}, indent=1), flush=True)


def load_cwave(name):
    """Wave `name`'s test keep(theta), every earlier wave's included."""
    import pickle
    W = pickle.loads((HM / f"c_{name}.pkl").read_bytes())
    prev = load_cwave(W["prev"]) if W["prev"] else None

    def keep(theta):
        th = np.atleast_2d(np.asarray(theta, float))
        k = W["clf"].predict_proba(th)[:, 1] >= W["tau"]
        if prev is not None:
            k &= prev(th)
        return k
    return keep


def cdraws(wave_name, tag, n_tubes, G_, seed=3):
    """Round `tag`'s draws inside wave `wave_name`'s region: each batch's tube and fold shape (continuous) drawn
    there first, then its settings drawn there given them."""
    from scipy.stats import qmc
    n_tubes, G_ = int(n_tubes), int(G_)
    keep = load_cwave(wave_name)
    d = json.loads((OUT / f"mold_cwave_{wave_name}.json").read_text())
    lo, hi = np.array(d["kept_box_lo"]), np.array(d["kept_box_hi"])
    sob = qmc.Sobol(len(B.NAMES), scramble=True, seed=int(seed))
    groups, tried, t0 = [], 0, time.time()
    while len(groups) < n_tubes:
        c = lo + sob.random(4096) * (hi - lo); tried += 4096
        c = c[keep(c)]
        for th0 in c:
            if len(groups) >= n_tubes:
                break
            grp = [th0]
            for _ in range(200):
                cc = lo + sob.random(512) * (hi - lo); tried += 512
                cc[:, :16] = th0[:16]
                cc = cc[keep(cc)]
                grp.extend(list(cc[:G_ - len(grp)]))
                if len(grp) >= G_:
                    break
            if len(grp) >= G_:
                groups.append(np.array(grp[:G_]))
    D_ = np.array(groups)
    np.save(B.SCR / f"{tag}_draws.npy", D_)
    info = dict(wave=wave_name, tag=tag, n_tubes=n_tubes, G=G_, tried=int(tried), seconds=time.time() - t0)
    B._merge(f"mold_round_{tag}.json", info)
    print(json.dumps(info), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
