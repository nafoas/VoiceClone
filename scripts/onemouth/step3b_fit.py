"""One mouth Step 3b, the deciding test: can one wall value everywhere stand in for separate values per region?

For four of step3b_walls.py's region draws (separate mass, damping and stiffness factors for larynx, throat, soft
palate, mouth, gums, lips and nose), a single uniform factor set (mass, damping, stiffness; one anatomy for all four
sounds) is fitted to reproduce all four of the stopped model's sounds at once. If the best uniform wall stays within
1 error bar, one value is enough; if not, the walls need their regions.

    python scripts/onemouth/step3b_fit.py         -> analysis/onemouth/step3b_fit.json        (one value everywhere)
    python scripts/onemouth/step3b_fit.py two     -> analysis/onemouth/step3b_fit_two.json    (tube + nose)
    python scripts/onemouth/step3b_fit.py three   -> analysis/onemouth/step3b_fit_three.json  (throat, mouth, nose)
    python scripts/onemouth/step3b_fit.py four 1  -> analysis/onemouth/step3b_fit_four.json   (+ the soft palate; draw 1)
"""
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.environ["VTL_LIB"] = str(ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step3b_walls as W  # noqa: E402

_G = {}
THROAT = ("larynx", "throat", "soft_palate")      # the plan's three-value rung: throat, mouth, nose
MOUTH = ("mouth", "gums", "lips")


def init():
    sys.path.insert(0, str(ROOT / "scripts/build")); sys.path.insert(0, str(ROOT / "scripts/evolve"))
    import vtl_tube as V
    import step2_engine_grain as S2
    import evolve1 as E
    M = E._load(); P, B, D = M["P"], M["B"], M["D"]
    best = json.load(open(ROOT / "models/evolve/phrase1id_best.json"))
    snd = [{g: 0.5 * (s["start"][g] + s["end"][g]) for g in E.GENE} for s in best["sounds"]]
    B.setup(D.PARTS, P.P4.full_of(M["sh"], 1.0, M["two"], M["sizes"]))
    V.set_options(noise=False, turbulence=False, walls=True)
    frames = {}
    for lab, i in W.SOUNDS_AT.items():
        v = snd[i]
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        fn = B.full_nose(**P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"]))
        frames[lab] = (fr, fn)
    SR, STEP = V.SR, V.STEP
    nfr = int(0.30 * SR) // STEP + 1; n = (nfr - 1) * STEP; t = np.arange(n) / SR
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / 4e-5) ** 2)
    _G.update(V=V, B=B, S2=S2, frames=frames, flow=flow, nfr=nfr, SR=SR)


def resp(args):
    lab, fac = args          # fac: {region: (fm, fr, fk)} or {"all": (fm, fr, fk)}
    V, B, S2 = _G["V"], _G["B"], _G["S2"]
    fr, fn = _G["frames"][lab]
    V.set_nose_areas(fn["nose_area"], fn["nose2"][2])
    A = np.asarray(fr["areas"])
    m, r, k = (q.copy() for q in B._ck8(A))
    nm, nr, nk = (q[0] for q in B._ck8(np.array([fn["nose_area"].mean()])))
    for reg, idx in B.REGIONS.items():
        f = fac.get(reg, fac.get("all")); ii = list(idx); m[ii] *= f[0]; r[ii] *= f[1]; k[ii] *= f[2]
    f = fac.get("nose", fac.get("all")); nm *= f[0]; nr *= f[1]; nk *= f[2]
    V.set_walls(m, r, k, nose=(nm, nr, nk))
    y = V.synth_flow([fr] * _G["nfr"], _G["flow"])
    nfft = 1 << int(np.ceil(np.log2(len(y) * 8)))
    with np.errstate(all="ignore"):
        H = np.fft.rfft(y, nfft) / np.fft.rfft(_G["flow"], nfft)
    f_ = np.fft.rfftfreq(nfft, 1 / _G["SR"])
    return 20 * np.log10(np.interp(S2.FGRID, f_, np.abs(H)) + 1e-30)


DRAWS = None


def main(mode="one"):
    from scipy.optimize import minimize
    import step2_engine_grain as S2
    ebm, ebv = S2.errbar_curve(); f = S2.FGRID; eb = np.interp(f, ebm, ebv); band = (f >= 100) & (f <= 8000)
    names, draws = W.variants()
    labs = list(W.SOUNDS_AT)
    out = {}
    with Pool(4, initializer=init) as pool:
        for di in (DRAWS or range(4)):
            dn = f"regions_{di}"
            fac = {r: tuple(v) for r, v in draws[dn].items()}
            tgt = pool.map(resp, [(lab, fac) for lab in labs])

            def gaps(Hs):
                res = []
                for h, t in zip(Hs, tgt):
                    x = h - t; x = x - np.median(x[(f >= 100) & (f <= 2000)])
                    res.append(np.abs(x[band]) / eb[band])
                return res
            hist = []

            def facs(u):
                if mode == "one":
                    return {"all": tuple(np.exp(u))}
                if mode == "two":
                    return {"all": tuple(np.exp(u[:3])), "nose": tuple(np.exp(u[3:]))}
                if mode == "four":      # the soft palate (the velum, at the nose's door) on its own
                    g = {r: tuple(np.exp(u[:3])) for r in ("larynx", "throat")}
                    g["soft_palate"] = tuple(np.exp(u[3:6]))
                    g.update({r: tuple(np.exp(u[6:9])) for r in MOUTH}); g["nose"] = tuple(np.exp(u[9:]))
                    return g
                g = {r: tuple(np.exp(u[:3])) for r in THROAT}
                g.update({r: tuple(np.exp(u[3:6])) for r in MOUTH}); g["nose"] = tuple(np.exp(u[6:]))
                return g

            def cost(u):
                Hs = pool.map(resp, [(lab, facs(u)) for lab in labs])
                g = gaps(Hs); c = float(np.mean([np.mean(x ** 2) for x in g]))
                hist.append((c, u.copy(), g))
                return c
            # start from the geometric mean of the region factors
            u0 = np.mean([np.log(v) for v in fac.values()], axis=0)
            if mode == "two":
                u0 = np.r_[np.mean([np.log(v) for r, v in fac.items() if r != "nose"], axis=0), np.log(fac["nose"])]
            if mode == "four":
                u0 = np.r_[np.mean([np.log(fac[r]) for r in ("larynx", "throat")], axis=0), np.log(fac["soft_palate"]),
                           np.mean([np.log(fac[r]) for r in MOUTH], axis=0), np.log(fac["nose"])]
            if mode == "three":
                u0 = np.r_[np.mean([np.log(fac[r]) for r in THROAT], axis=0), np.mean([np.log(fac[r]) for r in MOUTH], axis=0),
                           np.log(fac["nose"])]
            minimize(cost, u0, method="Nelder-Mead",
                     options=dict(maxfev=dict(one=45, two=80, three=160, four=220)[mode], xatol=0.02, fatol=1e-3))
            c, u, g = min(hist, key=lambda h: h[0])
            out[dn] = dict(region_factors={r: [round(x, 3) for x in v] for r, v in fac.items()},
                           best_uniform=[round(float(x), 3) for x in np.exp(u)], mode=mode,
                           per_sound={lab: dict(worst_bars=round(float(x.max()), 2), share_beyond_1=round(float(np.mean(x > 1)), 3),
                                                rms_bars=round(float(np.sqrt(np.mean(x ** 2))), 2)) for lab, x in zip(labs, g)})
            print(dn, out[dn]["best_uniform"], out[dn]["per_sound"], flush=True)
            fn = W.OUT / ("step3b_fit.json" if mode == "one" else f"step3b_fit_{mode}.json")
            fn.write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) > 2:
        DRAWS = [int(x) for x in sys.argv[2].split(",")]
    main(sys.argv[1] if len(sys.argv) > 1 else "one")
