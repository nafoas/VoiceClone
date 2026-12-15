"""One mouth Step 3g, part 1: our 3D acoustics solver must reproduce the Dresden Vocal Tract Dataset's published
answers on its scanned tracts (Fleischer et al.). Same mesh, same equations, same boundary values as theirs:
- Helmholtz equation in the tract's air (P1 tetrahedra, the dataset's own mesh, in mm);
- the walls: a real impedance of 500 rho c (Fleischer et al. 2018);
- the lip opening: the impedance that absorbs a spherical wave of the opening's radius (a = sqrt(A_lips / 2 pi));
- the glottis: a unit air velocity inward;
- the answer: the volume velocity at the lips (pressure over impedance at the lip opening's centre), over its value
  at the lowest frequency.
Their code was read as a description only and not run. Our solver is scikit-fem, written here.

    python scripts/onemouth/step3g_dvtd.py -> analysis/onemouth/step3g_dvtd.json, step3g_dvtd.png
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
import scipy.sparse.linalg as sla

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "out/onemouth/data/dvtd/subject-1"
OUT = ROOT / "analysis/onemouth"
C_M, RHO = 345.0, 1.18          # their values (m/s, kg/m^3); lengths in mm and frequencies in kHz, as theirs
ZWALL = 500.0                   # in units of rho c
LIP_POINT = {"s1-01-bahn-tense-a": [6.92944, 40.2907, -21.2785],          # their lip-centre points (mm)
             "s1-03-tiere-tense-i": [-0.0863281, 127.278, -7.63973],
             "s1-05-bude-tense-u": [-0.161012, 132.425, -12.7681]}


def load(name):
    import meshio
    import skfem as fe
    m = meshio.read(str(DATA / name / f"{name}-fem.msh"))
    tets = next(c.data for c in m.cells if c.type == "tetra")
    tris = next(c.data for c in m.cells if c.type == "triangle")
    tag = next(d for c, d in zip(m.cells, m.cell_data["gmsh:physical"]) if c.type == "triangle")
    mesh = fe.MeshTet(m.points.T.copy(), tets.T.copy())
    return mesh, tris, tag


def assemble(mesh, tris, tag):
    import skfem as fe
    from skfem.helpers import dot, grad
    import scipy.sparse as sp
    basis = fe.Basis(mesh, fe.ElementTetP1())

    @fe.BilinearForm
    def stiff(u, v, w):
        return dot(grad(u), grad(v))

    @fe.BilinearForm
    def mass(u, v, w):
        return u * v
    K = stiff.assemble(basis); M = mass.assemble(basis)
    # boundary mass matrices per tag (P1 triangles: exact local mass matrix area/12 * [2 1 1; 1 2 1; 1 1 2])
    P = mesh.p.T
    n = P.shape[0]
    B = {}
    loc = np.array([[2, 1, 1], [1, 2, 1], [1, 1, 2]]) / 12.0
    area = {}
    for t in (1, 2, 3):
        T = tris[tag == t]
        a = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
        rows = np.repeat(T, 3, axis=1).ravel(); cols = np.tile(T, (1, 3)).ravel()
        vals = (a[:, None, None] * loc[None]).reshape(len(T), 9).ravel()
        B[t] = sp.csr_matrix((vals, (rows, cols)), shape=(n, n))
        area[t] = float(a.sum())
    load_glottis = np.asarray(B[1] @ np.ones(n)).ravel()      # integral of the test function over the glottis
    return K, M, B, area, load_glottis


def vvtf(name, freqs_hz, modal=True, fmodes=14000.0, nmodes=160):
    """modal=True: the same equations solved by modal superposition (the cavity's own modes up to fmodes, with the
    wall and lip impedances coupled in the reduced system: exact for those modes). modal=False: a direct solve per
    frequency (slow on 61k nodes)."""
    if modal:
        return _vvtf_modal(name, freqs_hz, fmodes, nmodes)
    mesh, tris, tag = load(name)
    K, M, B, area, g = assemble(mesh, tris, tag)
    R = np.sqrt(area[3] / (2 * np.pi))                          # their lip radius (mm)
    pt = np.array(LIP_POINT[name])
    ip = int(np.argmin(np.linalg.norm(mesh.p.T - pt[None, :], axis=1)))
    out = []
    t0 = time.time()
    for f in freqs_hz:
        k = 2 * np.pi * (f / 1000.0) / C_M                        # 1/mm
        ka = k * R
        zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2)                    # lips, in units of rho c (their wedge impedance)
        # e^{+jwt} (theirs): dp/dn = -j k rho c p / Z on an impedance boundary  ->  K - k^2 M + j k (rho c / Z) B
        A = (K - k ** 2 * M + 1j * k * (1 / ZWALL) * B[2] + 1j * k * (1 / zl) * B[3]).tocsc()
        rhs = 1j * k * g                                          # unit inward velocity at the glottis (scale drops out)
        p = sla.spsolve(A, rhs)
        out.append(p[ip] / zl)
    out = np.array(out)
    return out, dict(nodes=int(mesh.p.shape[1]), lip_area_mm2=round(area[3], 2), lip_radius_mm=round(R, 3),
                     seconds=round(time.time() - t0))


def _vvtf_modal(name, freqs_hz, fmodes, nmodes):
    from scipy.sparse.linalg import eigsh
    mesh, tris, tag = load(name)
    K, M, B, area, g = assemble(mesh, tris, tag)
    R = np.sqrt(area[3] / (2 * np.pi))
    pt = np.array(LIP_POINT[name])
    ip = int(np.argmin(np.linalg.norm(mesh.p.T - pt[None, :], axis=1)))
    t0 = time.time()
    lam, Phi = eigsh(K.tocsc(), k=nmodes, M=M.tocsc(), sigma=-1e-5, which="LM")
    o = np.argsort(lam); lam, Phi = lam[o], Phi[:, o]
    kmax2 = (2 * np.pi * (fmodes / 1000.0) / C_M) ** 2
    if lam.max() < kmax2:
        print(f"  warning: {nmodes} modes reach only {np.sqrt(lam.max()) * C_M / 2 / np.pi * 1000:.0f} Hz", flush=True)
    Bw = Phi.T @ (B[2] @ Phi); Bl = Phi.T @ (B[3] @ Phi); gr = Phi.T @ g; pr = Phi[ip]
    out = []
    for f in freqs_hz:
        k = 2 * np.pi * (f / 1000.0) / C_M
        ka = k * R
        zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2)
        A = np.diag(lam - k ** 2) + 1j * k * (1 / ZWALL) * Bw + 1j * k * (1 / zl) * Bl
        a = np.linalg.solve(A, 1j * k * gr)
        out.append((pr @ a) / zl)
    return np.array(out), dict(nodes=int(mesh.p.shape[1]), lip_area_mm2=round(area[3], 2), lip_radius_mm=round(R, 3),
                               modes=int(nmodes), top_mode_Hz=round(float(np.sqrt(lam.max()) * C_M / 2 / np.pi * 1000)),
                               seconds=round(time.time() - t0))


def peaks(f, mag_db, fmax=8000):
    i = np.where((mag_db[1:-1] > mag_db[:-2]) & (mag_db[1:-1] > mag_db[2:]) & (f[1:-1] < fmax))[0] + 1
    return [round(float(f[j]), 1) for j in i]


def main():
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    res = {}
    names = list(LIP_POINT)
    fig, axs = plt.subplots(len(names), 1, figsize=(8, 8), sharex=True)
    for ax, name in zip(axs, names):
        ref = np.loadtxt(DATA / name / f"{name}-vvtf-calculated.txt")
        mea = np.loadtxt(DATA / name / f"{name}-vvtf-measured.txt", skiprows=1)
        sel = (ref[:, 0] >= 40) & (ref[:, 0] <= 8000)
        fr = np.arange(50.0, 8000.1, 10.0)                          # a 10 Hz grid
        h, info = vvtf(name, np.r_[ref[1, 0], fr])
        h = np.abs(h[1:] / h[0])
        np.savez(ROOT / f"out/onemouth/step3g_{name}.npz", f=fr, h3=h)
        rdb = 20 * np.log10(np.interp(fr, ref[:, 0], ref[:, 1])); odb = 20 * np.log10(h)
        mdb = 20 * np.log10(np.interp(fr, mea[:, 0], mea[:, 1]))
        d = odb - rdb
        pr, po = peaks(fr, rdb), peaks(fr, odb)
        res[name] = dict(info, diff_dB_rms=round(float(np.sqrt(np.mean(d ** 2))), 3),
                         diff_dB_max=round(float(np.abs(d).max()), 3),
                         peaks_theirs_Hz=pr, peaks_ours_Hz=po,
                         peak_shift_Hz_max=(max(min(abs(a - b) for b in po) for a in pr) if pr and po else None),
                         ours_vs_measured_rms_dB=round(float(np.sqrt(np.mean((odb - mdb) ** 2))), 2))
        print(name, res[name], flush=True)
        ax.plot(fr / 1000, mdb, color="#c9c9c9", lw=1.0, label="measured (their 3D-printed tract)")
        ax.plot(fr / 1000, rdb, color="#1f2a37", lw=2.2, label="their 3D solver (published)")
        ax.plot(fr / 1000, odb, color="#e07a3f", lw=1.0, ls="--", label="our 3D solver")
        ax.set_ylabel("dB"); ax.set_title(name, fontsize=9); ax.grid(alpha=0.25)
    axs[0].legend(fontsize=8); axs[-1].set_xlabel("frequency (kHz)")
    fig.suptitle("Our 3D acoustics solver against the Dresden dataset's published answers", fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "step3g_dvtd.png", dpi=130)
    (OUT / "step3g_dvtd.json").write_text(json.dumps(res, indent=1))




# ---------------------------------------------------------------- part 2: 1D slices against 3D, at his size
def area_function(name, nbins=48):
    """The tract's 1D area function by the potential-flow method (exact at low frequency: the same volume and the
    same flow resistance per slice): solve Laplace with phi 0 at the glottis, 1 at the lips; slice by phi.
    Returns slice lengths (mm), areas (mm^2), wall area per slice (mm^2)."""
    import skfem as fe
    mesh, tris, tag = load(name)
    K, M, B, area, g = assemble(mesh, tris, tag)
    n = mesh.p.shape[1]
    glot = np.unique(tris[tag == 1]); lips = np.unique(tris[tag == 3])
    D = np.r_[glot, lips]
    x = np.zeros(n); x[lips] = 1.0
    phi = fe.solve(*fe.condense(K, np.zeros(n), x=x, D=D))
    P = mesh.p.T; T = mesh.t.T
    v0 = P[T[:, 0]]
    J = np.stack([P[T[:, 1]] - v0, P[T[:, 2]] - v0, P[T[:, 3]] - v0], axis=1)     # (E, 3, 3) rows = edges
    vol = np.abs(np.linalg.det(J)) / 6
    dphi = np.stack([phi[T[:, 1]] - phi[T[:, 0]], phi[T[:, 2]] - phi[T[:, 0]], phi[T[:, 3]] - phi[T[:, 0]]], axis=1)
    grad = np.linalg.solve(J, dphi[..., None])[..., 0]
    I = float(np.sum(vol * np.sum(grad ** 2, axis=1)))          # total "current" for a unit potential drop
    pm = phi[T].mean(axis=1)
    edges = np.linspace(0, 1, nbins + 1)
    b = np.clip(np.digitize(pm, edges) - 1, 0, nbins - 1)
    Vb = np.bincount(b, weights=vol, minlength=nbins)
    Cb = np.bincount(b, weights=vol * np.sum(grad ** 2, axis=1), minlength=nbins)   # = I * dphi_b, exactly
    # per slice: volume V = A dl, and its share of the current C = I^2 dl / A (resistance dl/A = dphi/I, C = I dphi)
    A = np.sqrt(Vb / (Cb / I ** 2))
    L = np.sqrt(Vb * (Cb / I ** 2))
    W = tris[tag == 2]
    wa = 0.5 * np.linalg.norm(np.cross(P[W[:, 1]] - P[W[:, 0]], P[W[:, 2]] - P[W[:, 0]]), axis=1)
    wb = np.clip(np.digitize(phi[W].mean(axis=1), edges) - 1, 0, nbins - 1)
    S = np.bincount(wb, weights=wa, minlength=nbins)
    return L, A, S, area


def vvtf_1d(L, A, S, lip_area, freqs_hz):
    """Plane waves through the slices (lossless air), the same wall impedance (500 rho c, on each slice's wall area)
    and the same lip impedance as the 3D model. Volume velocity at the lips over the glottis's, normalised at the
    lowest frequency."""
    R = np.sqrt(lip_area / (2 * np.pi))
    out = []
    for f in freqs_hz:
        k = 2 * np.pi * (f / 1000.0) / C_M
        Kc = np.eye(2, dtype=complex)
        for l, a, s in zip(L, A, S):
            # a short tube (plane waves) with a shunt wall admittance: [p;U] in rho c units
            ch, sh = np.cos(k * l), np.sin(k * l)
            T = np.array([[ch, 1j * sh / a], [1j * a * sh, ch]])
            Y = 1j * 0.0 + s / ZWALL                              # wall: U = p * area / Z
            Kc = Kc @ T @ np.array([[1, 0], [Y, 1]])
        ka = k * R
        zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2) / lip_area       # acoustic impedance at the lips
        # [p_g; U_g] = Kc [p_l; U_l], p_l = zl U_l
        Ug = Kc[1, 0] * zl + Kc[1, 1]
        out.append(1.0 / Ug)
    return np.array(out)


def part2():
    import step2_engine_grain as S2
    ebm, ebv = S2.errbar_curve()
    res = {}
    for name in LIP_POINT:
        z = np.load(ROOT / f"out/onemouth/step3g_{name}.npz")
        fr, h3 = z["f"], z["h3"]
        L, A, S, area = area_function(name)
        h1 = np.abs(vvtf_1d(L, A, S, area[3], np.r_[1.0, fr]))
        h1 = h1[1:] / h1[0]
        d = 20 * np.log10(h1) - 20 * np.log10(h3)
        out = dict(length_mm=round(float(L.sum()), 1), volume_mm3=round(float(np.sum(L * A)), 0))
        for s in (0.5, 0.6, 0.7, 0.8):
            fh = fr / s                                            # the same tract at his size s
            sel = (fh >= 100) & (fh <= 8000)
            b = np.abs(d[sel]) / np.interp(fh[sel], ebm, ebv)
            out[f"size_{s}"] = dict(worst_bars=round(float(b.max()), 2), share_beyond_1=round(float(np.mean(b > 1)), 3),
                                    first_beyond_Hz=(round(float(fh[sel][np.argmax(b > 1)])) if np.any(b > 1) else None))
        out["human_size"] = dict(max_dB_below_4kHz=round(float(np.abs(d[fr <= 4000]).max()), 2),
                                 max_dB_4_8kHz=round(float(np.abs(d[(fr > 4000) & (fr <= 8000)]).max()), 2))
        res[name] = out
        print(name, out, flush=True)
    (OUT / "step3g_1d_vs_3d.json").write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    {"main": main, "part2": part2}[sys.argv[1] if len(sys.argv) > 1 else "main"]()
