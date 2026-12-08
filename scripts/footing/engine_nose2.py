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
BANDS = ((500, 1000), (1000, 2000), (2000, 4000), (4000, 8000)) + (((8000, 12000),) if os.environ.get("BANDS5") == "1" else ())   # BANDS5=1: + his top octave
BW = np.array([float(q) for q in os.environ.get("BW", "2,2,2,2").split(",")])
NEXT = os.environ.get("NEXT", "0") == "1"   # also free: lateral recess neck area, olfactory volume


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


def sinuses_of(x):
    """x[4:]: length, lining, nostril, lateral recess volume (x), [lateral recess neck area (x), olfactory volume (x)]"""
    e = np.exp(x[4:-1] if ISTH else x[4:]); svol = e[3]; sneck = e[4] if len(e) > 4 else 1.0; ovol = e[5] if len(e) > 5 else svol
    return [(q[0] * (sneck if i < 2 else 1.0), q[1], q[2] * (svol if i < 2 else ovol)) for i, q in enumerate(SINUS0)] or None


ISTH = os.environ.get("ISTH", "0") == "1"   # + his long soft palate dropping onto the tongue as the velum opens
IS0, IS1, VREF = 16, 20, 0.33              # the 4 sections just in front of the velum; full drop at a 0.33 cm2 port


def isthmus(fr, f):
    """The way into the mouth behind the velum narrowed by f (x the area), in step with the velum's opening."""
    if f == 1.0:
        return fr
    fr = dict(fr); a = fr["areas"].copy(); a[IS0:IS1] *= np.exp(np.log(f) * np.clip(fr["velum"] / VREF, 0, 1)); fr["areas"] = a
    return fr


def held2(t, x):
    PROF[0] = x[:4]; nlen, nloss, nost = np.exp(x[4:7])
    Z = np.array(z, float).copy(); Z[6] = nlen
    VM.PHYS.update(nose_loss=nloss, nostril=nost, sinuses=sinuses_of(x))
    VM._setup(Z)
    fr = isthmus(frame_at(MID[round(t["t"][0], 2)]), float(np.exp(x[-1])) if ISTH else 1.0)
    u = flow_for(t["f0"]); nfr = len(u) // V.STEP + 2
    y, sr_ = heard(V.synth_flow([fr] * nfr, np.r_[u, np.zeros((nfr - 1) * V.STEP - len(u))], [VM.walls_of(fr["areas"])] * nfr, None))
    return tones_of(y, t["f0"], sr_), bands_of(y, t["f0"], sr_, 0.12, 0.28)


def resid(x):
    r = []
    for t in TS:
        lv, bd = held2(t, x); r += [err(lv, t)[0], BW * (bd - HISBANDS[round(t["t"][0], 2)])]
    return np.concatenate(r)


def show(x, tag):
    print(f"== {tag}: profile {np.round(x[:4], 2).tolist()}, length {np.exp(x[4]):.2f}, lining x{np.exp(x[5]):.2f}, "
          f"nostril x{np.exp(x[6]):.2f}, recesses x{np.round(np.exp(x[7:(-1 if ISTH else None)]), 2).tolist()} -> {sinuses_of(x)}"
          + (f", isthmus x{np.exp(x[-1]):.2f}" if ISTH else ""))
    for t in TS:
        lv, bd = held2(t, x); e, k = err(lv, t)
        print(f"  {t['lab']}@{t['t'][0]:.2f}: tones rms {np.sqrt(np.mean(e ** 2)):5.1f} dB | bands ours {np.round(bd, 1).tolist()} "
              f"his {np.round(HISBANDS[round(t['t'][0], 2)], 1).tolist()}", flush=True)


if __name__ == "__main__":
    OUTJ = os.environ.get("OUTJ", "out/footing/engine_nose2.json"); NX = 10 if NEXT else 8
    XI = [np.log(0.3)] if ISTH else []
    x0 = np.r_[np.zeros(4), np.log([z[6], 1.0, 1.0, 1.0]), np.zeros(NX - 8), XI]
    show(x0, "current nose")
    lo = np.r_[np.full(4, -2.5), np.log([0.5 * z[6], 0.1, 0.1, 0.01]), np.full(NX - 8, np.log(0.05)), [np.log(0.03)] * len(XI)]
    hi = np.r_[np.full(4, 2.5), np.log([2.5 * z[6], 40.0, 8.0, 40.0]), np.full(NX - 8, np.log(40.0)), [0.0] * len(XI)]
    starts = [x0]
    if os.environ.get("FROM"):
        xf = np.array(json.load(open(os.environ["FROM"]))["x"])
        starts.append(xf if len(xf) == NX + len(XI) else np.r_[xf, np.zeros(NX - len(xf)), XI])   # a fit with its isthmus, or one without
    starts.append(np.r_[np.zeros(4), np.log([z[6], 1.0, 1.0, 5.0]), np.zeros(NX - 8), XI])
    best = None
    if os.environ.get("ONLY"):   # run one start only (several processes in parallel)
        starts = [starts[int(os.environ["ONLY"])]]
    for s_, xs in enumerate(starts):
        r = least_squares(resid, np.clip(xs, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), diff_step=0.05, max_nfev=int(os.environ.get("NFEV", 40)))
        print(f"start {s_}: cost {r.cost:.0f}", flush=True)
        if best is None or r.cost < best.cost:
            best = r
    show(best.x, "fitted nose")
    L, a = his_nose_prof(size, np.exp(best.x[4]))
    json.dump(dict(x=best.x.tolist(), cost=float(best.cost), isthmus=float(np.exp(best.x[-1])) if ISTH else None, nose_len=L.tolist(), nose_area=a.tolist(), sinuses=sinuses_of(best.x),
                   area0=_his_nose0(size, z[6])[1].tolist()), open(OUTJ, "w"), indent=1)
