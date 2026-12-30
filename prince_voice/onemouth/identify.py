"""WORKPLAN Step 7: a mouth as numbers (its unknowns), its harmonics at his own pitches, and how well his clip pins
each number (Fisher information, Cramér-Rao bounds, the weakest combinations).

The mouth is the stopped model's anatomy (Steps 2-5's template: tube, nose, sinuses, pockets, walls, head) moved by
the unknowns below. The pulse is an LF pulse (Fant 1995's Rd form; ONE_MOUTH_PLAN 5.1 "an LF pulse"); the folds'
own model (r5) is the full pass's business. Nothing here is fitted to his clip except each sound's pulse and level,
which set a realistic "true" mouth to analyse around.

Unknowns (theta):
  shared   scale (log: every length x s, area x s^2, volume x s^3, head radius x s), wall_m and wall_b (log factors
           on the walls' mass and loss), nose_A (log, the nasal passages' width), nostril_A (log), sinus_V (log, the
           sinuses' volumes), mic_tilt (dB per octave about 1 kHz: the microphone's smooth tone)
  per shape c0..c{K-1} (log-area in K smooth regions along the tube, folds to lips), velum (cm^2, added)
  per stretch Rd (the pulse's shape), gain (dB)
"""
from dataclasses import dataclass, field
import numpy as np
from scipy.optimize import brentq

K_REGIONS = 8
NARES = 2


# ---------------------------------------------------------------------------------------------------------------
# the LF pulse
# ---------------------------------------------------------------------------------------------------------------
def lf_rd(Rd):
    """Fant (1995): the LF timing ratios from Rd (valid ~0.3-2.7; used to 3.5 as a smooth family)."""
    Ra = (-1.0 + 4.8 * Rd) / 100.0
    Rk = (22.4 + 11.8 * Rd) / 100.0
    Rg = Rk / (4.0 * (0.11 * Rd / (0.5 + 1.2 * Rk) - Ra))
    return Ra, Rk, Rg


def lf_derivative(Rd, N=8192, timing=None):
    """One period (T0 = 1) of the LF flow derivative, Ee = 1, zero net flow. timing: (Ra, Rk, Rg) given directly
    (a pulse off Fant's Rd line; Rd is then ignored)."""
    Ra, Rk, Rg = lf_rd(Rd) if timing is None else timing
    tp = 1.0 / (2.0 * Rg); te = tp * (1.0 + Rk); ta = Ra
    if not (0 < tp < te < 1.0 and ta > 0):
        raise ValueError(f"LF timing out of range for Rd={Rd} {timing}")
    eps = 1.0 / ta
    for _ in range(200):
        eps = (1.0 - np.exp(-eps * (1.0 - te))) / ta
    t = (np.arange(N) + 0.5) / N
    wg = np.pi / tp
    ret = -(1.0 / (eps * ta)) * (np.exp(-eps * (t - te)) - np.exp(-eps * (1.0 - te)))

    def E_of(alpha):
        E0 = -1.0 / (np.exp(alpha * te) * np.sin(wg * te))
        return np.where(t <= te, E0 * np.exp(alpha * t) * np.sin(wg * t), ret)
    grid = np.linspace(-30, 300, 331)
    vals = [E_of(a).mean() for a in grid]
    i = next(j for j in range(len(grid) - 1) if np.sign(vals[j]) != np.sign(vals[j + 1]))
    alpha = brentq(lambda a: E_of(a).mean(), grid[i], grid[i + 1], xtol=1e-10)
    return E_of(alpha)


_LF_CACHE = {}


def lf_flow_harmonics_t(timing, n):
    """|U_g| of harmonics 1..n of an LF flow with the given (Ra, Rk, Rg)."""
    key = tuple(round(float(v), 6) for v in timing)
    if key not in _LF_CACHE:
        if len(_LF_CACHE) > 5000:      # bounded (a fit visits many pulse shapes; values unchanged)
            _LF_CACHE.clear()
        E = lf_derivative(None, timing=timing)
        C = np.fft.rfft(E) / len(E)
        _LF_CACHE[key] = np.abs(C[1:200]) / (2 * np.pi * np.arange(1, 200))
    return _LF_CACHE[key][:n]


def lf_flow_harmonics(Rd, n):
    """|U_g| of harmonics 1..n of the LF flow (relative; T0 = 1): the derivative's harmonics / (2 pi k)."""
    key = round(float(Rd), 6)
    if key not in _LF_CACHE:
        if len(_LF_CACHE) > 5000:      # bounded (a fit visits many pulse shapes; values unchanged)
            _LF_CACHE.clear()
        E = lf_derivative(Rd)
        C = np.fft.rfft(E) / len(E)
        _LF_CACHE[key] = np.abs(C[1:200]) / (2 * np.pi * np.arange(1, 200))
    return _LF_CACHE[key][:n]


# ---------------------------------------------------------------------------------------------------------------
# a mouth as numbers
# ---------------------------------------------------------------------------------------------------------------
SHARED = ["scale", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt"]
# the tube's own length (log factor on the folds-to-lips lengths only; the nose, sinuses and head keep the size's
# scaling): an unknown of its own when FREE_LENGTH (Step 7.5 found the family needs it)
FREE_LENGTH = False


def area_basis(n=40, K=K_REGIONS):
    """K smooth bumps (raised cosines) along the n sections, summing to 1 everywhere."""
    x = np.arange(n) / (n - 1) * (K - 1)
    Bm = np.zeros((n, K))
    for k in range(K):
        d = np.abs(x - k)
        Bm[:, k] = np.where(d < 1, 0.5 * (1 + np.cos(np.pi * d)), 0.0)
    return Bm / Bm.sum(1, keepdims=True)


@dataclass
class Theta:
    shared: dict = field(default_factory=lambda: {k: 0.0 for k in SHARED + ["length"]})
    shapes: dict = field(default_factory=dict)      # shape label -> dict(c=array(K), velum=float)
    stretches: dict = field(default_factory=dict)   # stretch id -> dict(Rd=float, gain=float)

    def vector(self, names):
        return np.array([self.get(n) for n in names])

    def get(self, name):
        kind, *rest = name.split(":")
        if kind == "g":
            return self.shared[rest[0]]
        if kind == "c":
            return float(self.shapes[rest[0]]["c"][int(rest[1])])
        if kind == "v":
            return self.shapes[rest[0]]["velum"]
        return self.stretches[rest[0]][rest[1]]

    def set(self, name, val):
        kind, *rest = name.split(":")
        if kind == "g":
            self.shared[rest[0]] = float(val)
        elif kind == "c":
            self.shapes[rest[0]]["c"][int(rest[1])] = float(val)
        elif kind == "v":
            self.shapes[rest[0]]["velum"] = float(val)
        else:
            self.stretches[rest[0]][rest[1]] = float(val)

    def copy(self):
        return Theta(dict(self.shared), {k: dict(c=np.array(v["c"], float), velum=v["velum"])
                                         for k, v in self.shapes.items()},
                     {k: dict(v) for k, v in self.stretches.items()})


ENGINE_FORM = dict(mode="engine", head=dict(kind="baffle"), sqrt_s="engine", stiffen=True, discrete=(176400.0, 0.505))


def build_tract(SC, fr, fn, f, th: Theta, shape, grain=4, form="exact", sub=None):
    """The template's sound `shape` moved by theta, as a calculator Tract at frequencies f (no windpipe: the LF
    pulse is the flow through the folds; sub="tree": with the windpipe and airway tree, for the folds' full pass)."""
    import copy
    g = th.shared; s = float(np.exp(g["scale"]))
    sh = th.shapes[shape]
    Bm = area_basis(len(fr["areas"]), len(sh["c"]))
    fr2 = dict(fr)
    fr2["lengths"] = np.asarray(fr["lengths"], float) * s * float(np.exp(g.get("length", 0.0)))
    fr2["areas"] = np.asarray(fr["areas"], float) * s * s * np.exp(Bm @ np.asarray(sh["c"], float))
    fr2["velum"] = max(float(sh["velum"]), 0.0) * s * s
    fn2 = copy.deepcopy(fn)
    nA = np.exp(g["nose_A"]); oA = np.exp(g["nostril_A"]); vV = np.exp(g["sinus_V"])
    fn2["nose_len"] = np.asarray(fn["nose_len"], float) * s
    # the template's nose: a 4-section duct (set by the velum's blend) splitting into two passages; the nostrils
    # proper are each passage's last NARES sections (the narrow nares)
    na = np.asarray(fn["nose_area"], float) * s * s * nA
    na[-NARES:] *= oA
    fn2["nose_area"] = na
    sp, l2, a2 = fn["nose2"]
    a2 = np.asarray(a2, float) * s * s * nA
    a2[-NARES:] *= oA
    fn2["nose2"] = (sp, np.asarray(l2, float) * s, a2)
    fn2["sinuses"] = [(a * s * s, l * s, v * s ** 3 * vV) for (a, l, v) in fn["sinuses"]]
    fn2["pockets"] = [(c, a * s * s, l * s, v * s ** 3) for (c, a, l, v) in fn["pockets"]]
    if form == "engine":         # the engine's own form (Step 5's check: its baffle, wall stiffening, time steps)
        T = SC.from_engine(fr2, fn2, f, grain=grain, sub=sub, **ENGINE_FORM)
    else:
        T = SC.from_engine(fr2, fn2, f, grain=grain, mode="exact", sub=sub,
                           head=dict(kind="sphere", a=2.25 * s, theta=30.0))
    wm, wb = np.exp(g["wall_m"]), np.exp(g["wall_b"])

    def scale_walls(p):
        if getattr(p, "wall", None) is not None and not isinstance(p.wall, (int, float)):
            M_, B_, K_ = p.wall
            p.wall = (np.asarray(M_) * wm, np.asarray(B_) * wb, K_)
        for _, k in getattr(p, "kids", []):
            if hasattr(k, "A"):
                scale_walls(k)
    scale_walls(T.tube)
    if form != "engine":         # the wide tube (calc.Pipe.modes; Da Boss 12-29): off unless STEP8_WIDE_MODES > 1
        T.tube.modes = wide_modes()
    return T


def wide_modes():
    """How many round modes the main tube's widest slice carries (the wide tube, multimodal.py): the environment's
    STEP8_WIDE_MODES (so pool workers inherit it); unset or 1: the plane wave alone (the old tube, bit for bit). The
    Step 8 game sets 12 when it loads (step8_folds, Da Boss 12-30)."""
    import os
    return max(1, int(os.environ.get("STEP8_WIDE_MODES", "1")))


def engine_grain():
    """The main tube's grain wherever the game and its engine build it: the environment's STEP8_GRAIN (so pool workers
    inherit it). Unset or "none": the engine's 40 steps (the game from Step 7.2 to 12-29, bit for bit); 4: the
    ledger's smooth mouth (Step 4: 160 slices). The Step 8 game sets 4 when it loads (step8_folds, Da Boss 12-30)."""
    import os
    v = os.environ.get("STEP8_GRAIN", "none").strip().lower()
    return None if v in ("", "none") else int(v)


def game_tube_defaults():
    """The Step 8 game's tube (Da Boss 12-30, "Smooth and finer ee's"): the ledger's smooth mouth (160 slices, Step 4)
    with the wide tube (12 round modes, 12-29), unless the environment already names one. Called as each Step 8 module
    loads (so a parent and its pool workers agree); Step 7's proof scripts do not, and keep their own world.
    STEP8_GRAIN=none and STEP8_WIDE_MODES=1: the old 40-step plain tube, bit for bit."""
    import os
    os.environ.setdefault("STEP8_GRAIN", "4")
    os.environ.setdefault("STEP8_WIDE_MODES", "12")


def plain_tube():
    """True when the tube is the old one (40 steps, plane wave): files named without a tube tag hold that tube's fits."""
    return engine_grain() is None and wide_modes() == 1


def mic_db(f, tilt):
    return tilt * np.log2(np.maximum(np.asarray(f, float), 1.0) / 1000.0)


# ---------------------------------------------------------------------------------------------------------------
# the data: his harmonics, non-overlapping frames, values only
# ---------------------------------------------------------------------------------------------------------------
def his_stretches(npz, shape_of_segment, fmax=8000.0, phase=0, ncyc=3, edge_s=0.0, segments=None):
    """Per clip segment used: the frames (every ncyc-th, so no two overlap), each with its f0, harmonic numbers,
    levels (dB) and error bars (dB), values only. edge_s > 0: frames whose centre is within edge_s of a boundary
    with the next or previous voiced sound (a join: two shapes in one window) are left out."""
    z = npz
    out = {}
    if edge_s > 0:
        from prince_voice.onemouth import clip as C
        segs = C.SEGMENTS if segments is None else segments
    for seg, shape in shape_of_segment.items():
        js = np.where(z["seg"] == seg)[0]
        if edge_s > 0:
            a, b = segs[seg][1], segs[seg][2]
            jp = seg - 1 in shape_of_segment and segs[seg - 1][2] == a
            jn = seg + 1 in shape_of_segment and segs[seg + 1][1] == b
            keep = np.ones(len(js), bool)
            if jp:
                keep &= z["t"][js] - a >= edge_s
            if jn:
                keep &= b - z["t"][js] >= edge_s
            js = js[keep]
        js = js[phase::ncyc]
        rows = []
        for j in js:
            f0 = float(z["f"][j]); K = int(z["K"][j])
            k = np.arange(1, K + 1)
            ok = (~z["floor"][j][:K]) & (k * f0 <= fmax) & np.isfinite(z["sig_db"][j][:K])
            if ok.sum() == 0:
                continue
            lev = 20 * np.log10(np.maximum(z["amp"][j][:K][ok], 1e-12))
            rows.append(dict(t=float(z["t"][j]), f0=f0, k=k[ok], level=lev,
                             sig=np.maximum(z["sig_db"][j][:K][ok], 0.05)))
        out[str(seg)] = dict(shape=shape, frames=rows)
    return out


class Model:
    """Predicts every used harmonic of every stretch from theta; the template and the data are fixed."""

    def __init__(self, SC, template, data, grain=4, form="exact"):
        self.SC, self.T, self.data, self.grain, self.form = SC, template, data, grain, form
        self.freqs = {}
        for st, d in data.items():
            fs = np.unique(np.concatenate([fr["k"] * fr["f0"] for fr in d["frames"]])) if d["frames"] else np.array([])
            self.freqs[st] = fs
        self._Hcache = {}

    def H_shape(self, th, shape, stretches):
        """|H| (dB) at every frequency the given stretches need, for one shape."""
        fs = np.unique(np.concatenate([self.freqs[s] for s in stretches]))
        key = (shape, tuple(stretches), tuple(round(v, 12) for v in th.shared.values()),
               tuple(np.round(th.shapes[shape]["c"], 12)), round(th.shapes[shape]["velum"], 12))
        if key in self._Hcache:
            return fs, self._Hcache[key]
        fr, fn = self.T[shape]
        T = build_tract(self.SC, fr, fn, fs, th, shape, self.grain, self.form).build()
        H = T.voiced()["H_tube"]
        if self.form == "engine":    # the engine's output: the backward difference, not the derivative (Step 5)
            SR = ENGINE_FORM["discrete"][0]; w = 2 * np.pi * fs
            H = H * ((1 - np.exp(-1j * w / SR)) * SR) / (1j * w)
        if len(self._Hcache) > 2000:
            self._Hcache.clear()
        self._Hcache[key] = 20 * np.log10(np.abs(H) + 1e-30)
        return fs, self._Hcache[key]

    def predict(self, th, only_shapes=None):
        """dict stretch -> predicted levels, frame by frame (concatenated in the data's order)."""
        by_shape = {}
        for st, d in self.data.items():
            by_shape.setdefault(d["shape"], []).append(st)
        out = {}
        for shape, sts in by_shape.items():
            if only_shapes is not None and shape not in only_shapes:
                continue
            fs, Hdb = self.H_shape(th, shape, sts)
            for st in sts:
                p = th.stretches[st]
                rows = []
                for fr in self.data[st]["frames"]:
                    fk = fr["k"] * fr["f0"]
                    U = lf_flow_harmonics(p["Rd"], int(fr["k"].max()))[fr["k"] - 1]
                    rows.append(20 * np.log10(U) + np.interp(fk, fs, Hdb) + mic_db(fk, th.shared["mic_tilt"])
                                + p["gain"])
                out[st] = np.concatenate(rows) if rows else np.array([])
        return out

    def observed(self):
        return {st: (np.concatenate([fr["level"] for fr in d["frames"]]) if d["frames"] else np.array([]),
                     np.concatenate([fr["sig"] for fr in d["frames"]]) if d["frames"] else np.array([]))
                for st, d in self.data.items()}


def param_names(th: Theta):
    names = [f"g:{k}" for k in SHARED] + (["g:length"] if FREE_LENGTH else [])
    for sh, v in th.shapes.items():
        names += [f"c:{sh}:{i}" for i in range(len(v["c"]))] + [f"v:{sh}"]
    for st in th.stretches:
        names += [f"s:{st}:Rd", f"s:{st}:gain"]
    return names


STEPS = {"g": 0.01, "c": 0.02, "v": 0.01, "Rd": 0.02, "gain": 0.1, "mic_tilt": 0.1}


def jacobian(model: Model, th: Theta, names, one_sided=False):
    """d(prediction)/d(theta) in error bars, per used harmonic (rows) and unknown (columns); central differences
    (one_sided: forward differences from theta, half the work, for the fits' search steps only).
    A per-shape or per-stretch unknown only touches its own shape's stretches."""
    obs = model.observed()
    P0 = model.predict(th) if one_sided else None
    order = list(model.data)
    sig = np.concatenate([obs[s][1] for s in order])
    offs = np.cumsum([0] + [len(obs[s][0]) for s in order])
    J = np.zeros((len(sig), len(names)))
    shape_of = {s: model.data[s]["shape"] for s in order}
    for j, n in enumerate(names):
        kind, *rest = n.split(":")
        if kind == "g":
            h = STEPS.get(rest[0], STEPS["g"]); shapes = None
        elif kind == "c":
            h = STEPS["c"]; shapes = {rest[0]}
        elif kind == "v":
            h = STEPS["v"]; shapes = {rest[0]}
        else:
            h = STEPS[rest[1]]; shapes = {shape_of[rest[0]]}
        x0 = th.get(n)
        tp, tm = th.copy(), th.copy()
        if one_sided or (kind == "v" and x0 - h < 0):   # the velum cannot be negative: one-sided at a shut velum
            tp.set(n, x0 + h); den = h
            Pp, Pm = model.predict(tp, shapes), (P0 if one_sided else model.predict(tm, shapes))
        else:
            tp.set(n, x0 + h); tm.set(n, x0 - h); den = 2 * h
            Pp, Pm = model.predict(tp, shapes), model.predict(tm, shapes)
        for i, s in enumerate(order):
            if s in Pp:
                J[offs[i]:offs[i + 1], j] = (Pp[s] - Pm[s]) / den / sig[offs[i]:offs[i + 1]]
    return J, sig, offs, order


def fisher_summary(J, names, units=None):
    F = J.T @ J
    w, V = np.linalg.eigh(F)
    Fi = np.linalg.pinv(F, rcond=1e-12)
    cr = np.sqrt(np.maximum(np.diag(Fi), 0))
    D = np.sqrt(np.maximum(np.diag(Fi), 1e-300))
    corr = Fi / np.outer(D, D)
    return dict(F=F, eig=w, vecs=V, cr=cr, corr=corr)
