"""WORKPLAN Step 1: his clip's error bars, the yardstick.

1. The measuring tool is tested first on a fake recording whose answers are known (1.6):
   his pitch track and voiced stretches, jitter ~1 %, shimmer ~0.3 dB, speech-like resonances, and background noise
   with the same spectrum as his pause. Pass: readings fall within 1 error bar ~68 % and 2 error bars >= 95 % of the
   time (harmonics with a usable signal), and both cycle-mark methods find the known closing instants.
2. Then his clip: cycle marks by two methods, harmonics per 3 cycles, error bars, the background, hiss and bursts.

Outputs: analysis/onemouth/step1_selftest.json, step1_clip.json, step1_clip.npz, step1_*.png
"""
import json, sys, time
from pathlib import Path
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prince_voice.onemouth import clip as C, measure as M

OUT = ROOT / "analysis/onemouth"; OUT.mkdir(parents=True, exist_ok=True)


# ---------------------------------------------------------------- the pipeline (same for fake and real)
def pipeline(x, sr, pause=C.PAUSE, segs=C.SEGMENTS):
    marksA, ts, f0 = M.praat_marks(x, sr)
    runs = M.voiced_runs(marksA)
    spans = [(r[0] - 0.003, r[-1] + 0.003) for r in runs]
    f0_med = float(np.median(f0[f0 > 0]))
    marksB, pol = M.sedreams_marks(x, sr, f0_med, spans)
    cmp_rows = M.compare_marks(runs, marksB)
    noise = x[int(pause[0] * sr):int(pause[1] * sr)]
    frames, seg_of = [], []
    for run in runs:
        for i in range(1, len(run) - 1):
            Tl = (run[i + 1] - run[i - 1]) / 2
            f = 1 / Tl
            if i >= 2 and i + 2 < len(run):
                fprev = 2 / (run[i] - run[i - 2]); fnext = 2 / (run[i + 2] - run[i])
                alpha = (fnext - fprev) / (run[i + 1] - run[i - 1]) * 1.0
            else:
                alpha = 0.0
            fr = M.fit_frame(x, sr, run[i], f, alpha)
            if fr is None:
                continue
            s = C.segment_of(run[i]) if segs is C.SEGMENTS else -1
            frames.append(fr); seg_of.append(s)
    M.error_bars(frames, noise, sr, seg_of)
    # in the hiss and bursts, a 'harmonic' above 1 kHz is mostly hiss caught at a harmonic's frequency: not a value
    for fr, si in zip(frames, seg_of):
        if si >= 0 and segs[si][0] in C.NOISY:
            hi = fr["f"] * np.arange(1, fr["K"] + 1) > 1000
            fr["floor"] = fr["floor"] | hi
            fr["amp"] = np.where(hi, fr["amp_raw"], fr["amp"])
            fr["sig_db"] = np.where(hi, M.CAP_DB, fr["sig_db"])
    return dict(marksA=marksA, runs=runs, marksB=marksB, polarity=pol, cmp=cmp_rows, frames=frames, seg_of=seg_of,
                f0_ts=ts, f0=f0, noise=noise)


# ---------------------------------------------------------------- the fake recording with known answers
def allpole_response(freqs_hz, formants, sr):
    z = np.exp(-2j * np.pi * np.asarray(freqs_hz) / sr)
    H = np.ones_like(z)
    for F, B in formants:
        r = np.exp(-np.pi * B / sr); th = 2 * np.pi * F / sr
        den = 1 - 2 * r * np.cos(th) * z + r * r * z * z
        H = H * (1 - 2 * r * np.cos(th) + r * r) / den
    return H


FORMANTS = {  # (F1, F2, F3) per segment label, from the IPA table where given; others plausible
    "nː": (330, 1500, 2700), "ã": (1115, 2164, 3100), "n": (385, 1600, 2700), "ɐ˞": (793, 1969, 3114),
    "ɹ": (600, 1740, 3327), "m": (300, 1200, 2500), "ũ": (360, 1303, 2900), "iː": (380, 3200, 3900),
    "ɕ": (400, 2400, 3500), "fade": (420, 2900, 3700), "p": (380, 3100, 3800), "t": (380, 3100, 3800),
}


def formants_at(t):
    centers = [((a + b) / 2, FORMANTS[l]) for l, a, b in C.SEGMENTS]
    cs = np.array([c for c, _ in centers]); F = np.array([f for _, f in centers], float)
    out = [np.interp(t, cs, F[:, j]) for j in range(3)]
    return [(f, 60 + 0.05 * f) for f in out] + [(4500, 300), (6000, 400)]


def source(freqs_hz, fa=250.0):
    jf = 1j * np.asarray(freqs_hz)
    return jf / (1 + jf / fa) ** 3


def make_fake(x_real, sr, real_runs, f0_ts, f0, seed=1):
    rng = np.random.default_rng(seed)
    n = len(x_real); y = np.zeros(n)
    truth_cycles, truth_amp = [], []   # truth: closing instants; per-sample envelope of g(t)*|C(k f)| via callback
    ff = np.where(f0 > 0, f0, np.nan)
    blocks = []
    for run in real_runs:
        b = [run[0]]
        while b[-1] < run[-1]:
            fl = np.interp(b[-1], f0_ts[np.isfinite(ff)], ff[np.isfinite(ff)])
            b.append(b[-1] + (1 / fl) * (1 + rng.normal(0, 0.009)))
        b = np.array(b)
        g = 10 ** (rng.normal(0, 0.25, len(b) - 1) / 20)
        truth_cycles.append(b)
        i0, i1 = int(b[0] * sr), int(b[-1] * sr)
        t = np.arange(i0, i1) / sr
        n_c = np.searchsorted(b, t, side="right") - 1
        n_c = np.clip(n_c, 0, len(b) - 2)
        frac = (t - b[n_c]) / (b[n_c + 1] - b[n_c])
        phi = 2 * np.pi * (n_c + frac)
        finst = 1 / (b[n_c + 1] - b[n_c])
        mids = (b[:-1] + b[1:]) / 2
        gt = np.interp(t, mids, g)
        K = int(M.FMAX // finst.min()) + 2
        # envelope on a 1 ms grid, interpolated
        grid = np.arange(t[0], t[-1] + 0.001, 0.001)
        fgrid = np.interp(grid, t, finst)
        sig = np.zeros(len(t))
        ks = np.arange(1, K + 1)
        CG = np.array([source(ks * fg) * allpole_response(ks * fg, formants_at(tg), sr)
                       for tg, fg in zip(grid, fgrid)])          # grid x K
        for k in ks:
            Cg = np.where(k * fgrid < M.FMAX + 1500, CG[:, k - 1], 0)
            mag = np.interp(t, grid, np.abs(Cg)); ph = np.interp(t, grid, np.unwrap(np.angle(Cg)))
            sig += mag * np.cos(k * phi + ph)
        y[i0:i1] += gt * sig
        blocks.append(dict(i0=i0, i1=i1, grid=grid, fgrid=fgrid, mids=mids, g=g))
    # level: his voiced RMS
    vm = np.zeros(n, bool)
    for r in real_runs:
        vm[int(r[0] * sr):int(r[-1] * sr)] = True
    scale = np.sqrt(np.mean(x_real[vm] ** 2)) / np.sqrt(np.mean(y[vm] ** 2))
    y *= scale
    # background with the pause's spectrum
    pz = x_real[int(C.PAUSE[0] * sr):int(C.PAUSE[1] * sr)]
    f_w, P = signal.welch(pz, sr, nperseg=1024)
    wn = rng.normal(0, 1, n)
    Wf = np.fft.rfft(wn); fr = np.fft.rfftfreq(n, 1 / sr)
    shape = np.sqrt(np.interp(fr, f_w, P))
    nz = np.fft.irfft(Wf * shape, n)
    nz *= np.sqrt(np.mean(pz ** 2)) / np.sqrt(np.mean(nz ** 2))
    return y + nz, truth_cycles, blocks, scale


def true_amps(fr, blocks, sr):
    """The true harmonic amplitudes of a frame: Hann-weighted average of g(t)|C(k f(t))| over the window."""
    for bl in blocks:
        if bl["i0"] <= fr["i0"] and fr["i1"] <= bl["i1"] + 1:
            break
    else:
        return None
    t = np.arange(fr["i0"], fr["i1"]) / sr
    w = np.hanning(len(t) + 2)[1:-1]; w /= w.sum()
    tt = t[::8]; ww = w[::8]; ww /= ww.sum()
    gt = np.interp(tt, bl["mids"], bl["g"]); fg = np.interp(tt, bl["grid"], bl["fgrid"])
    ks = np.arange(1, fr["K"] + 1)
    mags = np.array([np.abs(source(ks * f) * allpole_response(ks * f, formants_at(tq), sr)) for tq, f in zip(tt, fg)])
    return np.sum((ww * gt)[:, None] * mags, 0)


def selftest(x, sr):
    real = pipeline(x, sr)
    fake, cyc, blocks, scale = make_fake(x, sr, real["runs"], real["f0_ts"], real["f0"])
    res = pipeline(fake, sr)
    z, snr, errs, fl_ok, fl_n = [], [], [], 0, 0
    for fr in res["frames"]:
        ta = true_amps(fr, blocks, sr)
        if ta is None:
            continue
        ta = ta * scale
        K = min(len(ta), fr["K"])
        fl = fr["floor"][:K]
        fl_n += int(fl.sum()); fl_ok += int(np.sum(ta[:K][fl] <= fr["amp"][:K][fl]))   # truth under the upper limit?
        d = M.db(fr["amp"][:K]) - M.db(ta[:K])
        z += list((d / np.maximum(fr["sig_db"][:K], 1e-3))[~fl]); snr += list(fr["snr_db"][:K][~fl])
        errs += list(d[~fl])
    z = np.array(z); snr = np.array(snr); errs = np.array(errs)
    use = np.ones(len(z), bool)
    cov = dict(n=int(use.sum()), within_1=float(np.mean(np.abs(z[use]) <= 1)),
               within_2=float(np.mean(np.abs(z[use]) <= 2)), median_abs_err_db=float(np.median(np.abs(errs[use]))))
    by = {}
    cov["floor_readings"] = fl_n; cov["floor_truth_below_limit"] = float(fl_ok / max(fl_n, 1))
    for lo, hi in [(10, 15), (15, 20), (20, 30), (30, 80)]:
        m = (snr > lo) & (snr <= hi)
        if m.sum() > 20:
            by[f"snr_{lo}_{hi}"] = dict(n=int(m.sum()), within_1=float(np.mean(np.abs(z[m]) <= 1)),
                                        within_2=float(np.mean(np.abs(z[m]) <= 2)),
                                        bias_db=float(np.median(errs[m])), median_abs_err_db=float(np.median(np.abs(errs[m]))))
    # closing instants against the truth
    allc = np.concatenate(cyc)
    gci = {}
    for name, mk in [("praat", res["marksA"]), ("sedreams", res["marksB"])]:
        d = []
        for b in cyc:
            sel = mk[(mk > b[0] - 0.002) & (mk < b[-1] + 0.002)]
            if len(sel) < 3:
                continue
            idx = np.clip(np.searchsorted(b, sel), 1, len(b) - 1)
            near = np.where(np.abs(b[idx] - sel) < np.abs(b[idx - 1] - sel), b[idx], b[idx - 1])
            dd = sel - near; dd -= np.median(dd)
            d += list(dd)
        d = np.array(d) * 1e3
        gci[name] = dict(n=len(d), median_abs_ms=float(np.median(np.abs(d))), p95_abs_ms=float(np.percentile(np.abs(d), 95)),
                         share_off_by_more_than_half_ms=float(np.mean(np.abs(d) > 0.5)), found_share=float(len(d) / len(allc)))
    jit = []
    for b in cyc:
        rr = [r for r in res["runs"] if r[0] < b[-1] and r[-1] > b[0]]
        if not rr:
            continue
        r = max(rr, key=len)
        pw = M.waveform_periods(fake, sr, r); pw = pw[np.isfinite(pw)]
        jit.append(dict(true=M.jitter(np.diff(b)), praat=M.jitter(np.diff(r)), waveform=M.jitter(pw)))
    for name, mk in [("praat", res["marksA"]), ("sedreams", res["marksB"])]:
        pass
    out = dict(coverage=cov, by_snr=by, closing_instants=gci, jitter_pct=jit, frames=len(res["frames"]))
    return out, real


# ---------------------------------------------------------------- his clip
def summarise(real, x, sr, info):
    frames, seg_of = real["frames"], real["seg_of"]
    segs = []
    for si, (lab, a, b) in enumerate(C.SEGMENTS):
        js = [j for j, s in enumerate(seg_of) if s == si]
        ent = dict(i=si, label=lab, start=a, end=b, frames=len(js))
        if js:
            K = min(frames[j]["K"] for j in js)
            L = np.array([M.db(frames[j]["amp"][:K]) for j in js])
            S = np.array([frames[j]["sig_db"][:K] for j in js])
            N = np.array([frames[j]["sig_noise_db"][:K] for j in js])
            I = np.array([frames[j]["sig_irr_db"][:K] for j in js])
            SNR = np.array([frames[j]["snr_db"][:K] for j in js])
            f = np.array([frames[j]["f"] for j in js])
            ent.update(f0_median=float(np.median(f)), f0_min=float(f.min()), f0_max=float(f.max()),
                       harmonics=K, level_db_median=np.median(L, 0).round(2).tolist(),
                       errbar_db_median=np.median(S, 0).round(2).tolist(),
                       errbar_noise_db_median=np.median(N, 0).round(2).tolist(),
                       errbar_cycle_db=np.nanmedian(I, 0).round(2).tolist() if np.isfinite(I).any() else None,
                       snr_db_median=np.median(SNR, 0).round(1).tolist(),
                       floor_share_per_harmonic=np.mean([frames[j]["floor"][:K] for j in js], 0).round(2).tolist(),
                       usable_harmonics=int(np.sum(np.median(SNR, 0) > 6)),
                       unexplained_median=float(np.median([frames[j]["unexplained"] for j in js])))
            # cycle marks of this segment, both methods
            rows = [r for r in real["cmp"] if a <= r["t"] < b]
            dts = [r["dt_ms"] for r in rows if r["dt_ms"] is not None]
            ent["marks_disagree_median_abs_ms"] = float(np.median(np.abs(dts))) if len(dts) > 2 else None
            pa = [np.diff(rn[(rn >= a) & (rn < b)]) for rn in real["runs"]]
            pa = np.concatenate([p for p in pa if len(p)]) if any(len(p) for p in pa) else np.array([])
            ent["jitter_praat_pct"] = M.jitter(pa) if len(pa) > 3 else None
            pw = [M.waveform_periods(x, sr, rn[(rn >= a) & (rn < b)]) for rn in real["runs"]]
            pw = np.concatenate([p[np.isfinite(p)] for p in pw if len(p)]) if any(len(p) for p in pw) else np.array([])
            ent["jitter_waveform_pct"] = M.jitter(pw) if len(pw) > 3 else None
            ent["floor_share"] = float(np.mean([frames[j]["floor"][:K].mean() for j in js]))
            # Praat's standard jitter and shimmer over the segment (a third, conventional reading)
            import parselmouth
            from parselmouth.praat import call
            snd = parselmouth.Sound(x, sampling_frequency=sr)
            pp = real.setdefault("_pp", call(snd, "To PointProcess (periodic, cc)", 150, 600))
            try:
                ent["jitter_praat_local_pct"] = 100 * float(call(pp, "Get jitter (local)", a, b, 1 / 600, 1 / 150, 1.3))
                ent["shimmer_praat_local_db"] = float(call([snd, pp], "Get shimmer (local_dB)", a, b, 1 / 600, 1 / 150, 1.3, 1.6))
            except Exception:
                ent["jitter_praat_local_pct"] = ent["shimmer_praat_local_db"] = None
        if lab in C.NOISY or not js:
            fq, Lm, Ls, nw = M.band_spectrum(x, sr, a, b)
            fqn, Ln, _, _ = M.band_spectrum(x, sr, *C.PAUSE)
            bands = [(0, 400), (400, 800), (800, 1500), (1500, 3000), (3000, 5000), (5000, 8000), (8000, 16000)]
            ent["noise_bands"] = []
            for lo, hi in bands:
                m = (fq >= lo) & (fq < hi)
                ent["noise_bands"].append(dict(lo=lo, hi=hi, level_db=float(10 * np.log10(np.mean(10 ** (Lm[m] / 10)))),
                                               spread_db=float(np.mean(Ls[m])),
                                               errbar_db=float(np.mean(Ls[m]) / np.sqrt(nw)),
                                               above_background_db=float(10 * np.log10(np.mean(10 ** (Lm[m] / 10)))
                                                                         - 10 * np.log10(np.mean(10 ** (Ln[m] / 10))))))
        segs.append(ent)
    cmp = [r for r in real["cmp"] if r["dt_ms"] is not None]
    dts = np.array([r["dt_ms"] for r in cmp]); dTs = np.array([r["dT_ms"] for r in cmp if r["dT_ms"] is not None])
    out = dict(clip=info, polarity_sedreams=real["polarity"],
               runs=[dict(start=float(r[0]), end=float(r[-1]), cycles=len(r)) for r in real["runs"]],
               marks=dict(praat=len(real["marksA"]), sedreams=len(real["marksB"]),
                          disagree_instant_median_abs_ms=float(np.median(np.abs(dts))),
                          disagree_instant_p95_ms=float(np.percentile(np.abs(dts), 95)),
                          disagree_period_median_abs_ms=float(np.median(np.abs(dTs))),
                          offset_ms_median=float(np.median([r["offset_ms"] for r in cmp]))),
               frames=len(frames), segments=segs)
    return out


def plots(real, summ, x, sr):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    frames, seg_of = real["frames"], real["seg_of"]
    voiced = [s for s in summ["segments"] if s["frames"] > 0]
    n = len(voiced); cols = 4; rows = int(np.ceil(n / cols))
    fig, axs = plt.subplots(rows, cols, figsize=(16, 3.2 * rows), sharey=True)
    fqn, Ln, _, _ = M.band_spectrum(x, sr, *C.PAUSE, nwin=2048, hop=512)
    for ax, s in zip(axs.flat, voiced):
        K = s["harmonics"]; f = s["f0_median"] * np.arange(1, K + 1)
        L = np.array(s["level_db_median"]); E = np.array(s["errbar_db_median"])
        fl = np.array(s["floor_share_per_harmonic"]) > 0.5
        ax.errorbar(f[~fl] / 1000, L[~fl], yerr=E[~fl], fmt="o", ms=3, color="#1f4e79", ecolor="#7fa7cf",
                    elinewidth=1.2, capsize=0)
        ax.plot(f[fl] / 1000, L[fl], "v", ms=4, mfc="none", color="#8a8a8a")
        ax.set_title(f"{s['label']}  {s['start']:.2f}-{s['end']:.2f} s  ({s['frames']} frames)", fontsize=9)
        ax.set_xlim(0, 8.2); ax.grid(alpha=0.25)
    for ax in axs.flat[n:]:
        ax.axis("off")
    for ax in axs[:, 0]:
        ax.set_ylabel("harmonic level (dB)")
    for ax in axs[-1, :]:
        ax.set_xlabel("frequency (kHz)")
    fig.suptitle("His harmonics per sound (median over frames), 1 error bar each way. Grey triangles: at the background, an upper limit only", fontsize=11)
    fig.tight_layout(); fig.savefig(OUT / "step1_harmonics.png", dpi=110); plt.close(fig)

    # detectability map: error bar by frequency band and sound
    bands = np.arange(0, 8001, 500)
    M_ = np.full((n, len(bands) - 1), np.nan)
    for i, s in enumerate(voiced):
        f = s["f0_median"] * np.arange(1, s["harmonics"] + 1); E = np.array(s["errbar_db_median"])
        for j in range(len(bands) - 1):
            m = (f >= bands[j]) & (f < bands[j + 1])
            if m.any():
                M_[i, j] = np.median(E[m])
    fig, ax = plt.subplots(figsize=(12, 0.45 * n + 1.5))
    im = ax.imshow(M_, aspect="auto", cmap="Blues", vmin=0, vmax=M.CAP_DB, extent=(0, 8, n - 0.5, -0.5))
    for i in range(n):
        for j in range(len(bands) - 1):
            if np.isfinite(M_[i, j]):
                ax.text(bands[j] / 1000 + 0.25, i, f"{M_[i, j]:.1f}", ha="center", va="center", fontsize=7,
                        color="white" if M_[i, j] > 10 else "#1a1a1a")
    ax.set_yticks(range(n)); ax.set_yticklabels([f"{s['label']} {s['start']:.2f}" for s in voiced])
    ax.set_xlabel("frequency (kHz)")
    ax.set_title("Smallest change his clip can detect (1 error bar, dB), per sound and 0.5 kHz band. 20 = at the floor")
    fig.colorbar(im, ax=ax, label="dB"); fig.tight_layout(); fig.savefig(OUT / "step1_detectable.png", dpi=110)
    plt.close(fig)

    # the background
    fig, ax = plt.subplots(figsize=(10, 4))
    for lab, a, b in [("ũ", 0.61, 0.73), ("iː (1st)", 0.79, 0.99), ("ã", 0.16, 0.30)]:
        fq, Lm, _, _ = M.band_spectrum(x, sr, a, b, nwin=2048, hop=512)
        ax.plot(fq / 1000, Lm, lw=1, label=lab)
    ax.plot(fqn / 1000, Ln, color="#555555", lw=1.5, label="background (pause 1.15-1.44 s)")
    ax.set_xlim(0, 16); ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("power (dB)"); ax.grid(alpha=0.25)
    ax.legend(fontsize=8); ax.set_title("His sounds against the background")
    fig.tight_layout(); fig.savefig(OUT / "step1_background.png", dpi=110); plt.close(fig)


def main():
    t0 = time.time()
    x, sr, info = C.load()
    print("clip:", info)
    st, real = selftest(x, sr)
    json.dump(st, open(OUT / "step1_selftest.json", "w"), indent=1)
    print("selftest:", json.dumps(st, indent=1))
    summ = summarise(real, x, sr, info)
    json.dump(summ, open(OUT / "step1_clip.json", "w"), indent=1, ensure_ascii=False)
    fr = real["frames"]
    np.savez_compressed(OUT / "step1_clip.npz",
                        t=np.array([f["t"] for f in fr]), f=np.array([f["f"] for f in fr]),
                        alpha=np.array([f["alpha"] for f in fr]), seg=np.array(real["seg_of"]),
                        amp=np.array([np.pad(f["amp"], (0, 40 - f["K"])) for f in fr]),
                        phase=np.array([np.pad(f["phase"], (0, 40 - f["K"])) for f in fr]),
                        sig_db=np.array([np.pad(f["sig_db"], (0, 40 - f["K"]), constant_values=np.nan) for f in fr]),
                        floor=np.array([np.pad(f["floor"], (0, 40 - f["K"]), constant_values=True) for f in fr]),
                        amp_raw=np.array([np.pad(f["amp_raw"], (0, 40 - f["K"])) for f in fr]),
                        snr_db=np.array([np.pad(f["snr_db"], (0, 40 - f["K"]), constant_values=np.nan) for f in fr]),
                        K=np.array([f["K"] for f in fr]), marks_praat=real["marksA"], marks_sedreams=real["marksB"])
    plots(real, summ, x, sr)
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
