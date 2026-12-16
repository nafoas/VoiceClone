"""VocalTractLab's time-domain engine, driven by OUR bun mouth's tube.

VocalTractLab (Birkholz) synthesizes speech from a tube (40 sections) that changes over time:
vtlSynthesisAddTube(n_samples, audio, lengths, areas, articulators, incisor_pos, velum_area,
tongue_tip_side_elevation, glottis_params). Its physics: time-domain acoustics with losses and yielding
walls, vocal folds interacting with the tract, aerodynamics, turbulence noise placed by articulator, the
nose with sinuses, radiation. We hand it HIS tube instead of its human one.

Which engine (roadmap Step 1): VTL_LIB=ours (default when built: engine/build/libVocalTractLabApi_bun.so,
our own build from engine/VocalTractLabBackend, where we change the physics) or VTL_LIB=installed (the
vocaltractlab_cython package's library, unmodified). Everything goes through the C API directly.
"""
import ctypes
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
_OURS = ROOT / "engine/build/libVocalTractLabApi_bun.so"


def _installed_path():
    import importlib.util
    spec = importlib.util.find_spec("vocaltractlab_cython")
    return Path(spec.origin).parent / "libVocalTractLabApi.so"


_which = os.environ.get("VTL_LIB", "ours" if _OURS.exists() else "installed")
LIB_PATH = _OURS if _which == "ours" else Path(_which) if _which.endswith(".so") else _installed_path()   # or a variant's path
_LIB = ctypes.CDLL(str(LIB_PATH))
_D = ctypes.POINTER(ctypes.c_double); _I = ctypes.POINTER(ctypes.c_int)
_LIB.vtlInitialize.argtypes = [ctypes.c_char_p]; _LIB.vtlInitialize.restype = ctypes.c_int
_LIB.vtlClose.restype = ctypes.c_int
_LIB.vtlGetConstants.argtypes = [_I, _I, _I, _I, _I, _D]; _LIB.vtlGetConstants.restype = ctypes.c_int
_LIB.vtlGetGlottisParams.argtypes = [ctypes.c_char_p, _D]; _LIB.vtlGetGlottisParams.restype = ctypes.c_int
_LIB.vtlSynthesisReset.restype = ctypes.c_int
_LIB.vtlSynthesisAddTube.argtypes = [ctypes.c_int, _D, _D, _D, _I, ctypes.c_double, ctypes.c_double, ctypes.c_double, _D]
_LIB.vtlSynthesisAddTube.restype = ctypes.c_int
TONGUE, INCISORS, LOWER_LIP, OTHER = 1, 2, 3, 4
SPEAKER = [None]
OPTIONS = {}    # engine options set with set_options (our build), re-applied after every speaker load
OPT_DEFAULTS = dict(noise=True, turbulence=True, walls=True, skin=True, fossa=True, inner=False, transvelar=False)
if hasattr(_LIB, "vtlTdsSetOptions"):
    _LIB.vtlTdsSetOptions.argtypes = [ctypes.c_bool] * 7; _LIB.vtlTdsSetOptions.restype = ctypes.c_int


def set_options(**kw):
    """VocalTractLab's acoustic options (our build): noise sources, turbulence losses, soft walls, radiation
    from the skin, piriform fossa, inner length corrections, transvelar coupling. Persist until changed."""
    OPTIONS.update(kw); o = dict(OPT_DEFAULTS, **OPTIONS)
    _LIB.vtlTdsSetOptions(o["noise"], o["turbulence"], o["walls"], o["skin"], o["fossa"], o["inner"], o["transvelar"])


WALLS = [None]  # wall tissue per section (our build), re-applied after every speaker load
SLIT = [None]   # loss slit half-width (our build), likewise
HUMAN_WALL = (2.4, 5000.0, 100000.0)   # VocalTractLab's one value for every wall: g/cm2, dyn s/cm3, dyn/cm3
if hasattr(_LIB, "vtlSetWalls"):
    _LIB.vtlSetWalls.argtypes = [_D, _D, _D, ctypes.c_double, ctypes.c_double, ctypes.c_double]; _LIB.vtlSetWalls.restype = ctypes.c_int
    _LIB.vtlTdsSetSlitHalfWidth.argtypes = [ctypes.c_double]; _LIB.vtlTdsSetSlitHalfWidth.restype = ctypes.c_int


def set_walls(mass, resistance, stiffness, nose=HUMAN_WALL):
    """Wall tissue of the 40 tube sections (glottis to lips) and of the nose, per cm2 of wall (our build)."""
    nt = globals().get("NT", 40)   # 40 in the engine as used; a finer-sliced engine variant (Step 2) has more
    def _fit(v):
        v = np.asarray(v, np.float64)
        if v.size == 40 and nt != 40:   # 40 slices' values on a finer engine: each slice's value on its sub-slices
            v = np.repeat(v, nt // 40)
        return np.ascontiguousarray(np.broadcast_to(v, (nt,)))
    arr = [_fit(v) for v in (mass, resistance, stiffness)]
    WALLS[0] = (arr, tuple(float(v) for v in nose))
    if _LIB.vtlSetWalls(*[a.ctypes.data_as(_D) for a in arr], *WALLS[0][1]) != 0:
        raise RuntimeError("vtlSetWalls failed")


WALLRAD = [None]
SIDEWALL = [None]   # [bun] the side spaces' walls keep their own stiffness, re-applied after every speaker load
OUTBW = [None]   # the output's band limit (Hz; None = VocalTractLab's own 12 kHz), re-applied after every speaker load
if hasattr(_LIB, "vtlSynthesisAddTubeFlow"):
    _LIB.vtlSynthesisAddTubeFlow.argtypes = [ctypes.c_int, _D, _D, _D, _I, ctypes.c_double, ctypes.c_double, ctypes.c_double, _D]
    _LIB.vtlSynthesisAddTubeFlow.restype = ctypes.c_int
    _LIB.vtlTdsSetWallRadiation.argtypes = [ctypes.c_bool]; _LIB.vtlTdsSetWallRadiation.restype = ctypes.c_int
if hasattr(_LIB, "vtlTdsSetSideWallsOwnStiffness"):
    _LIB.vtlTdsSetSideWallsOwnStiffness.argtypes = [ctypes.c_bool]
    _LIB.vtlTdsSetSideWallsOwnStiffness.restype = ctypes.c_int
if hasattr(_LIB, "vtlSynthesisAddTubeArea"):   # [bun] his folds opened by a given opening (synth_area)
    _LIB.vtlSynthesisAddTubeArea.argtypes = [ctypes.c_int, _D, _D, _D, _I, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                             _D, ctypes.c_double, ctypes.c_double, _D, ctypes.c_int]
    _LIB.vtlSynthesisAddTubeArea.restype = ctypes.c_int


LOSSES = [None]
if hasattr(_LIB, "vtlTdsSetBunLosses"):
    _LIB.vtlTdsSetBunLosses.argtypes = [ctypes.c_bool, ctypes.c_double, ctypes.c_double, ctypes.c_double, ctypes.c_double,
                                        ctypes.c_int, _D, _D]
    _LIB.vtlTdsSetBunLosses.restype = ctypes.c_int


def sqrt_s_terms(n=10, f_lo=20.0, f_hi=40000.0):
    """sqrt(s) ~ sum_k c_k s / (s + p_k), p_k log-spaced (rad/s), c_k >= 0 fitted over 30 Hz - 16 kHz."""
    from scipy.optimize import nnls
    p = 2 * np.pi * np.geomspace(f_lo, f_hi, n)
    w = 2 * np.pi * np.geomspace(30.0, 16000.0, 400); s = 1j * w
    T = s[:, None] / (s[:, None] + p[None, :]); y = np.sqrt(s)
    W = 1.0 / np.abs(y)[:, None]   # relative error
    c, _ = nnls(np.r_[(T * W).real, (T * W).imag], np.r_[(y[:, None] * W).real[:, 0], (y[:, None] * W).imag[:, 0]])
    return p, c


def set_losses(on=True, q=4.0, ref_area=3.0, nose_factor=1.0, nostril_damping=0.0):
    """Sondhi & Schroeter's tube losses (air friction + heat at the walls, ~sqrt f; x sqrt(ref/A) as the tube
    narrows), the nose's x nose_factor, nostril damping (our build). As the bun mouth model has them."""
    p, c = sqrt_s_terms()
    LOSSES[0] = (bool(on), float(q), float(ref_area), float(nose_factor), float(nostril_damping))
    pa = np.ascontiguousarray(p); ca = np.ascontiguousarray(c)
    if _LIB.vtlTdsSetBunLosses(*LOSSES[0], len(p), pa.ctypes.data_as(_D), ca.ctypes.data_as(_D)) != 0:
        raise RuntimeError("vtlTdsSetBunLosses failed")


POCKETS = [None]
if hasattr(_LIB, "vtlSetPockets"):
    _LIB.vtlSetPockets.argtypes = [_I, _D, _D, _D]; _LIB.vtlSetPockets.restype = ctypes.c_int
    _LIB.vtlSetPocketNecks.argtypes = [_D]; _LIB.vtlSetPocketNecks.restype = ctypes.c_int


NSIN, NPOCK = 4, 4   # side-space slots (sinuses, pockets): read from our build below


def _side_slots():
    if hasattr(_LIB, "vtlBunSideSlots"):
        a, b = ctypes.c_int(), ctypes.c_int(); _LIB.vtlBunSideSlots(ctypes.byref(a), ctypes.byref(b))
        return a.value, b.value
    return 4, 4


NSIN, NPOCK = _side_slots()


def set_pockets(coupling, neck_area, neck_len, volume):
    """Side pockets (our build; NPOCK slots): the section (of the 40) each hangs off (-1 = none; 16..38), or a
    side code (100+k nose k, 200+k second passage k, 300+k a chamber behind sinus k, 400+k behind pocket k), neck
    area/length (cm2, cm; for a chamber: the opening between the two), cavity volume (cm3). Rebuilds the wiring."""
    n = NPOCK
    c = np.ascontiguousarray(np.r_[coupling, [-1] * (n - len(coupling))][:n], np.int32)
    arr = [np.ascontiguousarray(np.r_[v, [1e-4] * (n - len(v))][:n], np.float64) for v in (neck_area, neck_len, volume)]
    POCKETS[0] = (c, arr)
    r = _LIB.vtlSetPockets(c.ctypes.data_as(_I), *[a.ctypes.data_as(_D) for a in arr])
    if r != 0:
        raise RuntimeError(f"vtlSetPockets returned {r} (coupling {c})")


if hasattr(_LIB, "vtlSetSinuses"):
    _LIB.vtlSetSinuses.argtypes = [_D, _D, _D]; _LIB.vtlSetSinuses.restype = ctypes.c_int


def set_sinuses(sinuses):
    """Each of the 4 sinus slots on the nose: list of (neck area cm2, neck length cm, volume cm3); missing = none."""
    s = list(sinuses) + [(1e-4, 0.01, 1e-4)] * (4 - len(sinuses))
    arr = [np.ascontiguousarray([q[j] for q in s[:4]], np.float64) for j in range(3)]
    _LIB.vtlSetSinuses(*[a.ctypes.data_as(_D) for a in arr])


NOSE2 = [None]; SCOUP = [None]; SLOSS = [None]   # [bun] re-applied after a speaker load
if hasattr(_LIB, "vtlSetNose2"):
    _LIB.vtlSetNose2.argtypes = [ctypes.c_int, _D, _D]; _LIB.vtlSetNose2.restype = ctypes.c_int
    _LIB.vtlSetSinusCoupling.argtypes = [_I]; _LIB.vtlSetSinusCoupling.restype = ctypes.c_int
    _LIB.vtlSetSideLosses.argtypes = [_D, _D]; _LIB.vtlSetSideLosses.restype = ctypes.c_int
NOSE2_N = 15            # sections of the second nasal passage (Tube::NUM_NOSE2_SECTIONS)


def set_nose2(split, lengths=None, areas=None):
    """(Our build, [bun]) the second nasal passage (the other side of the septum): it branches off nose section
    `split` (0..17; -1 = off, VocalTractLab's single passage) and runs 15 sections (lengths cm, areas cm2, the
    split side first) to its own nostril. Side spaces hang on it with codes 200+k (set_sinus_coupling, set_pockets)."""
    ln = np.ascontiguousarray(np.full(NOSE2_N, 0.3) if lengths is None else lengths, np.float64)
    ar = np.ascontiguousarray(np.full(NOSE2_N, 0.5) if areas is None else areas, np.float64)
    assert len(ln) == NOSE2_N and len(ar) == NOSE2_N
    NOSE2[0] = (int(split), ln, ar)
    r = _LIB.vtlSetNose2(int(split), ln.ctypes.data_as(_D), ar.ctypes.data_as(_D))
    if r != 0:
        raise RuntimeError(f"vtlSetNose2 returned {r} (split {split})")


def set_sinus_coupling(codes):
    """(Our build, [bun]) where each of the 4 sinuses hangs: -1 = VocalTractLab's place (nose 8, 9, 11, 12),
    100+k = nose section k, 200+k = section k of the second passage. No section may feed more than two branches."""
    c = np.ascontiguousarray(np.r_[codes, [-1] * (4 - len(codes))][:4], np.int32)
    SCOUP[0] = c
    r = _LIB.vtlSetSinusCoupling(c.ctypes.data_as(_I))
    if r != 0:
        raise RuntimeError(f"vtlSetSinusCoupling returned {r} (codes {c})")


def set_side_losses(loss=None, surface=None):
    """(Our build, [bun]) per side space (the NSIN sinuses, then the NPOCK pockets): x its neck's air friction, x its
    wall surface (vs a sphere of its volume: a labyrinth's folds). Missing = 1 (VocalTractLab's)."""
    n = NSIN + NPOCK
    lo = np.ascontiguousarray(np.r_[loss if loss is not None else [], [1.0] * n][:n], np.float64)
    su = np.ascontiguousarray(np.r_[surface if surface is not None else [], [1.0] * n][:n], np.float64)
    SLOSS[0] = (lo, su)
    _LIB.vtlSetSideLosses(lo.ctypes.data_as(_D), su.ctypes.data_as(_D))


def reset_side_wiring():
    """Back to VocalTractLab's single nose: no second passage, sinuses at their places, side losses x1."""
    if NOSE2[0] is not None:
        set_nose2(-1); set_sinus_coupling([-1] * 4); set_side_losses(); NOSE2[0] = SCOUP[0] = SLOSS[0] = None


def set_pocket_necks(neck_area):
    a = np.ascontiguousarray(np.r_[neck_area, [1e-4] * (NPOCK - len(neck_area))][:NPOCK], np.float64)
    _LIB.vtlSetPocketNecks(a.ctypes.data_as(_D))


def set_output_bandwidth(hz):
    """The synthesizer output's band limit, Hz (our build; VocalTractLab's own: 12000, set for a human-sized tube)."""
    OUTBW[0] = float(hz)
    if _LIB.vtlSetOutputBandwidth(ctypes.c_double(OUTBW[0])) != 0:
        raise RuntimeError("vtlSetOutputBandwidth failed")


PATHW = [None]


def set_path_weights(mouth=1.0, nostrils=1.0, walls=1.0):
    """(Diagnostics) how much of each exit the flow render hears (our build; default all 1 = the real sound)."""
    PATHW[0] = (float(mouth), float(nostrils), float(walls))
    if _LIB.vtlSetOutputPathWeights(*[ctypes.c_double(v) for v in PATHW[0]]) != 0:
        raise RuntimeError("vtlSetOutputPathWeights failed")


def set_wall_radiation(on):
    """Sound leaves through the yielding walls of the whole pharynx and mouth (our build)."""
    WALLRAD[0] = bool(on); _LIB.vtlTdsSetWallRadiation(WALLRAD[0])


def set_side_walls_own_stiffness(on):
    """(Our build, [bun]) the sinuses' and pockets' cavity walls keep their own stiffness. VocalTractLab stiffens
    every section narrower than 1 cm2 by 1/area, and a side space's area is its neck's (ONE_MOUTH Step 5)."""
    if not hasattr(_LIB, "vtlTdsSetSideWallsOwnStiffness"):
        raise RuntimeError("this engine build has no vtlTdsSetSideWallsOwnStiffness")
    SIDEWALL[0] = bool(on); _LIB.vtlTdsSetSideWallsOwnStiffness(SIDEWALL[0])


def synth_flow(frames, flow, walls=None, necks=None):
    """The tube driven by a given airflow at the top of the folds (his own buzz), the engine's folds unused.
    frames: one dict per 2.5 ms (as synth); flow: cm3/s per sample at SR, (len(frames) - 1) * STEP long;
    walls: optional per-frame (mass, resistance, stiffness) arrays of 40, set before each frame."""
    _LIB.vtlSynthesisReset()
    out = []; buf = np.zeros(STEP); flow = np.ascontiguousarray(flow, np.float64)
    for k, fr in enumerate(frames):
        if walls is not None:
            set_walls(*walls[k])
        if necks is not None:
            set_pocket_necks(necks[k])
        n = 0 if k == 0 else STEP
        L = np.ascontiguousarray(fr["lengths"], np.float64)
        A = np.ascontiguousarray(np.maximum(fr["areas"], 1e-4 if k == 0 else 0.0), np.float64)
        art = np.ascontiguousarray(fr["artic"], np.int32)
        seg = np.ascontiguousarray(flow[(k - 1) * STEP: k * STEP] if k else np.zeros(1))
        if n and len(seg) < n:
            seg = np.r_[seg, np.zeros(n - len(seg))]
        r = _LIB.vtlSynthesisAddTubeFlow(n, buf.ctypes.data_as(_D), L.ctypes.data_as(_D), A.ctypes.data_as(_D),
                                         art.ctypes.data_as(_I), float(fr["incisor"]), float(fr["velum"]),
                                         float(fr.get("ts3", 0.0)), seg.ctypes.data_as(_D))
        if r != 0:
            raise RuntimeError(f"vtlSynthesisAddTubeFlow returned {r}")
        if n:
            out.append(buf.copy())
    return np.concatenate(out) if out else np.zeros(0)


if hasattr(_LIB, "vtlSetNoseAreas"):
    _LIB.vtlSetNoseAreas.argtypes = [_D, _D]; _LIB.vtlSetNoseAreas.restype = ctypes.c_int


def set_nose_areas(nose_area, nose2_area=None):
    """(Our build, [bun]) both nasal passages' areas (19 nose sections, 15 of the second passage), lengths and
    wiring kept: set before a frame to move the nose as he speaks (his nostrils' scrunch)."""
    a = np.ascontiguousarray(nose_area, np.float64)
    b = None if nose2_area is None else np.ascontiguousarray(nose2_area, np.float64)
    if _LIB.vtlSetNoseAreas(a.ctypes.data_as(_D), None if b is None else b.ctypes.data_as(_D)) != 0:
        raise RuntimeError("vtlSetNoseAreas failed")


def synth_area(frames, area, lung_dPa, thickness_cm=0.045, follow=False, walls=None, noses=None):
    """[bun] His folds opened by a given opening (his buzz opening his folds; ROADMAP C1): the lungs push air at
    lung_dPa through folds whose area (cm2 per sample at SR, (len(frames) - 1) * STEP long) is given, thickness_cm
    deep; the airflow comes from the physics. follow: the opening shrinks with the push across the folds
    (x sqrt((lung - pressure above them, 25 Hz low-pass) / lung)), as VocalTractLab's geometric folds do.
    frames: as synth; walls: optional per-frame (mass, resistance, stiffness) arrays of 40, as synth_flow;
    noses: optional per-frame (nose areas 19, second passage areas 15 or None), set before each frame ([bun]).
    Returns (audio, flow through the folds, cm3/s)."""
    if not hasattr(_LIB, "vtlSynthesisAddTubeArea"):
        raise RuntimeError("vtlSynthesisAddTubeArea needs our engine build (bash engine/build.sh)")
    _LIB.vtlSynthesisReset()
    out, fl = [], []; buf = np.zeros(STEP); fbuf = np.zeros(STEP); area = np.ascontiguousarray(area, np.float64)
    for k, fr in enumerate(frames):
        if walls is not None:
            set_walls(*walls[k])
        if noses is not None:
            set_nose_areas(*noses[k])
        n = 0 if k == 0 else STEP
        L = np.ascontiguousarray(fr["lengths"], np.float64)
        A = np.ascontiguousarray(np.maximum(fr["areas"], 1e-4 if k == 0 else 0.0), np.float64)
        art = np.ascontiguousarray(fr["artic"], np.int32)
        seg = np.ascontiguousarray(area[(k - 1) * STEP: k * STEP] if k else np.zeros(1))
        if n and len(seg) < n:
            seg = np.r_[seg, np.zeros(n - len(seg))]
        r = _LIB.vtlSynthesisAddTubeArea(n, buf.ctypes.data_as(_D), L.ctypes.data_as(_D), A.ctypes.data_as(_D),
                                         art.ctypes.data_as(_I), float(fr["incisor"]), float(fr["velum"]),
                                         float(fr.get("ts3", 0.0)), seg.ctypes.data_as(_D), float(lung_dPa),
                                         float(thickness_cm), fbuf.ctypes.data_as(_D), int(bool(follow)))
        if r != 0:
            raise RuntimeError(f"vtlSynthesisAddTubeArea returned {r}")
        if n:
            out.append(buf.copy()); fl.append(fbuf.copy())
    return (np.concatenate(out), np.concatenate(fl)) if out else (np.zeros(0), np.zeros(0))


NOSECH = [None]
if hasattr(_LIB, "vtlTdsSetNoseChannel"):
    _LIB.vtlTdsSetNoseChannel.argtypes = [ctypes.c_double]; _LIB.vtlTdsSetNoseChannel.restype = ctypes.c_int


def set_nose_channel(half_gap_cm):
    """[bun] The nose as a labyrinth of fine channels of this half-gap (cm) for its air friction; 0 = off."""
    NOSECH[0] = float(half_gap_cm)
    if _LIB.vtlTdsSetNoseChannel(NOSECH[0]) != 0:
        raise RuntimeError("vtlTdsSetNoseChannel failed")


def set_slit(half_width_cm):
    """Narrow sections are slits this wide (cm, half-width) for their air friction; VocalTractLab: 0.6 (human)."""
    SLIT[0] = float(half_width_cm)
    if _LIB.vtlTdsSetSlitHalfWidth(SLIT[0]) != 0:
        raise RuntimeError("vtlTdsSetSlitHalfWidth failed")


SIDE = [None]   # his side anatomy (windpipe, nose, sinuses, fossa), re-applied after every speaker load
if hasattr(_LIB, "vtlSetSideAnatomy"):
    _LIB.vtlSetSideAnatomy.argtypes = [ctypes.c_double, ctypes.c_double, _D, _D, ctypes.c_double, ctypes.c_double, ctypes.c_double]
    _LIB.vtlSetSideAnatomy.restype = ctypes.c_int


def set_side_anatomy(trachea_len, trachea_area, nose_len, nose_area, sinus_scale, fossa_len, fossa_vol):
    """His side parts (our engine build only). Without it VocalTractLab's tube carries HUMAN ones whatever
    the speaker file says: a 23 cm windpipe of 2.5-4 cm2, a human nose (0.8-4.2 cm2) with 57 cm3 of sinuses,
    a 3 cm piriform fossa. nose_len/nose_area: 19 sections from the velum to the nostrils."""
    if not hasattr(_LIB, "vtlSetSideAnatomy"):
        raise RuntimeError("vtlSetSideAnatomy needs our engine build (VTL_LIB=ours)")
    nl = np.ascontiguousarray(nose_len, np.float64); na = np.ascontiguousarray(nose_area, np.float64)
    assert len(nl) == 19 and len(na) == 19
    SIDE[0] = (float(trachea_len), float(trachea_area), nl, na, float(sinus_scale), float(fossa_len), float(fossa_vol))
    r = _LIB.vtlSetSideAnatomy(SIDE[0][0], SIDE[0][1], nl.ctypes.data_as(_D), na.ctypes.data_as(_D), *SIDE[0][4:])
    if r != 0:
        raise RuntimeError(f"vtlSetSideAnatomy returned {r}")


def use_speaker(path):
    """Load a speaker file (anatomy outside the tube: nose, larynx pockets, windpipe, vocal folds).
    Note: reloading leaks memory in the library; load once per process where possible."""
    if SPEAKER[0] is not None:
        _LIB.vtlClose()
    r = _LIB.vtlInitialize(str(path).encode())
    if r != 0:
        raise RuntimeError(f"vtlInitialize({path}) returned {r}")
    SPEAKER[0] = str(path)
    if SIDE[0] is not None:
        set_side_anatomy(*SIDE[0])
    if OPTIONS:
        set_options()
    if WALLS[0] is not None:
        set_walls(*WALLS[0][0], nose=WALLS[0][1])
    if SLIT[0] is not None:
        set_slit(SLIT[0])
    if NOSECH[0] is not None:
        set_nose_channel(NOSECH[0])
    if WALLRAD[0] is not None:
        set_wall_radiation(WALLRAD[0])
    if SIDEWALL[0] is not None:
        set_side_walls_own_stiffness(SIDEWALL[0])
    if OUTBW[0] is not None:
        set_output_bandwidth(OUTBW[0])
    if PATHW[0] is not None:
        set_path_weights(*PATHW[0])
    if LOSSES[0] is not None:
        set_losses(*LOSSES[0])
    if NOSE2[0] is not None:          # [bun] the second passage before anything hangs on it
        _LIB.vtlSetNose2(NOSE2[0][0], NOSE2[0][1].ctypes.data_as(_D), NOSE2[0][2].ctypes.data_as(_D))
    if SCOUP[0] is not None:
        _LIB.vtlSetSinusCoupling(SCOUP[0].ctypes.data_as(_I))
    if SLOSS[0] is not None:
        _LIB.vtlSetSideLosses(SLOSS[0][0].ctypes.data_as(_D), SLOSS[0][1].ctypes.data_as(_D))
    if POCKETS[0] is not None:
        _LIB.vtlSetPockets(POCKETS[0][0].ctypes.data_as(_I), *[a.ctypes.data_as(_D) for a in POCKETS[0][1]])
    c = [ctypes.c_int() for _ in range(5)]; d = ctypes.c_double()
    _LIB.vtlGetConstants(*[ctypes.byref(q) for q in c], ctypes.byref(d))
    global SR, NT, NTRACT, NGLOT, STEP
    SR, NT, NTRACT, NGLOT, STEP = (q.value for q in c)


use_speaker(os.environ.get("VTL_SPEAKER", str(ROOT / "models/bun.speaker")))


def glottis_shape(name="modal"):
    """A named vocal-fold setting from the loaded speaker file."""
    g = np.zeros(NGLOT)
    if _LIB.vtlGetGlottisParams(name.encode(), g.ctypes.data_as(_D)) != 0:
        raise KeyError(name)
    return g


def synth(frames, glottis):
    """frames: list of dicts (lengths[40], areas[40], artic[40], incisor, velum, ts3), one per 2.5 ms;
    glottis: (F, n) glottis parameters per frame. Returns audio at SR (44.1 kHz)."""
    _LIB.vtlSynthesisReset()
    out = []; buf = np.zeros(STEP)
    for k, (fr, g) in enumerate(zip(frames, glottis)):
        n = 0 if k == 0 else STEP
        L = np.ascontiguousarray(fr["lengths"], np.float64)
        A = np.ascontiguousarray(np.maximum(fr["areas"], 1e-4 if k == 0 else 0.0), np.float64)
        art = np.ascontiguousarray(fr["artic"], np.int32); gp = np.ascontiguousarray(g, np.float64)
        r = _LIB.vtlSynthesisAddTube(n, buf.ctypes.data_as(_D), L.ctypes.data_as(_D), A.ctypes.data_as(_D),
                                     art.ctypes.data_as(_I), float(fr["incisor"]), float(fr["velum"]), float(fr.get("ts3", 0.0)),
                                     gp.ctypes.data_as(_D))
        if r != 0:
            raise RuntimeError(f"vtlSynthesisAddTube returned {r}")
        if n:
            out.append(buf.copy())
    return np.concatenate(out) if out else np.zeros(0)
