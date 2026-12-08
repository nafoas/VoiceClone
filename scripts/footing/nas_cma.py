"""Run from the repo root, e.g. HEAD=1 SRCNOTCH=6500:3:-22,12800:3:-12 BW=1.5,2,4,2 TUBES=out/footing/p1_prince_v17_tubes.npz BUNSIZE=0.8 BANK_TRIM_MS=20 LAB=n1 NOSEJ=models/candidates/night_nose_n1_isth035.json OUTJ=out.json python scripts/footing/nas_cma.py
Capacity (rule 1), wide: a held nasal (LAB n1/n2/m/n3) or vowel (a/ar/u/i/r: no closure) in the engine, CMA-ES over the 17 tract parameters within
VocalTractLab's ranges, closure kept (penalty above GAPMAX), cost = tones rms + bands (as capacity_vtl_n)."""
import os, sys, json
exec(open("scripts/footing/capacity_vtl_n.py").read().rsplit('if __name__ == "__main__":', 1)[0])
import numpy as np, cma
lab = os.environ.get("LAB", "n1"); t0, tm = SND[lab]; t = [q for q in M.T if round(q["t"][0], 3) == t0][0]
closure = "lips" if lab == "m" else ("tip" if lab.startswith("n") else "none")   # a vowel (a, ar, u, i, r): no closure
i = int(round(tm / DT)); s0 = D["tract"][i].copy(); vel = float(D["vel"][i]) * K * K
if os.environ.get("THROAT_FROM"):   # probe: the tongue root and hyoid (the throat) taken from another sound's shape
    _th = [NAMES.index(n) for n in ("TRX", "TRY", "HX", "HY")]; _o = SND[os.environ["THROAT_FROM"]][1]
    s0[_th] = D["tract"][int(round(_o / DT))][_th]; print("throat from", os.environ["THROAT_FROM"], np.round(s0[_th], 2).tolist())
if lab in VOW:   # a vowel: the velum held at least its VELA value (as the render)
    vel = max(vel, VOW[lab][3] * K * K)
GM = float(os.environ.get("GAPMAX", 0.002))
def cost(xn, verbose=False):
    s = s0.copy(); s[FREE] = LO[FREE] + np.clip(xn, 0, 1) * RNG[FREE]
    lv, bd, gap = held_of(s, t, vel, closure); e, k = err(lv, t)
    c = np.sqrt(np.mean(e ** 2)) + 0.5 * np.sqrt(np.mean((BW * (bd - HISBANDS[t0])) ** 2)) + 300 * max(gap - GM, 0)
    if verbose:
        print(f"   tones {np.sqrt(np.mean(e**2)):.1f} dB | H1..H4 {np.round(lv[:4],1).tolist()} (his {np.round(t['level'][:4],1).tolist()}) | bands {np.round(bd - HISBANDS[t0], 1).tolist()} | gap {gap:.4f} | cost {c:.2f}", flush=True)
    return float(c), s
x0 = np.clip((s0[FREE] - LO[FREE]) / RNG[FREE], 0.01, 0.99); print(f"{lab} start:"); cost(x0, True)
best = None
for seed in (3, 11):
    es = cma.CMAEvolutionStrategy(x0, float(os.environ.get("SIGMA", 0.12)), {"bounds": [0, 1], "popsize": 12, "maxiter": int(os.environ.get("ITERS", 25)), "verbose": -9, "seed": seed})
    while not es.stop():
        X = es.ask(); es.tell(X, [cost(x)[0] for x in X])
    c, s = cost(es.result.xbest, True); print(f" best (seed {seed}): cost {c:.2f}", flush=True)
    if best is None or c < best[0]:
        best = (c, s)
moved = {NAMES[j]: round(float(best[1][j] - s0[j]), 2) for j in FREE if abs(best[1][j] - s0[j]) > 0.05 * RNG[j]}
print("moved:", moved)
json.dump({lab: {"params": best[1].tolist(), "cost": best[0]}}, open(os.environ.get("OUTJ", "/dev/null"), "w"), indent=1)
