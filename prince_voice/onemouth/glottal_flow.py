"""The airflow's measured effects at the glottis (ONE_MOUTH_PLAN 3b.3c; WORKPLAN 3a, "built first").

The sound hears the airflow through a few effects only: how much air goes through for a given push (the
entrance loss, friction along the slit, the pressure regained after the exit), the pressure the air puts on
the fold surfaces, and where the jet leaves the wall (separation). These are taken from measurements on the M5
physical model of the glottis (a 7.5 x Plexiglas glottis, values given at life size):

- Fulcher, Scherer & Powell 2011, JASA 129:1548 (PMC3078031): flow, entrance loss k_ent and exit coefficient
  k_ex for a uniform slit, gaps 0.005-0.32 cm, pushes 1-25 cm H2O (Tables I, II; below as M5_TABLE).
- Fulcher & Scherer 2011, JASA 130:1597 (PMC3188973): at small gaps the entrance loss grows as 1/gap.
- Li, Scherer et al. 2012, JASA 131:1371 (PMC3292608); Alipour & Scherer 2004: in a widening glottis the jet
  leaves where the gap is 1.05-2.24 x its narrowest (mean 1.43; Alipour & Scherer 1.1-1.9, mean 1.47).

Table caveat (from the reading): the columns were re-assigned after HTML extraction (two anchors and a third
paper's value agree); flows are life-size cm^3/s.

Units: cgs (cm, g, s, dyn/cm^2). 1 cm H2O = 980.665 dyn/cm^2.
"""
import numpy as np

RHO_M5 = 1.21e-3      # the M5 paper's air density (room air)
MU = 1.81e-4          # air viscosity, g/(cm s)
CMH2O = 980.665       # dyn/cm^2 per cm H2O
L_M5 = 1.2            # M5 glottis length (into the page), cm
T_M5 = 0.30           # M5 straight-slit depth, entrance tap 6 (0.211) to exit tap 13 (0.511), cm

# d (cm) -> {push (cm H2O): (flow cm^3/s, k_ent, k_ex)}
_P = (3, 5, 10, 15, 25)
_ROWS = {
    0.005: ([1.0, 1.9, 4.2, 6.3, 10.5], [17.553, 8.578, 3.782, 2.768, 1.927], [-0.723, -1.103, -0.567, -0.346, -0.077]),
    0.0075: ([2.3, 4.3, 9.2, 13.8, 22.1], [9.624, 5.343, 3.004, 2.373, 1.920], [-1.313, -0.397, 0.114, 0.194, 0.228]),
    0.01: ([6.1, 10.2, 19.6, 27.3, 40.2], [3.862, 2.744, 2.007, 1.790, 1.601], [0.211, 0.279, 0.268, 0.257, 0.218]),
    0.02: ([29.7, 41.6, 64.7, 82.8, 113], [1.743, 1.602, 1.447, 1.378, 1.291], [0.275, 0.219, 0.167, 0.146, 0.111]),
    0.04: ([80.7, 106, 161, 204], [1.337, 1.338, 1.201, 1.134], [0.140, 0.108, 0.101, 0.071]),
    0.08: ([180, 231, 336, 416], [1.298, 1.320, 1.274, 1.254], [0.079, 0.078, 0.066, 0.057]),
    0.16: ([420, 552, 826, 1055], [1.096, 1.058, 0.943, 0.870], [0.064, 0.055, 0.035, 0.028]),
}
M5_TABLE = []
for d, (U, ke, kx) in _ROWS.items():
    for i in range(len(U)):
        M5_TABLE.append((d, _P[i], U[i], ke[i], kx[i]))
for p, U, ke, kx in ((1, 563, 0.931, 0.079), (3, 1060, 0.800, 0.061), (5, 1460, 0.687, 0.043)):
    M5_TABLE.append((0.32, p, U, ke, kx))
M5_TABLE = np.array(M5_TABLE)   # columns: d, P (cm H2O), U, k_ent, k_ex

# Where the jet leaves a widening glottis: gap at separation / narrowest gap (Li et al. 2012; Alipour & Scherer 2004)
SEP_RATIO_MEASURED = dict(lo=1.05, hi=2.24, mean=1.43, mean_alipour=1.47, lossless_theory=1.09)


def push_needed(U, d, L, T, rho, c_kin, t_visc):
    """Transglottal push (dyn/cm^2) for flow U through a slit of gap d, length L, depth T.

    Two measured effects: a kinetic loss c_kin x (1/2) rho u^2 (entrance loss minus the pressure regained after the
    exit) and friction along the slit, 12 mu (t_visc x T) U / (L d^3) (Poiseuille between plates; t_visc is how much
    of the depth acts as a plate pair, including the developing flow at the entrance)."""
    u = U / (L * d)
    return c_kin * 0.5 * rho * u * u + 12.0 * MU * (t_visc * T) * U / (L * d ** 3)


def flow_for(P, d, L, T, rho, c_kin, t_visc):
    """Solve push_needed(U) = P for U >= 0 (a quadratic)."""
    a = c_kin * 0.5 * rho / (L * d) ** 2
    b = 12.0 * MU * t_visc * T / (L * d ** 3)
    return (-b + np.sqrt(b * b + 4 * a * P)) / (2 * a)


def fit_m5(tab=M5_TABLE, dmax=0.16):
    """Fit c_kin and t_visc to the measured M5 flows (log-flow least squares), gaps <= dmax."""
    from scipy.optimize import least_squares
    m = tab[:, 0] <= dmax
    d, P, U = tab[m, 0], tab[m, 1] * CMH2O, tab[m, 2]

    def res(x):
        return np.log(flow_for(P, d, L_M5, T_M5, RHO_M5, x[0], x[1]) / U)
    r = least_squares(res, [1.0, 1.0], bounds=([0.1, 0.05], [5.0, 5.0]))
    return dict(c_kin=float(r.x[0]), t_visc=float(r.x[1]))


def check_m5(c_kin, t_visc, tab=M5_TABLE):
    d, P, U = tab[:, 0], tab[:, 1] * CMH2O, tab[:, 2]
    Up = flow_for(P, d, L_M5, T_M5, RHO_M5, c_kin, t_visc)
    return d, tab[:, 1], U, Up, 100 * (Up / U - 1)


def reynolds(U, L, rho=1.14e-3):
    """Slit Reynolds number u d / nu = U / (L nu)."""
    return U / (L * MU / rho)
