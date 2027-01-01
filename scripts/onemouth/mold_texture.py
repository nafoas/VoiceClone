"""Texture measures (docs/MOLD_DIAGNOSIS.md): what the tonal measures miss, cycle by cycle and band by band.

On a ũ span as heard (48 kHz). The pitch is tracked every 2 ms; its phase cuts the sound into cycles, resampled to N
points each, in 6 bands. In each band each cycle's periodic part is the mean of its 4 neighbours (2 on each side),
and what is left is its aperiodic part (breath, roughness, the cycle's own irregularity).

  T1 ap_<band>      aperiodic over periodic energy (dB), each of 6 bands: the airiness between the harmonics
     vo_<band>      the periodic part's level in each band above 1 kHz against 0.2-1 kHz (dB): the voice's own
                    spectrum, the breath taken out (where the breath swamps it, this is an upper bound)
  T2 pulse_<band>   the aperiodic part's share of its energy in its loudest quarter of the cycle (0.25: a steady
                    hiss; more: breath that rises and falls with each pulse), 3 bands
  T3 decay_<band>   the periodic part's fall after its peak within the cycle (dB per ms), 4 bands to 8 kHz
     crest_<band>   the periodic part's peak over its rms within the cycle (dB): how sharply each pulse strikes
  T4 h1h2, slope    the mean cycle's first harmonic over its second (dB); its harmonics 1-24's slope (dB/octave)
  T5 jitter, shimmer, unst_<band>   cycle-to-cycle change of the period (%), the strike's size (dB), each band's
                    level (dB)
  T6 slow_pitch, slow_level, slow_bands   the movements within the ũ (3-cycle smoothed, a straight glide
                    removed): cents, dB, dB (mean over bands)

    python scripts/onemouth/mold_texture.py fakes     # prove the measures on synthetic voices whose answer is known
    python scripts/onemouth/mold_texture.py his       # his ũ's texture
"""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402
from scipy import signal  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"

SR = 48000
N = 128
BANDS = [(200, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 8000), (8000, 12000)]
PULSE_BANDS = [(1000, 4000), (4000, 8000), (8000, 12000)]
RING_BANDS = [(200, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]


def _bn(a, b):
    return f"{a / 1000:g}-{b / 1000:g}k"


NAMES = ([f"ap_{_bn(a, b)}" for a, b in BANDS] + [f"vo_{_bn(a, b)}" for a, b in BANDS[1:]] + [f"pulse_{_bn(a, b)}" for a, b in PULSE_BANDS] +
         [f"decay_{_bn(a, b)}" for a, b in RING_BANDS] + [f"crest_{_bn(a, b)}" for a, b in RING_BANDS] +
         ["h1h2", "slope", "jitter", "shimmer"] + [f"unst_{_bn(a, b)}" for a, b in BANDS] +
         ["slow_pitch", "slow_level", "slow_bands"])
GROUP = {n: ("T1 breath between harmonics" if n.startswith("ap_") else "T1 the voice's own spectrum" if n.startswith("vo_") else "T2 breath's pulse" if n.startswith("pulse_")
             else "T3 ringing and strike" if n.startswith(("decay_", "crest_")) else "T4 folds' tilt" if n in ("h1h2", "slope")
             else "T5 cycle to cycle" if n in ("jitter", "shimmer") or n.startswith("unst_") else "T6 slow movements")
         for n in NAMES}


def _band(y, a, b, sr=SR):
    sos = signal.butter(4, [a, min(b, 0.45 * sr)], btype="band", fs=sr, output="sos")
    return signal.sosfiltfilt(sos, y)


def f0_track(y, sr=SR, lo=150.0, hi=900.0, win=0.02, hop=0.002):
    """The pitch every hop: the whole span's lag first (the shortest lag within 10 % of the best, against octave
    errors), then each window's best lag within 20 % of it, refined by a parabola. Returns times, f0, clarity."""
    y = np.asarray(y, float) - np.mean(y)
    L = len(y)
    c = np.correlate(y, y, "full")[L - 1:]
    c = c / (c[0] + 1e-30)
    l0, l1 = int(sr / hi), min(int(sr / lo), L - 2)
    j = l0 + int(np.argmax(c[l0:l1]))
    cand = np.flatnonzero(c[l0:l1] >= 0.9 * c[j]) + l0
    # the first local maximum among the near-best lags
    for q in cand:
        if c[q] >= c[q - 1] and c[q] >= c[q + 1]:
            j = q
            break
    w = int(win * sr); h = int(hop * sr)
    ts, fs, cl = [], [], []
    a_, b_ = int(0.8 * j), int(1.2 * j) + 2
    for s0 in range(0, L - w + 1, h):
        x = y[s0:s0 + w] * np.hanning(w)
        cc = np.correlate(x, x, "full")[w - 1:]
        cc = cc / (cc[0] + 1e-30)
        if b_ + 1 >= len(cc):
            continue
        q = a_ + int(np.argmax(cc[a_:b_]))
        den = cc[q - 1] - 2 * cc[q] + cc[q + 1]
        dq = 0.5 * (cc[q - 1] - cc[q + 1]) / den if den < 0 else 0.0
        ts.append((s0 + w / 2) / sr); fs.append(sr / (q + dq)); cl.append(cc[q])
    return np.array(ts), np.array(fs), np.array(cl)


def _cycles(x, tk, sr=SR):
    """x sampled at the times tk (K+1, N) via a 4x upsampled copy and linear interpolation."""
    up = signal.resample_poly(x, 4, 1)
    tu = np.arange(len(up)) / (4 * sr)
    return np.interp(tk, tu, up)


def _spread2(v):
    d2 = np.diff(v, 2)
    return float(1.4826 * np.median(np.abs(d2 - np.median(d2))) / np.sqrt(6)) if len(d2) > 2 else np.nan


def _slow(v):
    """3-cycle smoothed, the straight trend removed: the movement left beyond a straight glide."""
    if len(v) < 9:
        return np.nan
    s = np.convolve(v, np.ones(3) / 3, "valid")
    k = np.arange(len(s))
    return float(np.std(s - np.polyval(np.polyfit(k, s, 1), k)))


def marks_of(y, sr=SR, lo=150.0, win=0.02):
    """Each pulse's moment: the pitch track's phase gives a first mark per cycle; a template (the mean cycle around
    the marks, one period long, Hann-tapered, on the 60 Hz-8 kHz band) is matched to the sound near each mark
    (+-25 % of a period, 4x upsampled, parabolic peak), twice; the marks are then moved to the template's strike (its
    2-8 kHz envelope's peak). Returns (marks in s, clarity) or (None, clarity)."""
    ts, f0, cl = f0_track(y, sr, lo=lo, win=win)          # (01-01: lo, win may be set; their defaults as before)
    if len(ts) < 5 or np.median(cl) < 0.5:
        return None, float(np.median(cl)) if len(cl) else 0.0
    t = np.arange(len(y)) / sr
    ph = np.cumsum(np.interp(t, ts, f0)) / sr
    ks = np.arange(np.ceil(ph[0]), np.floor(ph[-1]) + 1)
    m = np.interp(ks, ph, t)
    if len(m) < 6:
        return None, float(np.median(cl))
    up = 4
    yb = signal.resample_poly(_band(y, 60, 8000, sr), up, 1)
    R = sr * up
    T = float(np.median(np.diff(m)))
    h = int(round(0.5 * T * R)); w = np.hanning(2 * h + 1); s_ = int(round(0.25 * T * R))
    for it in range(3):
        c = np.round(m * R).astype(int)
        keep = (c - h - s_ >= 0) & (c + h + s_ < len(yb))
        m, c = m[keep], c[keep]
        tmpl = np.mean([yb[q - h:q + h + 1] for q in c], 0) * w
        if it == 2:
            break
        new = []
        for q in c:
            seg = yb[q - h - s_:q + h + s_ + 1]
            xc = np.correlate(seg, tmpl, "valid")
            j = int(np.argmax(xc))
            dj = 0.0
            if 0 < j < len(xc) - 1:
                den = xc[j - 1] - 2 * xc[j] + xc[j + 1]
                dj = 0.5 * (xc[j - 1] - xc[j + 1]) / den if den < 0 else 0.0
            new.append((q - s_ + j + dj) / R)
        m = np.array(new)
    # the strike: on the untapered mean cycle, one period around the marks taken as circular, the 2-8 kHz
    # envelope's peak
    L = int(round(T * R)); c = np.round(m * R).astype(int)
    c = c[(c - L // 2 >= 0) & (c - L // 2 + L < len(yb))]
    mc = np.mean([yb[q - L // 2:q - L // 2 + L] for q in c], 0)
    hb = np.abs(signal.hilbert(_band(np.tile(mc, 3), 2000, 8000, R)))[L:2 * L]
    m = m + (int(np.argmax(hb)) - L // 2) / R
    return m, float(np.median(cl))


def measure(y, sr=SR, detail=False):
    """The texture measures of one ũ span. Returns (voiced, vector in NAMES order[, detail dict]); a sound the
    measures cannot read (no clear cycles) gives False and NaNs."""
    try:
        with np.errstate(all="ignore"):
            return _measure(y, sr, detail)
    except Exception:
        nan = np.full(len(NAMES), np.nan)
        return (False, nan, {}) if detail else (False, nan)


def _measure(y, sr=SR, detail=False):
    y = np.asarray(y, float)
    y = y - y.mean()
    nan = np.full(len(NAMES), np.nan)
    marks, clar = marks_of(y, sr)
    if marks is None or len(marks) < 14:
        return (False, nan, {}) if detail else (False, nan)
    t = np.arange(len(y)) / sr
    per = np.diff(marks)
    Tm = float(np.median(per))
    # cycles between marks: the strike at a quarter of the way in; linear time between marks
    kk = np.arange(len(marks), dtype=float)
    first = 1; last = len(marks) - 2                     # whole cycles with a mark on each side
    K = last - first
    grid = (first - 0.25 + np.arange(K)[:, None] + np.arange(N)[None, :] / N).ravel()
    tk = np.interp(grid, kk, marks).reshape(K, N)
    ok = (tk[:, 0] >= 0) & (tk[:, -1] < t[-1])
    tk = tk[ok]; K = len(tk)
    if K < 12:
        return (False, nan, {}) if detail else (False, nan)
    out = {}
    full = _band(y, 60, 8000, sr)
    Cf = _cycles(full, tk, sr)
    M = Cf.mean(0)
    # each strike's size: the cycle's projection on the mean cycle, over the strike and its early ringing
    wv = slice(N // 8, 5 * N // 8)
    amp_db = 20 * np.log10(np.abs(Cf[:, wv] @ M[wv]) / (M[wv] @ M[wv]) + 1e-30)
    # T4 the mean cycle's harmonics
    Hm = np.abs(np.fft.rfft(M))[1:25] + 1e-12
    out["h1h2"] = float(20 * np.log10(Hm[0] / Hm[1]))
    out["slope"] = float(np.polyfit(np.log2(np.arange(1, 25)), 20 * np.log10(Hm), 1)[0])
    # T1, T5 bands
    band_db = []
    pe_db = []
    for a, b in BANDS:
        C = _cycles(_band(y, a, b, sr), tk, sr)
        P = (C[:-4] + C[1:-3] + C[3:-1] + C[4:]) / 4.0
        Rr = C[2:-2] - P
        A = np.mean(Rr ** 2) / 1.25
        Pe = max(np.mean(P ** 2) - A / 4.0, A / 1000.0)         # +30 dB at most: beyond it the periodic part is lost
        out[f"ap_{_bn(a, b)}"] = float(10 * np.log10(A / Pe + 1e-30))
        pe_db.append(10 * np.log10(Pe + 1e-30))
        e = 10 * np.log10(np.mean(C ** 2, 1) + 1e-30)
        band_db.append(e)
        out[f"unst_{_bn(a, b)}"] = _spread2(e)
    for (a, b), pdb in zip(BANDS[1:], pe_db[1:]):
        out[f"vo_{_bn(a, b)}"] = float(pdb - pe_db[0])
    # T2 the aperiodic part's pulse
    for a, b in PULSE_BANDS:
        C = _cycles(_band(y, a, b, sr), tk, sr)
        Rr = C[2:-2] - (C[:-4] + C[1:-3] + C[3:-1] + C[4:]) / 4.0
        ej = np.mean(Rr ** 2, 0)
        q = np.convolve(np.r_[ej, ej[:N // 4 - 1]], np.ones(N // 4), "valid")
        out[f"pulse_{_bn(a, b)}"] = float(q.max() / (ej.sum() + 1e-30))
    # T3 the periodic part's strike and ringing: the mean cycle's envelope at the strike, and what is left of it in
    # the last quarter before the next strike (the ringing carried over), both against its rms / peak (dB)
    for a, b in RING_BANDS:
        C = _cycles(_band(y, a, b, sr), tk, sr)
        Pm = C.mean(0)
        env = np.abs(signal.hilbert(np.tile(Pm, 3)))[N:2 * N]
        jp = N // 4
        pk = float(env[jp - N // 16:jp + N // 16].max())
        tail = np.r_[env[3 * N // 4:], env[:N // 8]]             # from 3/4 of the cycle to just before the strike
        out[f"decay_{_bn(a, b)}"] = float(20 * np.log10(pk / (np.sqrt(np.mean(tail ** 2)) + 1e-30)))
        out[f"crest_{_bn(a, b)}"] = float(20 * np.log10(pk / (np.sqrt(np.mean(Pm ** 2)) + 1e-30)))
    # T5, T6
    out["jitter"] = float(100 * _spread2(per) / np.mean(per))
    out["shimmer"] = _spread2(amp_db)
    cents = 1200 * np.log2(np.mean(per) / per)
    out["slow_pitch"] = _slow(cents)
    out["slow_level"] = _slow(amp_db)
    out["slow_bands"] = float(np.nanmean([_slow(e) for e in band_db]))
    v = np.array([out[n] for n in NAMES])
    if detail:
        return True, v, dict(f0=1.0 / Tm, cycles=K, clarity=clar)
    return True, v


def his_span():
    import mold_box as B
    import mold_gel as G
    x = G.his()["x"]
    return x[int(B.SEG[0] * SR):int(B.SEG[1] * SR)]


# ---- fakes whose answer is known ---------------------------------------------------------------------------------
FORMANTS = [(700.0, 100.0), (1600.0, 150.0), (3000.0, 250.0), (4500.0, 350.0), (9000.0, 600.0)]


def fake(f0=268.0, dur=0.12 + 0.17, breath_db=-15.0, pulsed=False, jitter=0.0, shimmer=0.0, wobble=0.0,
         formants=FORMANTS, seed=0, sr=SR, parts=False):
    """A synthetic voice: Rosenberg pulses (period jitter % and level shimmer dB, cycle to cycle; a slow wobble in
    cents at 6 Hz) and breath (white to 12 kHz; pulsed: rising and falling with the open phase), through a cascade of
    resonators. breath_db: the breath's energy over the voice's, whole band, after the resonators."""
    rng = np.random.default_rng(seed)
    n = int(dur * sr)
    T0 = 1.0 / f0
    b = [0.0]
    while b[-1] < dur + T0:
        tt = b[-1]
        p = T0 * 2 ** (-wobble * np.sin(2 * np.pi * 6.0 * tt) / 1200.0) * (1 + 0.01 * jitter * rng.standard_normal())
        b.append(tt + p)
    b = np.array(b)
    amps = 10 ** (shimmer * rng.standard_normal(len(b)) / 20)
    t = np.arange(n) / sr
    k = np.searchsorted(b, t, "right") - 1
    tau = (t - b[k]) / (b[k + 1] - b[k])
    Tp, Tn = 0.4, 0.2
    g = np.where(tau < Tp, 0.5 * (1 - np.cos(np.pi * tau / Tp)),
                 np.where(tau < Tp + Tn, np.cos(np.pi * (tau - Tp) / (2 * Tn)), 0.0)) * amps[k]
    src = np.gradient(g)
    e = signal.sosfilt(signal.butter(4, [200, 12000], btype="band", fs=sr, output="sos"), rng.standard_normal(n))
    env = 0.1 + 0.9 * 0.5 * (1 - np.cos(2 * np.pi * np.clip(tau / (Tp + Tn), 0, 1))) if pulsed else np.ones(n)
    nz = e * env

    def res(x):
        for F, B_ in formants:
            r = np.exp(-np.pi * B_ / sr); th = 2 * np.pi * F / sr
            x = signal.lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)
        return x
    yp, yn = res(src), res(nz)
    yn *= np.sqrt(np.sum(yp ** 2) / np.sum(yn ** 2) * 10 ** (breath_db / 10))
    if parts:
        return yp, yn
    return yp + yn


_SHAPE = {}


def _shape_like_him(yp, yn, sl):
    """A fixed FIR (1/3-octave smoothed) that gives the fake (voice plus breath) his ũ's long-term spectrum: the same
    filter on both parts, so the chain meets the fake at his band levels."""
    if "h" not in _SHAPE:
        from scipy.signal import welch
        f, ph = welch(his_span(), SR, nperseg=1024)
        _SHAPE["h"] = (f, ph)
    f, ph = _SHAPE["h"]
    from scipy.signal import welch
    _, pf = welch((yp + yn)[sl], SR, nperseg=1024)
    r = np.sqrt((ph + 1e-30) / (pf + 1e-30))
    lr = np.log(r)
    sm = np.array([np.mean(lr[(f >= fc / 2 ** (1 / 6)) & (f <= fc * 2 ** (1 / 6))]) if fc > 60 else lr[i]
                   for i, fc in enumerate(f)])
    g = np.exp(sm); g[f < 100] = g[np.searchsorted(f, 100)]; g[f > 14000] = g[np.searchsorted(f, 14000)]
    h = np.fft.fftshift(np.fft.irfft(g, 1024)) * np.hanning(1024)
    return signal.fftconvolve(yp, h, "same"), signal.fftconvolve(yn, h, "same")


def _truth_ap(yp, yn, sl):
    return [10 * np.log10(np.sum(_band(yn, a, b)[sl] ** 2) / np.sum(_band(yp, a, b)[sl] ** 2)) for a, b in BANDS]


def fakes():
    """Each measure against its known answer, dry and through his chain (the ũ span: 0.12 s)."""
    import mold_box as B
    import mold_gel as G
    lead = int(B.LEAD * SR)
    sl = slice(lead, lead + int((B.SEG[1] - B.SEG[0]) * SR))
    t_a = B.SEG[0] - B.LEAD
    res = {}

    def run(name, kw, seeds=range(6), shaped=False):
        rows, rows_c, truth = [], [], []
        for s in seeds:
            yp, yn = fake(seed=s, parts=True, **kw)
            if shaped:
                yp, yn = _shape_like_him(yp, yn, sl)
            y = yp + yn
            ok, v = measure(y[sl])
            rows.append(v)
            truth.append(_truth_ap(yp, yn, sl))
            snd = np.r_[y, np.zeros(int(0.05 * SR))]
            hy = G.chain([snd], t_a, seed=1000 + s)[0]
            ok2, v2 = measure(hy)
            rows_c.append(v2)
        res[name] = dict(kw=kw, dry=np.nanmean(rows, 0).tolist(), dry_sd=np.nanstd(rows, 0).tolist(),
                         chain=np.nanmean(rows_c, 0).tolist(), chain_sd=np.nanstd(rows_c, 0).tolist(),
                         truth_ap=np.mean(truth, 0).tolist())
        return res[name]

    ix = {n: i for i, n in enumerate(NAMES)}
    print("T1: aperiodic over periodic by band, measured (dry / through his chain) against the truth (dB)")
    for bd in (-30.0, -20.0, -10.0, 0.0):
        r = run(f"breath {bd:+.0f}", dict(breath_db=bd))
        print(f"  breath {bd:+5.0f} dB:", "  ".join(f"{_bn(a, b)} {r['dry'][ix['ap_' + _bn(a, b)]]:+6.1f}/{r['chain'][ix['ap_' + _bn(a, b)]]:+6.1f} (truth {tr:+6.1f})"
                                             for (a, b), tr in zip(BANDS, r["truth_ap"])))
    print("T1 again, the fake shaped to his ũ's spectrum (so the chain meets it at his band levels)")
    for bd in (-30.0, -20.0, -10.0, -5.0):
        r = run(f"shaped breath {bd:+.0f}", dict(breath_db=bd), shaped=True)
        print(f"  breath {bd:+5.0f} dB:", "  ".join(f"{_bn(a, b)} {r['dry'][ix['ap_' + _bn(a, b)]]:+6.1f}/{r['chain'][ix['ap_' + _bn(a, b)]]:+6.1f} (truth {tr:+6.1f})"
                                             for (a, b), tr in zip(BANDS, r["truth_ap"])))
    print("T2 shaped: steady against pulsed breath")
    for bd in (-20.0, -10.0):
        for pul in (False, True):
            r = run(f"shaped pulsed {pul} {bd:+.0f}", dict(breath_db=bd, pulsed=pul), shaped=True)
            print(f"  {bd:+.0f} dB {'pulsed' if pul else 'steady'}:", "  ".join(f"{_bn(a, b)} {r['dry'][ix['pulse_' + _bn(a, b)]]:.2f} / chain {r['chain'][ix['pulse_' + _bn(a, b)]]:.2f}±{r['chain_sd'][ix['pulse_' + _bn(a, b)]]:.2f}" for a, b in PULSE_BANDS))
    print("T2: the breath's pulse (loudest-quarter share), steady against pulsed breath at -10 dB")
    for pul in (False, True):
        r = run(f"pulsed {pul}", dict(breath_db=-10.0, pulsed=pul))
        print(f"  {'pulsed' if pul else 'steady'}:", "  ".join(f"{_bn(a, b)} {r['dry'][ix['pulse_' + _bn(a, b)]]:.2f}±{r['dry_sd'][ix['pulse_' + _bn(a, b)]]:.2f} / chain {r['chain'][ix['pulse_' + _bn(a, b)]]:.2f}±{r['chain_sd'][ix['pulse_' + _bn(a, b)]]:.2f}" for a, b in PULSE_BANDS))
    print("T3: strike over the ringing left before the next strike (dB), and the crest, with the 2nd resonator 75, 150, 300 Hz wide (an isolated one falls 0.0273 x B dB per ms)")
    for bw in (75.0, 150.0, 300.0):
        fm = [(700.0, 100.0), (1600.0, bw), (3000.0, 250.0), (4500.0, 350.0), (9000.0, 600.0)]
        r = run(f"bw2 {bw:.0f}", dict(breath_db=-30.0, formants=fm))
        print(f"  B2 {bw:4.0f} Hz:", "  ".join(f"{_bn(a, b)} {r['dry'][ix['decay_' + _bn(a, b)]]:5.1f}/{r['chain'][ix['decay_' + _bn(a, b)]]:5.1f} crest {r['dry'][ix['crest_' + _bn(a, b)]]:4.1f}/{r['chain'][ix['crest_' + _bn(a, b)]]:4.1f}" for a, b in RING_BANDS))
    print("T5: jitter (%) and shimmer (dB) set 0, 1, 2 / 0, 0.5, 1")
    for j, s in ((0.0, 0.0), (1.0, 0.5), (2.0, 1.0)):
        r = run(f"jit {j} shim {s}", dict(breath_db=-30.0, jitter=j, shimmer=s))
        print(f"  set {j:.1f} % / {s:.1f} dB: measured jitter {r['dry'][ix['jitter']]:.2f}/{r['chain'][ix['jitter']]:.2f} %, shimmer {r['dry'][ix['shimmer']]:.2f}/{r['chain'][ix['shimmer']]:.2f} dB")
    print("T6: a 6 Hz wobble of 0, 10, 30 cents (slow_pitch is the 5-cycle smoothed spread, curve removed)")
    for wb in (0.0, 10.0, 30.0):
        r = run(f"wobble {wb}", dict(breath_db=-30.0, wobble=wb))
        print(f"  wobble {wb:4.0f}: slow_pitch {r['dry'][ix['slow_pitch']]:.1f}/{r['chain'][ix['slow_pitch']]:.1f} cents")
    (OUT / "mold_texture_fakes.json").write_text(json.dumps(dict(names=NAMES, runs=res), indent=1))


def his():
    ok, v, d = measure(his_span(), detail=True)
    print("his ũ:", d)
    for n, x in zip(NAMES, v):
        print(f"  {n:16s} {x:8.2f}")
    (OUT / "mold_texture_his.json").write_text(json.dumps(dict(names=NAMES, values=v.tolist(), detail=d), indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
