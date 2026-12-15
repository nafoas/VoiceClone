"""One mouth Step 3c: his windpipe and lungs. The folds are open for most of each cycle (83-100 %), so what lies below
them is heard through them. Rungs, on the same mouth tube (9 cm x 0.5 cm^2) and the same folds:

  none      the lungs' pressure right under the folds (nothing below them to resonate)
  tube      the stopped model's windpipe: 6 cm x 0.33 cm^2, the lung end reflecting half (r = -0.5)
  tree      a branching airway tree: Weibel's symmetric tree (generations 0-16) as its equivalent tube, scaled to his
            windpipe (6 cm, 0.33 cm^2), each generation losing what its boundary layer loses at 1 kHz; ending in the
            lung tissue (absorbing)
  tree_soft the tree with three times the loss (soft airway walls, Ishizaka et al. 1976 found these dominate)

Full detail (a measured rabbit airway impedance) is not available: the tree is the stand-in, named as one.
The folds: r1, r2, r4 at his settings (Step 3a) and r5 (3D, the 0.8 mm cover) without the turbulent push, so the
harmonics are clean. The judge: every radiated harmonic's level (re the first) up to 8 kHz, in his error bars.

    python scripts/onemouth/step3c_windpipe.py      -> analysis/onemouth/step3c_windpipe.json
    python scripts/onemouth/step3c_windpipe.py fit  -> analysis/onemouth/step3c_windpipe_fit.json  (can a plain tube,
        its length, width, lung reflection and loss free, stand in for the tree? same folds, same settings)
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

import step3a_folds as S  # noqa: E402
import step3a_vs_r5 as VR  # noqa: E402
from prince_voice.onemouth import folds as F  # noqa: E402

AN = ROOT / "analysis/onemouth"
DX = F.C / F.FS                                   # one slice, cm
# Weibel (1963) model A: generation -> (diameter cm, length cm), human
WEIBEL = [(1.8, 12.0), (1.22, 4.76), (0.83, 1.90), (0.56, 0.76), (0.45, 1.27), (0.35, 1.07), (0.28, 0.90),
          (0.23, 0.76), (0.186, 0.64), (0.154, 0.54), (0.130, 0.46), (0.109, 0.39), (0.095, 0.33), (0.082, 0.27),
          (0.074, 0.23), (0.066, 0.20), (0.060, 0.165)]
MU, RHO = 1.81e-4, 1.14e-3


def tree(length0=6.0, area0=0.33, loss=1.0, f_ref=1000.0):
    """The equivalent tube of a symmetric tree (all branches alike, so plane waves see exactly this), lungs first.
    Returns (areas, per-slice amplitude factor)."""
    sl = length0 / WEIBEL[0][1]
    sa = area0 / (np.pi * WEIBEL[0][0] ** 2 / 4)
    areas, alv = [], []
    for z, (d, l) in enumerate(WEIBEL):
        a_tot = 2 ** z * np.pi * d ** 2 / 4 * sa
        rad = d / 2 * np.sqrt(sa)
        # boundary-layer attenuation (viscous + heat), Np/cm, at f_ref
        att = np.sqrt(np.pi * f_ref * MU / RHO) * (1 + 0.4 / np.sqrt(0.71)) / (rad * F.C)
        n = max(1, int(round(l * sl / DX)))
        areas += [a_tot] * n
        alv += [np.exp(-loss * att * DX)] * n
    return np.array(areas[::-1]), np.array(alv[::-1])


def rungs():
    t_a, t_al = tree()
    s_a, s_al = tree(loss=3.0)
    return {
        "none": dict(Asub=np.full(1, 50.0), r_lung=0.0, alpha_sub=None),
        "tube": dict(Asub=F.tube(6.0, 0.33), r_lung=-0.5, alpha_sub=None),
        "tree": dict(Asub=t_a, r_lung=0.0, alpha_sub=t_al),
        "tree_soft": dict(Asub=s_a, r_lung=0.0, alpha_sub=s_al),
    }


def job(args):
    fold, rung = args
    R = rungs()[rung]
    tubes = (R["Asub"], F.tube(9.0, 0.5))
    if fold == "r5":
        import step3a_r5 as R5
        from prince_voice.onemouth import folds3d as F3
        M = R5.load("cover08")
        r = F3.run(M, 4000.0, dur=0.35, zeta=0.06, stiff_scale=0.25, dx0=0.016, tubes=tubes, r_lung=R["r_lung"],
                   alpha_sub=R["alpha_sub"])
    else:
        d = json.loads((AN / "step3a_optimise.json").read_text())[f"{fold}_his"]["settings"]
        p, flow = S.settings(fold, d)
        p["turbf"] = 0.0
        r = F.simulate(S.RUNGS[fold], p, d["ps"], dur=0.35, flow=flow, tubes=tubes, r_lung=R["r_lung"],
                       alpha_sub=R["alpha_sub"])
    h = VR.harm(r)
    m = F.measures(r)
    keep = {k: (round(float(v), 3) if isinstance(v, (float, int, np.floating)) else v) for k, v in m.items()
            if k in ("f0", "H1_H2", "slope", "NAQ", "OQ", "U_mean", "osc")}
    return fold, rung, h, keep


def main():
    folds = ["r1", "r2", "r4", "r5"]
    names = list(rungs())
    with Pool(4) as pool:
        res = pool.map(job, [(f, n) for f in folds for n in names])
    H = {(f, n): h for f, n, h, _ in res}
    out = dict(rungs={n: dict(slices=int(len(R["Asub"])), length_cm=round(len(R["Asub"]) * DX, 2),
                              area_at_folds=round(float(R["Asub"][-1]), 3), area_deepest=round(float(R["Asub"][0]), 2))
                      for n, R in rungs().items()},
               source={f"{f}|{n}": m for f, n, _, m in res}, gaps={})
    for f in folds:
        for a, b in (("none", "tube"), ("tube", "tree"), ("tree", "tree_soft"), ("none", "tree")):
            out["gaps"][f"{f}: {a} vs {b}"] = VR.compare(H[(f, a)], H[(f, b)])
            print(f, a, "vs", b, out["gaps"][f"{f}: {a} vs {b}"], flush=True)
    for k, v in out["source"].items():
        print(k, v)
    (AN / "step3c_windpipe.json").write_text(json.dumps(out, indent=1))




# ---------------------------------------------------------------- the deciding test: can a plain tube stand in?
def _fit_job(args):
    fold, target = args
    from scipy.optimize import minimize
    R = rungs()[target]
    d = json.loads((AN / "step3a_optimise.json").read_text())[f"{fold}_his"]["settings"]
    p, flow = S.settings(fold, d); p["turbf"] = 0.0
    mouth = F.tube(9.0, 0.5)
    ref = VR.harm(F.simulate(S.RUNGS[fold], p, d["ps"], dur=0.35, flow=flow, tubes=(R["Asub"], mouth),
                             r_lung=R["r_lung"], alpha_sub=R["alpha_sub"]))
    hist = []

    def unpack(u):
        L = float(np.clip(np.exp(u[0]), 1.0, 30.0)); A = float(np.clip(np.exp(u[1]), 0.05, 3.0))
        r = float(np.tanh(u[2])); al = float(1 - np.clip(np.exp(u[3]), 1e-5, 0.05))
        return L, A, r, al

    def cost(u):
        L, A, r, al = unpack(u)
        h = VR.harm(F.simulate(S.RUNGS[fold], p, d["ps"], dur=0.35, flow=flow, tubes=(F.tube(L, A), mouth), r_lung=r,
                               alpha_sub=np.full(F.tube(L, A).shape[0], al)))
        c = VR.compare(h, ref)
        v = 1e3 if not c.get("ok") else c["rms_bars"] ** 2 + (c["f0_gap_pct"] / 1.0) ** 2 * 0.1
        hist.append((v, u.copy(), c))
        return v
    best = None
    for u0 in ([np.log(6.0), np.log(0.33), np.arctanh(-0.5), np.log(5e-4)],
               [np.log(12.0), np.log(0.6), np.arctanh(-0.2), np.log(3e-3)],
               [np.log(4.0), np.log(0.2), np.arctanh(0.0), np.log(1e-2)]):
        minimize(cost, np.array(u0), method="Nelder-Mead", options=dict(maxfev=120, xatol=0.01, fatol=1e-3))
    v, u, c = min(hist, key=lambda h: h[0])
    L, A, r, al = unpack(u)
    return fold, target, dict(best_tube=dict(length_cm=round(L, 2), area_cm2=round(A, 3), lung_reflection=round(r, 3),
                                             loss_per_slice=round(1 - al, 5)), gap=c)


def fit():
    jobs = [(f, t) for f in ("r1", "r2", "r4") for t in ("tree", "tree_soft")]
    with Pool(4) as pool:
        res = pool.map(_fit_job, jobs)
    out = {f"{f} -> {t}": r for f, t, r in res}
    for k, v in out.items():
        print(k, v, flush=True)
    (AN / "step3c_windpipe_fit.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"main": main, "fit": fit}[sys.argv[1] if len(sys.argv) > 1 else "main"]()
