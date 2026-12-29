"""The wide tube (Da Boss 12-29, "Build the wide tube"): its checks.

    python scripts/onemouth/build_wide.py w1     exactness: the calculator's wide tube against the plain tube where no
                                                width changes, and against multimodal.Chain where it steps
    python scripts/onemouth/build_wide.py w2     single steps against the textbook end correction
    python scripts/onemouth/build_wide.py w3     mouth 35's ee's against the 3D solve (build_3d.check_mm)
    python scripts/onemouth/build_wide.py w4 14 8 ...   his real tube in the calculator (nose, pockets, losses, walls)
                                                at 1-16 modes: the resonances and the cost
Writes analysis/onemouth/build_wide.json (each check its own key).
"""
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import copy
import json
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import calc as K, multimodal as MM   # noqa: E402

OUT = ROOT / "analysis/onemouth"
JS = OUT / "build_wide.json"


def lg(msg):
    print(time.strftime("%H:%M ") + msg, flush=True)


def save(key, val):
    d = json.loads(JS.read_text()) if JS.exists() else {}
    d[key] = val
    JS.write_text(json.dumps(d, indent=1))


def _rel(a, b):
    return float(np.max(np.abs(a - b) / np.abs(b)))


def w1():
    f = np.linspace(100, 8000, 400)
    out = {}
    kids = [(3.0, K.Pipe(np.full(5, 0.5), np.full(5, 0.6), wall=K.HUMAN_WALL, end="radiate", name="nose")),
            (5.5, K.Side(0.05, 0.2, 0.6)), (1.5, K.Source(name="asp"))]

    def tract(A, L, modes, kids_):
        p = K.Pipe(np.asarray(A, float), np.asarray(L, float), wall=K.HUMAN_WALL, loss="bun", end="radiate",
                   name="lips", modes=modes, kids=kids_, radiating_walls=True)
        return K.Tract(p, f).build()
    A = np.full(30, 4.0); L = np.full(30, 0.5)
    T1, T4 = tract(A, L, 1, copy.deepcopy(kids)), tract(A, L, 4, copy.deepcopy(kids))
    r1, r4 = T1.voiced(), T4.voiced()
    out["uniform tube with a nose, a pocket and a source: 4 modes against the plain tube (max relative)"] = dict(
        H_tube=_rel(r4["H_tube"], r1["H_tube"]), Z_above=_rel(r4["Z_above"], r1["Z_above"]),
        walls=_rel(r4["wall"], r1["wall"]), noise=_rel(T4.noise("asp")["H"], T1.noise("asp")["H"]))
    # the wide tube's piece layout with the plane wave alone, against the plain tube's runs
    As = A * np.r_[np.ones(10), 2 * np.ones(10), 0.3 * np.ones(10)]
    Ts = tract(As, L, 1, copy.deepcopy(kids))
    b = K.Builder(Ts.w, "exact", Ts.losses, Ts.head)
    gs = b.net.node(); ga = b.net.node()
    ge = b.net.series(gs, ga, np.full(len(f), 1e30 + 0j))
    Ac, Lc, Rh, kz, ky, yw = b._slices(Ts.tube)
    b._pipe_modal(Ts.tube, ga, Ac, Lc, Rh, kz, ky, yw, sorted(Ts.tube.kids, key=lambda t: t[0]))
    Y, st = b.net.admittance(ga, ge)
    P, fl, wl = b.net.propagate(st, np.ones(len(f), complex))
    rs = Ts.voiced()
    out["stepped tube, the wide tube's layout at 1 mode against the plain tube"] = dict(
        Z_above=_rel(1 / Y, rs["Z_above"]), lips_flow=_rel(fl["lips"], rs["flows"]["lips"]), walls=_rel(wl, rs["wall"]))
    # where it steps: the calculator against multimodal.Chain (lossless, nearly open end)
    A3 = np.r_[np.full(6, 0.5), np.full(6, 6.0), np.full(6, 1.0), np.full(6, 8.0), np.full(6, 0.3)]
    L3 = np.full(30, 0.35)
    w = 2 * np.pi * f; R = np.sqrt(A3 / np.pi)
    for nm in (1, 6, 12):
        p = K.Pipe(A3, L3, wall=None, loss="none", visc=False, end="load", load=np.full(len(f), 1e-9 + 0j),
                   name="lips", modes=nm)
        Z = K.Tract(p, f).build().voiced()["Z_above"]
        ch = MM.Chain(R, L3, 1j * w[None, :] / K.C * np.ones((30, 1)), K.RHO * K.C / A3[:, None] * np.ones((1, len(f))),
                      w, K.RHO, K.C, MM.modes_for(R, nm))
        Yv = ch.sweep(np.full(len(f), 1e9 + 0j))
        out[f"stepped tube, {nm} modes: the calculator against multimodal.Chain (Z_above, max relative)"] = \
            _rel(Z, 1 / MM.plane_admittance(Yv))
    # a source inside: the tube's own response unchanged by it; a passing source against a cut's walled one
    A5 = np.r_[np.full(4, 0.4), np.full(8, 7.0), np.full(4, 1.0), np.full(8, 5.0), np.full(4, 0.5)]
    L5 = np.full(28, 0.3)

    def run(xs, thru=True, src=True):
        p = K.Pipe(A5, L5, wall=K.HUMAN_WALL, loss="bun", end="radiate", name="lips", modes=8,
                   kids=[(xs, K.Source(name="asp"))] if src else [], radiating_walls=True)
        T = K.Tract(p, f).build()
        if src and not thru:
            T.net.e_thru[T.net.sources["asp"]] = False
        return T
    H0 = run(0, src=False).voiced()["H_tube"]
    for xs, what in ((2.4, "mid wide section"), (3.6, "at a wide-to-narrow step"), (1.2, "at a narrow-to-wide step"),
                     (3.55, "0.05 cm before a step")):
        Tt, Tw = run(xs), run(xs, thru=False)
        out[f"source {what}"] = dict(
            H_tube_vs_none=_rel(Tt.voiced()["H_tube"], H0),
            passing_vs_walled_max_db=float(np.max(np.abs(20 * np.log10(np.abs(Tt.noise("asp")["H"] / Tw.noise("asp")["H"]))))))
    for k, v in out.items():
        lg(f"w1 {k}: {v}")
    save("w1_exactness", out)
    return out


def w2():
    import build_3d as D
    f = np.linspace(100, 8000, 1581)
    out = {}
    for Rw, Rn in ((15.0, 2.0), (10.0, 5.0), (12.0, 1.0)):
        L = np.array([200.0, 100.0]); A = np.pi * np.array([Rw, Rn]) ** 2
        lip = A[-1] * 0.993
        db = lambda h: 20 * np.log10(np.abs(h))           # noqa: E731
        dl = D.end_correction(Rn, Rw)
        row = {"plane": D.peaks_fine(f, db(D.mm_vvtf(L, A, lip, f, 1)), 100)[:8],
               "plane + textbook end correction": D.peaks_fine(f, db(D.mm_vvtf(L + np.array([0, dl]), A, lip, f, 1)), 100)[:8]}
        for nm in (4, 8, 16, 32):
            row[f"wide tube {nm}"] = D.peaks_fine(f, db(D.mm_vvtf(L, A, lip, f, nm)), 100)[:8]
        out[f"step {Rw:.0f} -> {Rn:.0f} mm (end correction {dl:.3f} mm)"] = row
        lg(f"w2 {Rw}->{Rn}: {row}")
    save("w2_textbook", out)
    return out


def w3():
    import build_3d as D
    out = D.check_mm()
    save("w3_vs_3d", out)
    return out


def w4(*sts):
    import build_checks as B
    import build_engine as E
    import build_3d as D
    out = {}
    for st in sts or ("14", "8"):
        sv = B.m35(st)
        th = sv.tube.th(0.5)
        f = np.arange(100.0, 8000.0, 5.0)
        T0 = E._base_tract(sv.snd.model, th, sv.snd.shape, f)
        res = {}
        for nm in (1, 2, 4, 8, 12, 16):
            T = K.Tract(copy.deepcopy(T0.tube), f, sub=T0.sub, Zg=None, mode=T0.mode, losses=T0.losses, head=T0.head)
            T.tube.modes = nm
            t = time.time(); T.build(); r = T.voiced(); dt = time.time() - t
            db = 20 * np.log10(np.abs(r["H_tube"]))
            res[str(nm)] = dict(peaks=D.peaks_fine(f, db, 1500.0)[:6], s_per_1000_freqs=round(dt / len(f) * 1000, 3))
            lg(f"w4 {st} {nm} modes: {res[str(nm)]}")
        out[st] = res
    save("w4_his_tube", out)
    return out


def w5(*sts, modes=12):
    """The engine with the wide tube on: mouth 35's ee's rendered from silence at B5's best start and fade, the
    plain tube against the wide one (the same mouth, its shapes not re-solved), judged by the game. (The sound is
    each key's flow through the calculator's H_tube: its resonances are the calculator's by construction.)"""
    import build_checks as B
    import build_game as G
    b5 = json.loads((OUT / "build_b5.json").read_text())["stretches"]
    out = {}
    for st in sts or ("14", "11", "17"):
        sv = B.m35(st)
        ctl = dict(G.CTL0); ctl.update(b5[st]["best"]["ctl"])
        row = {}
        for nm in (1, modes):
            os.environ["STEP8_WIDE_MODES"] = str(nm)
            t = time.time()
            p, t0, P = G.render(sv, ctl)
            dt = time.time() - t
            j = G.judge(sv, ctl, p=p, t0=t0)
            row[str(nm)] = dict(chi2=round(j["chi2"], 1), middle=round(j["middle"], 1), edges=round(j["edges"], 1),
                                render_s=round(dt, 1))
            lg(f"w5 {st} {nm} modes: {row[str(nm)]}")
        os.environ["STEP8_WIDE_MODES"] = "1"
        out[st] = row
    save("w5_engine", out)
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
