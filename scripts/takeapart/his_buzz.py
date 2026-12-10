"""What is in his recovered buzz (models/his_voice.npz, recovered from the clip by quasi-closed-phase inverse
filtering, scripts/build/his_voice.py), measured property by property, so each can be traced to where it comes from:
his folds' tissue, his breath, his brain's control of pitch and loudness, or what the recovery left in.

Per recovered sound: pitch, cycle count, jitter (cycle-to-cycle period change), shimmer (cycle-to-cycle size change),
the pulse's shape (how long the folds are open, how fast they open vs close, how abruptly they close: NAQ),
H1-H2, the tones' slope, ringing left in the closed part (a sign of mouth left in by the recovery), how much each
sound's voice disagrees with the others, and how alike consecutive cycles are.
Writes out/takeapart/his_buzz.json and analysis/physics/his_buzz.png."""
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; FS = 48000
d = np.load(ROOT / "models/his_voice.npz")


def cycles(i):
    return np.split(d[f"cyc_{i}"], np.cumsum(d[f"len_{i}"])[:-1])


def shape(c, L=400):
    return np.interp(np.linspace(0, 1, L, endpoint=False), np.linspace(0, 1, len(c), endpoint=False), c)


def pulse_params(m):
    """m: one cycle (starts and ends at rest, closing instant near the end). Open quotient, speed quotient,
    closing quotient, NAQ (Alku 2002: peak-to-peak flow / (max closing speed x period): low = abrupt, pressed;
    high = soft, breathy)."""
    m = m - m.min(); pk = m.max(); L = len(m)
    on = np.where(m > 0.1 * pk)[0]
    if len(on) < 3:
        return None
    a, b = on[0], on[-1]; ip = int(np.argmax(m))
    dmin = np.diff(m).min()
    return dict(OQ=round((b - a) / L, 2), SQ=round((ip - a) / max(1, b - ip), 2), ClQ=round((b - ip) / L, 2),
                NAQ=round(float(pk / (-dmin * L)), 3), open_from=round(a / L, 2), open_to=round(b / L, 2))


if __name__ == "__main__":
    res = {}; grid = d["grid"]; med = d["median"]
    for i in range(len(d["labs"])):
        C = cycles(i); n = len(C)
        T = np.array([len(c) for c in C], float); amp = np.array([np.ptp(c) for c in C])
        jit = float(np.mean(np.abs(np.diff(T))) / T.mean() * 100) if n > 2 else np.nan
        shim = float(np.mean(np.abs(np.diff(20 * np.log10(amp)))) if n > 2 else np.nan)
        S = np.array([shape(c) for c in C]); S = (S - S.min(1, keepdims=True)) / (np.ptp(S, 1, keepdims=True) + 1e-12)
        m = np.median(S, 0); pp = pulse_params(m) or {}
        # consecutive-cycle likeness (shape only)
        cc = [float(np.corrcoef(S[j], S[j + 1])[0, 1]) for j in range(n - 1)]
        # ringing in the closed part: what is left after a smooth fit, while the folds are shut
        if pp:
            L = len(m); cl = np.r_[np.arange(int(pp["open_to"] * L) + 4, L), np.arange(0, max(0, int(pp["open_from"] * L) - 2))]
            rip = float(np.sqrt(np.mean((m[cl] - np.mean(m[cl])) ** 2))) if len(cl) > 8 else np.nan
            # its main frequency, from the raw closed stretch of every cycle (in Hz)
            fr = []
            for c in C:
                c = c - c.min(); Lc = len(c); seg = c[int(pp["open_to"] * Lc) + 4:]
                if len(seg) > 24:
                    seg = seg - np.polyval(np.polyfit(np.arange(len(seg)), seg, 1), np.arange(len(seg)))
                    X = np.abs(np.fft.rfft(seg * np.hanning(len(seg)), 512)); f = np.fft.rfftfreq(512, 1 / FS)
                    X[f < 800] = 0; fr.append(f[int(np.argmax(X))])
            rip_f = float(np.median(fr)) if fr else np.nan
        else:
            rip, rip_f = np.nan, np.nan
        # tones of the median cycle: H1-H2 and slope over 0.5-5 kHz
        P = T.mean(); f0 = FS / P; M = np.fft.rfft(np.concatenate([shape(c, int(round(P))) for c in C[:min(n, 12)]]))
        k = np.arange(1, int(6000 // f0) + 1); N = int(round(P)) * min(n, 12)
        H = np.array([np.abs(M[int(round(kk * N / P))]) for kk in k]); H = 20 * np.log10(H / H[0] + 1e-12)
        ok = (k * f0 >= 500) & (k * f0 <= 5000)
        slope = float(np.polyfit(np.log2(k[ok] * f0), H[ok], 1)[0]) if ok.sum() > 2 else np.nan
        row = d["levels"][i]; okr = np.isfinite(row); dis = float(np.sqrt(np.mean((row[okr] - med[okr]) ** 2)))
        res[f"{i}"] = dict(lab=str(d["labs"][i]), t=round(float(d["t"][i]), 3), clean=bool(d["clean"][i]), f0=round(float(d["f0"][i]), 1),
                           cycles=n, dur_ms=round(T.sum() / FS * 1000, 1), jitter_pct=round(jit, 2), shimmer_dB=round(shim, 2),
                           **pp, H1_H2=round(float(-H[1]), 1), slope_dB_oct=round(slope, 1), closed_ripple=round(rip, 3),
                           ripple_Hz=(round(rip_f) if np.isfinite(rip_f) else None), cycle_likeness=round(float(np.median(cc)), 3) if cc else None, disagree_dB=round(dis, 1))
        print(res[f"{i}"], flush=True)

    # the clean ones together: the voice the render plays
    cl = [r for r in res.values() if r["clean"]]
    summ = {q: [min(r[q] for r in cl if r.get(q) is not None), max(r[q] for r in cl if r.get(q) is not None)]
            for q in ("f0", "jitter_pct", "shimmer_dB", "OQ", "SQ", "ClQ", "NAQ", "H1_H2", "slope_dB_oct", "closed_ripple", "cycle_likeness", "disagree_dB")}
    print("clean sounds (what the render plays):", summ)
    json.dump(dict(per_sound=res, clean_ranges=summ, median_tones_dB=dict(zip([round(g) for g in grid], [round(float(x), 1) for x in med]))),
              open(ROOT / "out/takeapart/his_buzz.json", "w"), indent=1)

    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.5))
    for i in range(len(d["labs"])):
        S = np.array([shape(c) for c in cycles(i)]); S = (S - S.min(1, keepdims=True)) / (np.ptp(S, 1, keepdims=True) + 1e-12)
        ax[0].plot(np.linspace(0, 1, 400), np.median(S, 0), lw=1.6 if d["clean"][i] else 0.7, ls="-" if d["clean"][i] else ":",
                   label=f"{d['labs'][i]} {d['t'][i]:.2f}s {'clean' if d['clean'][i] else '(nasal/unclean)'}")
        ax[1].plot(d["grid"], d["levels"][i], lw=1.4 if d["clean"][i] else 0.6, ls="-" if d["clean"][i] else ":")
    ax[1].plot(d["grid"], d["median"], "k", lw=3, label="median"); ax[1].set_xscale("log")
    ax[0].set_title("his buzz: one cycle of airflow per recovered sound"); ax[0].set_xlabel("fraction of the cycle"); ax[0].legend(fontsize=6)
    ax[1].set_title("its tones (dB vs the 1st), per sound"); ax[1].set_xlabel("Hz"); ax[1].legend(fontsize=7)
    fig.tight_layout(); fig.savefig(ROOT / "analysis/physics/his_buzz.png", dpi=110)
