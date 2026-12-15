"""One mouth Step 3f: his head. The mouth as a small source on a rigid sphere his head's size (textbook: Morse &
Ingard), against the stopped model's piston in an infinite wall. Far field, at several angles from straight ahead
(where the microphone was is not known). Judged in his error bars, after the overall level is aligned (100-2000 Hz).

Sphere over baffle, far field (point source at the pole, e^{-i w t}):
  |p_sphere / p_baffle| = | sum_n (2n+1) (-i)^(n+1) P_n(cos th) / h_n'(ka) | / (2 (ka)^2)
(-> 1/2, i.e. -6 dB, at low frequency: the sound spreads into the whole space instead of half of it).

    python scripts/onemouth/step3f_head.py -> analysis/onemouth/step3f_head.json, step3f_head.png
"""
import json
import sys
from pathlib import Path

import numpy as np
from scipy.special import eval_legendre, spherical_jn, spherical_yn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step2_engine_grain as S2  # noqa: E402

C = 35000.0
OUT = ROOT / "analysis/onemouth"


def sphere_over_baffle(f, a, th_deg, nmax=60):
    x = 2 * np.pi * f * a / C
    ct = np.cos(np.radians(th_deg))
    s = np.zeros_like(x, dtype=complex)
    for n in range(nmax):
        hp = spherical_jn(n, x, derivative=True) + 1j * spherical_yn(n, x, derivative=True)
        s += (2 * n + 1) * (-1j) ** (n + 1) * eval_legendre(n, ct) / hp
    return np.abs(s) / (2 * x ** 2)


def main():
    f = S2.FGRID
    ebm, ebv = S2.errbar_curve(); eb = np.interp(f, ebm, ebv)
    band = (f >= 100) & (f <= 8000); low = (f >= 100) & (f <= 2000)
    out = dict(note="head as a rigid sphere; mouth a point source at its front; far field", cases={})
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5))
    cols = {0: "#1f2a37", 30: "#3c7fb1", 60: "#8fb6d6", 90: "#c9dceb"}
    for a in (1.5, 2.25, 3.0):
        for th in (0, 30, 60, 90):
            g = 20 * np.log10(sphere_over_baffle(f, a, th))
            x = g - np.median(g[low])
            bars = np.abs(x[band]) / eb[band]
            out["cases"][f"radius{a}_angle{th}"] = dict(max_dB=round(float(np.abs(x[band]).max()), 2),
                                                       share_beyond_1=round(float(np.mean(bars > 1)), 3),
                                                       worst_bars=round(float(bars.max()), 2),
                                                       dB_at_kHz={str(k): round(float(np.interp(k * 1000, f, x)), 2) for k in (0.5, 1, 2, 4, 6, 8)})
            if a == 2.25:
                ax.plot(f / 1000, x, color=cols[th], lw=1.6, label=f"{th}° off ahead")
        # spread over angles for this radius: what an unknown microphone angle alone does
    ax.fill_between(ebm / 1000, -ebv, ebv, color="#e9c46a", alpha=0.35, lw=0, label="his error bar (±1)")
    ax.axhline(0, color="0.6", lw=0.8)
    ax.set_xlim(0.1, 8); ax.set_xlabel("frequency (kHz)"); ax.set_ylabel("head (sphere, r 2.25 cm) vs infinite wall (dB)")
    ax.set_title("His head: the sound leaving him, sphere against the stopped model's infinite wall", fontsize=10)
    ax.legend(fontsize=8); ax.grid(alpha=0.25)
    fig.tight_layout(); fig.savefig(OUT / "step3f_head.png", dpi=130)
    (OUT / "step3f_head.json").write_text(json.dumps(out, indent=1))
    for k, v in out["cases"].items():
        print(k, v)


if __name__ == "__main__":
    main()
