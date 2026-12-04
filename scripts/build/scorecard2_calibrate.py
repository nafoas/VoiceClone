"""Scorecard 2's calibration, done once on the baseline of 2026-12-04 -> models/scorecard2.json.

- scales: each term's mean over his voiced sounds for checkpoint 8's render is 1 (as the old score's terms)
- measuring noise: each sound's score spread over 2 renders of the baseline (0: renders are deterministic)
- the recogniser's allowance per sound: the most its verdict moved under changes no one hears: content above 12.5 kHz
  only (it listens at 16 kHz), and the phase alone changed (first-order all-pass filters: the same spectrum, the
  waveform shifted in time per frequency, as any filter in the chain does; the engine's own 12 kHz output filter did
  this and moved it up to 0.84; so also VocalTractLab's own output filter, 8-pole Chebyshev at 12 and 16 kHz); or
  across the renders (2 x spread); at least 0.1
- start: the baseline's scores (mean of the renders), where the next search starts

    python scripts/build/scorecard2_calibrate.py
"""
import json
import os
import sys

os.environ["SCORECARD"] = "2"
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402
from scipy.signal import butter, sosfilt  # noqa: E402

import anatomy_search as A  # noqa: E402

if __name__ == "__main__":
    if A.CARD2.exists():
        A.CARD2.unlink()   # calibrate from scratch
    A.setup(); W = A._W; sr = W["sr"]; E, D = W["EAR"], W["D"]
    y8 = np.load(A.ROOT / "out/vtlmouth/ck8_voiced.npy"); raw = {q: [] for q in ("fmt", "clar", "top")}
    for k in range(len(W["segs"])):
        for q, v in E.distance(E.measure(y8, k), k).items():
            raw[q].append(v)
    lam = dict(W["lam"]); lam.update({q: float(np.mean(v)) for q, v in raw.items()}); W["lam"] = lam
    u = A.encode(W["z0"], W["ph0"], W["size0"]); ys, runs = [], []
    for i in range(2):
        y = A.render(u); ys.append(y); runs.append(A.score_audio(y)); print(f"render {i + 1}: total {sum(runs[-1].values()):.2f}", flush=True)
    names = list(runs[0])
    noise = {k: float(np.std([r[k] for r in runs])) for k in names}
    pstd = {k: float(np.std([r.pron[k] for r in runs])) for k in names}
    sos = butter(8, 12500, "highpass", fs=sr, output="sos"); rng = np.random.default_rng(5)
    base, P0 = ys[0], runs[0].pron; rms = np.sqrt(np.mean(base ** 2)); dmax = {k: 0.0 for k in names}
    from scipy.signal import lfilter
    pert = []
    for lev in (0.003, 0.01, 0.03):
        for rep in range(2):
            n = sosfilt(sos, rng.standard_normal(len(base))); n *= lev * rms / np.sqrt(np.mean(n ** 2)); pert.append(base + n)
    for a in (-0.6, -0.3, 0.3, 0.6):
        pert.append(lfilter([a, 1.0], [1.0, a], base))   # all-pass: |H| = 1 at every frequency
    from scipy.signal import cheby1
    for fc in (12000, 16000):   # the engine's output filter (0.5 % ripple): below fc only the phase changes
        pert.append(sosfilt(cheby1(8, 20 * np.log10(1.005), fc, fs=sr, output="sos"), base))
    for yp in pert:
        P = D.probs(yp)
        for k, (l, s, e) in zip(names, W["segs"]):
            dmax[k] = max(dmax[k], abs(D.js(P, s, e) / lam["pron"] - P0[k]))
    allow = {k: float(max(dmax[k], 2 * pstd[k], 0.1)) for k in names}
    start = dict(total={k: float(np.mean([r[k] for r in runs])) for k in names},
                 pron={k: float(np.mean([r.pron[k] for r in runs])) for k in names},
                 terms={k: {q: float(np.mean([r.terms[k][q] for r in runs])) for q in runs[0].terms[k]} for k in names})
    card = dict(_about="Scorecard 2 (Da Boss 2026-12-04: a score that hears what he hears). Per voiced sound: loudness + his "
                       "resonances (non-nasal) + his tone clarity + his top octave, each / checkpoint 8's mean; the recogniser "
                       "a check (allow). Calibrated once on models/baseline_2026-12-04 by scripts/build/scorecard2_calibrate.py.",
                lam=lam, noise=noise, allow=allow, start=start, recogniser_hf_max=dmax, recogniser_spread=pstd)
    json.dump(card, open(A.CARD2, "w"), indent=1, ensure_ascii=False)
    print(f"\nscales: " + ", ".join(f"{k} {v:.3f}" for k, v in lam.items()))
    print(f"{'':10}{'total':>7}{'loud':>6}{'fmt':>6}{'clar':>6}{'top':>6}{'noise':>7}   {'heard':>6}{'allow':>7} (inaudible max, spread)")
    for k in names:
        t = start["terms"][k]
        print(f"{k:10}{start['total'][k]:7.2f}" + "".join(f"{t[q]:6.2f}" if q in t else f"{'-':>6}" for q in ("loud", "fmt", "clar", "top"))
              + f"{noise[k]:7.3f}   {start['pron'][k]:6.2f}{allow[k]:7.2f} ({dmax[k]:.2f}, {pstd[k]:.2f})")
    print(f"TOTAL {sum(start['total'].values()):.2f}")
