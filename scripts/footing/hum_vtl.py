"""Hummy Bnuy H1 test (ROADMAP) for VTL Prince: a held "mmm" and "nnn" (his own buzz, moving with his phrase-1 pitch,
his breath in and out: scripts/build/hum_test.py's held()), with the mouth held in VTL Prince's m / first-n shape
(out/footing/p1_prince3_tubes.npz at mid-closure, shrunk x0.6), through his engine (checkpoint 8's tissue).
NOSE=<fitted nose json> adds the night's rabbit nose and soft palate. Same numbers as hum_test.py.
TUBES= (VTL Prince's tubes), SRCNOTCH= (as render_footing.py).
Run from the repo root: [NOSE=...] BUNSIZE=0.8 python scripts/footing/hum_vtl.py OUT.wav [label]"""
import os, sys, json
OUT = sys.argv[1]; LABEL = sys.argv[2] if len(sys.argv) > 2 else ""
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json")
sys.path.insert(0, "scripts/build"); sys.argv = [sys.argv[0], OUT]
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import hum_test as H
A = H.A; A.setup()
VM = A._W["VM"]; M = A._W["M"]; VC = A._W["VC"]; R = VC.R
import bun_vtl as BV, vtl_tube as V
z, ph, size = A.decode(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"])); M.BUNSIZE[0] = size
VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=1.0, nose_loss=1.0, nostril=1.0, tissue={})
ISTHMUS = 1.0
if os.environ.get("NOSE"):
    from scipy.fft import idct
    NZ = json.load(open(os.environ["NOSE"])); xn = np.array(NZ["x"]); _hn0 = BV.his_nose

    def _his_nose_fit(size_, nlen_):
        L_, a_ = _hn0(size_, nlen_); a_ = a_.copy()
        a_[4:] = a_[4:] * np.exp(np.clip(idct(np.r_[xn[:4], np.zeros(11)], norm="ortho"), np.log(0.25), np.log(4)))
        return L_, a_
    BV.his_nose = _his_nose_fit
    nlen_f, nloss_f, nost_f = np.exp(xn[4:7]); z = np.array(z, float); z[6] = nlen_f
    VM.PHYS.update(nose_loss=nloss_f, nostril=nost_f, sinuses=[tuple(q) for q in NZ["sinuses"]] if NZ.get("sinuses") else VM.PHYS.get("sinuses"))
    ISTHMUS = float(NZ.get("isthmus") or 1.0)
R.Z[:] = z; M.body(R.Z)
K = 0.6; D = np.load(os.environ.get("TUBES", "out/footing/p1_prince3_tubes.npz")); DT = 110 / 44100
HOLD_AT = {"n": 0.12, "m": 0.57}
SRCNOTCH = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("SRCNOTCH", "").split(",") if w]
CUR = ["n"]


def through_vtl_held(src48, mins, poses, hop, Z, sr):
    VM._setup(Z)
    i = int(round(HOLD_AT[CUR[0]] / DT)); a = np.maximum(D["area"][i] * K * K, 1e-4)
    fr = dict(lengths=D["len"][i] * K, areas=a, artic=D["art"][i].astype(np.int32), incisor=float(D["inc"][i]) * K,
              velum=float(D["vel"][i]) * K * K, ts3=float(D["tts"][i]))
    if ISTHMUS != 1.0:
        a = a.copy(); a[16:20] *= np.exp(np.log(ISTHMUS) * np.clip(fr["velum"] / 0.33, 0, 1)); fr["areas"] = a
    u44 = resample_poly(VM.airflow(src48, mins), 147, 160)
    for f0_, q_, g_ in SRCNOTCH:   # the voice-path dip, as render_footing.py SRCNOTCH= (open problem 28)
        from scipy.signal import lfilter
        A_ = 10 ** (g_ / 40); w_ = 2 * np.pi * f0_ / V.SR; al = np.sin(w_) / (2 * q_)
        u44 = lfilter([1 + al * A_, -2 * np.cos(w_), 1 - al * A_], [1 + al / A_, -2 * np.cos(w_), 1 - al / A_], u44)
    nfr = len(u44) // V.STEP + 2
    y44 = V.synth_flow([fr] * nfr, np.r_[u44, np.zeros((nfr - 1) * V.STEP - len(u44))], [VM.walls_of(fr["areas"])] * nfr, None)
    y = BV.head_baffle_filter(resample_poly(y44, 160, 147), sr, float(Z[1]))
    n = len(src48); return np.r_[y, np.zeros(max(0, n - len(y)))][:n]


VM.through_engine = through_vtl_held
X, sr = A._W["X"], A._W["sr"]; TT, FF0 = VC.TT, VC.FF0
from build_catalogue import PHRASES
his = [(l, s, e) for ph_ in PHRASES[:1] for l, s, e, _ in ph_ if l in ("n", "m")]
f0 = {}
for l, s, e in his:
    k = (TT >= s) & (TT <= e) & (FF0 > 0); f0.setdefault(l, []).extend(FF0[k].tolist())
f0 = {l: float(np.median(v)) for l, v in f0.items()}
res, pieces, gap = {}, [], np.zeros(int(0.4 * sr)); rms = lambda w: np.sqrt(np.mean(w ** 2)) + 1e-12; lev = {}
for l, s, e in his:
    a, b = s + 0.15 * (e - s), e - 0.15 * (e - s); res[f"his {l}@{s:.2f}"] = H.numbers(X[int(a * sr): int(b * sr)], sr)
    lev.setdefault(l, []).append(rms(X[int(a * sr): int(b * sr)]))
    w = X[int((s - 0.01) * sr): int((e + 0.01) * sr)]; pieces += [0.1 * w / rms(w), gap]
pieces += [gap]
for l in ("m", "n"):
    CUR[0] = l; y = H.held(l, f0[l]); mid = y[int(0.25 * sr): int((H.HOLD_S - 0.1) * sr)]
    res[f"VTL Prince held {l}{l}{l} ({f0[l]:.0f} Hz)"] = H.numbers(mid * float(np.mean(lev[l])) / rms(mid), sr)
    pieces += [0.1 * y / rms(mid), gap]
sf.write(OUT, np.concatenate(pieces) * 0.5 / max(1e-9, max(np.abs(q).max() for q in pieces)), sr)
print(f"{LABEL}  (wrote {OUT})")
print(f"{'':34} hum<500  0.5-1.5k  1.5-4k  bright>4k  centre   H1-H2")
for k, v in res.items():
    print(f"  {k:32} {v['hum']:5.0f}%   {v['mid']:5.0f}%   {v['upper']:5.0f}%   {v['bright']:5.1f}%   {v['centre']:5.0f} Hz  {v['h1h2']:5.1f} dB")
json.dump(res, open(os.path.splitext(OUT)[0] + "_numbers.json", "w"), indent=1, ensure_ascii=False)
