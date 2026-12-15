"""One mouth Step 3d: his nose and sinuses, how much detail they need.

The engine at 176.4 kHz hears the stopped model's nasal sounds (n, ã, m, ũ; their mouth shapes and nostril scrunch
unchanged) driven by a puff of air, with the nose built at each rung from the same measured rabbit nose (Corley's
CT-measured rabbit nasal airway, scaled to his weight; Bakici 2020 sinuses; Xi 2019 olfactory dead end):

  (every rung keeps the stopped model's cheek pocket off the mouth: it is not part of the nose)
  n1_one        one round passage holding both sides' air (no septum), round lining, no side spaces
  n2_two        two passages (the septum), as measured; round lining; no side spaces
  n3_labyrinth  n2 + the labyrinth: the lining's true surface (the turbinates' folds, x its round tube) and the
                olfactory dead ends (chambers with their folded surface)
  n4_sinuses    n3 + the sinuses (maxillary recesses, dorsal conchal sinuses): the stopped model's whole nose

Full detail (the scanned rabbit nasal cavity solved in 3D) is not available here: n4, built from the measured
volumes, surfaces and openings, is the stand-in, named as one.
The deciding test (can the rung below make it?): each lower rung's own free values (passage size, length, lining)
are fitted to reproduce n4's four sounds at once.

    python scripts/onemouth/step3d_nose.py ladder -> analysis/onemouth/step3d_nose.json
    python scripts/onemouth/step3d_nose.py fit    -> analysis/onemouth/step3d_nose_fit.json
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
OUT = ROOT / "analysis/onemouth"
SOUNDS_AT = {"n": 0, "ã": 1, "m": 5, "ũ": 6}
RUNGS = ["n1_one", "n2_two", "n3_labyrinth", "n4_sinuses"]
_G = {}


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
    for lab, i in SOUNDS_AT.items():
        v = snd[i]
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        fn = B.full_nose(**P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"]))
        frames[lab] = (fr, fn)
    SR, STEP = V.SR, V.STEP
    nfr = int(0.30 * SR) // STEP + 1; n = (nfr - 1) * STEP; t = np.arange(n) / SR
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / 4e-5) ** 2)
    _G.update(V=V, B=B, D=D, S2=S2, frames=frames, flow=flow, nfr=nfr, SR=SR, q=V.LOSSES[0])


def wire(rung, fn, x=None):
    """Build the nose of `rung` in the engine. x: the rung's free values (area x, length x, lining x) for the fit."""
    V, B = _G["V"], _G["B"]
    ax, lx, kx = (1.0, 1.0, 1.0) if x is None else x
    on, q, ref, _, damp = _G["q"]
    nl = fn["nose_len"].copy(); na = fn["nose_area"].copy()
    L15, pR = fn["nose2"][1], fn["nose2"][2]
    cheek = [q for q in fn["pockets"] if q[0] < 100 and q[0] >= 0]     # the cheek: mouth anatomy, kept in every rung
    V.set_pockets([], [], [], [])
    if rung == "n1_one":
        na = na.copy(); na[4:] = na[4:] + pR          # one passage holding both sides' air
        na *= ax; nl = nl * lx
        V.reset_side_wiring(); V.set_nose2(-1)
        V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], nl, na, 0.05, 0.3, 1e-4)
        V.set_sinuses([]); V.set_sinus_coupling([-1] * 4)
        V.set_losses(on, q=q, ref_area=ref, nose_factor=1.0 * kx, nostril_damping=damp)
        V.set_side_losses()
        _pockets(cheek)
        return
    V.set_side_anatomy(B.TRACHEA[0], B.TRACHEA[1], nl * lx, na * ax, 0.05, 0.3, 1e-4)
    V.set_nose2(fn["nose2"][0], L15 * lx, pR * ax)
    lining = 1.0 if rung == "n2_two" else float(fn["lining"])
    V.set_losses(on, q=q, ref_area=ref, nose_factor=lining * kx, nostril_damping=damp)
    sins = list(fn["sinuses"]); codes = list(fn["sinus_codes"]); surf = list(fn["surface"])
    tiny = (1e-4, 0.01, 1e-4)
    if rung == "n2_two":
        sins = [tiny] * 4; surf = [1.0] * 4
    elif rung == "n3_labyrinth":
        sins = [tiny, tiny, sins[2], sins[3]]      # the olfactory dead ends only; no maxillary recesses
    V.set_sinuses(sins); V.set_sinus_coupling(codes); V.set_side_losses(surface=surf)
    _pockets(fn["pockets"] if rung == "n4_sinuses" else cheek)


def _pockets(pk):
    if pk:
        c, a, l, v = zip(*pk); _G["V"].set_pockets(list(c), list(a), list(l), list(v))


def resp(args):
    lab, rung, x = args
    V, B, D, S2 = _G["V"], _G["B"], _G["D"], _G["S2"]
    fr, fn = _G["frames"][lab]
    wire(rung, fn, x)
    if rung != "n1_one":
        V.set_nose_areas(fn["nose_area"] * (1.0 if x is None else x[0]), fn["nose2"][2] * (1.0 if x is None else x[0]))
    A = np.asarray(fr["areas"])
    w = B.walls(A, D.PARTS); V.set_walls(*w[0], nose=w[1])
    y = V.synth_flow([fr] * _G["nfr"], _G["flow"])
    nfft = 1 << int(np.ceil(np.log2(len(y) * 8)))
    with np.errstate(all="ignore"):
        H = np.fft.rfft(y, nfft) / np.fft.rfft(_G["flow"], nfft)
    f_ = np.fft.rfftfreq(nfft, 1 / _G["SR"])
    ok = bool(np.all(np.isfinite(y)))
    return 20 * np.log10(np.interp(S2.FGRID, f_, np.abs(H)) + 1e-30), ok


def _bars(h, ref):
    import step2_engine_grain as S2
    ebm, ebv = S2.errbar_curve(); f = S2.FGRID; eb = np.interp(f, ebm, ebv); band = (f >= 100) & (f <= 8000)
    x = h - ref; x = x - np.median(x[(f >= 100) & (f <= 2000)])
    return np.abs(x[band]) / eb[band], x


def ladder():
    labs = list(SOUNDS_AT)
    with Pool(4, initializer=init) as pool:
        res = pool.map(resp, [(lab, r, None) for lab in labs for r in RUNGS])
    H = {(lab, r): h for (lab, r), (h, _) in zip([(l, r) for l in labs for r in RUNGS], res)}
    ok = {f"{l}|{r}": o for (l, r), (_, o) in zip([(l, r) for l in labs for r in RUNGS], res)}
    out = dict(ok=ok, vs_n4={}, step={})
    for lab in labs:
        for r in RUNGS[:-1]:
            b, x = _bars(H[(lab, r)], H[(lab, "n4_sinuses")])
            out["vs_n4"][f"{lab}|{r}"] = dict(worst_bars=round(float(b.max()), 2), share_beyond_1=round(float(np.mean(b > 1)), 3),
                                              max_dB=round(float(np.abs(x).max()), 2))
        for a, b_ in zip(RUNGS[:-1], RUNGS[1:]):
            b, x = _bars(H[(lab, a)], H[(lab, b_)])
            out["step"][f"{lab}|{a}->{b_}"] = dict(worst_bars=round(float(b.max()), 2), share_beyond_1=round(float(np.mean(b > 1)), 3))
    for k, v in out["vs_n4"].items():
        print(k, v)
    for k, v in out["step"].items():
        print(k, v)
    np.savez(ROOT / "out/onemouth/step3d_ladder.npz", keys=np.array([f"{l}|{r}" for l, r in H]), H=np.array(list(H.values())))
    _plot(H, labs)
    (OUT / "step3d_nose.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


def _plot(H, labs):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    import step2_engine_grain as S2
    f = S2.FGRID
    cols = {"n1_one": "#c9c9c9", "n2_two": "#8fb6d6", "n3_labyrinth": "#3c7fb1", "n4_sinuses": "#1f2a37"}
    fig, axs = plt.subplots(2, 2, figsize=(11, 6.5), sharex=True)
    for ax, lab in zip(axs.ravel(), labs):
        for r in RUNGS:
            ax.plot(f / 1000, H[(lab, r)], color=cols[r], lw=1.8 if r == "n4_sinuses" else 1.2, label=r)
        ax.set_title(lab, fontsize=10); ax.set_xlim(0.1, 8); ax.grid(alpha=0.25)
    axs[0, 0].legend(fontsize=8, title="nose rung", title_fontsize=8)
    for ax in axs[1]:
        ax.set_xlabel("frequency (kHz)")
    for ax in axs[:, 0]:
        ax.set_ylabel("sound out / air in (dB)")
    fig.suptitle("His nose: the stopped model's nasal sounds with the nose built at each rung", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "step3d_nose.png", dpi=130)


def fit():
    from scipy.optimize import minimize
    labs = list(SOUNDS_AT)
    z = np.load(ROOT / "out/onemouth/step3d_ladder.npz")
    H = {str(k): h for k, h in zip(z["keys"], z["H"])}
    tgt = [H[f"{l}|n4_sinuses"] for l in labs]
    out = {}
    with Pool(4, initializer=init) as pool:
        for r in RUNGS[:-1]:
            hist = []

            def cost(u):
                Hs = pool.map(resp, [(l, r, tuple(np.exp(u))) for l in labs])
                g = [_bars(h, t)[0] for (h, _), t in zip(Hs, tgt)]
                c = float(np.mean([np.mean(x ** 2) for x in g])); hist.append((c, u.copy(), g))
                return c
            minimize(cost, np.zeros(3), method="Nelder-Mead", options=dict(maxfev=70, xatol=0.02, fatol=1e-3,
                                                                          initial_simplex=np.array([[0, 0, 0], [0.4, 0, 0], [0, 0.3, 0], [0, 0, 0.7]])))
            c, u, g = min(hist, key=lambda h: h[0])
            out[r] = dict(best=dict(area_x=round(float(np.exp(u[0])), 3), length_x=round(float(np.exp(u[1])), 3),
                                    lining_x=round(float(np.exp(u[2])), 3)),
                          per_sound={l: dict(worst_bars=round(float(x.max()), 2), share_beyond_1=round(float(np.mean(x > 1)), 3),
                                             rms_bars=round(float(np.sqrt(np.mean(x ** 2))), 2)) for l, x in zip(labs, g)})
            print(r, out[r], flush=True)
            (OUT / "step3d_nose_fit.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    {"ladder": ladder, "fit": fit}[sys.argv[1] if len(sys.argv) > 1 else "ladder"]()
