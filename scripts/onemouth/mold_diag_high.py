"""The high band (docs/MOLD_DIAGNOSIS.md): D7 with its breath turned down step by step, and with it off; the bands
8-10 and 10-12 kHz (and 4-8) against 1-4 kHz, dry and through his chain, and which part (voice or breath) fills
them. Against his own."""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
SR = 48000
BANDS = [(1000, 4000), (4000, 8000), (8000, 10000), (10000, 12000)]


def levels(y):
    from scipy.signal import welch
    f, P = welch(y, SR, nperseg=1024)
    L = [10 * np.log10(np.sum(P[(f >= a) & (f < b)]) + 1e-30) for a, b in BANDS]
    return [x - L[0] for x in L[1:]]


def main():
    import mold_box as B
    import mold_gel as G
    import mold_texture as T
    lead = int(B.LEAD * SR); n_u = int((B.SEG[1] - B.SEG[0]) * SR); sl = slice(lead, lead + n_u)
    his = levels(T.his_span())
    th0 = B.d7_theta()
    j = B.NAMES.index("asp_db")
    tb = B.Tube(th0[B.I_TUBE], 3)
    res = dict(bands=["4-8", "8-10", "10-12"], his=his, d7_asp_db=float(th0[j]), runs=[])
    print(f"his:                   4-8 {his[0]:+6.1f}  8-10 {his[1]:+6.1f}  10-12 {his[2]:+6.1f}  (dB against 1-4 kHz)")
    for d in (0.0, -10.0, -20.0, -30.0, None):
        th = th0.copy()
        th[j] = B.LO[j] if d is None else th0[j] + d
        rows_d, rows_c, rows_v, rows_b = [], [], [], []
        for sd in (1, 2):
            pr = B.render(tb, th, seed=sd, parts=True)
            v, b = pr["voice"], pr["breath"]
            p = v + b
            rows_d.append(levels(p[sl])); rows_v.append(levels(v[sl]))
            from scipy.signal import welch
            f, Pv = welch(v[sl], SR, nperseg=1024); _, Pb = welch(b[sl], SR, nperseg=1024)
            rows_b.append([10 * np.log10(np.sum(Pb[(f >= a) & (f < c)]) / np.sum(Pv[(f >= a) & (f < c)])) for a, c in BANDS])
            for k in range(2):
                rows_c.append(levels(G.chain([p], B.SEG[0] - B.LEAD, seed=60 + 10 * sd + k)[0]))
        dm, cm, vm, bm = (np.mean(r, 0) for r in (rows_d, rows_c, rows_v, rows_b))
        name = "breath off (the box's floor)" if d is None else f"breath {d:+.0f} dB"
        res["runs"].append(dict(name=name, asp_db=float(th[j]), dry=dm.tolist(), chain=cm.tolist(), voice_alone=vm.tolist(),
                                breath_over_voice=bm.tolist()))
        print(f"{name:22s} chain: 4-8 {cm[0]:+6.1f}  8-10 {cm[1]:+6.1f}  10-12 {cm[2]:+6.1f} | dry {dm[1]:+6.1f} {dm[2]:+6.1f} | voice alone {vm[0]:+6.1f} {vm[1]:+6.1f} {vm[2]:+6.1f} | breath over voice 1-4 {bm[0]:+5.1f} 4-8 {bm[1]:+5.1f} 8-10 {bm[2]:+5.1f} 10-12 {bm[3]:+5.1f}", flush=True)
    (ROOT / "analysis/onemouth/mold_diag_high.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
