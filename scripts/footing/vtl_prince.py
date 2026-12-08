"""VTL Prince, step 2: his tongue tip moves later and faster than VocalTractLab's human default. VocalTractLab
starts the tip's closure ~90 ms before the closure and holds it ~40 ms past his release; that drags his "u" and "ar"
toward the n (F2 +700 Hz). Each tip gesture's start is moved later by DLY s (one per closure, comma-separated) and its end earlier by ADV s, and the tip's
time constant set to TC s, so that closure and release stay on his labels (checked here). Reads the gestural score
written by vtl_human.py (SPEAKER=out/footing/prince_vtl.speaker TAG=_prince). Writes out/footing/p1{OUT}.ges/.tract,
p1{OUT}_tubes.npz. Env: DLY, ADV, TC, OUT, GES (the input score), VELEND ("t,t,..": end each open velic gesture
there, his nasals' releases: VocalTractLab's own timing shuts the velum 20-30 ms before the tip lets go). Run from the repo root: python scripts/footing/vtl_prince.py"""
import os, re
import numpy as np
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close

DLY = [float(q) for q in os.environ.get("DLY", "0,0.025,0.03").split(",")]; ADV = float(os.environ.get("ADV", 0.0)); TC = float(os.environ.get("TC", 0.008))
OUT = os.environ.get("OUT", "_prince3"); D = "out/footing"
_close(); _initialize(os.environ.get("SPEAKER", f"{D}/prince_vtl.speaker"))
g = open(os.environ.get("GES", f"{D}/p1_prince.ges")).read()
m = re.search(r'(<gesture_sequence type="tongue-tip-gestures"[^>]*>\n)(.*?)(  </gesture_sequence>)', g, re.S)
rows = re.findall(r'<gesture value="([^"]*)" slope="([^"]*)" duration_s="([^"]*)" time_constant_s="([^"]*)" neutral="([^"]*)" />', m.group(2))
# absolute boundaries, then move each closure's start later and its end earlier (the neutral gaps absorb it)
t = np.r_[0, np.cumsum([float(r[2]) for r in rows])]
ci = 0
for i, r in enumerate(rows):
    if r[4] == "0" and "closure" in r[0]:
        t[i] += DLY[min(ci, len(DLY) - 1)]; ci += 1
        t[i + 1] -= ADV
new = "".join(f'    <gesture value="{r[0]}" slope="{r[1]}" duration_s="{t[i + 1] - t[i]:.6f}" time_constant_s="{TC if r[4] == "0" else float(r[3]):.6f}" neutral="{r[4]}" />\n'
              for i, r in enumerate(rows))
g = g[: m.start(2)] + new + g[m.end(2):]
if os.environ.get("VELEND"):   # the velum stays open until each nasal's release (his label ends, comma-separated)
    VE = [float(q) for q in os.environ["VELEND"].split(",")]
    mv = re.search(r'(<gesture_sequence type="velic-gestures"[^>]*>\n)(.*?)(  </gesture_sequence>)', g, re.S)
    vr = re.findall(r'<gesture value="([^"]*)" slope="([^"]*)" duration_s="([^"]*)" time_constant_s="([^"]*)" neutral="([^"]*)" />', mv.group(2))
    vt = np.r_[0, np.cumsum([float(r[2]) for r in vr])]; k = 0
    for i, r in enumerate(vr):
        if r[4] == "0" and k < len(VE):   # an open (non-neutral) velic gesture: end it at the release (the last one too)
            vt[i + 1] = max(VE[k], vt[i] + 0.01); k += 1
    vt = np.maximum.accumulate(vt)
    newv = "".join(f'    <gesture value="{r[0]}" slope="{r[1]}" duration_s="{max(vt[i + 1] - vt[i], 0.001):.6f}" time_constant_s="{float(r[3]):.6f}" neutral="{r[4]}" />\n'
                   for i, r in enumerate(vr))
    g = g[: mv.start(2)] + newv + g[mv.end(2):]
    print("velic gestures end at", np.round(vt, 4).tolist())
open(f"{D}/p1{OUT}.ges", "w").write(g)
v.gesture_file_to_motor_file(f"{D}/p1{OUT}.ges", f"{D}/p1{OUT}.tract")
L = [l for l in open(f"{D}/p1{OUT}.tract") if not l.startswith("#")]
n = int(L[1]); T = np.array([[float(x) for x in L[2:][2 * i + 1].split()] for i in range(n)])
out = {k: [] for k in ("len", "area", "art", "inc", "tts", "vel")}
for s in T:
    ts = v.tract_state_to_tube_state(s)
    for k, key in (("len", "tube_length"), ("area", "tube_area"), ("art", "tube_articulator"), ("inc", "incisor_position"),
                   ("tts", "tongue_tip_side_elevation"), ("vel", "velum_opening")):
        out[k].append(ts[key])
out = {k: np.array(x) for k, x in out.items()}
np.savez(f"{D}/p1{OUT}_tubes.npz", **out, tract=T)
dt = 110 / 44100; closed = out["area"][:, 20:].min(1) < 0.02
e = np.flatnonzero(np.diff(closed.astype(int)))
print(f"DLY {DLY} ADV {ADV} TC {TC}: closures", " ".join(f"{'close' if closed[i + 1] else 'open'} {(i + 1) * dt:.3f}" for i in e),
      "| his: close .05 open .155, close .30 open .375, m .52-.61, close .73 open .79")
