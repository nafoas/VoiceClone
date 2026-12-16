"""The full pass's cost in the game: can a candidate's folds start already singing (from a neighbour's settled
state) and settle on the candidate's own tube in a fraction of the time?

A cold full pass starts the folds at rest and needs ~0.2 s of sound to settle (0.35-0.8 s per frame are run).
In the game, candidates near each other differ a little, so the folds could start from the last candidate's settled
state; only the tube's echoes (which fade within ~40 ms) and the folds' small change need to settle.

The test, per frame (his pitch, Step 3c's r5 settings): tube A settled (cold, 0.5 s); then tube B from A's final
fold state, run W seconds and read over its last part; against tube B cold (0.8 s, read over 0.3 s). In his error
bars, and the pitch.

    python scripts/onemouth/step7_warm_start.py -> analysis/onemouth/step7_warm_start.json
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
from prince_voice.onemouth.folds import FS, solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402

OUT = ROOT / "analysis/onemouth"


@njit(cache=True)
def _run3d_state(nsamp, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow,
                 q, qd, out_U):
    """hybrid._run3d_hybrid line for line (no turbulence), starting from the folds' state (q, qd), updated in place;
    the tube starts silent."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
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


def run(M, ps, kern, stiff, dur, state=None, rise=0.02, zeta=0.06, dx0=0.016):
    from prince_voice.onemouth import folds as F
    n = int(dur * FS)
    t = np.arange(n) / FS
    ps_t = ps * np.clip(t / rise, 0, 1) if state is None else np.full(n, ps)
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"]) ** 2
    nm = len(w2)
    q = np.zeros(nm) if state is None else state[0].copy()
    qd = np.zeros(nm) if state is None else state[1].copy()
    inc = np.convolve(ps_t, kern["tl"])[:n] if kern["Zs"] > 0 else 0.5 * ps_t
    if state is not None:           # the lungs' push already arrived (steady): no new rise through the windpipe
        inc = np.full(n, float(np.sum(kern["tl"])) * ps) if kern["Zs"] > 0 else 0.5 * ps_t
    U = np.zeros(n)
    _run3d_state(n, w2, zeta, np.ascontiguousarray(M["PhiX"]), np.ascontiguousarray(M["PhiZ"]),
                 np.ascontiguousarray(M["Fgrid"]), np.ascontiguousarray(M["ftop"]), M["gx"] + dx0, M["gz"], M["w"],
                 M["g"]["kc"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U)
    return U, (q, qd)


def main():
    from prince_voice.onemouth import identify as I
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    import step7_folds_fisher as FF
    import step3a_r5 as R5
    t00 = time.time()
    FF._init()
    model, th = FF._W["model"], FF._W["th"]
    M = R5.load("cover08")
    rng = np.random.default_rng(7)
    out = {}
    for shA, chg in (("6_ũ", "widths"), ("6_ũ", "size"), ("8_iː", "widths"), ("5_m", "widths"), ("0_n", "widths"),
                     ("2_n", "widths"), ("6_ũ", "other_sound")):
        frames = FF._frames_of(shape=shA)
        st, i, row, frm = frames[len(frames) // 2]
        fr, fn = model.T[shA]
        kA = H.kernels(I.build_tract(model.SC, fr, fn, np.array([100.0]), th, shA, None, "exact", sub="tree"), n=1 << 15)
        thB = th.copy(); shB = shA
        if chg == "widths":
            thB.shapes[shA]["c"] = rng.normal(0, 0.1, len(thB.shapes[shA]["c"]))     # a neighbour: ±0.9 dB
        elif chg == "size":
            thB.shared["scale"] = float(np.log(1.02))
        else:
            shB = "8_iː"
        frB, fnB = model.T[shB]
        kB = H.kernels(I.build_tract(model.SC, frB, fnB, np.array([100.0]), thB, shB, None, "exact", sub="tree"),
                       n=1 << 15)
        K = int(frm["k"].max())
        sig = np.full(K, np.nan); sig[frm["k"] - 1] = frm["sig"]
        ok = np.isfinite(sig)

        def read(U, tail):
            m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=FS), tail=tail)
            if not m.get("osc"):
                return None
            f0 = FF.precise_f0(U, FS, m["f0"], tail=tail)
            return f0, 20 * np.log10(FF._amps(U, FS, f0, K, tail=tail))
        t0 = time.time()
        UB, _ = run(M, row["ps"], kB, row["stiff"], 0.8)
        t_cold = time.time() - t0
        ref = read(UB, 0.3)
        _, stA = run(M, row["ps"], kA, row["stiff"], 0.5)
        rows = {}
        for W_, tail in ((0.08, 0.04), (0.12, 0.06), (0.2, 0.1)):
            t0 = time.time()
            Uw, _ = run(M, row["ps"], kB, row["stiff"], W_, state=stA)
            tw = time.time() - t0
            r = read(Uw, tail)
            if r is None or ref is None:
                rows[f"{W_}s"] = dict(ok=False)
                continue
            d = r[1] - ref[1]; d = d - d[0]
            z = d[ok] / sig[ok]
            rows[f"{W_}s"] = dict(rms_bars=float(np.sqrt(np.mean(z ** 2))), worst_bars=float(np.max(np.abs(z))),
                                  pitch_pct=float(100 * (r[0] / ref[0] - 1)), seconds=round(tw, 2))
        out[f"{shA}_{chg}"] = dict(cold_seconds=round(t_cold, 2), warm=rows)
        print(shA, chg, json.dumps(out[f"{shA}_{chg}"]), flush=True)
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_warm_start.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main()
