"""Tonally rich? His clip vs renders, voiced sounds only: (1) dB per 1/3 octave re each one's total; (2) tone clarity:
how far his tones (harmonics) stand above the dips between them, per region (the breath between his tones);
(3) the sound after each phrase ends. Used to set his breath noise (Hummy Bnuy, 2026-12-04).

    python scripts/build/tone_clarity.py render1.wav [render2.wav ...]"""
import sys
import numpy as np, soundfile as sf, parselmouth as pm
sys.path.insert(0, "scripts")
from build_catalogue import PHRASES
sr = 48000
X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
ys = [("his", X)] + [(f.split("/")[-1].rsplit(".", 1)[0][-8:], np.load(f) if f.endswith(".npy") else sf.read(f)[0]) for f in sys.argv[1:]]
VOICED = {"n", "ã", "ɐ˞", "ɹ", "m", "ũ", "i", "iː"}
segs = [(l, s, e) for ph in PHRASES for l, s, e, _ in ph if l in VOICED and e - s >= 0.05]
E = 100 * 2 ** (np.arange(0, 22) / 3); E = E[E <= 16500]
print("(1) dB re each one's own 100 Hz-16 kHz total, all voiced sounds, 1/3 octaves; model minus his")
print(f"{'':8}" + "".join(f"{int(np.sqrt(a * b)):>6}" for a, b in zip(E[:-1], E[1:])))
B = {}
for nm, y in ys:
    P = 0
    for l, s, e in segs:
        w = y[int((s + 0.15 * (e - s)) * sr): int((e - 0.15 * (e - s)) * sr)]
        Pw = np.abs(np.fft.rfft(w * np.hanning(len(w)), 16384)) ** 2; P = P + Pw * len(w)
    f = np.fft.rfftfreq(16384, 1 / sr); tot = P[(f >= 100) & (f < 16500)].sum()
    B[nm] = np.array([10 * np.log10(P[(f >= a) & (f < b)].sum() / tot + 1e-20) for a, b in zip(E[:-1], E[1:])])
print(f"{'his':8}" + "".join(f"{v:6.0f}" for v in B["his"]))
for nm in list(B)[1:]:
    print(f"{nm:8}" + "".join(f"{v:+6.0f}" for v in B[nm] - B["his"]))
# (2) tone clarity: at each harmonic k*f0 (his pitch track), peak power vs the power halfway between harmonics
P0 = pm.Sound(X, sr).to_pitch_ac(time_step=0.01, pitch_floor=150, pitch_ceiling=800)
G = [(0, 1000), (1000, 2000), (2000, 4000), (4000, 6000), (6000, 9000), (9000, 13000)]
print("\n(2) tone clarity (dB: harmonics above the dips between them), mean over voiced frames, per region")
print(f"{'':8}" + "".join(f"{a // 1000}-{b // 1000} kHz".rjust(11) for a, b in G))
N = 4096
for nm, y in ys:
    acc = []
    for l, s, e in segs:
        for t in np.arange(s + 0.15 * (e - s), e - 0.15 * (e - s) - N / sr, 0.01):
            f0 = P0.get_value_at_time(t + N / sr / 2)
            if not f0 or np.isnan(f0): continue
            w = y[int(t * sr): int(t * sr) + N]; S_ = np.abs(np.fft.rfft(w * np.hanning(N), 8 * N)) ** 2; ff = np.fft.rfftfreq(8 * N, 1 / sr)
            row = []
            for a, b in G:
                ks = np.arange(max(1, int(np.ceil(a / f0))), int(b / f0))
                if len(ks) == 0: row.append(np.nan); continue
                pk = [S_[(ff > (k - 0.15) * f0) & (ff < (k + 0.15) * f0)].max() for k in ks]
                vl = [S_[(ff > (k + 0.35) * f0) & (ff < (k + 0.65) * f0)].mean() for k in ks]
                row.append(10 * np.log10(np.mean(pk) / np.mean(vl)))
            acc.append(row)
    print(f"{nm:8}" + "".join(f"{v:11.1f}" for v in np.nanmean(np.array(acc), 0)))
# (3) the room: level in 30 ms steps after each phrase's last voiced sound ends, re the last 50 ms of voice
print("\n(3) after each phrase ends (dB re its last 50 ms of voice): 0-30, 30-60, 60-90, 90-150, 150-250 ms")
for nm, y in ys:
    rows = []
    for ph in PHRASES:
        e = max(q[2] for q in ph if q[0] in VOICED); ref = np.mean(y[int((e - 0.05) * sr): int(e * sr)] ** 2)
        rows.append([10 * np.log10(np.mean(y[int((e + a) * sr): int((e + b) * sr)] ** 2) / ref + 1e-20)
                     for a, b in ((0, .03), (.03, .06), (.06, .09), (.09, .15), (.15, .25))])
    print(f"{nm:8}" + "".join(f"{v:8.0f}" for v in np.mean(rows, 0)) + "   " + " | ".join(f"phrase ends at {max(q[2] for q in ph if q[0] in VOICED):.2f} s, next sound {min([q[1] for q in PHRASES[i + 1]] or [9]) if i + 1 < len(PHRASES) else 9:.2f}" for i, ph in enumerate(PHRASES)))
