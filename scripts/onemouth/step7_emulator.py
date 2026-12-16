"""Could an emulator stand in for the full pass? (Evidence for Da Boss's call on the game's size; nothing is judged
with it.)

History matching normally replaces an expensive simulator by an emulator: a statistical stand-in trained on a few
hundred runs, whose own uncertainty is added to the margin (Vernon et al. 2010). With the real folds, his sound
responds roughly to the folds' settings (7.5b), which may defeat a smooth stand-in. The test, on the ũ of the
folds-made fake (step7_inner_search):
- the 12 unknowns of a candidate's ũ (8 width regions, velum, the folds' push, rest gap, damping), the anatomy fixed;
- a box around the truth: widths ±3 dB, velum ×0.5-1.5, push ×0.8-1.25, rest gap 0.012-0.020 cm, damping
  0.045-0.08;
- the full pass at 300 Latin-hypercube points (training) and 60 others plus 20 near the truth (testing), every frame
  tuned to his pitch;
- the emulator: the 177 levels (in his error bars, the stretch's level removed) reduced to their main patterns
  (principal components), a Gaussian process for each (squared-exponential, one length per unknown, a nugget);
- judged on the held-back runs:
  - how far it misses, against its own stated uncertainty;
  - whether, used as history matching uses it, it would throw out a mouth that actually fits.

    python scripts/onemouth/step7_emulator.py [workers] -> analysis/onemouth/step7_emulator.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"


def box(x_true):
    lo = np.r_[x_true[:8] - 0.345, x_true[8] * 0.5, np.log(0.8), 0.012, np.log(0.045)]
    hi = np.r_[x_true[:8] + 0.345, x_true[8] * 1.5, np.log(1.25), 0.020, np.log(0.08)]
    return lo, hi


def simulate(points, pool, model, th, frames, y, sig, cand0, label):
    import step7_inner_search as IS
    rows = []
    t0 = time.time()
    for n, x in enumerate(points):
        c = IS.Candidate(pool, model, th, frames, y, sig)
        c.states = list(cand0.states); c.stiff = list(cand0.stiff)
        L = c.levels(x, keep_state=False)
        if any(v is None for v in L):
            rows.append(None)
        else:
            p = np.concatenate(L)
            w = 1 / sig ** 2
            g = float(np.sum(w * (y - p)) / np.sum(w))
            rows.append((p + g) / sig)          # levels in error bars, the stretch's level matched to the fake
        if n % 20 == 0:
            print(label, n, "/", len(points), round(time.time() - t0), "s", flush=True)
    return rows


# --- a small Gaussian process (numpy) --------------------------------------------------------------------------
def _k(A, B, ell, s2):
    d = (A[:, None, :] - B[None, :, :]) / ell
    return s2 * np.exp(-0.5 * np.sum(d * d, -1))


def gp_fit(X, t):
    from scipy.optimize import minimize
    n, d = X.shape
    mu = t.mean(); sd = t.std() + 1e-12
    z = (t - mu) / sd

    def nll(p):
        ell = np.exp(p[:d]); s2 = np.exp(p[d]); nug = np.exp(p[d + 1])
        K = _k(X, X, ell, s2) + (nug + 1e-8) * np.eye(n)
        try:
            Lc = np.linalg.cholesky(K)
        except np.linalg.LinAlgError:
            return 1e10
        a = np.linalg.solve(Lc.T, np.linalg.solve(Lc, z))
        return 0.5 * z @ a + np.sum(np.log(np.diag(Lc)))
    best = None
    for l0 in (0.3, 1.0):
        p0 = np.r_[np.full(d, np.log(l0)), 0.0, np.log(1e-2)]
        r = minimize(nll, p0, method="L-BFGS-B", bounds=[(-4, 4)] * d + [(-5, 5), (-12, 1)])
        if best is None or r.fun < best.fun:
            best = r
    p = best.x
    ell = np.exp(p[:d]); s2 = np.exp(p[d]); nug = np.exp(p[d + 1])
    K = _k(X, X, ell, s2) + (nug + 1e-8) * np.eye(n)
    Lc = np.linalg.cholesky(K)
    a = np.linalg.solve(Lc.T, np.linalg.solve(Lc, z))
    return dict(X=X, ell=ell, s2=s2, nug=nug, Lc=Lc, a=a, mu=mu, sd=sd)


def gp_predict(G, Xs):
    Ks = _k(Xs, G["X"], G["ell"], G["s2"])
    m = Ks @ G["a"]
    v = np.linalg.solve(G["Lc"], Ks.T)
    var = np.maximum(G["s2"] + G["nug"] - np.sum(v * v, 0), 1e-12)
    return G["mu"] + G["sd"] * m, (G["sd"] ** 2) * var


def main(workers=4):
    import multiprocessing as mp
    from scipy.stats import qmc
    import step7_identify as S7
    import step7_inner_search as IS
    t00 = time.time()
    model, th = S7.setup(grain=None)
    out = {}
    path = SCR / "step7_emulator_runs.npz"
    with mp.get_context("spawn").Pool(workers, initializer=IS._init) as pool:
        frames, y, sig, x_true, cand0 = IS.make_fake(pool, model, th)
        lo, hi = box(x_true)
        if path.exists():
            Z = np.load(path, allow_pickle=True)
            Xtr, Ytr, Xte, Yte, Xnr, Ynr = (Z[k] for k in ("Xtr", "Ytr", "Xte", "Yte", "Xnr", "Ynr"))
        else:
            Xtr = qmc.scale(qmc.LatinHypercube(d=12, seed=1).random(300), lo, hi)
            Xte = qmc.scale(qmc.LatinHypercube(d=12, seed=2).random(60), lo, hi)
            rng = np.random.default_rng(3)          # near the truth: a tenth of the box
            Xnr = np.clip(x_true + (hi - lo) * rng.uniform(-0.05, 0.05, (20, 12)), lo, hi)
            sets = {}
            for lab, X in (("train", Xtr), ("test", Xte), ("near", Xnr)):
                sets[lab] = simulate(X, pool, model, th, frames, y, sig, cand0, lab)
            nanrow = np.full(len(y), np.nan)
            Ytr, Yte, Ynr = (np.array([r if r is not None else nanrow for r in sets[k]]) for k in ("train", "test", "near"))
            np.savez(path, Xtr=Xtr, Ytr=Ytr, Xte=Xte, Yte=Yte, Xnr=Xnr, Ynr=Ynr)
    yz = y / sig
    out["runs"] = dict(train=len(Xtr), test=len(Xte), near=len(Xnr),
                       silent=dict(train=int(np.isnan(Ytr[:, 0]).sum()), test=int(np.isnan(Yte[:, 0]).sum()),
                                   near=int(np.isnan(Ynr[:, 0]).sum())))
    ok = ~np.isnan(Ytr[:, 0])
    U = (Xtr[ok] - lo) / (hi - lo)
    Y = Ytr[ok]
    mY = Y.mean(0)
    _, S, Vt = np.linalg.svd(Y - mY, full_matrices=False)
    share = np.cumsum(S ** 2) / np.sum(S ** 2)
    nc = int(min(25, np.searchsorted(share, 0.995) + 1))
    V = Vt[:nc]
    C = (Y - mY) @ V.T
    resid_var = np.mean(((Y - mY) - C @ V) ** 2, 0)          # what the kept patterns leave, per value
    GPs = [gp_fit(U, C[:, j]) for j in range(nc)]
    out["emulator"] = dict(components=nc, variance_kept=float(share[nc - 1]),
                           lengths_median=[float(np.median(G["ell"])) for G in GPs[:5]],
                           nugget_share=[float(G["nug"] / G["s2"]) for G in GPs[:5]])

    def predict(X):
        Uq = (X - lo) / (hi - lo)
        m = np.tile(mY, (len(X), 1)); v = np.tile(resid_var, (len(X), 1))
        for j, G in enumerate(GPs):
            mj, vj = gp_predict(G, Uq)
            m += np.outer(mj, V[j]); v += np.outer(vj, V[j] ** 2)
        return m, v

    def judge(X, Yact, lab):
        okk = ~np.isnan(Yact[:, 0])
        m, v = predict(X[okk])
        e = Yact[okk] - m
        zt = e / np.sqrt(v)
        chi_act = np.sum((Yact[okk] - yz) ** 2, 1) / len(yz)
        chi_emu = np.sum((m - yz) ** 2, 1) / len(yz)
        # history matching: implausibility per value |data - emulator| / sqrt(1 + emulator variance); a mouth is ruled
        # out if its third-largest implausibility is above 3 (a common choice), or here also by the plan's rule
        # (any value beyond 3) for comparison
        imp = np.abs(yz - m) / np.sqrt(1 + v)
        third = np.sort(imp, 1)[:, -3]
        imp_act = np.abs(yz - Yact[okk])
        third_act = np.sort(imp_act, 1)[:, -3]
        fits = chi_act < 2.0
        res = dict(runs=int(okk.sum()), miss_rms_bars=float(np.sqrt(np.mean(e ** 2))),
                   miss_median_abs_bars=float(np.median(np.abs(e))),
                   stated_sd_median_bars=float(np.median(np.sqrt(v))),
                   beyond_3_of_own_sd_pct=float(100 * np.mean(np.abs(zt) > 3)),
                   chi2_per_value_actual=[round(float(a), 2) for a in chi_act],
                   chi2_per_value_emulated=[round(float(a), 2) for a in chi_emu],
                   corr_log_chi2=float(np.corrcoef(np.log(chi_act), np.log(chi_emu))[0, 1]),
                   fitting_mouths=int(fits.sum()),
                   fitting_mouths_ruled_out_by_emulator=int(np.sum(fits & (third > 3))),
                   misfitting_mouths=int((~fits).sum()),
                   misfitting_mouths_kept_by_emulator=int(np.sum(~fits & (third <= 3))),
                   misfitting_mouths_ruled_out_by_full_pass_3rd_max=int(np.sum(~fits & (third_act > 3))))
        print(lab, json.dumps({k: v for k, v in res.items() if not k.startswith("chi2_per_value")}), flush=True)
        return res
    out["test"] = judge(Xte, Yte, "test")
    out["near_truth"] = judge(Xnr, Ynr, "near")
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_emulator.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
