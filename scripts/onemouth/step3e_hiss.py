"""One mouth Step 3e: the hiss. How much does the engine's noise rule (human values) differ from the same rule
rescaled to his size, judged in the clip's own hiss bands (Step 1: ɕ, p and the t's, 7 bands 0-16 kHz, each read to
+-0.8-1.8 dB)?

The engine's rule (VocalTractLab TdsModel::calcNoiseSources, read from our engine source):
- the source sits at the obstacle (the teeth for ɕ, t; the lips for p) as a dipole;
- its strength goes as v^3 sqrt(A) (Stevens);
- its spectrum is white noise through a 2nd-order low-pass (Q = 1/sqrt 2) with a FIXED corner: 5 kHz for
  fricatives at the teeth, 1.5 kHz for t-bursts, 0.5 kHz for p-bursts, 8 kHz for f;
- its gain is cut below 0.15 cm2 and above 0.5 cm2 of constriction area (fixed, human-sized areas).

Rescaled (the scaling laws): turbulence noise's spectrum scales with the Strouhal number, f ~ v / d. At the same
driving pressure the airspeed v is the same, while every width d is his size s times a human's, so every corner moves
up by 1/s; the area thresholds move by s^2.

The source shape is the only thing that differs between the two rungs (the tube and the place are the same), so the
difference in each band is the difference of the two sources there (each band's level relative to the loudest band,
as the clip's overall level is unknown).

    python scripts/onemouth/step3e_hiss.py -> analysis/onemouth/step3e_hiss.json
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/onemouth"
CORNERS = {"ɕ": 5000.0, "t": 1500.0, "p": 500.0}


def band_levels(fc, bands, tilt=None):
    out = []
    for lo, hi in bands:
        f = np.linspace(max(lo, 20.0), hi, 400)
        h2 = 1.0 / (1.0 + (f / fc) ** 4)
        out.append(10 * np.log10(np.mean(h2)))
    return np.array(out)


def main():
    clip = json.loads((OUT / "step1_clip.json").read_text())
    segs = {}
    for s in clip["segments"]:
        if s["label"] in CORNERS and s["label"] not in segs:
            segs[s["label"]] = s
    res = {}
    for lab, s in segs.items():
        nb = s["noise_bands"]
        bands = [(b["lo"], b["hi"]) for b in nb]
        eb = np.array([b["errbar_db"] for b in nb])
        lev = np.array([b["level_db"] for b in nb])
        top = int(np.argmax(lev))
        h = band_levels(CORNERS[lab], bands)
        res[lab] = dict(bands_Hz=bands, clip_errbar_dB=[round(float(x), 2) for x in eb], sizes={})
        for size in (0.5, 0.65, 0.8):
            r = band_levels(CORNERS[lab] / size, bands)
            d = (r - r[top]) - (h - h[top])                     # shape difference, re the loudest band
            b = np.abs(d) / eb
            res[lab]["sizes"][str(size)] = dict(corner_Hz=round(CORNERS[lab] / size), diff_dB=[round(float(x), 2) for x in d],
                                                worst_bars=round(float(b.max()), 2), bands_beyond_1=int(np.sum(b > 1)))
            print(lab, size, res[lab]["sizes"][str(size)], flush=True)
    # the area thresholds: the gain cut below 0.15 cm2 (gain x A / 0.15). A constriction his size s times a human one
    # (area s^2) that a human makes below 0.15 cm2 loses 20 log10(s^2) dB of hiss against the rescaled rule.
    res["threshold_level_loss_dB"] = {str(s): round(float(-20 * np.log10(s ** 2)), 1) for s in (0.5, 0.65, 0.8)}
    print(res["threshold_level_loss_dB"])
    (OUT / "step3e_hiss.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
