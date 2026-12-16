"""The folds' flow through a given opening, solved at the harmonics (harmonic balance): a fast pass with the physics.

step7_fixed_opening showed that the tube changes the folds' pulse mainly through the flow (the same opening passes a
different flow against a different tube), and much less through the folds' own motion. So a candidate mouth can be
judged with an opening the folds really make, and the flow solved exactly against that candidate's own tube.

The time-domain flow solve (one sample at a time against the tube's echoes) costs as much as the full pass. Here the
same equations are solved for one steady period at once:
- the opening over one period (the strips' gaps and heights, as r5 makes them) at N phases;
- the tube as its impedances at the harmonics, from the calculator, exactly as the full pass's reflection kernels
  see them (the same 20-30 kHz window), and the lungs' push through the windpipe;
- the flow law of every strip (folds.strip_law, the full pass's own);
- solved by Newton's method on the N flow values: U = g(opening, P_lungs - Z * U).

Checks (`step7_harmonic_balance.json`):
- exact: the full pass's own opening on a tube, solved here, against that full pass's flow (should agree to well
  under an error bar);
- fast pass: tube A's opening on tube B, against the full pass on tube B (the cost of not moving the folds).

    python scripts/onemouth/step7_harmonic_balance.py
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
from prince_voice.onemouth.folds import FS, strip_law  # noqa: E402

OUT = ROOT / "analysis/onemouth"


@njit(cache=True)
def laws_of(Gp, Zp, w, k_l, k_ex, t_visc, ks):
    """Each phase's strips: the flow law's a, b (a = b = 0: closed)."""
    N, ns, K_ = Gp.shape
    A = np.zeros((N, ns)); B = np.zeros((N, ns)); tmp = np.zeros(7)
    for m in range(N):
        for j in range(ns):
            z = Zp[m, j].copy()
            for k in range(1, K_):
                if z[k] < z[k - 1]:
                    z[k] = z[k - 1]
            strip_law(Gp[m, j], z, w, k_l, k_ex, t_visc, ks, tmp)
            A[m, j] = tmp[0]; B[m, j] = tmp[1]
    return A, B


def g_and_slope(dp, A, B):
    """Total flow at each phase for push dp, and its slope dU/ddp (strips in parallel; law dp = a U^2 + b U)."""
    s = np.sign(dp)[:, None]; q = np.abs(dp)[:, None]
    openm = (A > 0) | (B > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        Uq = np.where(A > 0, (-B + np.sqrt(B * B + 4 * A * q)) / (2 * np.where(A > 0, A, 1)),
                      np.where(B > 0, q / np.where(B > 0, B, 1), 0.0))
        Uq = np.where(openm, Uq, 0.0)
        sl = np.where(openm, 1.0 / (2 * A * Uq + B), 0.0)
    sl = np.where(np.isfinite(sl), sl, 0.0)
    return (s * Uq).sum(1), sl.sum(1)


def opening_period(rec, f0, N, tail_periods=1):
    """The recorded opening (G, Z per sample) over the last whole period, at N equal phases."""
    n = rec["G"].shape[0]
    T = FS / f0
    t = (n - 1) - T * tail_periods + np.arange(N) * T / N
    i0 = np.floor(t).astype(int); fr = (t - i0)[:, None, None]
    Gp = rec["G"][i0] * (1 - fr) + rec["G"][i0 + 1] * fr
    Zp = rec["Z"][i0] * (1 - fr) + rec["Z"][i0 + 1] * fr
    return Gp, Zp


def tube_terms(tract, f0, N, ps):
    """The tube at the harmonics as the full pass sees it: Z_above, Z_below (from the windowed reflectances), and
    the steady push the lungs deliver at the glottis."""
    from prince_voice.onemouth import calc as K
    from prince_voice.onemouth.hybrid import _window
    from prince_voice.onemouth.folds import RHO, C
    kk = np.arange(N // 2 + 1)
    f = np.maximum(kk * f0, 1.0)
    t = K.Tract(tract.tube, f, sub=tract.sub, Zg=None, mode=tract.mode, losses=tract.losses, head=tract.head).build()
    r = t.voiced()
    win = _window(f)
    Ze = RHO * C / float(max(np.asarray(tract.tube.A)[0], 1e-4))
    Ru = (r["Z_above"] - Ze) / (r["Z_above"] + Ze) * win
    Za = Ze * (1 + Ru) / (1 - Ru)
    sub = tract.sub
    Zs = RHO * C / float(max(np.asarray(sub.A)[0], 1e-4))
    Rd = (r["Z_below"] - Zs) / (r["Z_below"] + Zs) * win
    Zb = Zs * (1 + Rd) / (1 - Rd)
    b = K.Builder(2 * np.pi * np.array([1.0]), "exact", tract.losses)
    M00, M01, M10, M11 = b.chain(sub)
    Zl = b.end_impedance(sub)
    UoP = -(M00 + Zs * M10) / (M01 + Zs * M11)
    Pl = 1.0 / (1.0 - Zl * UoP)
    Tl = (M00 * Pl + M01 * UoP * Pl)[0]
    P0 = float(np.real(2 * Tl * ps / (1 - Rd[0])))
    Zt = Za + Zb
    Zt[0] = Zt[0].real
    if N % 2 == 0:
        Zt[-1] = Zt[-1].real
    return Zt, P0, r["H_tube"]


def solve(A, B, Zt, P0, tol=1e-10, itmax=60):
    """Newton on U (N phases): F(U) = U - g(P0 - Z*U) = 0."""
    N = A.shape[0]
    c = np.fft.irfft(Zt, N)                     # the convolution kernel of Z over one period
    Cm = np.array([np.roll(c, m) for m in range(N)]).T      # Cm[:, m] = c shifted by m: (C U)[i] = sum_m c[i-m] U[m]
    U = g_and_slope(np.full(N, P0), A, B)[0] * 0.5
    for it in range(itmax):
        dp = P0 - Cm @ U
        g, sl = g_and_slope(dp, A, B)
        F = U - g
        nf = np.max(np.abs(F))
        if nf < tol * max(np.max(np.abs(U)), 1e-12):
            return U, it, nf
        Jm = np.eye(N) + sl[:, None] * Cm
        dU = np.linalg.solve(Jm, -F)
        lam = 1.0
        for _ in range(20):
            U2 = U + lam * dU
            g2, _ = g_and_slope(P0 - Cm @ U2, A, B)
            if np.max(np.abs(U2 - g2)) < nf:
                break
            lam *= 0.5
        U = U2
    return U, itmax, nf


def harmonics_of_period(U, K):
    S = np.fft.rfft(U) / len(U) * 2
    return np.abs(S[1:K + 1])


def main():
    from prince_voice.onemouth import identify as I
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    import step7_folds_fisher as FF
    import step7_fixed_opening as FO
    import step3a_r5 as R5
    t00 = time.time()
    FF._init()
    model, th = FF._W["model"], FF._W["th"]
    M = R5.load("cover08")
    fl = dict(F.FLOW)
    dur, tail = 0.5, 0.25
    rng = np.random.default_rng(7)          # the same changed tubes as step7_fixed_opening
    out = {}
    for shA, chg in (("6_ũ", "widths"), ("6_ũ", "size"), ("8_iː", "widths"), ("5_m", "widths"),
                     ("6_ũ", "other_sound"), ("2_n", "widths"), ("0_n", "widths")):
        frames = FF._frames_of(shape=shA)
        st, i, row, frm = frames[len(frames) // 2]
        fr, fn = model.T[shA]
        TA = I.build_tract(model.SC, fr, fn, np.array([100.0]), th, shA, None, "exact", sub="tree")
        kA = H.kernels(TA, n=1 << 15)
        thB = th.copy(); shB = shA
        if chg == "widths":
            thB.shapes[shA]["c"] = rng.normal(0, 0.3, len(thB.shapes[shA]["c"]))
        elif chg == "size":
            thB.shared["scale"] = float(np.log(1.05))
        else:
            shB = "8_iː"
        frB, fnB = model.T[shB]
        TB = I.build_tract(model.SC, frB, fnB, np.array([100.0]), thB, shB, None, "exact", sub="tree")
        kB = H.kernels(TB, n=1 << 15)
        A_ = FO.run_record(M, row["ps"], kA, row["stiff"], dur)
        B_ = FO.run_record(M, row["ps"], kB, row["stiff"], dur)
        K = int(frm["k"].max())
        res = {}
        for lab, rec in (("A", A_), ("B", B_)):
            m = F.measures(dict(U=rec["U"], g=np.zeros((len(rec["U"]), 2)), fs=FS), tail=tail)
            f0 = FF.precise_f0(rec["U"], FS, m["f0"], tail=tail)
            res[lab] = dict(f0=f0, flow=FF._amps(rec["U"], FS, f0, K, tail=tail), mean=float(rec["U"][-int(tail * FS):].mean()))
        N = 512
        hb = {}
        for lab, rec, f0 in (("B_own_opening", B_, res["B"]["f0"]), ("B_from_A_opening", A_, res["A"]["f0"])):
            t0 = time.time()
            Gp, Zp = opening_period(rec, f0, N)
            Aw, Bw = laws_of(np.ascontiguousarray(Gp), np.ascontiguousarray(Zp), M["w"], fl["k_l"], fl["k_ex"],
                             fl["t_visc"], fl["ks"])
            t1 = time.time()
            Zt, P0, _ = tube_terms(TB, f0, N, row["ps"])
            t2 = time.time()
            U, its, nf = solve(Aw, Bw, Zt, P0)
            t3 = time.time()
            hb[lab] = dict(f0=f0, flow=harmonics_of_period(U, K), mean=float(U.mean()), newton_steps=its, residual=nf,
                           seconds=dict(laws=round(t1 - t0, 3), tube=round(t2 - t1, 3), solve=round(t3 - t2, 3)))
        sig = np.full(K, np.nan); sig[frm["k"] - 1] = frm["sig"]
        ok = np.isfinite(sig)

        def gap(a, b):
            d = 20 * np.log10(a / b); d = d - d[0]
            z = d[ok] / sig[ok]
            return dict(rms_bars=float(np.sqrt(np.mean(z ** 2))), worst_bars=float(np.max(np.abs(z))),
                        rms_db=float(np.sqrt(np.mean(d[ok] ** 2))))
        row_out = dict(stretch=st, frame=i,
                       exact_check_B_own_opening_vs_full_B=gap(hb["B_own_opening"]["flow"], res["B"]["flow"]),
                       fast_pass_A_opening_vs_full_B=gap(hb["B_from_A_opening"]["flow"], res["B"]["flow"]),
                       tube_change_full_A_vs_full_B=gap(res["A"]["flow"], res["B"]["flow"]),
                       mean_flow=dict(full_B=res["B"]["mean"], hb_own=hb["B_own_opening"]["mean"],
                                      hb_from_A=hb["B_from_A_opening"]["mean"]),
                       newton=dict(own=[hb["B_own_opening"]["newton_steps"], hb["B_own_opening"]["residual"]],
                                   from_A=[hb["B_from_A_opening"]["newton_steps"], hb["B_from_A_opening"]["residual"]]),
                       seconds=hb["B_from_A_opening"]["seconds"])
        out[f"{shA}_{chg}"] = row_out
        print(f"{shA} {chg}:", json.dumps({k: v for k, v in row_out.items() if k not in ("stretch", "frame")},
                                          default=float), flush=True)
    out["seconds"] = round(time.time() - t00)
    (OUT / "step7_harmonic_balance.json").write_text(json.dumps(out, indent=1, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main()
