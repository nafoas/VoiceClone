"""The mold's box (docs/MOLD_PLAN.md, revised by docs/MOLD_AUDIT.md; Da Boss 12-31, "Begin"): numbers in, his ũ out.

The pilot (MOLD_PLAN 16): his ũ alone (his clip 0.61-0.73 s). The anatomy is held at the one-anatomy fit of all his
voiced sounds (B7's joint, as D7 used it): one sound cannot set the anatomy alone, and the full build learns it from
every stretch together (MOLD_AUDIT 12). Everything that belongs to the ũ is free, his folds' shape included:
  - the tube: the ũ's 8 widths and velum, and its movement (lips, tongue, velum), as step8_move.MovingSound;
  - his folds' shape (B2's four numbers: medial thickness, cover depth, underside slope, body/cover stiffness),
    each shape's 3D mesh and modes built once (build_engine.fold_shape) into a library drawn from evenly;
  - per sound: the folds' size, push, rest gap and damping (step8_folds' F), the push's movement, the pitch path
    (the folds' stiffness at the ũ's start and its change across it), the jet's turbulent push (strength and
    frequency range) and the breath noise (aspiration) level.

The physics is the engine's (step8_moving_render: the real folds against the moving tube's echoes at key shapes,
the radiated sound and the breath noise through the tube), with the audit's fixes, each an option of this box alone
(the engine's own functions are untouched):
  - the radiated sound from the echoes' own solve (MOLD_AUDIT 2): the same tube's transfer, on the echoes' grid;
  - no settling stage (MOLD_AUDIT 3): each sound starts from rest, the lungs' push rising over 20 ms, with a lead-in
    holding the ũ's first shape before his ũ begins;
  - two levels (MOLD_AUDIT 6, 8): level 3 is the engine's own settings (176.4 kHz, the full grid, 9 key shapes, the
    breath noise at every key shape on 3,000 frequencies); level 2 coarsens them (88.2 kHz, half the grid, 5 key
    shapes, the breath noise at 3 on 1,500). A coarse level only throws out, never decides; its error against
    level 3 is measured (check()).

    python scripts/onemouth/mold_box.py library 64      # build the fold-shape library (once)
    python scripts/onemouth/mold_box.py check           # the box against the engine's own pieces
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT_ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT_)); sys.path.insert(0, str(ROOT_ / "scripts/onemouth"))
import mold_breath as BR  # noqa: E402   the breath's missing physics (docs/MOLD_PILOT2.md B): options, MOLD_BREATH

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth/mold"
LIB = SCR / "fold_library"
ST = "6"                                  # his ũ
SEG = (0.61, 0.73)                        # his ũ in his clip (clip.SEGMENTS)
LEAD = 0.15                               # the lead-in before his ũ (s), the ũ's first shape held
TAIL = 0.02
RISE = 0.02

# the numbers: (name, lo, hi). Ranges: the engine's own (the climb's, Da Boss 12-25 "Widen the ranges"), D7's for
# the fold shape, and the breath calibrations' (step8_irregular_calib1, the climb's unsteadiness grid) widened.
# 12-31, box v2 (the pilot): v1 left D7's ũ mouth outside (w1 3.31, w3 3.78), and his posterior and the round-1
# sounds nearest him crowded the quiet end of the breath and the small end of the size: w1 and w3 up to 4.5, the
# breath down to -55 dB, the size down to e^-1.9. V1's ranges are kept (LO1, HI1): round 1 was drawn in them.
W_HI = {1: 4.5, 3: 4.5}
TUBE = [(f"w{i}", -3.0, W_HI.get(i, 3.0)) for i in range(8)] + [("velum", 0.0, 1.0), ("mv_lips", -4.0, 4.0),
                                                                ("mv_tongue", -3.0, 3.0), ("mv_velum", -2.0, 2.0)]
FOLD = [("ln_T", np.log(0.05), np.log(0.2)), ("ln_hc", np.log(0.02), np.log(0.15)), ("th_inf", 15.0, 70.0),
        ("ln_ratio", np.log(2.0), np.log(30.0))]
SET = [("ln_size", -1.9, 1.38629436), ("ln_push", -1.49786614, 1.72100969), ("gap", 0.0, 0.08),
       ("ln_damp", -5.26604811, 0.1500523), ("mv_push", -1.4, 1.4), ("ln_stiff", -1.5, 1.5),
       ("d_ln_stiff", -0.5, 0.5), ("lg_turb", -3.0, 0.0), ("lg_fc", np.log10(300.0), np.log10(4000.0)),
       ("asp_db", -55.0, 0.0)]
SET = SET + BR.new_numbers()          # none unless MOLD_BREATH asks (the box as before)
# 01-01 (docs/MOLD_PILOT2.md): his pitch within the ũ rises, holds and falls (an arch over a straight glide, +-27
# cents about it), which the box's straight movements cannot make. MOLD_MOVE=pbend adds the engine's own push arch
# (step8_move's push_bend: 4 s (1 - s) on the log push) as a box number. Off: the box as before.
MOVE_OPTS = set(x for x in os.environ.get("MOLD_MOVE", "").split(",") if x)
# MOLD_MOVE=tbend: the same arch on the folds' stiffness instead (their tension: the pitch can arch without the push,
# so without the level and the bands arching with it): the box number d_ln_stiff_arch, on the stiffness's straight
# change (d_ln_stiff) over the ũ.
assert MOVE_OPTS <= {"pbend", "tbend"}, MOVE_OPTS
if "pbend" in MOVE_OPTS:
    SET = SET + [("mv_pbend", -0.7, 0.7)]
if "tbend" in MOVE_OPTS:
    SET = SET + [("d_ln_stiff_arch", -0.2, 0.2)]      # +-0.1 arches his pitch +-36 cents about a straight glide
NAMES = [n for n, _, _ in TUBE + FOLD + SET]
LO = np.array([a for _, a, _ in TUBE + FOLD + SET]); HI = np.array([b for _, _, b in TUBE + FOLD + SET])
LO1, HI1 = LO.copy(), HI.copy()                     # box v1 (round 1's)
for _i, _n in enumerate(NAMES):
    if _n in ("w1", "w3"):
        HI1[_i] = 3.0
    elif _n == "ln_size":
        LO1[_i] = -1.38629436
    elif _n == "asp_db":
        LO1[_i] = -40.0
I_TUBE = slice(0, len(TUBE)); I_FOLD = slice(len(TUBE), len(TUBE) + len(FOLD))
I_SET = slice(len(TUBE) + len(FOLD), len(NAMES))
K_REF = 0.19                              # the folds' stiffness his ũ's frames were tuned to (step8_folds.stiff_start)
# The stiffness is measured from each fold shape's own lowest mode (a ruler, not a limit): at ln_stiff 0 every shape
# and size has the game's folds' (cover08 at size 1, stiffness K_REF) lowest mode frequency, so ln_stiff's range
# spans the same pitches for every shape and size. Without it, D7's shape at K_REF sang at 552 Hz (check, 12-31).
_F1 = {}


def f1_cover08():
    if "c" not in _F1:
        import step8_irregular as IR
        _F1["c"] = float(np.min(IR.load_k64()["freqs"]))
    return _F1["c"]


def stiffness(fq, ln_size, ln_stiff):
    f1 = float(np.min(fold_model(fq)["freqs"]))
    return K_REF * (float(np.exp(ln_size)) * f1_cover08() / f1) ** 2 * float(np.exp(ln_stiff))

LEVELS = {2: dict(fs=88200.0, grid=2, nkey=5, asp_keys=3, asp_n=1500),
          3: dict(fs=176400.0, grid=1, nkey=9, asp_keys=9, asp_n=3000)}


# ---- the fold-shape library ------------------------------------------------------------------------------------------
def _lib_points(n, seed=11):
    from scipy.stats import qmc
    u = qmc.Sobol(4, scramble=True, seed=seed).random(n)
    lo, hi = LO[I_FOLD], HI[I_FOLD]
    return lo + u * (hi - lo)


def _lib_one(q):
    import build_engine as E
    M = E.fold_shape(T=float(np.exp(q[0])), hc=float(np.exp(q[1])), th_inf=float(q[2]), ratio=float(np.exp(q[3])),
                     cache=str(LIB))
    return dict(q=list(map(float, q)), modes=int(M["PhiX"].shape[2]), f1=float(np.sort(M["freqs"])[0]))


def library(n=64, workers=4):
    """n fold shapes, spread evenly (Sobol) over D7's ranges, each built once (13-16 s) and kept."""
    import multiprocessing as mp
    LIB.mkdir(parents=True, exist_ok=True)
    pts = _lib_points(int(n))
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        rows = pool.map(_lib_one, list(pts), chunksize=1)
    (LIB / "index.json").write_text(json.dumps(dict(n=int(n), rows=rows, seconds=time.time() - t0), indent=1))
    print("library", n, "shapes in", round(time.time() - t0), "s", flush=True)


def lib_index():
    return json.loads((LIB / "index.json").read_text())["rows"]


_FM = {}


def fold_model(q):
    """The fold shape q's modes (from the library's cache, built if missing)."""
    import build_engine as E
    key = tuple(np.round(q, 12))
    if key not in _FM:
        if len(_FM) > 8:
            _FM.clear()
        _FM[key] = E.fold_shape(T=float(np.exp(q[0])), hc=float(np.exp(q[1])), th_inf=float(q[2]),
                                ratio=float(np.exp(q[3])), cache=str(LIB))
    return _FM[key]


# ---- his ũ's sound object (the anatomy held) -------------------------------------------------------------------------
_CL = {}


def climber():
    if "cl" not in _CL:
        import step8_rungs as R
        d = json.loads((OUT / "build_b7_d7_g4_ee16.json").read_text())
        _CL["cl"] = R.Climber("his", [ST])
        _CL["anat"] = np.asarray(d["need"][ST]["anat"], float)
        _CL["x9_d7"] = np.asarray(d["need"][ST]["x9"], float)
    return _CL["cl"], _CL["anat"]


def moving_tube(tvec, nkey):
    """The ũ's tube along its movement: tvec = 8 widths, velum, lips, tongue, velum moves (the push's move is a
    setting; it changes no tube)."""
    import step8_moving_render as MR
    cl, anat = climber()
    snd = cl.sound(anat, ST)
    t = np.asarray(tvec, float)
    x13 = np.r_[t[:9], 0.0, t[9:12]]          # MOVES4 = push, lips, tongue, velum
    return MR.MovingTube(snd, x13, nkey=nkey)


def frames_t():
    cl, _ = climber()
    return np.array([fr["t"] for fr in cl.model.data[ST]["frames"]])


# ---- the tube's echoes, radiated sound and breath transfer at the key shapes ------------------------------------------
def box_kernels(tract, n, fs, cut):
    """hybrid.kernels (step7_fast_full.kernels_at's cut), the same arithmetic for ru, rd, tl, Ze, Zs, and the tube's
    own transfer H_tube on the grid unwindowed (hybrid.kernels windows it; the radiated sound needs it as it is)."""
    from prince_voice.onemouth import hybrid as H, calc as K
    fall = np.fft.rfftfreq(n, 1.0 / fs)
    win = H._window(fall, cut[0], cut[1])
    use = win > 0
    f = fall[use]
    r = H.voiced_on(tract, f)

    def full(x):
        y = np.zeros(len(fall), complex); y[use] = x * win[use]; return y
    Ze = H.RHO * H.C / float(max(np.asarray(tract.tube.A)[0], 1e-4))
    Ru = (r["Z_above"] - Ze) / (r["Z_above"] + Ze)
    out = dict(f=f, H_tube=np.asarray(r["H_tube"]), Ze=Ze, ru=H._causal(full(Ru), n))
    sub = tract.sub
    Zs = H.RHO * H.C / float(max(np.asarray(sub.A)[0], 1e-4))
    Rd = (r["Z_below"] - Zs) / (r["Z_below"] + Zs)
    b = K.Builder(2 * np.pi * np.maximum(f, 1e-3), "exact", tract.losses)
    M00, M01, M10, M11 = b.chain(sub)
    Zl = b.end_impedance(sub)
    Ul_over_Pl = -(M00 + Zs * M10) / (M01 + Zs * M11)
    Pl = 1.0 / (1.0 - Zl * Ul_over_Pl)
    Tl = M00 * Pl + M01 * Ul_over_Pl * Pl
    out.update(Zs=Zs, rd=H._causal(full(Rd), n), tl=H._causal(full(Tl), n))
    return out


def asp_transfer(model, th, shape, fg):
    """step8_irregular.aspiration's transfer (the breath noise's source 1.5 cm x size above the folds), on fg."""
    from prince_voice.onemouth import identify as I, calc as K
    s = float(np.exp(th.shared["scale"]))
    fr, fn = model.T[shape]
    T = I.build_tract(model.SC, fr, fn, fg, th, shape, model.grain, model.form, sub="tree")
    T.tube.kids.append((1.5 * s, K.Source(name="asp")))
    return T.build().noise("asp")["H"]


class Tube:
    """One tube along its movement, at a level: the echoes (for the folds), the radiated sound's transfer and the
    breath noise's, at the level's key shapes."""

    def __init__(self, tvec, level=3):
        import step8_folds as S
        from prince_voice.onemouth import identify as I
        L = LEVELS[int(level)]
        self.level, self.L = int(level), L
        self.mt = moving_tube(tvec, L["nkey"])
        snd = self.mt.snd
        fs = L["fs"]
        n = int(2 ** round(np.log2(fs * (1 << 15) / 176400.0))) // int(L["grid"])
        fr_, fn_ = snd.model.T[snd.shape]
        ks = []
        for s in self.mt.s_keys:
            T = I.build_tract(snd.model.SC, fr_, fn_, np.array([100.0]), self.mt.th(s), snd.shape, I.engine_grain(),
                              "exact", sub="tree")
            ks.append(box_kernels(T, n, fs, S.CUT))
        Lr = max(len(k["ru"]) for k in ks)
        self.RU = np.zeros((len(ks), Lr))
        for i, k in enumerate(ks):
            self.RU[i, :len(k["ru"])] = k["ru"]
        self.ZE = np.array([float(k["Ze"]) for k in ks])
        self.k0 = ks[0]
        self.fk = ks[0]["f"]
        self.HT = np.vstack([k["H_tube"] for k in ks])
        tilt = snd.th.shared.get("mic_tilt", 0.0)
        self.HT = self.HT * 10 ** (I.mic_db(self.fk, tilt) / 20)[None, :]
        self.fg = np.linspace(20.0, 24000.0, int(L["asp_n"]))
        self.s_asp = np.linspace(0.0, 1.0, int(L["asp_keys"]))
        if "open" in BR.OPTS:     # the same transfer, and the noise's wave at the glottis (mold_breath.asp_parts)
            parts = [BR.asp_parts(snd.model, self.mt.th(s), snd.shape, self.fg) for s in self.s_asp]
            self.HA = np.vstack([q[0] for q in parts])
            kbs = [BR.incoming_kernel(self.fg, q[1], q[2], q[3], n, fs) for q in parts]
            self.KB = np.zeros((len(kbs), max(len(k) for k in kbs)))
            for i, k in enumerate(kbs):
                self.KB[i, :len(k)] = k
        else:
            self.HA = np.vstack([asp_transfer(snd.model, self.mt.th(s), snd.shape, self.fg) for s in self.s_asp])
        self.HA = self.HA * 10 ** (I.mic_db(self.fg, tilt) / 20)[None, :]
        self.scale = float(np.exp(snd.th.shared["scale"]))

    def kern(self):
        return self.RU, self.ZE, self.k0


def _through(x, fs, f, H, lo=20.0, hi=24000.0, sr_out=48000):
    """x through the transfer H (on f; zero outside lo-hi as step8_irregular.radiate), at sr_out."""
    from scipy import signal
    n = len(x)
    F = np.fft.rfftfreq(n, 1 / fs)
    m = (F >= lo) & (F <= hi)
    Hf = np.zeros(len(F), complex)
    Hf[m] = np.interp(F[m], f, H.real) + 1j * np.interp(F[m], f, H.imag)
    p = np.fft.irfft(np.fft.rfft(x) * Hf, n)
    g = np.gcd(int(fs), int(sr_out))
    return signal.resample_poly(p, int(sr_out) // g, int(fs) // g)


def _blend(sigs, s_out):
    import step8_moving_render as MR
    n = min(len(g) for g in sigs)
    return MR.blend_out([g[:n] for g in sigs], s_out[:n], len(sigs))


def render(tube, theta, seed=1, sr_out=48000, parts=False):
    """One box sound: theta (all the numbers; its tube part must be tube's) -> his ũ's sound at sr_out, from his
    clip's time SEG[0] - LEAD to SEG[1] + TAIL (the folds from rest, the push rising over RISE). Returns the sound,
    the time of its first sample, and the folds' flow's swing after the lead-in (0: silent)."""
    import step8_folds as S
    import step8_moving_render as MR
    th = np.asarray(theta, float)
    fq = th[I_FOLD]
    v = dict(zip([n for n, _, _ in SET], th[I_SET]))
    fs = tube.L["fs"]
    M = S.scale_folds(fold_model(fq), float(np.exp(v["ln_size"])))
    t_a = SEG[0] - LEAD
    n = int((SEG[1] + TAIL - t_a) * fs)
    t = t_a + np.arange(n) / fs
    tf = frames_t()
    s_t = MR.progress(t, tf)
    env = np.clip((t - t_a) / RISE, 0.0, 1.0)
    sfac = np.exp(v["d_ln_stiff"] * s_t)
    if "d_ln_stiff_arch" in v:
        sfac = sfac * np.exp(v["d_ln_stiff_arch"] * 4.0 * s_t * (1.0 - s_t))
    tube.mt.dp = float(v["mv_push"])
    tube.mt.bp = float(v.get("mv_pbend", 0.0))
    turbf = float(10 ** v["lg_turb"])
    if BR.OPTS:
        P = BR.params(v, fs, tube.scale, n, int(seed) + 7, M)
    if "open" in BR.OPTS:
        U, A, pn = BR.run_open(M, S.PS0 * float(np.exp(v["ln_push"])), tube, stiffness(fq, v["ln_size"], v["ln_stiff"]),
                               n, fs, float(np.exp(v["ln_damp"])), float(v["gap"]), s_t, P,
                               turb=(turbf, float(10 ** v["lg_fc"]), int(seed)), env=env, sfac=sfac)
    else:
        U, _, A = MR.run_moving(M, S.PS0 * float(np.exp(v["ln_push"])), tube.mt, stiffness(fq, v["ln_size"], v["ln_stiff"]),
                                n, fs, float(np.exp(v["ln_damp"])), float(v["gap"]), s_t, state=None,
                                turb=(turbf, float(10 ** v["lg_fc"]), int(seed)), env=env, sfac=sfac, kern=tube.kern())
    i0 = int(LEAD * fs)
    swing = float(np.std(U[i0:])) if np.all(np.isfinite(U)) else float("nan")
    # broken: the folds' motion grew without bound (12-31: with the folds pressed shut, an instability of the
    # engine's closed folds at both step rates, ~1 mouth in 6 of the prior; none of his voiced regime) -> left out
    if not (np.all(np.isfinite(U)) and np.all(np.isfinite(A)) and swing < 1e4 and np.max(np.abs(U)) < 1e5):
        return None, t_a, swing
    Uc = U - U.mean()
    sigs = [_through(Uc, fs, tube.fk, h, sr_out=sr_out) for h in tube.HT]
    t_out = t_a + np.arange(len(sigs[0])) / sr_out
    p = _blend(sigs, MR.progress(t_out, tf))
    if not BR.OPTS:
        src = _asp_source(U, A, fs, tube.scale, float(v["asp_db"]), int(seed) + 7)
    elif "open" in BR.OPTS:
        src = pn
    else:
        src = BR.source(U, A, P)
    pa = _blend([_through(src, fs, tube.fg, h, sr_out=sr_out) for h in tube.HA], MR.progress(t_out, tf))
    m = min(len(p), len(pa))
    if parts:
        return dict(voice=p[:m], breath=pa[:m], U=U, A=A, t_a=t_a, swing=swing)
    return p[:m] + pa[:m], t_a, swing


def _asp_source(U, A, fs, s, asp_db, seed):
    """step8_irregular.aspiration's source (the same lines)."""
    from scipy import signal
    n = len(U)
    fc = min(10000.0 / s, 0.45 * fs)
    sos = signal.butter(2, fc, fs=fs, output="sos")
    e = signal.sosfilt(sos, np.random.default_rng(seed).standard_normal(n + 4000))[4000:]
    e /= e.std()
    with np.errstate(divide="ignore", invalid="ignore"):
        v = np.where(A > 1e-9, U / A, 0.0)
    return 1e-6 * 10 ** (asp_db / 20) * np.abs(v) * v * v * np.sqrt(np.maximum(A, 0.0)) * e


def d7_theta():
    """D7's best for his ũ (its shape, folds and fold shape; no movement; the breath at the climb's best), in the
    box's numbers: a mouth inside the box to check it with."""
    d = json.loads((OUT / "build_b7_d7_g4_ee16.json").read_text())
    b = d["best"]; F = b["per"][ST]["F"]
    sh = b["shape"]
    x9 = np.asarray(d["need"][ST]["x9"], float)
    th = np.r_[x9, 0.0, 0.0, 0.0, np.log(sh["T"]), np.log(sh["hc"]), sh["th_inf"], np.log(sh["ratio"]),
               float(np.log(b["fold_size"])), F[1], F[2], F[3], 0.0, 0.0, 0.0, np.log10(0.01), np.log10(2000.0),
               -18.0]
    return th


def check():
    """The box's new parts against the engine's own: (1) the radiated sound from the echoes' solve vs
    step8_irregular.radiate on the same flow, and the breath noise vs step8_irregular.aspiration; (2) the echoes
    identical to step8_folds.kernels'; (3) timings at both levels; (4) level 2 against level 3 on the same mouth."""
    import step8_folds as S
    import step8_irregular as IR
    th = d7_theta()
    res = {}
    t0 = time.time(); tb3 = Tube(th[I_TUBE], 3); res["tube_s_level3"] = time.time() - t0
    t0 = time.time(); tb2 = Tube(th[I_TUBE], 2); res["tube_s_level2"] = time.time() - t0
    # (2) the echoes at key 0 vs the engine's
    k_eng = S.kernels(tb3.mt.snd.model, tb3.mt.th(0.0), tb3.mt.snd.shape, LEVELS[3]["fs"])
    res["echoes_identical"] = {q: bool(np.array_equal(np.asarray(k_eng[q]), np.asarray(tb3.k0[q])))
                               for q in ("ru", "rd", "tl")}
    # (1) radiation and breath at key 0, on a run's own flow
    render(tb3, th, seed=2)                  # the first: builds the fold shape if missing, compiles
    t0 = time.time(); r3 = render(tb3, th, seed=3, parts=True); res["setting_s_level3"] = time.time() - t0
    t0 = time.time(); r2 = render(tb2, th, seed=3, parts=True); res["setting_s_level2"] = time.time() - t0
    fs = LEVELS[3]["fs"]
    U, A = r3["U"], r3["A"]
    snd = tb3.mt.snd
    p_old = IR.radiate(U, fs, snd.model, tb3.mt.th(0.0), snd.shape)
    p_new = _through(U - U.mean(), fs, tb3.fk, tb3.HT[0])
    m = min(len(p_old), len(p_new)); a, b = p_old[:m], p_new[:m]
    res["radiated_vs_engine"] = dict(rel_rms=float(np.sqrt(np.mean((a - b) ** 2) / np.mean(a ** 2))),
                                     db_by_band=_band_db(a, b))
    pa_old = IR.aspiration(U, A, fs, snd.model, tb3.mt.th(0.0), snd.shape, -18.0, 10)
    pa_new = _through(_asp_source(U, A, fs, tb3.scale, -18.0, 10), fs, tb3.fg, tb3.HA[0])
    m = min(len(pa_old), len(pa_new))
    res["breath_vs_engine"] = dict(rel_rms=float(np.sqrt(np.mean((pa_old[:m] - pa_new[:m]) ** 2)
                                                         / np.mean(pa_old[:m] ** 2))))
    # (4) level 2 vs level 3: the ũ's span, band levels and the harmonics
    i0 = int(LEAD * 48000); i1 = i0 + int((SEG[1] - SEG[0]) * 48000)
    v3 = (r3["voice"] + r3["breath"])[i0:i1]; v2 = (r2["voice"] + r2["breath"])[i0:i1]
    res["level2_vs_level3"] = dict(db_by_band=_band_db(v3, v2), swing=[r3["swing"], r2["swing"]],
                                   f0=[_f0(v3), _f0(v2)], f0_flow=[_f0_flow(r3["U"], 176400.0), _f0_flow(r2["U"], 88200.0)])
    res["silent"] = [r3["swing"] < 1e-6, r2["swing"] < 1e-6]
    import soundfile as sf
    SCR.mkdir(parents=True, exist_ok=True)
    sf.write(SCR / "check_level3.wav", (r3["voice"] + r3["breath"]) / np.max(np.abs(r3["voice"])) * 0.5, 48000)
    _merge("mold_box_check.json", res)
    print(json.dumps(res, indent=1), flush=True)


def _band_db(a, b, bands=((0, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000))):
    from scipy import signal
    f, Pa = signal.welch(a, 48000, nperseg=2048); _, Pb = signal.welch(b, 48000, nperseg=2048)
    return {f"{lo}-{hi}": float(10 * np.log10(np.sum(Pb[(f >= lo) & (f < hi)]) / np.sum(Pa[(f >= lo) & (f < hi)])))
            for lo, hi in bands}


def _f0(x, sr=48000, lo=120.0, hi=900.0):
    x = x - x.mean()
    c = np.correlate(x, x, "full")[len(x) - 1:]
    a, b = int(sr / hi), int(sr / lo)
    return float(sr / (a + np.argmax(c[a:b])))


def _f0_flow(U, fs):
    """The folds' pitch from the flow after the lead-in: upward mean crossings of the low-passed flow."""
    from scipy import signal
    u = U[int(LEAD * fs):]
    u = signal.sosfiltfilt(signal.butter(2, 600.0, fs=fs, output="sos"), u - u.mean())
    z = np.where((u[:-1] < 0) & (u[1:] >= 0))[0]
    return float(fs / np.median(np.diff(z))) if len(z) > 3 else 0.0


def _merge(name, res):
    p = OUT / name
    d = json.loads(p.read_text()) if p.exists() else {}
    d.update(res)
    p.write_text(json.dumps(d, indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
