"""His hiss windows measured at a finer grain (B7's E, 12-30): Step 6.5's windows, bands of 1/12 octave from 0.8 to
15.5 kHz where the record can resolve them.

Why: with each window's tube shape free, Step 6.5's 12 third-octave bands are about as many values as the fit has
unknowns, so a fit to them can hardly fail (the engine audit's E: "a weak test"). The method is to measure the clip at
the finest grain it supports.

How (the standard estimate for a short record of noise):
- multitaper (Thomson): the window's own samples, K = 2NW - 1 Slepian tapers, NW = 4; the spectrum's resolution is
  2W = 2 NW / T (the ɕ's 90 ms: 89 Hz; a third of it: 267 Hz; the p's 25 ms: 320 Hz);
- bands: 1/12-octave edges, merged upward until each band holds at least two resolution cells (2 x 2W), so that
  neighbouring bands are nearly independent;
- the background: the pause (as Step 6.5), by the same estimate at the same resolution, subtracted from each band;
  a band not above it is dropped;
- the error bar: the jackknife over the tapers (Thomson & Chave 1991), and never below what the band's
  time-bandwidth product allows (the eigenspectra are not quite independent; this keeps a lucky jackknife honest).

Checked here: summed onto Step 6.5's third-octave bands, the estimate gives Step 6.5's levels back (one offset free,
since Step 6.5's STFT and this estimate scale differently), within the two bars together.

python scripts/onemouth/step6_hiss_fine.py   -> analysis/onemouth/step6_hiss_fine.json
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.signal import windows

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prince_voice.onemouth import clip as C  # noqa: E402

OUT = ROOT / "analysis/onemouth"
WINDOWS = {"ɕ": (1.02, 1.11), "ɕ first third": (1.02, 1.05), "ɕ middle third": (1.05, 1.08),
           "ɕ last third": (1.08, 1.11), "p": (1.469, 1.494), "t1": (1.721, 1.767), "t2": (2.037, 2.088)}
NW = 4.0
F_LO, F_HI = 800.0, 15500.0
PER_OCTAVE = 12


def eigenspectra(seg, sr, nw, nfft):
    """The K eigenspectra (power per Hz, one-sided) of seg on an nfft grid; tapers of unit energy."""
    n = len(seg)
    K = int(2 * nw - 1)
    V = windows.dpss(n, nw, Kmax=K)                    # (K, n), each of unit energy
    X = np.fft.rfft(V * (seg - seg.mean())[None, :], n=nfft, axis=1)
    S = np.abs(X) ** 2 / sr
    S[:, 1:-1] *= 2.0
    return np.fft.rfftfreq(nfft, 1.0 / sr), S


def bands_for(T, per_octave=PER_OCTAVE, nw=NW):
    """1/per_octave edges from F_LO to F_HI, merged upward until each band is at least two resolution cells wide."""
    cell = 2.0 * nw / T
    edges = list(F_LO * 2 ** (np.arange(0, 200) / per_octave))
    edges = [e for e in edges if e < F_HI] + [F_HI]
    merged = [edges[0]]
    for e in edges[1:]:
        if e - merged[-1] >= 2 * cell:
            merged.append(e)
    if merged[-1] != F_HI:
        if F_HI - merged[-2] >= 2 * cell and len(merged) > 1:
            merged[-1] = F_HI
        else:
            merged[-1] = F_HI
    return list(zip(merged[:-1], merged[1:])), cell


def measure(seg, bg, sr, bands, nw=NW):
    """Each band's level above the background (dB re 1 per Hz), its jackknife bar, the time-bandwidth floor."""
    n = len(seg)
    nfft = int(2 ** np.ceil(np.log2(8 * n)))
    f, S = eigenspectra(seg, sr, nw, nfft)
    K = S.shape[0]
    # the background at the same resolution: the pause cut into pieces as long as the window, each estimated alike
    m = len(bg) // n
    Sb = np.mean([eigenspectra(bg[i * n:(i + 1) * n], sr, nw, nfft)[1].mean(0) for i in range(max(m, 1))], axis=0)
    rows = []
    for fa, fb in bands:
        k = (f >= fa) & (f < fb)
        per_taper = S[:, k].mean(1)                    # each eigenspectrum's band mean
        bgl = float(Sb[k].mean())
        tot = float(per_taper.mean())
        above = tot - bgl
        if above <= 0:
            rows.append(dict(band=[round(fa), round(fb)], level_db=None, errbar_db=None, above_bg_db=None))
            continue
        jk = []
        for j in range(K):
            a = (tot * K - per_taper[j]) / (K - 1) - bgl
            jk.append(10 * np.log10(a) if a > 0 else np.nan)
        jk = np.asarray(jk)
        lev = 10 * np.log10(above)
        if np.any(~np.isfinite(jk)):
            sd_jk = np.inf
        else:
            sd_jk = float(np.sqrt((K - 1) / K * np.sum((jk - jk.mean()) ** 2)))
        # the floor: a band of width B over T holds about B T independent pieces (2 B T degrees of freedom); its
        # power's relative sd is 1/sqrt(B T), scaled by the signal's share of what was measured
        bt = (fb - fa) * n / sr
        sd_floor = float(10 * np.log10(1 + (tot / above) / np.sqrt(bt)))
        rows.append(dict(band=[round(fa), round(fb)], level_db=round(lev, 2), errbar_db=round(max(sd_jk, sd_floor), 3),
                         jackknife_db=round(sd_jk, 3), floor_db=round(sd_floor, 3),
                         above_bg_db=round(10 * np.log10(tot / bgl), 1) if bgl > 0 else None))
    return rows


def check_against_step6(fine, rows6, bands6):
    """Fine bands summed (as power, weighted by width) onto Step 6.5's third-octave bands; against Step 6.5's levels
    with one offset free."""
    out = []
    for (a, b), r6 in zip(bands6, rows6):
        if r6["level_db"] is None or a < F_LO - 1:
            continue
        P, W, V = 0.0, 0.0, 0.0
        for r in fine:
            fa, fb = r["band"]
            ov = max(0.0, min(fb, b) - max(fa, a))
            if ov <= 0 or r["level_db"] is None:
                continue
            p = 10 ** (r["level_db"] / 10)
            P += p * ov; W += ov
            V += (p * ov * (10 ** (r["errbar_db"] / 10) - 1)) ** 2
        if W < 0.6 * (b - a):
            continue
        lev = 10 * np.log10(P / W)
        eb = 10 * np.log10(1 + np.sqrt(V) / P)
        out.append(dict(band=[a, b], step6=r6["level_db"], step6_bar=r6["errbar_db"], fine=round(lev, 2), fine_bar=round(eb, 3)))
    d = np.array([o["fine"] - o["step6"] for o in out]); s = np.array([np.hypot(o["fine_bar"], o["step6_bar"]) for o in out])
    off = float(np.sum(d / s ** 2) / np.sum(1 / s ** 2))
    z = (d - off) / s
    return dict(offset_db=round(off, 2), chi2=round(float(z @ z), 2), n=len(out), dof=len(out) - 1,
                worst_z=round(float(np.max(np.abs(z))), 2), bands=out)


def run():
    x, sr, _ = C.load()
    bg = x[int((C.PAUSE[0] + 0.02) * sr):int((C.PAUSE[1] - 0.02) * sr)]
    s6 = json.loads((OUT / "step6_shape.json").read_text())["hiss"]
    out = dict(note=__doc__, sr=int(sr), nw=NW, tapers=int(2 * NW - 1), per_octave=PER_OCTAVE, f_lo=F_LO, f_hi=F_HI,
               windows={})
    for lab, (a, b) in WINDOWS.items():
        seg = x[int(a * sr):int(b * sr)]
        T = len(seg) / sr
        bands, cell = bands_for(T)
        rows = measure(seg, bg, sr, bands)
        chk = check_against_step6(rows, s6[lab], s6["bands_Hz"])
        kept = [r for r in rows if r["level_db"] is not None]
        out["windows"][lab] = dict(seconds=[a, b], resolution_hz=round(2 * cell / 2, 1), bands=len(rows), kept=len(kept),
                                   rows=rows, against_step6=chk)
        print(f"{lab}: {len(kept)} of {len(rows)} bands kept (resolution {cell:.0f} Hz); bars "
              f"{np.min([r['errbar_db'] for r in kept]):.2f}-{np.max([r['errbar_db'] for r in kept]):.2f} dB; against "
              f"Step 6.5's {chk['n']} bands: offset {chk['offset_db']} dB, chi2 {chk['chi2']} on {chk['dof']} "
              f"(worst {chk['worst_z']} sigma)", flush=True)
    (OUT / "step6_hiss_fine.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    return out


BASE = {"ɕ": ["ɕ first third", "ɕ middle third", "ɕ last third"], "p": ["p"], "t1": ["t1"], "t2": ["t2"]}
VARIANTS = {"codec96": dict(codec="96k"), "codec64": dict(codec="64k"), "room15": dict(room=15.0),
            "room15_codec64": dict(room=15.0, codec="64k"), "room15_codec96": dict(room=15.0, codec="96k")}
# his encoder cut at 15.5 kHz, between ffmpeg's two-channel 64k (cut 12457 Hz) and 96k (17953 Hz) (step6_codec.json).
# The chain's share: below 0.95 x the 64k cut, the worse of the room with either codec (Step 8a's bracket, room 15 dB
# below and 64k, and the 96k); above it the 64k is not his chain (his clip has content there), so the room with 96k.
CUT_HZ = {"64k": 12457.0, "96k": 17953.0}
CHAIN = ("room15_codec64", "room15_codec96")


def _shaped(rng, n, sr, rows):
    """White noise of length n shaped to a window's measured band levels (log power interpolated in log frequency,
    flat beyond the end bands)."""
    fc = np.array([np.sqrt(r["band"][0] * r["band"][1]) for r in rows if r["level_db"] is not None])
    lv = np.array([r["level_db"] for r in rows if r["level_db"] is not None])
    f = np.fft.rfftfreq(n, 1.0 / sr)
    L = np.interp(np.log(np.maximum(f, 1.0)), np.log(fc), lv)
    X = np.fft.rfft(rng.standard_normal(n)) * 10 ** (L / 20)
    return np.fft.irfft(X, n)


def _envelope(x, sr, a, b):
    """His envelope in the window (1-15 kHz, rectified, smoothed 2 ms), peak 1."""
    from scipy import signal
    sos = signal.butter(4, [1000, 15000], "bandpass", fs=sr, output="sos")
    e = np.abs(signal.sosfiltfilt(sos, x))[int(a * sr):int(b * sr)]
    k = int(0.002 * sr)
    e = np.convolve(e, np.ones(k) / k, mode="same")
    return e / e.max()


def _fake_with_hiss(seed, fine, x_his, sr_his):
    """Step 7.6's engine-made fake (his timeline; silent in his hiss windows) with a hiss in each window: noise
    shaped to his fine spectrum (the ɕ in its three thirds), his envelope, his level."""
    P = np.load(ROOT / "out/onemouth/step7_fake_engine_parts.npz")
    y, nz, sr = P["y"].copy(), P["nz"], int(P["sr"])
    assert sr == sr_his
    rng = np.random.default_rng(1000 + seed)
    bg = x_his[int((C.PAUSE[0] + 0.02) * sr):int((C.PAUSE[1] - 0.02) * sr)]
    for base, parts in BASE.items():
        a, b = WINDOWS[base]
        n = int(b * sr) - int(a * sr)
        env = _envelope(x_his, sr, a, b)[:n]
        burst = np.zeros(n)
        edges = [int(round((WINDOWS[p][0] - a) * sr)) for p in parts] + [n]
        for i, p in enumerate(parts):
            i0, i1 = edges[i], edges[i + 1]
            pad = int(0.003 * sr)
            j0, j1 = max(0, i0 - pad), min(n, i1 + pad)
            seg = _shaped(rng, j1 - j0, sr, fine["windows"][p]["rows"])
            w = np.ones(j1 - j0)
            if i > 0:
                w[:2 * pad] = 0.5 - 0.5 * np.cos(np.pi * np.arange(2 * pad) / (2 * pad))
            if i < len(parts) - 1:
                w[-2 * pad:] = 0.5 + 0.5 * np.cos(np.pi * np.arange(2 * pad) / (2 * pad))
            burst[j0:j1] += seg * w
        burst *= env
        # his level: the burst alone measured as his window is, matched on the weighted mean level
        rows_b = measure(burst, np.zeros_like(bg), sr, [tuple(r["band"]) for r in fine["windows"][base]["rows"]])
        his = fine["windows"][base]["rows"]
        num = den = 0.0
        for rb, rh in zip(rows_b, his):
            if rb["level_db"] is not None and rh["level_db"] is not None:
                wgt = 1 / rh["errbar_db"] ** 2
                num += wgt * (rh["level_db"] - rb["level_db"]); den += wgt
        burst *= 10 ** (num / den / 20)
        ramp = int(0.002 * sr)
        burst[:ramp] *= np.linspace(0, 1, ramp); burst[-ramp:] *= np.linspace(1, 0, ramp)
        y[int(a * sr):int(a * sr) + n] += burst
    return y, nz, sr


def _variant(y, nz, sr, v, tag):
    from scipy import signal
    import step6_measure as S6
    import step7_confounds as CF
    if "room" in v:
        y = signal.fftconvolve(y, CF.room_ir(sr, v["room"], 0.3, seed=107))[:len(y)]
    x = y + nz
    if "codec" in v:
        x, _ = S6._codec_roundtrip(x, sr, v["codec"], tag, channels=2)
    return x


def _read(x, sr, fine):
    bg = x[int((C.PAUSE[0] + 0.02) * sr):int((C.PAUSE[1] - 0.02) * sr)]
    out = {}
    for lab, (a, b) in WINDOWS.items():
        bands = [tuple(r["band"]) for r in fine["windows"][lab]["rows"]]
        out[lab] = np.array([np.nan if r["level_db"] is None else r["level_db"]
                             for r in measure(x[int(a * sr):int(b * sr)], bg, sr, bands)])
    return out


def chain_share(seeds=8):
    """The recording chain's share at the fine bands (as Step 8a's for the harmonics): per window and band, the
    chain's reading minus the clean reading of the same fake (each seed's window offset removed, the level being
    free in every fit), its mean (bias) and spread over seeds; share = sqrt(bias^2 + spread^2); widened bar =
    sqrt(bar^2 + share^2)."""
    sys.path.insert(0, str(ROOT / "scripts/onemouth"))
    fine = json.loads((OUT / "step6_hiss_fine.json").read_text())
    x_his, sr, _ = C.load()
    D = {v: {lab: [] for lab in WINDOWS} for v in VARIANTS}
    clean_vs_his = {lab: [] for lab in WINDOWS}
    for seed in range(seeds):
        y, nz, sr = _fake_with_hiss(seed, fine, x_his, sr)
        clean = _read(y + nz, sr, fine)
        for lab in WINDOWS:
            his = np.array([np.nan if r["level_db"] is None else r["level_db"] for r in fine["windows"][lab]["rows"]])
            clean_vs_his[lab].append(clean[lab] - his)
        for v, spec in VARIANTS.items():
            rd = _read(_variant(y, nz, sr, spec, f"hiss_{v}_{seed}"), sr, fine)
            top = 0.95 * CUT_HZ[spec["codec"]] if "codec" in spec else np.inf
            for lab in WINDOWS:
                d = rd[lab] - clean[lab]
                bars = np.array([r["errbar_db"] or np.nan for r in fine["windows"][lab]["rows"]])
                below = np.array([r["band"][1] <= top for r in fine["windows"][lab]["rows"]])
                ok = np.isfinite(d) & np.isfinite(bars) & below      # the offset from the bands the codec keeps
                off = np.sum(d[ok] / bars[ok] ** 2) / np.sum(1 / bars[ok] ** 2)
                D[v][lab].append(d - off)
        print(f"chain share: seed {seed} done", flush=True)
    res = dict(note=chain_share.__doc__, seeds=seeds, chain=CHAIN, variants={}, widened={})
    for v in VARIANTS:
        res["variants"][v] = {}
        for lab in WINDOWS:
            A = np.array(D[v][lab])
            bias = np.nanmean(A, 0); spread = np.nanstd(A, 0, ddof=1)
            share = np.sqrt(bias ** 2 + spread ** 2)
            res["variants"][v][lab] = dict(bias_db=np.round(bias, 3).tolist(), spread_db=np.round(spread, 3).tolist(),
                                           share_db=np.round(share, 3).tolist())
    for lab in WINDOWS:
        bars = np.array([np.nan if r["errbar_db"] is None else r["errbar_db"] for r in fine["windows"][lab]["rows"]])
        below = np.array([r["band"][1] <= 0.95 * CUT_HZ["64k"] for r in fine["windows"][lab]["rows"]])
        s64 = np.array(res["variants"][CHAIN[0]][lab]["share_db"]); s96 = np.array(res["variants"][CHAIN[1]][lab]["share_db"])
        sh = np.where(below, np.fmax(s64, s96), s96)
        res.setdefault("chain_share_db", {})[lab] = np.round(sh, 3).tolist()
        res["widened"][lab] = np.round(np.sqrt(bars ** 2 + np.nan_to_num(sh) ** 2), 3).tolist()
        C2 = np.array(clean_vs_his[lab])
        res.setdefault("fake_clean_vs_his_db", {})[lab] = dict(mean=np.round(np.nanmean(C2, 0), 2).tolist(),
                                                             sd=np.round(np.nanstd(C2, 0, ddof=1), 2).tolist())
        print(f"{lab}: chain share {np.nanmin(sh):.2f}-{np.nanmax(sh):.2f} dB (median {np.nanmedian(sh):.2f}); bars "
              f"{np.nanmedian(bars):.2f} -> {np.nanmedian(res['widened'][lab]):.2f} dB (median)", flush=True)
    (OUT / "step6_hiss_fine_chain.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    globals()[sys.argv[1] if len(sys.argv) > 1 else "run"]()
