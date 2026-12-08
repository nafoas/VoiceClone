"""His phrase-1 vowels vs renders: F1-F3 and their widths (Praat Burg, ceiling 9 kHz, 20 ms window), median over each
vowel's middle. Usage: python scripts/footing/vowels.py render.npy ..."""
import sys, numpy as np, soundfile as sf, parselmouth as pm
SR = 48000; X, _ = sf.read("reference/source/prince_reference.wav"); X = X.mean(1)
V = {"ã": (0.20, 0.28), "ɐ˞": (0.40, 0.45), "ɹ": (0.485, 0.51), "ũ": (0.645, 0.70), "iː": (0.83, 0.95)}
def fmts(y):
    fm = pm.Sound(y[: int(1.0 * SR)], SR).to_formant_burg(0.005, 5, 9000, 0.02, 50); out = {}
    for k, (a, b) in V.items():
        ts = np.arange(a, b, 0.005)
        out[k] = [np.nanmedian([fm.get_value_at_time(i, t) for t in ts]) for i in (1, 2, 3)] + \
                 [np.nanmedian([fm.get_bandwidth_at_time(i, t) for t in ts]) for i in (1, 2, 3)]
    return out
def show(name, y, ref=None):
    o = fmts(y)
    cells = []
    for k in V:
        f = o[k]; cells.append(f"{k}:{f[0]:5.0f}{f[1]:6.0f}{f[2]:6.0f} w{f[3]:4.0f}{f[4]:4.0f}{f[5]:4.0f}")
    err = "" if ref is None else f" | mean |F1-3 err| {np.mean([abs(12*np.log2(o[k][i]/ref[k][i])) for k in V for i in range(3)]):.2f} st"
    print(f"{name:14} " + "  ".join(cells) + err); return o
if __name__ == "__main__":
    H = show("his", X)
    for p in sys.argv[1:]:
        show(p.split("/")[-1].rsplit(".", 1)[0], np.load(p), H)
