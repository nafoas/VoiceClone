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
  t10 the walls' own sound through runs of slices joined into one piece, against every slice kept apart
  t11 the hiss: a series pressure source s up a plain tube: U_lips = Ps j sin(ks) / (Z0 cos(kL)), its zero at
      c / 2s; and the engine's network converging on it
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
    # t10 the walls' own sound inside a run of slices joined into one two-port (log-depth product) against the
    # same tube broken at every slice, and against the engine's network as its slices shrink
    f10 = np.arange(50.0, 8000.0, 10.0)

    def h10(N, mode, breaks=False):
        Ai = np.interp((np.arange(N) + 0.5) / N, xs, A40); Li = np.full(N, 12.0 / N)
        kids = [(float(x), K.Side(1e-12, 1.0, 1e-12, loss=0.0, wall=(0.0, 0.0, 1e30))) for x in np.cumsum(Li)[:-1]] \
            if breaks else []
        p = K.Pipe(Ai, Li, wall=hw, loss="bun", end="radiate", name="lips", radiating_walls=True, kids=kids)
        return K.Tract(p, f10, mode=mode).build().voiced()["H"]
    d1 = float(np.max(np.abs(20 * np.log10(np.abs(h10(80, "exact") / h10(80, "exact", True))))))
    d2 = [float(np.max(np.abs(20 * np.log10(np.abs(h10(N, "engine") / h10(N, "exact")))))) for N in (160, 320)]
    out["t10_walls_heard_in_joined_runs"] = dict(joined_vs_every_slice_max_dB=d1, engine_vs_exact_at_160_320=d2,
                                                 passed=(d1 < 1e-4) and (3.0 < d2[0] / d2[1] < 5.0))

    # t11 the hiss: a series pressure source s cm from the closed end of a plain tube (closed at the folds, p = 0 at
    # the lips). Textbook: U_lips = Ps j sin(k s) / (Z0 cos(k L)), zeros where the back cavity is half-waves
    # (k s = n pi), the classic fricative zeros. The source is put inside a slice (s off the slice edges).
    # Then the engine's network must converge to the exact answer as its slices shrink, on a lossy, radiating,
    # yielding tube (as t7/t10: a lossless tube's infinite peaks make any shift an infinite dB error), with the
    # source on a section end, where the engine puts it.
    L11, A11, s11 = 10.0, 3.0, 3.7
    k1 = 2 * np.pi * f1 / C; Z0 = RHO * C / A11
    ex = 1j * np.sin(k1 * s11) / (Z0 * np.cos(k1 * L11))
    r11 = {}
    for N in (1, 7, 40):
        p = K.Pipe(np.full(N, A11), np.full(N, L11 / N), end="open", name="lips", kids=[(s11, K.Source())], **rigid)
        U = K.Tract(p, f1).build().noise()["flows"]["lips"]
        r11[f"exact_{N}"] = float(np.max(np.abs(20 * np.log10(np.abs(U) / np.abs(ex)))))

    def h11(N, mode):
        Ai = np.interp((np.arange(N) + 0.5) / N, xs, A40); Li = np.full(N, 12.0 / N)
        p = K.Pipe(Ai, Li, wall=hw, loss="bun", end="radiate", name="lips", radiating_walls=True,
                   kids=[(9.0, K.Source())])
        return K.Tract(p, f10, mode=mode).build().noise()["H"]
    for N in (160, 320):
        r11[f"engine_{N}_vs_exact"] = float(np.max(np.abs(20 * np.log10(np.abs(h11(N, "engine") / h11(N, "exact"))))))
    # its zero in the band: k s = pi (found on a fine grid around it)
    z_an = [C / (2 * s11)]
    z_got = []
    for z in z_an:
        fz = np.arange(z - 5.0, z + 5.0, 0.001)
        Uz = K.Tract(K.Pipe(np.full(40, A11), np.full(40, L11 / 40), end="open", name="lips",
                            kids=[(s11, K.Source())], **rigid), fz).build().noise()["flows"]["lips"]
        z_got.append(float(fz[np.argmin(np.abs(Uz))]))
    out["t11_hiss_source"] = dict(max_dB_error=r11, zeros_analytic_Hz=[round(z, 2) for z in z_an],
                                  zeros_calculator_Hz=[round(z, 2) for z in z_got],
                                  passed=max(r11["exact_1"], r11["exact_7"], r11["exact_40"]) < 1e-6
                                  and 3.0 < r11["engine_160_vs_exact"] / r11["engine_320_vs_exact"] < 5.0
                                  and max(abs(a - b) / b for a, b in zip(z_got, z_an)) < 1e-4)
    for kk, v in out.items():
        print(kk, json.dumps(v, default=_j)[:300])
    (OUT / "step4_tests.json").write_text(json.dumps(out, indent=1, default=_j))


# ---------------------------------------------------------------------------------------------------------------
# his stopped model's anatomy, laid into the calculator
# ---------------------------------------------------------------------------------------------------------------
_SM = {}
PHARYNX = 16      # the engine's pharynx sections (Tube.h): the nose leaves after the 16th of the 40


def stopped_model():
    """The stopped model (Steps 2-3): its anatomy modules, and each of its 10 sounds' tube and nose (middle of the
    sound), as the engine had them."""
    if _SM:
        return _SM
    os.environ.setdefault("VTL_LIB", str(ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so"))
    for d in ("scripts/build", "scripts/evolve", "scripts/rebuild"):
        sys.path.insert(0, str(ROOT / d))
    import evolve1 as E
    M = E._load(); P, B, D = M["P"], M["B"], M["D"]
    best = json.load(open(ROOT / "models/evolve/phrase1id_best.json"))
    sounds, full = [], {}
    for i, s in enumerate(best["sounds"]):
        v = {g: 0.5 * (s["start"][g] + s["end"][g]) for g in E.GENE}
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        full[f"{i}_{s['sound']}"] = P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"])
        fn = B.full_nose(**full[f"{i}_{s['sound']}"])
        sounds.append((f"{i}_{s['sound']}", fr, fn))
    _SM.update(B=B, D=D, sounds=sounds, M=M, P=P, full=full)
    return _SM


def _fine(Ls, As, g):
    Ls, As = np.asarray(Ls, float), np.asarray(As, float)
    return (Ls, As) if g is None else (np.repeat(Ls / g, g), np.repeat(As, g))


def from_engine(fr, fn, f, grain=None, mode="exact", head=None, sub="tree", Zg=None, tree_wall=(0.25, 1000.0, 1e5),
                sqrt_s="exact", lining=None, sides=True, wall_radiation=True, lossy=True, stiffen=False,
                discrete=None, walls=None, nose_grain="same", slicing="equal"):
    """One of the stopped model's sounds as a calculator Tract, part for part as the engine wires it.
    grain None: the engine's own 40 sections (stepped). grain g: the width joined smoothly (PCHIP through the
    sections' middles) and cut into 40 g equal slices; the nose's sections and the airway tree cut g times finer.
    sides / wall_radiation / lossy False: without the sinuses and pockets / the walls' sound / the [bun] losses
    (and the nostril damping they gate), for Step 5's ladder. stiffen: the engine's narrow-section wall stiffening;
    discrete: (fs, theta), the engine's time stepping (Step 5). walls: None (the model's), "rigid" (none anywhere,
    side spaces included: the engine's soft-walls option off) or one (M, B, K) for the tube and the nose.
    nose_grain: "same" (as grain) or None (the nose's own 19 + 15 sections: a finer engine build keeps them).
    slicing: "equal" (40 g equal slices) or "per_section" (each of the 40 sections cut in g: a finer engine build's
    slices, the nose and pockets where the 40-section engine has them)."""
    B, D = _SM["B"], _SM["D"]
    L40 = np.asarray(fr["lengths"], float); A40 = np.maximum(np.asarray(fr["areas"], float), 1e-4)
    ends = np.cumsum(L40); mids = ends - 0.5 * L40; total = ends[-1]
    (m40, r40, k40), nose_wall = B.walls(A40, D.PARTS)
    bun_walls = D.PARTS["walls"] == "bun"
    if grain is None:
        A, L, sec = A40, L40, np.arange(40)
    else:
        from scipy.interpolate import PchipInterpolator
        N = 40 * grain
        L = np.full(N, total / N) if slicing == "equal" else np.repeat(L40 / grain, grain)
        xc = np.cumsum(L) - 0.5 * L
        A = np.maximum(PchipInterpolator(mids, A40)(np.clip(xc, mids[0], mids[-1])), 1e-4)
        sec = np.minimum(np.searchsorted(ends, xc), 39)
    side_wall = K.SIDE_WALL
    if walls == "rigid":
        wall, nose_wall, side_wall = None, None, (0.0, 0.0, 1e30)
    elif walls is not None:
        wall = nose_wall = tuple(float(x) for x in walls)
    elif bun_walls:
        wall = (m40[sec], r40[sec], k40[sec])
    else:   # each region's factors on the area-scaled wall (bun3.walls), slice by slice
        c40 = B._ck8(A40); cs = B._ck8(A)
        wall = tuple(cs[j] * (w40 / c40[j])[sec] for j, w40 in enumerate((m40, r40, k40)))
    q = 4.0 * (1.0 if bun_walls else B.BASE_LOSS_Q)
    losses = K.Losses(q=q, ref_area=3.0, slit=B.SLIT, sqrt_s=sqrt_s, stiffen_narrow=stiffen)
    # the nose: the velum blends the first 4 sections from the opening to section 4 (Tube::setVelumOpening)
    nl = np.asarray(fn["nose_len"], float); na = np.asarray(fn["nose_area"], float).copy()
    v = float(fr["velum"])
    for i in range(4):
        na[i] = max(v + i * i * (na[4] - v) / 16.0, 1e-4)
    split, l2, a2 = fn["nose2"]
    lin, damp = float(fn["lining"] if lining is None else lining), float(B.NOSTRIL) if lossy else 0.0
    lk = "bun" if lossy else "none"
    ng = grain if nose_grain == "same" else nose_grain
    dL, dA = _fine(nl[:split + 1], na[:split + 1], ng)
    lL, lA = _fine(nl[split + 1:], na[split + 1:], ng)
    rL, rA = _fine(l2, a2, ng)
    duct = K.Pipe(dA, dL, wall=nose_wall, loss=lk, lining=lin, end="closed", name="duct")
    left = K.Pipe(lA, lL, wall=nose_wall, loss=lk, lining=lin, end="radiate", damping=damp, name="nostril_L")
    right = K.Pipe(rA, rL, wall=nose_wall, loss=lk, lining=lin, end="radiate", damping=damp, name="nostril_R")
    tube = K.Pipe(A, L, wall=wall, loss=lk, end="radiate", radiating_walls=bool(wall_radiation), name="lips")
    duct_ends = np.cumsum(nl[:split + 1]); left_ends = np.cumsum(nl[split + 1:]); right_ends = np.cumsum(l2)
    tube.kids.append((float(ends[PHARYNX - 1]), duct))
    duct.kids += [(float(duct_ends[-1]), left), (float(duct_ends[-1]), right)]
    # side spaces: sinuses (4 slots) and pockets, at the end of their host section (where the engine joins them)
    sins = [K.Side(a_, l_, v_, surface=float(sf), wall=side_wall, name=f"sinus{k}")
            for k, ((a_, l_, v_), sf) in enumerate(zip(fn["sinuses"], fn["surface"]))]
    pocks = [(c, K.Side(a_, l_, v_, wall=side_wall, name=f"pocket{j}")) for j, (c, a_, l_, v_) in enumerate(fn["pockets"])]

    def host(code, side):
        if 0 <= code < 100:
            tube.kids.append((float(ends[code]), side))
        elif 100 <= code < 200:
            k = code - 100
            if k <= split:
                duct.kids.append((float(duct_ends[k]), side))
            else:
                left.kids.append((float(left_ends[k - split - 1]), side))
        elif 200 <= code < 300:
            right.kids.append((float(right_ends[code - 200]), side))
        elif 300 <= code < 400:
            sins[code - 300].kids.append((0.0, side))
        elif 400 <= code < 500:
            pocks[code - 400][1].kids.append((0.0, side))
    for code, s_ in zip(fn["sinus_codes"], sins if sides else []):
        host(int(code), s_)
    for code, s_ in pocks if sides else []:
        if code >= 0:
            host(int(code), s_)
    sp = K.airway_tree(B.TRACHEA[0], B.TRACHEA[1], loss=1.0, dx=0.2 / (grain or 1), wall=tree_wall) \
        if sub == "tree" else None
    head = head if head is not None else dict(kind="sphere", a=2.25, theta=30.0)
    return K.Tract(tube, f, sub=sp, Zg=Zg, mode=mode, losses=losses, head=head, discrete=discrete)


def halve():
    """4.3: the same sounds sliced at 40 g and 80 g along the tube (and g, 2g in the nose and the tree)."""
    import step2_engine_grain as S2
    S = stopped_model()
    f = np.arange(50.0, 8001.0, 5.0)
    ebm, ebv = S2.errbar_curve(); eb = np.interp(f, ebm, ebv)
    Zg = K.glottal_impedance(2 * np.pi * f, area=0.01, flow=15.0, depth=0.045, length=0.35)
    out = dict(note="his stopped model's 10 sounds, full anatomy (two-passage nose, sinuses and chambers, cheek "
                    "pocket, walls, the airway tree with the engine's windpipe wall, the sphere head at 30 deg, "
                    "a linearized glottis: 0.01 cm2, 15 cm3/s); |H| in dB over Step 1's error bars, 50-8000 Hz, "
                    "no level alignment", grains={}, sounds={})
    worst = {}
    for lab, fr, fn in S["sounds"]:
        H = {}
        for g in (None, 1, 2, 4, 8):
            r = from_engine(fr, fn, f, grain=g, Zg=Zg).build().voiced()
            H[g] = 20 * np.log10(np.abs(r["H"]) + 1e-30)
        row = {}
        for g in (1, 2, 4):
            b = np.abs(H[g] - H[2 * g]) / eb
            row[f"{40 * g}_vs_{80 * g}"] = dict(max_bars=round(float(b.max()), 3), share_over_1=round(float((b > 1).mean()), 4),
                                               at_Hz=float(f[int(np.argmax(b))]))
            worst[g] = max(worst.get(g, 0.0), float(b.max()))
        b = np.abs(H[None] - H[8]) / eb
        row["engine_40_stepped_vs_320_smooth"] = dict(max_bars=round(float(b.max()), 3),
                                                      share_over_1=round(float((b > 1).mean()), 4))
        out["sounds"][lab] = row
        print(lab, json.dumps(row), flush=True)
    out["grains"] = {f"{40 * g}_vs_{80 * g}": round(v, 3) for g, v in worst.items()}
    ok = [g for g in (1, 2, 4) if worst[g] < 1.0]
    out["finest_needed"] = f"{40 * ok[0]} slices along the tube" if ok else "not reached by 320"
    print(out["grains"], out["finest_needed"])
    (OUT / "step4_halve.json").write_text(json.dumps(out, indent=1, default=_j))



def _speed_job(args):
    i, n = args
    S = stopped_model()
    _, fr, fn = S["sounds"][i % len(S["sounds"])]
    f0 = 215.0 + 15.0 * (i % 19)
    fh = f0 * np.arange(1, int(8000 // f0) + 1)
    Zg = K.glottal_impedance(2 * np.pi * fh, 0.01, 15.0, 0.045, 0.35)
    t0 = time.time()
    for _ in range(n):
        from_engine(fr, fn, fh, grain=4, Zg=Zg).build().voiced()
    return (time.time() - t0) / n


def speed():
    """4.4: one sound at its harmonics (215-485 Hz pitch, up to 8 kHz), the ledger's full anatomy at 160 slices;
    one mouth = his clip's 19 stretches; on 1 core and on 4 worker processes."""
    from multiprocessing import Pool
    S = stopped_model()
    _, fr, fn = S["sounds"][6]
    out = {}
    for lab, f in (("harmonics_250Hz_32pts", 250.0 * np.arange(1, 33)), ("dense_5Hz_1591pts", np.arange(50.0, 8001.0, 5.0))):
        Zg = K.glottal_impedance(2 * np.pi * f, 0.01, 15.0, 0.045, 0.35)
        from_engine(fr, fn, f, grain=4, Zg=Zg).build().voiced()
        n = 30 if len(f) < 100 else 5
        t0 = time.time()
        for _ in range(n):
            from_engine(fr, fn, f, grain=4, Zg=Zg).build().voiced()
        out[lab] = dict(ms_per_sound=round((time.time() - t0) / n * 1e3, 2))
    t1 = out["harmonics_250Hz_32pts"]["ms_per_sound"] / 1e3
    out["one_core"] = dict(s_per_mouth_19_stretches=round(19 * t1, 3), mouths_per_hour=int(3600 / (19 * t1)))
    with Pool(4, initializer=stopped_model) as pool:
        pool.map(_speed_job, [(i, 2) for i in range(4)])
        t0 = time.time(); jobs = 76; per = 10
        pool.map(_speed_job, [(i, per) for i in range(jobs)])
        wall = time.time() - t0
    sounds_per_s = jobs * per / wall
    out["four_workers"] = dict(sounds_per_s=round(sounds_per_s, 1), mouths_per_hour=int(sounds_per_s / 19 * 3600))
    out["note"] = ("numpy, one Python process per core; the network solve walks ~70 two-ports per sound (each run of "
                   "slices between branch points joined into one by a log-depth product)")
    print(json.dumps(out, indent=1))
    (OUT / "step4_speed.json").write_text(json.dumps(out, indent=1, default=_j))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
