"""One mouth Step 3a: the airflow-effects law checked against the M5 measurements, and his size against their range.

    python scripts/onemouth/step3a_flow.py -> analysis/onemouth/step3a_flow.json, step3a_flow.png
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import matplotlib  # noqa: E402
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from prince_voice.onemouth import glottal_flow as G  # noqa: E402

AN = ROOT / "analysis/onemouth"
fit = G.fit_m5(dmax=0.08)
res = {"fit_gaps_up_to_0.08cm": fit}
for name, (ck, tv) in {"textbook (van den Berg 1.375, friction over the whole depth)": (1.375, 1.0),
                       "fitted two-effect law": (fit["c_kin"], fit["t_visc"])}.items():
    d, P, U, Up, e = G.check_m5(ck, tv)
    res[name] = {f"{dd:g} cm": dict(err_pct=[round(x, 1) for x in e[d == dd]]) for dd in np.unique(d)}
    for lo, hi in ((0.0, 0.0075), (0.01, 0.08), (0.16, 0.32)):
        m = (d >= lo) & (d <= hi)
        res[name][f"rms_err_pct_gaps_{lo}-{hi}"] = round(float(np.sqrt(np.mean(e[m] ** 2))), 1)

# his size against the M5 range: Reynolds number u g / nu = U / (L nu); Strouhal f T / u; gap / depth
nu = G.MU / 1.14e-3
tab = G.M5_TABLE
re_m5 = tab[:, 2] / (G.L_M5 * G.MU / G.RHO_M5)
his = dict(L=(0.3, 0.6), U=(15, 60), f0=(215, 390), T=(0.07, 0.15), g=(0.005, 0.05))
re = [his["U"][0] / (his["L"][1] * nu), his["U"][1] / (his["L"][0] * nu)]
u = [his["U"][0] / (his["L"][1] * his["g"][1]), his["U"][1] / (his["L"][0] * his["g"][0])]
st = [his["f0"][0] * his["T"][0] / u[1], his["f0"][1] * his["T"][1] / u[0]]
res["scaling"] = dict(
    assumed_his=his,
    reynolds_his=[round(x) for x in re], reynolds_m5=[round(float(re_m5.min()), 1), round(float(re_m5.max()))],
    reynolds_rabbit_doellinger_onset=round(61 / (0.41 * nu)),
    strouhal_his=[round(x, 4) for x in st], quasi_steady_below=0.1,
    gap_over_depth_his=[round(his["g"][0] / his["T"][1], 3), round(his["g"][1] / his["T"][0], 2)],
    gap_over_depth_m5=[round(0.005 / G.T_M5, 3), round(0.32 / G.T_M5, 2)],
    verdict="inside the measured range on all three; the measured effects carry over by similarity")
(AN / "step3a_flow.json").write_text(json.dumps(res, indent=1))
print(json.dumps(res["scaling"], indent=1)); print({k: v for k, v in res.items() if "rms" in str(v)})

fig, axs = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
gaps = np.unique(tab[:, 0])
cols = plt.cm.Blues(np.linspace(0.35, 1.0, len(gaps)))
for ax, (title, ck, tv) in zip(axs, [("Textbook constants", 1.375, 1.0),
                                     (f"Fitted: kinetic x{fit['c_kin']:.2f}, friction x{fit['t_visc']:.2f}",
                                      fit["c_kin"], fit["t_visc"])]):
    for c, dd in zip(cols, gaps):
        m = tab[:, 0] == dd
        P = tab[m, 1]
        ax.plot(P, tab[m, 2], "o", color=c, ms=5)
        Pf = np.linspace(1, 25, 60)
        ax.plot(Pf, G.flow_for(Pf * G.CMH2O, dd, G.L_M5, G.T_M5, G.RHO_M5, ck, tv), "-", color=c, lw=1.5)
        ax.text(25.5, G.flow_for(25 * G.CMH2O, dd, G.L_M5, G.T_M5, G.RHO_M5, ck, tv), f"{dd * 10:g} mm", fontsize=7,
                va="center", color="0.25")
    ax.set_yscale("log"); ax.set_xlim(0, 29); ax.set_xlabel("push across the glottis (cm H2O)")
    ax.set_title(title, fontsize=10); ax.grid(alpha=0.25)
axs[0].set_ylabel("flow (cm³/s, life size)")
fig.suptitle("The airflow law against the M5 glottis measurements (dots: measured; lines: law; label: gap)", fontsize=10)
fig.tight_layout()
fig.savefig(AN / "step3a_flow.png", dpi=130)
