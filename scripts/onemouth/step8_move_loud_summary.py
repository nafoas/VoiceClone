"""The movement test on the fakes remade with each frame's loudness kept (Da Boss 12-24, "yes"), summed up beside the
first test's: each fake's one-at-a-time path (held-back misfit), the movements kept by the ũ's margin (about 5, Da
Boss 12-24, "Replay with all four"), what they found against the truth, and the chance spread (single movements on
the three still fakes, against none).

    python scripts/onemouth/step8_move_loud_summary.py   -> analysis/onemouth/step8_move_test_loud_summary.json
"""
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
MARGIN = 5.0
FAKES = ["fake", "still1", "still2", "movefake", "movefake2"]
TRUTH = {"movefake": dict(lips=0.6, velum=0.08, push=0.2), "movefake2": dict(push=0.2, lips=0.6, velum=-0.1)}


def rows_of(path):
    p = Path(path)
    if not p.exists():
        return []
    if p.suffix == ".jsonl":
        return [json.loads(l) for l in open(p) if l.strip()]
    return json.loads(p.read_text())


def table(rows):
    import step8_move as MV
    out = {}
    for m in FAKES:
        R = {}
        for r in rows:                       # the last row of each set counts (a refit by the nesting rule replaces)
            if r["mode"] == m and r["starts"] == "game":
                R[r["grain"]] = r
        R = {g: r for g, r in R.items() if r.get("ok")}
        if "none" not in R:
            continue
        pth = MV.path(R)
        steps = [dict(set=MV.key(s), test=r["chi2_test"], fit=r["chi2_fit"],
                      move=dict(zip(s, [round(v, 3) for v in r.get("move") or []]))) for s, r in pth]
        kept = steps[0]
        for st in steps[1:]:
            if kept["test"] - st["test"] >= MARGIN:
                kept = st
            else:
                break
        single = {g: R[g]["chi2_test"] - R["none"]["chi2_test"] for g in MV.PHYS if g in R}
        out[m] = dict(path=steps, kept=kept, single_minus_none=single, all_widths=R.get("all", {}).get("chi2_test"))
        if m in TRUTH:
            out[m]["truth"] = TRUTH[m]
        tr = [r for r in rows if r["mode"] == m and r["starts"] == "truth" and r.get("ok")]
        if tr:
            out[m]["from_true_folds"] = {r["grain"]: dict(test=r["chi2_test"], fit=r["chi2_fit"],
                                                          move=[round(v, 3) for v in r.get("move") or []]) for r in tr}
    gains = [v for m in ("fake", "still1", "still2") if m in out for v in out[m]["single_minus_none"].values()]
    chance = dict(n=len(gains), mean=float(np.mean(gains)) if gains else None,
                  sd=float(np.std(gains, ddof=1)) if len(gains) > 1 else None,
                  best_gain=float(-min(gains)) if gains else None, worst_loss=float(max(gains)) if gains else None)
    return out, chance


def main():
    new, ch_new = table(rows_of(SCR / "step8_move_joint_loud.jsonl"))
    old, ch_old = table(rows_of(OUT / "step8_move_joint.json"))
    res = dict(margin=MARGIN, loud=new, chance_loud=ch_new, first_test=old, chance_first_test=ch_old)
    (OUT / "step8_move_test_loud_summary.json").write_text(json.dumps(res, indent=1))
    for m in FAKES:
        if m in new:
            p = " -> ".join(f"{s['set']} {s['test']:.1f}" for s in new[m]["path"])
            print(f"{m:10s} loud: {p}\n{'':10s}   kept {new[m]['kept']['set']} {new[m]['kept']['move']}")
        if m in old:
            p = " -> ".join(f"{s['set']} {s['test']:.1f}" for s in old[m]["path"])
            print(f"{'':10s} first: {p}  (kept {old[m]['kept']['set']})")
    print("chance, loud:", ch_new)
    print("chance, first test:", ch_old)


if __name__ == "__main__":
    main()
