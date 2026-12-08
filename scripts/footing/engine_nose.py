"""Capacity test in the real engine (BUILD_RULES §0 rule 1): with VTL Prince's mouth held at each of his nasals
(VocalTractLab's shapes shrunk x0.6, out/footing/p1_prince_tubes.npz at mid-murmur), what does each nasal give with
his buzz, and can ONE nose (length, lining loss, nostril damping, rabbit recesses' volume) make all four?
Each held sound: 0.3 s of his buzz pool at his pitch, as airflow; tones re the 1st from 150 Hz to 4 kHz vs his.
Run from the repo root: BUNSIZE=0.8 python scripts/footing/engine_nose.py [fit]"""
import os, sys, json, time
FIT = "fit" in sys.argv[1:]
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json")
sys.path.insert(0, "scripts/build"); sys.argv = sys.argv[:1]
import numpy as np
from scipy.signal import resample_poly
from scipy.optimize import least_squares
import anatomy_search as A
A.setup(); VM = A._W["VM"]; M = A._W["M"]
import bun_vtl as BV, vtl_tube as V

z, ph, size = A.decode(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"])); M.BUNSIZE[0] = size
VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=1.0, nose_loss=1.0, nostril=1.0, tissue={})   # checkpoint 8's (neutral)
K = 0.6; D = np.load(os.environ.get("TUBES", "out/footing/p1_prince_tubes.npz")); DT = 110 / 44100
MID = {0.05: 0.12, 0.30: 0.34, 0.52: 0.57, 0.73: 0.76}   # his label start -> mid-murmur time of VTL Prince's closure
TS = [t for t in M.T if t["lab"] in ("n", "m")]
if os.environ.get("TSSEL"):   # only these murmurs (his label starts, e.g. "0.05,0.30")
    TS = [t for t in TS if any(abs(t["t"][0] - float(q)) < 0.006 for q in os.environ["TSSEL"].split(","))]
SINUS0 = [list(s) for s in VM.PHYS["sinuses"]] if VM.PHYS.get("sinuses") else []


def frame_at(t):
    i = int(round(t / DT)); a = np.maximum(D["area"][i] * K * K, 1e-4)
    return dict(lengths=D["len"][i] * K, areas=a, artic=D["art"][i].astype(np.int32), incisor=float(D["inc"][i]) * K,
                velum=float(D["vel"][i]) * K * K, ts3=float(D["tts"][i]))


# HEAD=1: the held sound as the phrase render makes it (render_footing.py): the voice-path dip (SRCNOTCH="Hz:Q:dB,...")
# on the airflow, then 48 kHz through his head (BV.head_baffle_filter: it lifts 2-4 kHz 3-5 dB re a 220 Hz 1st tone,
# which the held sounds lacked until 12-08 09:24 UTC)
HEAD = os.environ.get("HEAD", "0") == "1"
SRCNOTCH = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("SRCNOTCH", "").split(",") if w] if HEAD else []


def flow_for(f0, dur=0.3, sr=V.SR):
    if os.environ.get("FLOWSEG"):   # 12-08: the phrase's own airflow ("dump.npy:t0", render_footing.py DUMPFLOW; already
        _p, _t0 = os.environ["FLOWSEG"].split(":")   # notched): the held sound voiced as the phrase voices it, not by
        _f = np.load(_p); _i = int(round((float(_t0) - _f[0]) * sr))   # the pool's average tones
        return _f[1:][_i: _i + int(dur * sr)].copy()
    tones = min(M.HISB, key=lambda b: abs(np.log(b[0] / f0)))[1]
    tt = np.arange(int(dur * sr)) / sr; k = np.arange(1, len(tones) + 1)
    w = np.real(np.sum(tones[:, None] * np.exp(1j * 2 * np.pi * f0 * k[:, None] * tt[None, :]), 0))
    w = w - w.min(); w = w * (ph["flow_peak"] / w.max())
    for f0_, q_, g_ in SRCNOTCH:
        from scipy.signal import lfilter
        A_ = 10 ** (g_ / 40); w_ = 2 * np.pi * f0_ / sr; al = np.sin(w_) / (2 * q_)
        w = lfilter([1 + al * A_, -2 * np.cos(w_), 1 - al * A_], [1 + al / A_, -2 * np.cos(w_), 1 - al / A_], w)
    return w


def heard(y):
    """(y, sr) as the render hears it: with HEAD=1, resampled to 48 kHz through his head; else as is."""
    if not HEAD:
        return y, V.SR
    return BV.head_baffle_filter(resample_poly(y, 160, 147), 48000, float(z[1])), 48000


def tones_of(y, f0, sr=V.SR, a=0.12, b=0.28):
    seg = y[int(a * sr): int(b * sr)]; n = len(seg); win = np.hanning(n)
    F = np.fft.rfft(seg * win, 1 << 17); f = np.fft.rfftfreq(1 << 17, 1 / sr)
    lv = []
    for h in range(1, 41):
        s = (f > (h - 0.3) * f0) & (f < (h + 0.3) * f0); lv.append(20 * np.log10(np.abs(F[s]).max() + 1e-12))
    lv = np.array(lv); return lv - lv[0]


def held(t, nose):
    nlen, nloss, nost, svol = nose
    Z = np.array(z, float).copy(); Z[6] = nlen
    VM.PHYS.update(nose_loss=nloss, nostril=nost, sinuses=[(s[0], s[1], s[2] * svol) for s in SINUS0] or None)
    VM._setup(Z)
    fr = frame_at(MID[round(t["t"][0], 2)]); u = flow_for(t["f0"]); nfr = len(u) // V.STEP + 2
    y, sr_ = heard(V.synth_flow([fr] * nfr, np.r_[u, np.zeros((nfr - 1) * V.STEP - len(u))], [VM.walls_of(fr["areas"])] * nfr, None))
    return tones_of(y, t["f0"], sr_)


def err(lv, t, lo=150, hi=4000):
    k = np.arange(1, 41) * t["f0"]; sel = (k >= lo) & (k <= hi) & ~np.isnan(t["level"][:40])
    return np.maximum(lv[sel], -58) - np.maximum(t["level"][:40][sel], -58), k[sel]


def report(nose, tag):
    print(f"== {tag}: nose length {nose[0]:.2f}, lining x{nose[1]:.2f}, nostril x{nose[2]:.2f}, recesses x{nose[3]:.2f}")
    for t in TS:
        e, k = err(held(t, nose), t); mid = (k >= 700) & (k <= 1700)
        print(f"  {t['lab']}@{t['t'][0]:.2f}: rms {np.sqrt(np.mean(e ** 2)):5.1f} dB, 0.7-1.7k {np.mean(e[mid]):+5.1f}", flush=True)


nose0 = np.array([z[6], 1.0, 1.0, 1.0])
t0 = time.time(); report(nose0, "his current nose (checkpoint 8 lining)"); print(f"({time.time() - t0:.1f} s)")
if FIT:
    lo = np.log([0.5 * z[6], 0.25, 0.25, 0.01]); hi = np.log([2.5 * z[6], 8.0, 8.0, 20.0])
    res = lambda x: np.concatenate([err(held(t, np.exp(x)), t)[0] for t in TS])
    r = least_squares(res, np.log(nose0), bounds=(lo, hi), diff_step=0.05, max_nfev=60)
    report(np.exp(r.x), "fitted nose")
    json.dump(dict(nose=np.exp(r.x).tolist(), names=["nlen", "nose_loss", "nostril", "recess_volume_x"]),
              open("out/footing/engine_nose.json", "w"), indent=1)
