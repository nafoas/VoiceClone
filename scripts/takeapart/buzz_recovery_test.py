"""How much of a recovered buzz is the voice, and how much is the recovery method? A buzz of KNOWN shape is sent as
airflow through small mouths (VocalTractLab's man x0.6, his size: open "a", closed "i" and "u", a held N with the
nose open), at his pitches; the sound is then recovered exactly as his clip was (scripts/build/his_voice.py:
quasi-closed-phase inverse filtering, cut into cycles), and the recovered buzz is measured with the same
measures as out/takeapart/his_buzz.json. The difference is what the method adds or changes.
Writes out/takeapart/buzz_recovery_test.json."""
import json, os, sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/takeapart")); sys.path.insert(0, str(ROOT / "scripts/build")); sys.path.insert(0, str(ROOT / "scripts"))
import vtl_parts as P          # JD3 man, our engine (sets VTL_SPEAKER)
import his_voice as HV         # the recovery his clip went through
from his_buzz import pulse_params, shape
V = P.V; K = 0.6; FS = 48000


def pulse(f0, n_s, OQ, SQ, sr=44100, jit=0.005, seed=1):
    """Rosenberg-type flow pulses: open for OQ of the cycle, opening/closing time ratio SQ; small random jitter."""
    rng = np.random.default_rng(seed); out = []; t = 0
    while len(out) < n_s:
        T = int(round(sr / f0 * (1 + jit * rng.standard_normal()))); To = int(OQ * T); Tp = int(To * SQ / (1 + SQ)); Tn = To - Tp
        c = np.zeros(T); c[:Tp] = 0.5 * (1 - np.cos(np.pi * np.arange(Tp) / Tp)); c[Tp:To] = np.cos(0.5 * np.pi * np.arange(Tn) / Tn)
        out.extend(c)
    return np.array(out[:n_s])


def frames_for(s, velum):
    t = P.tube(s)
    fr = dict(lengths=t["tube_length"] * K, areas=t["tube_area"] * K * K, artic=t["tube_articulator"].astype(np.int32),
              incisor=float(t["incisor_position"]), velum=velum * K * K, ts3=float(t["tongue_tip_side_elevation"]))
    return fr


def measure_cycles(C, f0):
    S = np.array([shape(c) for c in C]); S = (S - S.min(1, keepdims=True)) / (np.ptp(S, 1, keepdims=True) + 1e-12)
    pp = pulse_params(np.median(S, 0)) or {}
    T = np.array([len(c) for c in C], float); P_ = T.mean(); N = int(round(P_)) * min(len(C), 12)
    M = np.fft.rfft(np.concatenate([shape(c, int(round(P_))) for c in C[:min(len(C), 12)]]))
    k = np.arange(1, int(6000 // f0) + 1); H = np.array([np.abs(M[int(round(kk * N / P_))]) for kk in k]); H = 20 * np.log10(H / H[0] + 1e-12)
    ok = (k * f0 >= 500) & (k * f0 <= 5000)
    return dict(OQ=pp.get("OQ"), SQ=pp.get("SQ"), NAQ=pp.get("NAQ"), H1_H2=round(float(-H[1]), 1),
                slope=round(float(np.polyfit(np.log2(k[ok] * f0), H[ok], 1)[0]), 1), tones=H[:12].round(1).tolist())


P.stock(); V.set_side_anatomy(23.0 * K, 2.5 * K * K, [0.6 * K] * 19, [a * K * K for a in (1.63, 2.07, 2.72, 3.59, 4.24, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, 0.76, 1.41, 1.74, 1.30, 1.74, 0.76)], K, 2.5 * K, 1.5 * K ** 3)
res = {}
shapes = {"a (open)": (P.shape("a"), 0.0), "i (closed)": (P.shape("i"), 0.0), "u (closed)": (P.shape("u"), 0.0), "N (nose open)": (P.shape("tt-alveolar-closure(a)"), 1.0)}
for src_name, OQ, SQ in (("normal pulse", 0.6, 2.5), ("soft pulse (like his)", 0.85, 1.6)):
    for f0 in (215.0, 265.0, 390.0):
        n44 = int(0.5 * 44100); u = pulse(f0, n44, OQ, SQ) * 5.0
        # the truth, through the same cutting and measuring
        u48 = resample_poly(u, 160, 147); Ct, _ = HV.cycles(u48 - 0.0, f0); true = measure_cycles(Ct[3:-3], f0)
        res[f"{src_name} | {f0:.0f} Hz | TRUE"] = true
        print(f"{src_name:22} {f0:4.0f} TRUE           ", {k: true[k] for k in ('OQ', 'SQ', 'NAQ', 'H1_H2', 'slope')}, flush=True)
        for nm, (s, vel) in shapes.items():
            fr = frames_for(s, vel); nfr = n44 // V.STEP + 1
            y = V.synth_flow([fr] * nfr, np.r_[u, np.zeros(nfr * V.STEP)][: (nfr - 1) * V.STEP])
            y48 = resample_poly(y, 160, 147); seg = y48[int(0.1 * FS): int(0.45 * FS)]
            seg = seg / (np.abs(seg).max() + 1e-12)
            flow, a2 = HV.qcp(seg, f0); C, _ = HV.cycles(flow, f0)
            if len(C) < 8:
                print(nm, "too few cycles"); continue
            r = measure_cycles(C[2:-2], f0); r["tone_error_dB"] = round(float(np.sqrt(np.mean((np.array(r["tones"]) - np.array(true["tones"][:len(r["tones"])])) ** 2))), 1)
            res[f"{src_name} | {f0:.0f} Hz | {nm}"] = r
            print(f"{'':22} {f0:4.0f} {nm:15}", {k: r[k] for k in ('OQ', 'SQ', 'NAQ', 'H1_H2', 'slope', 'tone_error_dB')}, flush=True)
P.stock()
json.dump(res, open(ROOT / "out/takeapart/buzz_recovery_test.json", "w"), indent=1, default=float)
