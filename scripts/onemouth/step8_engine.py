"""The game's folds engine, made faster without changing its answers (the speed audit, docs/ONE_MOUTH_SPEED.md; Da
Boss 12-24: "as long as it amounts to no reduced quality").

  run(...)        step7_fast_full.run, the same arguments and answers to the last bit, through fold_loop_fast.run_fast
                  (the modal sums laid out for the vector units and unrolled, the additions in the same order). The
                  layout is made once per set of folds and kept with them.
  osc_f0(U, fs, tail)
                  prince_voice.onemouth.folds.measures' "osc" and "f0" by its own code, without the measures the game
                  does not use (jitter, shimmer, the spectrum's slope, NAQ, OQ): the same two answers to the last bit.

  the tube's kernels
                  built with prince_voice.onemouth.calc's chain products compiled, straight through each frequency
                  (calc._run_product_fast: the same products to round-off, 1e-16; about 6x faster).

ENGINE = "fast" (default) or "old" (the previous code, for the checks): env STEP8_ENGINE. The compiled chain
products: env STEP8_FAST_KERNELS (default 1); the compiled pitch: env STEP8_FAST_F0 (default 1).

  precise_f0(U, fs, f0, tail)
                  step7_folds_fisher.precise_f0 compiled: the same golden section on the same misfit, each trial
                  pitch's harmonics by angle addition and its least squares by the normal equations (round-off).
"""
import os

import numpy as np

ENGINE = os.environ.get("STEP8_ENGINE", "fast")
FAST_KERNELS = os.environ.get("STEP8_FAST_KERNELS", "1") == "1"
FAST_F0 = os.environ.get("STEP8_FAST_F0", "1") == "1"


def _set_kernels():
    from prince_voice.onemouth import calc as K
    K.FAST_PRODUCT = FAST_KERNELS and ENGINE != "old"


_set_kernels()


def _layout(M, nmodes):
    """The fast loop's layout of these folds, kept with them. It is kept only for the very arrays it was made from:
    step8_folds.scale_folds copies the folds' dict, and a copy of base folds that already had a layout once carried
    the base size's layout into a rescaled copy (found 12-24 on the fake: mouth 109 stuck at its start)."""
    import fold_loop_fast as FL
    key = ("_layout", nmodes)
    if key not in M or M[key]["src"] is not M["PhiX"] or M[key]["fsrc"] is not M["freqs"]:
        sel = np.argsort(M["freqs"])[:nmodes]
        PXt, PZt, FgT, ns, K_ = FL.layout(M, sel)
        M[key] = dict(sel=sel, PXt=PXt, PZt=PZt, FgT=FgT, ns=ns, K=K_, ftop=np.ascontiguousarray(M["ftop"][sel]),
                      freqs=M["freqs"][sel], src=M["PhiX"], fsrc=M["freqs"])
    return M[key]


def run(M, ps, kern, stiff, dur, fs, nmodes, zeta, dx0, state=None, rise=0.02):
    """step7_fast_full.run (same arguments, same answer)."""
    if ENGINE == "old":
        import step7_fast_full as FFP
        return FFP.run(M, ps, kern, stiff, dur, fs, nmodes, zeta, dx0, state=state, rise=rise)
    import fold_loop_fast as FL
    from prince_voice.onemouth import folds as F
    n = int(dur * fs)
    t = np.arange(n) / fs
    lay = _layout(M, nmodes)
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * lay["freqs"]) ** 2
    q = np.zeros(nmodes) if state is None else state[0].copy()
    qd = np.zeros(nmodes) if state is None else state[1].copy()
    if state is None:
        inc = np.convolve(ps * np.clip(t / rise, 0, 1), kern["tl"])[:n]
    else:
        inc = np.full(n, float(np.sum(kern["tl"])) * ps)
    U = np.zeros(n)
    FL.run_fast(n, 1.0 / fs, w2, zeta, lay["PXt"], lay["PZt"], lay["FgT"], lay["ftop"], M["gx"] + dx0, M["gz"], M["w"],
                M["g"]["kc"], np.ascontiguousarray(inc), kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U,
                lay["ns"], lay["K"])
    return U, (q, qd)


def osc_f0(U, fs, tail):
    """folds.measures(dict(U=U, g=zeros, fs=fs), tail)'s "osc" and "f0": (osc, f0 or None)."""
    from prince_voice.onemouth import folds as F
    if ENGINE == "old":
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=tail)
        return bool(m.get("osc")), m.get("f0")
    n = len(U); a = n - int(tail * fs)
    Us = U[a:]
    U_mean = float(np.mean(Us))
    ac = np.ptp(Us)
    if ac < 0.02 * max(abs(U_mean), 1e-9) or ac < 1e-6:
        return False, None
    T = F.periods(Us, fs)
    if len(T) < 5:
        return False, None
    f0 = float(1 / np.median(T))
    P = int(round(fs / f0)); ncyc = len(Us) // P
    if ncyc < 4:
        return False, None
    ks = np.arange(1, int(min(6000, fs / 2) // f0) + 1)
    if len(ks) < 3:
        return False, None
    return True, f0


def _golden_f0(y, w, t, f0):
    """step7_folds_fisher.precise_f0's golden section on its own misfit, compiled: each trial pitch's 8 harmonics
    by angle addition (not 16 cosines and sines per sample), the weighted least squares by its normal equations
    (a 16 x 16 solve; the harmonics over many cycles are nearly orthogonal), the misfit summed sample by sample.
    The same answer to round-off (checked in step8_speed_check.py)."""
    from numba import njit
    global _GF
    if _GF is None:
        @njit(cache=True)
        def err(y, w, t, f):
            n = len(y); G = np.zeros((16, 16)); b = np.zeros(16); row = np.empty(16)
            tw = 2 * np.pi
            for i in range(n):
                th = tw * (t[i] * f)
                c1 = np.cos(th); s1 = np.sin(th); ck = c1; sk = s1
                for k in range(8):
                    row[k] = ck; row[8 + k] = sk
                    ck, sk = ck * c1 - sk * s1, sk * c1 + ck * s1
                w2 = w[i] * w[i]
                for p in range(16):
                    rp = row[p] * w2
                    b[p] += rp * y[i]
                    for q in range(p, 16):
                        G[p, q] += rp * row[q]
            for p in range(16):
                for q in range(p):
                    G[p, q] = G[q, p]
            c = np.linalg.solve(G, b)
            e = 0.0
            for i in range(n):
                th = tw * (t[i] * f)
                c1 = np.cos(th); s1 = np.sin(th); ck = c1; sk = s1; m = 0.0
                for k in range(8):
                    m += c[k] * ck + c[8 + k] * sk
                    ck, sk = ck * c1 - sk * s1, sk * c1 + ck * s1
                e += (m - y[i]) ** 2 * w[i]
            return e

        @njit(cache=True)
        def golden(y, w, t, f0):
            a, b = f0 * 0.997, f0 * 1.003
            g = (np.sqrt(5.0) - 1) / 2
            c, d = b - g * (b - a), a + g * (b - a)
            fc, fd = err(y, w, t, c), err(y, w, t, d)
            for _ in range(28):
                if fc < fd:
                    b, d, fd = d, c, fc; c = b - g * (b - a); fc = err(y, w, t, c)
                else:
                    a, c, fc = c, d, fd; d = a + g * (b - a); fd = err(y, w, t, d)
            return 0.5 * (a + b)
        _GF = golden
    return _GF(y, w, t, f0)


_GF = None


def precise_f0(U, fs, f0, tail=0.12):
    """step7_folds_fisher.precise_f0 (same arguments; the same pitch to round-off)."""
    import step7_folds_fisher as FF
    if ENGINE == "old" or not FAST_F0:
        return FF.precise_f0(U, fs, f0, tail=tail)
    y = np.asarray(U[-int(tail * fs):], float)
    y = np.convolve(y, np.ones(4) / 4, "valid")[::4]; y = y - y.mean()
    t = np.arange(len(y)) / (fs / 4); w = np.hanning(len(y))
    return float(_golden_f0(np.ascontiguousarray(y), np.ascontiguousarray(w), t, float(f0)))
