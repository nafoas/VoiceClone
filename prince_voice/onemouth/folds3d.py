"""r5, the fold audit's full-detail rung (WORKPLAN 3a): the folds as 3D tissue, finite elements, body and cover,
driven through the airflow's measured effects (the same law as the lumped rungs, folds.py) on the same tubes.

This is the reduced-order 3D continuum model in the manner of Zhang (2015-2017): the tissue is linear elastic, solved
once for its own vibration modes (scikit-fem, P2 tetrahedra), and run in time as a sum of those modes. The air pushes
on the fold surface strip by strip along the fold's length, each strip a 1D flow with the M5-measured losses and
separation. The two folds are mirror images (as in Chang et al.'s rabbit model).

Named limits (the best stand-in, not full detail): the tissue is linear (Chang et al. used finite strain); the air is
1D per strip with measured effects (plan 3b.3c); the shape is a simple section scaled to rabbit size, not a scan.

Geometry (cm): x medial-lateral (x = 0 the midline), y along the fold (0 front, L back), z upward (the flow).
Section: medial face x = x0 from z = 0 to T; flat top to x0 + D; lateral face fixed; the underside slopes down
laterally at angle th_inf. Cover = tissue within hc of the medial, top and under faces. Front, back and lateral faces
are fixed (Chang et al.: all outer faces fixed but the airway's).
"""
import numpy as np
from numba import njit

from prince_voice.onemouth import folds as F

RABBIT = dict(L=0.41, T=0.10, D=0.25, hc=0.05, x0=0.004, th_inf=40.0, Eb=800000.0, Ec=100000.0, nu=0.3, rho=1.0,
              zeta=0.1, h=0.03, nmodes=40, nstrip=8, n_inf=6, n_med=10, kc=2e7)
# Eb, Ec in dyn/cm^2 (80 kPa, 10 kPa: Chang et al. 2016, Table 2: body 60-90, cover 8-12 kPa)


def build(g=None, verbose=False):
    """Mesh, solve the modes, and precompute the surface maps. Returns a dict for run()."""
    import gmsh
    import meshio
    import scipy.sparse.linalg as sla
    import tempfile
    from skfem import Basis, BilinearForm, ElementTetP2, ElementVector, FacetBasis, LinearForm, MeshTet, condense
    from skfem.helpers import dot, ddot, sym_grad, trace, eye

    g = dict(RABBIT, **(g or {}))
    L, T, D, x0, hc = g["L"], g["T"], g["D"], g["x0"], g["hc"]
    H = D * np.tan(np.radians(g["th_inf"]))
    poly = [(x0, 0.0), (x0, T), (x0 + D, T), (x0 + D, -H)]
    gmsh.initialize()
    gmsh.option.setNumber("General.Terminal", 1 if verbose else 0)
    gmsh.model.add("fold")
    pts = [gmsh.model.occ.addPoint(px, 0.0, pz) for px, pz in poly]
    lines = [gmsh.model.occ.addLine(pts[i], pts[(i + 1) % 4]) for i in range(4)]
    loop = gmsh.model.occ.addCurveLoop(lines)
    surf = gmsh.model.occ.addPlaneSurface([loop])
    gmsh.model.occ.extrude([(2, surf)], 0, L, 0)
    gmsh.model.occ.synchronize()
    gmsh.option.setNumber("Mesh.MeshSizeMax", g["h"])
    gmsh.option.setNumber("Mesh.MeshSizeMin", g["h"] * 0.5)
    gmsh.model.mesh.generate(3)
    tmp = tempfile.mkdtemp()
    gmsh.write(tmp + "/fold.msh")
    gmsh.finalize()
    mm = meshio.read(tmp + "/fold.msh")
    tets = np.vstack([c.data for c in mm.cells if c.type == "tetra"])
    used = np.unique(tets)
    remap = -np.ones(len(mm.points), int); remap[used] = np.arange(len(used))
    mesh = MeshTet(mm.points[used].T.copy(), remap[tets].T.copy())

    e = ElementVector(ElementTetP2())
    # body / cover by element centroid: distance to the free faces (medial, top, under)
    cen = mesh.p[:, mesh.t].mean(1)
    cx, cz = cen[0], cen[2]

    def seg_dist(px, pz, a, b):
        ax, az = a; bx, bz = b
        vx, vz = bx - ax, bz - az
        tt = np.clip(((px - ax) * vx + (pz - az) * vz) / (vx * vx + vz * vz), 0, 1)
        return np.hypot(px - ax - tt * vx, pz - az - tt * vz)
    dfree = np.minimum.reduce([seg_dist(cx, cz, poly[0], poly[1]), seg_dist(cx, cz, poly[1], poly[2]),
                               seg_dist(cx, cz, poly[3], poly[0])])
    cover = np.where(dfree < hc)[0]; body = np.where(dfree >= hc)[0]

    def lame(E, nu):
        return E * nu / ((1 + nu) * (1 - 2 * nu)), E / (2 * (1 + nu))

    def stiff(lam, mu):
        @BilinearForm
        def a(u, v, w):
            eu, ev = sym_grad(u), sym_grad(v)
            return 2 * mu * ddot(eu, ev) + lam * trace(eu) * trace(ev)
        return a

    @BilinearForm
    def mass(u, v, w):
        return g["rho"] * dot(u, v)

    bb = Basis(mesh, e, elements=body); bc = Basis(mesh, e, elements=cover); ba = Basis(mesh, e)
    K = stiff(*lame(g["Eb"], g["nu"])).assemble(bb) + stiff(*lame(g["Ec"], g["nu"])).assemble(bc)
    M = mass.assemble(ba)
    tol = 1e-6
    fixed_f = mesh.facets_satisfying(lambda x: (np.abs(x[1]) < tol) | (np.abs(x[1] - L) < tol) |
                                     (np.abs(x[0] - (x0 + D)) < tol))
    fixed = ba.get_dofs(fixed_f).all()
    free = np.setdiff1d(np.arange(ba.N), fixed)
    Kc, Mc = K[free][:, free].tocsc(), M[free][:, free].tocsc()
    w2, V = sla.eigsh(Kc, k=g["nmodes"], M=Mc, sigma=0, which="LM")
    order = np.argsort(w2); w2 = w2[order]; V = V[:, order]
    Phi = np.zeros((ba.N, g["nmodes"])); Phi[free] = V          # mass-normalised (eigsh does M-normalise)
    freqs = np.sqrt(np.maximum(w2, 0)) / (2 * np.pi)

    # pressure grid on the airway faces: strips along y; along each strip the under face (bottom-lateral -> medial
    # edge) then the medial face (bottom -> top)
    ns, ni, nm = g["nstrip"], g["n_inf"], g["n_med"]
    yc = (np.arange(ns) + 0.5) * L / ns
    s_inf = np.linspace(0, 1, ni, endpoint=False) + 0.5 / ni        # along the under face, 0 = lateral bottom
    gx = []; gz = []
    for s in s_inf:
        gx.append(x0 + D * (1 - s)); gz.append(-H * (1 - s))
    for s in (np.arange(nm) + 0.5) / nm:
        gx.append(x0); gz.append(s * T)
    gx = np.array(gx); gz = np.array(gz); K_pts = len(gx)
    # probe points nudged a hair into the tissue
    eps = 1e-5
    nx_in = np.r_[np.full(ni, np.sin(np.radians(g["th_inf"]))), np.ones(nm)]
    nz_in = np.r_[np.full(ni, np.cos(np.radians(g["th_inf"]))), np.zeros(nm)]
    PX = np.array([[gx[k] + eps * nx_in[k] for k in range(K_pts)] for _ in range(ns)])
    PZ = np.array([[gz[k] + eps * nz_in[k] for k in range(K_pts)] for _ in range(ns)])
    PY = np.array([[yc[j]] * K_pts for j in range(ns)])
    pts = np.vstack([PX.ravel(), PY.ravel(), PZ.ravel()])
    Pr = ba.probes(pts).tocsr()                                    # (3 * npts, N), rows: x for all, then y, then z?
    npts = pts.shape[1]
    # find the row layout once with a known field
    test = ba.project(lambda x: np.array([x[0] * 0 + 1.0, x[0] * 0 + 2.0, x[0] * 0 + 3.0]))
    vals = Pr @ test
    if np.allclose(vals[:npts], 1.0):
        ix = np.arange(npts); iz = 2 * npts + np.arange(npts)
    else:
        ix = 3 * np.arange(npts); iz = ix + 2
    PhiX = (Pr[ix] @ Phi).reshape(ns, K_pts, -1)
    PhiZ = (Pr[iz] @ Phi).reshape(ns, K_pts, -1)

    # loads: each airway facet to its nearest grid cell (by y and by position along the section)
    fac_air = mesh.facets_satisfying(lambda x: (np.abs(x[0] - x0) < tol) |
                                     (np.abs(x[2] + (x[0] - x0) * np.tan(np.radians(g["th_inf"]))) < tol))
    fac_top = mesh.facets_satisfying(lambda x: np.abs(x[2] - T) < tol)
    fm = mesh.p[:, mesh.facets[:, fac_air]].mean(1)
    jj = np.clip((fm[1] / L * ns).astype(int), 0, ns - 1)
    on_med = np.abs(fm[0] - x0) < tol
    kk = np.where(on_med, ni + np.clip((fm[2] / T * nm).astype(int), 0, nm - 1),
                  np.clip(((fm[0] - x0) / D * -1 + 1) * ni, 0, ni - 1).astype(int))
    # under face: s = 1 - (x - x0) / D; index = floor(s * ni)
    kk = np.where(on_med, kk, np.clip(((1 - (fm[0] - x0) / D) * ni).astype(int), 0, ni - 1))

    @LinearForm
    def pres(v, w):
        return -dot(w.n, v)        # unit pressure pushing into the tissue (n points out of the tissue)
    Fgrid = np.zeros((g["nmodes"], ns, K_pts))
    for j in range(ns):
        for k in range(K_pts):
            sel = fac_air[(jj == j) & (kk == k)]
            if len(sel) == 0:
                continue
            fb = FacetBasis(mesh, e, facets=sel)
            Fgrid[:, j, k] = Phi.T @ pres.assemble(fb)
    ftop = Phi.T @ pres.assemble(FacetBasis(mesh, e, facets=fac_top))
    # contact: each grid cell's facet area (penalty pressure x area -> force), via the same load maps
    out = dict(g=g, freqs=freqs, PhiX=PhiX, PhiZ=PhiZ, Fgrid=Fgrid, ftop=ftop, gx=gx, gz=gz, w=L / ns,
               nnodes=mesh.p.shape[1], nelem=mesh.t.shape[1], ncover=len(cover), ndof=ba.N)
    return out


@njit(cache=True)
def _run3d(nsamp, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, Psub_t, Asub, Asup, alpha, r_lung, flow,
           out_U, out_rad, out_g, out_q0, turbf, noise, alsub):
    nm = w2.shape[0]
    ns, K, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    RHO = 1.14e-3; C = 35000.0; FS = 176400.0
    q = np.zeros(nm); qd = np.zeros(nm)
    nsb = Asub.shape[0]; ne = Asup.shape[0]
    fRs = np.zeros(nsb); bLs = np.zeros(nsb); fLs = np.zeros(nsb); bRs = np.zeros(nsb)
    fRe = np.zeros(ne); bLe = np.zeros(ne); fLe = np.zeros(ne); bRe = np.zeros(ne)
    Zs = RHO * C / Asub[nsb - 1]; Ze = RHO * C / Asup[0]
    G = np.zeros((ns, K)); Zz = np.zeros((ns, K)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K)); prow = np.zeros(K)
    dt = 1.0 / FS
    Al = Asup[ne - 1]; a_l = np.sqrt(Al / np.pi)
    Rr = 128.0 * RHO * C / (9.0 * np.pi * np.pi * Al); Mr = 8.0 * RHO / (3.0 * np.pi * np.pi * a_l)
    Zl = RHO * C / Al; UM = 0.0; pl_prev = 0.0; Ulip_prev = 0.0
    ycoef = 1.0 / Zl + 1.0 / Rr + dt / (2.0 * Mr)
    om = np.sqrt(w2)
    for n in range(nsamp):
        F._tube_step_v(fRs, bLs, fLs, bRs, Asub, alsub)
        F._tube_step(fRe, bLe, fLe, bRe, Asup, alpha)
        fLs[0] = Psub_t[n] * (1.0 - r_lung) * 0.5 + r_lung * bLs[0]
        f = fRe[ne - 1]
        pl = (2.0 * f / Zl - UM - dt / (2.0 * Mr) * pl_prev) / ycoef
        UM += dt / (2.0 * Mr) * (pl + pl_prev); pl_prev = pl
        bRe[ne - 1] = pl - f
        Ulip = (f - (pl - f)) / Zl
        out_rad[n] = (Ulip - Ulip_prev) * FS; Ulip_prev = Ulip
        # the airway's shape now
        gopen = -1e9
        for j in range(ns):
            gmin = 1e9
            for k in range(K):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
                if G[j, k] < gmin:
                    gmin = G[j, k]
            if gmin > gopen:
                gopen = gmin
            # keep heights ordered along the strip
            for k in range(1, K):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        D = 2.0 * (fRs[nsb - 1] - bLe[0])
        Ut, dp = F.solve_glottis(G, Zz, W, D, Zs + Ze, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * fRs[nsb - 1] - Zs * Ut
        psup = 2.0 * bLe[0] + Ze * Ut
        bRs[nsb - 1] = fRs[nsb - 1] - Zs * Ut
        fLe[0] = bLe[0] + Ze * Ut
        out_U[n] = Ut; out_g[n] = gopen     # the widest strip's narrowest gap: > 0 means open
        for j in range(ns):
            F.strip_pressures(G[j], Zz[j], W[j], Us[j], psub, psup, k_l, k_ex, t_visc, laws[j], prow)
            pt = 0.0
            if turbf > 0.0 and laws[j, 5] > 0.0:      # the jet's turbulent push, each strip its own
                pt = turbf * 0.5 * RHO * (Us[j] / laws[j, 5]) ** 2 * noise[n, j]
            for k in range(K):
                pk = prow[k] + (pt if k >= int(laws[j, 2]) - 1 and k <= int(laws[j, 3]) else 0.0)
                if G[j, k] < 0.0:
                    pk += kc * (-0.5 * G[j, k])        # contact: the folds push each other apart
                pr[j, k] = pk
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K):
                    fi += Fgrid[i, j, k] * pr[j, k]
            a = fi - 2.0 * zeta * om[i] * qd[i] - w2[i] * q[i]
            qd[i] += dt * a
            q[i] += dt * qd[i]
        out_q0[n] = q[0]
    return 0


def run(model, ps, dur=0.3, rise=0.02, tubes=None, flow=None, alpha=0.9995, r_lung=-0.5, zeta=None, ps_t=None,
        fmax=None, stiff_scale=1.0, dx0=0.0, turbf=0.0, seed=0, alpha_sub=None):
    """stiff_scale: both layers' stiffness x this (the modes keep their shapes, frequencies x sqrt); dx0: the rest
    half-gap moved by this (cm; the modes do not depend on it)."""
    g = model["g"]
    n = int(dur * F.FS)
    if ps_t is None:
        t = np.arange(n) / F.FS
        ps_t = ps * np.clip(t / rise, 0, 1)
    Asub, Asup = tubes if tubes is not None else (F.tube(6.0, 0.33), F.tube(9.0, 0.5))
    fl = dict(F.FLOW); fl.update(flow or {})
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    sel = np.arange(len(model["freqs"])) if fmax is None else np.where(model["freqs"] <= fmax)[0]
    w2 = stiff_scale * (2 * np.pi * model["freqs"][sel]) ** 2
    U = np.zeros(n); rad = np.zeros(n); gm = np.zeros(n); q0 = np.zeros(n)
    noise = np.random.default_rng(seed).standard_normal((n, model["PhiX"].shape[0]))
    _run3d(n, w2, g["zeta"] if zeta is None else zeta, np.ascontiguousarray(model["PhiX"][:, :, sel]),
           np.ascontiguousarray(model["PhiZ"][:, :, sel]), np.ascontiguousarray(model["Fgrid"][sel]),
           np.ascontiguousarray(model["ftop"][sel]), model["gx"] + dx0, model["gz"], model["w"], g["kc"], ps_t, Asub, Asup,
           alpha, r_lung, fa, U, rad, gm, q0, float(turbf), noise,
           np.full(len(Asub), float(alpha)) if alpha_sub is None else np.asarray(alpha_sub, float))
    return dict(U=U, rad=rad, g=np.c_[gm, gm], fs=F.FS, q0=q0)
