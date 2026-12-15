"""His anatomy as numbers a Branched Bnuy can change (Da Boss 12-15: "this Branched Bnuy attempts to see if an
anatomical change in a certain direction could help him achieve this, with no rules as to how far the anatomy can be
changed. The only rule is the one I previously wrote, that an improvement somewhere can't be at the expense of
everything else, and, of course, that he stays small ... Try to harmonize the change with the smallness").

Every knob at 0 is his mouth exactly as it is (checked: the same samples, bit for bit, as evolve1.render_at). Lengths,
widths and volumes are log2 factors (+1 = twice, -1 = half); palate and vestibule are in his reference millimetres.
No knob has a limit of its own; only physics (an area or a length must stay above zero).

  neck        his descended larynx: how far down his neck it sits (his one adaptation; 2.6 cm now)
  pharynx     the throat's length from the larynx's top to the nose's opening (the soft palate's free edge)
  mouth       the mouth's length from there to the incisors (a longer or shorter muzzle)
  lips        his lips' length (the tube in front of the incisors)
  throat_w    the throat's width (the neck and the throat up to the jaw's hinge)
  back_w      the mouth's width over the tongue's back (the cheek teeth)
  front_w     the mouth's width at the front (the diastema, the incisors, the lips)
  palate      the palate's arch (mm, + = a higher vault over the tongue)
  tongue      the tongue's hump: how much it rises (x its 4.2 mm)
  tongue_w    the tongue's hump: how broad it is (x its 6.5 mm)
  vestibule   his larynx's own short narrow tube just above the folds (mm; 0 = none, as now)
  larcav      the laryngeal cavity above the folds (its size)
  cheek       his cheek space off the mouth (its volume)
  nose        his nose's length (the passages)
  nose_vol    his nose's volume (the passages)
  walls       his tissue's thickness (x LAMBDA: how heavy and soft his walls are)
"""
import json
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]

KNOBS = ("neck", "pharynx", "mouth", "lips", "throat_w", "back_w", "front_w", "palate", "tongue", "tongue_w",
         "vestibule", "larcav", "cheek", "nose", "nose_vol", "walls")
MM = ("palate", "vestibule")                  # additive, in reference mm; every other knob is a log2 factor
STEP = dict(palate=2.0, vestibule=4.0)        # one "step" for the scan (log2 knobs: 0.32 = x1.25)
DEFAULT = {k: 0.0 for k in KNOBS}

_A = dict(DEFAULT)
_ORIG = {}


def install(B, P):
    """Wire the knobs into the mouth (bun3 as B, phrase4 as P). Called once per worker, after evolve1._load()."""
    if _ORIG:
        return
    import prince_voice.bunmouth as BM
    _ORIG.update(tube=B.tube, full_nose=B.full_nose, W=BM._W.copy(), lam=B.LAMBDA, B=B, P=P, BM=BM,
                 fixed=dict(P.P4.FIXED), BunMouth=B.BunMouth, g=BM._g)
    B.tube = _tube
    B.full_nose = _full_nose


def set_anatomy(a=None):
    """Set the knobs (a dict; missing = 0) for every render that follows in this process."""
    B, P, BM = _ORIG["B"], _ORIG["P"], _ORIG["BM"]
    _A.clear(); _A.update(DEFAULT); _A.update({k: float(v) for k, v in (a or {}).items()})
    # widths: the reference width profile, x a factor per region (smoothly joined)
    ws = BM._WS
    f = np.interp(ws, [0, 30, 40, 52, 58, 74], [_A["throat_w"], _A["throat_w"], _A["back_w"], _A["back_w"], _A["front_w"], _A["front_w"]])
    BM._W = _ORIG["W"] * 2.0 ** f
    B.LAMBDA = _ORIG["lam"] * 2.0 ** _A["walls"]
    fx = _ORIG["fixed"]
    P.P4.FIXED["cheek_vol"] = fx["cheek_vol"] * 2.0 ** _A["cheek"]


def current():
    return dict(_A)


def _is_default():
    return all(v == 0.0 for v in _A.values())


def _tube(p, parts=None):
    """bun3.tube with his anatomy's knobs (at 0: bun3.tube itself)."""
    B = _ORIG["B"]
    if _is_default():
        return _ORIG["tube"](p, parts)
    BM = _ORIG["BM"]
    tongue, tongue_w = 2.0 ** _A["tongue"], 2.0 ** _A["tongue_w"]

    class _M(B.BunMouth):
        def profile(self, q):
            mid, length, gap, width = super().profile(q)
            # the tongue's hump, re-sized: remove the model's hump, add it back bigger / broader
            mu = 40.0 + 16.0 * q.front
            if tongue != 1.0 or tongue_w != 1.0:
                raw = np.where(np.isfinite(self._raw_gap), self._raw_gap, 0.0)
                old = q.body * 4.2 * BM._g(mid, mu, 6.5); new = q.body * 4.2 * tongue * BM._g(mid, mu, 6.5 * tongue_w)
                raw2 = raw + old - new
                lipz = ~np.isfinite(self._raw_gap)
                self._raw_gap = np.where(lipz, np.inf, raw2)
                gap = np.where(lipz, gap, np.maximum(raw2, 0.0))
            return mid, length, gap, width

    lc = B.LARCAV
    lar = (lc[0] * 2.0 ** _A["larcav"], lc[1], lc[2] * 2.0 ** _A["larcav"], lc[3])
    m = _M(B.SIZE, neck_mm=B.NECK_MM * 2.0 ** _A["neck"], larcav=lar, palate_mm=_A["palate"],
           vestibule_mm=max(_A["vestibule"], 0.0))
    a, ln, port, br = m.tube(B.Pose(*[getattr(p, k) for k in ("jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx")]))
    a = a.copy(); ln = ln.copy(); k = B.SIZE
    # the neck tube's width follows the throat's
    n_oral = 37; nb = len(a) - n_oral
    s_ref = np.linspace(0, B.REF_LEN, 38); mid = 0.5 * (s_ref[1:] + s_ref[:-1]); oral = np.arange(nb, len(a))
    # lengths: the throat above the neck (oral-model sections before the nose's opening), the mouth, the lips
    phar = mid < BM.S_PORT
    lipz = mid > B.REF_LEN - 3.0
    ln[oral[phar]] *= 2.0 ** _A["pharynx"]
    ln[oral[~phar & ~lipz]] *= 2.0 ** _A["mouth"]
    ln[oral[lipz]] *= 2.0 ** _A["lips"]
    # the prepended neck tube (between the larynx's own sections and the oral model): its width as the throat's
    neck = max(0.0, B.NECK_MM * 2.0 ** _A["neck"] - 4.0 * p.larynx)          # as BunMouth.tube (its small larynx rise)
    neck_n = max(2, int(round(neck / 2.0))) if neck > 0 else 0
    if neck_n and _A["throat_w"] != 0.0:
        a[nb - neck_n: nb] *= 2.0 ** _A["throat_w"]
    # the rest exactly as bun3.tube (the bun seal, the lip folds, the tongue's sides)
    parts = dict(B.PARTS, **(parts or {}))
    if parts["seal"] == "bun":
        g = 0.2 + 4.5 * p.lips
        a[oral[lipz]] *= (4.5 * p.lips) / g
        fz = (mid > B.FOLD_S[0]) & (mid < B.FOLD_S[1])
        a[oral[fz]] *= (1.0 - p.folds)
        contact = (m._raw_gap[:] < 0) & (mid > 50.0)
        if contact.any() and p.sides < 1.0:
            a[oral[contact]] += (1.0 - p.sides) * B.SIDE_MAX * k * k * 2.0 ** _A["front_w"]
    else:
        if p.lips < 0.04:
            a[-2:] = 1e-4
    return a, ln, port, float(np.sum(ln[:br]))


def _full_nose(**kw):
    if _A["nose"] != 0.0 or _A["nose_vol"] != 0.0:
        kw = dict(kw)
        kw["length_x"] = kw.get("length_x", 1.0) * 2.0 ** _A["nose"]
        kw["vol_x"] = kw.get("vol_x", 1.0) * 2.0 ** _A["nose_vol"]
    return _ORIG["full_nose"](**kw)


def describe(a=None):
    """His anatomy with these knobs, in plain sizes (cm, cm2, cm3), for the ledger and the smallness check."""
    B, P = _ORIG["B"], _ORIG["P"]
    keep = current(); set_anatomy(a or {})
    try:
        p = B.P3(jaw=0.3, body=0.0, front=0.5, lips=0.6)
        a_, ln, port, xb = _tube(p)
        fn = _full_nose(**P.P4.full_of(*_DESC_ARGS)) if _DESC_ARGS else None
        nb = len(a_) - 37
        s_ref = np.linspace(0, B.REF_LEN, 38); mid = 0.5 * (s_ref[1:] + s_ref[:-1])
        oral_len = float(ln[nb:].sum()); throat_below = float(ln[:nb].sum())
        phar = float(ln[nb:][mid < _ORIG["BM"].S_PORT].sum())
        w, ws = _ORIG["BM"]._W, _ORIG["BM"]._WS
        out = dict(airway_cm=round(float(ln.sum()), 2), larynx_and_neck_cm=round(throat_below, 2),
                   head_cm=round(oral_len - phar, 2), throat_cm=round(phar, 2),
                   widest_mouth_mm=round(float(w[ws >= 40].max()) * B.SIZE, 1),
                   widest_throat_mm=round(float(w[ws <= 30].max()) * B.SIZE, 1), tissue_x=round(2.0 ** _A["walls"], 2))
        if fn is not None:
            out.update(nose_cm=fn["info"]["length_cm"], nose_cm3=round(float(fn["info"]["vol_L"] + fn["info"]["vol_R"]), 3))
        out["cheek_cm3"] = round(P.P4.FIXED["cheek_vol"], 3)
        return out
    finally:
        set_anatomy(keep)


_DESC_ARGS = None


def set_desc_args(*args):
    global _DESC_ARGS
    _DESC_ARGS = args


def smallness(a):
    """How much bigger than he is now this anatomy makes him: the growth (log2, only growth counts) of his outer sizes,
    measured from the anatomy itself: his head's length, his head's width, how far down his neck his larynx sits (and
    its length), his nose (length; volume as a length, the cube root), his cheek space (likewise). 0 = no bigger."""
    if "base" not in _SMALL:
        _SMALL["base"] = describe({})
    b, d = _SMALL["base"], describe(a)
    grow = [np.log2((d["head_cm"] + d["throat_cm"]) / (b["head_cm"] + b["throat_cm"])),
            np.log2(max(d["widest_mouth_mm"], d["widest_throat_mm"]) / max(b["widest_mouth_mm"], b["widest_throat_mm"])),
            np.log2(d["larynx_and_neck_cm"] / b["larynx_and_neck_cm"]),
            max(np.log2(d["nose_cm"] / b["nose_cm"]), np.log2(d["nose_cm3"] / b["nose_cm3"]) / 3),
            np.log2(d["cheek_cm3"] / b["cheek_cm3"]) / 3]
    return float(sum(max(g, 0.0) for g in grow))


_SMALL = {}


def merged(*parts):
    """Anatomies added together (every knob is additive: log2 factors and mm); knobs at 0 left out."""
    out = dict(DEFAULT)
    for q in parts:
        for k, v in (q or {}).items():
            out[k] += float(v)
    return {k: v for k, v in out.items() if v != 0.0}


def adopted_path(tag):
    return ROOT / f"models/evolve/{tag}_anatomy.json"


def load_adopted(tag):
    """The anatomy the main mouth uses (adopted from branches, Da Boss 12-15: "If the branch itself is better in every
    way, then apply the change"); {} = his anatomy as built."""
    p = adopted_path(tag)
    return dict(json.load(open(p))["anatomy"]) if p.exists() else {}
