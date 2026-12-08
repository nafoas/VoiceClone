"""Footing ladder, source step: phrase 1 through his engine with REAL vocal folds (VocalTractLab's self-oscillating
triangular glottis, bun-sized, calibrated in roadmap step 2: models/vtl_folds2_his.json) driven by lung pressure,
instead of his recovered buzz pushed in as a fixed airflow. Pitch follows his clip; lung pressure on 0.03-1.00 s.
SHAPES=bun (our fitted mouth) | vtl (VocalTractLab's human articulation shrunk by K). PHYS=neutral|fixN.
Env: OUT, K, PRX (x the calibrated lung pressure); for VTL Prince also TUBES, NOSE (a fitted nose json: profile,
length, lining, nostril, recesses, soft palate), VELA (nasalised vowels), as render_footing.py. No voice-path dip
(SRCNOTCH): the folds make the airflow.
Run from the repo root: OUT=folds_vtl SHAPES=vtl BUNSIZE=0.8 python scripts/footing/render_folds.py"""
import os, sys, json
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json")
sys.path.insert(0, "scripts/build"); sys.argv = sys.argv[:1]
import numpy as np, soundfile as sf, parselmouth as pm
from scipy.signal import resample_poly
import anatomy_search as A
A.setup(); VC = A._W["VC"]; R = VC.R; VM = A._W["VM"]; M = A._W["M"]
import bun_vtl as BV, vtl_tube as V, bun_folds as BF
import build_catalogue

SHAPES = os.environ.get("SHAPES", "bun"); PHYSM = os.environ.get("PHYS", "neutral"); K = float(os.environ.get("K", 0.6))
OUT = os.environ["OUT"]; PRX = float(os.environ.get("PRX", 1.0))
z, ph, size = A.decode(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"]))
if PHYSM == "fixN":
    VM.PHYS.update(loss_q=ph["loss_q"], nose_loss=ph["nose_loss"], nostril=ph["nostril"],
                   tissue={r: (ph[f"{r}_mass"], ph[f"{r}_damp"], ph[f"{r}_stiff"]) for r in A.REGIONS})
else:
    VM.PHYS.update(loss_q=1.0, nose_loss=1.0, nostril=1.0, tissue={})
M.BUNSIZE[0] = size

if os.environ.get("NOSE"):   # a fitted nose, as render_footing.py
    from scipy.fft import idct
    NZ = json.load(open(os.environ["NOSE"])); xn = np.array(NZ["x"]); _hn0 = BV.his_nose

    def _his_nose_fit(size_, nlen_):
        L_, a_ = _hn0(size_, nlen_); a_ = a_.copy()
        a_[4:] = a_[4:] * np.exp(np.clip(idct(np.r_[xn[:4], np.zeros(11)], norm="ortho"), np.log(0.25), np.log(4)))
        return L_, a_
    BV.his_nose = _his_nose_fit
    nlen_f, nloss_f, nost_f = np.exp(xn[4:7])
    z = np.array(z, float).copy(); z[6] = nlen_f
    sins = [tuple(q) for q in NZ["sinuses"]] if NZ.get("sinuses") else \
        ([(q[0], q[1], q[2] * float(np.exp(xn[7]))) for q in VM.PHYS["sinuses"]] if VM.PHYS.get("sinuses") else None)
    VM.PHYS.update(nose_loss=nloss_f, nostril=nost_f, sinuses=sins)
    VM.PHYS["tissue"].pop("nose", None) if isinstance(VM.PHYS.get("tissue"), dict) else None
    print("nose from", os.environ["NOSE"], "length", round(nlen_f, 2), "lining x", round(nloss_f, 2), "nostril x", round(nost_f, 2))
ISTHMUS = float(json.load(open(os.environ["NOSE"])).get("isthmus") or 1.0) if os.environ.get("NOSE") else 1.0
VELA = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("VELA", "").split(",") if w]

FD = json.load(open("models/vtl_folds2_his.json")); FO = FD["folds"]
spk = BF.make_speaker(FD["static"], "out/footing/folds.speaker"); V.use_speaker(spk)
X, SRX = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
P = pm.Sound(X, SRX).to_pitch_ac(time_step=0.0025, pitch_floor=150, pitch_ceiling=700)
TT = P.xs(); F0 = P.selected_array["frequency"]; OK = F0 > 0
rc = lambda u: 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))
VON, VOFF = 0.03, 1.00

if SHAPES == "vtl":
    D = np.load(os.environ.get("TUBES", "out/footing/p1_tubes.npz")); DT = 110 / 44100; NV = len(D["len"])


def frame_at(tau, poses, hop, Z, sr, s0):
    if SHAPES == "vtl":
        q = float(np.clip(tau / DT, 0, NV - 1)); i = int(q); f = q - i; j = min(i + 1, NV - 1)
        lin = lambda key: (1 - f) * D[key][i] + f * D[key][j]
        a = np.maximum(lin("area") * K * K, 1e-4)
        fr = dict(lengths=lin("len") * K, areas=a, artic=D["art"][i].astype(np.int32), incisor=float(lin("inc")) * K,
                  velum=float(lin("vel")) * K * K, ts3=float(lin("tts")))
        for (v0, v1, va) in VELA:   # nasalised vowels, as render_footing.py
            ramp = float(np.clip(1 - max(v0 - tau, tau - v1, 0) / 0.025, 0, 1))
            fr["velum"] = max(fr["velum"], va * ramp * K * K)
        if ISTHMUS != 1.0:   # the soft palate's drop, as render_footing.py
            fr["areas"] = a = a.copy(); a[16:20] *= np.exp(np.log(ISTHMUS) * np.clip(fr["velum"] / 0.33, 0, 1))
        return fr, a
    q = np.clip((tau - s0) * sr / hop, 0, len(poses) - 1); i = int(np.floor(q)); f = q - i; j = min(i + 1, len(poses) - 1)
    pz = (1 - f) * poses[i] + f * poses[j]
    a, L, frac, port = M.area_of(Z, pz)
    if pz[5] < 0.04:
        a = M.seal(a, "m")
    return BV.frame(a, L, frac, VM.ART, L - 0.48, port), a


def through_folds(src48, mins, poses, hop, Z, sr):
    VM._setup(Z)
    s0 = R.render_phrase.poses[1]; n = len(src48)
    nfr = int(n / sr * V.SR) // V.STEP + 2
    t = s0 + np.arange(nfr) * V.STEP / V.SR
    _LIB = V._LIB; out = []; buf = np.zeros(V.STEP); fcs = []
    V._LIB.vtlSynthesisReset()
    for k, tau in enumerate(t):
        fr, a = frame_at(tau, poses, hop, Z, sr, s0)
        V.set_walls(*VM.walls_of(fr["areas"]))
        fcs.append(1.84 * 35000 / (np.pi * 2 * np.sqrt(a.max() / np.pi)))
        g = V.glottis_shape("modal")
        g[:6] = [float(np.interp(tau, TT[OK], F0[OK])), FO["PR"] * PRX * min(rc((tau - VON) / 0.02), 1 - rc((tau - (VOFF - 0.03)) / 0.03)),
                 FO["XB"], FO["XT"], FO["AA"], FO["AS"]]
        m = 0 if k == 0 else V.STEP
        L = np.ascontiguousarray(fr["lengths"], np.float64); Ar = np.ascontiguousarray(np.maximum(fr["areas"], 1e-4 if k == 0 else 0.0))
        art = np.ascontiguousarray(fr["artic"], np.int32); gp = np.ascontiguousarray(g, np.float64)
        r = _LIB.vtlSynthesisAddTube(m, buf.ctypes.data_as(V._D), L.ctypes.data_as(V._D), Ar.ctypes.data_as(V._D),
                                     art.ctypes.data_as(V._I), float(fr["incisor"]), float(fr["velum"]), float(fr.get("ts3", 0.0)),
                                     gp.ctypes.data_as(V._D))
        assert r == 0, r
        if m:
            out.append(buf.copy())
    y = resample_poly(np.concatenate(out), 160, 147)
    y = BV.head_baffle_filter(y, sr, float(Z[1]))
    if VM.XMODE:
        y = VM.cross_mode_limit(y, sr, t[1:] - s0, np.array(fcs[1:]))
    return np.r_[y, np.zeros(max(0, n - len(y)))][:n]


VM.through_engine = through_folds
R.PHRASES = [build_catalogue.PHRASES[0]]
y = VC.render(z, A._W["st"]["tp"], cons=False)
np.save(f"out/footing/{OUT}.npy", y); sf.write(f"out/footing/{OUT}.wav", y / np.abs(y).max() * 0.5, 48000)
print("done", OUT, len(y) / 48000, float(np.abs(y).max()))
