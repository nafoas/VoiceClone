"""Footing ladder, rung 1: VocalTractLab's own full human synthesizer (its JD3 speaker: 3D articulation from MRI, its
own nose, its own vocal folds) saying phrase 1 on his timing, as SAMPA: n a n 6 m u n i S (ɐ˞+ɹ -> 6, ã -> a, ũ -> u).
Writes out/footing/: p1_human.wav (its own adult pitch), p1_human_hi.wav (his pitch: ~277 Hz, 215 Hz from the second n,
~264 Hz from the u), and p1_tubes.npz (its tube shapes every 2.5 ms, for render_footing.py / render_folds.py).
Run from the repo root: python scripts/footing/vtl_human.py"""
import os, re
import numpy as np
import vocaltractlab_cython as v

OUT = "out/footing"; os.makedirs(OUT, exist_ok=True)
TAG = os.environ.get("TAG", "")          # e.g. TAG=prince with SPEAKER=out/footing/prince_vtl.speaker
if os.environ.get("SPEAKER"):
    from vocaltractlab_cython.VocalTractLabApi import _initialize, _close
    _close(); _initialize(os.environ["SPEAKER"])
# his labels (build_catalogue.PHRASES[0]): n .05-.155, ã -.30, n -.375, ɐ˞ -.47, ɹ -.52, m -.61, ũ -.73, n -.79, iː -.99, ɕ 1.02-1.11
SEGS = [("", 0.05), ("n", 0.105), ("a", 0.145), ("n", 0.075), ("6", 0.145), ("m", 0.09), ("u", 0.12), ("n", 0.06),
        ("i", 0.23), ("S", 0.09), ("", 0.1)]
with open(f"{OUT}/p1{TAG}.seg", "w") as f:
    for p, d in SEGS:
        f.write(f"name = {p}; duration_s = {d};\n")
v.phoneme_file_to_gesture_file(f"{OUT}/p1{TAG}.seg", f"{OUT}/p1{TAG}.ges")
v.gesture_file_to_audio(f"{OUT}/p1{TAG}.ges", f"{OUT}/p1{TAG}_human.wav")
v.gesture_file_to_motor_file(f"{OUT}/p1{TAG}.ges", f"{OUT}/p1{TAG}.tract")
F0 = '''  <gesture_sequence type="f0-gestures" unit="st">
    <gesture value="97.400000" slope="0.000000" duration_s="0.280000" time_constant_s="0.020000" neutral="0" />
    <gesture value="93.000000" slope="0.000000" duration_s="0.330000" time_constant_s="0.020000" neutral="0" />
    <gesture value="96.600000" slope="0.000000" duration_s="0.600000" time_constant_s="0.020000" neutral="0" />
  </gesture_sequence>
'''   # semitones re 1 Hz: 97.4 = 277 Hz, 93.0 = 215 Hz, 96.6 = 264 Hz
g = re.sub(r'  <gesture_sequence type="f0-gestures".*?</gesture_sequence>\n', F0, open(f"{OUT}/p1{TAG}.ges").read(), flags=re.S)
open(f"{OUT}/p1{TAG}_hi.ges", "w").write(g)
v.gesture_file_to_audio(f"{OUT}/p1{TAG}_hi.ges", f"{OUT}/p1{TAG}_human_hi.wav")
L = [l for l in open(f"{OUT}/p1{TAG}.tract") if not l.startswith("#")]
n = int(L[1]); rows = L[2:]
T = np.array([[float(x) for x in rows[2 * i + 1].split()] for i in range(n)])
out = {k: [] for k in ("len", "area", "art", "inc", "tts", "vel")}
for t in T:
    s = v.tract_state_to_tube_state(t)
    for k, key in (("len", "tube_length"), ("area", "tube_area"), ("art", "tube_articulator"), ("inc", "incisor_position"),
                   ("tts", "tongue_tip_side_elevation"), ("vel", "velum_opening")):
        out[k].append(s[key])
np.savez(f"{OUT}/p1{TAG}_tubes.npz", **{k: np.array(x) for k, x in out.items()}, tract=T)
print("wrote", OUT, n, "frames")
