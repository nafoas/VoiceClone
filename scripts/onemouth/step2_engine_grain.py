"""WORKPLAN Step 2: can the engine resolve a mouth his size?

The engine (our [bun] VocalTractLab build) is run in four versions that differ only in grain:
  sr44100_s40   the engine as used (2.5 ms frames, 40 slices)       = engine/build/libVocalTractLabApi_bun.so
  sr88200_s40   time step halved
  sr176400_s40  time step quartered
  sr44100_s80   slices halved (each slice split in two: the same shape, finer grain)
Each version hears the same tubes driven by the same short puff of air at the closed folds (the engine's flow drive,
synth_flow; noise and turbulence off, so the tube is a linear system). The response is the radiated sound over the
airflow, H(f). Tubes:
  - plain tubes 0.5 cm^2, 4 / 6 / 9 / 12 / 20 cm, hard walls, no losses (textbook check: closed-open resonances)
  - the same 6 and 9 cm tubes with the engine's yielding walls
  - the stopped model's ũ, iː, ã and m (its own anatomy, walls, nose and losses), at the sounds' middles
Judged against his clip's error bars (Step 1): a finer grain must not change the response by more than 1 error bar.

  python scripts/onemouth/step2_engine_grain.py            (runs the four workers, then the comparison)
Outputs: analysis/onemouth/step2_engine_grain.json, step2_*.png; raw responses in out/onemouth/step2_*.npz
"""
import json, os, subprocess, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/onemouth"; RAW = ROOT / "out/onemouth"; RAW.mkdir(parents=True, exist_ok=True)
BUILD = ROOT / "engine/build"
VARIANTS = {"sr44100_s40": BUILD / "libVocalTractLabApi_bun.so",
            "sr88200_s40": BUILD / "libVocalTractLabApi_bun_sr88200_s40.so",
            "sr176400_s40": BUILD / "libVocalTractLabApi_bun_sr176400_s40.so",
            "sr44100_s80": BUILD / "libVocalTractLabApi_bun_sr44100_s80.so",
            "sr352800_s40": BUILD / "libVocalTractLabApi_bun_sr352800_s40.so",
            "sr176400_s80": BUILD / "libVocalTractLabApi_bun_sr176400_s80.so"}
VARIANTS["sr176400_s80_p1"] = VARIANTS["sr176400_s80"]   # the same engine, side pockets half a slice further on
REF = "sr352800_s40"   # the finest time step: the reference the others are judged against
FGRID = np.arange(50.0, 9000.0, 2.0)
PLAIN_L = [4.0, 6.0, 9.0, 12.0, 20.0]
SOUNDS_AT = {"ũ": 6, "iː": 8, "ã": 1, "m": 5}     # index into the stopped model's 10 sounds
C = 35000.0


# ---------------------------------------------------------------- worker (one engine version per process)
def worker(name, out_path):
    sys.path.insert(0, str(ROOT / "scripts/build"))
    import vtl_tube as V
    NT, SR, STEP = V.NT, V.SR, V.STEP
    dur = 0.30
    nfr = int(dur * SR) // STEP + 1
    n = (nfr - 1) * STEP
    t = np.arange(n) / SR
    sig = 4e-5
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / sig) ** 2)

    def response(frame):
        y = V.synth_flow([frame] * nfr, flow)
        nfft = 1 << int(np.ceil(np.log2(len(y) * 8)))
        Y = np.fft.rfft(y, nfft); X = np.fft.rfft(flow, nfft); f = np.fft.rfftfreq(nfft, 1 / SR)
        H = Y / X
        Hm = np.interp(FGRID, f, np.abs(H)); Hp = np.interp(FGRID, f, np.unwrap(np.angle(H)))
        return Hm * np.exp(1j * Hp), bool(np.all(np.isfinite(y)))

    res = {}
    plain_opts = dict(noise=False, turbulence=False, walls=False, skin=False, fossa=False, inner=False, transvelar=False)
    for walls in (False, True):
        V.set_options(**dict(plain_opts, walls=walls))
        for L in PLAIN_L if not walls else [6.0, 9.0]:
            fr = dict(lengths=np.full(NT, L / NT), areas=np.full(NT, 0.5), artic=np.full(NT, 4, np.int32),
                      incisor=L - 0.5, velum=0.0, ts3=0.0)
            res[f"plain{int(L)}_{'walls' if walls else 'hard'}"] = response(fr)

    # the stopped model's sounds, with its own anatomy and settings
    sys.path.insert(0, str(ROOT / "scripts/evolve"))
    import evolve1 as E
    if NT != 40:   # the finer engine: a pocket hanging off slice c of 40 hangs off slice r*c of r*40 (the same place)
        r = NT // 40; _sp = V.set_pockets; off = 1 if name.endswith("_p1") else 0
        V.set_pockets = lambda c, a, l, v: _sp([x * r + off if 0 <= x < 100 else x for x in c], a, l, v)
    M = E._load(); P, B, D = M["P"], M["B"], M["D"]
    best = json.load(open(ROOT / "models/evolve/phrase1id_best.json"))
    snd = [{g: 0.5 * (s["start"][g] + s["end"][g]) for g in E.GENE} for s in best["sounds"]]   # each sound's middle
    B.setup(D.PARTS, P.P4.full_of(M["sh"], 1.0, M["two"], M["sizes"]))
    V.set_options(noise=False, turbulence=False)
    for lab, i in SOUNDS_AT.items():
        v = snd[i]
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        fn = B.full_nose(**P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"]))
        w = B.walls(fr["areas"], D.PARTS)
        f40 = {k: np.asarray(fr[k]) for k in ("lengths", "areas", "artic")}
        if NT != len(f40["areas"]):
            r = NT // len(f40["areas"])
            fr = dict(fr, lengths=np.repeat(f40["lengths"] / r, r), areas=np.repeat(f40["areas"], r),
                      artic=np.repeat(f40["artic"], r).astype(np.int32))
            wl = [np.repeat(np.asarray(a), r) for a in w[0]]
        else:
            wl = [np.asarray(a) for a in w[0]]
        V.set_walls(*wl, nose=w[1])
        V.set_nose_areas(fn["nose_area"], fn["nose2"][2])
        res[f"bun_{lab}"] = response(fr)
    np.savez(out_path, names=np.array(list(res.keys())), H=np.array([h for h, _ in res.values()]),
             finite=np.array([ok for _, ok in res.values()]), SR=SR, NT=NT, STEP=STEP)
    print(name, "done", SR, NT, STEP, flush=True)


# ---------------------------------------------------------------- comparison
def peaks(Hdb, f=FGRID, fmax=8000.0):
    """Resonances: local maxima of |H| (dB) with their -3 dB bandwidths (interpolated)."""
    out = []
    for i in range(1, len(f) - 1):
        if f[i] > fmax:
            break
        if Hdb[i] > Hdb[i - 1] and Hdb[i] >= Hdb[i + 1]:
            y0, y1, y2 = Hdb[i - 1], Hdb[i], Hdb[i + 1]
            den = y0 - 2 * y1 + y2; d = 0.5 * (y0 - y2) / den if den else 0.0
            fp = f[i] + d * (f[1] - f[0]); top = y1 - 0.25 * (y0 - y2) * d
            # -3 dB points
            j = i
            while j > 0 and Hdb[j] > top - 3:
                j -= 1
            k = i
            while k < len(f) - 1 and Hdb[k] > top - 3:
                k += 1
            if Hdb[j] > top - 3 or Hdb[k] > top - 3:
                continue
            fl = np.interp(top - 3, [Hdb[j], Hdb[j + 1]], [f[j], f[j + 1]])
            fh = np.interp(top - 3, [Hdb[k], Hdb[k - 1]], [f[k], f[k - 1]])
            if top - min(Hdb[j], Hdb[k]) >= 3:
                out.append(dict(f=float(fp), bw=float(fh - fl), level=float(top)))
    return out


def errbar_curve():
    """His clip's typical error bar per frequency (median over his voiced sounds, where above the background)."""
    d = json.load(open(OUT / "step1_clip.json"))
    fs, es = [], []
    for s in d["segments"]:
        if s["frames"] and s["label"] not in ("ɕ", "p", "t", "fade"):
            K = s["harmonics"]; f = s["f0_median"] * np.arange(1, K + 1)
            E = np.array(s["errbar_db_median"]); ok = np.array(s["floor_share_per_harmonic"]) < 0.5
            fs += list(f[ok]); es += list(E[ok])
    fs, es = np.array(fs), np.array(es)
    bands = np.arange(0, 8501, 500); mid, val = [], []
    for a, b in zip(bands[:-1], bands[1:]):
        m = (fs >= a) & (fs < b)
        if m.sum() >= 3:
            mid.append((a + b) / 2); val.append(float(np.median(es[m])))
    return np.array(mid), np.array(val)


def compare():
    R = {k: np.load(RAW / f"step2_{k}.npz") for k in VARIANTS}
    names = list(R["sr44100_s40"]["names"])
    emid, eval_ = errbar_curve()
    eb = np.interp(FGRID, emid, eval_)
    out = dict(variants={k: dict(SR=int(v["SR"]), NT=int(v["NT"]), STEP=int(v["STEP"])) for k, v in R.items()},
               errbar_by_band=dict(zip([int(m) for m in emid], [round(v, 2) for v in eval_])), cases={})
    for ci, nm in enumerate(names):
        H = {k: R[k]["H"][list(R[k]["names"]).index(nm)] for k in R}
        db = {k: 20 * np.log10(np.abs(h) + 1e-30) for k, h in H.items()}
        # the responses' overall level depends on how each rate's output filter and radiation are discretised; the
        # shape is what matters, so each is aligned on its median level below 2 kHz before comparing
        ref = REF
        m2 = FGRID < 2000
        al = {k: db[k] - np.median(db[k][m2] - db[ref][m2]) for k in db}
        band = FGRID <= 8000
        case = dict(finite={k: bool(R[k]["finite"][ci]) for k in R}, resonances={k: peaks(al[k])[:12] for k in al})
        for k in R:
            if k == ref:
                continue
            d = al[k] - al[ref]
            case[f"vs_{ref}"] = case.get(f"vs_{ref}", {})
            case[f"vs_{ref}"][k] = dict(max_abs_db=float(np.max(np.abs(d[band]))),
                                        rms_db=float(np.sqrt(np.mean(d[band] ** 2))),
                                        share_beyond_1_errbar=float(np.mean(np.abs(d[band]) > eb[band])),
                                        level_offset_db=float(np.median(db[k][m2] - db[ref][m2])))
        for a_, b_ in (("sr44100_s80", "sr44100_s40"), ("sr176400_s80", "sr176400_s40"), ("sr176400_s80_p1", "sr176400_s40"),
                       ("sr176400_s80_p1", "sr176400_s80")):
            d40 = al[a_] - al[b_]
            case[f"{a_}_vs_{b_}"] = dict(
                max_abs_db=float(np.max(np.abs(d40[band]))), rms_db=float(np.sqrt(np.mean(d40[band] ** 2))),
                share_beyond_1_errbar=float(np.mean(np.abs(d40[band]) > eb[band])))
        # the textbook distortion of a trapezoid-type time step: a resonance at f appears at (fs/pi) atan(pi f / fs)
        case["trapezoid_prediction_pct_at_44100"] = {int(f_): round((44100 / (np.pi * f_)) * np.arctan(np.pi * f_ / 44100) * 100 - 100, 2)
                                                     for f_ in (1000, 2000, 4000, 6000, 8000)}
        # resonance shifts and sharpness, the engine as used vs the finest time step
        pa, pb = case["resonances"]["sr44100_s40"], case["resonances"][ref]
        pairs = []
        for p in pb:
            if not pa:
                break
            q = min(pa, key=lambda u: abs(u["f"] - p["f"]))
            if abs(q["f"] - p["f"]) < 0.15 * p["f"]:
                pairs.append(dict(f_fine=round(p["f"], 1), f_used=round(q["f"], 1),
                                  shift_pct=round((q["f"] - p["f"]) / p["f"] * 100, 2),
                                  bw_fine=round(p["bw"], 1), bw_used=round(q["bw"], 1),
                                  bw_ratio=round(q["bw"] / max(p["bw"], 1e-6), 3)))
        case["used_vs_finest_resonances"] = pairs
        # textbook check for the plain hard tubes: closed-open resonances (2n-1) c / 4 (L + end correction)
        if nm.startswith("plain") and nm.endswith("hard"):
            L = float(nm[5:].split("_")[0]); a = np.sqrt(0.5 / np.pi)
            tb = [(2 * k - 1) * C / (4 * (L + 0.8 * a)) for k in range(1, 12) if (2 * k - 1) * C / (4 * (L + 0.8 * a)) < 8000]
            case["textbook_hz"] = [round(x, 1) for x in tb]
        out["cases"][nm] = case
    json.dump(out, open(OUT / "step2_engine_grain.json", "w"), indent=1, ensure_ascii=False)
    plots(R, names, eb)
    return out


def plots(R, names, eb):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    cols = {"sr44100_s40": "#1f4e79", "sr88200_s40": "#c0504d", "sr176400_s40": "#2e7d32", "sr44100_s80": "#8e6bb8",
            "sr352800_s40": "#1a1a1a", "sr176400_s80": "#e08a2c", "sr176400_s80_p1": "#b8860b"}
    lab = {"sr44100_s40": "engine as used (44.1 kHz, 40 slices)", "sr88200_s40": "time step ÷2",
           "sr176400_s40": "time step ÷4", "sr44100_s80": "slices ÷2", "sr352800_s40": "time step ÷8 (reference)",
           "sr176400_s80": "time step ÷4, slices ÷2", "sr176400_s80_p1": "same, pockets +½ slice"}
    n = len(names); cols_n = 3; rows = int(np.ceil(n / cols_n))
    fig, axs = plt.subplots(rows, cols_n, figsize=(16, 3.3 * rows))
    for ax, nm in zip(axs.flat, names):
        for k in R:
            h = R[k]["H"][list(R[k]["names"]).index(nm)]
            ax.plot(FGRID / 1000, 20 * np.log10(np.abs(h) + 1e-30), color=cols[k], lw=1.0, label=lab[k], alpha=0.9)
        ax.set_title(nm, fontsize=9); ax.set_xlim(0, 8.5); ax.grid(alpha=0.25)
    for ax in axs.flat[n:]:
        ax.axis("off")
    axs.flat[0].legend(fontsize=7)
    for ax in axs[-1, :]:
        ax.set_xlabel("frequency (kHz)")
    fig.suptitle("The same tubes in seven versions of the engine (response: radiated sound per unit airflow, dB)")
    fig.tight_layout(); fig.savefig(OUT / "step2_engine_grain.png", dpi=105); plt.close(fig)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        worker(sys.argv[2], sys.argv[3]); return
    procs = []
    only = os.environ.get("ONLY")
    for k, lib in VARIANTS.items():
        if only and k not in only.split(","):
            continue
        env = dict(os.environ, VTL_LIB=str(lib))
        procs.append(subprocess.Popen([sys.executable, __file__, "worker", k, str(RAW / f"step2_{k}.npz")], env=env))
    for p in procs:
        p.wait()
        if p.returncode:
            raise SystemExit(f"a worker failed ({p.returncode})")
    out = compare()
    for nm, c in out["cases"].items():
        print(nm, {k: (round(v["max_abs_db"], 2), round(v["share_beyond_1_errbar"], 3)) for k, v in c[f"vs_{REF}"].items()},
              {k: round(v["max_abs_db"], 2) for k, v in c.items() if k.startswith("slices")})


if __name__ == "__main__":
    main()
