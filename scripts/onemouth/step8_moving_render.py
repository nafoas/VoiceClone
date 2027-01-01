"""A moving ũ rendered continuously (Da Boss 12-24, "Build the movement" / "Replay with all four").

The game judges a moving ũ frame by frame: each 3-cycle frame's folds against that frame's own tube, at that frame's
push (step8_move.MovingSound). To hear it, and to fit and read its unsteadiness as his clip was read, the ũ is made
in one piece: the folds keep vibrating while the tube changes under them and the lungs' pressure follows the push.
  - the tube: its reflection kernels (the full pass's, Sondhi & Schroeter) at NKEY shapes evenly along the movement,
    blended sample by sample as the mouth moves (at each sample the tube is between its two nearest key shapes);
  - the sound leaving the mouth (and the breath noise's): each key shape's own sound, blended the same way;
  - the push: the lungs' pressure x exp(s(t) dp), s(t) the movement's progress (0 at his ũ's first frame, 1 at its
    last, held before and after), the same path as the game's frames;
  - the pitch: the folds' stiffness following each frame's tuned stiffness, as step8_irregular.render.
Checked against the game's frame-by-frame levels before anything uses it (check()).

    python scripts/onemouth/step8_moving_render.py check
"""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402
from numba import njit  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth.folds import solve_glottis, strip_pressures  # noqa: E402
from prince_voice.onemouth.hybrid import _conv_at  # noqa: E402
OUT = ROOT / "analysis/onemouth"
RHO = 1.14e-3
NKEY = int(os.environ.get("MOVE_NKEY", 9))


@njit(cache=True)
def _run_tv(nsamp, dt, w2, zeta, PhiX, PhiZ, Fgrid, ftop, gx, gz, w, kc, inc_lung, RU, rd, ZE, Zs, flow, q, qd,
            out_U, turbf, noise, out_A, sfac, ka, wa):
    """step8_irregular._run_t with a tube that moves: RU (NKEY, L) the supraglottal reflection kernels at the key
    shapes and ZE their impedances at the glottis; at sample n the tube is (1 - wa[n]) key ka[n] + wa[n] key ka[n]+1."""
    nm = w2.shape[0]
    ns, K_, _ = PhiX.shape
    k_l = flow[0]; k_ex = flow[1]; t_visc = flow[2]; ks = flow[3]
    r0d = rd[0]
    Zsp = Zs * (1.0 + r0d) / (1.0 - r0d)
    fu = np.zeros(nsamp); bd = np.zeros(nsamp)
    G = np.zeros((ns, K_)); Zz = np.zeros((ns, K_)); W = np.full(ns, w)
    laws = np.zeros((ns, 7)); Us = np.zeros(ns); pr = np.zeros((ns, K_)); prow = np.zeros(K_)
    om = np.sqrt(w2)
    for n in range(nsamp):
        a = ka[n]; b = wa[n]
        if b < 1e-12:
            hu = _conv_at(RU[a], fu, n)
            r0u = RU[a, 0]; Ze = ZE[a]
        else:
            hu = (1.0 - b) * _conv_at(RU[a], fu, n) + b * _conv_at(RU[a + 1], fu, n)
            r0u = (1.0 - b) * RU[a, 0] + b * RU[a + 1, 0]; Ze = (1.0 - b) * ZE[a] + b * ZE[a + 1]
        Zep = Ze * (1.0 + r0u) / (1.0 - r0u)
        hd = _conv_at(rd, bd, n) + inc_lung[n]
        hup = hu / (1.0 - r0u); hdp = hd / (1.0 - r0d)
        for j in range(ns):
            for k in range(K_):
                ux = 0.0; uz = 0.0
                for i in range(nm):
                    ux += PhiX[j, k, i] * q[i]; uz += PhiZ[j, k, i] * q[i]
                G[j, k] = 2.0 * (gx[k] + ux)
                Zz[j, k] = gz[k] + uz
            for k in range(1, K_):
                if Zz[j, k] < Zz[j, k - 1]:
                    Zz[j, k] = Zz[j, k - 1]
        D = 2.0 * (hdp - hup)
        Ut, dp = solve_glottis(G, Zz, W, D, Zsp + Zep, k_l, k_ex, t_visc, ks, laws, Us)
        psub = 2.0 * hdp - Zsp * Ut
        psup = 2.0 * hup + Zep * Ut
        bu = (r0u * Ze * Ut + hu) / (1.0 - r0u)
        fu[n] = bu + Ze * Ut
        fdn = (-r0d * Zs * Ut + hd) / (1.0 - r0d)
        bd[n] = fdn - Zs * Ut
        out_U[n] = Ut
        At = 0.0
        for j in range(ns):
            At += laws[j, 5]
        out_A[n] = At
        for j in range(ns):
            strip_pressures(G[j], Zz[j], W[j], Us[j], psub, psup, k_l, k_ex, t_visc, laws[j], prow)
            pt = 0.0
            if turbf > 0.0 and laws[j, 5] > 0.0:
                pt = turbf * 0.5 * RHO * (Us[j] / laws[j, 5]) ** 2 * noise[n, j]
            for k in range(K_):
                pk = prow[k] + (pt if k >= int(laws[j, 2]) - 1 and k <= int(laws[j, 3]) else 0.0)
                if G[j, k] < 0.0:
                    pk += kc * (-0.5 * G[j, k])
                pr[j, k] = pk
        sf = sfac[n]; sq = np.sqrt(sf)
        for i in range(nm):
            fi = ftop[i] * psup
            for j in range(ns):
                for k in range(K_):
                    fi += Fgrid[i, j, k] * pr[j, k]
            acc = fi - 2.0 * zeta * om[i] * sq * qd[i] - w2[i] * sf * q[i]
            qd[i] += dt * acc
            q[i] += dt * qd[i]
    return 0


def progress(t, tf):
    """The movement's progress at his clip's times t: 0 at the ũ's first frame, 1 at its last, held outside."""
    return np.clip((np.asarray(t, float) - tf[0]) / (tf[-1] - tf[0]), 0.0, 1.0)


def key_weights(s, nkey=NKEY):
    u = np.asarray(s, float) * (nkey - 1)
    ka = np.minimum(np.floor(u).astype(np.int64), nkey - 2)
    return ka, np.clip(u - ka, 0.0, 1.0)


class MovingTube:
    """The candidate's tube along its movement: the shape at progress s (step8_move.MovingSound's straight line)."""

    def __init__(self, snd, x, nkey=NKEY):
        self.snd, self.x, self.nkey = snd, np.asarray(x, float), nkey
        self.dc, self.dv, self.dp = snd.delta(self.x)
        self.s_keys = np.linspace(0.0, 1.0, nkey)

    def shape(self, s):
        if getattr(self.snd, "curved", None) is not None and self.snd.curved():      # B4: the curved path
            return self.snd.path(self.x, s)[0]
        return np.r_[self.x[:8] + s * self.dc, max(float(self.x[8]) + s * self.dv, 0.0)]

    def log_push(self, s_t):
        """The log push's change along the movement at progress s_t (an array): the straight line, or with B4's
        push bend its arch too."""
        s_t = np.asarray(s_t, float)
        if getattr(self.snd, "curved", None) is not None and self.snd.curved():
            import step8_move as MV
            return s_t * self.dp + MV.arch(s_t) * self.snd.bends(self.x)[2]
        bp = float(getattr(self, "bp", 0.0))       # 01-01 the mold's push arch (mold_box, MOLD_MOVE=pbend); 0: as before
        if bp != 0.0:
            import step8_move as MV
            return s_t * self.dp + MV.arch(s_t) * bp
        return s_t * self.dp

    def th(self, s):
        import step8_folds as S
        return S.Sound.with_x(self.snd, self.shape(s))

    def kernels(self, fs):
        import step8_folds as S
        ks = [S.kernels(self.snd.model, self.th(s), self.snd.shape, fs) for s in self.s_keys]
        L = max(len(k["ru"]) for k in ks)
        RU = np.zeros((self.nkey, L))
        for i, k in enumerate(ks):
            RU[i, :len(k["ru"])] = k["ru"]
        ZE = np.array([float(k["Ze"]) for k in ks])
        return RU, ZE, ks[0]


def run_moving(M, ps, tube, stiff, n, fs, zeta, dx0, s_t, state=None, turb=None, env=None, sfac=None, kern=None):
    """The folds against the moving tube for n samples; s_t: the movement's progress at each sample. ps: the lungs'
    pressure at progress 0 (the push's movement and env multiply it). Returns the flow, the folds' final state and the
    open area."""
    import step8_irregular as I
    from prince_voice.onemouth import folds as F
    RU, ZE, k0 = kern if kern is not None else tube.kernels(fs)
    fl = dict(F.FLOW)
    fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"]) ** 2
    nm = len(w2); ns = M["PhiX"].shape[0]
    q = np.zeros(nm) if state is None else state[0].copy()
    qd = np.zeros(nm) if state is None else state[1].copy()
    p_t = ps * np.exp(tube.log_push(s_t)) * (1.0 if env is None else np.asarray(env[:n], float))
    if state is None:
        inc = np.convolve(p_t, k0["tl"])[:n]
    else:                                   # warm: the lungs' wave already steady at the first pressure
        inc = float(np.sum(k0["tl"])) * p_t[0] + np.convolve(p_t - p_t[0], k0["tl"])[:n]
    if turb is None or turb[0] == 0:
        tf_, noise = 0.0, np.zeros((n, ns))
    else:
        tf_, noise = float(turb[0]), I.make_noise(n, ns, fs, turb[1], turb[2])
    ka, wa = key_weights(s_t, tube.nkey)
    U = np.zeros(n); A = np.zeros(n)
    _run_tv(n, 1.0 / fs, w2, zeta, np.ascontiguousarray(M["PhiX"]), np.ascontiguousarray(M["PhiZ"]),
            np.ascontiguousarray(M["Fgrid"]), np.ascontiguousarray(M["ftop"]), M["gx"] + dx0, M["gz"], M["w"],
            M["g"]["kc"], np.ascontiguousarray(inc), np.ascontiguousarray(RU), k0["rd"], ZE, k0["Zs"], fa, q, qd, U,
            tf_, noise, A, np.ones(n) if sfac is None else np.ascontiguousarray(sfac[:n], float),
            np.ascontiguousarray(ka), np.ascontiguousarray(wa))
    return U, (q, qd), A


def blend_out(sigs, s_out, nkey=NKEY):
    """Each key shape's sound, blended by the movement's progress at the output's samples."""
    ka, wa = key_weights(s_out, nkey)
    S_ = np.vstack(sigs)
    i = np.arange(len(s_out))
    return (1 - wa) * S_[ka, i] + wa * S_[ka + 1, i]


def radiate_moving(U, fs, tube, s_out, sr_out=48000):
    import step8_irregular as I
    sigs = [I.radiate(U, fs, tube.snd.model, tube.th(s), tube.snd.shape, sr_out=sr_out) for s in tube.s_keys]
    n = min(len(g) for g in sigs)
    return blend_out([g[:n] for g in sigs], s_out[:n], tube.nkey)


def aspiration_moving(U, A, fs, tube, asp_db, seed, s_out, sr_out=48000):
    import step8_irregular as I
    sigs = [I.aspiration(U, A, fs, tube.snd.model, tube.th(s), tube.snd.shape, asp_db, seed, sr_out=sr_out)
            for s in tube.s_keys]
    n = min(len(g) for g in sigs)
    return blend_out([g[:n] for g in sigs], s_out[:n], tube.nkey)


def render_moving(sv, t_a, t_b, fs=176400.0, turb=None, asp_db=None, seed=1, sr_out=48000, hold=None):
    """The moving candidate's ũ from t_a to t_b (his clip's time), from frame 0's settled folds; as
    step8_irregular.render with the tube and push moving."""
    import step8_folds as S
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    pre = 0.05
    n = int((t_b - t_a + pre) * fs)
    t = t_a - pre + np.arange(n) / fs
    tf = np.array([f["t"] for f in sv.frames])
    sfac = np.exp(np.interp(t, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    s_t = progress(t, tf)
    if hold is not None:                    # a test: the tube and push held at frame `hold`'s, its pitch held too
        s_t = np.full(n, sv.snd.s[hold]); sfac = np.full(n, sv.stiffs[hold] / sv.stiffs[0])
    kern = sv.kern(fs)
    U, _, A = run_moving(M, S.PS0 * push, sv.tube, sv.stiffs[0], n, fs, zeta, dx0, s_t, state=sv.states0, turb=turb,
                         sfac=sfac, kern=kern)
    t_out = t_a - pre + np.arange(int(round(n * sr_out / fs))) / sr_out
    s_out = progress(t_out, tf) if hold is None else np.full(len(t_out), sv.snd.s[hold])
    p = radiate_moving(U, fs, sv.tube, s_out, sr_out)
    if asp_db is not None:
        pa = aspiration_moving(U, A, fs, sv.tube, asp_db, seed + 7, s_out, sr_out)
        m = min(len(p), len(pa)); p = p[:m] + pa[:m]
    j0 = int(round(pre * sr_out))
    return p[j0:], t_a


def render_breath_moving(sv, dur_hold=0.35, turb=None, asp_db=None, seed=1, fs=176400.0, sr_out=48000, rise=0.02,
                         fall=0.04):
    """The moving candidate's ũ as one breath from rest (as step8_irregular.render_breath), the mouth and push moving
    across his ũ's frames' span and held before and after."""
    import step8_folds as S
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    tf = np.array([f["t"] for f in sv.frames])
    t_a, t_b = tf[0] - dur_hold, tf[-1] + dur_hold
    tail = 0.06
    n = int((t_b - t_a + tail) * fs)
    tt = np.arange(n) / fs
    sfac = np.exp(np.interp(t_a + tt, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    T = t_b - t_a
    kick = getattr(sv, "kick", 1.0)
    env = np.clip(tt / rise, 0, 1) * np.clip((T - tt) / fall, 0, 1) * (1 + (kick - 1) * np.exp(-tt / 0.04))
    s_t = progress(t_a + tt, tf)
    U, _, A = run_moving(M, S.PS0 * push, sv.tube, sv.stiffs[0], n, fs, zeta, dx0, s_t, state=None, turb=turb,
                         env=env, sfac=sfac, kern=sv.kern(fs))
    t_out = t_a + np.arange(int(round(n * sr_out / fs))) / sr_out
    s_out = progress(t_out, tf)
    p = radiate_moving(U, fs, sv.tube, s_out, sr_out)
    if asp_db is not None:
        pa = aspiration_moving(U, A, fs, sv.tube, asp_db, seed + 7, s_out, sr_out)
        m = min(len(p), len(pa)); p = p[:m] + pa[:m]
    return p, U


class MovingSurvivor:
    """A survivor of round 1 replayed with movement (its anatomy, folds, ũ shape and movements), ready to render its
    ũ along his pitch; the same interface as step8_irregular.Survivor."""

    def __init__(self, mode, anat, F, x, moves, start=None, st="6", model=None):
        """st: the stretch of his clip (the climb's rungs, 12-26; the ũ by default); model: (model, theta) in place
        of step8_game._model(mode) (round 2's fake, whose iː's are step8_rungs.model_for's)."""
        import step8_folds as S
        import step8_game as G
        import step8_move as MV
        from step7_game_lf import SH
        from prince_voice.onemouth import clip as C
        self.model, th = G._model(mode) if model is None else model
        self.st = st
        self.seg = tuple(C.SEGMENTS[int(st)][1:])
        self.th = th.copy()
        for k, v in zip(SH, anat):
            self.th.shared[k] = float(v)
        self.F, self.x = np.asarray(F, float), np.asarray(x, float)
        self.snd = MV.MovingSound(self.model, self.th, st, S.widened(self.model, st), S.stiff_start(self.model, st),
                                  moves=tuple(moves))
        snd = self.snd
        r = snd.flow(self.x, self.F, S.FS_JUDGE, start=start)
        self.kick = 1.0
        if r is None:
            for kick in (1.3, 1.6, 2.0):
                Fk = self.F.copy(); Fk[1] += np.log(kick)
                rk = snd.flow(self.x, Fk, S.FS_JUDGE)
                if rk is not None:
                    r = snd.flow(self.x, self.F, S.FS_JUDGE, start=rk[1]); self.kick = kick
                    if r is not None:
                        break
        r = snd.flow(self.x, self.F, S.FS_JUDGE, start=r[1])
        self.frames = self.model.data[st]["frames"]
        self.states0 = r[1][0][0]
        self.stiffs = np.array([st[1] for st in r[1]])
        self.L = r[0]
        res, _ = snd.resid(self.L, self.x)
        self.chi2 = float(res @ res)
        self.tube = MovingTube(snd, self.x)
        self._kern = {}

    def kern(self, fs):
        if fs not in self._kern:
            self._kern[fs] = self.tube.kernels(fs)
        return self._kern[fs]

    def render(self, turb, asp_db, seed, t_a=None, t_b=None):
        import step8_irregular as I
        t_a = self.seg[0] - 0.05 if t_a is None else t_a        # self.seg: I.U_SEG for the ũ
        t_b = self.seg[1] + 0.05 if t_b is None else t_b
        return render_moving(self, t_a, t_b, turb=turb, asp_db=asp_db, seed=seed)

    def stats(self, turb, asp_db, seeds, chain=True):
        import step8_irregular as I
        out = []
        for sd in seeds:
            tb = None if turb is None or turb[0] == 0 else (turb[0], turb[1], sd)
            p, t0 = self.render(tb, asp_db, sd)
            out.append(I.stats_vec(I.read_segment(p, t0, 48000, sd + 300, chain, a=self.seg[0], b=self.seg[1],
                                                  tag=f"{id(self)}")))
        return np.array(out)


def render_levels(sv, seed=1):
    """A steady render read like his clip without the room and codec: each of the ũ's 7 frames' levels at his
    harmonic numbers (the render's nearest frame), and how far the nearest frame was (ms)."""
    import step8_irregular as I
    import step8_recheck as RC
    p, t0 = sv.render(None, None, seed)
    fr = RC.frames_of(p, t0, 48000, seed + 300, *I.U_SEG)
    tf = np.array([f["t"] for f in fr])
    L, dt = [], []
    for m in sv.frames:
        g = fr[int(np.argmin(np.abs(tf - m["t"])))]
        k = np.asarray(m["k"])
        amp = np.where(k <= len(g["amp"]), g["amp"][np.minimum(k, len(g["amp"])) - 1], np.nan)
        L.append(20 * np.log10(np.maximum(amp, 1e-30))); dt.append(float(1000 * np.min(np.abs(tf - m["t"]))))
    return np.concatenate(L), dt


def _tag():
    """The checks on the fakes remade with each frame's loudness kept (12-24) carry "_loud", as step8_move_test's."""
    import step8_folds as S
    return "_loud" if S.LOUD else ""


def compare(Lr, model_db, sig, nk):
    """The render's levels against the game's: (1) as they stand, one overall level fitted; (2) each frame re its own
    first harmonic, as the game's flow is (step8_folds.frame_flow); both in the widened bars."""
    offs = np.cumsum([0] + list(nk))
    out = {}
    for name in ("one_level", "re_first_harmonic"):
        d = np.asarray(Lr, float) - model_db
        if name == "re_first_harmonic":
            d = d.copy()
            for j in range(len(nk)):
                d[offs[j]:offs[j + 1]] -= d[offs[j]]
        ok = np.isfinite(d)
        w = 1 / sig[ok] ** 2; g = float(np.sum(w * d[ok]) / np.sum(w))
        r = (d[ok] - g) / sig[ok]
        out[name] = dict(chi2=float(r @ r), values=int(ok.sum()),
                         rms_db_by_frame=[float(np.sqrt(np.nanmean((d[offs[j]:offs[j + 1]] - g) ** 2)))
                                          for j in range(len(nk))])
    return out


def check():
    """The moving render against the game's frame-by-frame levels (each frame its own exact tube and push), for the
    fake with a his-size movement (movefake2's truth: the soft palate closing 0.1, lips +0.6, push +0.2) and with no
    movement (the still fake through the same code, against the still renderer too)."""
    import step8_game as G
    import step8_move_test as T
    import step8_irregular as I
    z = np.load(G.FAKE); m2 = np.load(T.MF2)
    out = {}
    cases = [("moving", ("push", "lips", "velum"), m2["x"]),
             ("still", ("push", "lips", "velum"), np.r_[z["x_true"], 0.0, 0.0, 0.0])]
    for name, moves, x in cases:
        sv = MovingSurvivor("fake", z["anat"], z["F_true"], x, moves)
        Lr, dt = render_levels(sv)
        model_db = sv.L + sv.snd.tube_db(sv.x) + sv.snd.mic
        out[name] = dict(compare(Lr, model_db, sv.snd.sig_w, sv.snd.nk), frame_match_ms=max(dt), game_chi2=sv.chi2)
        print(name, json.dumps(out[name]), flush=True)
        if name == "moving":                # the same movement rendered with each frame's shape held (the blending alone)
            pass
    # the still case through the still renderer, for comparison
    sv0 = I.Survivor("fake", z["anat"], z["F_true"], z["x_true"])
    import step8_recheck as RC
    p, t0 = sv0.render(None, None, 1)
    fr = RC.frames_of(p, t0, 48000, 301, *I.U_SEG)
    tf = np.array([f["t"] for f in fr])
    L0 = []
    for mm in sv0.frames:
        gg = fr[int(np.argmin(np.abs(tf - mm["t"])))]
        k = np.asarray(mm["k"])
        amp = np.where(k <= len(gg["amp"]), gg["amp"][np.minimum(k, len(gg["amp"])) - 1], np.nan)
        L0.append(20 * np.log10(np.maximum(amp, 1e-30)))
    L0 = np.concatenate(L0)
    snd0 = MovingSurvivor("fake", z["anat"], z["F_true"], np.r_[z["x_true"], 0.0, 0.0, 0.0], ("push", "lips", "velum"))
    md = snd0.L + snd0.snd.tube_db(snd0.x) + snd0.snd.mic
    out["still_renderer"] = compare(L0, md, snd0.snd.sig_w, snd0.snd.nk)
    print("still renderer", json.dumps(out["still_renderer"]), flush=True)
    (OUT / f"step8_moving_render_check{_tag()}.json").write_text(json.dumps(out, indent=1))


def check_held():
    """Each frame's tube and push held through the same blending (no movement in time): its steady levels against
    the game's frame. If these match, the blending is right and any difference of the moving render is the movement's
    own (the folds following a tube that changes under them)."""
    import step8_game as G
    import step8_move_test as T
    import step8_irregular as I
    import step8_recheck as RC
    z = np.load(G.FAKE); m2 = np.load(T.MF2)
    sv = MovingSurvivor("fake", z["anat"], z["F_true"], m2["x"], ("push", "lips", "velum"))
    model_db = sv.L + sv.snd.tube_db(sv.x) + sv.snd.mic
    offs = np.cumsum([0] + sv.snd.nk)
    d_all = np.full(len(model_db), np.nan)
    for j, mm in enumerate(sv.frames):
        p, t0 = render_moving(sv, I.U_SEG[0] - 0.05, I.U_SEG[1] + 0.05, hold=j)
        fr = RC.frames_of(p, t0, 48000, 301, *I.U_SEG)
        tf = np.array([f["t"] for f in fr])
        gg = fr[int(np.argmin(np.abs(tf - mm["t"])))]
        k = np.asarray(mm["k"])
        amp = np.where(k <= len(gg["amp"]), gg["amp"][np.minimum(k, len(gg["amp"])) - 1], np.nan)
        d_all[offs[j]:offs[j + 1]] = 20 * np.log10(np.maximum(amp, 1e-30)) - model_db[offs[j]:offs[j + 1]]
    out = compare(d_all + model_db, model_db, sv.snd.sig_w, sv.snd.nk)
    print("held", json.dumps(out), flush=True)
    f = OUT / f"step8_moving_render_check{_tag()}.json"
    d = json.loads(f.read_text()) if f.exists() else {}
    d["held"] = out
    f.write_text(json.dumps(d, indent=1))


if __name__ == "__main__" and sys.argv[1] == "check":
    check()
if __name__ == "__main__" and sys.argv[1] == "check_held":
    check_held()
