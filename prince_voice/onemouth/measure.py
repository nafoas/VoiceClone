"""Reading the recording: his cycles, his harmonics and their error bars (ONE_MOUTH_PLAN §4, WORKPLAN Step 1).

Nothing here changes the clip. Everything returns numbers about it.

- Cycle marks by two independent methods: Praat's point process (cc), and SEDREAMS (Drugman & Dutoit 2009/2012:
  the mean-based signal brackets each cycle; the closing instant is the strongest peak of the linear-prediction
  residual inside the bracket).
- Harmonics: in a window of 3 cycles around each cycle mark, every harmonic up to 8 kHz is fitted directly to the
  waveform (weighted least squares) with a gliding pitch, f(t) = f + alpha t, whose two numbers are themselves
  fitted. So glides and his high pitch are handled without any assumption about his mouth.
- Error bars per harmonic, two parts:
  (a) the background: the same fit made on the pause (pure background) at many places, with the frame's own pitch
      and window. The spread of what the fit "finds" in pure background is how much background each reading holds.
  (b) cycle to cycle: second differences of each harmonic's level across non-overlapping frames of a steady sound.
  The error bar is the larger of the two (b already contains a, so they are not added).
"""
import numpy as np
from scipy import signal
from scipy.optimize import minimize
import parselmouth
from parselmouth.praat import call

FMAX = 8000.0     # harmonics measured up to here (above ~8 kHz the clip is at its noise floor, ONE_MOUTH_PLAN 4.5)
NCYC = 3          # cycles per analysis window
CAP_DB = 20.0     # an error bar this large means "at the floor, carries no information"
FLOOR_X = 10 ** (10 / 20)   # readings under 10 dB above the background are upper limits, not values


# ---------------------------------------------------------------- cycle marks, method A: Praat
def praat_marks(x, sr, fmin=150.0, fmax=600.0):
    snd = parselmouth.Sound(x, sampling_frequency=sr)
    pitch = call(snd, "To Pitch (cc)", 0.0025, fmin, 15, "no", 0.03, 0.45, 0.01, 0.35, 0.14, fmax)
    pp = call([snd, pitch], "To PointProcess (cc)")
    n = int(call(pp, "Get number of points"))
    marks = np.array([call(pp, "Get time from index", i) for i in range(1, n + 1)])
    ts = pitch.xs(); f0 = pitch.selected_array["frequency"]
    return marks, ts, f0


# ---------------------------------------------------------------- cycle marks, method B: SEDREAMS
def _lpc(frame, order):
    r = np.correlate(frame, frame, "full")[len(frame) - 1:len(frame) + order]
    if r[0] <= 0:
        return np.r_[1.0, np.zeros(order)]
    r[0] *= 1.0 + 1e-9
    from scipy.linalg import solve_toeplitz
    a = solve_toeplitz(r[:order], -r[1:order + 1])
    return np.r_[1.0, a]


def lp_residual(x, fs, order=18, win=0.025, hop=0.005):
    """Frame-wise LPC inverse filtering, overlap-added with Hann windows."""
    N = int(win * fs); H = int(hop * fs); w = np.hanning(N)
    res = np.zeros(len(x)); norm = np.zeros(len(x))
    pre = np.r_[x[0], x[1:] - 0.97 * x[:-1]]
    for s in range(0, len(x) - N, H):
        fr = pre[s:s + N] * w
        a = _lpc(fr, order)
        e = signal.lfilter(a, [1.0], x[s:s + N])
        res[s:s + N] += e * w; norm[s:s + N] += w
    return res / np.maximum(norm, 1e-9)


def sedreams_marks(x, sr, f0_med, voiced_spans):
    """GCIs at 16 kHz (parabolic peak refinement), returned in seconds."""
    fs = 16000
    y16 = signal.resample_poly(x, fs, sr)
    res = lp_residual(y16, fs)
    T0 = fs / f0_med
    N = int(round(1.75 * T0 / 2)); w = np.blackman(2 * N + 1); w /= w.sum()
    hp = signal.butter(2, 50, "hp", fs=fs, output="sos")
    mbs = np.convolve(signal.sosfiltfilt(hp, y16), w, "same")
    vmask = np.zeros(len(y16), bool)
    for a, b in voiced_spans:
        vmask[int(a * fs):int(b * fs)] = True
    s = np.sign(np.mean((res[vmask] - res[vmask].mean()) ** 3)) or 1.0  # polarity: the long tail holds the GCIs
    r = s * res
    mins, _ = signal.find_peaks(-mbs, distance=int(0.6 * T0))
    maxs, _ = signal.find_peaks(mbs, distance=int(0.6 * T0))
    out = []
    for m in mins:
        if not vmask[m]:
            continue
        nxt = maxs[maxs > m]
        if len(nxt) == 0 or nxt[0] - m > 1.2 * T0:
            continue
        a, b = m, nxt[0]
        k = a + int(np.argmax(r[a:b + 1]))
        if 0 < k < len(r) - 1:   # parabolic refinement
            y0, y1, y2 = r[k - 1], r[k], r[k + 1]
            den = y0 - 2 * y1 + y2
            dk = 0.5 * (y0 - y2) / den if den != 0 else 0.0
            out.append((k + np.clip(dk, -0.5, 0.5)) / fs)
    return np.array(out), float(s)


def voiced_runs(marks, fmin=150.0, fmax=600.0, min_cycles=4):
    """Consecutive marks whose periods are plausible and change smoothly: one list of mark arrays per run."""
    runs, cur = [], [marks[0]] if len(marks) else []
    for t in marks[1:]:
        T = t - cur[-1]
        ok = 1 / fmax <= T <= 1 / fmin
        if ok and len(cur) >= 2:
            Tp = cur[-1] - cur[-2]
            ok = 0.7 < T / Tp < 1.43
        if ok:
            cur.append(t)
        else:
            if len(cur) >= min_cycles:
                runs.append(np.array(cur))
            cur = [t]
    if len(cur) >= min_cycles:
        runs.append(np.array(cur))
    return runs


def compare_marks(runsA, marksB):
    """Per cycle: the two methods' disagreement in closing instant (after removing each run's constant offset, which
    is a convention of where in the cycle a method puts its mark) and in period length."""
    rows = []
    for run in runsA:
        T = np.median(np.diff(run))
        idx = np.searchsorted(marksB, run)
        near = []
        for t, i in zip(run, idx):
            c = [marksB[j] for j in (i - 1, i) if 0 <= j < len(marksB)]
            d = min(c, key=lambda u: abs(u - t)) if c else np.nan
            near.append(d if abs(d - t) < 0.5 * T else np.nan)
        near = np.array(near); off = np.nanmedian(near - run)
        dt = (near - run) - off
        pA = np.diff(run); pB = np.diff(near)
        for j, t in enumerate(run):
            rows.append(dict(t=float(t), dt_ms=float(dt[j] * 1e3) if np.isfinite(dt[j]) else None,
                             dT_ms=float((pB[j] - pA[j]) * 1e3) if j < len(pA) and np.isfinite(pB[j]) else None,
                             offset_ms=float(off * 1e3)))
    return rows


def waveform_periods(x, sr, run):
    """Each cycle's length by waveform matching (Titze & Liang 1993): the lag, near the rough period, at which one
    cycle of waveform best matches the next (normalised cross-correlation, parabolic peak)."""
    out = []
    for i in range(len(run) - 1):
        T = run[i + 1] - run[i]; a = int(run[i] * sr); w = int(T * sr)
        if a - w // 4 < 0 or a + 3 * w > len(x):
            out.append(np.nan); continue
        seg = x[a - w // 4:a - w // 4 + w]
        lags = np.arange(int(0.8 * w), int(1.2 * w) + 1)
        cc = np.array([np.dot(seg, x[a - w // 4 + L:a - w // 4 + L + w]) /
                       np.sqrt(np.dot(seg, seg) * np.dot(x[a - w // 4 + L:a - w // 4 + L + w],
                                                         x[a - w // 4 + L:a - w // 4 + L + w]) + 1e-30) for L in lags])
        k = int(np.argmax(cc))
        dk = 0.0
        if 0 < k < len(cc) - 1:
            den = cc[k - 1] - 2 * cc[k] + cc[k + 1]
            dk = 0.5 * (cc[k - 1] - cc[k + 1]) / den if den else 0.0
        out.append((lags[k] + dk) / sr)
    return np.array(out)


def jitter(periods):
    p = np.asarray(periods)
    return float(np.mean(np.abs(np.diff(p))) / np.mean(p) * 100) if len(p) > 2 else float("nan")


# ---------------------------------------------------------------- harmonics
def _basis(t, f, alpha, K, w):
    ph = 2 * np.pi * (f * t + 0.5 * alpha * t * t)
    k = np.arange(1, K + 1)[None, :]
    B = np.hstack([np.ones((len(t), 1)), np.cos(k * ph[:, None]), np.sin(k * ph[:, None])])
    return B * w[:, None]


def fit_frame(x, sr, tc, f0, alpha0=0.0, refine=True):
    """Harmonics of the stretch of NCYC cycles centred on tc. Returns f, alpha, complex amplitudes (A cos(k phi + theta)
    as A e^{i theta}), and the share of the window's energy left unexplained."""
    half = NCYC / f0 / 2
    i0, i1 = int((tc - half) * sr), int((tc + half) * sr) + 1
    if i0 < 0 or i1 > len(x):
        return None
    seg = x[i0:i1]; t = np.arange(i0, i1) / sr - tc
    w = np.hanning(len(seg) + 2)[1:-1]
    K = int(FMAX // f0)
    yw = seg * w

    def solve(p):
        B = _basis(t, p[0], p[1], K, w)
        c, *_ = np.linalg.lstsq(B, yw, rcond=None)
        r = yw - B @ c
        return float(r @ r), c

    p0 = np.array([f0, alpha0])
    if refine:
        res = minimize(lambda p: solve(p)[0], p0, method="Nelder-Mead",
                       options=dict(xatol=1e-3, fatol=1e-12 * (yw @ yw + 1e-30), maxiter=200,
                                    initial_simplex=[p0, p0 + [0.01 * f0, 0], p0 + [0, 50 * f0]]))
        p = res.x if abs(res.x[0] - f0) < 0.1 * f0 else p0
    else:
        p = p0
    e, c = solve(p)
    a, b = c[1:K + 1], c[K + 1:]
    amp = np.hypot(a, b); th = np.arctan2(-b, a)
    return dict(t=tc, f=float(p[0]), alpha=float(p[1]), K=K, amp=amp, phase=th, i0=i0, i1=i1,
                unexplained=e / float(yw @ yw + 1e-30))


def noise_fit_spread(noise, sr, f, alpha, K, n_off=24, rng=None):
    """What the same fit 'finds' in pure background: RMS amplitude per harmonic over n_off places in the pause."""
    rng = rng or np.random.default_rng(0)
    half = NCYC / f / 2; L = int(2 * half * sr) + 1
    if len(noise) <= L + 1:
        return None
    t = (np.arange(L) - L // 2) / sr
    w = np.hanning(L + 2)[1:-1]
    B = _basis(t, f, alpha, K, w)
    pinv = np.linalg.pinv(B)
    offs = np.linspace(0, len(noise) - L - 1, n_off).astype(int)
    amps = []
    for o in offs:
        c = pinv @ (noise[o:o + L] * w)
        amps.append(np.hypot(c[1:K + 1], c[K + 1:]))
    return np.sqrt(np.mean(np.square(amps), axis=0))


def db(a):
    return 20 * np.log10(np.maximum(a, 1e-12))


def error_bars(frames, noise, sr, seg_of_frame):
    """Per frame and harmonic: level (dB), background part, cycle-to-cycle part, and the error bar (dB)."""
    for fr in frames:
        sn = noise_fit_spread(noise, sr, fr["f"], fr["alpha"], fr["K"])
        fr["noise_amp"] = sn
        A = fr["amp"]
        fr["amp_raw"] = A
        # background adds power: the reading A holds the true level a and the background, A^2 ~ a^2 + sn^2
        a = np.sqrt(np.maximum(A ** 2 - sn ** 2, 0.0))
        # a reading less than 10 dB above the background is not trusted as a value: pure background passes 2 x
        # (6 dB) ~2 % of the time (Rayleigh: exp(-4)), enough to fool the readings (self-test 12-15), but passes
        # 10 dB only exp(-10) ~ 0.005 % of the time
        floor = A < FLOOR_X * sn
        fr["amp"] = np.where(floor, FLOOR_X * sn, a)   # at the floor: the level is an upper limit
        fr["floor"] = floor
        with np.errstate(divide="ignore", invalid="ignore"):
            up = db(a + sn) - db(a)
            lo = np.where(a > sn, db(a) - db(np.maximum(a - sn, 1e-12)), CAP_DB)
        fr["sig_noise_db"] = np.where(floor, CAP_DB, np.minimum(np.maximum(up, lo), CAP_DB))
        fr["snr_db"] = db(A) - db(sn)
    # cycle to cycle: second differences over non-overlapping frames (every NCYC-th frame), per segment, per harmonic
    by_seg = {}
    for j, fr in enumerate(frames):
        by_seg.setdefault(seg_of_frame[j], []).append(j)
    sig_irr = {}
    for s, js in by_seg.items():
        Kmin = min(frames[j]["K"] for j in js)
        vals = []
        for ph in range(NCYC):
            sub = js[ph::NCYC]
            if len(sub) < 3:
                continue
            L = np.array([db(frames[j]["amp"][:Kmin]) for j in sub])
            Fl = np.array([frames[j]["floor"][:Kmin] for j in sub])
            d2 = L[:-2] - 2 * L[1:-1] + L[2:]
            d2[Fl[:-2] | Fl[1:-1] | Fl[2:]] = np.nan     # floor readings say nothing about cycle-to-cycle change
            vals.append(d2)
        if vals:
            d2 = np.vstack(vals)
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    mad = np.nanmedian(np.abs(d2 - np.nanmedian(d2, 0)), 0) * 1.4826
            n_ok = np.sum(np.isfinite(d2), 0)
            sig_irr[s] = np.where(n_ok >= 3, mad / np.sqrt(6), np.nan)
        else:
            sig_irr[s] = None
    for j, fr in enumerate(frames):
        si = sig_irr.get(seg_of_frame[j])
        irr = np.full(fr["K"], np.nan)
        if si is not None:
            n = min(len(si), fr["K"]); irr[:n] = si[:n]
        fr["sig_irr_db"] = irr
        fr["sig_db"] = np.where(fr["floor"], CAP_DB,
                                np.minimum(np.fmax(fr["sig_noise_db"], np.nan_to_num(irr, nan=0.0)), CAP_DB))
    return frames


# ---------------------------------------------------------------- noise spectra (pause, hiss, bursts)
def band_spectrum(x, sr, a, b, nwin=128, hop=64):
    """Short-window power spectra over [a, b]: mean level and spread across windows (dB), per FFT bin."""
    seg = x[int(a * sr):int(b * sr)]
    f, t, S = signal.stft(seg, sr, window="hann", nperseg=nwin, noverlap=nwin - hop, boundary=None)
    P = np.abs(S) ** 2
    L = 10 * np.log10(np.maximum(P, 1e-20))
    return f, 10 * np.log10(np.mean(P, 1) + 1e-20), np.std(L, 1), P.shape[1]
