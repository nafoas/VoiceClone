"""docs/L_REVIEW.md section 4: is the n's bright murmur in HIS BUZZ (recovered by inverse filtering from his vowels)
rather than in the mouth? Renders phrase 1 with the current mouth and one of three sources (SRCMODE):
his = his pools | smooth = his pools with each cycle's harmonic levels smoothed to a straight tilt (phases kept: removes
leftover vowel resonances, keeps the tilt) | rosen = a plain Rosenberg pulse. Writes OUT/p1_<mode>.npy/.wav, prints the
pools' ripple and the excess over his at 0.7-1.7 kHz (as excess.py).
Run from the repo root: OUT=out/review SRCMODE=smooth python scripts/review/buzz_swap.py"""
import os, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/trial_fixN_mouth.json")
sys.path.insert(0, "scripts/build"); sys.argv = sys.argv[:1]
import numpy as np, soundfile as sf
import anatomy_search as A
A.setup(); VC = A._W["VC"]; R = VC.R
OUT = os.environ["OUT"]; os.makedirs(OUT, exist_ok=True)
_bank = R.bank
def smooth_cycle(c, f0, fmax=12000):
    C = np.fft.rfft(c); K = min(len(C) - 1, int(fmax / f0)); k = np.arange(1, K + 1)
    L = 20 * np.log10(np.abs(C[1:K + 1]) + 1e-12); p = np.polyfit(np.log2(k), L, 1)
    C2 = C.copy(); C2[1:K + 1] = 10 ** (np.polyval(p, np.log2(k)) / 20) * np.exp(1j * np.angle(C[1:K + 1])); C2[K + 1:] *= 0
    return np.fft.irfft(C2, len(c))
def rosen(L, ptp, op=0.6, sq=2.0):
    Tp = op * sq / (1 + sq); Tn = op / (1 + sq); t = np.arange(L) / L
    g = np.where(t < Tp, 0.5 * (1 - np.cos(np.pi * t / Tp)), np.where(t < Tp + Tn, np.cos(0.5 * np.pi * (t - Tp) / Tn), 0.0))
    return g * ptp
MODE = os.environ.get("SRCMODE", "his")
def bank():
    B = _bank()
    if MODE == "his":
        return B
    for b in B:
        b["cyc"] = [smooth_cycle(c, b["f0"]) if MODE == "smooth" else rosen(len(c), np.ptp(c)) for c in b["cyc"]]
    return B
R.bank = bank
import build_catalogue
ph1 = build_catalogue.PHRASES[0]
R.PHRASES = [ph1]
y = A.render(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"]))
np.save(f"{OUT}/p1_{MODE}.npy", y); sf.write(f"{OUT}/p1_{MODE}.wav", y / np.abs(y).max() * 0.5, 48000)
# the source itself: mean harmonic levels of each pool's cycles, and the residue from a straight tilt
for b in _bank():
    Ls = []
    for c in b["cyc"]:
        C = np.fft.rfft(c); K = int(10000 / b["f0"]); Ls.append(20 * np.log10(np.abs(C[1:K + 1]) + 1e-12))
    Lm = np.median(Ls, 0); k = np.arange(1, len(Lm) + 1); res = Lm - np.polyval(np.polyfit(np.log2(k), Lm, 1), np.log2(k))
    f = k * b["f0"]
    print(f"pool {b['f0']:.0f} Hz ({len(b['cyc'])} cycles): residue from a straight tilt (dB), by frequency:")
    print("   " + " ".join(f"{fq/1000:.2f}k:{r:+.0f}" for fq, r in zip(f, res) if fq < 6000))
import soundfile as _sf
X, _ = _sf.read("reference/source/prince_reference.wav"); X = X.mean(1); SR = 48000
C = 500 * 2 ** (np.arange(0, 11) / 4); SEL = (C >= 700) & (C <= 1700)
def prof(w, s, e):
    n = int(e * SR) - int(s * SR); seg = w[int(s * SR): int(s * SR) + n] * np.hanning(n)
    P = np.abs(np.fft.rfft(seg, 2 ** 15)) ** 2; f = np.fft.rfftfreq(2 ** 15, 1 / SR); hum = P[(f >= 200) & (f < 500)].sum()
    return np.array([10 * np.log10(P[(f >= x / 2 ** (1 / 8)) & (f < x * 2 ** (1 / 8))].sum() / hum) for x in C])
for k, (a, b) in {"1st n": (0.07, 0.14), "2nd n": (0.31, 0.365), "m": (0.535, 0.60), "last n": (0.745, 0.785)}.items():
    print(f"{MODE}: {k} excess over his at 0.7-1.7 kHz {np.mean(prof(y, a, b)[SEL] - prof(X, a, b)[SEL]):+.1f} dB")
