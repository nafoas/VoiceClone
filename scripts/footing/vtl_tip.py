"""VTL Prince: only the tongue tip makes the n (open problems 12, 17). His F2 after each n's release is flat at the
vowel's (~2240 Hz after the first n); VocalTractLab's n hauls the tongue body and jaw toward the ridge, so its F2
starts ~600 Hz high and swoops. Here, around each n (his labels), the tongue body, root, hyoid (and the jaw unless
JAW=0) are held at the NEXT vowel's tract parameters (raised-cosine in/out over RAMP s); the tip (TTX, TTY), its
sides, the lips and the velum keep the score's. Checks that the tip still seals.
Env: TUBES (in), SPEAKER, OUT (npz), JAW (1), RAMP (0.03), W (1.0: blend weight), NSEL ("0,1,2": which n's).
Run from the repo root: python scripts/footing/vtl_tip.py"""
import os
import numpy as np
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close

_close(); _initialize(os.environ.get("SPEAKER", "out/footing/prince_vtl_r.speaker"))
D = dict(np.load(os.environ.get("TUBES", "out/footing/p1_prince_r_tubes.npz")))
NAMES = [p["name"] for p in v.get_param_info("tract")]
BODY = ["HX", "HY", "TCX", "TCY", "TBX", "TBY", "TRX", "TRY"] + (["JX", "JA"] if os.environ.get("JAW", "1") == "1" else [])
BI = [NAMES.index(n) for n in BODY]; RAMP = float(os.environ.get("RAMP", 0.03)); WMAX = float(os.environ.get("W", 1.0))
NS = [(0.05, 0.155, "a"), (0.30, 0.375, "6_low"), (0.73, 0.79, "i")]   # his n's and the vowel after each
NS = [NS[int(q)] for q in os.environ.get("NSEL", "0,1,2").split(",")]   # which n's (0: first, 1: second, 2: last)
DT = 110 / 44100; T = D["tract"].copy(); t = np.arange(len(T)) * DT
for s0, s1, vw in NS:
    tgt = v.get_shape(vw, "tract")
    w = np.clip(np.minimum((t - (s0 - RAMP)) / RAMP, ((s1 + 0.04 + RAMP) - t) / RAMP), 0, 1); w = WMAX * (0.5 - 0.5 * np.cos(np.pi * w))
    for i in np.flatnonzero(w > 0):
        T[i, BI] = T[i, BI] + w[i] * (tgt[BI] - T[i, BI])
out = {k: [] for k in ("len", "area", "art", "inc", "tts", "vel")}
for s in T:
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
    for k, key in (("len", "tube_length"), ("area", "tube_area"), ("art", "tube_articulator"), ("inc", "incisor_position"),
                   ("tts", "tongue_tip_side_elevation"), ("vel", "velum_opening")):
        out[k].append(ts[key])
out = {k: np.array(x) for k, x in out.items()}
OUT = os.environ.get("OUT", "out/footing/p1_prince_tip_tubes.npz"); np.savez(OUT, **out, tract=T)
closed = out["area"][:, 20:].min(1) < 0.02; e = np.flatnonzero(np.diff(closed.astype(int)))
print(f"body {BODY} -> {OUT}: closures", " ".join(f"{'close' if closed[i + 1] else 'open'} {(i + 1) * DT:.3f}" for i in e))
