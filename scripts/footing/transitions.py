"""Formant transitions: F1-F3 tracks (Praat Burg, ceiling 9 kHz, 20 ms window, every 5 ms) around each nasal's closure and
release, his vs renders, and the rms difference per stretch (advisory, rule 6; the tracker can lose his weak "ũ" F2). Run from the repo root: python scripts/footing/transitions.py out/footing/a.npy [b.npy ...]"""
import sys, numpy as np, soundfile as sf, parselmouth as pm
SR = 48000
X = sf.read("reference/source/prince_reference.wav")[0].mean(1)
ys = {"his": X}; ys.update({f.split("/")[-1][:-4]: np.load(f) for f in sys.argv[1:]})
F = {k: pm.Sound(y[: SR], SR).to_formant_burg(0.005, 5, 9000, 0.02, 50) for k, y in ys.items()}
SPANS = [("n1 release -> ã", 0.150, 0.215), ("ã -> n2 closure", 0.255, 0.300), ("n2 release -> ar", 0.375, 0.430),
         ("m release -> ũ", 0.600, 0.660), ("ũ -> n3 closure", 0.690, 0.735), ("n3 release -> ee", 0.805, 0.870)]
for name, a, b in SPANS:
    print(f"== {name} ({a:.3f}-{b:.3f} s): F1 / F2 / F3 Hz")
    tt = np.arange(a, b + 1e-9, 0.005); trk = {}
    for k, fm in F.items():
        trk[k] = np.array([[fm.get_value_at_time(i, q) for i in (1, 2, 3)] for q in tt])
    for j, q in enumerate(tt):
        print(f"  {q:.3f} " + " | ".join(f"{k[:5]:5} {trk[k][j,0]:5.0f} {trk[k][j,1]:5.0f} {trk[k][j,2]:5.0f}" for k in trk))
    for k in list(trk)[1:]:
        d = trk[k] - trk["his"]; ok = np.isfinite(d)
        print(f"  {k}: rms F1 {np.sqrt(np.nanmean(d[:,0]**2)):4.0f}, F2 {np.sqrt(np.nanmean(d[:,1]**2)):4.0f}, F3 {np.sqrt(np.nanmean(d[:,2]**2)):4.0f} Hz")
