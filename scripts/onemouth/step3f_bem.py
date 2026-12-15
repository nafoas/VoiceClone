"""One mouth Step 3f, the 3D rung: his head as a rigid body, solved in 3D (boundary elements, bempp-cl), the mouth a
small vibrating patch on it. Checked first on the sphere against the textbook series; then a rabbit-shaped stand-in
head (a long, round head, a snout, two upright ears) against the sphere of the same volume.

The head shape is a STAND-IN: no scan of Prince's head exists yet (Da Boss's own 3D model will replace it).
The question it answers: does a head shape beyond a sphere change the sound leaving him by more than 1 error bar?

    python scripts/onemouth/step3f_bem.py check     # sphere: 3D against the series
    python scripts/onemouth/step3f_bem.py rabbit    # stand-in rabbit head against the sphere
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from scipy.special import eval_legendre, spherical_jn, spherical_yn

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step2_engine_grain as S2  # noqa: E402

C = 35000.0
OUT = ROOT / "analysis/onemouth"
MESHDIR = ROOT / "out/onemouth/head"
R0, R1 = 0.25, 0.40      # mouth patch: full motion inside R0 cm, tapering to none at R1 cm


def taper(d):
    return np.where(d < R0, 1.0, np.where(d < R1, 0.5 * (1 + np.cos(np.pi * (d - R0) / (R1 - R0))), 0.0))


def mesh(kind, h=0.32, hm=0.08):
    """Surface mesh (gmsh, OCC). The mouth is at the front (+x), on the head's surface; returns (file, mouth point)."""
    import gmsh
    MESHDIR.mkdir(parents=True, exist_ok=True)
    fn = MESHDIR / f"{kind}.msh"
    gmsh.initialize(); gmsh.option.setNumber("General.Verbosity", 1)
    gmsh.model.add(kind); occ = gmsh.model.occ
    if kind == "sphere":
        occ.addSphere(0, 0, 0, 2.25); mouth = (2.25, 0.0, 0.0)
    else:
        # stand-in rabbit head (cm): a long round head, a snout below the front, two upright ears behind the top
        h1 = occ.addSphere(0, 0, 0, 1.0); occ.dilate([(3, h1)], 0, 0, 0, 2.7, 2.1, 2.1)
        s1 = occ.addSphere(2.0, 0, -0.7, 1.0); occ.dilate([(3, s1)], 2.0, 0, -0.7, 1.3, 1.1, 1.0)
        e1 = occ.addSphere(-0.6, 0.9, 2.4, 1.0); occ.dilate([(3, e1)], -0.6, 0.9, 2.4, 1.0, 0.35, 3.0)
        e2 = occ.addSphere(-0.6, -0.9, 2.4, 1.0); occ.dilate([(3, e2)], -0.6, -0.9, 2.4, 1.0, 0.35, 3.0)
        occ.fuse([(3, h1)], [(3, s1), (3, e1), (3, e2)])
        mouth = None
    occ.synchronize()
    if mouth is None:   # the mouth: the front-most point of the snout's underside, found on the surface
        occ.synchronize()
        gmsh.model.mesh.setSize(gmsh.model.getEntities(0), h)
        gmsh.option.setNumber("Mesh.MeshSizeMax", h); gmsh.model.mesh.generate(2)
        _, xyz, _ = gmsh.model.mesh.getNodes(); xyz = xyz.reshape(-1, 3)
        cand = xyz[(np.abs(xyz[:, 1]) < 0.2) & (xyz[:, 2] < -0.9)]
        mouth = tuple(cand[np.argmax(cand[:, 0])])
        gmsh.model.mesh.clear()
    f = gmsh.model.mesh.field
    f.add("MathEval", 1)
    f.setString(1, "F", "Sqrt((x-(%.6f))^2+(y-(%.6f))^2+(z-(%.6f))^2)" % tuple(float(v) for v in mouth))
    f.add("Threshold", 2); f.setNumber(2, "InField", 1)
    for k, v in dict(SizeMin=hm, SizeMax=h, DistMin=R1, DistMax=2.0).items():
        f.setNumber(2, k, v)
    f.setAsBackgroundMesh(2)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0); gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.model.mesh.generate(2)
    gmsh.option.setNumber("Mesh.MshFileVersion", 2.2); gmsh.write(str(fn)); gmsh.finalize()
    return fn, np.array(mouth)


def solve(fn, mouth, freqs, dirs):
    """Far-field pressure pattern of the mouth patch on the rigid head (Burton-Miller, P1). Cached in MESHDIR."""
    cache = fn.with_suffix(".npz")
    if cache.exists():
        z = np.load(cache)
        if np.allclose(z["freqs"], freqs) and np.allclose(z["dirs"], dirs):
            return z["out"], int(z["ne"])
    out, ne = _solve(fn, mouth, freqs, dirs)
    np.savez(cache, out=out, ne=ne, freqs=freqs, dirs=dirs)
    return out, ne


def _solve(fn, mouth, freqs, dirs):
    import bempp_cl.api as bp
    grid = bp.import_grid(str(fn))
    space = bp.function_space(grid, "P", 1)
    v = grid.vertices.T
    d = np.linalg.norm(v - mouth[None, :], axis=1)
    lam_coef = -taper(d)          # outward normal velocity 1 on the mouth patch -> dp/dn = i w rho v (constant dropped)
    lam = bp.GridFunction(space, coefficients=lam_coef.astype(complex))
    I = bp.operators.boundary.sparse.identity(space, space, space)
    out = np.zeros((len(freqs), dirs.shape[1]), complex)
    for i, fr in enumerate(freqs):
        k = 2 * np.pi * fr / C
        eta = 1j / k
        K = bp.operators.boundary.helmholtz.double_layer(space, space, space, k)
        V = bp.operators.boundary.helmholtz.single_layer(space, space, space, k)
        W = bp.operators.boundary.helmholtz.hypersingular(space, space, space, k)
        Kp = bp.operators.boundary.helmholtz.adjoint_double_layer(space, space, space, k)
        lhs = 0.5 * I - K - eta * W
        rhs = (-V - eta * (-0.5 * I - Kp)) * lam
        u, info = bp.linalg.gmres(lhs, rhs, tol=1e-6)
        D = bp.operators.far_field.helmholtz.double_layer(space, dirs, k)
        S = bp.operators.far_field.helmholtz.single_layer(space, dirs, k)
        out[i] = (D * u - S * lam).ravel()
    return out, grid.number_of_elements


def series_cap(freqs, a, th_deg, nmax=60):
    """Far field of the same tapered cap on a sphere (textbook series), up to a constant."""
    x = np.linspace(0, np.pi, 20001)
    vt = taper(a * x)
    th = np.radians(np.atleast_1d(th_deg))
    res = np.zeros((len(freqs), len(th)), complex)
    k = 2 * np.pi * np.asarray(freqs) / C
    for n in range(nmax):
        vn = (2 * n + 1) / 2 * np.trapezoid(vt * eval_legendre(n, np.cos(x)) * np.sin(x), x)
        hp = spherical_jn(n, k * a, True) + 1j * spherical_yn(n, k * a, True)
        res += ((-1j) ** (n + 1) * vn / (k ** 2 * hp))[:, None] * eval_legendre(n, np.cos(th))[None, :]
    return res


def directions(angles, elev=0.0):
    """Unit vectors at `angles` degrees off straight ahead (+x), turning sideways (towards +y)."""
    a = np.radians(np.asarray(angles, float))
    return np.vstack([np.cos(a), np.sin(a), np.zeros_like(a)])


def bars(x_db, f):
    ebm, ebv = S2.errbar_curve(); eb = np.interp(f, ebm, ebv)
    band = (f >= 100) & (f <= 8000)
    return np.abs(x_db[band]) / eb[band]


def align(x_db, f):
    low = (f >= 100) & (f <= 2000)
    return x_db - np.median(x_db[low])


def main(mode):
    freqs = np.geomspace(150, 8000, 26)
    angles = [0, 30, 60, 90]
    dirs = directions(angles)
    res = {}
    t0 = time.time()
    fn, mouth = mesh("sphere") if not (MESHDIR / "sphere.npz").exists() else (MESHDIR / "sphere.msh", np.array([2.25, 0, 0]))
    pb, ne = solve(fn, mouth, freqs, dirs)
    print("sphere mesh", ne, "elements", round(time.time() - t0), "s", flush=True)
    if mode == "check":
        ps = series_cap(freqs, 2.25, angles)
        for j, th in enumerate(angles):
            d = 20 * np.log10(np.abs(pb[:, j]) / np.abs(ps[:, j]))
            d -= np.median(d)
            res[f"angle{th}"] = dict(max_dB=round(float(np.abs(d).max()), 3),
                                     dB=[round(float(x), 3) for x in d])
            print(th, res[f"angle{th}"]["max_dB"], flush=True)
        res["freqs"] = [round(float(x), 1) for x in freqs]
        (OUT / "step3f_bem_check.json").write_text(json.dumps(res, indent=1))
        return
    fr, mouthr = mesh("rabbit")
    pr, ner = solve(fr, mouthr, freqs, dirs)
    print("rabbit mesh", ner, "elements, mouth at", np.round(mouthr, 2), round(time.time() - t0), "s", flush=True)
    for j, th in enumerate(angles):
        gs = align(20 * np.log10(np.abs(pb[:, j])), freqs)
        gr = align(20 * np.log10(np.abs(pr[:, j])), freqs)
        b = bars(gr - gs, freqs)
        res[f"angle{th}"] = dict(rabbit_vs_sphere_max_dB=round(float(np.abs(gr - gs).max()), 2),
                                 worst_bars=round(float(b.max()), 2), share_beyond_1=round(float(np.mean(b > 1)), 3),
                                 sphere_dB=[round(float(x), 2) for x in gs], rabbit_dB=[round(float(x), 2) for x in gr])
        print(th, {k: v for k, v in res[f'angle{th}'].items() if not k.endswith('_dB')}, flush=True)
    # also: is the stand-in head at angle a like the sphere at some other angle? (can the angle unknown absorb it)
    best = {}
    for j, th in enumerate(angles):
        gr = align(20 * np.log10(np.abs(pr[:, j])), freqs)
        cand = []
        for a2 in range(0, 181, 5):
            gs = align(20 * np.log10(np.abs(sphere_ff(freqs, 2.25, a2))), freqs)
            cand.append((float(bars(gr - gs, freqs).max()), a2))
        best[f"angle{th}"] = dict(best_sphere_angle=min(cand)[1], worst_bars=round(min(cand)[0], 2))
    res["closest_sphere_angle"] = best
    print(best)
    res["freqs"] = [round(float(x), 1) for x in freqs]
    res["note"] = "stand-in head: ellipsoid 5.4x4.2x4.2 cm, snout, ears 6 cm tall; mouth under the snout's front"
    (OUT / "step3f_bem_rabbit.json").write_text(json.dumps(res, indent=1))


def sphere_ff(freqs, a, th):
    return series_cap(freqs, a, [th])[:, 0]


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "check")
