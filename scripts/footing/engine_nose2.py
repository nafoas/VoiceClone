"""Capacity test, nose (BUILD_RULES §0 rules 1, 2): one nose for all four of his nasals, in the real engine, with VTL
Prince's mouth held at each (as engine_nose.py). Free: the nasal passage's cross-section profile (4 smooth terms, each
section x0.25-x4 of the bun model's), its length (x0.5-x2.5 of the current), the lining loss (x0.25-x40), nostril
damping, the rabbit recesses' volume. Matched: his tones re the 1st (150 Hz-4 kHz) AND his band levels re the 1st
tone's band (0.5-1, 1-2, 2-4, 4-8 kHz; weight 2), because our murmurs carry 16-23 dB too much 4-8 kHz.
Writes out/footing/engine_nose2.json. Run from the repo root: BUNSIZE=0.8 python scripts/footing/engine_nose2.py"""
import os, sys, json
sys.argv = sys.argv[:1]
sys.path.insert(0, "scripts/footing")
_src = open("scripts/footing/engine_nose.py").read().split("nose0 = ")[0]
exec(_src)
import soundfile as sf
from scipy.fft import idct

X = sf.read("reference/source/prince_reference.wav")[0].mean(1); SRX = 48000
WIN = {0.05: (0.07, 0.14), 0.30: (0.31, 0.365), 0.52: (0.535, 0.60), 0.73: (0.745, 0.785)}
BANDS = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000))


def bands_of(y, f0, sr, a, b):
    seg = y[int(a * sr): int(b * sr)]; n = len(seg); P = np.abs(np.fft.rfft(seg * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / sr)
    h = P[(f > 0.7 * f0) & (f < 1.3 * f0)].sum()
    return np.array([10 * np.log10(P[(f >= lo) & (f < hi)].sum() / h + 1e-30) for lo, hi in BANDS])


HISBANDS = {round(t["t"][0], 2): bands_of(X, t["f0"], SRX, *WIN[round(t["t"][0], 2)]) for t in TS}
_his_nose0 = BV.his_nose
PROF = [np.zeros(4)]


def his_nose_prof(size, nlen):
    L, a = _his_nose0(size, nlen); a = a.copy()
    a[4:] = a[4:] * np.exp(np.clip(idct(np.r_[PROF[0], np.zeros(11)], norm="ortho"), np.log(0.25), np.log(4)))
    return L, a


BV.his_nose = his_nose_prof


def held2(t, x):
    PROF[0] = x[:4]; nlen, nloss, nost, svol = np.exp(x[4:])
    Z = np.array(z, float).copy(); Z[6] = nlen
    VM.PHYS.update(nose_loss=nloss, nostril=nost, sinuses=[(s[0], s[1], s[2] * svol) for s in SINUS0] or None)
    VM._setup(Z)
    fr = frame_at(MID[round(t["t"][0], 2)]); u = flow_for(t["f0"]); nfr = len(u) // V.STEP + 2
    y = V.synth_flow([fr] * nfr, np.r_[u, np.zeros((nfr - 1) * V.STEP - len(u))], [VM.walls_of(fr["areas"])] * nfr, None)
    return tones_of(y, t["f0"]), bands_of(y, t["f0"], V.SR, 0.12, 0.28)


def resid(x):
    r = []
    for t in TS:
        lv, bd = held2(t, x); r += [err(lv, t)[0], 2.0 * (bd - HISBANDS[round(t["t"][0], 2)])]
    return np.concatenate(r)


def show(x, tag):
    print(f"== {tag}: profile {np.round(x[:4], 2).tolist()}, length {np.exp(x[4]):.2f}, lining x{np.exp(x[5]):.2f}, "
          f"nostril x{np.exp(x[6]):.2f}, recesses x{np.exp(x[7]):.2f}")
    for t in TS:
        lv, bd = held2(t, x); e, k = err(lv, t)
        print(f"  {t['lab']}@{t['t'][0]:.2f}: tones rms {np.sqrt(np.mean(e ** 2)):5.1f} dB | bands ours {np.round(bd, 1).tolist()} "
              f"his {np.round(HISBANDS[round(t['t'][0], 2)], 1).tolist()}", flush=True)


if __name__ == "__main__":
    x0 = np.r_[np.zeros(4), np.log([z[6], 1.0, 1.0, 1.0])]
    show(x0, "current nose")
    lo = np.r_[np.full(4, -2.0), np.log([0.5 * z[6], 0.25, 0.25, 0.01])]; hi = np.r_[np.full(4, 2.0), np.log([2.5 * z[6], 40.0, 8.0, 20.0])]
    best = None
    for s, xs in enumerate((x0, np.r_[np.zeros(4), np.log([z[6], 8.0, 1.0, 1.0])], np.r_[-0.8, 0, 0, 0, np.log([1.5 * z[6], 8.0, 1.0, 1.0])])):
        r = least_squares(resid, np.clip(xs, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), diff_step=0.05, max_nfev=40)
        print(f"start {s}: cost {r.cost:.0f}", flush=True)
        if best is None or r.cost < best.cost:
            best = r
    show(best.x, "fitted nose")
    L, a = his_nose_prof(size, np.exp(best.x[4]))
    json.dump(dict(x=best.x.tolist(), cost=float(best.cost), nose_len=L.tolist(), nose_area=a.tolist(),
                   area0=_his_nose0(size, z[6])[1].tolist()), open("out/footing/engine_nose2.json", "w"), indent=1)
