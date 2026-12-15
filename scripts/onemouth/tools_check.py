"""Step 0.2: the 3D tools checked on textbook cases before any use (ONE_MOUTH_WORKPLAN).

1. scikit-fem: resonances of a rigid box (3 x 2 x 1 cm) against the exact formula
   f = c/2 * sqrt((l/Lx)^2 + (m/Ly)^2 + (n/Lz)^2).
2. gmsh + meshio + scikit-fem: a closed rigid cylinder (L 4 cm, radius 0.5 cm): axial modes n c / 2L and the first
   sideways mode 1.8412 c / (2 pi a).
Writes analysis/onemouth/tools_check.json.
"""
import json, itertools, pathlib, tempfile
import numpy as np
from scipy.sparse.linalg import eigsh
import skfem as fem
from skfem.helpers import dot, grad

ROOT = pathlib.Path(__file__).resolve().parents[2]
C = 35000.0  # cm/s, the engine's sound speed (350 m/s)


@fem.BilinearForm
def stiff(u, v, w):
    return dot(grad(u), grad(v))


@fem.BilinearForm
def mass(u, v, w):
    return u * v


def modes(mesh, n=12, elem=None):
    elem = elem or fem.ElementTetP2()
    basis = fem.Basis(mesh, elem)
    K = stiff.assemble(basis); M = mass.assemble(basis)
    vals = eigsh(K, k=n, M=M, sigma=-1.0, which="LM", return_eigenvectors=False)
    vals = np.sort(np.clip(vals, 0, None))
    return C * np.sqrt(vals) / (2 * np.pi)


out = {}
# 1. box
Lx, Ly, Lz = 3.0, 2.0, 1.0
m = fem.MeshTet.init_tensor(np.linspace(0, Lx, 19), np.linspace(0, Ly, 13), np.linspace(0, Lz, 7))
f = modes(m, 12)
exact = sorted(C / 2 * np.sqrt((l / Lx) ** 2 + (mm / Ly) ** 2 + (nn / Lz) ** 2)
               for l, mm, nn in itertools.product(range(6), range(6), range(6)))[:12]
err = [abs(a - b) / b * 100 for a, b in zip(f[1:], exact[1:])]
out["box"] = {"fem_hz": [round(x, 1) for x in f], "exact_hz": [round(x, 1) for x in exact],
              "max_err_pct": round(max(err), 3)}
print("box  max err %:", out["box"]["max_err_pct"])

# 2. cylinder through gmsh
import gmsh, meshio
L, a = 4.0, 0.5
gmsh.initialize(); gmsh.option.setNumber("General.Terminal", 0)
gmsh.model.add("cyl"); gmsh.model.occ.addCylinder(0, 0, 0, L, 0, 0, a); gmsh.model.occ.synchronize()
gmsh.option.setNumber("Mesh.MeshSizeMax", 0.12)
gmsh.model.mesh.generate(3)
with tempfile.TemporaryDirectory() as td:
    fn = pathlib.Path(td) / "cyl.msh"; gmsh.write(str(fn)); gmsh.finalize()
    mm = meshio.read(fn)
tet = mm.cells_dict["tetra"]
used = np.unique(tet); remap = -np.ones(len(mm.points), int); remap[used] = np.arange(len(used))
mesh = fem.MeshTet(mm.points[used].T, remap[tet].T)
f = modes(mesh, 10)
axial = [n * C / (2 * L) for n in range(0, 8)]
cross = 1.8412 * C / (2 * np.pi * a)
out["cylinder"] = {"fem_hz": [round(x, 1) for x in f], "axial_exact_hz": [round(x, 1) for x in axial],
                   "first_sideways_exact_hz": round(cross, 1), "n_tets": int(tet.shape[0])}
ax_err = max(abs(f[i] - axial[i]) / axial[i] * 100 for i in range(1, 5))
out["cylinder"]["axial_max_err_pct_modes1to4"] = round(ax_err, 3)
near = f[np.argmin(abs(f - cross))]
out["cylinder"]["sideways_err_pct"] = round(abs(near - cross) / cross * 100, 3)
print("cyl axial max err %:", out["cylinder"]["axial_max_err_pct_modes1to4"],
      " sideways err %:", out["cylinder"]["sideways_err_pct"])
(ROOT / "analysis/onemouth").mkdir(parents=True, exist_ok=True)
json.dump(out, open(ROOT / "analysis/onemouth/tools_check.json", "w"), indent=1)
