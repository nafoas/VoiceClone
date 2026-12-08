"""Measure phrase-1 renders against his clip: murmur excess (0.7-1.7 kHz re own hum), murmur-vs-vowel contrast,
vowel F1-F3 + widths, F2 after the first n's release."""
import sys, numpy as np, soundfile as sf, parselmouth as pm
SR = 48000; X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
C = 500 * 2 ** (np.arange(0, 11) / 4); SEL = (C >= 700) & (C <= 1700)
SP = {"1st n": (0.07, 0.14), "2nd n": (0.31, 0.365), "m": (0.535, 0.60), "last n": (0.745, 0.785)}
ED = ((100, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))
def prof(y, s, e):
    n = int(e*SR) - int(s*SR); seg = y[int(s*SR): int(s*SR)+n] * np.hanning(n); P = np.abs(np.fft.rfft(seg, 2**15))**2; f = np.fft.rfftfreq(2**15, 1/SR)
    hum = P[(f >= 200) & (f < 500)].sum(); return np.array([10*np.log10(P[(f >= x/2**(1/8)) & (f < x*2**(1/8))].sum()/hum) for x in C])
def lev(y, s, e):
    n = int(e*SR) - int(s*SR); seg = y[int(s*SR): int(s*SR)+n] * np.hanning(n); P = np.abs(np.fft.rfft(seg, 2**15))**2; f = np.fft.rfftfreq(2**15, 1/SR)
    return np.array([10*np.log10(P[(f >= a) & (f < b)].sum()/n + 1e-30) for a, b in ED])
def vowel(y, a=0.20, b=0.28):
    fm = pm.Sound(y[:int(0.45*SR)], SR).to_formant_burg(0.005, 5, 9000, 0.02, 50); ts = np.arange(a, b, 0.005)
    return [np.nanmedian([fm.get_value_at_time(i, t) for t in ts]) for i in (1, 2, 3)], [np.nanmedian([fm.get_bandwidth_at_time(i, t) for t in ts]) for i in (1, 2, 3)], fm
H = {k: prof(X, *v) for k, v in SP.items()}
def report(name, y):
    ex = " ".join(f"{k}:{np.mean(prof(y, *v)[SEL] - H[k][SEL]):+5.1f}" for k, v in SP.items())
    ct = " ".join(f"{x:6.1f}" for x in lev(y, 0.07, 0.14) - lev(y, 0.20, 0.28))
    F, B, fm = vowel(y); tr = " ".join(f"{fm.get_value_at_time(2, t):5.0f}" for t in np.arange(0.155, 0.215, 0.01))
    print(f"{name:14} excess {ex} | 1st n - a per band {ct} | a F {F[0]:5.0f} {F[1]:5.0f} {F[2]:5.0f} w {B[0]:4.0f} {B[1]:4.0f} {B[2]:4.0f} | F2 rel {tr}")
if __name__ == "__main__":
    report("his", X)
    for nm in sys.argv[1:]:
        y = np.load(nm) if nm.endswith(".npy") else sf.read(nm)[0]
        report(nm.split("/")[-1].rsplit(".", 1)[0], y)
