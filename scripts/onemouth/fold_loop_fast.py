"""The folds' time loop (step7_fast_full._run) with its modal sums laid out for the processor's vector units, and
unrolled by four (the speed audit, docs/ONE_MOUTH_SPEED.md). The same operations in the same order for every value:
the answer is identical to the last bit (checked by step8_speed_audit.py). A candidate for the build; nothing uses it
yet."""
import numpy as np
from numba import njit
from prince_voice.onemouth.folds import solve_glottis, strip_pressures
from prince_voice.onemouth.hybrid import _conv_at


@njit(cache=True)
def run_fast(nsamp, dt, w2, zeta, PXt, PZt, FgT, ftop, gx, gz, w, kc, inc_lung, ru, rd, Ze, Zs, flow, q, qd, out_U, ns, K_):
    nm = w2.shape[0]
    NK = ns * K_
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0u = ru[0]; r0d = rd[0]
    Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    ux = np.zeros(NK); uz = np.zeros(NK); fi = np.zeros(nm)
    om = np.sqrt(w2)
    prf = pr.reshape(NK)
    for n in range(nsamp):
        hu = _conv_at(ru, fu, n)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for m in range(NK):
            ux[m] = 0.0; uz[m] = 0.0
        i = 0
        while i + 4 <= nm:
            q0 = q[i]; q1 = q[i + 1]; q2 = q[i + 2]; q3 = q[i + 3]
            for m in range(NK):
                acc = ux[m]
                acc += PXt[i, m] * q0
                acc += PXt[i + 1, m] * q1
                acc += PXt[i + 2, m] * q2
                acc += PXt[i + 3, m] * q3
                ux[m] = acc
            for m in range(NK):
                acc = uz[m]
                acc += PZt[i, m] * q0
                acc += PZt[i + 1, m] * q1
                acc += PZt[i + 2, m] * q2
                acc += PZt[i + 3, m] * q3
                uz[m] = acc
            i += 4
        while i < nm:
            qi = q[i]
            for m in range(NK):
                ux[m] += PXt[i, m] * qi
            for m in range(NK):
                uz[m] += PZt[i, m] * qi
            i += 1
        for j in range(ns):
            for k in range(K_):
                G[j, k] = 2.0 * (gx[k] + ux[j * K_ + k])
                Zz[j, k] = gz[k] + uz[j * K_ + k]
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
            fi[i] = ftop[i] * psup
        m = 0
        while m + 4 <= NK:
            p0 = prf[m]; p1 = prf[m + 1]; p2 = prf[m + 2]; p3 = prf[m + 3]
            for i in range(nm):
                acc = fi[i]
                acc += FgT[m, i] * p0
                acc += FgT[m + 1, i] * p1
                acc += FgT[m + 2, i] * p2
                acc += FgT[m + 3, i] * p3
                fi[i] = acc
            m += 4
        while m < NK:
            pm = prf[m]
            for i in range(nm):
                fi[i] += FgT[m, i] * pm
            m += 1
        for i in range(nm):
            a = fi[i] - 2.0 * zeta * om[i] * qd[i] - w2[i] * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
    return 0


def layout(M, sel):
    PhiX = np.ascontiguousarray(M["PhiX"][:, :, sel]); PhiZ = np.ascontiguousarray(M["PhiZ"][:, :, sel])
    ns, K_, nm = PhiX.shape
    PXt = np.ascontiguousarray(PhiX.reshape(ns * K_, nm).T); PZt = np.ascontiguousarray(PhiZ.reshape(ns * K_, nm).T)
    FgT = np.ascontiguousarray(np.ascontiguousarray(M["Fgrid"][sel]).reshape(nm, ns * K_).T)
    return PXt, PZt, FgT, ns, K_
