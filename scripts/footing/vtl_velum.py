"""VTL Prince: keep the velum open until each nasal's release. VocalTractLab's own timing (its velic gestures, from
a human's phoneme-to-gesture rules) shuts the velum 20-30 ms before the tongue tip or lips let go, so each of our
nasals ended with nose and mouth both shut, a brief stop his murmurs don't have (his 2-4 kHz runs on to the release).
Here the velum's motor parameters (VO, VS) are held at their murmur value from its peak to each release (the first
frame the closure opens), then returned to the score's over RAMP s (raised cosine). Nothing else changes.
Env: TUBES (in, with "tract"), SPEAKER, OUT (npz), RAMP (0.025), HOLD (0.0: s past the release before the return).
Run from the repo root: python scripts/footing/vtl_velum.py"""
import os
import numpy as np
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close

_close(); _initialize(os.environ.get("SPEAKER", "models/candidates/prince_vtl_r.speaker"))
D = dict(np.load(os.environ["TUBES"])); T = D["tract"].copy(); DT = 110 / 44100; t = np.arange(len(T)) * DT
NAMES = [p["name"] for p in v.get_param_info("tract")]; VI = [NAMES.index("VO"), NAMES.index("VS")]
RAMP = float(os.environ.get("RAMP", 0.025)); HOLD = float(os.environ.get("HOLD", 0.0))
# his nasals (label start, end) and where the closure is: the tip (sections 24-38) or the lips (38-)
NAS = [(0.05, 0.155, "tip"), (0.30, 0.375, "tip"), (0.52, 0.61, "lips"), (0.73, 0.79, "tip")]
A = D["area"]
for s0, s1, where in NAS:
    gap = A[:, 24:38].min(1) if where == "tip" else A[:, 38:].min(1)
    win = np.flatnonzero((t >= s0 - 0.02) & (t <= s1 + 0.05))
    shut = win[gap[win] < 0.02]
    rel = int(shut.max()) + 1   # first open frame after the closure
    pk = int(win[np.argmax(D["vel"][win][: np.searchsorted(win, rel)])])   # the velum's widest point in the murmur
    held = T[pk, VI].copy(); r1 = rel + int(round(HOLD / DT)); nr = max(int(round(RAMP / DT)), 1)
    for i in range(pk, min(r1 + nr, len(T))):
        w = 1.0 if i <= r1 else 0.5 + 0.5 * np.cos(np.pi * (i - r1) / nr)
        T[i, VI] = np.maximum(T[i, VI], T[i, VI] + w * (held - T[i, VI]))
    print(f"{where:4} {s0:.2f}-{s1:.3f}: velum held from {pk * DT:.3f} to the release {rel * DT:.3f}, back over {RAMP * 1000:.0f} ms")
out = {k: [] for k in ("len", "area", "art", "inc", "tts", "vel")}
for s in T:
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
    for k, key in (("len", "tube_length"), ("area", "tube_area"), ("art", "tube_articulator"), ("inc", "incisor_position"),
                   ("tts", "tongue_tip_side_elevation"), ("vel", "velum_opening")):
        out[k].append(ts[key])
out = {k: np.array(x) for k, x in out.items()}
np.savez(os.environ["OUT"], **out, tract=T)
print("->", os.environ["OUT"])
