"""WORKPLAN Step 6: all the measurements of his clip (completing Step 1).

Parts (each also a CLI word):
  chain   the recording chain: format, clipping, the codec's low-pass, stretches below the room's own floor,
          the background over time
  room    the room's echo: (a) how the endings die away; (b) the room's ripple on his harmonics, a statistic tested
          first on fake recordings through known rooms (Step 1's fake, his jitter, rooms of known strength)
  codec   how much a lossy codec (ffmpeg's AAC, settings bracketing his clip's 15.5 kHz low-pass) moves the readings
  shape   how each sound starts and stops, the releases, the ɕ's rise and fall, the joins, the hiss spectra
  plots   step6_sounds.png (every sound), step6_joins.png, step6_room.png

The room, the microphone and the noise are measured only. They are never applied to the clip and never added to a
mouth's sound (ONE_MOUTH_PLAN 3.4).

Outputs: analysis/onemouth/step6_*.json, step6_*.png
"""
import json, sys, time
from pathlib import Path
import numpy as np
from scipy import signal

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import clip as C, measure as M
import step1_errorbars as S1

OUT = ROOT / "analysis/onemouth"


def _j(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


# ---------------------------------------------------------------- 6.1 the recording chain
def chain(x=None, sr=None):
    import soundfile as sf
    X, sr = sf.read(C.CLIP); info = sf.info(C.CLIP); m = X.mean(1)
    out = dict(format=dict(sr=sr, subtype=info.subtype, channels=info.channels, seconds=len(m) / sr),
               peak_dbfs=float(20 * np.log10(np.abs(X).max())), dc=float(m.mean()))
    # the low-pass: level per 250 Hz in loud frames and in the pause
    f, t, S = signal.stft(m, sr, nperseg=2048, noverlap=2048 - 512, window="hann")
    P = 10 * np.log10(np.abs(S) ** 2 + 1e-30)
    lev = 10 * np.log10(np.mean(np.abs(S) ** 2, 0) + 1e-30)
    pause = (t > C.PAUSE[0] + 0.02) & (t < C.PAUSE[1] - 0.02)
    loud = lev > np.percentile(lev, 85)
    edges = np.arange(12000, 20001, 250)
    rows = []
    for a, b in zip(edges[:-1], edges[1:]):
        k = (f >= a) & (f < b)
        rows.append(dict(f0=int(a), loud_db=float(np.mean(P[k][:, loud])), pause_db=float(np.mean(P[k][:, pause]))))
    cut = []
    for j in np.where(loud)[0]:
        hi = None
        for r in rows:
            k = (f >= r["f0"]) & (f < r["f0"] + 250)
            if np.mean(P[k, j]) > r["pause_db"] + 6:
                hi = r["f0"] + 250
        if hi:
            cut.append(hi)
    out["lowpass"] = dict(per_250Hz=rows, top_band_with_content_Hz_p10_p50_p90_max=
                          [*np.percentile(cut, [10, 50, 90]).tolist(), max(cut)],
                          pause_drop_at_15_5kHz_dB=float(rows[13]["pause_db"] - rows[14]["pause_db"]))
    # stretches below the room's own floor: 2 ms windows, rms and exact zeros
    w = int(0.002 * sr); nwin = len(m) // w
    r2 = np.array([10 * np.log10(np.mean(m[i * w:(i + 1) * w] ** 2) + 1e-30) for i in range(nwin)])
    z2 = np.array([int(np.sum(np.abs(X[i * w:(i + 1) * w, 0]) < 1e-9)) for i in range(nwin)])
    tw = (np.arange(nwin) + 0.5) * w / sr
    pz = (tw > C.PAUSE[0]) & (tw < C.PAUSE[1])
    pz_med, pz_min = float(np.median(r2[pz])), float(np.min(r2[pz]))
    lead = tw < 0.044
    below = np.where(r2 < pz_min - 6)[0]
    below = below[tw[below] < len(m) / sr - 0.004]           # not the file's last part-window
    out["below_floor"] = dict(pause_2ms_rms_median_dbfs=pz_med, pause_2ms_rms_min_dbfs=pz_min,
                              lead_2ms_rms_median_dbfs=float(np.median(r2[lead])),
                              windows=[dict(t=round(float(tw[i]), 4), rms_dbfs=round(float(r2[i]), 1),
                                            exact_zeros_of_96=int(z2[i])) for i in below])
    # the background over time, per band, in the stretches without his voice
    f2, t2, S2 = signal.stft(m, sr, nperseg=480, noverlap=0, window="hann")
    P2 = 10 * np.log10(np.abs(S2) ** 2 + 1e-30)
    bands = [(300, 1000), (1000, 3000), (3000, 6000), (6000, 10000), (10000, 15000)]
    def lev_at(a, b):
        s = (t2 >= a) & (t2 < b)
        return [float(np.mean(P2[(f2 >= lo) & (f2 < hi)][:, s])) for lo, hi in bands]
    quiet = {"lead 0.00-0.04": (0.0, 0.04), "pause 1.17-1.42": (1.17, 1.42), "before p 1.44-1.465": (1.44, 1.465),
             "end 2.40-2.50": (2.40, 2.50)}
    out["background"] = dict(bands_Hz=bands, level_db={k: lev_at(*v) for k, v in quiet.items()})
    # the low end: the pause's spectrum below 400 Hz (his pitch never goes below ~215 Hz)
    x = m[int((C.PAUSE[0] + 0.02) * sr):int((C.PAUSE[1] - 0.01) * sr)]
    fw, Pw = signal.welch(x, sr, nperseg=min(len(x), 8192))
    Lw = 10 * np.log10(Pw + 1e-30)
    lb = [(0, 20), (20, 40), (40, 55), (55, 65), (65, 80), (80, 100), (100, 120), (120, 150), (150, 200), (200, 300),
          (300, 400)]
    out["low_end"] = dict(pause_db=[dict(band_Hz=[a_, b_], level_db=round(float(np.mean(Lw[(fw >= a_) & (fw < b_)])), 1))
                                    for a_, b_ in lb])
    return out


# ---------------------------------------------------------------- 6.2 the room
def ending_decays():
    """(a) The steepest fall of each ending, per band, while 10 dB or more above the pause's floor (2 ms smoothing)."""
    x, sr, _ = C.load()
    bands = [(250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 15000)]
    hop = 48; env = {}
    for a, b in bands:
        y = signal.sosfiltfilt(signal.butter(4, [a, b], btype="band", fs=sr, output="sos"), x)
        env[(a, b)] = 10 * np.log10(np.convolve(y ** 2, np.hanning(96) / np.hanning(96).sum(), "same")[::hop] + 1e-30)
    tt = np.arange(len(env[bands[0]])) * hop / sr
    pz = (tt > C.PAUSE[0] + 0.02) & (tt < C.PAUSE[1] - 0.02)
    floor = {k: float(np.percentile(v[pz], 90)) for k, v in env.items()}
    events = {"ɕ end": (1.09, 1.20), "p release": (1.466, 1.50), "fade 1 end": (1.64, 1.73),
              "t release 1": (1.719, 1.775), "fade 2 end": (1.89, 2.04), "t release 2": (2.035, 2.092),
              "fade 3 end": (2.29, 2.42)}
    rows = {}
    for name, (a, b) in events.items():
        r = {}
        for k in bands:
            e = env[k]; s = (tt >= a) & (tt < b); es = e[s]
            i0 = int(np.argmax(es)); top = float(es[i0]); fl = floor[k]
            best = 0.0; depth5 = None
            for i in range(i0, len(es) - 3):
                if es[i + 3] < fl + 10:
                    break
                best = max(best, (es[i] - es[i + 3]) / 3.0)
            j5 = min(i0 + 5, len(es) - 1)
            depth5 = float(top - np.min(es[i0:j5 + 1]))        # how far it falls within 5 ms of its peak
            r[f"{k[0]}-{k[1]}"] = dict(peak_above_floor_db=round(top - fl, 1), steepest_db_per_ms=round(best, 2),
                                       fall_within_5ms_db=round(depth5, 1))
        rows[name] = r
    return rows


def make_fake(x_real, sr, real_runs, f0_ts, f0, seed=1, jitter=0.0031, shimmer_db=0.25):
    """Step 1's fake recording (same mouth, pitch track, background), with the period jitter as an argument.
    0.0031 per period gives local jitter ~0.35 %, his steady sounds' (Step 1: 0.2-0.5 %)."""
    rng = np.random.default_rng(seed)
    n = len(x_real); y = np.zeros(n)
    ff = np.where(f0 > 0, f0, np.nan)
    for run in real_runs:
        b = [run[0]]
        while b[-1] < run[-1]:
            fl = np.interp(b[-1], f0_ts[np.isfinite(ff)], ff[np.isfinite(ff)])
            b.append(b[-1] + (1 / fl) * (1 + rng.normal(0, jitter)))
        b = np.array(b)
        g = 10 ** (rng.normal(0, shimmer_db, len(b) - 1) / 20)
        i0, i1 = int(b[0] * sr), int(b[-1] * sr)
        t = np.arange(i0, i1) / sr
        n_c = np.clip(np.searchsorted(b, t, side="right") - 1, 0, len(b) - 2)
        frac = (t - b[n_c]) / (b[n_c + 1] - b[n_c])
        phi = 2 * np.pi * (n_c + frac)
        finst = 1 / (b[n_c + 1] - b[n_c])
        gt = np.interp(t, (b[:-1] + b[1:]) / 2, g)
        K = int(M.FMAX // finst.min()) + 2
        grid = np.arange(t[0], t[-1] + 0.001, 0.001)
        fgrid = np.interp(grid, t, finst)
        ks = np.arange(1, K + 1)
        CG = np.array([S1.source(ks * fg) * S1.allpole_response(ks * fg, S1.formants_at(tg), sr)
                       for tg, fg in zip(grid, fgrid)])
        sig = np.zeros(len(t))
        for k in ks:
            Cg = np.where(k * fgrid < M.FMAX + 1500, CG[:, k - 1], 0)
            sig += np.interp(t, grid, np.abs(Cg)) * np.cos(k * phi + np.interp(t, grid, np.unwrap(np.angle(Cg))))
        y[i0:i1] += gt * sig
    vm = np.zeros(n, bool)
    for r in real_runs:
        vm[int(r[0] * sr):int(r[-1] * sr)] = True
    y *= np.sqrt(np.mean(x_real[vm] ** 2)) / np.sqrt(np.mean(y[vm] ** 2))
    pz = x_real[int(C.PAUSE[0] * sr):int(C.PAUSE[1] * sr)]
    f_w, P = signal.welch(pz, sr, nperseg=1024)
    Wf = np.fft.rfft(rng.normal(0, 1, n)); fr = np.fft.rfftfreq(n, 1 / sr)
    nz = np.fft.irfft(Wf * np.sqrt(np.interp(fr, f_w, P)), n)
    nz *= np.sqrt(np.mean(pz ** 2)) / np.sqrt(np.mean(nz ** 2))
    return y, nz


def room_ir(sr, drr_db, t60, seed=7, pre_ms=1.0):
    """A direct sound plus a diffuse tail (noise x exponential decay) whose energy is drr_db below the direct's."""
    rng = np.random.default_rng(seed)
    n = int(t60 * 1.2 * sr)
    t = np.arange(n) / sr
    tail = rng.normal(0, 1, n) * np.exp(-6.91 * t / t60)
    tail[: int(pre_ms * 1e-3 * sr)] = 0
    tail *= np.sqrt(10 ** (-drr_db / 10) / np.sum(tail ** 2))
    h = tail; h[0] = 1.0
    return h


def frames_arrays(frames, seg_of):
    K = 40
    return dict(t=np.array([f["t"] for f in frames]), f=np.array([f["f"] for f in frames]),
                seg=np.array(seg_of),
                amp=np.array([np.pad(f["amp"], (0, max(0, K - f["K"])))[:K] for f in frames]),
                floor=np.array([np.pad(f["floor"], (0, max(0, K - f["K"])), constant_values=True)[:K] for f in frames]),
                snr_db=np.array([np.pad(f["snr_db"], (0, max(0, K - f["K"])), constant_values=np.nan)[:K]
                                 for f in frames]))


BANDS = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]
SWEEPS = [(0, 5), (5, 15), (15, 40), (40, 1e9)]


def ripple_stat(A, snr_min=25.0, edge_s=0.0):
    """Each harmonic's level relative to the 1st (his shimmer moves all together and cancels), as second differences
    across frames 3 cycles apart (not overlapping), in the steady voiced sounds. Returns the spread (robust sd of one
    frame, dB) per band of frequency and per band of 'sweep' (how far the harmonic moved in Hz between frames)."""
    labels = [s[0] for s in C.SEGMENTS]
    d2s, fs, sws = [], [], []
    for s in np.unique(A["seg"]):
        if s < 0 or labels[s] in C.NOISY or labels[s] == "fade":
            continue
        js = np.where(A["seg"] == s)[0]
        if edge_s > 0:                            # the steady middle only: away from the joins
            _, a_, b_ = C.SEGMENTS[s]
            js = js[(A["t"][js] >= a_ + edge_s) & (A["t"][js] <= b_ - edge_s)]
        for ph in range(M.NCYC):
            sub = js[ph::M.NCYC]
            if len(sub) < 3:
                continue
            L = 20 * np.log10(np.maximum(A["amp"][sub], 1e-12))
            D = L - L[:, :1]
            ok = (~A["floor"][sub]) & (np.nan_to_num(A["snr_db"][sub], nan=-99) > snr_min)
            ok = ok & ok[:, :1]
            for i in range(1, len(sub) - 1):
                k = np.arange(2, 41)
                good = ok[i - 1, 1:] & ok[i, 1:] & ok[i + 1, 1:]
                d2 = D[i - 1, 1:] - 2 * D[i, 1:] + D[i + 1, 1:]
                f0 = A["f"][sub[i]]
                sweep = k * abs(A["f"][sub[i + 1]] - A["f"][sub[i - 1]]) / 2
                d2s += list(d2[good]); fs += list((k * f0)[good]); sws += list(sweep[good])
    d2s, fs, sws = map(np.asarray, (d2s, fs, sws))
    def sd(v):
        return float(1.4826 * np.median(np.abs(v - np.median(v))) / np.sqrt(6)) if len(v) >= 20 else None
    out = dict(n=int(len(d2s)), all=sd(d2s),
               by_band={f"{a}-{b}": dict(n=int(np.sum((fs >= a) & (fs < b))), sd_db=sd(d2s[(fs >= a) & (fs < b)]))
                        for a, b in BANDS},
               by_sweep={f"{a}-{b if b < 1e8 else 'up'}": dict(n=int(np.sum((sws >= a) & (sws < b))),
                                                              sd_db=sd(d2s[(sws >= a) & (sws < b)]))
                         for a, b in SWEEPS})
    # the room's fingerprint: at a fixed frequency, does the spread grow with the sweep?
    out["band_by_sweep"] = {f"{a}-{b}": {f"{c}-{d if d < 1e8 else 'up'}":
                                         dict(n=int(np.sum((fs >= a) & (fs < b) & (sws >= c) & (sws < d))),
                                              sd_db=sd(d2s[(fs >= a) & (fs < b) & (sws >= c) & (sws < d)]))
                                         for c, d in SWEEPS} for a, b in BANDS}
    return out


def _fake_job(args):
    drr, t60, seed, runs, f0_ts, f0 = args
    x, sr, _ = C.load()
    y, nz = make_fake(x, sr, runs, f0_ts, f0, seed=seed)
    if drr is not None:
        y = signal.fftconvolve(y, room_ir(sr, drr, t60, seed=seed + 100))[:len(y)]
    res = S1.pipeline(y + nz, sr)
    FA = frames_arrays(res["frames"], res["seg_of"])
    return dict(drr_db=drr, t60_s=t60, seed=seed, stat=ripple_stat(FA), steady=ripple_stat(FA, edge_s=0.02))


def room(workers=4):
    import os, multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"                       # one thread per worker (the spawned workers inherit this)
    t0 = time.time()
    out = dict(endings=ending_decays())
    z = np.load(OUT / "step1_clip.npz")
    A = dict(t=z["t"], f=z["f"], seg=z["seg"], amp=z["amp"], floor=z["floor"], snr_db=z["snr_db"])
    out["his_clip"] = ripple_stat(A)
    out["his_clip_steady"] = ripple_stat(A, edge_s=0.02)
    print("his clip:", json.dumps(out["his_clip"]), flush=True)
    x, sr, _ = C.load()
    real = S1.pipeline(x, sr)                     # his pitch track and runs, once, for every fake
    print(f"his pipeline done {time.time() - t0:.0f} s", flush=True)
    jobs = [(None, None, s_) for s_ in (1, 2)] + [(d, T, 1) for T in (0.15, 0.3) for d in (30, 20, 15, 10)]
    jobs = [j + (real["runs"], real["f0_ts"], real["f0"]) for j in jobs]
    out["fakes"] = []
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_fake_job, jobs):
            out["fakes"].append(r)
            print(f"{time.time() - t0:.0f} s", r["drr_db"], r["t60_s"], r["seed"], json.dumps(r["stat"]), flush=True)
    out["fakes"].sort(key=lambda r: (r["drr_db"] is not None, r["t60_s"] or 0, -(r["drr_db"] or 0), r["seed"]))
    out["seconds"] = round(time.time() - t0)
    json.dump(out, open(OUT / "step6_room.json", "w"), indent=1, ensure_ascii=False, default=_j)
    return out


# ---------------------------------------------------------------- 6.3 starts and stops; 6.4 the joins; 6.5 hiss
def _his_frames():
    z = np.load(OUT / "step1_clip.npz")
    amp, fl = z["amp"], z["floor"]
    P = np.where(fl, 0.0, amp ** 2)
    lev = 10 * np.log10(np.sum(P, 1) + 1e-30)
    h = 20 * np.log10(np.maximum(amp, 1e-12))
    return dict(t=z["t"], f=z["f"], seg=z["seg"], amp=amp, floor=fl, lev=lev, H1=h[:, 0], H2=h[:, 1],
                H2_floor=fl[:, 1], marks=z["marks_praat"])


def _env(x, sr, lo, hi, hop_s=0.0005, win_s=0.001):
    y = signal.sosfiltfilt(signal.butter(4, [lo, hi], btype="band", fs=sr, output="sos"), x)
    hop = int(hop_s * sr); w = np.hanning(int(win_s * sr) * 2); w /= w.sum()
    e = np.convolve(y ** 2, w, "same")[::hop]
    return np.arange(len(e)) * hop / sr, 10 * np.log10(e + 1e-30)


def starts_stops():
    F = _his_frames()
    runs = json.load(open(OUT / "step1_clip.json"))["runs"]
    x, sr, _ = C.load()
    out = dict(runs=[])
    for r in runs:
        a, b = r["start"], r["end"]
        js = np.where((F["t"] >= a) & (F["t"] <= b))[0]
        t = F["t"][js]
        on = js[t <= a + 0.06]; st_on = js[(t > a + 0.03) & (t <= a + 0.06)]
        off = js[t >= b - 0.08]; st_off = js[(t >= b - 0.13) & (t < b - 0.08)]
        ref_on = float(np.median(F["lev"][st_on])); ref_off = float(np.median(F["lev"][st_off]))
        reach = next((float(F["t"][j] - a) for j in on if F["lev"][j] >= ref_on - 3), None)
        n5 = on[:5]
        rise = float(np.polyfit(np.arange(len(n5)), F["lev"][n5], 1)[0]) if len(n5) >= 3 else None
        n10 = off[-10:]
        fall = float(np.polyfit(np.arange(len(n10)), F["lev"][n10], 1)[0]) if len(n10) >= 3 else None
        def h12(js_):
            ok = ~F["H2_floor"][js_]
            return float(np.median((F["H1"] - F["H2"])[js_][ok])) if ok.any() else None
        out["runs"].append(dict(
            start_s=round(a, 4), end_s=round(b, 4), cycles=r["cycles"],
            onset=dict(first_frame_re_steady_db=round(float(F["lev"][on[0]] - ref_on), 1),
                       ms_to_within_3db=None if reach is None else round(1000 * reach, 1),
                       rise_db_per_cycle_first5=None if rise is None else round(rise, 2),
                       f0_first_hz=round(float(F["f"][on[0]]), 1), f0_steady_hz=round(float(np.median(F["f"][st_on])), 1),
                       h1_h2_first_db=h12(on[:3]), h1_h2_steady_db=h12(st_on)),
            offset=dict(last_frame_re_steady_db=round(float(F["lev"][off[-1]] - ref_off), 1),
                        fall_db_per_cycle_last10=None if fall is None else round(fall, 2),
                        f0_last_hz=round(float(F["f"][off[-1]]), 1), f0_before_hz=round(float(np.median(F["f"][st_off])), 1),
                        h1_h2_last_db=h12(off[-3:]), h1_h2_before_db=h12(st_off))))
    # the releases (p, t, t): the instant the 2-8 kHz band jumps 20 dB above its previous 10 ms
    rel = {}
    tt, e = _env(x, sr, 2000, 8000)
    for lab, (a, b) in {"p": (1.44, 1.50), "t1": (1.70, 1.77), "t2": (2.01, 2.09)}.items():
        s = np.where((tt >= a) & (tt < b))[0]
        r_i = None
        for i in s:
            prev = e[max(i - 20, 0):i]
            if len(prev) >= 10 and e[i] > np.median(prev) + 20:
                r_i = i; break
        r_t = float(tt[r_i])
        pk = int(s[0] + np.argmax(e[s]))
        nxt = [rr["start"] for rr in runs if rr["start"] > r_t][0]
        prev_voice = [rr["end"] for rr in runs if rr["end"] < r_t]
        rel[lab] = dict(release_s=round(r_t, 4), peak_s=round(float(tt[pk]), 4),
                        voice_onset_time_ms=round(1000 * (nxt - r_t), 1),
                        closure_ms=None if lab == "p" or not prev_voice else round(1000 * (r_t - prev_voice[-1]), 1))
    out["releases"] = rel
    # the ɕ: rise and fall of the hiss (6-15 kHz; lower bands hold the iː's own resonances), against its plateau.
    # The iː before it already sits 10-15 dB below the plateau here, so the rise is timed from the iː's level.
    tt, e = _env(x, sr, 6000, 15000, hop_s=0.0005, win_s=0.002)
    s = (tt >= 0.90) & (tt <= 1.20)
    ts, es = tt[s], e[s]
    plat = float(np.median(es[(ts >= 1.04) & (ts <= 1.09)]))
    base = float(np.median(es[(ts >= 0.90) & (ts <= 0.97)]))
    def cross(lev, after, rising):
        for t_, v in zip(ts, es):
            if t_ >= after and ((v >= lev) if rising else (v <= lev)):
                return float(t_)
    r_lo, r3 = cross(base + 3, 0.98, True), cross(plat - 3, 0.98, True)
    f3, f20 = cross(plat - 3, 1.09, False), cross(plat - 20, 1.09, False)
    out["hiss_ɕ"] = dict(band_Hz=[6000, 15000], plateau_dbfs_band=round(plat, 1),
                         iː_before_re_plateau_db=round(base - plat, 1),
                         rise_from_iː_plus3_to_minus3_ms=round(1000 * (r3 - r_lo), 1), rise_starts_s=round(r_lo, 4),
                         fall_minus3_to_minus20_ms=round(1000 * (f20 - f3), 1), fall_minus20_at_s=round(f20, 4),
                         voicing_under_it_until_s=round(runs[0]["end"], 4))
    return out


GRID = np.geomspace(300, 3500, 14)


def _envelope(F, j):
    """A frame's levels on a fixed frequency grid (dB), from its values only (no upper limits)."""
    k = np.arange(1, 41); fk = k * F["f"][j]
    ok = (~F["floor"][j]) & (fk <= 8000)
    if ok.sum() < 4:
        return None
    L = 20 * np.log10(np.maximum(F["amp"][j][ok], 1e-12)); fq = fk[ok]
    E = np.interp(np.log(GRID), np.log(fq), L, left=np.nan, right=np.nan)
    return E


def joins():
    F = _his_frames()
    segs = C.SEGMENTS
    out = []
    for i in range(1, 9):                    # the boundaries inside his first phrase: nː|ã ... n|iː
        la, a0, a1 = segs[i - 1]; lb, b0, b1 = segs[i]
        bnd = a1
        before = np.where((F["t"] >= max(a0 + 0.015, bnd - 0.05)) & (F["t"] <= bnd - 0.015))[0]
        after = np.where((F["t"] >= bnd + 0.015) & (F["t"] <= min(b1 - 0.015, bnd + 0.05)))[0]
        span = np.where((F["t"] >= max(a0, bnd - 0.06)) & (F["t"] <= min(b1, bnd + 0.06)))[0]
        EB = np.array([e for e in (_envelope(F, j) for j in before) if e is not None])
        EA = np.array([e for e in (_envelope(F, j) for j in after) if e is not None])
        if len(EB) < 2 or len(EA) < 2:
            out.append(dict(join=f"{la}|{lb}", boundary_s=bnd, note="too few frames")); continue
        mb, ma = np.nanmean(EB, 0), np.nanmean(EA, 0)
        use = np.isfinite(mb) & np.isfinite(ma)
        d = (ma - mb)[use]
        prog, tt, dev = [], [], []
        for j in span:
            e = _envelope(F, j)
            if e is None or not np.all(np.isfinite(e[use])):
                continue
            v = e[use] - mb[use]
            p = float(v @ d / (d @ d)); prog.append(p); tt.append(F["t"][j])
            dev.append(float(np.sqrt(np.mean((v - p * d) ** 2))))
        prog, tt = np.array(prog), np.array(tt)
        if np.sqrt(np.mean(d ** 2)) < 8.0:
            out.append(dict(join=f"{la}|{lb}", boundary_s=bnd, change_rms_db=round(float(np.sqrt(np.mean(d ** 2))), 1),
                            note="not timed: the two sounds differ by under 8 dB rms where both are measured",
                            track=dict(t=np.round(tt, 4).tolist(), progress=np.round(prog, 3).tolist())))
            continue
        ps = np.convolve(prog, np.ones(3) / 3, "same")      # 3-cycle smoothing (frames overlap anyway)
        def first(th):
            k = np.where(ps >= th)[0]
            return float(tt[k[0]]) if len(k) else None
        t10, t50, t90 = first(0.1), first(0.5), first(0.9)
        out.append(dict(join=f"{la}|{lb}", boundary_s=bnd, change_rms_db=round(float(np.sqrt(np.mean(d ** 2))), 1),
                        t10_s=t10, t50_s=t50, t90_s=t90,
                        duration_10_90_ms=None if (t10 is None or t90 is None) else round(1000 * (t90 - t10), 1),
                        midpoint_re_boundary_ms=None if t50 is None else round(1000 * (t50 - bnd), 1),
                        path_off_straight_rms_db=round(float(np.median(dev)), 2),
                        track=dict(t=np.round(tt, 4).tolist(), progress=np.round(prog, 3).tolist())))
    return out


def hiss_spectra():
    x, sr, _ = C.load()
    nwin, hop = 256, 64
    def spec(a, b):
        seg = x[int(a * sr):int(b * sr)]
        f, t, S = signal.stft(seg, sr, window="hann", nperseg=nwin, noverlap=nwin - hop, boundary=None)
        return f, np.abs(S) ** 2
    f, Pn = spec(C.PAUSE[0] + 0.02, C.PAUSE[1] - 0.02)
    edges = list(400 * 2 ** (np.arange(0, 30) / 3)); edges = [e for e in edges if e < 15500] + [15500]
    merged = [edges[0]]
    for e in edges[1:]:                                     # each band at least 2 FFT bins wide
        if np.sum((f >= merged[-1]) & (f < e)) >= 2:
            merged.append(e)
    if merged[-1] != 15500:
        merged[-1] = 15500
    bands = list(zip(merged[:-1], merged[1:]))
    win = {"ɕ": (1.02, 1.11), "ɕ first third": (1.02, 1.05), "ɕ middle third": (1.05, 1.08), "ɕ last third": (1.08, 1.11),
           "p": (1.469, 1.494), "t1": (1.721, 1.767), "t2": (2.037, 2.088)}
    out = dict(bands_Hz=[[round(a), round(b)] for a, b in bands], window_samples=nwin, hop_samples=hop)
    for lab, (a, b) in win.items():
        _, P = spec(a, b)
        rows = []
        n_eff = max(P.shape[1] * hop / nwin * 1.5, 1.0)       # windows overlap 4x; ~1.5 independent per window length
        for (fa, fb) in bands:
            k = (f >= fa) & (f < fb)
            pw = P[k].mean(0); bg = float(Pn[k].mean())
            m_ = float(pw.mean()); sd = float(pw.std() / np.sqrt(n_eff))
            above = m_ - bg
            if above <= 0:
                rows.append(dict(level_db=None, above_bg_db=None, errbar_db=None)); continue
            lev = 10 * np.log10(above)
            eb = 10 * np.log10((above + sd) / above)
            rows.append(dict(level_db=round(lev, 1), above_bg_db=round(10 * np.log10(m_ / bg), 1), errbar_db=round(eb, 2)))
        out[lab] = rows
    return out

# ---------------------------------------------------------------- 6.1b the codec's effect on the readings
def _codec_roundtrip(y, sr, bitrate, tag, channels=1):
    """y through ffmpeg's AAC encoder and back (48 kHz; mono, or the same signal on two channels as in his clip).
    Our own fake only; nothing downloaded is run."""
    import subprocess, soundfile as sf, tempfile, os
    d = Path(tempfile.mkdtemp(dir=ROOT / "out/onemouth"))
    src, enc, dec = d / f"{tag}.wav", d / f"{tag}.m4a", d / f"{tag}_dec.wav"
    peak = np.abs(y).max()
    yy = y / peak * 0.5
    sf.write(src, yy if channels == 1 else np.stack([yy, yy], 1), sr, subtype="PCM_16")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:a", "aac", "-b:a", bitrate, str(enc)],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(enc), "-ar", str(sr), str(dec)], check=True)
    z, _ = sf.read(dec)
    z = z if z.ndim == 1 else z.mean(1)
    # the encoder adds a delay at the start: align by cross-correlation on the first second
    n = min(len(z), len(y))
    c = signal.correlate(z[:sr], (y / peak * 0.5)[:sr], mode="full", method="fft")
    lag = int(np.argmax(c) - (sr - 1))
    z = np.roll(z, -lag)[:len(y)] if lag >= 0 else np.concatenate([np.zeros(-lag), z])[:len(y)]
    if len(z) < len(y):
        z = np.concatenate([z, np.zeros(len(y) - len(z))])
    for q in (src, enc, dec):
        os.remove(q)
    os.rmdir(d)
    return z * peak / 0.5, lag


def _codec_job(args):
    bitrate, channels, runs, f0_ts, f0 = args
    x, sr, _ = C.load()
    y, nz = make_fake(x, sr, runs, f0_ts, f0, seed=1)
    clean = y + nz
    if bitrate is None:
        res = S1.pipeline(clean, sr); lag = 0; coded = clean
    else:
        coded, lag = _codec_roundtrip(clean, sr, bitrate, f"fake_{bitrate}_{channels}", channels)
        res = S1.pipeline(coded, sr)
    # the low-pass the codec left: top 250 Hz band with content in loud frames
    f, t, S = signal.stft(coded, sr, nperseg=2048, noverlap=1536)
    P = 10 * np.log10(np.abs(S) ** 2 + 1e-30); lev = 10 * np.log10(np.mean(np.abs(S) ** 2, 0) + 1e-30)
    loud = lev > np.percentile(lev, 85)
    top = []
    for j in np.where(loud)[0]:
        k = np.where(P[(f >= 8000), j] > np.max(P[:, j]) - 70)[0]
        top.append(float(f[f >= 8000][k[-1]]) if len(k) else 8000.0)
    return dict(bitrate=bitrate, channels=channels, lag=lag, top_Hz_median=float(np.median(top)),
                frames=[dict(t=fr["t"], K=fr["K"], amp=fr["amp"].tolist(), floor=fr["floor"].tolist(),
                             sig_db=fr["sig_db"].tolist()) for fr in res["frames"]])


LOWPASS = {("64k", 1): 17918, ("96k", 1): 20977, ("128k", 1): 23648, ("64k", 2): 12457, ("96k", 2): 17953}


def codec(workers=4):
    import os, multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    x, sr, _ = C.load()
    real = S1.pipeline(x, sr)
    jobs = [(b, c, real["runs"], real["f0_ts"], real["f0"])
            for b, c in ((None, 1), ("64k", 1), ("96k", 1), ("128k", 1), ("64k", 2), ("96k", 2))]
    with mp.get_context("spawn").Pool(workers) as p:
        R = p.map(_codec_job, jobs)
    base = R[0]
    bt = np.array([fr["t"] for fr in base["frames"]])
    out = dict(rows=[])
    for r in R[1:]:
        dz, dd = [], []
        for fr in r["frames"]:
            j = int(np.argmin(np.abs(bt - fr["t"])))
            if abs(bt[j] - fr["t"]) > 0.0005:
                continue
            b = base["frames"][j]; K = min(b["K"], fr["K"])
            A0, A1 = np.array(b["amp"][:K]), np.array(fr["amp"][:K])
            ok = ~(np.array(b["floor"][:K]) | np.array(fr["floor"][:K]))
            d = 20 * np.log10(np.maximum(A1, 1e-12) / np.maximum(A0, 1e-12))[ok]
            sgm = np.array(b["sig_db"][:K])[ok]
            dd += list(d); dz += list(d / np.maximum(sgm, 1e-3))
        dd, dz = np.abs(np.array(dd)), np.abs(np.array(dz))
        out["rows"].append(dict(bitrate=r["bitrate"], channels=r["channels"],
                                lowpass_Hz=LOWPASS.get((r["bitrate"], r["channels"])), encoder_delay_samples=r["lag"],
                                readings=int(len(dd)), median_abs_db=float(np.median(dd)),
                                p95_abs_db=float(np.percentile(dd, 95)),
                                median_abs_errbars=float(np.median(dz)), p95_abs_errbars=float(np.percentile(dz, 95)),
                                share_over_1_errbar=float(np.mean(dz > 1))))
    out["note"] = ("ffmpeg's AAC encoder on a fake (Step 1's, his pitch track, no room). lowpass_Hz: where that "
                   "encoder cuts white noise at that setting (measured 12-16); his clip's encoder cut at 15.5 kHz, "
                   "between the two-channel 64k and 96k settings. Readings compared with the same fake uncoded.")
    json.dump(out, open(OUT / "step6_codec.json", "w"), indent=1, default=_j)
    print(json.dumps(out, indent=1, default=_j))
    return out

# ---------------------------------------------------------------- plots
INK, MUTED, VAL, LIM, HISS = "#1f2328", "#6e7781", "#2f6fdf", "#9aa3ad", "#d4691e"


def plots():
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams.update({"axes.edgecolor": MUTED, "axes.labelcolor": INK, "xtick.color": MUTED, "ytick.color": MUTED,
                         "axes.grid": True, "grid.color": "#e6e8eb", "grid.linewidth": 0.6, "font.size": 8})
    S1j = json.load(open(OUT / "step1_clip.json"))
    shape = json.load(open(OUT / "step6_shape.json"))
    hiss = shape["hiss"]; hb = np.array(hiss["bands_Hz"], float); hc = np.sqrt(hb[:, 0] * hb[:, 1])
    hiss_of = {9: "ɕ", 10: "p", 13: "t1", 16: "t2"}
    segs = S1j["segments"]
    fig, axs = plt.subplots(4, 5, figsize=(16, 11), sharex=True, sharey=True)
    for ax, sg in zip(axs.flat, segs):
        f0 = sg.get("f0_median")
        if f0 is not None:
            L = np.array(sg["level_db_median"], float); E = np.array(sg["errbar_db_median"], float)
            fs = np.array(sg["floor_share_per_harmonic"], float); fk = f0 * np.arange(1, len(L) + 1)
            v = fs < 0.5
            ax.errorbar(fk[v], L[v], yerr=E[v], fmt="o", ms=3, color=VAL, ecolor=VAL, elinewidth=0.8, capsize=0,
                        label="harmonic (value, ±1 error bar)")
            ax.plot(fk[~v], L[~v], "v", ms=3.5, color=LIM, label="harmonic at the background (upper limit)")
        else:
            L = np.array([-40.0]); v = np.array([True])            # no voicing: the burst's shape alone
        if sg["i"] in hiss_of:
            rows = hiss[hiss_of[sg["i"]]]
            y = np.array([np.nan if r["level_db"] is None else r["level_db"] for r in rows], float)
            # the hiss is a power per band; put it on the harmonics' scale by its level per 1/3 octave (shape only)
            ax.plot(hc, y - np.nanmax(y) + np.nanmax(L[v]) if v.any() else y, "-", color=HISS, lw=1.6,
                    label="hiss/burst, 1/3 octave (shape, peak aligned)")
        ax.set_xscale("log"); ax.set_xlim(180, 16000); ax.set_ylim(-95, -10)
        ax.set_title(f"{sg['i']}  {sg['label']}  {sg['start']:.2f}-{sg['end']:.2f} s" +
                     (f"  f0 {f0:.0f} Hz" if f0 else "  (not voiced)"), color=INK)
    for ax in axs.flat[len(segs):]:
        ax.axis("off")
    h, l = axs.flat[9].get_legend_handles_labels()
    axs.flat[-1].legend(h, l, loc="center", frameon=False)
    for ax in axs[-1]:
        ax.set_xlabel("frequency (Hz)")
    for ax in axs[:, 0]:
        ax.set_ylabel("level (dB re full scale)")
    fig.suptitle("Step 6: every sound of his clip, measured (median over its frames; Step 1's harmonics with error "
                 "bars; Step 6's hiss)", color=INK)
    fig.tight_layout(rect=(0, 0, 1, 0.97)); fig.savefig(OUT / "step6_sounds.png", dpi=110); plt.close(fig)

    # the joins: progress from one sound's spectrum to the next
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cols = ["#2f6fdf", "#d4691e", "#2a9d5c", "#a64ca6", "#c23b3b", "#4a8fa8", "#8a6d1f", "#555b66"]
    for c, j in zip(cols, shape["joins"]):
        tr = j["track"]
        if "note" in j or not tr["t"]:
            continue
        ax.plot(1000 * (np.array(tr["t"]) - j["boundary_s"]), tr["progress"], "-", color=c, lw=1.4,
                label=f"{j['join']}  ({j['duration_10_90_ms']} ms, 10-90 %)")
    ax.axhline(0, color=MUTED, lw=0.6); ax.axhline(1, color=MUTED, lw=0.6); ax.axvline(0, color=MUTED, lw=0.6, ls=":")
    ax.set_xlabel("time from the transcription's boundary (ms)"); ax.set_ylabel("progress (0 = first sound, 1 = next)")
    ax.set_ylim(-0.6, 1.6); ax.legend(frameon=False, fontsize=7, loc="upper left")
    ax.set_title("Step 6: the joins in his first phrase", color=INK)
    fig.tight_layout(); fig.savefig(OUT / "step6_joins.png", dpi=130); plt.close(fig)

    p = OUT / "step6_room.json"
    if p.exists():
        R = json.load(open(p))
        keys = list(R["his_clip"]["by_sweep"])[:3]
        xs = np.arange(len(keys))
        ramp = {None: "#9aa3ad", 30: "#bcd6f5", 20: "#7fb0ea", 15: "#3f7fdc", 10: "#123f8f"}
        fig, axs = plt.subplots(1, 3, figsize=(13, 4.3), sharey=True)
        for ax, band in zip(axs, ["0-1000", "1000-2000", "2000-4000"]):
            def ys(st):
                return [st["band_by_sweep"][band][k]["sd_db"] for k in keys]
            for r in R["fakes"]:
                if r["t60_s"] in (None, 0.3):
                    lab = "fake, no room" if r["drr_db"] is None else f"fake, room {r['drr_db']} dB below (T60 0.3 s)"
                    y = [np.nan if v is None else v for v in ys(r["stat"])]
                    ax.plot(xs, y, "-o", ms=3, lw=1.2, color=ramp[r["drr_db"]], label=lab)
            y = [np.nan if v is None else v for v in ys(R["his_clip"])]
            ax.plot(xs, y, "-s", ms=5, lw=2.4, color=HISS, label="his clip")
            ax.set_xticks(xs, [k + " Hz" for k in keys]); ax.set_title(f"harmonics at {band} Hz", color=INK)
            ax.set_xlabel("how far the harmonic moved between frames")
        axs[0].set_ylabel("spread of a harmonic's level re the 1st (dB, one frame)")
        h, l = axs[0].get_legend_handles_labels(); seen = {}
        for hh, ll in zip(h, l):
            seen.setdefault(ll, hh)
        axs[0].legend(seen.values(), seen.keys(), frameon=False, fontsize=7, loc="upper left")
        fig.suptitle("Step 6: the room's ripple test (fakes through known rooms, and his clip)", color=INK)
        fig.tight_layout(); fig.savefig(OUT / "step6_room.png", dpi=130); plt.close(fig)

if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "chain"
    if a == "chain":
        r = chain()
        json.dump(r, open(OUT / "step6_chain.json", "w"), indent=1, ensure_ascii=False, default=_j)
        print(json.dumps(r, indent=1, ensure_ascii=False, default=_j)[:4000])
    elif a == "room":
        room()
    elif a == "codec":
        codec()
    elif a == "plots":
        plots()
    elif a == "shape":
        r = dict(starts_stops=starts_stops(), joins=joins(), hiss=hiss_spectra())
        json.dump(r, open(OUT / "step6_shape.json", "w"), indent=1, ensure_ascii=False, default=_j)
        print(json.dumps(dict(starts_stops=r["starts_stops"],
                              joins=[{k: v for k, v in j.items() if k != "track"} for j in r["joins"]]),
                         indent=1, ensure_ascii=False, default=_j))
