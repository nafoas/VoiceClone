"""His bun mouth with VocalTractLab's physics added (Da Boss, 2026-11-30: "we keep the mouth the same, we just add
the full functionality of VocalTractLab TO it").

Everything of checkpoint 8 stays: his buzz (his own recovered vocal-cord cycles, at his pitch, with his breath
level), the mouth's shapes and its movements (render_his: the fitted transitions, closures, onsets), his head.
Only one step changes: instead of passing each buzz through the mouth's fixed response at that instant, his buzz
flows as air into VocalTractLab's tube at the top of his folds, and the tube moves with his mouth every 2.5 ms.
What that adds: waves travelling in time through a mouth that moves while they ring; walls that yield and vibrate
(checkpoint 8's own wall values) and give off sound along the whole tube (as checkpoint 8's walls do); air that
really flows (losses where it squeezes, turbulence noise where it is fast); the nose as a coupled tube.

    used by render_his.py with VTL_MOUTH=1 (see vtl_mouth_compare.py)
Settings (environment):
    FLOW_PEAK  his strongest airflow at the folds, cm3/s (5: set against his clip; see FLOW_PEAK below)
    SLIT       cm half-width of the slit narrow sections are taken to be for air friction (0.01: round, as the
               bun mouth's area function assumes)
"""
import os

import numpy as np
from scipy.signal import resample_poly

import bun_vtl as BV
import mouth_inverse as M
import vtl_tube as V

FLOW_PEAK = float(os.environ.get("FLOW_PEAK", 5.0))   # set against his clip (2026-11-30): his recorded buzz already carries what his real airflow did; more flow adds the turbulence losses twice (1-2.5 kHz +4 dB at 40)
SLIT = float(os.environ.get("SLIT", 0.01))
LOSSES = os.environ.get("LOSSES", "1") == "1"   # checkpoint 8's frequency-dependent tube losses in the engine
ART = np.full(40, V.OTHER); ART[12:38] = V.TONGUE; ART[38] = V.INCISORS; ART[39] = V.LOWER_LIP
_ready = [False]
OUT_BW = float(os.environ.get("OUT_BW", "20000"))   # output band limit, Hz (baseline 2026-12-04; 0 = VocalTractLab's own 12 kHz)
# His physical settings, as multiples of checkpoint 8's (all 1 = checkpoint 8's mouth exactly); the search sets them.
#   tissue: region -> (mass, damping, stiffness) x checkpoint 8's walls (bun_vtl.REGIONS, + "nose")
#   loss_q: x the tube losses (Sondhi & Schroeter q); nose_loss: x the nose lining; nostril: x the nostril damping
PHYS = dict(flow_peak=FLOW_PEAK, loss_q=1.0, nose_loss=1.0, nostril=1.0, tissue={},
            sinus=None, fossa=None,   # his side spaces: sinus scale (human sinuses x scale^3 in volume), fossa (cm, cm3)
            pockets=[], sinuses=None)   # sinuses: None, or each of 4 nose slots (neck cm2, neck cm, volume cm3)   # side pockets off his mouth (<= 4): dict(at=section 16..38 of the 40, neck=cm2, neck_len=cm,
#                           volume=cm3, open_by=None|"tip", lo=, hi=: opening from 0 at tip <= lo to 1 at tip >= hi)
# the spaces accepted into his mouth so far (models/his_spaces.json; SPACES=0 for the mouth without them)
if os.environ.get("SPACES", "1") == "1":
    import json as _json
    from pathlib import Path as _P
    _sp = _P(__file__).resolve().parents[2] / os.environ.get("SPACES_FILE", "models/his_spaces.json")
    if _sp.exists():
        PHYS.update({k: (tuple(v) if isinstance(v, list) else v) for k, v in _json.load(open(_sp)).items() if not k.startswith("_")})


def _setup(Z):
    BV.set_his_side(M.BUNSIZE[0], float(Z[6]), fossa=PHYS["fossa"],       # his windpipe, his nose, his pockets (every call:
                    sinus=BV.SINUS if PHYS["sinus"] is None else PHYS["sinus"])
    if not _ready[0]:                                          # his size and nose length may change in a search)
        V.set_wall_radiation(True)
        V.set_slit(SLIT)
        if OUT_BW:   # the engine's output band limit (VocalTractLab's own 12 kHz is set for a human tube; his clip has his
            V.set_output_bandwidth(OUT_BW)   # voice up to 16 kHz, and ck8's mouth, the one his buzz came through, had no such cut)
        if os.environ.get("NOISE", "1") == "0":   # (tests) turbulence noise at narrowings off
            V.set_options(noise=False)
        if os.environ.get("TURB", "1") == "0":    # (tests) the airflow's own losses at narrowings off
            V.set_options(turbulence=False)
        _ready[0] = True
    if LOSSES:   # checkpoint 8's tube losses (Sondhi & Schroeter, x sqrt(3/A)), its nose lining, its nostrils
        V.set_losses(True, q=4.0 * PHYS["loss_q"], ref_area=3.0, nose_factor=float(M.B.NOSE_SURF) * PHYS["nose_loss"],
                     nostril_damping=float(Z[7]) * PHYS["nostril"])
    if PHYS.get("sinuses"):   # his own sinuses (after set_his_side, which sets the scaled human ones)
        V.set_sinuses(PHYS["sinuses"])
    pk = PHYS["pockets"]
    V.set_pockets([int(q["at"]) for q in pk], [q["neck"] for q in pk], [q.get("neck_len", 0.2) for q in pk], [q["volume"] for q in pk])
    na = BV.his_nose(M.BUNSIZE[0], float(Z[6]))[1]
    nm, nr, nk = BV.ck8_walls(np.array([na.mean()]))   # its nose walls (the same wall term)
    fm, fr_, fk = PHYS["tissue"].get("nose", (1.0, 1.0, 1.0))
    BV.set_his_tissue({"nose": (nm[0] * fm / V.HUMAN_WALL[0], nr[0] * fr_ / V.HUMAN_WALL[1], nk[0] * fk / V.HUMAN_WALL[2])}, slit=SLIT)


def walls_of(areas):
    """Checkpoint 8's walls for these sections, times his region multipliers (PHYS["tissue"])."""
    m, r, k = BV.ck8_walls(areas)
    if PHYS["tissue"]:
        m, r, k = m.copy(), r.copy(), k.copy()
        for name, idx in BV.REGIONS.items():
            fm, fr_, fk = PHYS["tissue"].get(name, (1.0, 1.0, 1.0)); ii = list(idx)
            m[ii] *= fm; r[ii] *= fr_; k[ii] *= fk
    return m, r, k


XMODE = os.environ.get("XMODE", "1") == "1"


def cross_mode_limit(y, sr, t, fc, hop_s=0.01):
    """Checkpoint 8's 1/(1 + (f/fc)^8) above his mouth's first cross-wise resonance fc (which moves with his
    mouth): applied in 20 ms overlapping frames (50 % overlap, Hann), fc at each frame's centre."""
    n = len(y); L = int(2 * hop_s * sr); H = L // 2; w = np.hanning(L + 1)[:L]
    out = np.zeros(n + L); norm = np.zeros(n + L); f = np.fft.rfftfreq(L, 1 / sr)
    yp = np.r_[y, np.zeros(L)]
    for i in range(0, n, H):
        tc = (i + H) / sr; fci = float(np.interp(tc, t, fc))
        Y = np.fft.rfft(yp[i: i + L] * w) / (1 + (f / fci) ** 8)
        out[i: i + L] += np.fft.irfft(Y, L) * w; norm[i: i + L] += w ** 2
    return out[:n] / np.maximum(norm[:n], 1e-6)


def airflow(src, mins):
    """His buzz as airflow: each cycle's closed level is zero flow (the folds shut), flow never negative,
    no flow where he is not voicing. Scaled to FLOW_PEAK cm3/s at his strongest."""
    voiced = src != 0
    if not mins:
        return np.zeros_like(src)
    c, m = np.array(mins).T
    env = np.interp(np.arange(len(src)), c, m)
    u = np.where(voiced, np.maximum(src - env, 0.0), 0.0)
    return u * (PHYS["flow_peak"] / max(u.max(), 1e-12))


def through_engine(src48, mins, poses, hop, Z, sr):
    _setup(Z)
    u44 = resample_poly(airflow(src48, mins), 147, 160)
    nfr = len(u44) // V.STEP + 2
    t = np.arange(nfr) * V.STEP / V.SR                       # frame times (s, from the phrase start)
    kp = np.clip(t * sr / hop, 0, len(poses) - 1)
    frames, walls, fcs, necks = [], [], [], []
    for q in kp:
        i = int(np.floor(q)); f = q - i; j = min(i + 1, len(poses) - 1)
        pz = (1 - f) * poses[i] + f * poses[j]
        a, L, frac, port = M.area_of(Z, pz)
        if pz[5] < 0.04:   # the lips seal as they actually close (as checkpoint 8)
            a = M.seal(a, "m")
        fr = BV.frame(a, L, frac, ART, L - 0.48, port)
        frames.append(fr); walls.append(walls_of(fr["areas"]))
        fcs.append(1.84 * 35000 / (np.pi * 2 * np.sqrt(a.max() / np.pi)))   # his mouth's first cross-wise resonance
        necks.append([q["neck"] * (1.0 if q.get("open_by") != "tip" else
                                   float(np.clip((pz[3] - q["lo"]) / (q["hi"] - q["lo"]), 0, 1))) for q in PHYS["pockets"]])
    y44 = V.synth_flow(frames, np.r_[u44, np.zeros((nfr - 1) * V.STEP - len(u44))], walls, necks if PHYS["pockets"] else None)
    y = resample_poly(y44, 160, 147)
    y = BV.head_baffle_filter(y, sr, float(Z[1]))            # his head, as checkpoint 8
    if XMODE:   # as checkpoint 8: the tube (one-dimensional waves) holds only below his mouth's first cross-wise
        y = cross_mode_limit(y, sr, t, np.array(fcs))   # resonance; above it, its output fades (1 / (1 + (f/fc)^8))
    n = len(src48)
    return np.r_[y, np.zeros(max(0, n - len(y)))][:n]
