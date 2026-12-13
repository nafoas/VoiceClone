"""Prince's mouth, rebuilt (ROADMAP "THE METHOD NOW", step 3, from 2026-12-10). A labelled candidate: the baseline
(models/trial_fixN_mouth.json) is untouched.

Starting point: his bun mouth's anatomy (prince_voice/bunmouth.py at size 0.8, his one adaptation, his laryngeal
cavity: the baseline's own values) with NO bends (no fitted shape terms): every shape comes from his articulators.
Then the parts docs/BUN_EQUIVALENTS.md found missing from his MODEL (class M), each switchable so a capacity ladder
can add them one at a time (PARTS):
  seal     "bun"     lips close to nothing (the model's built-in 0.2 mm gap removed); the bun's own M seal, lip folds
                     meeting BEHIND the incisors (control `folds`); the tongue's sides as a control (`sides`: 1 level,
                     sealing across the 6 mm diastema; 0 lowered, two side channels); the tube re-cut to the engine's
                     40 sections keeping every seal (harmonic mean: a seal's air mass), where the baseline's re-cut
                     (an average of areas) lets a nearly-complete seal leak
           "baseline" as the baseline render (lips sealed by a patch when nearly shut, M.seal)
  nose     "rabbit_full" (Da Boss 12-10 14:07) his full nose: the duct above his soft palate, two unequal passages
                     (left and right, the nasal cycle) each to its own nostril sized from Xi 2019, an unequal side
                     recess, the olfactory dead-end (Corley's DO2) behind a thin channel, the dorsal conchal sinus,
                     per side (full_nose())
           "rabbit"  a rabbit's nasal airway scaled to his weight (Corley et al. 2009, 4.46 kg: 5.85 cm3, 113 cm2,
                     6.64 cm; x(1.48/4.46)^(1/3) in length: 4.6 cm, 1.9 cm3, 54 cm2): the bun model's profile, scaled
                     to that volume and length; the lining's loss carries the labyrinth's surface (x its round tube)
           "baseline" the baseline's (6.05 cm, 0.82 cm3; lining x9.5 of a round tube, ~75 cm2)
  sinuses  "rabbit"  the baseline's (two lateral (maxillary) recesses 0.2125 cm3 each, olfactory labyrinth 0.125 cm3;
                     Xi et al. 2016) + the dorsal conchal sinus (Bakici et al. 2020, 3-3.5 kg: 0.23-0.31 cm3 ->
                     0.12 cm3 at his weight; one opening at its front, the recesses' slit ostium)
           "baseline" the baseline's three
  walls    "bun"     tissue derived for his size, not fitted: VocalTractLab's human wall (2.4 g/cm2, 5000 dyn s/cm3,
                     1e5 dyn/cm3) with the tissue layer's thickness x LAMBDA (his head ~ 0.3 x a human's): mass per cm2
                     = density x thickness (x LAMBDA), stiffness = modulus / thickness (/ LAMBDA), resistance =
                     viscosity / thickness (/ LAMBDA). Tube losses at the physics value (Sondhi & Schroeter q = 4)
           "baseline" checkpoint 8's walls x the baseline's fitted multipliers (mass x1.0-2.7, stiffness x0.7-4.8),
                     tube losses x0.58 (fitted)
The voice: his buzz opening his folds (Da Boss 12-10, docs/HIS_BUZZ.md option 2): his recovered cycles (the "a"
at 0.155 s and the "ar" at 0.375 s, each averaged with its neighbours) set how far the folds open; lungs at LUNG push
air through. The opening is found once, in his own (rebuilt) mouth's "a" shape, so that exactly his airflow passes;
for another pitch each cycle is re-timed (the source only, before the mouth: BUILD_RULES rule 2b).
"""
import json, os, sys
from dataclasses import dataclass, asdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/build"))
import vtl_tube as V                                     # noqa: E402
from prince_voice.bunmouth import BunMouth, Pose, REF_LEN, S_INC, S_SOFT, NASAL_LEN   # noqa: E402

SR = V.SR
# --- his anatomy as the baseline has it (models/trial_fixN_mouth.json: z[0], z[2:6], z[6], z[7]; size 0.8) ---------
SIZE = 0.8
NECK_MM = 32.1678012846656
LARCAV = (10.29531479, 1.07239643, 4.50539139, 0.16224978)
NLEN0 = 1.3046910995283922                # the baseline nose's length factor
NOSTRIL = 0.050387525164311484 * 1.849133943914667   # nostril damping (z[7] x the baseline's fitted x1.85)
TRACHEA = (6.0, 0.33)                     # cm, cm2 (rabbit windpipe ~6-7 mm across)
SLIT = 0.01                               # cm: narrow sections are round for their air friction (as the baseline)
N_PHARYNX = 16                            # engine sections from the folds to the velum (the nose branches there)
ART = np.full(40, V.OTHER); ART[12:38] = V.TONGUE; ART[38] = V.INCISORS; ART[39] = V.LOWER_LIP

PARTS = dict(seal="bun", nose="rabbit", sinuses="rabbit", walls="bun")
LAMBDA = 0.3                              # his tissue thickness vs a human's (head width ~4.5 vs ~15 cm)
SIDE_MAX = 2 * 0.15 * 0.2                 # cm2 (reference rabbit): two side channels, 1.5 mm x 2 mm each, sides lowered
FOLD_S = (S_INC - 3.5, S_INC)             # mm (reference): where the lip folds meet, just behind the incisors

# the baseline's fitted tissue (multipliers of checkpoint 8's walls, per region of the 40 sections) and nose walls
REGIONS = {"larynx": range(0, 2), "throat": range(2, 16), "soft_palate": range(16, 20), "mouth": range(20, 36),
           "gums": range(36, 38), "lips": range(38, 40)}
_PH = json.load(open(ROOT / "models/trial_fixN_mouth.json"))["phys"]
BASE_TISSUE = {r: (_PH[f"{r}_mass"], _PH[f"{r}_damp"], _PH[f"{r}_stiff"]) for r in list(REGIONS) + ["nose"]}
BASE_LOSS_Q, BASE_NOSE_LOSS, NOSE_SURF0 = _PH["loss_q"], _PH["nose_loss"], 3.8778676829292937


@dataclass
class P3:
    """His articulators (prince_voice/bunmouth.Pose) + the two the rebuild adds."""
    jaw: float = 0.2
    body: float = 0.0
    front: float = 0.5
    tip: float = 0.0
    root: float = 0.0
    lips: float = 0.6
    round: float = 0.0
    velum: float = 0.0
    larynx: float = 0.0
    folds: float = 0.0     # lip folds: 0 drawn apart .. 1 meeting behind the incisors (the bun's M seal)
    sides: float = 1.0     # tongue sides: 1 level (seal across the diastema) .. 0 lowered (side channels)


def tube(p: P3, parts=None):
    """His tube from the folds to the lips: areas (cm2), lengths (cm), velum port (cm2), the velum's place (cm)."""
    parts = dict(PARTS, **(parts or {}))
    m = BunMouth(SIZE, neck_mm=NECK_MM, larcav=LARCAV)
    a, ln, port, br = m.tube(Pose(*[getattr(p, k) for k in ("jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx")]))
    a = a.copy(); k = SIZE
    # the oral sections' reference positions (mm): the last 37 sections are the mouth, in order
    s_ref = np.linspace(0, REF_LEN, 38); mid = 0.5 * (s_ref[1:] + s_ref[:-1]); oral = np.arange(len(a) - 37, len(a))
    if parts["seal"] == "bun":
        lipz = mid > REF_LEN - 3.0                 # the lips: (0.2 + 4.5 lips) mm open in the model -> 4.5 lips mm
        g = 0.2 + 4.5 * p.lips
        a[oral[lipz]] *= (4.5 * p.lips) / g
        fz = (mid > FOLD_S[0]) & (mid < FOLD_S[1])  # the lip folds, behind the incisors
        a[oral[fz]] *= (1.0 - p.folds)
        contact = (m._raw_gap[:] < 0) & (mid > 50.0)   # the tongue's front on the roof (where it presses)
        if contact.any() and p.sides < 1.0:
            a[oral[contact]] += (1.0 - p.sides) * SIDE_MAX * k * k
    else:
        if p.lips < 0.04:                          # the baseline render's patch (M.seal): the last 2 of its 40 shut
            a[-2:] = 1e-4
    return a, ln, port, float(np.sum(ln[:br]))


def recut(a, ln, xb, harmonic=True):
    """The tube re-cut into the engine's 40 sections: 16 from the folds to the velum, 24 from the velum to the lips.
    harmonic: each new section takes the length-weighted harmonic mean of the areas it covers (keeps seals and
    narrowings: their air mass); else the arithmetic mean (the baseline's way, which lets a seal leak)."""
    e = np.r_[0.0, np.cumsum(ln)]; L = e[-1]
    ne = np.r_[np.linspace(0, xb, N_PHARYNX + 1), np.linspace(xb, L, 40 - N_PHARYNX + 1)[1:]]
    out = np.zeros(40)
    for i in range(40):
        w = np.clip(np.minimum(e[1:], ne[i + 1]) - np.maximum(e[:-1], ne[i]), 0, None)
        out[i] = (w.sum() / np.sum(w / np.maximum(a, 1e-12))) if harmonic else (np.sum(w * a) / w.sum())
    return np.diff(ne), out


def frame(p: P3, parts=None):
    parts = dict(PARTS, **(parts or {}))
    a, ln, port, xb = tube(p, parts)
    L, A = recut(a, ln, xb, harmonic=(parts["seal"] == "bun"))
    if parts["seal"] != "bun" and p.lips < 0.04:
        A[-2:] = 1e-4
    return dict(lengths=L, areas=A, artic=ART, incisor=float(L.sum() - 0.48), velum=max(float(port), 1e-4), ts3=0.0)


# --- the nose, the sinuses, the walls --------------------------------------------------------------------------------
CORLEY = dict(kg=4.46, vol=5.85, surf=113.0, length=6.64)   # nasal cavity only: the nasopharynx is excluded
NP_AREA = 0.30            # reference cm2: the nasopharyngeal duct (above the soft palate, S_SOFT) area, the bun model's nose profile at its start (na0[0])
LAB_STRETCH = 1.0         # test only (nasopharynx3.py): 1 = as built
HIS_KG = 2.9 * SIZE ** 3


def nose(parts=None):
    """19 nose sections (velum side first: 4 for the port, 15 for the passage): lengths, areas, lining factor."""
    parts = dict(PARTS, **(parts or {}))
    na0 = np.array([0.30, 0.35, 0.30, 0.25, 0.22, 0.20, 0.18, 0.16, 0.14, 0.12])   # the bun model's profile (ref cm2)
    if parts["nose"] in ("rabbit", "rabbit_np"):
        s = (HIS_KG / CORLEY["kg"]) ** (1 / 3)
        length, vol, surf = CORLEY["length"] * s, CORLEY["vol"] * s ** 3, CORLEY["surf"] * s ** 2
        xc = (np.arange(10) + 0.5) / 10; c15 = (np.arange(15) + 0.5) / 15
        prof = np.interp(c15, xc, na0); prof = prof * (vol / (prof.mean() * length))
        L15 = np.full(15, length / 15)
        if LAB_STRETCH != 1.0:            # test only: the labyrinth k times longer at the same volume (= sound k times slower)
            L15, prof = L15 * LAB_STRETCH, prof / LAB_STRETCH
        round_surf = float(np.sum(2 * np.sqrt(np.pi * prof) * L15))
        lining = surf / round_surf
        if parts["nose"] == "rabbit_np":  # + the nasopharyngeal duct above his soft palate (Corley measured the cavity only)
            dl = (S_SOFT[1] - S_SOFT[0]) / 10.0 * SIZE; da = NP_AREA * SIZE ** 2; dsurf = 2 * np.sqrt(np.pi * da) * dl
            lining = (surf + dsurf) / (round_surf + dsurf)
            return np.r_[np.full(4, dl / 4), L15], np.r_[np.full(4, da), prof], lining
    else:
        nl = np.full(10, NASAL_LEN / 10.0 / 10 * SIZE) * NLEN0; na = na0 * SIZE ** 2
        x = np.r_[0.0, np.cumsum(nl)]; xc = 0.5 * (x[1:] + x[:-1]); L15 = np.full(15, x[-1] / 15)
        prof = np.interp((np.arange(15) + 0.5) * x[-1] / 15, xc, na)
        lining = NOSE_SURF0 * BASE_NOSE_LOSS
    area = np.r_[np.full(4, prof[0]), prof]; length = np.r_[np.full(4, 0.3 / 4), L15]
    return length, area, lining


def sinuses(parts=None):
    parts = dict(PARTS, **(parts or {}))
    s = [(0.04, 0.1, 0.2125), (0.04, 0.1, 0.2125), (0.1, 0.2, 0.125)]   # baseline (models/his_spaces.json)
    if parts["sinuses"] == "rabbit":
        s.append((0.04, 0.1, 0.12))                                       # + the dorsal conchal sinus
    return s


# --- his full nose (Da Boss 12-10 14:07: "I want the nose to incorporate all of that"): PARTS nose="rabbit_full" ----
# Corley et al. 2009 Table 2 (4.46 kg New Zealand White, both sides together): the flow-through compartments
# (dorsal respiratory, ventral respiratory front, olfactory front, ventral back) and the dead-end (posterior olfactory,
# 1.1% of the airflow). Xi et al. 2019: inlet velocity 0.73-2.92 m/s at 0.68-2.72 L/min -> both nostrils 0.155 cm2.
CORLEY_FLOW = dict(vol=0.82 + 0.78 + 1.37 + 1.72, surf=26.0 + 16.5 + 16.7 + 22.1)
CORLEY_DO2 = dict(vol=0.98, surf=26.6)
XI_NOSTRILS = 0.155
# Undetermined by the data (bounded search in capacity3d.py; these are the starting values):
#   congest  the nasal cycle: one side's passage x congest of the other's (0.5-1), total kept
#   recess   per side (ostium cm2, neck cm, volume cm3): Bakici 2020 maxillary 0.31-0.40 cm3 at his weight (one side or
#            both: not stated), Xi 2016 slit ostium; unequal sides (BUN_REBUILD §9: 0.0012-0.0058 cm2)
#   do2_neck the olfactory dead-end's "thin channel" from the dorsal meatus (Xi 2019): area cm2 (length 0.3 cm)
#   dcs      dorsal conchal sinus per side (ostium, neck, volume): Bakici 2020 0.10-0.14 cm3 at his weight
FULL = dict(congest=0.75, recess_L=(0.0058, 0.1, 0.30), recess_R=(0.0012, 0.1, 0.30), do2_neck=0.005,
            dcs=(0.04, 0.1, 0.07), cheek=None,
            # natural variation of the measured sizes (protect3.py: within +-15 %, Da Boss 12-02); 1 = the data
            length_x=1.0, vol_x=1.0, nostril_x=1.0, duct_len_x=1.0, duct_area_x=1.0, do2_vol_x=1.0, do2_surf_x=1.0,
            sites=None,   # None = FULL_SITES
            # 12-13 (Da Boss: "let him scrunch as much as needed to make an N"; "a full sinus rework"):
            scrunch=1.0,      # his nostrils narrowed by his nose's muscles: x the nostril area, both sides (1 = at rest)
            max_split=None,   # None: each side's maxillary sinus (the recess) as one chamber; else the dorsal chamber's
            max_link=0.02)    # share, the ventral one behind it through an opening of max_link cm2 (0.1 cm long)
# where each side space opens: passage section j (0 = the back, at the split; 14 = the nostril). Left passage = nose
# sections 4+j (code 100+4+j), right = the second passage's j (code 200+j). One space per section (the engine's limit).
FULL_SITES = dict(do2=2, recess=4, dcs=7)
SPLIT = 3                 # nose sections 0-3: the shared duct above his soft palate; the septum starts after
VESTIBULE = 2             # the last 2 sections of each side narrow to the nostril


def _side_profile(vol, length, nostril):
    """15 areas for one passage: the bun model's profile, the last VESTIBULE sections narrowing (geometrically) to
    the nostril, scaled so the passage holds vol."""
    na0 = np.array([0.30, 0.35, 0.30, 0.25, 0.22, 0.20, 0.18, 0.16, 0.14, 0.12])
    xc = (np.arange(10) + 0.5) / 10; c15 = (np.arange(15) + 0.5) / 15; base = np.interp(c15, xc, na0)
    dl = length / 15

    def make(k):
        p = base * k; n0 = p[-VESTIBULE - 1]
        p[-VESTIBULE:] = n0 * (nostril / n0) ** (np.arange(1, VESTIBULE + 1) / VESTIBULE)
        return p
    lo, hi = 1e-3, 10.0
    for _ in range(60):
        k = np.sqrt(lo * hi)
        lo, hi = (k, hi) if make(k).sum() * dl < vol else (lo, k)
    return make(np.sqrt(lo * hi))


def full_nose(**kw):
    """His full nose: the shared duct above the soft palate (nose 0-3), the left passage (nose 4-18) and the right
    (the engine's second passage), each 15 sections to its own nostril. Returns a dict of everything the engine needs."""
    f = dict(FULL, **kw)
    s = (HIS_KG / CORLEY["kg"]) ** (1 / 3)
    length = CORLEY["length"] * s * f["length_x"]
    vflow = CORLEY_FLOW["vol"] * s ** 3 * f["vol_x"]; sflow = CORLEY_FLOW["surf"] * s ** 2
    nostril = XI_NOSTRILS / 2 * s ** 2 * f["nostril_x"]
    v_open = vflow / (1 + f["congest"])
    pL = _side_profile(v_open, length, nostril); pR = _side_profile(v_open * f["congest"], length, nostril)
    if f["scrunch"] != 1.0:           # the nostril narrowed; the vestibule (the last VESTIBULE sections) follows it
        for p in (pL, pR):
            n0 = p[-VESTIBULE - 1]; p[-VESTIBULE:] = n0 * (nostril * f["scrunch"] / n0) ** (np.arange(1, VESTIBULE + 1) / VESTIBULE)
    L15 = np.full(15, length / 15)
    dl = (S_SOFT[1] - S_SOFT[0]) / 10.0 * SIZE * f["duct_len_x"]; da = NP_AREA * SIZE ** 2 * f["duct_area_x"]
    dsurf = 2 * np.sqrt(np.pi * da) * dl
    round_surf = float(np.sum(2 * np.sqrt(np.pi * pL) * L15) + np.sum(2 * np.sqrt(np.pi * pR) * L15))
    lining = (sflow + dsurf) / (round_surf + dsurf)
    v_do2 = CORLEY_DO2["vol"] / 2 * s ** 3 * f["do2_vol_x"]; s_do2 = CORLEY_DO2["surf"] / 2 * s ** 2 * f["do2_surf_x"]
    sphere = 4 * np.pi * (3 * v_do2 / (4 * np.pi)) ** (2 / 3)
    j = FULL_SITES if f["sites"] is None else f["sites"]; left, right = (lambda q: 100 + SPLIT + 1 + q), (lambda q: 200 + q)
    pockets = [(-1, 0.05, 0.2, 1e-4), (left(j["dcs"]), *f["dcs"]), (right(j["dcs"]), *f["dcs"])]
    if f["cheek"] is not None:        # (cheek volume, opening): his cheek space off the mouth (section 28)
        pockets[0] = (28, f["cheek"][1], 0.2, f["cheek"][0])
    sin_L, sin_R = f["recess_L"], f["recess_R"]
    if f["max_split"] is not None:    # each maxillary sinus as two chambers (Ozkadif & Eken 2012): the opening at the
        q = f["max_split"]            # base of the dorsal chamber; the ventral chamber behind it (pockets 3, 4)
        sin_L = (sin_L[0], sin_L[1], sin_L[2] * q); sin_R = (sin_R[0], sin_R[1], sin_R[2] * q)
        pockets += [(300, f["max_link"], 0.1, f["recess_L"][2] * (1 - q)), (301, f["max_link"], 0.1, f["recess_R"][2] * (1 - q))]
    return dict(nose_len=np.r_[np.full(4, dl / 4), L15], nose_area=np.r_[np.full(4, da), pL], lining=lining,
                nose2=(SPLIT, L15, pR),
                sinuses=[sin_L, sin_R, (f["do2_neck"], 0.3, v_do2), (f["do2_neck"], 0.3, v_do2)],
                sinus_codes=[left(j["recess"]), right(j["recess"]), left(j["do2"]), right(j["do2"])],
                surface=[1.0, 1.0, s_do2 / sphere, s_do2 / sphere], pockets=pockets,
                info=dict(length_cm=round(length, 2), duct=(round(dl, 2), round(da, 3)), vol_L=round(pL.sum() * length / 15, 3),
                          vol_R=round(pR.sum() * length / 15, 3), nostril_cm2=round(nostril, 4), lining=round(lining, 2),
                          nostril_scrunched_cm2=round(nostril * f["scrunch"], 5),
                          do2=(round(v_do2, 3), round(s_do2, 2), round(s_do2 / sphere, 2))))


def apply_full_nose(fn):
    """Wire his full nose into the engine (the order avoids a section briefly feeding three branches)."""
    V.set_pockets([], [], [], [])
    V.set_side_anatomy(TRACHEA[0], TRACHEA[1], fn["nose_len"], fn["nose_area"], 0.05, 0.3, 1e-4)
    V.set_nose2(*fn["nose2"])
    V.set_sinuses(fn["sinuses"]); V.set_sinus_coupling(fn["sinus_codes"])
    V.set_side_losses(surface=fn["surface"])
    c, a, l, v = zip(*fn["pockets"]); V.set_pockets(list(c), list(a), list(l), list(v))


_RHO, _C = 1.14e-3, 35000.0
_SS_A, _SS_B, _SS_W0 = 130 * np.pi, (30 * np.pi) ** 2, 406 * np.pi


def _ck8(A):
    A = np.maximum(np.asarray(A, float), 1e-4); M = 2 * np.sqrt(np.pi) * _RHO * _C ** 2 / (np.sqrt(A) * _SS_W0 ** 2)
    return M, _SS_A * M, _SS_B * M


def walls(areas, parts=None):
    """(mass, resistance, stiffness) for the 40 sections, and the nose's (one value)."""
    parts = dict(PARTS, **(parts or {}))
    if parts["walls"] == "bun":
        h = V.HUMAN_WALL; w = (h[0] * LAMBDA, h[1] / LAMBDA, h[2] / LAMBDA)
        return tuple(np.full(40, v) for v in w), w
    m, r, k = (q.copy() for q in _ck8(areas))
    for name, idx in REGIONS.items():
        fm, fr, fk = BASE_TISSUE[name]; ii = list(idx); m[ii] *= fm; r[ii] *= fr; k[ii] *= fk
    na = full_nose()["nose_area"] if parts["nose"] == "rabbit_full" else nose(parts)[1]
    nm, nr, nk = _ck8(np.array([na.mean()])); fm, fr, fk = BASE_TISSUE["nose"]
    return (m, r, k), (nm[0] * fm, nr[0] * fr, nk[0] * fk)


def setup(parts=None, full=None):
    """The engine set to his rebuilt anatomy (everything outside the moving tube). full: rabbit_full's undetermined
    parts (FULL keys); returns full_nose()'s dict for rabbit_full."""
    parts = dict(PARTS, **(parts or {}))
    V.set_wall_radiation(True); V.set_slit(SLIT); V.set_output_bandwidth(20000.0)
    q = 4.0 * (1.0 if parts["walls"] == "bun" else BASE_LOSS_Q)
    if parts["nose"] == "rabbit_full":
        fn = full_nose(**(full or {})); V.set_options(fossa=False)
        V.set_losses(True, q=q, ref_area=3.0, nose_factor=float(fn["lining"]), nostril_damping=float(NOSTRIL))
        apply_full_nose(fn)
        return fn
    V.set_pockets([], [], [], []); V.reset_side_wiring()
    nl, na, lining = nose(parts)
    V.set_side_anatomy(TRACHEA[0], TRACHEA[1], nl, na, 0.05, 0.3, 1e-4); V.set_options(fossa=False)
    V.set_losses(True, q=q, ref_area=3.0, nose_factor=float(lining), nostril_damping=float(NOSTRIL))
    V.set_sinuses(sinuses(parts))
    V.set_pockets([], [], [], [])


# --- his buzz opening his folds ------------------------------------------------------------------------------------
LUNG = 9000.0          # dPa (900 Pa: the bun folds' fitted push; rabbit larynges phonate from ~700 Pa)
PEAK = 20.0            # cm3/s: his airflow at its strongest (opening ~1.4 mm2 at 900 Pa; docs/HIS_BUZZ.md §5)
THICK = 0.045          # cm: the folds' depth
_D = np.load(ROOT / "models/his_voice.npz")


def his_cycles():
    """His recovered cycles of the "a" (0.155 s) and the "ar" (0.375 s), each averaged with its neighbours (as the
    render), at their own lengths at SR, shut = 0 flow; played forward then back (a smooth loop)."""
    C = []
    for i in (1, 3):
        cy = np.split(_D[f"cyc_{i}"], np.cumsum(_D[f"len_{i}"])[:-1]); L = 1024
        S = np.array([np.interp(np.linspace(0, 1, L, endpoint=False), np.linspace(0, 1, len(c), endpoint=False), c) for c in cy])
        S = np.array([S[max(0, j - 1): j + 2].mean(0) for j in range(len(S))])
        for s, c in zip(S, cy):
            n = int(round(len(c) * SR / 48000)); q = np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, L, endpoint=False), s)
            C.append(q - q.min())
    return C + C[-2:0:-1]


def _seq(cycles, dur, scale=1.0):
    out, idx = [], []
    while len(out) < dur * SR:
        for j, c in enumerate(cycles):
            n = max(8, int(round(len(c) * scale)))
            out.extend(np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, len(c), endpoint=False), c)); idx.extend([j] * n)
    return np.array(out[: int(dur * SR)]), np.array(idx[: int(dur * SR)])


def held(fr, drive, dur, parts=None, follow=True):
    """A held shape: drive = the folds' opening (cm2 per sample). Returns (audio, flow through the folds)."""
    nfr = int(dur * SR) // V.STEP + 1; n = (nfr - 1) * V.STEP
    d = np.r_[drive, np.zeros(n)][:n]
    w = walls(fr["areas"], parts); V.set_walls(*w[0], nose=w[1])
    return V.synth_area([fr] * nfr, d, LUNG, THICK, follow=follow)


def calibrate(fr_a, parts=None, its=25, dur=0.6, verbose=False):
    """The opening that lets exactly his airflow through his folds in the shape fr_a (his "a"). Returns the opening
    of each of his cycles (a list), the airflow error history (% of his peak) and the widest opening (cm2)."""
    cyc = his_cycles(); u, idx = _seq(cyc, dur); u = u * PEAK / u.max()
    n = (int(dur * SR) // V.STEP) * V.STEP; u, idx = u[:n], idx[:n]
    on = u > 0.02 * PEAK; G = np.sqrt(2 * LUNG / _RHO)
    A = np.where(on, u / G, 0.0); best = (9e9, A); hist = []
    m = slice(int(0.1 * SR), int(0.55 * SR))
    for it in range(its):
        y, U = held(fr_a, A, dur, parts)
        e = float(np.sqrt(np.mean((U[m] - u[m]) ** 2)) / PEAK); hist.append(round(100 * e, 2))
        if verbose:
            print(f"  calibration {it}: {100 * e:.2f}%", flush=True)
        if e < best[0]:
            best = (e, A.copy())
        du = np.convolve(u - U, np.ones(5) / 5, mode="same")
        A = np.where(on, np.clip(A + 0.5 * du / G, 0.0, 0.05), 0.0)
    A = best[1]
    # each cycle's opening, from its last full appearance inside the fitted stretch
    per = {}
    st = np.r_[0, np.where(np.diff(idx) != 0)[0] + 1]; en = np.r_[st[1:], len(idx)]
    for a_, b_ in zip(st, en):
        if a_ >= m.start and b_ <= m.stop:
            per[int(idx[a_])] = A[a_:b_]
    ops = [per.get(j) for j in range(len(cyc))]
    ops = [o if o is not None else (cyc[j] / G) for j, o in enumerate(ops)]
    return ops, hist, float(A.max())


def opening_at(ops, f0, dur):
    """His folds' opening for a held sound at pitch f0: his cycles in order, each re-timed by the same factor (his
    own cycle-to-cycle variation kept)."""
    native = SR / np.mean([len(o) for o in ops])
    return _seq(ops, dur, scale=native / f0)[0]


def save_opening(ops, path, info):
    np.savez_compressed(path, lens=np.array([len(o) for o in ops]), ops=np.concatenate(ops), info=json.dumps(info))


def load_opening(path):
    d = np.load(path); return np.split(d["ops"], np.cumsum(d["lens"])[:-1]), json.loads(str(d["info"]))
