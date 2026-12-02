"""Hummy Bnuy H2: where the sound of a hum leaves his head. A pulse above his folds, his mouth held in the "m" / "n"
shape (the baseline mouth with all its settings), the sound leaving by each path measured separately: the mouth
(a leak through the closure), the nostrils, and his walls (cheeks, throat: every wall section radiates in our build).
Band levels per path, relative to the total's hum band (< 500 Hz). Diagnostic only.

    START_FROM=<mouth json> python scripts/build/hum_paths.py
"""
import ctypes
import os
import sys

os.environ["VTL_MOUTH"] = "1"; os.environ["LAYER"] = "0"
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("START_FROM", "models/baseline_2026-12-02/revamp_mouth.json")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

import anatomy_search as A  # noqa: E402
import bun_vtl as BV  # noqa: E402
import vtl_probe as P  # noqa: E402
import vtl_tube as V  # noqa: E402

BANDS = [(80, 500), (500, 1500), (1500, 4000), (4000, 9000)]


def paths(lab, n=8192):
    import vtl_mouth as VM
    R = A._W["VC"].R; M = R.M; Z = R.Z
    pz = M.pose_full(Z, lab); a, L, frac, port = M.area_of(Z, pz)
    if pz[5] < 0.04:
        a = M.seal(a, "m")
    fr = BV.frame(a, L, frac, VM.ART, L - 0.48, port); V.set_walls(*VM.walls_of(fr["areas"]))
    P.set_options(noise=False); P.L.vtlTdsResetMotion()
    lengths = np.ascontiguousarray(fr["lengths"]); areas = np.ascontiguousarray(np.maximum(fr["areas"], 1e-4)); art = np.ascontiguousarray(fr["artic"], np.int32)
    bufs = [np.zeros(P.NS) for _ in range(11)] + [np.zeros(P.NB)]
    m_, n_, s_ = ctypes.c_double(), ctypes.c_double(), ctypes.c_double(); out = np.zeros((n, 3))
    for k in range(n):
        P.L.vtlTdsSetTubeAndRun(lengths.ctypes.data_as(P._D), areas.ctypes.data_as(P._D), art.ctypes.data_as(P._I), float(fr["incisor"]),
                                float(fr["velum"]), 0.0, False, 25, 1000.0 if k == 0 else 0.0, *[b.ctypes.data_as(P._D) for b in bufs],
                                ctypes.byref(m_), ctypes.byref(n_), ctypes.byref(s_))
        out[k] = (m_.value, n_.value, s_.value)
    V.set_options()
    y = np.diff(out, axis=0, prepend=0.0)   # radiated ~ d/dt of each path's flow
    f = np.fft.rfftfreq(n, 1 / V.SR); S = np.abs(np.fft.rfft(y, axis=0)) ** 2; St = np.abs(np.fft.rfft(y.sum(1))) ** 2
    ref = St[(f >= 80) & (f < 500)].sum()
    lv = lambda s_: [10 * np.log10(s_[(f >= lo) & (f < hi)].sum() / ref + 1e-30) for lo, hi in BANDS]
    return dict(closure=float(fr["areas"][20:].min()), velum=float(fr["velum"]), mouth=lv(S[:, 0]), nostrils=lv(S[:, 1]), walls=lv(S[:, 2]), total=lv(St))


if __name__ == "__main__":
    A.setup(); u = A.encode(A._W["z0"], A._W["ph0"], A._W["size0"]); A.render(u)
    print("band level (dB) of each path, relative to the total in the hum band (80-500 Hz): 80-500 | 0.5-1.5k | 1.5-4k | 4-9k")
    for lab in ("m", "n"):
        r = paths(lab)
        print(f"{lab}: closure {r['closure']:.4f} cm2, soft palate open {r['velum']:.3f} cm2")
        for k in ("total", "nostrils", "walls", "mouth"):
            print(f"   {k:9} " + " | ".join(f"{v:6.1f}" for v in r[k]))
