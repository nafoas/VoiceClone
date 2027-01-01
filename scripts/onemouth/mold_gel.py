"""The mold's gel (docs/MOLD_PLAN.md, revised by docs/MOLD_AUDIT.md; Da Boss 12-31, "Begin"): the measuring
algorithm. The pilot: his ũ.

1. His chain: every box sound is heard as his clip was (Step 8a): set to his ũ's level, through a room (a direct
   sound and a diffuse tail 15 dB below it, 0.3 s; the tail's fine detail drawn fresh for every sound, since his
   room's is unknown), his background (his pause's spectrum and level, drawn fresh), and the AAC codec at 64 kb/s on
   two channels, many sounds to one ffmpeg call (MOLD_AUDIT 5).
2. The reader: the same arithmetic on his clip's ũ and every box sound, keeping what Da Boss hears (FINE_DETAIL):
   - the fine long-term spectrum (23 Hz bins to 12 kHz): the harmonics and the space between them (the breath);
   - the spectrum's movement: 32 bands every 10 ms;
   - the pitch and voicing every 10 ms;
   - his cycles: the mean cycle's waveform and how cycles differ from it (64 points each), jitter, shimmer, and each
     band's cycle-to-cycle unsteadiness (Step 1's measure, made fast).
   It is a measuring tool only: nothing of it is ever in his voice.

    python scripts/onemouth/mold_gel.py check_chain      # the batched codec against single calls; his features
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SR = 48000
GAP = 0.25                     # background alone between sounds in one codec call (s)
DRR, T60 = 15.0, 0.3           # his room as the game's chain (step8_irregular.read_segment)
BITRATE = os.environ.get("MOLD_BITRATE", "84k")   # his clip's wall (15.5 kHz) lies between ffmpeg's 80k and 88k (MOLD_DIAGNOSIS)
# The chain's level (docs/MOLD_DIAGNOSIS.md, seal 05:02): "call" (the pilot's) scales each codec call so
# its loudest sample is at half scale and writes 16-bit, so a call holding one sound with a big onset puts every ũ in
# it far below his clip's level (his high band then sits on the rounding noise); "his" keeps each ũ at his clip's own
# level, float into and out of the codec (nothing clipped), then his file's 16-bit grid.
CHAIN_LEVEL = os.environ.get("MOLD_CHAIN", "his")   # 01-01 (Da Boss's go): his level and 84k the default; the pilot's chain: MOLD_CHAIN=call MOLD_BITRATE=64k
_HIS = {}


def his():
    """His clip (mono mix, 48 kHz), his ũ's level, and his pause (the background's spectrum)."""
    if "x" not in _HIS:
        from scipy import signal
        from prince_voice.onemouth import clip as C
        x, sr, _ = C.load()
        assert int(sr) == SR
        pz = x[int(C.PAUSE[0] * sr):int(C.PAUSE[1] * sr)]
        f_w, P = signal.welch(pz, sr, nperseg=1024)
        _HIS.update(x=x, lvl=float(np.sqrt(np.mean(x[int(B.SEG[0] * sr):int(B.SEG[1] * sr)] ** 2))), f_w=f_w, P=P,
                    pz_rms=float(np.sqrt(np.mean(pz ** 2))))
    return _HIS


def background(n, seed):
    """step8_irregular.background's noise (his pause's spectrum and level), n samples."""
    h = his()
    rng = np.random.default_rng(seed)
    Wf = np.fft.rfft(rng.normal(0, 1, n)); frq = np.fft.rfftfreq(n, 1 / SR)
    nz = np.fft.irfft(Wf * np.sqrt(np.interp(frq, h["f_w"], h["P"])), n)
    return nz * h["pz_rms"] / np.sqrt(np.mean(nz ** 2))


def room_ir(seed):
    import step7_confounds as CF
    return CF.room_ir(SR, DRR, T60, seed=int(seed))


def chain(sounds, t_a, seed, codec=True):
    """sounds: box sounds (48 kHz, each starting at his clip's time t_a; None = broken), heard through his chain in
    one codec call. Returns each one's ũ span (his clip's SEG) as heard."""
    from scipy import signal
    import step6_measure as S6
    h = his()
    rng = np.random.default_rng(seed)
    g = int(GAP * SR)
    ia, ib = int(round((B.SEG[0] - t_a) * SR)), int(round((B.SEG[1] - t_a) * SR))
    L = max(len(p) for p in sounds if p is not None)
    tl = int(T60 * 1.2 * SR)
    seg_len = L + tl
    y = np.zeros(g + len(sounds) * (seg_len + g))
    starts = []
    for i, p in enumerate(sounds):
        s0 = g + i * (seg_len + g)
        starts.append(s0)
        if p is None:
            continue
        r = np.sqrt(np.mean(p[ia:ib] ** 2))
        if not np.isfinite(r) or r <= 0:
            continue
        q = p * h["lvl"] / r
        c = signal.fftconvolve(q, room_ir(rng.integers(1 << 31)))
        y[s0:s0 + len(c)] += c
    y = y + background(len(y), int(rng.integers(1 << 31)))
    if codec:
        if CHAIN_LEVEL == "his":
            y = _codec_his(y, f"mold_{os.getpid()}_{seed}")
        else:
            y, _ = S6._codec_roundtrip(y, SR, BITRATE, f"mold_{os.getpid()}_{seed}", channels=2)
    return [y[s0 + ia:s0 + ib] for s0 in starts]


def _codec_his(y, tag):
    """The AAC round trip at the signal's own scale (his clip's full scale is 1): float in and out on two channels,
    aligned as the pilot's chain aligns, then rounded to his file's 16-bit grid (not clipped: only onsets outside
    the ũ can pass full scale)."""
    import subprocess
    import tempfile
    import soundfile as sf
    from scipy import signal
    d = Path(tempfile.mkdtemp(dir=ROOT / "out/onemouth"))
    src, enc, dec = d / f"{tag}.wav", d / f"{tag}.m4a", d / f"{tag}_dec.wav"
    sf.write(src, np.stack([y, y], 1).astype(np.float32), SR, subtype="FLOAT")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-c:a", "aac", "-b:a", BITRATE, str(enc)],
                   check=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(enc), "-ar", str(SR), "-c:a", "pcm_f32le",
                    str(dec)], check=True)
    z, _ = sf.read(dec, dtype="float64")
    z = z.mean(1)
    c = signal.correlate(z[:SR], y[:SR], mode="full", method="fft")
    lag = int(np.argmax(c) - (SR - 1))
    z = np.roll(z, -lag)[:len(y)] if lag >= 0 else np.concatenate([np.zeros(-lag), z])[:len(y)]
    if len(z) < len(y):
        z = np.concatenate([z, np.zeros(len(y) - len(z))])
    for q in (src, enc, dec):
        os.remove(q)
    os.rmdir(d)
    return np.round(z * 32768.0) / 32768.0


# ---- the reader ------------------------------------------------------------------------------------------------------
NB = 32
BAND_EDGES = np.geomspace(100.0, 12000.0, NB + 1)
STAB = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 8000)]
NCYC = 64


def read(y):
    """The gel's input from one ũ span (48 kHz): a fixed-length vector (FEATURES names its parts)."""
    from scipy import signal
    y = np.asarray(y, float)
    y = y - y.mean()
    # 1. the fine long-term spectrum
    f, P = signal.welch(y, SR, nperseg=2048, noverlap=1536, window="hann")
    sel = (f >= 40.0) & (f <= 12000.0)
    ltas = 10 * np.log10(P[sel] + 1e-20)
    # 2. the spectrum's movement: 32 bands every 10 ms (21 ms windows)
    fs_, ts_, Z = signal.stft(y, SR, nperseg=1024, noverlap=1024 - 480, boundary=None, padded=False)
    Pz = np.abs(Z) ** 2
    bands = np.stack([Pz[(fs_ >= a) & (fs_ < b)].sum(0) for a, b in zip(BAND_EDGES[:-1], BAND_EDGES[1:])])
    spec_t = 10 * np.log10(bands + 1e-20).T.ravel()
    # 3. pitch and voicing every 10 ms (30 ms windows), normalized autocorrelation, 120-900 Hz
    win = int(0.03 * SR); hop = int(0.01 * SR)
    lo, hi = int(SR / 900.0), int(SR / 120.0)
    f0s, vs = [], []
    for s0 in range(0, len(y) - win + 1, hop):
        w = y[s0:s0 + win] * np.hanning(win)
        c = np.correlate(w, w, "full")[win - 1:]
        c = c / (c[0] + 1e-30)
        j = lo + int(np.argmax(c[lo:hi]))
        f0s.append(SR / j if c[j] > 0.2 else 0.0); vs.append(float(c[j]))
    f0s, vs = np.array(f0s), np.array(vs)
    # 4. his cycles
    cyc = _cycles(y, f0s, vs)
    return np.concatenate([ltas, spec_t, f0s / 300.0, vs, cyc]).astype(np.float32)


def _cycles(y, f0s, vs):
    """The cycles: marks at the low-passed signal's peaks one period apart; each cycle resampled to NCYC points
    (normalized by the whole span's rms): their mean and spread; jitter (%), shimmer (dB); each band's
    cycle-to-cycle unsteadiness (Step 1's: robust spread of second differences / sqrt 6, in dB). Zeros and a flag 0
    without a clear pitch."""
    from scipy import signal
    out_n = 2 * NCYC + 2 + len(STAB) + 2
    v = f0s[vs > 0.5]
    if len(v) < 3:
        return np.zeros(out_n)
    f0 = float(np.median(v)); T = SR / f0
    lp = signal.sosfiltfilt(signal.butter(2, [0.5 * f0, 1.5 * f0], btype="band", fs=SR, output="sos"), y)
    pk, _ = signal.find_peaks(lp, distance=int(0.7 * T))
    if len(pk) < 6:
        return np.zeros(out_n)
    rms = np.sqrt(np.mean(y ** 2)) + 1e-30
    W = []
    for a, b in zip(pk[:-1], pk[1:]):
        seg = y[a:b + 1] / rms
        W.append(np.interp(np.linspace(0, len(seg) - 1, NCYC), np.arange(len(seg)), seg))
    W = np.array(W)
    per = np.diff(pk) / SR
    amp = np.array([np.ptp(y[a:b]) for a, b in zip(pk[:-1], pk[1:])])
    def spread2(x):
        d2 = np.diff(x, 2)
        return float(1.4826 * np.median(np.abs(d2 - np.median(d2))) / np.sqrt(6)) if len(d2) > 2 else 0.0
    jit = 100 * spread2(per) / np.mean(per)
    shim = spread2(20 * np.log10(amp + 1e-30))
    unst = []
    for a, b in STAB:
        bp = signal.sosfiltfilt(signal.butter(2, [max(a, 50.0), b], btype="band", fs=SR, output="sos"), y)
        e = np.array([np.sum(bp[p:q] ** 2) for p, q in zip(pk[:-1], pk[1:])])
        unst.append(spread2(10 * np.log10(e + 1e-30)))
    return np.r_[W.mean(0), W.std(0), jit, shim, unst, 1.0, len(pk) / 40.0]


LT_F = None
ENV_F = np.geomspace(150.0, 8000.0, 40)


def derived(X):
    """Pitch-free measures from the reader's own numbers (12-31: a small gel cannot learn the mouth's resonances
    separately at every pitch from the fine spectrum's bins): the spectral envelope through the harmonic peaks (the
    mouth's resonances), the floor between harmonics (the breath), on one fixed frequency grid, and 20 cepstral
    coefficients of the fine spectrum. Nothing is dropped: these are added to the reader's numbers."""
    global LT_F
    if LT_F is None:
        f = np.fft.rfftfreq(2048, 1 / SR)
        LT_F = f[(f >= 40.0) & (f <= 12000.0)]
    X = np.atleast_2d(np.asarray(X, float))
    nl = len(LT_F)
    out = []
    for x in X:
        lt = x[:nl]
        fz = x[nl + 10 * NB:nl + 10 * NB + 10] * 300.0
        f0 = float(np.median(fz[fz > 0])) if np.any(fz > 0) else 0.0
        if f0 < 80.0 or f0 > 2000.0:
            env = np.full(len(ENV_F), np.median(lt)); flo = env.copy()
        else:
            ks = np.arange(1, int(8000.0 / f0) + 1)
            pk, fl, fp, ff = [], [], [], []
            for k in ks:
                m = (LT_F > (k - 0.3) * f0) & (LT_F < (k + 0.3) * f0)
                if m.any():
                    pk.append(lt[m].max()); fp.append(k * f0)
                m2 = (LT_F > (k + 0.25) * f0) & (LT_F < (k + 0.75) * f0)
                if m2.any():
                    fl.append(lt[m2].min()); ff.append((k + 0.5) * f0)
            env = np.interp(np.log(ENV_F), np.log(fp), pk) if len(fp) > 1 else np.full(len(ENV_F), np.median(lt))
            flo = np.interp(np.log(ENV_F), np.log(ff), fl) if len(ff) > 1 else np.full(len(ENV_F), np.median(lt))
        c = np.fft.irfft(lt - lt.mean())[:20]
        out.append(np.r_[env, flo, env - flo, c, np.log(max(f0, 1.0))])
    return np.array(out)


def reader_parts():
    """The sizes of read()'s first three parts (the long-term spectrum, the 10 ms spectrum, the pitch track; the
    voicing track is as long as the pitch's), for a span of his ũ's length (01-01: mold_views splits them)."""
    from scipy import signal
    n = int((B.SEG[1] - B.SEG[0]) * SR)
    y = np.random.default_rng(0).standard_normal(n)
    f, _ = signal.welch(y, SR, nperseg=2048, noverlap=1536, window="hann")
    n_ltas = int(np.sum((f >= 40.0) & (f <= 12000.0)))
    _, ts_, _ = signal.stft(y, SR, nperseg=1024, noverlap=1024 - 480, boundary=None, padded=False)
    n_spec = NB * len(ts_)
    win = int(0.03 * SR); hop = int(0.01 * SR)
    n_f0 = len(range(0, n - win + 1, hop))
    return n_ltas, n_spec, n_f0


def features_names():
    y = np.random.default_rng(0).standard_normal(int((B.SEG[1] - B.SEG[0]) * SR))
    return len(read(y))


def his_features():
    h = his()
    return read(h["x"][int(B.SEG[0] * SR):int(B.SEG[1] * SR)])


def check_chain():
    """The batched codec against single calls (MOLD_AUDIT 5: within the codec's own spread), on the box's D7 mouth;
    the reader's time; his features."""
    res = {}
    th = B.d7_theta()
    tb = B.Tube(th[B.I_TUBE], 2)
    sounds = []
    for sd in range(6):
        p, t_a, sw = B.render(tb, th, seed=sd + 1)
        sounds.append(p)
    # the same sound heard alone (6 calls) and in one call with the others; the chain's draws fixed per position
    t0 = time.time(); batch = chain(sounds, t_a, seed=5); res["chain_batch_s_per_sound"] = (time.time() - t0) / 6
    singles = []
    t0 = time.time()
    for i in range(6):
        singles.append(chain([sounds[i]], t_a, seed=100 + i)[0])
    res["chain_single_s_per_sound"] = (time.time() - t0) / 6
    t0 = time.time(); Fb = [read(y) for y in batch]; res["read_s"] = (time.time() - t0) / 6
    Fs = [read(y) for y in singles]
    Fb, Fs = np.array(Fb), np.array(Fs)
    # the codec's own spread: the same sound through the chain with different draws (batch positions 0-5 differ in
    # their tones' seeds and their chain draws; a fair spread is between single calls of different draws)
    n_lt = int(np.sum((np.fft.rfftfreq(2048, 1 / SR) >= 40) & (np.fft.rfftfreq(2048, 1 / SR) <= 12000)))
    d_bs = np.abs(Fb[:, :n_lt].mean(0) - Fs[:, :n_lt].mean(0))
    sp = Fs[:, :n_lt].std(0) / np.sqrt(6)
    res["ltas_batch_minus_single_db"] = dict(median=float(np.median(d_bs)), p90=float(np.percentile(d_bs, 90)),
                                             spread_median=float(np.median(sp)))
    res["n_features"] = int(Fb.shape[1])
    hf = his_features()
    res["his_f0_median"] = float(np.median(hf[n_lt + 10 * NB:n_lt + 10 * NB + 10][hf[n_lt + 10 * NB:n_lt + 10 * NB + 10] > 0]) * 300)
    res["box_f0_median"] = float(np.median(Fb[0, n_lt + 10 * NB:n_lt + 10 * NB + 10]) * 300)
    B._merge("mold_gel_check.json", res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
