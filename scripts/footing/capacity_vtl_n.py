"""Capacity test (BUILD_RULES §0 rule 1): can ANY VocalTractLab mouth shape, inside its own parameter ranges, make
his nasal murmur in the engine (with the night's rabbit nose and soft palate, models/candidates/night_nose_fit3.json)?
The first n (and the m) stay 10-12 dB over his at 1-2 kHz in every version. Free: the 17 tract parameters but the
velum's (VO, VS: kept as VTL Prince's at the murmur), within VocalTractLab's ranges; the closure is kept (the
narrowest front section must stay shut: a penalty), the lips shut for the m. Held murmur at his pitch with his
voice pool; matched: his tones re the 1st (150 Hz-4 kHz) and his bands re the 1st tone (0.5-1/1-2/2-4/4-8 kHz,
weight 2), as engine_nose2.py. Prints the best error per sound and writes out/footing/capacity_vtl_n.json.
Env: TUBES (VTL Prince's tubes; default the v6 ones), LABS ("n1,m,n3"), NFEV, LAM (pull toward the start, 0.3),
NOSEJ (the nose json; default fit3), GAPMAX (cm2 the closure may open; default 0.002), STARTS, OUTJ, FIX, VOWVEL,
RELF2/RELW/RELT (also ask the n to release into his F2: see f2_released), F3T/F3W (a vowel's F3, e.g. his r-coloured "ar"), PJSTART, TW (weights on the lowest tones), HEAD=1 + SRCNOTCH (held as the render: voice-path dip, his head), BANDS5=1 (+ 8-12 kHz band).
Vowels too (LABS a, ar, u, i, r): no closure, the velum held open as the renders' VELA. BW "1.5,2,4,2" (0 for 4-8 kHz
if the voice-path dip matters: the held voice has none).
Run from the repo root: BUNSIZE=0.8 python scripts/footing/capacity_vtl_n.py"""
import os, sys, json
os.environ["ISTH"] = "1"; os.environ.setdefault("TUBES", "out/footing/p1_prince_tc5_tubes.npz")
sys.argv = sys.argv[:1]
exec(open("scripts/footing/engine_nose2.py").read().split('if __name__ == "__main__":')[0])
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close

_close(); _initialize(os.environ.get("SPEAKER", "models/candidates/prince_vtl_r.speaker"))
INFO = v.get_param_info("tract"); NAMES = [p["name"] for p in INFO]
LO = np.array([p["min"] for p in INFO]); HI = np.array([p["max"] for p in INFO]); RNG = HI - LO
FREE = [i for i, n in enumerate(NAMES) if n not in ["VS", "VO"] + [q for q in os.environ.get("FIX", "").split(",") if q]]   # FIX="TTX,TTY": also held
LAM = float(os.environ.get("LAM", 0.3))
XN = np.array(json.load(open(os.environ.get("NOSEJ", "models/candidates/night_nose_fit3.json")))["x"])
PROF[0] = XN[:4]; _nl, _nloss, _nost = np.exp(XN[4:7]); ZN = np.array(z, float).copy(); ZN[6] = _nl
VM.PHYS.update(nose_loss=_nloss, nostril=_nost, sinuses=sinuses_of(XN)); VM._setup(ZN)
ISF = float(np.exp(XN[-1]))
SND = {"n1": (0.05, 0.12), "n2": (0.30, 0.34), "m": (0.52, 0.57), "n3": (0.73, 0.76)}   # his label start, VTL Prince's mid-murmur time
# vowels too (no closure): his label start, mid time, his window for the bands, the velum held at least (VELA, as v5-v9)
VOW = {"a": (0.155, 0.23, (0.18, 0.28), 0.15), "ar": (0.375, 0.42, (0.39, 0.45), 0.15), "u": (0.61, 0.67, (0.63, 0.71), 0.4),
       "i": (0.79, 0.88, (0.82, 0.96), 0.0), "r": (0.47, 0.495, (0.475, 0.515), 0.0)}
for _q in [w for w in os.environ.get("VOWVEL", "").split(",") if w]:   # e.g. "u=0.2": another velum for a vowel
    _k, _v = _q.split("="); VOW[_k] = VOW[_k][:3] + (float(_v),)
for _k, (_t0, _tm, _w, _va) in VOW.items():
    SND[_k] = (_t0, _tm); HISBANDS[_t0] = bands_of(X, [q for q in M.T if round(q["t"][0], 3) == _t0][0]["f0"], SRX, *_w)


def frame_of(s, vel, closure):
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
    L = np.array(ts["tube_length"]); a = np.array(ts["tube_area"]); art = np.array(ts["tube_articulator"])
    # the closure by VocalTractLab's own articulator labels (1 tongue, 3 lower lip), not by section number: a lip closure
    # can slide into sections 24-38, so until 12-08 19:30 a "tip" closure could be made by the lips (an m), and an m
    # sealed by the tongue behind the lips passed as an m. The other articulator must stay open (> OPENMIN cm2).
    tg = a[art == 1].min(); lp = a[art == 3].min() if (art == 3).any() else 9.0; om = float(os.environ.get("OPENMIN", 0.1))
    gap = (lp if tg > om else 1.0) if closure == "lips" else ((tg if lp > om else 1.0) if closure == "tip" else 0.0)
    fr = dict(lengths=L * K, areas=np.maximum(a * K * K, 1e-4), artic=art.astype(np.int32), incisor=float(ts["incisor_position"]) * K,
              velum=vel, ts3=float(ts["tongue_tip_side_elevation"]))
    return isthmus(fr, ISF), gap


def held_of(s, t, vel, closure):
    fr, gap = frame_of(s, vel, closure)
    u = flow_for(t["f0"]); nfr = len(u) // V.STEP + 2
    y, sr_ = heard(V.synth_flow([fr] * nfr, np.r_[u, np.zeros((nfr - 1) * V.STEP - len(u))], [VM.walls_of(fr["areas"])] * nfr, None))
    return tones_of(y, t["f0"], sr_), bands_of(y, t["f0"], sr_, 0.12, 0.28), gap


TIP = [NAMES.index(n) for n in ("TTX", "TTY", "TS1", "TS2", "TS3")]


def f2_released(s, sv):
    """F2 at his size (Hz) of the shape s with the tongue tip (and its sides) and velum where the vowel sv has them: the
    first instant after the n's release (VocalTractLab's own transfer function, / K)."""
    from scipy.signal import find_peaks
    r = s.copy(); r[TIP] = sv[TIP]; r[[NAMES.index("VO"), NAMES.index("VS")]] = sv[[NAMES.index("VO"), NAMES.index("VS")]]
    m = np.asarray(v.tract_state_to_transfer_function(v.tract_state_to_limited_tract_state(r))["magnitude_spectrum"]); f = np.arange(len(m)) * 44100 / len(m)
    sel = f < 4000 * K; pk, _ = find_peaks(20 * np.log10(m[sel] + 1e-12), prominence=3)
    return float(f[sel][pk][1] / K) if len(pk) > 1 else 0.0


def f3_of(s):
    """F3 at his size (Hz) of shape s: VocalTractLab's own transfer function (the oral tract), third peak / K."""
    from scipy.signal import find_peaks
    m = np.asarray(v.tract_state_to_transfer_function(v.tract_state_to_limited_tract_state(s))["magnitude_spectrum"]); f = np.arange(len(m)) * 44100 / len(m)
    sel = (f > 150 * K) & (f < 6000 * K); pk, _ = find_peaks(20 * np.log10(m[sel] + 1e-12), prominence=2)
    return float(f[sel][pk][2] / K) if len(pk) > 2 else 20000.0


# F3T: also ask a vowel for his F3 (Hz; e.g. 3206 for his r-coloured "ar"), F3W per 100 Hz (default 2);
# PJSTART="file.json:key": start from that shape's parameters instead of the tubes' (velum kept from the tubes)
F3T = float(os.environ.get("F3T", 0)); F3W = float(os.environ.get("F3W", 2.0))
TW = np.array([float(q) for q in os.environ["TW"].split(",")]) if os.environ.get("TW") else None
RELF2 = float(os.environ.get("RELF2", 0)); RELW = float(os.environ.get("RELW", 3.0)); RELT = float(os.environ.get("RELT", 0.20))
# RELF2: his F2 just after this n's release (Hz); the shape is also asked to release into it (RELW per 100 Hz; the
# vowel's tip and velum taken from the tubes at RELT s)

if __name__ == "__main__":
    from scipy.optimize import least_squares
    out = {}
    for lab in os.environ.get("LABS", "n1,m,n3").split(","):
        t0, tm = SND[lab]; t = [q for q in M.T if round(q["t"][0], 3) == t0][0]; closure = "lips" if lab == "m" else ("none" if lab in VOW else "tip")
        i = int(round(tm / DT)); s0 = D["tract"][i].copy(); vel = max(float(D["vel"][i]), VOW[lab][3] if lab in VOW else 0) * K * K
        sv = D["tract"][int(round(RELT / DT))].copy()
        if os.environ.get("PJSTART"):
            _f, _k = os.environ["PJSTART"].split(":"); _p = np.array(json.load(open(_f))[_k]["params"])
            s0[FREE] = _p[FREE]

        def resid(x):
            s = s0.copy(); s[FREE] = np.clip(x, LO[FREE], HI[FREE])
            lv, bd, gap = held_of(s, t, vel, closure); e, k = err(lv, t)
            rel = [RELW * (f2_released(s, sv) - RELF2) / 100] if RELF2 else []
            rel += [F3W * (f3_of(s) - F3T) / 100] if F3T else []
            if TW is not None:   # extra weight on the lowest tones (TW="1,4,4": tone 1, 2, 3; the hum's roundness)
                e = e.copy(); e[: len(TW)] *= TW[: len(e)]
            return np.r_[e, BW * (bd - HISBANDS[t0]), 300 * max(gap - float(os.environ.get("GAPMAX", 0.002)), 0), np.sqrt(LAM * 100) * (s[FREE] - s0[FREE]) / RNG[FREE], rel]

        def show(x, tag):
            s = s0.copy(); s[FREE] = np.clip(x, LO[FREE], HI[FREE]); lv, bd, gap = held_of(s, t, vel, closure); e, k = err(lv, t)
            r = float(np.sqrt(np.mean(e ** 2))); print(f"   first tones re the 1st, ours {np.round(lv[:4], 1).tolist()} his {np.round(t['level'][:4], 1).tolist()}")
            print(f"{lab} {tag}: tones rms {r:5.1f} dB | bands minus his {np.round(bd - HISBANDS[t0], 1).tolist()} | gap {gap:.4f} cm2"
                  + (f" | F2 released {f2_released(s, sv):.0f} Hz (his {RELF2:.0f})" if RELF2 else "")
                  + (f" | F3 {f3_of(s):.0f} Hz (his {F3T:.0f})" if F3T else ""), flush=True)
            return r, s
        r0, _ = show(s0[FREE], "start (TUBES)")
        best = None
        for st in range(int(os.environ.get("STARTS", 2))):
            x0 = s0[FREE] + (0 if st == 0 else np.random.default_rng(st).normal(0, 0.1, len(FREE)) * RNG[FREE])
            r = least_squares(resid, np.clip(x0, LO[FREE] + 1e-6, HI[FREE] - 1e-6), bounds=(LO[FREE], HI[FREE]), diff_step=0.02,
                              max_nfev=int(os.environ.get("NFEV", 30)))
            if best is None or r.cost < best.cost:
                best = r
        r1, s1 = show(best.x, "best VocalTractLab shape")
        moved = {NAMES[j]: round(float(s1[j] - s0[j]), 2) for j in FREE if abs(s1[j] - s0[j]) > 0.05 * RNG[j]}
        print(f"   moved (> 5 % of range): {moved}", flush=True)
        out[lab] = dict(start=r0, best=r1, params=s1.tolist(), start_params=s0.tolist(), moved=moved)
    json.dump(out, open(os.environ.get("OUTJ", "out/footing/capacity_vtl_n.json"), "w"), indent=1)
