"""A wave's summary: survivors by size, the closest misses, the unscored that the rejudge takes.
    python scripts/onemouth/step8_wave_report.py fake|his"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]
mode = sys.argv[1]
R = [json.loads(l) for l in open(ROOT / f"out/onemouth/step8_game_{mode}_wave1.jsonl") if l.strip()]
b = R[0]["bound"]
sv = sorted([r for r in R if r["survives"]], key=lambda r: r["chi2"])
un = [r for r in R if r["chi2"] is None]
rj = [r for r in un if r["search"].get("ok") and r["search"].get("chi2_search", np.inf) <= 2 * b]
print(f"{len(R)} played, bound {b:.1f}; {len(sv)} survive; {len(un)} unscored ({len(rj)} within 2x the bound by the search)")
print("survivors (cid, tube cm, misfit):", [(r["cid"], round(r["tube_cm"], 1), round(r["chi2"], 1)) for r in sv])
t = np.array([r["tube_cm"] for r in sv])
if len(t):
    print(f"survivors' tubes: {t.min():.1f}-{t.max():.1f} cm, median {np.median(t):.1f}")
edges = [4, 6, 8, 9, 10, 11, 12, 14, 17, 20.01]
for lo, hi in zip(edges[:-1], edges[1:]):
    s = [r for r in R if lo <= r["tube_cm"] < hi]
    sc = [r["chi2"] for r in s if r["chi2"] is not None]
    print(f"  {lo:5.1f}-{hi:5.1f} cm: {len(s):3d} played, {sum(r['survives'] for r in s):2d} survive, best "
          f"{min(sc) if sc else float('nan'):7.1f}")
miss = sorted([r for r in R if r["chi2"] is not None and not r["survives"]], key=lambda r: r["chi2"])[:8]
print("closest misses:", [(r["cid"], round(r["tube_cm"], 1), round(r["chi2"], 1)) for r in miss])
print("to rejudge:", [(r["cid"], round(r["tube_cm"], 1), round(r["search"]["chi2_search"], 1)) for r in rj])
