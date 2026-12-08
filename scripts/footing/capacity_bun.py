"""Capacity test (BUILD_RULES §0 rule 1): can the bun mouth's ANATOMY alone (the 9 articulator controls, no bends,
no shape map, no per-sound shape terms) make his held n, m and "a"? Frequency-domain model (mouth_inverse's
tube_H_nose x his buzz tones x head), body settings (neck, larynx cavity, nose, palate, mouth width) from the
current mouth (trial_fixN). For each of his held sounds: the best articulators within the sound's bounds, by
least squares on his tones' levels (re the 1st) from 150 Hz to 4 kHz; then the same for the current fitted shape.
Run from the repo root: BUNSIZE=0.8 python scripts/footing/capacity_bun.py"""
import os, sys, json
LABS = sys.argv[1:] or ["n", "m", "ã"]   # read before the imports: they rewrite sys.argv
os.environ.setdefault("MOUTH_V1", "1"); os.environ.setdefault("FAST", "0.015"); os.environ.setdefault("NH", "40")
os.environ.setdefault("TRANS", "models/transitions_F14.json"); os.environ.setdefault("ZFILE", "models/mouth_inverse_F14.json")
os.environ.update(SRC="his", CHMIN="0.005", F1GUARD="1")
for p in (".", "scripts", "scripts/build", "scripts/listen", "analysis/physics"): sys.path.insert(0, p)
sys.argv = sys.argv[:1]
import numpy as np
from scipy.optimize import least_squares
import mouth_inverse as M
B = M.B
z = np.array(json.load(open("models/trial_fixN_mouth.json"))["z"], float); z = M.pad(z) if len(z) < M.NP else z
M.body(z); M.PALATE[0] = float(z[M.NPAL])


def lv_of(a, L, frac, port, t):
    k = np.arange(1, M.NH + 1) * t["f0"]
    H = B.tube_H_nose(a, L, k, frac, port, z[6], z[7]) * B.head_baffle(k, z[1])
    Zc = min(M.HISB, key=lambda b: abs(np.log(b[0] / t["f0"])))[1] * H
    lv = 20 * np.log10(np.abs(Zc) + 1e-15); return lv - lv[0], k


def anatomy_area(p9, lab):
    a0, L, frac, port = M.tube(np.asarray(p9, float), z[0], z[M.SH["lar"]])
    a = a0 * np.exp(z[M.NLW] * M.LIPW)          # his mouth opening's width (anatomy, shared)
    return M.seal(a, lab), L, frac, port


def err(lv, k, t, lo=150, hi=4000):
    sel = (k >= lo) & (k <= hi) & ~np.isnan(t["level"][: len(k)])
    return np.maximum(lv[sel], M.FLOOR) - np.maximum(t["level"][: len(k)][sel], M.FLOOR), k[sel]


def band(e, k, lo, hi):
    s = (k >= lo) & (k <= hi); return float(np.mean(e[s])) if s.any() else np.nan


if __name__ == "__main__":
    rows = []
    for t in M.T:
        if t["lab"] not in LABS:
            continue
        bd = np.array(M.BOUNDS[t["lab"]]); lo, hi = bd[:, 0], bd[:, 1]
        f = lambda p: err(*lv_of(*anatomy_area(p, t["lab"]), t), t)[0]
        best = None
        for s in range(6):
            x0 = np.array(M.START[t["lab"]]) if s == 0 else np.random.default_rng(s).uniform(lo, hi)
            r = least_squares(f, np.clip(x0, lo + 1e-6, hi - 1e-6), bounds=(lo, hi), diff_step=0.02, max_nfev=300)
            if best is None or r.cost < best.cost:
                best = r
        e_a, k = err(*lv_of(*anatomy_area(best.x, t["lab"]), t), t)
        a, L, frac, port, _ = M.sound_model(z, t["lab"], M.CTX.get((t["lab"], round(t["t"][0], 3))))
        e_c, _ = err(*lv_of(a, L, frac, port, t), t)
        rows.append((t["lab"], t["t"][0], np.sqrt(np.mean(e_a ** 2)), band(e_a, k, 700, 1700), np.sqrt(np.mean(e_c ** 2)), band(e_c, k, 700, 1700), best.x))
        print(f"{t['lab']}@{t['t'][0]:.2f} ({t['f0']:.0f} Hz): anatomy-only best rms {rows[-1][2]:5.1f} dB, 0.7-1.7k {rows[-1][3]:+5.1f} | "
              f"current fitted rms {rows[-1][4]:5.1f}, 0.7-1.7k {rows[-1][5]:+5.1f} | pose {np.round(best.x, 2).tolist()}", flush=True)
    json.dump([dict(lab=r[0], t=r[1], anat_rms=r[2], anat_mid=r[3], cur_rms=r[4], cur_mid=r[5], pose=r[6].tolist()) for r in rows],
              open("out/footing/capacity_bun.json", "w"), indent=1)
