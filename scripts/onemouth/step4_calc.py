"""One mouth Step 4: the calculator (prince_voice/onemouth/calc.py), tested and timed.

4.3 Each part alone against a textbook case (exact answers):
  t1 a plain tube, closed at the folds, open at the lips: U_lips / U_folds = 1 / cos(kL)
  t2 two tubes (Fant): resonances where tan(k l1) tan(k l2) = A2 / A1
  t3 a closed side branch of length lb: a hole at c / (4 lb)
  t4 a Helmholtz side space: a hole at (c / 2 pi) sqrt(A_neck / (V l_neck))
  t5 yielding walls: a closed tube's lowest resonance at (1/2 pi) sqrt(K/M + circ rho c^2 / (A M)) (Sondhi &
     Schroeter's closed-tract resonance)
  t6 the loss law: a uniform lossy tube in 1 slice and in 40 (a uniform line is exact at any grain)
  t7 the engine's lumped network converges on the exact lines as the slices shrink (error ~ 1/N^2)
  t8 the head: a cap on a large sphere -> the baffled piston (Rayleigh, exact); a small source's far field on a
     sphere -> Step 3f's series; a small sphere's load -> a free monopole's rho c k^2 / 4 pi
  t9 the airway tree, human-sized: its resonances against the measured human ones (Ishizaka et al. 1976:
     about 640, 1400, 2100 Hz) -- a plausibility check, not exact
4.3 Halving: his stopped model's sounds (the full anatomy: two-passage nose, sinuses, cheek pocket, walls per
    region, the airway tree, the sphere head), width joined smoothly from the 40 sections, sliced at N and 2N.
    Passes if no frequency moves by 1 bar (Step 1's error bars).
4.4 Speed: one sound at his harmonics, and a whole mouth (19 sounds), per core; mouths an hour on 4 cores.

    python scripts/onemouth/step4_calc.py tests  -> analysis/onemouth/step4_tests.json
    python scripts/onemouth/step4_calc.py halve  -> analysis/onemouth/step4_halve.json
    python scripts/onemouth/step4_calc.py speed  -> analysis/onemouth/step4_speed.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import calc as K  # noqa: E402

OUT = ROOT / "analysis/onemouth"
C, RHO = K.C, K.RHO


def _j(o):
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))


def peaks(f, m):
    i = np.where((m[1:-1] > m[:-2]) & (m[1:-1] >= m[2:]))[0] + 1
    return f[i]


def dips(f, m):
    return peaks(f, -m)


def refine(f, m, f0, find=peaks):
    """A peak or dip near f0, refined by a parabola through the grid's three points."""
    i = int(np.argmin(np.abs(f - f0)))
    lo, hi = max(1, i - 40), min(len(f) - 2, i + 40)
    seg = m[lo:hi + 1] if find is peaks else -m[lo:hi + 1]
    j = lo + int(np.argmax(seg))
    y0, y1, y2 = (m[j - 1], m[j], m[j + 1]) if find is peaks else (-m[j - 1], -m[j], -m[j + 1])
    d = 0.5 * (y0 - y2) / (y0 - 2 * y1 + y2)
    return float(f[j] + d * (f[1] - f[0]))


def tests():
    out = {}
    f = np.arange(20.5, 8000, 0.5); k = 2 * np.pi * f / C
    rigid = dict(wall=None, loss="none", visc=False)

    # t1 plain tube (a grid that avoids the exact resonances, where the answer is infinite)
    L = 10.0; r = []; f1 = np.arange(20.25, 8000, 0.5); k = 2 * np.pi * f1 / C
    for N in (1, 7, 40):
        p = K.Pipe(np.full(N, 3.0), np.full(N, L / N), end="open", name="lips", **rigid)
        U = K.Tract(p, f1).build().voiced()["flows"]["lips"]; ex = 1 / np.cos(k * L)
        r.append(float(np.max(np.abs(20 * np.log10(np.abs(U) / np.abs(ex))))))
    out["t1_plain_tube"] = dict(max_dB_error_at_1_7_40_slices=r, passed=max(r) < 1e-6)

    # t2 two tubes
    l1, l2, A1, A2 = 9.0, 8.0, 1.0, 7.0
    p = K.Pipe(np.r_[np.full(30, A1), np.full(30, A2)], np.r_[np.full(30, l1 / 30), np.full(30, l2 / 30)],
               end="open", name="lips", **rigid)
    m = 20 * np.log10(np.abs(K.Tract(p, f).build().voiced()["flows"]["lips"]))
    g = lambda ff: np.tan(2 * np.pi * ff / C * l1) * np.tan(2 * np.pi * ff / C * l2) - A2 / A1
    roots = []
    fg = np.arange(30, 7990, 1.0); vals = g(fg)
    for i in range(len(fg) - 1):
        if np.sign(vals[i]) != np.sign(vals[i + 1]) and abs(vals[i]) < 50 and abs(vals[i + 1]) < 50:
            roots.append(brentq(g, fg[i], fg[i + 1]))
    got = [refine(f, m, x) for x in roots]
    err = [abs(a - b) / b * 100 for a, b in zip(got, roots)]
    out["t2_two_tubes"] = dict(analytic_Hz=[round(x, 2) for x in roots], calculator_Hz=[round(x, 2) for x in got],
                               max_error_pct=float(max(err)), passed=max(err) < 0.01)

    # t3 closed side branch
    lb = 3.0
    br = K.Pipe(np.full(10, 0.5), np.full(10, lb / 10), end="closed", **rigid)
    p = K.Pipe(np.full(40, 3.0), np.full(40, 0.25), end="open", name="lips", kids=[(5.0, br)], **rigid)
    m = 20 * np.log10(np.abs(K.Tract(p, f).build().voiced()["flows"]["lips"]))
    fz = C / (4 * lb); got = refine(f, m, fz, dips)
    out["t3_side_branch"] = dict(analytic_Hz=fz, calculator_Hz=round(got, 2), error_pct=abs(got - fz) / fz * 100,
                                 passed=abs(got - fz) / fz < 1e-4)

    # t4 Helmholtz side space (no friction)
    hs = K.Side(neck_A=0.05, neck_L=0.3, V=0.5, loss=0.0, wall=(0.0, 0.0, 1e30))
    p = K.Pipe(np.full(40, 3.0), np.full(40, 0.25), end="open", name="lips", kids=[(5.0, hs)], **rigid)
    m = 20 * np.log10(np.abs(K.Tract(p, f).build().voiced()["flows"]["lips"]))
    fz = C / (2 * np.pi) * np.sqrt(0.05 / (0.5 * 0.3)); got = refine(f, m, fz, dips)
    out["t4_helmholtz"] = dict(analytic_Hz=round(fz, 2), calculator_Hz=round(got, 2),
                               error_pct=abs(got - fz) / fz * 100, passed=abs(got - fz) / fz < 1e-3)

    # t5 yielding walls: closed tube, short (uniform pressure), walls with little loss
    A, Lt, M, B, Kw = 3.0, 2.0, 2.4, 50.0, 1e5
    fl = np.arange(50.0, 400.0, 0.05)
    p = K.Pipe(np.full(20, A), np.full(20, Lt / 20), wall=(M, B, Kw), loss="none", visc=False, end="closed")
    t = K.Tract(p, fl).build(); Z = np.abs(t.voiced()["Z_above"])
    circ = 2 * np.sqrt(np.pi * A)
    fz = np.sqrt(Kw / M + circ * RHO * C * C / (A * M)) / (2 * np.pi)
    got = refine(fl, 20 * np.log10(Z), fz)
    out["t5_walls"] = dict(analytic_Hz=round(fz, 3), calculator_Hz=round(got, 3), error_pct=abs(got - fz) / fz * 100,
                           note="the tube's own length shifts it slightly (2 cm << a wavelength)",
                           passed=abs(got - fz) / fz < 0.005)

    # t6 the loss law: uniform lossy tube in 1 slice vs 40
    hw = (1.5, 1600.0, 3e4)
    Us = []
    for N in (1, 40):
        p = K.Pipe(np.full(N, 2.0), np.full(N, 12.0 / N), wall=hw, loss="bun", lining=1.0, visc=True, end="radiate",
                   name="lips")
        Us.append(K.Tract(p, f).build().voiced()["flows"]["lips"])
    d = float(np.max(np.abs(20 * np.log10(np.abs(Us[0]) / np.abs(Us[1])))))
    out["t6_uniform_lossy_any_grain"] = dict(max_dB_difference=d, passed=d < 1e-6)

    # t7 the engine's lumped network -> the exact lines
    A40 = 1.5 + 1.2 * np.sin(np.linspace(0, 3 * np.pi, 40)) ** 2
    xs = (np.arange(40) + 0.5) / 40
    rows = []
    for N in (40, 80, 160, 320):
        Ai = np.interp((np.arange(N) + 0.5) / N, xs, A40)
        res = {}
        for mode in ("exact", "engine"):
            p = K.Pipe(Ai, np.full(N, 12.0 / N), wall=hw, loss="bun", end="radiate", name="lips")
            res[mode] = 20 * np.log10(np.abs(K.Tract(p, f, mode=mode).build().voiced()["flows"]["lips"]))
        rows.append(dict(N=N, max_dB_engine_vs_exact=float(np.max(np.abs(res["engine"] - res["exact"])))))
    ratio = rows[-2]["max_dB_engine_vs_exact"] / rows[-1]["max_dB_engine_vs_exact"]
    out["t7_engine_network_converges"] = dict(rows=rows, halving_ratio=round(ratio, 2),
                                              note="~4 = second order (error ~ 1/N^2)", passed=3.0 < ratio < 5.0)

    # t8 the head
    w = 2 * np.pi * np.arange(2000.0, 8001.0, 250.0)
    area = np.pi * 0.5 ** 2
    Zs = K.sphere_cap_load(area, 20.0, w); Zb = K.baffled_piston_exact(area, w)
    e1 = float(np.max(np.abs(Zs - Zb) / np.abs(Zb)))
    import step3f_head as H3
    fh = np.arange(100.0, 8001.0, 100.0)
    got = np.abs(K.sphere_far(1e-4, 2.25, 2 * np.pi * fh, 60.0)) / 2
    exp = H3.sphere_over_baffle(fh, 2.25, 60.0)
    e2 = float(np.max(np.abs(20 * np.log10(got / exp))))
    wl = 2 * np.pi * np.array([20.0, 50.0])
    Zl = K.sphere_cap_load(0.05, 2.25, wl)
    e3 = float(np.max(np.abs(Zl.real / (RHO * C * (wl / C) ** 2 / (4 * np.pi)) - 1)))
    out["t8_head"] = dict(cap_on_20cm_sphere_vs_baffled_piston_max_rel=e1, far_field_vs_step3f_max_dB=e2,
                          small_sphere_load_vs_free_monopole_rel=e3, passed=(e1 < 0.03) and (e2 < 0.01) and (e3 < 0.01),
                          note="a 20 cm sphere is a near-baffle above 2 kHz (ka 7-29); the leftover is its curvature")

    # t9 airway tree, human size (12 cm x 2.5 cm2 windpipe)
    fs = np.arange(100.0, 3000.0, 2.0)
    t9 = {}
    for lab, wall in (("rigid", None), ("engine_windpipe_wall", (0.25, 1000.0, 1e5)), ("human_tract_wall", K.HUMAN_WALL)):
        tr = K.airway_tree(12.0, 2.5, loss=1.0, dx=0.2, wall=wall)
        b = K.Builder(2 * np.pi * fs); n0 = b.net.node(); b.pipe(tr, n0)
        Y, _ = b.net.admittance(n0)
        t9[lab] = [float(x) for x in peaks(fs, 20 * np.log10(np.abs(1 / Y)))][:3]
    out["t9_airway_tree_human"] = dict(resonances_Hz=t9, measured_human_Hz=[640, 1400, 2100],
                                       note="plausibility only: the tree's walls move its first resonance by up to "
                                            "+170 Hz, so the airway walls are part of the windpipe's unknowns")
    for kk, v in out.items():
        print(kk, json.dumps(v, default=_j)[:300])
    (OUT / "step4_tests.json").write_text(json.dumps(out, indent=1, default=_j))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
