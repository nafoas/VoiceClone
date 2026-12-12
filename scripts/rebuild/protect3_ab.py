"""BUN_REBUILD §11: what carried the protected search's gain. From its end point (out/rebuild/protect3.json), each group
of changes (the nose's sizes, one by one; the side-space sites; the open parts; each sound's articulators) put back to
its start, alone. Run from the repo root after protect3.py: python scripts/rebuild/protect3_ab.py"""
import json, sys
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import protect3 as P
L = json.load(open(ROOT / "out/rebuild/protect3.json")); P.FIXED.update(L["fixed"])
c4 = json.load(open(ROOT / "out/rebuild/capacity3d.json")); sh4 = c4["shared"]
fin_sh = dict(L["shared"]); fin_p = [L["poses"][g] for g in P.TAGS]
st_sh = dict(ostium_L=sh4["ostium_L"], ostium_R=sh4["ostium_R"], recess_L=sh4["recess_L"], recess_R=sh4["recess_R"],
             congest=min(sh4["congest"], 0.9), do2_neck=sh4["do2_neck"], dcs_vol=sh4["dcs_vol"], length_x=1.0, vol_x=1.0,
             nostril_x=1.0, duct_len_x=1.0, duct_area_x=1.0, do2_vol_x=1.0, do2_surf_x=1.0,
             site_do2=P.B.FULL_SITES["do2"], site_recess=P.B.FULL_SITES["recess"], site_dcs=P.B.FULL_SITES["dcs"])
st_p = [{k: float(c4["best"][g]["pose"][k]) for k in ks} for g, ks in zip(P.TAGS, P.PK)]
groups = dict(sizes=["length_x", "vol_x", "nostril_x", "duct_len_x", "duct_area_x", "do2_vol_x", "do2_surf_x"],
              sites=["site_do2", "site_recess", "site_dcs"],
              open_parts=["ostium_L", "ostium_R", "recess_L", "recess_R", "congest", "do2_neck", "dcs_vol"])
def run(sh, ps, label):
    d = {g: P.sound(i, ps[i], sh, detail=True) for i, g in enumerate(P.TAGS)}
    print(f"{label:28s}", " | ".join(f"{g} {d[g]['score']:.2f}" for g in P.TAGS), f"| total {sum(d[g]['score'] for g in P.TAGS):.2f}", flush=True)
run(st_sh, st_p, "start")
run(fin_sh, fin_p, "final")
for name, ks in groups.items():
    sh = dict(fin_sh); sh.update({k: st_sh[k] for k in ks}); run(sh, fin_p, f"final, {name} back")
for k in groups["sizes"]:
    sh = dict(fin_sh); sh[k] = st_sh[k]; run(sh, fin_p, f"final, {k} back")
run(fin_sh, st_p, "final nose, start poses")
for i, g in enumerate(P.TAGS):
    ps = list(fin_p); ps[i] = st_p[i]; run(fin_sh, ps, f"final, {g} pose back")
print("pose changes:", {g: {k: round(fin_p[i][k] - st_p[i][k], 3) for k in P.PK[i] if abs(fin_p[i][k] - st_p[i][k]) > 0.01} for i, g in enumerate(P.TAGS)})
