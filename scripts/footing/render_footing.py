"""Footing ladder: render phrase 1 ("Nannarmunis") through his engine (his buzz as airflow, his nose, his head),
with the mouth's shapes either ours (SHAPES=bun: the current fitted mouth) or VocalTractLab's own human articulation
of the same phonemes on his timing, shrunk to his size (SHAPES=vtl: lengths x K, areas x K^2).
PHYS=fixN: the search's tissue/loss settings (as now); PHYS=neutral: checkpoint 8's (all x1).
Env: OUT name, K (0.6), TUBES (npz of VTL tube states), NOSE (a fitted nose json, engine_nose2.py). Run from the repo root: OUT=vtl_neutral SHAPES=vtl PHYS=neutral BUNSIZE=0.8 python scripts/footing/render_footing.py
(needs out/footing/p1_tubes.npz from scripts/footing/vtl_human.py)."""
import os, sys, json
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json")
sys.path.insert(0, "scripts/build"); sys.argv = sys.argv[:1]
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
import anatomy_search as A
A.setup(); VC = A._W["VC"]; R = VC.R; VM = A._W["VM"]; M = A._W["M"]
import bun_vtl as BV, vtl_tube as V
import build_catalogue

SHAPES = os.environ.get("SHAPES", "bun"); PHYSM = os.environ.get("PHYS", "fixN"); K = float(os.environ.get("K", 0.6))
OUT = os.environ["OUT"]
z, ph, size = A.decode(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"]))
if PHYSM == "fixN":
    VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=ph["loss_q"], nose_loss=ph["nose_loss"], nostril=ph["nostril"],
                   tissue={r: (ph[f"{r}_mass"], ph[f"{r}_damp"], ph[f"{r}_stiff"]) for r in A.REGIONS})
else:
    VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=1.0, nose_loss=1.0, nostril=1.0, tissue={})
M.BUNSIZE[0] = size
if os.environ.get("FOSSA"):   # probe: piriform fossae beside his larynx, "length_cm:volume_cm3" (a side branch's zero)
    VM.PHYS["fossa"] = tuple(float(q) for q in os.environ["FOSSA"].split(":"))
    print("fossa", VM.PHYS["fossa"])
if os.environ.get("LOSSQ"):   # the tube's wall losses x LOSSQ of checkpoint 8's (rule 2 caps: x0.5-x2)
    VM.PHYS["loss_q"] = float(os.environ["LOSSQ"])
if os.environ.get("NOSE"):   # a fitted nose (scripts/footing/engine_nose2.py): passage profile, length, lining, nostril, recesses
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
ISTHMUS = float(os.environ.get("ISTHMUS", ISTHMUS))
LEAKS = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("LEAKS", "").split(",") if w]   # "t0:t1:cm2,..." (his time)
# VELA="t0:t1:v,...": a nasalised vowel (his ã and hummy u are nasalised; VocalTractLab's vowels shut the velum): the
# velum opening is held at least v (VocalTractLab's units, before x K^2) over t0-t1 of his time, ramped over 25 ms
VELA = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("VELA", "").split(",") if w]
WIDE = float(os.environ.get("WIDE", json.load(open(os.environ["START_FROM"])).get("wide", 1.0)))
if WIDE != 1.0:   # probe (rule 9): every cross-section of the bun anatomy x WIDE (engine_bun.py WIDE=)
    _tube0 = M.tube
    M.tube = lambda p9, neck, lar: (lambda r: (r[0] * WIDE,) + tuple(r[1:]))(_tube0(p9, neck, lar))
    print("bun anatomy cross-sections x", WIDE)
if SHAPES == "bun" and ISTHMUS != 1.0:   # the soft palate's drop for the bun mouth's frames too
    _frame0 = BV.frame

    def _frame_isth(*a_, **k_):
        fr_ = _frame0(*a_, **k_); ar_ = fr_["areas"].copy()
        ar_[16:20] *= np.exp(np.log(ISTHMUS) * np.clip(fr_["velum"] / 0.33, 0, 1)); fr_["areas"] = ar_
        return fr_
    BV.frame = _frame_isth
SRCNOTCH = [tuple(float(q) for q in w.split(":")) for w in os.environ.get("SRCNOTCH", "").split(",") if w]


def _notch(u):
    from scipy.signal import lfilter
    for f0_, q_, g_ in SRCNOTCH:   # RBJ peaking filter, gain g_ dB (negative: a dip) at f0_, quality q_
        A_ = 10 ** (g_ / 40); w_ = 2 * np.pi * f0_ / V.SR; al = np.sin(w_) / (2 * q_)
        b_ = [1 + al * A_, -2 * np.cos(w_), 1 - al * A_]; a_ = [1 + al / A_, -2 * np.cos(w_), 1 - al / A_]
        u = lfilter(b_, a_, u)
    return u


if SHAPES == "vtl":
    D = np.load(os.environ.get("TUBES", "out/footing/p1_tubes.npz")); DT = 110 / 44100; NV = len(D["len"])
    AMIN = float(os.environ.get("AMIN", 1e-4))

    def through_vtl(src48, mins, poses, hop, Z, sr):
        VM._setup(Z)
        s0 = R.render_phrase.poses[1]
        u44 = resample_poly(VM.airflow(src48, mins), 147, 160)
        if os.environ.get("FLOWAC") == "1":   # probe (diagnostic only, 12-08): the airflow's steady part removed (10-ms running
            from scipy.ndimage import uniform_filter1d   # mean), so no pressure can build behind a closure; unphysical
            u44 = u44 - uniform_filter1d(u44, int(0.010 * V.SR))
        if SRCNOTCH:   # probe (open problem 28): a fixed zero on the voice's path only (not the mouth's noise), standing
            u44 = _notch(u44)   # in for lossy piriform fossae beside his larynx; "f_Hz:Q:gain_dB"
        if os.environ.get("DUMPFLOW"):   # diagnostic: the airflow the engine is fed (44.1 kHz, phrase time from s0)
            np.save(os.environ["DUMPFLOW"], np.r_[s0, u44])
        nfr = len(u44) // V.STEP + 2
        t = np.arange(nfr) * V.STEP / V.SR
        frames, walls, fcs = [], [], []
        for tt in t:
            q = float(np.clip((s0 + tt) / DT, 0, NV - 1)); i = int(q); f = q - i; j = min(i + 1, NV - 1)
            lin = lambda key: (1 - f) * D[key][i] + f * D[key][j]
            a = np.maximum(lin("area") * K * K, AMIN)
            fr = dict(lengths=lin("len") * K, areas=a, artic=D["art"][i].astype(np.int32), incisor=float(lin("inc")) * K,
                      velum=float(lin("vel")) * K * K, ts3=float(lin("tts")))
            for (v0, v1, va) in VELA:
                ramp = float(np.clip(1 - max(v0 - (s0 + tt), (s0 + tt) - v1, 0) / 0.025, 0, 1))
                fr["velum"] = max(fr["velum"], va * ramp * K * K)
            for (l0, l1, la) in LEAKS:   # an n whose tongue tip doesn't quite seal (a quick n between vowels): its narrowest gap
                if l0 <= s0 + tt <= l1:
                    a = np.maximum(a, la); fr["areas"] = a
            if ISTHMUS != 1.0:   # his long soft palate drops onto the tongue as the velum opens (engine_nose2.py's isthmus)
                fr["areas"] = a = a.copy(); a[16:20] *= np.exp(np.log(ISTHMUS) * np.clip(fr["velum"] / 0.33, 0, 1))
            frames.append(fr); walls.append(VM.walls_of(a))
            fcs.append(1.84 * 35000 / (np.pi * 2 * np.sqrt(a.max() / np.pi)))
        y44 = V.synth_flow(frames, np.r_[u44, np.zeros((nfr - 1) * V.STEP - len(u44))], walls, None)
        y = resample_poly(y44, 160, 147)
        y = BV.head_baffle_filter(y, sr, float(Z[1]))
        if VM.XMODE:
            y = VM.cross_mode_limit(y, sr, t, np.array(fcs))
        n = len(src48)
        return np.r_[y, np.zeros(max(0, n - len(y)))][:n]
    VM.through_engine = through_vtl

R.PHRASES = [build_catalogue.PHRASES[0]]
y = VC.render(z, A._W["st"]["tp"], cons=False)
if os.environ.get("BANK_LOG"):   # debug: which of his recorded cycles played when (render_his.BANK_LOG)
    np.save(os.environ["BANK_LOG"], np.array(R.BANK_LOG[1:]))
np.save(f"out/footing/{OUT}.npy", y); sf.write(f"out/footing/{OUT}.wav", y / np.abs(y).max() * 0.5, 48000)
print("done", OUT, len(y) / 48000)
