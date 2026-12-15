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


def vvtf(name, freqs_hz):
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
        zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2)                    # lips, in units of rho c (theirs, e^{-iwt} form)
        # e^{-i w t}: dp/dn = i k rho c p / Z  ->  K - k^2 M - i k (1/Z) B
        A = (K - k ** 2 * M - 1j * k * (1 / ZWALL) * B[2] - 1j * k * (1 / zl) * B[3]).tocsc()
        rhs = 1j * k * g                                          # unit inward velocity at the glottis (scale drops out)
        p = sla.spsolve(A, rhs)
        out.append(p[ip] / zl)
    out = np.array(out)
    return out, dict(nodes=int(mesh.p.shape[1]), lip_area_mm2=round(area[3], 2), lip_radius_mm=round(R, 3),
                     seconds=round(time.time() - t0))


def peaks(f, mag_db, fmax=5000):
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
        fr = ref[sel, 0][::8]                                       # every 8th of their 0.96 Hz grid: 7.7 Hz steps
        h, info = vvtf(name, np.r_[ref[1, 0], fr])
        h = np.abs(h[1:] / h[0])
        rdb = 20 * np.log10(np.interp(fr, ref[:, 0], ref[:, 1])); odb = 20 * np.log10(h)
        mdb = 20 * np.log10(np.interp(fr, mea[:, 0], mea[:, 1]))
        d = odb - rdb
        pr, po = peaks(fr, rdb), peaks(fr, odb)
        res[name] = dict(info, diff_dB_rms=round(float(np.sqrt(np.mean(d ** 2))), 3),
                         diff_dB_max=round(float(np.abs(d).max()), 3),
                         peaks_theirs_Hz=pr, peaks_ours_Hz=po,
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


if __name__ == "__main__":
    main()
