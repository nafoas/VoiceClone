"""How fast VTL opens an N or M seal, and what that does to the sound (stock JD3 man, VTL's own glottis and planner).
VTL's planner (GesturalScore::calcTractParamTargets) gives the whole tract the consonant's time constant while the
consonant is on, and the vowel's once it ends: so the CLOSING speed is the consonant gesture's tau and the RELEASE speed is
the following vowel gesture's tau (both limited to 5-40 ms). Each is changed alone; everything else is VTL's own a-N-a /
a-M-a score. Measures the seal area after release and the sound: how fast the 1-2 kHz band (the vowel's F2
region, buried during the nasal) climbs back, and whether a burst appears. Writes out/takeapart/vtl_release.json."""
import json, re
from pathlib import Path
import numpy as np
import vocaltractlab_cython as v
ROOT = Path(__file__).resolve().parents[2]; D = ROOT / "out/takeapart"; SR = 44100; DT = 110 / SR
TIER = {"ana": ("tongue-tip-gestures", 1), "ama": ("lip-gestures", 3)}


def states(fn):
    rows = []
    for l in open(fn).read().split("\n"):
        try:
            rows.append([float(x) for x in l.split()])
        except ValueError:
            pass
    return np.array([r for r in rows if len(r) == 19])


def edit(w, tau, which):
    s = open(D / f"{w}.ges").read(); tier, _ = TIER[w]
    if which == "close":
        i = s.index(f'type="{tier}"'); j = s.index("</gesture_sequence>", i); block = s[i:j]
        nb = re.sub(r'(value="(?:tt-alveolar-closure|ll-labial-closure)"[^/]*time_constant_s=")[0-9.]+', lambda m: m.group(1) + f"{tau:.6f}", block)
    else:  # release: the second vowel gesture (the vowel the consonant releases into)
        i = s.index('type="vowel-gestures"'); j = s.index("</gesture_sequence>", i); block = s[i:j]
        parts = block.split("<gesture "); g2 = parts[2]
        parts[2] = re.sub(r'time_constant_s="[0-9.]+"', f'time_constant_s="{tau:.6f}"', g2); nb = "<gesture ".join(parts)
    fn = D / f"{w}_{which}{int(tau*1000)}.ges"; open(fn, "w").write(s[:i] + nb + s[j:]); return fn


def band_env(y, lo, hi, hop=110, win=1024):
    n = (len(y) - win) // hop; out = np.zeros(n); f = np.fft.rfftfreq(win, 1 / SR); m = (f >= lo) & (f < hi); w = np.hanning(win)
    for k in range(n):
        X = np.abs(np.fft.rfft(y[k * hop:k * hop + win] * w)) ** 2; out[k] = 10 * np.log10(X[m].sum() + 1e-12)
    return out, (np.arange(n) * hop + win / 2) / SR


res = {}
for w, (tier, art) in TIER.items():
    for which, tau in (("close", 0.006), ("close", 0.024), ("close", 0.040), ("release", 0.006), ("release", 0.012), ("release", 0.024), ("release", 0.040)):
        g = edit(w, tau, which); mot = str(g).replace(".ges", ".mot"); v.gesture_file_to_motor_file(str(g), mot)
        y = np.asarray(v.gesture_file_to_audio(str(g)), float); y /= (np.abs(y).max() + 1e-9)
        S = states(mot); seal = []
        for st in S:
            ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(st))
            a = np.array(ts["tube_area"]); ar = np.array(ts["tube_articulator"]); mm = (ar == art) & (np.arange(40) >= 20)
            seal.append(a[mm].min() if mm.any() else a[20:].min())
        seal = np.array(seal); t = np.arange(len(seal)) * DT; cl = np.where(seal <= 0.001)[0]
        r = {"changed": which, "tau_ms": tau * 1000}
        if len(cl):
            c0, c1 = cl[0], cl[-1]; toff = t[c1]
            r["seal_ms"] = round((t[c1] - t[c0]) * 1000, 1)
            r["area_after_ms"] = {ms: round(float(seal[min(c1 + int(round(ms / 2.5)), len(seal) - 1)]), 3) for ms in (5, 10, 20, 40)}
            e, te = band_env(y, 1000, 2000); hi, _ = band_env(y, 2000, 8000); lo, _ = band_env(y, 300, 1000)
            vowel = np.median(e[(te > toff + 0.08) & (te < toff + 0.15)]); nas = np.median(e[(te > t[c0] + 0.02) & (te < toff - 0.01)])
            after = (te > toff)
            def reach(db):
                k = np.where(after & (e >= vowel - db))[0]; return round((te[k[0]] - toff) * 1000, 1) if len(k) else None
            r["F2band_nasal_re_vowel_dB"] = round(float(nas - vowel), 1)
            r["F2band_rise_ms_to_-10dB"] = reach(10); r["F2band_rise_ms_to_-3dB"] = reach(3)
            hv = np.median(hi[(te > toff + 0.08) & (te < toff + 0.15)]); win = (te > toff - 0.005) & (te < toff + 0.03)
            r["burst_2_8k_peak_re_vowel_dB"] = round(float(hi[win].max() - hv), 1)
            # closing side, for symmetry
            k = np.where((te < t[c0]) & (te > t[c0] - 0.1))[0]
            r["F2band_fall_ms_before_seal_from_-3dB"] = round((t[c0] - te[k[np.where(e[k] >= vowel - 3)[0][-1]]]) * 1000, 1) if len(k) and (e[k] >= vowel - 3).any() else None
        import soundfile as sf
        sf.write(str(D / f"{w}_{which}{int(tau*1000)}.wav"), (0.9 * y).astype(np.float32), SR)
        res[f"{w} {which} tau {int(tau*1000)} ms"] = r; print(w, {k: (float(x) if isinstance(x, np.floating) else x) for k, x in r.items()}, flush=True)
json.dump(res, open(D / "vtl_release.json", "w"), indent=1)
