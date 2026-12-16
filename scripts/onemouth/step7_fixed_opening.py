"""A test for a fast pass that keeps the physics: do the folds' openings depend on the tube, or only their flow?

The full pass (hybrid.py) moves the 3D folds (r5) in time against the tube's echoes. The tube changes the folds' pulse
(step7_folds_fake: ripples of +-5-14 dB) in two ways:
- level 1: the same opening passes a different flow, because the tube's pressure above and below it changes the
  push across it;
- level 2: the folds themselves move differently, because those pressures push on the tissue.
If level 2 is small, the folds' opening (its shape over time) can be computed once per fold setting, and each
candidate mouth needs only the airflow through that opening against its own tube: no tissue mechanics, a fraction of
the cost, and still the exact coupling of the flow to that mouth.

The test, per frame (his pitch, Step 3c's r5 settings):
- A: the full pass on tube A (the template's sound), its opening recorded sample by sample;
- B: the full pass on tube B (A changed);
- B': A's opening, the flow solved against tube B.
B' against B (what level 2 adds) is compared with A against B (what the tube changes in all), in his error bars.

    python scripts/onemouth/step7_fixed_opening.py -> analysis/onemouth/step7_fixed_opening.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
from numba import njit

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.folds import RHO, FS, solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402

OUT = ROOT / "analysis/onemouth"


@njit(cache=True)
def _run3d_record(nsamp, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow,
                  out_U, out_G, out_Z):
    """hybrid._run3d_hybrid line for line (no turbulence), recording each sample's strip openings and heights."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    q = np.zeros(nm); qd = np.zeros(nm)
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    dt = 1.0 / FS
    om = np.sqrt(w2)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for j in range(ns):
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
            for k in range(1, K_):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        out_G[n] = G; out_Z[n] = Zz
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
        for j in range(ns):
            strip_pressures(G[j], Zz[j], W[j], Us[j], psub, psup, k_l, k_ex, t_visc, laws[j], prow)
            for k in range(K_):
                pk = prow[k]
                if G[j, k] < 0.0:
                    pk += kc * (-0.5 * G[j, k])
                pr[j, k] = pk
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K_):
                    fi += Fgrid[i, j, k] * pr[j, k]
            a = fi - 2.0 * zeta * om[i] * qd[i] - w2[i] * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
    return 0


@njit(cache=True)
def _flow_fixed(nsamp, Gs, Zs_, w, inc_lung, ru, rd, Ze, Zs, flow, out_U):
    """The flow through given openings (Gs, Zs_ per sample) against a tube's echoes: no tissue mechanics."""
    ns, K_ = Gs.shape[1], Gs.shape[2]
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    W = np.full(ns, w); laws = np.zeros((ns, 7)); Us = np.zeros(ns)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(Gs[n], Zs_[n], W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
    return 0


def run_record(model, ps, kern, stiff, dur, zeta=0.06, dx0=0.016, rise=0.02):
    from prince_voice.onemouth import folds as F
    g = model["g"]
    n = int(dur * FS)
    t = np.arange(n) / FS
    ps_t = ps * np.clip(t / rise, 0, 1)
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * model["freqs"]) ** 2
    ns, K_ = model["PhiX"].shape[:2]
    U = np.zeros(n); Gs = np.zeros((n, ns, K_)); Zs_ = np.zeros((n, ns, K_))
    inc = np.convolve(ps_t, kern["tl"])[:n] if kern["Zs"] > 0 else 0.5 * ps_t
    _run3d_record(n, w2, zeta, np.ascontiguousarray(model["PhiX"]), np.ascontiguousarray(model["PhiZ"]),
                  np.ascontiguousarray(model["Fgrid"]), np.ascontiguousarray(model["ftop"]), model["gx"] + dx0,
                  model["gz"], model["w"], g["kc"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"],
                  kern["Zs"], fa, U, Gs, Zs_)
    return dict(U=U, G=Gs, Z=Zs_, fs=FS, inc=inc, fa=fa)


def flow_fixed(rec, kern, model, ps, rise=0.02):
    n = len(rec["U"])
    t = np.arange(n) / FS
    ps_t = ps * np.clip(t / rise, 0, 1)
    inc = np.convolve(ps_t, kern["tl"])[:n] if kern["Zs"] > 0 else 0.5 * ps_t
    U = np.zeros(n)
    _flow_fixed(n, rec["G"], rec["Z"], model["w"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"],
                kern["Zs"], rec["fa"], U)
    return U


def main():
    from prince_voice.onemouth import identify as I
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    import step7_identify as S7
    import step7_folds_fisher as FF
    import step3a_r5 as R5
    t00 = time.time()
    FF._init()
    model, th = FF._W["model"], FF._W["th"]
    M = R5.load("cover08")
    dur, tail = 0.5, 0.25
    rng = np.random.default_rng(7)
    out = {}
    for shA, chg in (("6_ũ", "widths"), ("6_ũ", "size"), ("8_iː", "widths"), ("5_m", "widths"), ("6_ũ", "other_sound"),
                     ("1_ã", "widths")):
        frames = FF._frames_of(shape=shA)
        st, i, row, frm = frames[len(frames) // 2]
        fr, fn = model.T[shA]
        kA = H.kernels(I.build_tract(model.SC, fr, fn, np.array([100.0]), th, shA, None, "exact", sub="tree"), n=1 << 15)
        thB = th.copy(); shB = shA
        if chg == "widths":
            thB.shapes[shA]["c"] = rng.normal(0, 0.3, len(thB.shapes[shA]["c"]))
        elif chg == "size":
            thB.shared["scale"] = float(np.log(1.05))
        else:
            shB = "8_iː"
        frB, fnB = model.T[shB]
        kB = H.kernels(I.build_tract(model.SC, frB, fnB, np.array([100.0]), thB, shB, None, "exact", sub="tree"),
                       n=1 << 15)
        t0 = time.time()
        A = run_record(M, row["ps"], kA, row["stiff"], dur)
        tA = time.time() - t0
        B = run_record(M, row["ps"], kB, row["stiff"], dur)
        t0 = time.time()
        Ub = flow_fixed(A, kB, M, row["ps"])
        tB2 = time.time() - t0
        K = int(frm["k"].max())
        res = {}
        for lab, U in (("A", A["U"]), ("B", B["U"]), ("B_fixed_opening", Ub)):
            m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=FS), tail=tail)
            f0 = FF.precise_f0(U, FS, m["f0"], tail=tail)
            a = FF._amps(U, FS, f0, K, tail=tail)
            fk = np.arange(1, K + 1) * f0
            T = I.build_tract(model.SC, frB, fnB, fk, thB, shB, None, "exact", sub="tree").build()
            Hdb = 20 * np.log10(np.abs(T.voiced()["H_tube"]) + 1e-30)
            res[lab] = dict(f0=f0, flow_db=20 * np.log10(a), sound_db=20 * np.log10(a) + Hdb)
        sig = np.full(K, np.nan); sig[frm["k"] - 1] = frm["sig"]
        ok = np.isfinite(sig)

        def gap(x, y, key):
            d = (res[x][key] - res[y][key]); d = d - d[0]          # relative to the first harmonic (levels are free)
            z = d[ok] / sig[ok]
            return dict(rms_bars=float(np.sqrt(np.mean(z ** 2))), worst_bars=float(np.max(np.abs(z))),
                        rms_db=float(np.sqrt(np.mean(d[ok] ** 2))))
        # pitch: B' has A's pitch (its openings are A's); the flow is compared harmonic by harmonic
        out[f"{shA}_{chg}"] = dict(stretch=st, frame=i, f0=dict(A=res["A"]["f0"], B=res["B"]["f0"],
                                                                B_fixed=res["B_fixed_opening"]["f0"]),
                                   tube_change_A_vs_B=gap("A", "B", "flow_db"),
                                   fixed_opening_Bprime_vs_B=gap("B_fixed_opening", "B", "flow_db"),
                                   seconds=dict(full_pass=round(tA, 2), fixed_opening=round(tB2, 2)))
        print(f"{shA} {chg}:", json.dumps(out[f"{shA}_{chg}"], default=float)[:400], flush=True)
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_fixed_opening.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main()
