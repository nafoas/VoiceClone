"""One mouth Step 3b: his walls, how much detail they need.

The engine at the grain Step 2 asked for (176.4 kHz, 40 slices) hears the stopped model's ũ, iː, ã and m (its own
anatomy, nose and side pockets) driven by a puff of air at closed folds (noise off: a linear system), with the walls
set to each rung:
  rigid        no yielding walls at all
  vtl_human    VocalTractLab's one human value for every wall (2.4 g/cm2, 5000 dyn s/cm3, 1e5 dyn/cm3)
  bun_lambda   that value scaled to his tissue thickness (the stopped model's "bun" option)
  ss_human     Sondhi & Schroeter's yielding wall (per slice, from its area), human values, one for every region
  stopped      the stopped model's own walls: Sondhi & Schroeter with a fitted factor per region (6 regions + nose)
  regions_k    16 draws of separate values per region, each region's mass, damping and stiffness x 1/3..3 of
               Sondhi & Schroeter's (the spread of measured soft tissue, relaxed to tense, widened for a small animal)
Judged in his error bars (Step 1): does the wall rung change the sound by more than 1 error bar?

    python scripts/onemouth/step3b_walls.py   -> analysis/onemouth/step3b_walls.json, step3b_walls.png
"""
import json
import os
import subprocess
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"; RAW = ROOT / "out/onemouth"
LIB = ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so"
SOUNDS_AT = {"ũ": 6, "iː": 8, "ã": 1, "m": 5}
NDRAW = 16
REGION_NAMES = ["larynx", "throat", "soft_palate", "mouth", "gums", "lips", "nose"]


def variants():
    rng = np.random.default_rng(7)
    v = ["rigid", "vtl_human", "bun_lambda", "ss_human", "stopped"]
    draws = {f"regions_{i}": {r: np.exp(rng.uniform(np.log(1 / 3), np.log(3), 3)).tolist() for r in REGION_NAMES}
             for i in range(NDRAW)}
    return v + list(draws), draws


def worker(part, nparts, out_path):
    sys.path.insert(0, str(ROOT / "scripts/build")); sys.path.insert(0, str(ROOT / "scripts/evolve"))
    import vtl_tube as V
    import step2_engine_grain as S2
    import evolve1 as E
    SR, STEP = V.SR, V.STEP
    nfr = int(0.30 * SR) // STEP + 1; n = (nfr - 1) * STEP; t = np.arange(n) / SR
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / 4e-5) ** 2)

    def response(frame):
        y = V.synth_flow([frame] * nfr, flow)
        nfft = 1 << int(np.ceil(np.log2(len(y) * 8)))
        H = np.fft.rfft(y, nfft) / np.fft.rfft(flow, nfft); f = np.fft.rfftfreq(nfft, 1 / SR)
        return np.interp(S2.FGRID, f, np.abs(H)), bool(np.all(np.isfinite(y)))

    M = E._load(); P, B, D = M["P"], M["B"], M["D"]
    best = json.load(open(ROOT / "models/evolve/phrase1id_best.json"))
    snd = [{g: 0.5 * (s["start"][g] + s["end"][g]) for g in E.GENE} for s in best["sounds"]]
    B.setup(D.PARTS, P.P4.full_of(M["sh"], 1.0, M["two"], M["sizes"]))
    V.set_options(noise=False, turbulence=False)
    names, draws = variants()
    jobs = [(lab, vn) for lab in SOUNDS_AT for vn in names]
    res = {}
    for j, (lab, vn) in enumerate(jobs):
        if j % nparts != part:
            continue
        v = snd[SOUNDS_AT[lab]]
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        fn = B.full_nose(**P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"]))
        V.set_nose_areas(fn["nose_area"], fn["nose2"][2])
        A = np.asarray(fr["areas"])
        V.set_options(walls=(vn != "rigid"))
        if vn == "stopped":
            w = B.walls(A, D.PARTS); V.set_walls(*w[0], nose=w[1])
        elif vn == "vtl_human":
            h = V.HUMAN_WALL; V.set_walls(*(np.full(40, x) for x in h), nose=h)
        elif vn == "bun_lambda":
            h = V.HUMAN_WALL; w = (h[0] * B.LAMBDA, h[1] / B.LAMBDA, h[2] / B.LAMBDA)
            V.set_walls(*(np.full(40, x) for x in w), nose=w)
        elif vn in ("ss_human",) or vn.startswith("regions_"):
            m, r, k = (q.copy() for q in B._ck8(A))
            nm, nr, nk = (q[0] for q in B._ck8(np.array([fn["nose_area"].mean()])))
            if vn.startswith("regions_"):
                fac = draws[vn]
                for reg, idx in B.REGIONS.items():
                    ii = list(idx); m[ii] *= fac[reg][0]; r[ii] *= fac[reg][1]; k[ii] *= fac[reg][2]
                nm *= fac["nose"][0]; nr *= fac["nose"][1]; nk *= fac["nose"][2]
            V.set_walls(m, r, k, nose=(nm, nr, nk))
        H, ok = response(fr)
        res[f"{lab}|{vn}"] = (H, ok)
    np.savez(out_path, keys=np.array(list(res)), H=np.array([h for h, _ in res.values()]),
             ok=np.array([o for _, o in res.values()]))


def compare():
    import step2_engine_grain as S2
    ebm, ebv = S2.errbar_curve()
    eb = np.interp(S2.FGRID, ebm, ebv)
    R = {}
    for p in sorted(RAW.glob("step3b_part*.npz")):
        z = np.load(p)
        for k, h, o in zip(z["keys"], z["H"], z["ok"]):
            R[str(k)] = (h, bool(o))
    names, draws = variants()
    f = S2.FGRID; band = (f >= 100) & (f <= 8000)
    out = dict(error_bar_curve="Step 1, by 0.5 kHz band", sounds={})
    for lab in SOUNDS_AT:
        ref = 20 * np.log10(R[f"{lab}|stopped"][0] + 1e-30)
        d = {}
        for vn in names:
            h = 20 * np.log10(R[f"{lab}|{vn}"][0] + 1e-30)
            x = h - ref
            x = x - np.median(x[(f >= 100) & (f <= 2000)])        # overall level is not a wall's business
            bars = np.abs(x[band]) / eb[band]
            pk = [dict(f=round(q["f"]), bw=round(q["bw"])) for q in S2.peaks(h)[:4]]
            d[vn] = dict(max_dB=round(float(np.abs(x[band]).max()), 2), share_beyond_1=round(float(np.mean(bars > 1)), 3),
                         worst_bars=round(float(bars.max()), 2), first_resonances=pk, finite=R[f"{lab}|{vn}"][1])
        rk = [d[f"regions_{i}"] for i in range(NDRAW)]
        d["regions_spread"] = dict(share_beyond_1_median=round(float(np.median([q["share_beyond_1"] for q in rk])), 3),
                                   worst_bars_median=round(float(np.median([q["worst_bars"] for q in rk])), 2),
                                   max_dB_median=round(float(np.median([q["max_dB"] for q in rk])), 2))
        out["sounds"][lab] = d
        print(lab, {k: (v["share_beyond_1"], v["worst_bars"], v["max_dB"]) for k, v in d.items() if not k.startswith("regions_")}, flush=True)
        print("   spread", d["regions_spread"])
    (OUT / "step3b_walls.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    # picture: each sound's response under each rung
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 2, figsize=(12, 7), sharex=True)
    show = [("rigid", "#9aa4b1", "--"), ("vtl_human", "#e08a3c", "-"), ("ss_human", "#3c7fb1", "-"), ("stopped", "#1f2a37", "-")]
    for ax, lab in zip(axs.ravel(), SOUNDS_AT):
        for i in range(NDRAW):
            ax.plot(f / 1000, 20 * np.log10(R[f"{lab}|regions_{i}"][0] + 1e-30), color="#b9d3e6", lw=0.6)
        for vn, c, ls in show:
            ax.plot(f / 1000, 20 * np.log10(R[f"{lab}|{vn}"][0] + 1e-30), color=c, ls=ls, lw=1.3, label=vn)
        ax.set_title(f"{lab}", fontsize=10); ax.set_xlim(0.1, 8); ax.grid(alpha=0.25)
    axs[0, 0].legend(fontsize=8, title="walls", title_fontsize=8)
    for ax in axs[1]:
        ax.set_xlabel("frequency (kHz)")
    for ax in axs[:, 0]:
        ax.set_ylabel("sound out / air in (dB)")
    fig.suptitle("His walls: the stopped model's sounds under each wall rung (pale: 16 draws of separate values per region)", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "step3b_walls.png", dpi=120)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(int(sys.argv[2]), int(sys.argv[3]), sys.argv[4])
    else:
        if not (len(sys.argv) > 1 and sys.argv[1] == "compare"):
            env = dict(os.environ, VTL_LIB=str(LIB), OPENBLAS_NUM_THREADS="1")
            procs = [subprocess.Popen([sys.executable, __file__, "worker", str(i), "4", str(RAW / f"step3b_part{i}.npz")],
                                      env=env) for i in range(4)]
            for p in procs:
                p.wait()
        compare()
