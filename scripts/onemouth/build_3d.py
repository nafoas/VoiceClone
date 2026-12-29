"""B6 (docs/ONE_MOUTH_BUILD.md), the tube in 3D against 1D: a sound's own tube (its widths and lengths, as the game
has them) made into a 3D tube with the same widths, straight or bent, round or flattened, and solved in 3D with Step
3g's equations (step3g_dvtd: Helmholtz in the air, P1 tetrahedra; walls a real 500 rho c; the lips absorbing a
spherical wave of the opening's radius; the glottis a unit inward velocity; the answer the flow out of the lips over
its value at the lowest frequency). Against the plane-wave tube on the same widths, walls and lips (step3g's
vvtf_1d). Their difference is what 3D adds: cross modes and the near field at the steps.

The 3D tube: each section uniform, its step to the next a 0.3 mm cone; elliptic sections (major axis side to side,
`aspect` = width over height; 1: round) along a centre line straight from the glottis, bent by `bend` degrees in an
arc (radius 1.5 x the largest half-height there) centred at `bend_at` mm, then straight. A structured mesh: a disk's
triangles on every layer, prisms between layers cut into 3 tetrahedra each by their corners' numbers (so faces match).

    python scripts/onemouth/build_3d.py check            -> a textbook check (a round tube: 1D and 3D agree)
    python scripts/onemouth/build_3d.py ees              -> analysis/onemouth/build_b6_3d.json
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
C_M = 350.0                     # mm/ms (both models)
ZWALL = 500.0                   # x rho c


def lg(s):
    print(time.strftime("%H:%M ", time.gmtime()) + s, flush=True)


def disk(nrefs=3):
    import skfem as fe
    m = fe.MeshTri.init_circle(nrefs)
    p = m.p.T.copy()
    r = np.linalg.norm(p, axis=1)
    bnd = np.unique(m.facets[:, m.boundary_facets()].ravel())
    p[bnd] /= r[bnd, None]                  # the rim exactly on the unit circle
    edges = m.facets[:, m.boundary_facets()].T
    return p, m.t.T.copy(), edges


def centre_line(s, bend_deg, bend_at, R):
    """Position, tangent, in-plane normal at arc length s (mm): straight along x, an arc of bend_deg toward +y centred
    at bend_at, then straight."""
    th = np.radians(bend_deg)
    s0 = bend_at - 0.5 * R * th
    if th == 0 or s <= s0:
        return np.array([s, 0.0, 0.0]), np.array([1.0, 0, 0]), np.array([0, 1.0, 0])
    P0 = np.array([s0, 0.0, 0.0])
    if s <= s0 + R * th:
        ph = (s - s0) / R
        return (P0 + R * np.array([np.sin(ph), 1 - np.cos(ph), 0.0]), np.array([np.cos(ph), np.sin(ph), 0.0]),
                np.array([-np.sin(ph), np.cos(ph), 0.0]))
    P1 = P0 + R * np.array([np.sin(th), 1 - np.cos(th), 0.0])
    T = np.array([np.cos(th), np.sin(th), 0.0])
    return P1 + (s - s0 - R * th) * T, T, np.array([-np.sin(th), np.cos(th), 0.0])


def layers(L, A, dz=1.5, tr=0.3):
    """(z, area) of every layer: each section uniform, its step a tr-mm cone at its start."""
    z0 = np.r_[0.0, np.cumsum(L)]
    out = [(0.0, A[0])]
    for i in range(len(L)):
        a, b = z0[i], z0[i + 1]
        t = min(tr, 0.25 * (b - a))
        if i > 0:
            out.append((a + t, A[i]))
            a = a + t
        n = max(1, int(np.ceil((b - a) / dz)))
        for j in range(1, n + 1):
            out.append((a + j * (b - a) / n, A[i]))     # its end layer carries its area; the next cone starts there
    return np.array(out)


def tube_mesh(L, A, bend=0.0, bend_at=None, aspect=1.0, nrefs=3, dz=1.5):
    """Nodes (mm), tetrahedra, and boundary triangles (wall, glottis, lips) of the 3D tube."""
    dp, dt, de = disk(nrefs)
    Ly = layers(L, A, dz)
    z, Az = Ly[:, 0], Ly[:, 1]
    a_ = np.sqrt(Az * aspect / np.pi); b_ = np.sqrt(Az / (np.pi * aspect))     # side-to-side, up-down half-axes
    if bend_at is None:
        bend_at = 0.5 * z[-1]
    R = 1.5 * max(float(np.max(b_[np.abs(z - bend_at) < 0.5 * np.radians(bend) * 1.5 * b_.max() + 1.0])), 1.0) if bend else 1.0
    nd = len(dp)
    P = []
    for zi, ai, bi in zip(z, a_, b_):
        c, T, N = centre_line(zi, bend, bend_at, R)
        Bv = np.cross(T, N)
        P.append(c[None, :] + bi * dp[:, :1] * N[None, :] + ai * dp[:, 1:] * Bv[None, :])
    P = np.concatenate(P)
    tets = []
    for l in range(len(z) - 1):
        o0, o1 = l * nd, (l + 1) * nd
        for tri in dt:
            a, b, c = np.sort(tri)
            tets += [(o0 + a, o0 + b, o0 + c, o1 + a), (o0 + b, o0 + c, o1 + a, o1 + b), (o0 + c, o1 + a, o1 + b, o1 + c)]
    tets = np.array(tets)
    walls = []
    for l in range(len(z) - 1):
        o0, o1 = l * nd, (l + 1) * nd
        for e in de:
            x, y = np.sort(e)
            walls += [(o0 + x, o0 + y, o1 + x), (o0 + y, o1 + x, o1 + y)]        # the diagonal y - x' (as the tets)
    glot = dt.copy()
    lips = dt + (len(z) - 1) * nd
    return P, tets, dict(wall=np.array(walls), glottis=glot, lips=lips), dict(R_bend=R, layers=len(z), nodes=len(P),
                                                                           tets=len(tets))


def tube_mesh_gmsh(L, A, aspect=1.0, floor=False, hfac=0.25, hmax=2.0, grade=0.3):
    """An unstructured 3D tube (gmsh, OpenCASCADE): each section a true cylinder of its area (elliptic for aspect
    != 1: width side to side over height), the steps real faces; centred on one axis, or (floor=True) each section's
    bottom near one line (its centre raised 0.8 of its half-height), so every step is mostly on its top side (an asymmetry that can excite the cross modes). Mesh size
    hfac x the nearest sections' half-height, growing by `grade` per mm away from them, at most hmax mm."""
    import gmsh
    L = np.asarray(L, float); A = np.asarray(A, float)
    ra = np.sqrt(A * aspect / np.pi); rb = np.sqrt(A / (np.pi * aspect))
    x0 = np.r_[0.0, np.cumsum(L)]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("tube")
    occ = gmsh.model.occ
    vols = []
    for i in range(len(L)):
        yc = 0.8 * rb[i] if floor else 0.0        # 0.8: bottoms near one line, not tangent (OCC fails on that)
        if aspect == 1.0:
            v = occ.addCylinder(x0[i], yc, 0.0, L[i], 0.0, 0.0, ra[i])
        else:
            d = occ.addDisk(x0[i], yc, 0.0, ra[i], rb[i], zAxis=[1, 0, 0], xAxis=[0, 0, 1])
            ext = occ.extrude([(2, d)], L[i], 0.0, 0.0)
            v = next(t for dim, t in ext if dim == 3)
        vols.append((3, v))
    if len(vols) > 1:
        occ.fuse(vols[:1], vols[1:])
    occ.synchronize()
    span = np.c_[x0[:-1], x0[1:]]

    def size(dim, tag, x, y, z, lc):
        d = np.maximum(0.0, np.maximum(span[:, 0] - x, x - span[:, 1]))
        return float(min(hmax, np.min(hfac * rb + grade * d)))
    gmsh.model.mesh.setSizeCallback(size)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3)
    tags, coords, _ = gmsh.model.mesh.getNodes()
    P = coords.reshape(-1, 3)
    idx = np.zeros(int(tags.max()) + 1, int); idx[tags.astype(int)] = np.arange(len(tags))
    et, en = gmsh.model.mesh.getElementsByType(4)
    tets = idx[en.astype(int)].reshape(-1, 4)
    faces = dict(wall=[], glottis=[], lips=[])
    for dim, tg in gmsh.model.getEntities(2):
        com = occ.getCenterOfMass(dim, tg)
        _, fn = gmsh.model.mesh.getElementsByType(2, tg)
        tri = idx[fn.astype(int)].reshape(-1, 3)
        key = "glottis" if abs(com[0]) < 1e-6 else "lips" if abs(com[0] - x0[-1]) < 1e-6 else "wall"
        faces[key].append(tri)
    gmsh.finalize()
    faces = {k: np.concatenate(v) for k, v in faces.items()}
    # keep only the nodes the tetrahedra use (gmsh may keep others)
    used = np.unique(tets)
    re = -np.ones(len(P), int); re[used] = np.arange(len(used))
    return P[used], re[tets], {k: re[v] for k, v in faces.items()}, dict(nodes=len(used), tets=len(tets))


def tube_mesh_loft(X, A, hfac=0.25, hmax=2.0, grade=0.3):
    """A smooth-walled 3D tube (gmsh, OpenCASCADE): round, on one axis, its wall a cone between each pair of
    neighbouring circles (X mm, areas A mm2: dense, so the wall has no flat steps). The rest as tube_mesh_gmsh."""
    import gmsh
    X = np.asarray(X, float); A = np.asarray(A, float); r = np.sqrt(A / np.pi)
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 0)
    gmsh.model.add("loft")
    occ = gmsh.model.occ
    loops = []
    for x, ri in zip(X, r):
        c = occ.addCircle(x, 0.0, 0.0, ri, zAxis=[1, 0, 0])
        loops.append(occ.addCurveLoop([c]))
    occ.addThruSections(loops, makeSolid=True, makeRuled=True)
    occ.synchronize()

    def size(dim, tag, x, y, z, lc):
        rl = float(np.interp(min(max(float(x), X[0]), X[-1]), X, r))
        v = min(hmax, hfac * rl)
        return v if np.isfinite(v) and v > 0.02 else 0.02
    gmsh.model.mesh.setSizeCallback(size)
    gmsh.option.setNumber("Mesh.MeshSizeExtendFromBoundary", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromPoints", 0)
    gmsh.option.setNumber("Mesh.MeshSizeFromCurvature", 0)
    gmsh.option.setNumber("Mesh.Algorithm3D", 10)
    gmsh.model.mesh.generate(3)
    tags, coords, _ = gmsh.model.mesh.getNodes()
    P = coords.reshape(-1, 3)
    idx = np.zeros(int(tags.max()) + 1, int); idx[tags.astype(int)] = np.arange(len(tags))
    et, en = gmsh.model.mesh.getElementsByType(4)
    tets = idx[en.astype(int)].reshape(-1, 4)
    faces = dict(wall=[], glottis=[], lips=[])
    for dim, tg in gmsh.model.getEntities(2):
        com = occ.getCenterOfMass(dim, tg)
        _, fn = gmsh.model.mesh.getElementsByType(2, tg)
        tri = idx[fn.astype(int)].reshape(-1, 3)
        key = "glottis" if abs(com[0] - X[0]) < 1e-6 else "lips" if abs(com[0] - X[-1]) < 1e-6 else "wall"
        faces[key].append(tri)
    gmsh.finalize()
    faces = {k: np.concatenate(v) for k, v in faces.items()}
    used = np.unique(tets)
    re = -np.ones(len(P), int); re[used] = np.arange(len(used))
    return P[used], re[tets], {k: re[v] for k, v in faces.items()}, dict(nodes=len(used), tets=len(tets))


def smooth_profile(L, A, grain):
    """The calculator's smooth tube (step4_calc.from_engine, grain g): PCHIP through the sections' middles, flat
    beyond the first and last, cut into 40 g equal slices. Returns the slices (L, A) and the loft's circles (X, A)
    at their edges."""
    from scipy.interpolate import PchipInterpolator
    L = np.asarray(L, float); A = np.asarray(A, float)
    ends = np.cumsum(L); mids = ends - 0.5 * L; tot = ends[-1]
    pc = PchipInterpolator(mids, A)
    N = len(L) * grain
    Ls = np.full(N, tot / N); xc = np.cumsum(Ls) - 0.5 * Ls
    As = pc(np.clip(xc, mids[0], mids[-1]))
    Xe = np.linspace(0.0, tot, N + 1)
    Ae = pc(np.clip(Xe, mids[0], mids[-1]))
    return Ls, As, Xe, Ae


def loft_one(st="14", which="m35", grain=8, hfac=0.25, hmax=2.0, nf=159):
    """B6/W: his ee tube with smooth walls in 3D (a loft through the calculator's smooth profile) against the wide
    tube and the plain tube on the same profile cut into 40 x grain slices."""
    t0 = time.time()
    hfac, hmax = float(hfac), float(hmax)
    d = json.loads((OUT / "build_b6_3d.json").read_text())
    t = d["tubes"][f"{st}_{which}"]
    Ls, As, Xe, Ae = smooth_profile(t["L_mm"], t["A_mm2"], int(grain))
    freqs = np.linspace(50, 8000, int(nf))
    P, tets, faces, info = tube_mesh_loft(Xe, Ae, hfac=hfac, hmax=hmax)
    h3, i3 = solve3d(P, tets, faces, freqs, direct=True)
    info.update(i3)
    lip = info["lip_area_mm2"]
    h3db = 20 * np.log10(np.abs(h3) + 1e-30)
    row = dict(nodes=info["nodes"], seconds=round(time.time() - t0), freqs=freqs.tolist(), h3_db=h3db.tolist(),
               peaks_3d=peaks(freqs, np.abs(h3)))
    for nm in (1, 4, 8, 12, 16):
        hm = 20 * np.log10(np.abs(mm_vvtf(Ls, As, lip, freqs, nm)))
        row[f"wide_{nm}"] = dict(peaks=peaks(freqs, 10 ** (hm / 20)), rms_db=round(float(np.sqrt(np.mean((hm - h3db) ** 2))), 2))
    key = f"{st}_{which}, smooth walls (loft), grain {grain}, hfac {hfac}"
    d.setdefault("lofts", {})[key] = row
    (OUT / "build_b6_3d.json").write_text(json.dumps(d, indent=1))
    lg(f"loft {key}: {info['nodes']} nodes, {row['seconds']} s; 3D peaks {row['peaks_3d']}; " +
       "; ".join(f"{nm} modes {row[f'wide_{nm}']}" for nm in (1, 4, 8, 12, 16)))
    return row


def compare_gmsh(L, A, freqs, nmodes=200, direct=True, **kw):
    P, tets, faces, info = tube_mesh_gmsh(L, A, **kw)
    h3, i3 = solve3d(P, tets, faces, freqs, nmodes=nmodes, direct=direct)
    h1 = solve1d(L, A, wall_area(L, A, kw.get("aspect", 1.0)), i3["lip_area_mm2"], freqs)
    d = 20 * np.log10(np.abs(h3) + 1e-30) - 20 * np.log10(np.abs(h1) + 1e-30)
    info.update(i3)
    return h1, h3, d, info


def end_correction(a, b):
    """A narrow tube's (radius a) end correction where it opens into a wide one (radius b), Kergomard & Garcia
    1987's fit to Karal 1953: 0.82 a (1 - 1.35 a/b + 0.31 (a/b)^3)."""
    r = a / b
    return 0.82 * a * (1 - 1.35 * r + 0.31 * r ** 3)


def check_gmsh():
    """The unstructured 3D tube on textbook cases: a uniform tube (3D = 1D), and a wide tube into a narrow one (the
    3D resonances lower, as 1D with the narrow tube lengthened by its end correction)."""
    f = np.linspace(100, 8000, 400)
    out = {}
    for nm, L, A in (("uniform", [100.0], [300.0]), ("wide to narrow", [60.0, 30.0], [700.0, 15.0]),
                     ("narrow to wide to narrow", [30.0, 50.0, 30.0], [15.0, 500.0, 15.0])):
        L = np.array(L); A = np.array(A)
        for hf in (0.25, 0.15):
            h1, h3, d, info = compare_gmsh(L, A, f, nmodes=120, hfac=hf)
            row = dict(nodes=info["nodes"], peaks_1d=peaks(f, h1), peaks_3d=peaks(f, h3))
            if len(L) > 1:
                r = np.sqrt(A / np.pi)
                Lc = L.copy()
                for j in range(len(L) - 1):                 # each step: the narrow side lengthened
                    n_, w_ = (j, j + 1) if A[j] < A[j + 1] else (j + 1, j)
                    Lc[n_] += end_correction(r[n_], r[w_])
                h1c = solve1d(Lc, A, wall_area(Lc, A, 1.0), info["lip_area_mm2"], f)
                row["peaks_1d_end_corrected"] = peaks(f, h1c)
            out[f"{nm}, hfac {hf}"] = row
            lg(f"check_gmsh {nm}, hfac {hf}: {info['nodes']} nodes; peaks 1D {row['peaks_1d']}; 3D {row['peaks_3d']}"
               + (f"; 1D end-corrected {row['peaks_1d_end_corrected']}" if "peaks_1d_end_corrected" in row else ""))
    return out


def bmass(P, T):
    import scipy.sparse as sp
    loc = np.array([[2, 1, 1], [1, 2, 1], [1, 1, 2]]) / 12.0
    a = 0.5 * np.linalg.norm(np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]), axis=1)
    rows = np.repeat(T, 3, axis=1).ravel(); cols = np.tile(T, (1, 3)).ravel()
    vals = (a[:, None, None] * loc[None]).reshape(len(T), 9).ravel()
    return sp.csr_matrix((vals, (rows, cols)), shape=(len(P), len(P))), float(a.sum())


def solve3d(P, tets, faces, freqs_hz, nmodes=200, fmodes=12000.0, direct=False):
    """Step 3g's modal solve (exact for the cavity's modes below fmodes, walls and lips coupled in the reduced
    system); the flow out of the lips, over its value at the lowest frequency."""
    import skfem as fe
    from scipy.sparse.linalg import eigsh
    from skfem.helpers import dot, grad
    mesh = fe.MeshTet(P.T.copy(), tets.T.copy())
    basis = fe.Basis(mesh, fe.ElementTetP1())

    @fe.BilinearForm
    def stiff(u, v, w):
        return dot(grad(u), grad(v))

    @fe.BilinearForm
    def mass(u, v, w):
        return u * v
    K = stiff.assemble(basis); M = mass.assemble(basis)
    Bw, _ = bmass(P, faces["wall"]); Bg, ag = bmass(P, faces["glottis"]); Bl, al = bmass(P, faces["lips"])
    g = np.asarray(Bg @ np.ones(len(P))).ravel()
    lipw = np.asarray(Bl @ np.ones(len(P))).ravel()                 # integral of p over the lips = lipw @ p
    R = np.sqrt(al / (2 * np.pi))
    t0 = time.time()
    if direct:                                   # the full system at every frequency (no modal truncation)
        import scipy.sparse.linalg as sla
        out = []
        for f in freqs_hz:
            k = 2 * np.pi * (f / 1000.0) / C_M
            ka = k * R
            zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2)
            Am = (K - k ** 2 * M + 1j * k * (1 / ZWALL) * Bw + 1j * k * (1 / zl) * Bl).tocsc()
            p = sla.spsolve(Am, 1j * k * g)
            out.append((lipw @ p) / zl)
        out = np.array(out)
        return out / out[0], dict(direct=True, seconds=round(time.time() - t0), lip_area_mm2=al, glottis_area_mm2=ag,
                                  R_lips=R, modes_hz=[])
    lam, Phi = eigsh(K.tocsc(), k=nmodes, M=M.tocsc(), sigma=-1e-5, which="LM")
    o = np.argsort(lam); lam, Phi = lam[o], Phi[:, o]
    top = float(np.sqrt(max(lam.max(), 0)) * C_M / 2 / np.pi * 1000)
    Bwr = Phi.T @ (Bw @ Phi); Blr = Phi.T @ (Bl @ Phi); gr = Phi.T @ g; lr = Phi.T @ lipw
    out = []
    for f in freqs_hz:
        k = 2 * np.pi * (f / 1000.0) / C_M
        ka = k * R
        zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2)
        Am = np.diag(lam - k ** 2) + 1j * k * (1 / ZWALL) * Bwr + 1j * k * (1 / zl) * Blr
        a = np.linalg.solve(Am, 1j * k * gr)
        out.append((lr @ a) / zl)
    out = np.array(out)
    return out / out[0], dict(top_mode_Hz=round(top), modes_below_fmodes=int(np.sum(np.sqrt(np.maximum(lam, 0)) * C_M / 2 / np.pi * 1000 < fmodes)),
                              seconds=round(time.time() - t0), lip_area_mm2=al, glottis_area_mm2=ag, R_lips=R,
                              modes_hz=[round(float(np.sqrt(max(l_, 0)) * C_M / 2 / np.pi * 1000)) for l_ in lam[:40]])


def solve1d(L, A, S, lip_area, freqs_hz):
    import step3g_dvtd as G
    G.C_M = C_M
    G.ZWALL = ZWALL
    h = G.vvtf_1d(L, A, S, lip_area, freqs_hz)
    return h / h[0]


def mm_vvtf(L, A, lip_area, freqs_hz, nmax):
    """The wide tube (prince_voice.onemouth.multimodal) on the 3D check's own terms: round sections on one axis,
    lossless air, walls a real 500 rho c (spread along each section), the same lips; the flow out of the lips over
    its value at the lowest frequency. nmax 1: the plane wave alone."""
    from prince_voice.onemouth import multimodal as MM
    L = np.asarray(L, float); A = np.asarray(A, float)
    R = np.sqrt(A / np.pi)
    f = np.asarray(freqs_hz, float)
    w = 2 * np.pi * f / 1000.0                     # rad/ms; c in mm/ms; rho c = 1
    k = w / C_M
    z = 1j * k[None, :] / A[:, None]
    y = 1j * k[None, :] * A[:, None] + (2 * np.pi * R / ZWALL)[:, None]
    g0, Z0 = np.sqrt(z * y), np.sqrt(z / y)
    ch = MM.Chain(R, L, g0, Z0, w, 1.0 / C_M, C_M, MM.modes_for(R, nmax))
    Rl = np.sqrt(lip_area / (2 * np.pi))
    ka = k * Rl
    zl = (ka ** 2 + 1j * ka) / (1 + ka ** 2) / lip_area
    ch.sweep(1.0 / zl)
    U0 = np.zeros((len(f), ch.n[0]), complex); U0[:, 0] = 1.0
    Pn, Un, Pf, Uf = ch.push(U0)
    h = Uf[:, -1]
    return h / h[0]


def check_mm(nmaxes=(1, 2, 4, 8, 16, 24)):
    """The wide tube against the 3D solve (build_b6_3d.json's centred, round runs and the textbook tubes)."""
    d = json.loads((OUT / "build_b6_3d.json").read_text())["tubes"]
    out = {}
    for key, var in (("14_m35", "centred, round"), ("14_m35", "centred, round, finer mesh"),
                     ("14_m35", "centred, round, finest mesh"), ("8_m35", "centred, round"),
                     ("14_c2", "centred, round")):
        t = d[key]; v = t["variants"][var]
        f = np.array(v["freqs"]); h3 = np.array(v["h3_db"]); h1 = np.array(v["h1_db"])
        rows = {}
        for nm in nmaxes:
            hm = 20 * np.log10(np.abs(mm_vvtf(t["L_mm"], t["A_mm2"], v["info"]["lip_area_mm2"], f, nm)))
            e = hm - h3
            rows[nm] = dict(rms_db=round(float(np.sqrt(np.mean(e ** 2))), 2), peaks=peaks(f, 10 ** (hm / 20)),
                            dips=dips(f, 10 ** (hm / 20)))
        e1 = h1 - h3
        lg(f"check_mm {key} vs 3D ({var}): 3D peaks {peaks(f, 10 ** (h3 / 20))}, step3g's 1D rms "
           f"{np.sqrt(np.mean(e1 ** 2)):.2f} dB; the wide tube: " + "; ".join(
               f"{nm} modes rms {r['rms_db']} dB, peaks {r['peaks']}" for nm, r in rows.items()))
        out[f"{key}, {var}"] = dict(peaks_3d=peaks(f, 10 ** (h3 / 20)), rms_1d=float(np.sqrt(np.mean(e1 ** 2))), mm=rows)
    return out


def wall_area(L, A, aspect):
    a = np.sqrt(np.asarray(A) * aspect / np.pi); b = np.sqrt(np.asarray(A) / (np.pi * aspect))
    per = np.pi * (3 * (a + b) - np.sqrt((3 * a + b) * (a + 3 * b)))               # Ramanujan
    return per * np.asarray(L)


def compare(L, A, freqs, **kw):
    P, tets, faces, info = tube_mesh(L, A, **kw)
    h3, i3 = solve3d(P, tets, faces, freqs)
    h1 = solve1d(L, A, wall_area(L, A, kw.get("aspect", 1.0)), i3["lip_area_mm2"], freqs)
    d = 20 * np.log10(np.abs(h3) + 1e-30) - 20 * np.log10(np.abs(h1) + 1e-30)
    info.update(i3)
    return h1, h3, d, info


def check():
    """A round straight tube 170 mm x 300 mm2 with a step to 100 mm2: 1D and 3D must agree below the first cross
    mode (1.84 c / (pi d): 16 kHz at 300 mm2)."""
    L = np.array([85.0, 85.0]); A = np.array([300.0, 100.0])
    f = np.linspace(100, 8000, 160)
    h1, h3, d, info = compare(L, A, f)
    lg(f"check: {info['nodes']} nodes, {info['tets']} tets; 3D vs 1D below 8 kHz: max {np.max(np.abs(d)):.2f} dB, "
       f"rms {np.sqrt(np.mean(d ** 2)):.2f} dB; peaks 1D {peaks(f, h1)}, 3D {peaks(f, h3)}")
    return d, info


def peaks(f, h, n=8):
    m = 20 * np.log10(np.abs(h) + 1e-30)
    j = [i for i in range(1, len(m) - 1) if m[i] > m[i - 1] and m[i] > m[i + 1]]
    return [round(float(f[i])) for i in j[:n]]


def peaks_fine(f, db, fmin=1000.0):
    """Each resonance's frequency to better than the grid: a parabola through the top three points (dB)."""
    f = np.asarray(f, float); m = np.asarray(db, float); out = []
    for i in range(1, len(m) - 1):
        if m[i] > m[i - 1] and m[i] > m[i + 1] and f[i] >= fmin:
            den = m[i - 1] - 2 * m[i] + m[i + 1]
            out.append(round(float(f[i] + 0.5 * (m[i - 1] - m[i + 1]) / den * (f[1] - f[0])), 0))
    return out


def dips(f, h, n=8):
    m = 20 * np.log10(np.abs(h) + 1e-30)
    j = [i for i in range(1, len(m) - 1) if m[i] < m[i - 1] and m[i] < m[i + 1]]
    return [round(float(f[i])) for i in j[:n]]


def his_tube(st, which="m35"):
    """A stretch's middle-frame tube in mm and mm2: mouth 35's own ("m35"), or the engine audit's C2 fit ("c2")."""
    import pickle
    import build_checks as B
    import step8_rungs as R
    from prince_voice.onemouth import identify as I
    c = pickle.loads((B.RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", [st])
    shape = cl.model.data[st]["shape"]
    fr, fn = cl.model.T[shape]
    th = cl.th.copy()
    from step7_game_lf import SH
    for k, v in zip(SH, c["z"][:8]):
        th.shared[k] = float(v)
    g = th.shared
    s = float(np.exp(g["scale"])); lf = float(np.exp(g.get("length", 0.0)))
    Bm = I.area_basis(len(fr["areas"]), 8)
    if which == "m35":
        cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
        x = np.asarray(cl35.parts(c["z"], st)[1][:9], float)
    else:
        C, q0, d = B._c2(st)
        n0 = C.T.layout("D_all_curves")[0]
        sh = C.T.shapes("D_all_curves", q0[:n0])
        x = np.asarray(sh[len(sh) // 2][0], float)
    A = np.asarray(fr["areas"], float) * s * s * np.exp(Bm @ x[:8]) * 100.0          # mm2
    L = np.asarray(fr["lengths"], float) * s * lf * 10.0                             # mm
    import step4_calc as SC
    return L, A, dict(shape=shape, pharynx_end_mm=float(np.cumsum(L)[SC.PHARYNX - 1]), length_mm=float(L.sum()),
                      widest_mm2=float(A.max()), narrowest_mm2=float(A.min()))


VARIANTS_G = {"centred, round": dict(aspect=1.0), "centred, 2:1 wide": dict(aspect=2.0),
              "flat floor, round": dict(aspect=1.0, floor=True), "flat floor, 2:1 wide": dict(aspect=2.0, floor=True),
              "centred, round, finer mesh": dict(aspect=1.0, hfac=0.15, hmax=1.2),
              "centred, round, finest mesh": dict(aspect=1.0, hfac=0.1, hmax=0.8)}


def ee_one(st, which, variant, nf=159):
    """One tube and one 3D form (the unstructured mesh, solved directly at every frequency) against 1D."""
    f = np.linspace(100, 8000, nf)
    L, A, meta = his_tube(st, which)
    A = np.maximum(A, 0.5)                            # the lips' last section: at least 0.5 mm2 (0.8 mm across)
    t0 = time.time()
    h1, h3, d, info = compare_gmsh(L, A, f, **VARIANTS_G[variant])
    band = {f"{lo // 1000}-{hi // 1000}k": round(float(np.max(np.abs(d[(f >= lo) & (f < hi)]))), 2)
            for lo, hi in ((0, 2000), (2000, 4000), (4000, 6000), (6000, 8001))}
    row = dict(info={k: v for k, v in info.items() if k != "modes_hz"}, max_abs_db_by_band=band,
               rms_db=round(float(np.sqrt(np.mean(d ** 2))), 2), peaks_1d=peaks(f, h1), peaks_3d=peaks(f, h3),
               dips_1d=dips(f, h1), dips_3d=dips(f, h3), d_db=d.round(2).tolist(), freqs=f.tolist(),
               h1_db=(20 * np.log10(np.abs(h1))).round(2).tolist(), h3_db=(20 * np.log10(np.abs(h3))).round(2).tolist(),
               seconds=round(time.time() - t0))
    lg(f"{st} {which} ({meta['length_mm']:.0f} mm, widest {meta['widest_mm2']:.0f} mm2), {variant}: {info['nodes']} "
       f"nodes, {row['seconds']} s; 3D - 1D rms {row['rms_db']} dB, max by band {band}; peaks 1D {row['peaks_1d']} 3D "
       f"{row['peaks_3d']}; dips 1D {row['dips_1d']} 3D {row['dips_3d']}")
    fn = OUT / "build_b6_3d.json"
    allr = json.loads(fn.read_text()) if fn.exists() else dict(note=__doc__, tubes={})
    allr.setdefault("tubes", {}).setdefault(f"{st}_{which}", dict(meta, L_mm=L.tolist(), A_mm2=A.tolist(), variants={}))
    allr["tubes"][f"{st}_{which}"]["variants"][variant] = row
    fn.write_text(json.dumps(allr, indent=1, default=float))
    return row


VARIANTS = {"straight, round": dict(bend=0.0, aspect=1.0), "straight, 2:1 wide": dict(bend=0.0, aspect=2.0),
            "bent 90°, round": dict(bend=90.0, aspect=1.0), "bent 90°, 2:1 wide": dict(bend=90.0, aspect=2.0)}


def ees():
    f = np.linspace(100, 8000, 400)
    out = dict(note=__doc__, freqs=f.tolist(), tubes={})
    for st, which in (("8", "m35"), ("14", "m35"), ("14", "c2")):
        L, A, meta = his_tube(st, which)
        A = np.maximum(A, 0.5)                        # the lips' last section: at least 0.5 mm2 (0.8 mm across)
        rows = {}
        for nm, kw in VARIANTS.items():
            kw = dict(kw, bend_at=meta["pharynx_end_mm"])
            h1, h3, d, info = compare(L, A, f, **kw)
            band = {f"{lo // 1000}-{hi // 1000}k": round(float(np.max(np.abs(d[(f >= lo) & (f < hi)]))), 2)
                    for lo, hi in ((0, 2000), (2000, 4000), (4000, 6000), (6000, 8001))}
            first = next((round(float(ff)) for ff, dd in zip(f, d) if abs(dd) > 1.0), None)
            rows[nm] = dict(info=info, max_abs_db_by_band=band, first_beyond_1db_hz=first,
                            peaks_1d=peaks(f, h1), peaks_3d=peaks(f, h3), dips_1d=dips(f, h1), dips_3d=dips(f, h3),
                            d_db=d.round(2).tolist())
            lg(f"{st} {which} ({meta['length_mm']:.0f} mm, widest {meta['widest_mm2']:.0f} mm2), {nm}: {info['nodes']} "
               f"nodes; 3D - 1D max by band {band}; first beyond 1 dB {first} Hz; peaks 1D {rows[nm]['peaks_1d']} "
               f"3D {rows[nm]['peaks_3d']}; dips 1D {rows[nm]['dips_1d']} 3D {rows[nm]['dips_3d']}; modes "
               f"{[m for m in info['modes_hz'] if m > 0][:14]}")
            out["tubes"][f"{st}_{which}"] = dict(meta, L_mm=L.tolist(), A_mm2=A.tolist(), variants=rows)
            (OUT / "build_b6_3d.json").write_text(json.dumps(out, indent=1, default=float))
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
