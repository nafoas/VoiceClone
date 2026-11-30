"""His bun mouth inside VocalTractLab (our engine build): the tube, cut so the nose branches at HIS velum,
and his side anatomy (windpipe, nose, sinuses, throat pockets) instead of VocalTractLab's human defaults.

Why (2026-11-24): VocalTractLab's synthesizer keeps its own working tube whose side parts are always the human
defaults (a 23 cm windpipe of 2.5-4 cm2, a human nose of 0.8-4.2 cm2 with 57 cm3 of sinuses, a 3 cm piriform
fossa): the speaker file's sizes never reach it when the tube is given directly. And the nose always branches
after section 16 of 40, wherever that falls in our tube. Our engine build now carries the side parts through
(Tube::copyStaticParts) and takes them from vtlSetSideAnatomy; here they are set to his.

His values (starting points; each is a search variable, ROADMAP Step 5):
- windpipe: 6.0 cm long, 0.33 cm2 (rabbit trachea ~6-7 mm across, CT; BUN_MOUTH Step 3i)
- nose: the bun model's nasal passage (BunMouth.nasal: 0.30..0.12 cm2 x size^2, length x nlen),
  behind a 0.3 cm velum port, as in the frequency-domain mouth
- sinuses: none to speak of (the bun model had none): VocalTractLab's human sinuses x SINUS^3 in volume
- piriform fossa: FOSSA = (length cm, volume cm3) or None (the bun model rejected it: worse "ee"s);
  models/bun.speaker's 1.375 cm / 0.2496 cm3 (human x0.55) when on
"""
import os

import numpy as np

import vtl_tube as V

N_PHARYNX = 16   # VocalTractLab: the nose branches after this many of the 40 sections
TRACHEA = (float(os.environ.get("TRACHEA_LEN", 6.0)), float(os.environ.get("TRACHEA_AREA", 0.33)))
SINUS = float(os.environ.get("SINUS", 0.05))
FOSSA = None if os.environ.get("FOSSA", "off") == "off" else (1.375, 0.2496)
PORT_LEN = 0.3   # cm, the velum port (as in the frequency-domain mouth)


# His tissue, region by region (ROADMAP Step 3.1), over the 40 re-cut sections (16 glottis->velum, 24 velum->lips;
# the mouth sections are ~0.2 cm). One tube section has one wall: each region's value is the tissue that lines
# it most. Values are multiples of VocalTractLab's human wall (2.4 g/cm2, 5000 dyn s/cm3, 100000 dyn/cm3).
REGIONS = {"larynx": range(0, 2),        # laryngeal cavity above the folds (~0.6 cm)
           "throat": range(2, 16),       # pharynx, up to the velum
           "soft_palate": range(16, 20), # velum and the back of the mouth
           "mouth": range(20, 36),       # hard palate over the tongue, cheeks at the sides
           "gums": range(36, 38),        # around the incisors
           "lips": range(38, 40)}        # his (split) lips
TISSUE_KEYS = list(REGIONS) + ["nose"]


def set_his_tissue(t, slit=None):
    """t: {region: (mass x, resistance x, stiffness x)} for REGIONS and "nose" (missing: human x1).
    slit: the loss slit half-width in cm (None: VocalTractLab's 0.6)."""
    m = np.zeros(40); r = np.zeros(40); k = np.zeros(40)
    for name, idx in REGIONS.items():
        fm, fr, fk = t.get(name, (1.0, 1.0, 1.0))
        m[list(idx)] = V.HUMAN_WALL[0] * fm; r[list(idx)] = V.HUMAN_WALL[1] * fr; k[list(idx)] = V.HUMAN_WALL[2] * fk
    fm, fr, fk = t.get("nose", (1.0, 1.0, 1.0))
    V.set_walls(m, r, k, nose=(V.HUMAN_WALL[0] * fm, V.HUMAN_WALL[1] * fr, V.HUMAN_WALL[2] * fk))
    if slit is not None:
        V.set_slit(slit)


def his_nose(size, nlen):
    """19 nose sections (velum side first): 4 for the velum port (re-blended by the engine from the opening),
    15 for his nasal passage, resampled from the bun model's 10."""
    from prince_voice.bunmouth import BunMouth
    na, nl = BunMouth(size).nasal(); nl = nl * nlen
    x = np.r_[0.0, np.cumsum(nl)]; xc = 0.5 * (x[1:] + x[:-1])
    L15 = x[-1] / 15; c15 = (np.arange(15) + 0.5) * L15
    area = np.r_[np.full(4, na[0]), np.interp(c15, xc, na)]
    length = np.r_[np.full(4, PORT_LEN / 4), np.full(15, L15)]
    return length, area


def set_his_side(size, nlen, fossa=FOSSA, trachea=TRACHEA, sinus=SINUS):
    nl, na = his_nose(size, nlen)
    fl, fv = fossa if fossa else (0.3, 1e-4)   # "off": a vanishing pocket (the engine always couples one)
    V.set_side_anatomy(trachea[0], trachea[1], nl, na, sinus, fl, fv)
    V.set_options(fossa=bool(fossa))   # off: the option too, so it is truly absent


def frame(a, L, frac, artic, incisor, velum, ts3=0.0, n_old=40):
    """His tube (n_old equal sections over L cm, glottis to lips) re-cut into VocalTractLab's 40: 16 from the
    glottis to his velum (frac of the length, as the bun model rounds it), 24 from the velum to the lips.
    Each new section takes the length-weighted mean of 1/area of the old sections it covers (keeps narrowings
    and seals: their air mass), and the articulator at its centre."""
    lo = np.arange(n_old) * L / n_old; hi = lo + L / n_old
    xb = round(frac * n_old) * L / n_old
    edges = np.r_[np.linspace(0, xb, N_PHARYNX + 1), np.linspace(xb, L, 40 - N_PHARYNX + 1)[1:]]
    na = np.zeros(40); nart = np.zeros(40, np.int32)
    for k in range(40):
        w = np.clip(np.minimum(hi, edges[k + 1]) - np.maximum(lo, edges[k]), 0, None)
        na[k] = w.sum() / np.sum(w / np.maximum(a, 1e-8))
        c = 0.5 * (edges[k] + edges[k + 1]); nart[k] = artic[min(int(c / (L / n_old)), n_old - 1)]
    return dict(lengths=np.diff(edges), areas=na, artic=nart, incisor=incisor, velum=velum, ts3=ts3)


# Checkpoint 8's yielding walls (Sondhi & Schroeter's wall term, prince_voice/mouth TISSUE wall_r = wall_m = 1, no
# area scaling) in the engine's terms. Their wall admittance per cm of tube, Y = (A / rho c^2) jw w0^2 / ((jw + a) jw + b),
# with a = 130 pi, b = (30 pi)^2, w0 = 406 pi, is exactly a wall of mass M, resistance a M, stiffness b M per cm2
# of wall, with M = 2 sqrt(pi) rho c^2 / (sqrt(A) w0^2): heavier and stiffer per cm2 where the tube is narrow.
_RHO, _C = 1.14e-3, 35000.0
_SS_A, _SS_B, _SS_W0 = 130 * np.pi, (30 * np.pi) ** 2, 406 * np.pi


def ck8_walls(areas, wall_r=1.0, wall_m=1.0):
    A = np.maximum(np.asarray(areas, float), 1e-4)
    w0sq = (_SS_W0 * wall_m) ** 2
    M = 2 * np.sqrt(np.pi) * _RHO * _C ** 2 / (np.sqrt(A) * w0sq)
    return M, _SS_A * wall_r * M, _SS_B * M


def head_baffle_filter(y, sr, radius_cm):
    """Checkpoint 8's head (ee_bunfit.head_baffle): a mouth on a small sphere, (1 + s)/(2 + s) with s = jw a / c:
    low frequencies wrap round his head (-6 dB), highs beam forward. The engine has no head; this is the same
    physical radiation checkpoint 8 applies, as a first-order filter (bilinear)."""
    from scipy.signal import bilinear, lfilter
    tau = radius_cm / _C
    b, a = bilinear([tau, 1.0], [tau, 2.0], fs=sr)
    return lfilter(b, a, y)
