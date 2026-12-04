"""Prince's Priority #1, Hummy Bnuy: the hum test (ROADMAP "THE PLAN NOW", H1; reused for every fix).

A held "mmm" and "nnn" from his mouth: his own buzz (his recovered vocal-cord cycles, in his own order, around his
"m"'s and his "n"s' own median pitch in the clip, moving as his pitch moves through phrase 1; HUM_MELODY=0: steady), his breath rising at the start and falling at the end,
the mouth held in its "m" / "n" shape, through the engine (vtl_mouth.py) exactly as in the phrase. Nothing is done
to the sound afterwards except one playback gain per piece (equal loudness, so the comparison is of quality).

Measured for each (and for his clip's "n"s and "m"): the share of its loudness (as the ear hears it) in the hum
itself (< 500 Hz), 0.5-1.5 kHz, 1.5-4 kHz and the bright part (> 4 kHz); the centre of its loudness; H1-H2.

    START_FROM=<mouth json> python scripts/build/hum_test.py OUT.wav [label]
    (diagnostic switches for H2 are environment settings of vtl_mouth.py / this script)
"""
import json
import os
import sys

OUT = sys.argv[1]; LABEL = sys.argv[2] if len(sys.argv) > 2 else ""
os.environ["VTL_MOUTH"] = "1"; os.environ["LAYER"] = "0"
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/baseline_2026-12-02/revamp_mouth.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402
import soundfile as sf  # noqa: E402

import anatomy_search as A  # noqa: E402

HOLD_S = float(os.environ.get("HOLD_S", 1.0))
GROUPS = [(0, 500), (500, 1500), (1500, 4000), (4000, 12000)]


HUM_BREATH = os.environ.get("HUM_BREATH", "1") == "1"   # the breath noise the phrase render adds (hum2-4 had none)
MELODY = os.environ.get("HUM_MELODY", "1") == "1"   # Da Boss (hum2): a steady pitch sounds "consistent, homogenous,
#   basic"; he never holds one pitch (inside his 90 ms "m" alone it moves -31..+90 cents). The held hum follows his own
#   pitch movement from phrase 1 (his "nannarmunis", hummed through), centred on the sound's own pitch. 0 = steady.


def his_melody(n, sr):
    """His phrase-1 pitch movement (cents re its median) over n samples (his own contour, from his clip)."""
    VC = A._W["VC"]; TT, FF0 = VC.TT, VC.FF0
    k = (TT >= 0.05) & (TT <= 0.99) & (FF0 > 0); t, c = TT[k], 1200 * np.log2(FF0[k] / np.median(FF0[k]))
    return np.interp(t[0] + np.arange(n) / sr, t, c)


def held(lab, f0, dur=HOLD_S):
    """His buzz through the mouth held at `lab`'s shape (as render_his builds a voiced run), at his own pitch
    movement around f0 (MELODY) or at a steady f0."""
    VC = A._W["VC"]; R = VC.R; M = R.M; Z = R.Z; sr = VC.SR
    import vtl_mouth as VM
    BK = R.bank(); src = min(BK, key=lambda b: abs(np.log(b["f0"] / f0)))
    n = int((dur + 0.1) * sr); tn = np.arange(n) / sr
    f0t = f0 * 2 ** (his_melody(n, sr) / 1200) if MELODY else np.full(n, f0)
    ph = np.cumsum(f0t / sr); k = np.floor(ph).astype(int)
    cut = np.r_[0, np.flatnonzero(np.diff(k)) + 1, n]
    buf = np.zeros(n + 4096); mins = []
    rc = lambda u: 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))
    for c0, c1 in zip(cut[:-1], cut[1:]):
        t = tn[c0]
        cyc = src["cyc"][src["order"][src["k"] % len(src["order"])]]; src["k"] += 1
        g = min(rc((t - 0.03) / 0.04), 1 - rc((t - (dur + 0.03 - 0.06)) / 0.06))   # his breath in and out
        if g <= 0:
            continue
        u = ph[c0: c1] - k[c0]
        pulse = np.interp(u, np.linspace(0, 1, len(cyc), endpoint=False), cyc) * g
        if HUM_BREATH and R.BREATH > 0:   # his breath through the folds, as the phrase render adds it (hum2-4: none)
            from scipy.signal import lfilter
            fl = pulse - pulse.min(); nz_ = lfilter(*R._BFILT, R._BRNG.standard_normal(len(pulse))); nz_ /= nz_.std() + 1e-12
            pulse = pulse + R.BREATH * nz_ * fl
        buf[c0: c1] += pulse; mins.append((c0 + 0.5 * len(pulse), float(pulse.min())))
    pose = M.pose_inst(Z, lab, None) if hasattr(M, "pose_inst") else M.pose_full(Z, lab)
    hop = 240; poses = np.tile(np.asarray(pose, float), (n // hop + 2, 1))
    return VM.through_engine(buf[:n], mins, poses, hop, Z, sr)


def numbers(w, sr):
    import voice_quality as Q
    LD = A._W["LD"]; from loudness import EDGES
    fc = np.sqrt(EDGES[:-1] * EDGES[1:]); p = LD.pattern(w); t = p.sum() + 1e-30
    sh = [100 * p[(fc >= lo) & (fc < hi)].sum() / t for lo, hi in GROUPS]
    return dict(hum=sh[0], mid=sh[1], upper=sh[2], bright=sh[3], centre=float(np.exp(np.sum(p * np.log(fc)) / t)),
                h1h2=Q.measure(w, sr)["h1h2"])


if __name__ == "__main__":
    A.setup(); u = A.encode(A._W["z0"], A._W["ph0"], A._W["size0"]); A.render(u)   # his mouth's settings (PHYS, size)
    if os.environ.get("HUM_PHYS"):   # a candidate change to his mouth (H4 trials), e.g. '{"nose_loss": 2.45}'
        A._W["VM"].PHYS.update(json.loads(os.environ["HUM_PHYS"]))
    X, sr = A._W["X"], A._W["sr"]; VC = A._W["VC"]; TT, FF0 = VC.TT, VC.FF0
    from build_catalogue import PHRASES
    his = [(l, s, e) for ph in PHRASES for l, s, e, _ in ph if l in ("n", "m")]
    f0 = {}
    for l, s, e in his:
        k = (TT >= s) & (TT <= e) & (FF0 > 0); f0.setdefault(l, []).extend(FF0[k].tolist())
    f0 = {l: float(np.median(v)) for l, v in f0.items()}
    res, pieces, gap = {}, [], np.zeros(int(0.4 * sr))
    rms = lambda w: np.sqrt(np.mean(w ** 2)) + 1e-12
    lev = {}   # his loudness in each sound (the held hum is measured at his level, as every render is scored)
    for l, s, e in his:
        a, b = s + 0.15 * (e - s), e - 0.15 * (e - s); res[f"his {l}@{s:.2f}"] = numbers(X[int(a * sr): int(b * sr)], sr)
        lev.setdefault(l, []).append(rms(X[int(a * sr): int(b * sr)]))
        w = X[int((s - 0.01) * sr): int((e + 0.01) * sr)]; pieces += [0.1 * w / rms(w), gap]
    pieces += [gap]
    for l in ("m", "n"):
        y = held(l, f0[l]); mid = y[int(0.25 * sr): int((HOLD_S - 0.1) * sr)]
        res[f"model held {l}{l}{l} ({f0[l]:.0f} Hz)"] = numbers(mid * float(np.mean(lev[l])) / rms(mid), sr)
        pieces += [0.1 * y / rms(mid), gap]
    sf.write(OUT, np.concatenate(pieces) * 0.5 / max(1e-9, max(np.abs(q).max() for q in pieces)), sr)
    print(f"{LABEL}  (wrote {OUT})")
    print(f"{'':34} hum<500  0.5-1.5k  1.5-4k  bright>4k  centre   H1-H2")
    for k, v in res.items():
        print(f"  {k:32} {v['hum']:5.0f}%   {v['mid']:5.0f}%   {v['upper']:5.0f}%   {v['bright']:5.1f}%   {v['centre']:5.0f} Hz  {v['h1h2']:5.1f} dB")
    json.dump(res, open(os.path.splitext(OUT)[0] + "_numbers.json", "w"), indent=1, ensure_ascii=False)
