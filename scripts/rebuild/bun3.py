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
  nose     "rabbit"  a rabbit's nasal airway scaled to his weight (Corley et al. 2009, 4.46 kg: 5.85 cm3, 113 cm2,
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
    nl, na, _ = nose(parts); nm, nr, nk = _ck8(np.array([na.mean()])); fm, fr, fk = BASE_TISSUE["nose"]
    return (m, r, k), (nm[0] * fm, nr[0] * fr, nk[0] * fk)


def setup(parts=None):
    """The engine set to his rebuilt anatomy (everything outside the moving tube)."""
    parts = dict(PARTS, **(parts or {}))
    V.set_wall_radiation(True); V.set_slit(SLIT); V.set_output_bandwidth(20000.0)
    nl, na, lining = nose(parts)
    V.set_side_anatomy(TRACHEA[0], TRACHEA[1], nl, na, 0.05, 0.3, 1e-4); V.set_options(fossa=False)
    q = 4.0 * (1.0 if parts["walls"] == "bun" else BASE_LOSS_Q)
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
