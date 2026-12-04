"""The Consonant Hardness Scale version 2 in the score, calibrated once -> models/hardness2.json (Da Boss's OK,
2026-12-04: the recogniser becomes half of the scale for n, m, r).

- scale: each consonant's ear value (hardness.Hardness.ear: the recogniser's distance from his + W_EAR x dB brighter
  than his in the band an "l" carries) / checkpoint 8's mean over the consonants, as every other term in scorecard 2
- the "no more L" guard: no consonant brighter (in that band) than the baseline by more than its tolerance: the most
  its brightness reading moved under changes no one hears (the same changes scorecard 2's recogniser allowances were
  measured with: content above 12.5 kHz only, phase only), at least 0.3 dB. (How it is heard is guarded already, by
  the recogniser's allowances.)
- the ear check: the scale must agree with every verdict in reference/archive/ear_verdicts.json

    python scripts/build/hardness_calibrate.py
"""
import json
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402
from scipy.signal import butter, cheby1, lfilter, sosfilt  # noqa: E402

import anatomy_search as A  # noqa: E402

sys.path.insert(0, str(A.ROOT / "scripts/listen"))
from hardness import W_EAR, Hardness, labelled  # noqa: E402

if __name__ == "__main__":
    chk = subprocess.run([sys.executable, str(A.ROOT / "scripts/listen/hardness_ear_check.py")], capture_output=True, text=True)
    print(chk.stdout)
    if chk.returncode != 0:
        sys.exit("the scale disagrees with Da Boss's ear: fix the scale first")
    A.setup(); W = A._W; sr = W["sr"]; D = W["D"]
    H = Hardness(W["X"], sr, labelled()); names = [f"{H.lab[k][0]}@{H.lab[k][1]:.2f}" for k in H.cons]
    js = lambda y: (lambda P: {n: D.js(P, H.lab[k][1], H.lab[k][2]) for n, k in zip(names, H.cons)})(D.probs(y))
    y8 = np.load(A.ROOT / "out/vtlmouth/ck8_voiced.npy"); e8 = H.ear(js(y8), H.bright(y8)); lam = float(np.mean(list(e8.values())))
    b = json.load(open(A.ROOT / "models/baseline_2026-12-04/revamp_mouth.json")); z = np.array(b["z"], float); A._W["z0"] = z
    base = A.render(A.encode(z, dict(b["phys"]), float(b.get("size", W["size0"]))))
    b0 = H.bright(base); rms = np.sqrt(np.mean(base ** 2)); rng = np.random.default_rng(5)
    sos = butter(8, 12500, "highpass", fs=sr, output="sos"); pert = []
    for lev in (0.003, 0.01, 0.03):
        for rep in range(2):
            n = sosfilt(sos, rng.standard_normal(len(base))); n *= lev * rms / np.sqrt(np.mean(n ** 2)); pert.append(base + n)
    for a in (-0.6, -0.3, 0.3, 0.6):
        pert.append(lfilter([a, 1.0], [1.0, a], base))
    for fc in (12000, 16000):
        pert.append(sosfilt(cheby1(8, 20 * np.log10(1.005), fc, fs=sr, output="sos"), base))
    dmax = {n: max(abs(H.bright(yp)[n] - b0[n]) for yp in pert) for n in names}
    tol = {n: float(max(0.3, dmax[n])) for n in names}
    e0 = H.ear(js(base), b0)
    card = dict(_about="Consonant Hardness Scale v2 in the score (scripts/build/hardness_calibrate.py, once): term = ear / lam "
                       "(checkpoint 8's mean); guard: no consonant brighter than the baseline by more than bright_tol (dB).",
                W_EAR=W_EAR, lam=lam, bright_tol=tol, bright_inaudible_max=dmax, baseline=dict(ear=e0, bright=b0), ck8=e8)
    json.dump(card, open(A.ROOT / "models/hardness2.json", "w"), indent=1, ensure_ascii=False)
    print(f"lam (checkpoint 8's mean) {lam:.3f}; baseline " + "  ".join(f"{n} {e0[n] / lam:.2f} (bright {b0[n]:.1f}, tol {tol[n]:.2f} dB)" for n in names))
