"""The mold pilot's scale, as data files for its picture (the dashboard "The mold's pilot on his ũ: the scale").

Reads only what the pilot stored: each round's batch files (sounds, broken ones, hearings, processor time), the
rounds' logs (wall time), each gel's conformal file (how much of the box it kept), g4's pour of his ũ (how far each
number was narrowed), and the final listening file's checks (the four mouths). Distances are on the 36 measures
(MOLD_HIGH=1). Writes JSON {rows, meta} to out/onemouth/mold/scale/, each with this script's own text in meta.

    MOLD_HIGH=1 python scripts/onemouth/mold_scale.py
"""
import json
import os
import re
import sys
from pathlib import Path

os.environ.setdefault("MOLD_HIGH", "1")
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402
import mold_hm as H  # noqa: E402

AN = ROOT / "analysis/onemouth"
DST = B.SCR / "scale"
CODE = Path(__file__).read_text()
ROUNDS = [("r1", "Round 1", 2, 39.3), ("r1s", "The shell", 2, 60.7), ("r2", "Round 2", 2, 44.9),
          ("r3", "Round 3", 2, 42.7), ("f1", "Fine cast", 3, 35.3)]
PLAIN = {"w0": "tube width 1 (throat)", "w1": "tube width 2", "w2": "tube width 3", "w3": "tube width 4",
         "w4": "tube width 5", "w5": "tube width 6", "w6": "tube width 7", "w7": "tube width 8 (lips)",
         "velum": "soft palate opening", "mv_lips": "lips' movement", "mv_tongue": "tongue's movement",
         "mv_velum": "soft palate's movement", "ln_size": "fold size", "ln_push": "breath push", "gap": "fold gap",
         "ln_damp": "fold damping", "mv_push": "push's change", "ln_stiff": "fold stiffness",
         "d_ln_stiff": "stiffness's change", "lg_turb": "rough push", "lg_fc": "rough push's pitch",
         "asp_db": "breath level"}


def write(name, rows, inputs):
    DST.mkdir(parents=True, exist_ok=True)
    meta = [dict(label="mold_scale.py", value=CODE, type="code", lang="python"), dict(label="Input", value=inputs)]
    (DST / f"{name}.json").write_text(json.dumps(dict(rows=rows, meta=meta), indent=1))
    print(name, len(rows), "rows")


def main():
    rows, dist = [], []
    for tag, label, level, drawn in ROUNDS:
        n = bad = hear = 0
        cpu = 0.0
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            n += len(z["theta"])
            ok = z["ok"] if z["x"].shape[1] > 1 else np.zeros(len(z["theta"]), bool)
            bad += int((~ok).sum())
            hear += int(ok.sum()) * (1 + (z["xk"].shape[1] if "xk" in z.files else 0))
            cpu += float(np.sum(z["seconds"]))
        log = (B.SCR / f"{tag}.log").read_text(errors="ignore")
        wall = float(re.findall(r"(\d+)/\1 batches, ([\d.]+) min", log)[-1][1])
        _, D, _ = H.load_all(tag)
        d = D[np.isfinite(D)]
        dist.append(d)
        rows.append(dict(round=label, level=level, sounds=n, good=n - bad, broken=bad, hearings=hear,
                         processor_hours=round(cpu / 3600, 2), wall_minutes=wall, drawn_in_pct=drawn,
                         nearest_bars=round(float(d.min()), 2)))
    write("rounds", rows, "out/onemouth/mold/{r1,r1s,r2,r3,f1}/b*.npz and their logs")

    kept = [dict(step=0, after="Before any round", kept_pct=100.0)]
    for i, (g, c, after) in enumerate([("g1", "c2", "Round 1 and the shell"), ("g2", "c3", "Round 2"),
                                       ("g3", "c4", "Round 3"), ("g4", "c5", "The high band added")], 1):
        k = json.loads((AN / f"mold_conformal_{g}.json").read_text())[f"kept_with_{c}"]
        kept.append(dict(step=i, after=after, kept_pct=round(100 * k, 1)))
    write("kept", kept, "analysis/onemouth/mold_conformal_g{1,2,3,4}.json")

    d = np.concatenate(dist)
    edges = np.arange(1.5, 12.01, 0.25)
    c, _ = np.histogram(np.clip(d, None, 11.99), edges)
    write("distances", [dict(lo=float(a), hi=float(b), sounds=int(v)) for a, b, v in zip(edges[:-1], edges[1:], c)],
          "the same batch files; distance on the 36 measures (mold_hm.dist, MOLD_HIGH=1); 12 bars and over in the last bin")

    his = json.loads((AN / "mold_his_g4.json").read_text())["numbers"]
    nar = [dict(number=PLAIN[k], part="tube" if k in B.NAMES[:12] else "folds and breath",
                spread_pct=round(100 * v["spread_of_range"] / (1 / np.sqrt(12)), 1)) for k, v in his.items()]
    write("narrowing", nar, "analysis/onemouth/mold_his_g4.json (each number's spread / a flat spread over its range)")

    fin = json.loads((AN / "mold_pilot_listen_final.json").read_text())["check"]
    m = []
    for name, ck in fin.items():
        b = ck["bands_over_1_4k"]
        m.append(dict(mouth=name.split(",")[0], bars=round(ck["distance_bars"]["mean"], 2), pitch_hz=round(ck["mouth f0"]),
                      top_excess_db=round(float(np.mean(np.array(b["mouth"][1:]) - np.array(b["his"][1:]))), 1)))
    write("mouths", m, "analysis/onemouth/mold_pilot_listen_final.json")


if __name__ == "__main__":
    main()
