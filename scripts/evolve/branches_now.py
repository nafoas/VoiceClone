"""Measure (and, with WAV=path, write) his clip | the main mouth now | branch 1 (final) | branch 2 (its best now)."""
import json, os, pickle, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "scripts/evolve"))
import branch as B, anatomy as A
OUT = ROOT / "out/evolve"; S = json.load(open(OUT / "branch_state.json"))
B._init(); J = B._W["J"]
y_main = np.load(OUT / "phrase1id_best.npy")
b1 = [b for b in S["branches"] if b["tag"] == "branch_1"][0]; y_b1 = np.load(OUT / "branch_1_best.npy")
b2 = [b for b in S["branches"] if b["tag"] == "branch_2"][0]
P = pickle.load(open(OUT / "branch_2_close_es.pkl", "rb")); z = np.array(P["best"][1]); n = len(z) - len(b2["knobs"])
a2 = A.merged(b2.get("base_anatomy") or {}, {k: float(v) for k, v in zip(b2["knobs"], z[n:])})
cache = OUT / "branch_2_now.npy"
if cache.exists() and os.environ.get("WAV"):
    y_b2 = np.load(cache)
else:
    y_b2 = B._render((z[:n], a2)); np.save(cache, y_b2)
res = {}
for name, y, an in [("main", y_main, {}), ("branch_1", y_b1, b1["result"]["anatomy"]), ("branch_2", y_b2, a2)]:
    m = J.measure(y); o = J.compare(y, m)
    res[name] = dict(total=round(o["score"], 3), families={k: round(v, 2) for k, v in o["families"].items()},
                     sounds={f"{l}": [d, L] for l, d, L in J.per_sound(y, m)}, anatomy={k: round(v, 3) for k, v in an.items()},
                     size=A.describe(an), small=round(A.smallness(an), 3))
res["as_built"] = A.describe({})
print(json.dumps(res, indent=1, ensure_ascii=False))
if os.environ.get("WAV"):
    B.listening3([y_main, y_b1, y_b2], os.environ["WAV"]); print("wrote", os.environ["WAV"])
