"""How VTL times an N, M, D and L (its own planner: .seg -> gestures -> motor file, JD3 man): when the velum opens
and closes against the oral seal, and how fast the seal opens at the release. Writes out/takeapart/vtl_timing.json."""
import json, sys
from pathlib import Path
import numpy as np
import vocaltractlab_cython as v
ROOT = Path(__file__).resolve().parents[2]; D = ROOT / "out/takeapart"
DT = 110 / 44100


def states(fn):
    rows = []
    for l in open(fn).read().split("\n"):
        try:
            rows.append([float(x) for x in l.split()])
        except ValueError:
            pass
    rows = [r for r in rows if len(r) in (11, 19)]
    return np.array([r for r in rows if len(r) == 19])


res = {}
for w, art in (("ana", 1), ("ama", 3), ("ada", 1), ("ala", 1)):
    S = states(D / f"{w}.mot"); seal = []; vel = []
    for s in S:
        ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
        a = np.array(ts["tube_area"]); ar = np.array(ts["tube_articulator"])
        m = (ar == art) & (np.arange(40) >= 20)
        seal.append(a[m].min() if m.any() else a[20:].min()); vel.append(float(ts["velum_opening"]))
    seal = np.array(seal); vel = np.array(vel); t = np.arange(len(seal)) * DT
    closed = np.where(seal <= 0.001)[0]
    r = {"t": [round(x, 4) for x in t], "seal": [round(float(x), 5) for x in seal], "velum": [round(x, 4) for x in vel]}
    if len(closed):
        c0, c1 = closed[0], closed[-1]
        r["seal_on"] = round(t[c0], 4); r["seal_off"] = round(t[c1], 4); r["seal_ms"] = round((t[c1] - t[c0]) * 1000, 1)
        r["release_area_cm2_after_ms"] = {ms: round(float(seal[min(c1 + int(round(ms / 2.5)), len(seal) - 1)]), 4) for ms in (2.5, 5, 10, 20, 40)}
        r["closing_area_cm2_before_ms"] = {ms: round(float(seal[max(c0 - int(round(ms / 2.5)), 0)]), 4) for ms in (2.5, 5, 10, 20, 40)}
    vo = np.where(vel > 0.05)[0]
    if len(vo):
        r["velum_open_from"] = round(t[vo[0]], 4); r["velum_open_to"] = round(t[vo[-1]], 4); r["velum_max_cm2"] = round(float(vel.max()), 3)
    res[w] = r
    print(w, {k: r[k] for k in r if k not in ("t", "seal", "velum")})
json.dump(res, open(D / "vtl_timing.json", "w"), indent=1)
