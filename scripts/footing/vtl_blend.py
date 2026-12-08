"""VTL Prince: blend the motor parameters toward a fitted shape over a window of his time (VocalTractLab's gesture
model ignores shapes it doesn't know, e.g. vtl_r.py's "r"). Raised-cosine in over RAMP s, held, out over RAMP s;
velum (VO, VS) untouched; the lips never open wider than the score has them (LD = min), so the m still closes on time.
Env: TUBES (in), SHAPE ("r") or PJSON + KEY (a fitted shape's params), SPEAKER (holding it), WIN ("0.46:0.505"), RAMP (0.02), OUT (npz),
LDMIN (1: lips never wider than the score's; 0 for a vowel's fitted lips), W (1.0: how far toward the shape),
PARAMS ("LD,LP": blend only these motor parameters, e.g. carry a vowel's lip rounding through the next consonant).
Frames outside the window keep the input's tubes exactly (12-08: a time-warped input, e.g. v17, has interpolated tubes).
KEEPSEAL (1): a frame sealed by the tongue in the input stays sealed in the blend (see below).
Run from the repo root: python scripts/footing/vtl_blend.py"""
import os
import numpy as np
import vocaltractlab_cython as v
from vocaltractlab_cython.VocalTractLabApi import _initialize, _close

_close(); _initialize(os.environ.get("SPEAKER", "out/footing/prince_vtl_r.speaker"))
D = dict(np.load(os.environ.get("TUBES", "out/footing/p1_prince3_tubes.npz")))
NAMES = [p["name"] for p in v.get_param_info("tract")]
if os.environ.get("PJSON"):   # a fitted shape's parameters from a json (e.g. capacity_vtl_n.py's, key KEY)
    import json
    tgt = np.array(json.load(open(os.environ["PJSON"]))[os.environ.get("KEY", "m")]["params"])
else:
    tgt = v.get_shape(os.environ.get("SHAPE", "r"), "tract")
w0, w1 = (float(q) for q in os.environ.get("WIN", "0.46:0.505").split(":")); RAMP = float(os.environ.get("RAMP", 0.02))
DT = 110 / 44100; T = D["tract"].copy(); t = np.arange(len(T)) * DT
w = np.clip(np.minimum((t - (w0 - RAMP)) / RAMP, ((w1 + RAMP) - t) / RAMP), 0, 1); w = float(os.environ.get("W", 1.0)) * (0.5 - 0.5 * np.cos(np.pi * w))
keep = [NAMES.index("VO"), NAMES.index("VS")]; LD = NAMES.index("LD")
if os.environ.get("PARAMS"):   # only these move; every other parameter keeps the score's
    keep = [j for j, nm in enumerate(NAMES) if nm not in os.environ["PARAMS"].split(",")]
TTY = NAMES.index("TTY"); TIPS = [NAMES.index(n) for n in ("TTX", "TTY", "TS1", "TS2", "TS3")]
TTYMAX = [p["max"] for p in v.get_param_info("tract")][TTY]


def tongue_gap(s):
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
    a = np.array(ts["tube_area"]); art = np.array(ts["tube_articulator"]); return a[art == 1].min()


nfix = 0
for i in np.flatnonzero(w > 0):
    s = T[i] + w[i] * (tgt - T[i]); s[keep] = T[i][keep]
    if os.environ.get("LDMIN", "1") == "1":   # the lips never wider than the score's (keeps an m's closure on time)
        s[LD] = min(s[LD], T[i][LD])
    # KEEPSEAL (default on, 12-08): where the input frame is sealed by the tongue, the blend keeps it sealed. Halfway
    # between two sealed tongue shapes need not be sealed, and v18-v19b's first and last n opened briefly inside their
    # closures (flaps: an extra release). The tip stays pressed to the ridge (TTY raised) while the body moves; failing
    # that, the input's tip.
    if os.environ.get("KEEPSEAL", "1") == "1" and tongue_gap(T[i]) <= 0.002 and tongue_gap(s) > 0.002:
        nfix += 1
        for dy in np.arange(0.05, 3.0, 0.05):
            s2 = s.copy(); s2[TTY] = min(s[TTY] + dy, TTYMAX)
            if tongue_gap(s2) <= 0.002:
                s = s2; break
        else:
            s[TIPS] = T[i][TIPS]
            if tongue_gap(s) > 0.002:
                s = T[i].copy()
    T[i] = s
if nfix:
    print("kept sealed:", nfix, "ramp frames")
out = {k: [] for k in ("len", "area", "art", "inc", "tts", "vel")}
for i, s in enumerate(T):
    if w[i] <= 0 and all(k in D for k in out):   # outside the window: the input's tubes exactly (a time-warped input's
        for k in out:                             # tubes are interpolated, not regenerable from its motor parameters)
            out[k].append(D[k][i])
        continue
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(s))
    for k, key in (("len", "tube_length"), ("area", "tube_area"), ("art", "tube_articulator"), ("inc", "incisor_position"),
                   ("tts", "tongue_tip_side_elevation"), ("vel", "velum_opening")):
        out[k].append(ts[key])
out = {k: np.array(x) for k, x in out.items()}
np.savez(os.environ.get("OUT", "out/footing/p1_prince_r_tubes.npz"), **out, tract=T)
print("blended", int((w > 0).sum()), "frames toward", os.environ.get("KEY") if os.environ.get("PJSON") else os.environ.get("SHAPE", "r"), "->", os.environ.get("OUT", "out/footing/p1_prince_r_tubes.npz"))
