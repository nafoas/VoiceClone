"""Proof of concept: his own buzz opening his folds (ROADMAP C1, approved 12-02, never built).

Today his buzz is PUSHED into the throat as airflow (vtl_tube.synth_flow): the mouth cannot act back on it, and a
sealed mouth does not stop it. Here his buzz instead sets how far his folds OPEN, cycle by cycle, and lungs push the
air through them (engine: vtlSynthesisAddTubeArea); the airflow comes from the physics.
1. Calibrate: find the opening that gives exactly his recorded airflow in the shape it is compared in (an open "a").
2. Same shape: does "his buzz opening his folds" sound like "his buzz pushed in"? (it should: nothing is lost)
3. An N (nose open), the same opening: what does the N's load do to the air through his folds?
4. A sealed mouth with the nose shut: does the buzz stop by itself?
The mouth is VocalTractLab's man at x0.6 (step 1's small mouth), not his: this tests the mechanism only.
Writes out/takeapart/buzz_through_folds.json."""
import json, sys
from pathlib import Path
import numpy as np
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/takeapart")); sys.path.insert(0, str(ROOT / "scripts/build"))
import vtl_parts as P
V = P.V; K = 0.6; SR = 44100
LUNG = 9000.0        # dPa (900 Pa: the bun folds' fitted lung pressure; rabbits phonate from ~700 Pa)
PEAK = 20.0          # cm3/s at his strongest (rabbit-plausible: ~0.005 cm2 open at 900 Pa)
RHO = 1.14e-3
d = np.load(ROOT / "models/his_voice.npz")


def his_flow(dur=0.6):
    """His recovered cycles from his open "a" (clip 0.155 s) and "ar" (0.375 s), each averaged with its neighbours
    (as the render does), at their own lengths (his pitch and jitter), played forward then back; shut = 0 flow."""
    C = []
    for i in (1, 3):
        cy = np.split(d[f"cyc_{i}"], np.cumsum(d[f"len_{i}"])[:-1]); L = 1024
        S = np.array([np.interp(np.linspace(0, 1, L, endpoint=False), np.linspace(0, 1, len(c), endpoint=False), c) for c in cy])
        S = np.array([S[max(0, j - 1): j + 2].mean(0) for j in range(len(S))])
        for s, c in zip(S, cy):
            n = int(round(len(c) * SR / 48000)); q = np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, L, endpoint=False), s)
            C.append(q - q.min())
    seq = C + C[-2:0:-1]; out = []
    while len(out) < dur * SR:
        out.extend(np.concatenate(seq))
    u = np.array(out[: int(dur * SR)]); return u * PEAK / u.max()


def frames(s, velum, n):
    t = P.tube(s)
    fr = dict(lengths=t["tube_length"] * K, areas=t["tube_area"] * K * K, artic=t["tube_articulator"].astype(np.int32),
              incisor=float(t["incisor_position"]), velum=velum * K * K, ts3=float(t["tongue_tip_side_elevation"]))
    return [fr] * n


def harm(y, f0, a=0.15, b=0.55, nh=20):
    y = y[int(a * SR): int(b * SR)]; S = np.abs(np.fft.rfft(y * np.hanning(len(y)))); f = np.fft.rfftfreq(len(y), 1 / SR)
    return np.array([20 * np.log10(S[(f > f0 * h - 0.4 * f0) & (f < f0 * h + 0.4 * f0)].max() + 1e-12) for h in range(1, nh + 1)])


P.stock()
V.set_side_anatomy(23.0 * K, 2.5 * K * K, [0.6 * K] * 19, [a * K * K for a in (1.63, 2.07, 2.72, 3.59, 4.24, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, 0.76, 1.41, 1.74, 1.30, 1.74, 0.76)], K, 2.5 * K, 1.5 * K ** 3)
u = his_flow(); n = len(u) // V.STEP + 1; u = u[: (n - 1) * V.STEP]; pad = lambda x: np.r_[x, np.zeros(n * V.STEP)][: (n - 1) * V.STEP]
f0 = 48000 / np.median(np.r_[d["len_1"], d["len_3"]])
A_, N_, D_ = P.shape("a"), P.shape("tt-alveolar-closure(a)"), P.shape("tt-alveolar-closure(a)")

ALL = {}
for FOL in (False, True):
    res = {"lung_dPa": LUNG, "peak_flow_cm3_s": PEAK, "f0": round(f0, 1), "opening follows the push": FOL}
    # 1. calibrate the opening on the open "a"
    on = u > 0.02 * PEAK
    G = np.sqrt(2 * LUNG / RHO)          # cm/s: flow per cm2 of opening at the lungs' full push (Bernoulli)
    AMAX = 0.05                           # cm2: a cap far above any bun opening (a 3.8 mm fold 1.3 mm apart)
    A = np.where(on, u / G, 0.0); hist = []; best = (9e9, A)
    for it in range(25):
        y, U = V.synth_area(frames(A_, 0.0, n), pad(A), LUNG, follow=FOL)
        m = slice(int(0.1 * SR), int(0.55 * SR)); e = float(np.sqrt(np.mean((U[m] - u[m]) ** 2)) / PEAK)
        hist.append(round(e, 4)); print(f"calibration {it}: airflow error {100 * e:.2f}% of his peak", flush=True)
        if e < best[0]:
            best = (e, A.copy())
        # damped additive correction (Newton step with the steady gain G), smoothed over ~0.1 ms, kept physical
        du = np.convolve(u - U, np.ones(5) / 5, mode="same")
        A = np.where(on, np.clip(A + 0.5 * du / G, 0.0, AMAX), 0.0)
    A = best[1]
    y_area_a, U_a = V.synth_area(frames(A_, 0.0, n), pad(A), LUNG, follow=FOL)
    res["calibration_error_pct"] = [round(100 * h, 2) for h in hist]
    res["peak_opening_cm2"] = round(float(A.max()), 5); res["peak_opening_mm2"] = round(float(A.max()) * 100, 3)

    # 2. the same shape: pushed in vs through his folds
    y_flow_a = V.synth_flow(frames(A_, 0.0, n), pad(u))
    ha, hf = harm(y_area_a, f0), harm(y_flow_a, f0)
    res["a: output level, folds vs pushed (dB)"] = round(float(20 * np.log10(np.std(y_area_a[SR // 5:]) / np.std(y_flow_a[SR // 5:]))), 2)
    res["a: harmonics 1-20, folds minus pushed (rms dB)"] = round(float(np.sqrt(np.mean(((ha - ha[0]) - (hf - hf[0])) ** 2))), 2)
    res["a: per harmonic 1-20, folds minus pushed (dB)"] = [round(float(x), 1) for x in ((ha - ha[0]) - (hf - hf[0]))]
    res["a: flow through folds vs his flow, harmonics 1-12 (dB)"] = [round(float(x), 1) for x in ((harm(U_a, f0) - harm(U_a, f0)[0]) - (harm(u, f0) - harm(u, f0)[0]))[:12]]

    # 3. the N, the same opening (calibrated on the "a"): what the N does to the air through his folds
    y_area_n, U_n = V.synth_area(frames(N_, 1.0, n), pad(A), LUNG, follow=FOL)
    y_flow_n = V.synth_flow(frames(N_, 1.0, n), pad(u))
    hu, hU = harm(u, f0), harm(U_n, f0)
    res["N: his flow vs the flow his folds let through (harmonic dB, 1..8)"] = [round(float(x), 1) for x in ((hU - hU[0]) - (hu - hu[0]))[:8]]
    res["N: flow level change (dB)"] = round(float(20 * np.log10(np.std(U_n[SR // 5:]) / np.std(u[SR // 5:]))), 2)
    hn_a, hn_f = harm(y_area_n, f0), harm(y_flow_n, f0)
    res["N: output harmonics 1-12, folds minus pushed (dB)"] = [round(float(x), 1) for x in ((hn_a - hn_a[0]) - (hn_f - hn_f[0]))[:12]]
    res["N: output level, folds vs pushed (dB)"] = round(float(20 * np.log10(np.std(y_area_n[SR // 5:]) / np.std(y_flow_n[SR // 5:]))), 2)

    # 4. sealed mouth, nose shut
    y_area_d, U_d = V.synth_area(frames(D_, 0.0, n), pad(A), LUNG, follow=FOL)
    y_flow_d = V.synth_flow(frames(D_, 0.0, n), pad(u))
    w = lambda x, a, b: float(np.std(x[int(a * SR): int(b * SR)]) + 1e-12)
    res["sealed: flow through his folds, 0-20 ms / 50-100 ms / 300-500 ms (cm3/s rms)"] = [round(w(U_d, 0.0, 0.02), 3), round(w(U_d, 0.05, 0.1), 3), round(w(U_d, 0.3, 0.5), 3)]
    res["sealed: flow when open a (cm3/s rms)"] = round(w(U_a, 0.3, 0.5), 3)
    res["sealed: output level vs the open a (dB): folds / pushed"] = [round(20 * np.log10(w(y_area_d, 0.3, 0.5) / w(y_area_a, 0.3, 0.5)), 1),
                                                                    round(20 * np.log10(w(y_flow_d, 0.3, 0.5) / w(y_flow_a, 0.3, 0.5)), 1)]

    ALL["follow" if FOL else "fixed"] = res
    for k_, v_ in res.items():
        print(k_, ":", v_)
P.stock()
json.dump(ALL, open(ROOT / "out/takeapart/buzz_through_folds.json", "w"), indent=1, default=float)
