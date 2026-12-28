"""Checks of the missing parts as they are built (docs/ONE_MOUTH_BUILD.md). Each writes
analysis/onemouth/build_<name>.json.

    python scripts/onemouth/build_checks.py b1_identity     no paths, no cuts: the new loop gives the old numbers
    python scripts/onemouth/build_checks.py b3_open         a cut with nothing in it: the same sound as no cut
    python scripts/onemouth/build_checks.py b3_linear       the tube alone (an ideal flow source): cuts and narrowings
    python scripts/onemouth/build_checks.py b3_noise        the hiss's spectrum against the calculator's
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
RAW = ROOT / "out/onemouth/step8_climb_raw"
FS = 176400.0
RHO = 1.14e-3


def lg(s):
    print(time.strftime("%H:%M", time.gmtime()), s, flush=True)


def m35(st="14"):
    import step8_rung_checks as RC
    return RC.survivor(str(RAW / f"his_r2_35_spec_{st}.pkl"))


def split_keys(sv, cuts, fs=FS, asp=False, nkey=None, ls=None):
    import build_engine as E
    tube = sv.tube
    keys = tube.s_keys if nkey is None else np.linspace(0, 1, nkey)
    return [E.SplitTube(sv.snd.model, tube.th(s), sv.snd.shape, cuts, fs, asp=asp, ls=ls) for s in keys]


def old_inputs(sv, dur, fs=FS, warm=True):
    """step8_moving_render.render_moving's inputs for mouth 35's sound: folds, push, progress, stiffness."""
    import step8_folds as S
    import step8_moving_render as MR
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    tf = np.array([f["t"] for f in sv.frames])
    n = int(dur * fs)
    t = tf[0] - 0.05 + np.arange(n) / fs
    sfac = np.exp(np.interp(t, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    s_t = MR.progress(t, tf)
    return dict(M=M, ps=S.PS0 * push, dx0=dx0, zeta=zeta, n=n, s_t=s_t, sfac=sfac, tf=tf,
                state=sv.states0 if warm else None)


def m35_shape(shape):
    """Mouth 35's anatomy (his round-2 survivor) with a template shape, as the engine audit's hiss test (E) has it."""
    import pickle
    import step8_rungs as R
    from step7_game_lf import SH
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    model, th = R.model_for("his")
    th = th.copy(); th.shapes = dict(th.shapes)
    for k, v in zip(SH, c["z"][:8]):
        th.shared[k] = float(v)
    th.shapes[shape] = dict(c=np.zeros(8), velum=max(float(model.T[shape][0]["velum"]), 0.0))
    return model, th


def calc_noise(model, th, shape, f, x_cm, corner=None, R=0.0, x_R=None):
    """The calculator's sound at the microphone per unit series pressure source at x_cm along the uncut tube, with a
    series resistance R (dyn s/cm^5) at x_R (a narrowing's linearized kinetic loss, at its entry as the engine has
    it)."""
    import copy
    import build_engine as E
    from prince_voice.onemouth import calc as K
    T0 = E._base_tract(model, th, shape, f)
    tube = copy.deepcopy(T0.tube)
    tube.kids.append((float(x_cm), K.Source(name="fric")))
    if R:
        tube.kids.append((float(x_cm if x_R is None else x_R), K.Source(name="kinetic")))
    tube.kids.sort(key=lambda k: k[0])
    T = K.Tract(tube, f, sub=T0.sub, Zg=None, mode=T0.mode, losses=T0.losses, head=T0.head).build()
    if R:
        e = T.net.sources["kinetic"]
        a, b, c, d = T.net.e_K[e]
        T.net.e_K[e] = (a, b + R, c, d)
    return T.noise("fric", corner=corner)["H"]


def b3_noise(dur=1.0, cut_at=29, span=2, shape="9_ɕ"):
    """The hiss: his ɕ's template shape on mouth 35's anatomy, its narrowing (sections 29-30) a ladder with the
    engine's fricative source at its exit; a steady flow in (the glottis an ideal source), so the sound is the hiss
    alone. Its spectrum against the calculator's: the same series source at the same place in the uncut tube, times
    the source's own spectrum, at the source's measured strength. The kinetic loss off (so the tube is the
    calculator's), then on (the narrowing's own resistance behind the source: physics the calculator lacks)."""
    import build_engine as E
    from scipy import signal
    from prince_voice.onemouth import identify as I
    t0 = time.time()
    model, th = m35_shape(shape)
    sv = m35("14")                         # the folds' inputs (unused with an ideal flow source)
    x = old_inputs(sv, dur)
    kern = sv.kern(FS)
    n = x["n"]; tt = np.arange(n) / FS
    s = float(np.exp(th.shared["scale"]))
    corner = 5000.0 / s
    cut = E.Cut(cut_at, span, noise=(1e-6, corner, -1))
    tube = E.SplitTube(model, th, shape, [cut], FS, asp=False)
    inf = tube.info[0]
    Ug = 60.0 * np.clip(tt / 0.01, 0, 1)
    tilt = th.shared.get("mic_tilt", 0.0)
    X0 = np.r_[0.0, np.cumsum(E._base_tract(model, th, shape, np.array([1e3])).tube.L)]
    fg = np.linspace(50.0, 20000.0, 2000)
    Hc = calc_noise(model, th, shape, fg, X0[cut_at + span])
    mic = 10 ** (I.mic_db(fg, tilt) / 10)
    w, G = signal.sosfreqz(signal.butter(2, corner, fs=FS, output="sos"), worN=8192, fs=FS)
    G2 = np.abs(G) ** 2
    G2n = np.interp(fg, w, G2) / np.trapezoid(G2, w)       # the unit-rms source's one-sided spectrum per Hz
    out = dict(shape=shape, cut=dict(at=cut_at, span=span, areas=inf["A"].tolist(), A_in=inf["A_in"],
                                      A_out=inf["A_out"]), corner_hz=corner, flow=60.0)
    bands = [(500, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 6000), (6000, 9000), (9000, 15000)]
    for kin in (False, True):
        r = E.run_split(x["M"], np.full(n, x["ps"]), [tube], np.zeros(n), sv.stiffs[0], n, FS, x["zeta"], x["dx0"],
                        kern_lung=kern[2], ufix=Ug, kinetic=kin)
        p = E.sound(r, [tube], np.zeros(int(round(n * 48000 / FS))), FS, 48000, tilt=tilt)
        j0 = int(0.1 * FS)
        amp = float(np.std(r["PN"][0][j0:]))
        fw, Pw = signal.welch(p[int(0.1 * 48000):], 48000, nperseg=4096)
        Pc = np.abs(Hc) ** 2 * mic * G2n * amp ** 2
        rows = {}
        for a, b in bands:
            k1 = (fw >= a) & (fw < b); k2 = (fg >= a) & (fg < b)
            rows[f"{a}-{b}"] = round(float(10 * np.log10(Pw[k1].mean() / Pc[k2].mean())), 2)
        key = "kinetic loss on" if kin else "no kinetic loss (the calculator's tube)"
        Uj = float(np.mean(r["UJ"][0][j0:]))
        out[key] = dict(engine_minus_calculator_db=rows, source_rms=amp, jet_flow=Uj,
                        narrowing_area=float(r["Aor"][0][j0]))
        lg(f"b3 noise, {key}: source rms {amp:.1f}, engine - calculator by band {rows}")
        if kin:      # the calculator with the kinetic loss linearized about the steady flow: R = rho U (1/Amin^2 - 1/Ain^2)
            Rk = RHO * Uj * (1.0 / float(np.min(inf["A"])) ** 2 - 1.0 / inf["A_in"] ** 2)
            Hk = calc_noise(model, th, shape, fg, X0[cut_at + span], R=Rk, x_R=X0[cut_at])
            Pk = np.abs(Hk) ** 2 * mic * G2n * amp ** 2
            rk = {}
            for a, b in bands:
                k1 = (fw >= a) & (fw < b); k2 = (fg >= a) & (fg < b)
                rk[f"{a}-{b}"] = round(float(10 * np.log10(Pw[k1].mean() / Pk[k2].mean())), 2)
            out[key]["linearized_resistance"] = Rk
            out[key]["engine_minus_calculator_with_resistance_db"] = rk
            lg(f"b3 noise, kinetic loss on vs the calculator with its linearized resistance {Rk:.1f}: {rk}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_noise.json").write_text(json.dumps(out, indent=1))
    return out


def b3_closure(dur=0.5):
    """A closure and its release with the real folds: the m/p shape on mouth 35's anatomy, its lips (sections 34-36)
    a narrowing open, then shut (150-300 ms), then opened over 10 ms. Velum shut (a p: the mouth must fill to the
    lungs' push and the flow stop, then burst out), and the template's velum (an m: the air goes on through the nose).
    Voiced (mouth 35's rest gap) and with the folds held apart (+0.3 mm). The push rises over 20 ms from rest. With
    the template's velum, the mouth's pressure over the flow while shut against the calculator's nose resistance."""
    import build_engine as E
    t0 = time.time()
    sv = m35("14")
    x = old_inputs(sv, dur)
    kern = sv.kern(FS)
    n = x["n"]; tt = np.arange(n) / FS
    out = {}
    for velum in ("shut", "template"):
        model, th = m35_shape("5_m")
        if velum == "shut":
            th.shapes["5_m"] = dict(th.shapes["5_m"], velum=0.0)
        s2 = float(np.exp(2 * th.shared["scale"]))
        A_open = 0.3 * s2
        tube = E.SplitTube(model, th, "5_m", [E.Cut(34, 3)], FS, asp=False)
        if velum == "template":           # the nose's own resistance near DC (0.05 Hz), the calculator's
            from prince_voice.onemouth import calc as K
            T0 = E._base_tract(model, th, "5_m", np.array([1e3]))
            duct = [k for _, k in T0.tube.kids if getattr(k, "name", "") == "duct"][0]
            bld = K.Builder(2 * np.pi * np.array([0.05]), T0.mode, T0.losses, T0.head)
            n0 = bld.net.node(); bld.pipe(duct, n0)
            Rn = float(np.real(1.0 / bld.net.admittance(n0)[0][0]))
        Aor = np.full(n, A_open)
        sh = (tt >= 0.15) & (tt < 0.30)
        Aor = np.where(tt < 0.14, A_open, np.where(tt < 0.15, A_open * (0.15 - tt) / 0.01, 0.0))
        Aor = np.where(tt >= 0.30, A_open * np.clip((tt - 0.30) / 0.01, 0, 1), Aor)
        ps_t = x["ps"] * np.clip(tt / 0.02, 0, 1)
        for folds, dxu in (("voiced", x["dx0"]), ("apart", x["dx0"] + 0.03)):
            r = E.run_split(x["M"], ps_t, [tube], np.zeros(n), sv.stiffs[0], n, FS, x["zeta"], dxu, kern_lung=kern[2],
                            orifice_area=[Aor])
            p = E.sound(r, [tube], np.zeros(int(round(n * 48000 / FS))), FS, 48000,
                        tilt=th.shared.get("mic_tilt", 0.0))
            U, UJ, PB = r["U"], r["UJ2"][0], r["PB"][0]

            def mean(a, t1, t2):
                return float(np.mean(a[int(t1 * FS):int(t2 * FS)]))

            def rms48(t1, t2):
                return float(np.sqrt(np.mean(p[int(t1 * 48000):int(t2 * 48000)] ** 2)))

            def t90(P, ps):                    # from the closure's start until the 5 ms mean stays above 90 % of the push
                m = np.convolve(P, np.ones(int(0.005 * FS)) / int(0.005 * FS), "same")[int(0.14 * FS):int(0.295 * FS)]
                below = np.nonzero(m < 0.9 * ps)[0]
                return None if (len(below) and below[-1] >= len(m) - 1) else float((below[-1] + 1 if len(below) else 0) / FS * 1000)
            k = int(0.30 * FS)
            d = dict(
                push=float(x["ps"]),
                glottal_flow=dict(open_before=mean(U, 0.10, 0.14), shut_first_20ms=mean(U, 0.15, 0.17),
                                  shut_last_20ms=mean(U, 0.28, 0.30), after=mean(U, 0.40, 0.50)),
                lips_flow=dict(open_before=mean(UJ, 0.10, 0.14), shut=mean(np.abs(UJ), 0.155, 0.30),
                               peak_after_release=float(UJ[k:k + int(0.05 * FS)].max()),
                               peak_at_ms=float(np.argmax(UJ[k:k + int(0.05 * FS)]) / FS * 1000), after=mean(UJ, 0.40, 0.50)),
                pressure_behind_lips=dict(open_before=mean(PB, 0.10, 0.14), shut_end=mean(PB, 0.29, 0.30),
                                          shut_end_share_of_push=mean(PB, 0.29, 0.30) / float(x["ps"]),
                                          time_to_90pct_ms=t90(PB, x["ps"]),
                                          spike_at_closure=float(PB[int(0.14 * FS):int(0.16 * FS)].max())),
                sound_rms=dict(open_before=rms48(0.10, 0.14), shut=rms48(0.20, 0.30), release_20ms=rms48(0.30, 0.32),
                               after=rms48(0.40, 0.50)),
                finite=bool(np.all(np.isfinite(U)) and np.all(np.isfinite(p))))
            d["pressure_over_flow_200_300ms"] = mean(PB, 0.20, 0.30) / mean(U, 0.20, 0.30)
            if velum == "template":
                d["calculator_nose_resistance"] = Rn
            key = f"velum {velum}, folds {folds}"
            out[key] = d
            lg(f"b3 closure, {key}: {d}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_closure.json").write_text(json.dumps(out, indent=1))
    return out


FADES = [("none", 0.0, 0.0)] + [("whole fold", g, 0.0) for g in (0.01, 0.02, 0.04)] + \
        [("back end", 0.0, g) for g in (0.02, 0.04, 0.08)] + [("both", g, 2 * g) for g in (0.01, 0.02)]
FADES2 = [("whole fold", g, 0.0) for g in (0.06, 0.08, 0.12)] + \
         [("whole fold, fall 240 ms", g, 0.0, 0.24) for g in (0.0, 0.04, 0.08)] + \
         [("back end, fall 240 ms", 0.0, 0.16, 0.24), ("both, fall 240 ms", 0.04, 0.08, 0.24),
          ("both, fall 240 ms", 0.06, 0.12, 0.24)]


def _fade_job(task):
    """Mouth 35's iː 14 from rest as the engine audit's onset2b (push rise 40 ms, fall 160 ms; stiffness x2 at the
    start fading over 25 ms, rising to x2 over the fall), its rest gap opening over the fall: the whole fold by gu cm,
    its back end by gp cm (tapering to nothing at the front). Read by Step 1's pipeline with his background; Step 6.3's
    rules."""
    name, gu, gp = task[:3]
    fall = task[3] if len(task) > 3 else 0.16
    import build_engine as E
    import step1_errorbars as S1
    import step8_engine_audit as A
    import step8_folds as S
    import step8_irregular as I
    import step8_moving_render as MR
    from prince_voice.onemouth import clip as C
    SR = 48000
    sv = m35("14")
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    tf = np.array([f["t"] for f in sv.frames])
    rise, hold, tau, k_on, k_off = 0.04, 0.12, 0.025, 2.0, 2.0
    t_a, t_b = tf[0] - hold, tf[-1] + hold
    n = int((t_b - t_a + 0.06) * FS)
    tt = np.arange(n) / FS
    T = t_b - t_a
    sfac = np.exp(np.interp(t_a + tt, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    sfac = sfac * (1 + (k_on - 1) * np.exp(-tt / tau)) * (1 + (k_off - 1) * np.clip((tt - (T - fall)) / fall, 0, 1))
    kick = getattr(sv, "kick", 1.0)
    env = np.clip(tt / rise, 0, 1) * np.clip((T - tt) / fall, 0, 1) * (1 + (kick - 1) * np.exp(-tt / 0.04))
    s_t = MR.progress(t_a + tt, tf)
    ps_t = S.PS0 * push * np.exp(np.asarray(s_t, float) * sv.tube.dp) * env
    ramp = np.clip((tt - (T - fall)) / fall, 0, 1)
    dxu = dx0 + gu * ramp
    dxp = gp * ramp if gp else None
    tubes = split_keys(sv, [])
    r = E.run_split(M, ps_t, tubes, s_t, sv.stiffs[0], n, FS, zeta, dxu, dxp=dxp, sfac=sfac, state=None,
                    kern_lung=sv.kern(FS)[2])
    t_out = t_a + np.arange(int(round(n * SR / FS))) / SR
    p = E.sound(r, tubes, MR.progress(t_out, tf), FS, SR, tilt=sv.snd.th.shared.get("mic_tilt", 0.0))
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * SR), int(tail * SR)
    nz, x, sr0 = I.background(nl + len(p) + nt, SR, 301)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    mid = slice(nl + int(0.1 * SR), nl + len(p) - int(0.1 * SR))
    y *= I.his_level(x, sr0, C.SEGMENTS[14][1:]) / np.sqrt(np.mean(y[mid] ** 2))
    rr = S1.pipeline(y + nz, SR, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / SR)])
    run = max(rr["runs"], key=len)
    o = A.step6_rules(A._levels(rr["frames"]), float(run[0]), float(run[-1]))
    j = int((T - 0.02) * FS)
    o.update(gap=name, whole_fold_opens_cm=gu, back_end_opens_cm=gp, rest_gap_cm=dx0, fall_s=fall,
             flow_dc_last_20ms=float(np.mean(r["U"][j:j + int(0.02 * FS)])), finite=bool(np.all(np.isfinite(p))))
    return o


def b1_fade(workers=3, more=0):
    """B1's test: as his voice fades, his tone rounds off (H1-H2 up 2-9 dB, Step 6.3 after the t's); held still, the
    engine's sharpens (the audit: down 6 dB). Do the folds drawing apart during the fade round it off? more=1: wider
    openings and a slower fall (build_b1_fade2.json)."""
    import multiprocessing as mp
    t0 = time.time()
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_fade_job, FADES2 if more else FADES, chunksize=1)
    for o in res:
        a, f = o["onset"], o["offset"]
        lg(f"b1 fade, gap {o['gap']} (whole +{o['whole_fold_opens_cm']}, back end +{o['back_end_opens_cm']} cm, fall "
           f"{1000 * o['fall_s']:.0f} ms): "
           f"H1-H2 {f['h1_h2_before_db']} -> {f['h1_h2_last_db']}; last frame {f['last_frame_re_steady_db']:.1f} dB, "
           f"{f['fall_db_per_cycle_last10']:.2f} dB/cycle; f0 {f['f0_before_hz']:.0f} -> {f['f0_last_hz']:.0f}")
    (OUT / ("build_b1_fade2.json" if more else "build_b1_fade.json")).write_text(json.dumps(dict(
        note="mouth 35's iː 14 from rest (the audit's onset2b: push rise 40 ms, fall 160 ms; stiffness x2 at the start "
             "fading over 25 ms, rising to x2 over the fall), the rest gap opening linearly over the fall. His (Step "
             "6.3, after the t's): last frame -24 to -27 dB, 1.3 dB/cycle, H1-H2 rising 2-9 dB", runs=res,
        seconds=round(time.time() - t0)), indent=1, default=float))
    return res


def jet_spectrum(f, f0, Q):
    """A jet striking an obstacle (Stevens; Shadle): a broad peak, the 2nd-order band-pass (the engine's
    noise_signal(kind=("band", f0, Q)), amplitude per unit strength."""
    f = np.asarray(f, float)
    return 1.0 / np.sqrt(1.0 + Q * Q * (f / f0 - f0 / f) ** 2)


def b3_his_hiss():
    """His hiss windows (Step 6.5's third-octave bands, 0.8-15.5 kHz) against the engine's noise source in the
    calculator (the split tube's hiss matches it, build_b3_noise.json), mouth 35's anatomy, each window's template
    shape held: the engine audit's low-pass rule (place and corner free) against a jet's broad peak (place, peak and
    width free). Unknowns: those and the level."""
    import step8_engine_audit as A
    import step8_rungs as R
    import pickle
    from scipy.optimize import least_squares
    from step7_game_lf import bound
    from prince_voice.onemouth import identify as I, calc as K
    t0 = time.time()
    d = json.loads((OUT / "step6_shape.json").read_text())["hiss"]
    aud = json.loads((OUT / "step8_engine_audit_hiss.json").read_text())["windows"]
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", ["6"])
    out = dict(note=b3_his_hiss.__doc__, windows={})
    for win, shape in A.HISS.items():
        H = A.HissFit(cl.model, cl.th, c["z"][:8], shape, d[win], d["bands_Hz"])
        fr, fn = H.model.T[shape]
        thx = H.th.copy(); thx.shapes = dict(H.th.shapes)
        thx.shapes[shape] = dict(c=np.asarray(H.x0[:8], float), velum=max(float(H.x0[8]), 0.0))
        cache = {}

        def Hpos(pos):
            k = round(float(pos), 4)
            if k not in cache:
                T = I.build_tract(H.model.SC, fr, fn, H.f, thx, shape, H.model.grain, H.model.form, sub="tree")
                T.tube.kids.append((k * H.total, K.Source(name="fric")))
                h = T.build().noise("fric")["H"]
                cache[k] = np.abs(h) ** 2 * 10 ** (I.mic_db(H.f, H.th.shared["mic_tilt"]) / 10)
            return cache[k]

        def resid(q):
            P = Hpos(q[0]) * jet_spectrum(H.f, 10 ** q[1], 10 ** q[2]) ** 2
            pl = 10 * np.log10(P.reshape(len(H.bands), 24).mean(1) + 1e-300)
            w = 1 / H.sig ** 2
            g = float(np.sum(w * (H.y - pl)) / np.sum(w))
            return (pl + g - H.y) / H.sig
        fits = []
        lo = np.r_[0.02, np.log10(800.0), np.log10(0.3)]; hi = np.r_[0.999, np.log10(15000.0), np.log10(10.0)]
        for pos in (0.5, 0.7, 0.85, 0.95):
            for lf in (np.log10(2500.0), np.log10(4000.0), np.log10(7000.0)):
                for lq in (0.0, 0.5):
                    r = least_squares(resid, np.clip(np.r_[pos, lf, lq], lo + 1e-9, hi - 1e-9), bounds=(lo, hi),
                                      diff_step=1e-3, x_scale=0.1, max_nfev=200, method="trf")
                    rr = resid(r.x)
                    fits.append(dict(chi2=float(rr @ rr), q=r.x.tolist(), resid=rr.round(2).tolist(),
                                     place_cm_from_folds=float(r.x[0] * H.total), peak_hz=float(10 ** r.x[1]),
                                     Q=float(10 ** r.x[2])))
        b = min(fits, key=lambda f: f["chi2"])
        n = len(H.y)
        out["windows"][win] = dict(shape=shape, n=n, bound=float(bound(n)), jet=dict(b, unknowns=4),
                                   low_pass_audit=dict(chi2=aud[win]["template_shape"]["chi2"], unknowns=3))
        lg(f"b3 his hiss, {win} ({shape}), template shape: jet {b['chi2']:.1f} (peak {b['peak_hz']:.0f} Hz, Q "
           f"{b['Q']:.2f}, {b['place_cm_from_folds']:.2f} cm from the folds of {H.total:.2f}) against the low-pass "
           f"{aud[win]['template_shape']['chi2']:.1f}; {n} bands, bound {bound(n):.0f}; residuals {b['resid']}")
        (OUT / "build_b3_his_hiss.json").write_text(json.dumps(out, indent=1, default=float))
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_his_hiss.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def b1_identity(dur=0.06):
    import build_engine as E
    import step8_moving_render as MR
    t0 = time.time()
    sv = m35("14")
    x = old_inputs(sv, dur)
    kern = sv.kern(FS)
    out = {}
    for warm in (True, False):
        st = sv.states0 if warm else None
        U0, s0, A0 = MR.run_moving(x["M"], x["ps"], sv.tube, sv.stiffs[0], x["n"], FS, x["zeta"], x["dx0"], x["s_t"],
                                   state=st, sfac=x["sfac"], kern=kern)
        tubes = split_keys(sv, [])
        RU, ZE, k0 = kern
        same_k = [bool(np.array_equal(np.trim_zeros(t.KER[0, 0], "b"), np.trim_zeros(RU[i], "b")))
                  for i, t in enumerate(tubes)]
        p_t = x["ps"] * np.exp(np.asarray(x["s_t"], float) * sv.tube.dp)
        r = E.run_split(x["M"], p_t, tubes, x["s_t"], sv.stiffs[0], x["n"], FS, x["zeta"], x["dx0"], sfac=x["sfac"],
                        state=st, kern_lung=k0)
        d = dict(kernels_identical=same_k, flow_identical=bool(np.array_equal(U0, r["U"])),
                 max_flow_diff=float(np.max(np.abs(U0 - r["U"]))), flow_rms=float(np.sqrt(np.mean(U0 ** 2))),
                 state_identical=bool(np.array_equal(s0[0], r["state"][0])))
        # the sound: the old way (each key's H_tube x the flow) against the waves' way
        t_out = x["tf"][0] - 0.05 + np.arange(int(round(x["n"] * 48000 / FS))) / 48000
        s_out = MR.progress(t_out, x["tf"])
        p_old = MR.radiate_moving(U0, FS, sv.tube, s_out, 48000)
        p_new = E.sound(r, tubes, s_out, FS, 48000, tilt=sv.snd.th.shared.get("mic_tilt", 0.0))
        m = min(len(p_old), len(p_new)); j = slice(int(0.01 * 48000), m)
        d["sound_rel_rms_diff"] = float(np.sqrt(np.mean((p_old[j] - p_new[j]) ** 2) / np.mean(p_old[j] ** 2)))
        out["warm" if warm else "cold"] = d
        lg(f"b1 identity ({'warm' if warm else 'cold'}): {d}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b1_identity.json").write_text(json.dumps(out, indent=1))
    return out


def band_db(p, q, sr=48000, a=0.03, b=0.09):
    """q's level against p's in bands (dB), over a..b s."""
    j = slice(int(a * sr), int(b * sr)); w = np.hanning(j.stop - j.start)
    P = np.abs(np.fft.rfft(p[j] * w)) ** 2; Q = np.abs(np.fft.rfft(q[j] * w)) ** 2
    f = np.fft.rfftfreq(j.stop - j.start, 1 / sr)
    out = {}
    for lo, hi in [(50, 1000), (1000, 2000), (2000, 3000), (3000, 4000), (4000, 6000), (6000, 9000), (9000, 15000)]:
        k = (f >= lo) & (f < hi)
        out[f"{lo}-{hi}"] = round(float(10 * np.log10(np.sum(Q[k]) / np.sum(P[k]))), 3)
    return out


def b3_linear(dur=0.08):
    """The tube alone: the glottis an ideal flow source (a buzz: a smooth pulse train at mouth 35's pitch with a little
    noise), so the tube is a linear system and the cut tube's sound must be the uncut one's. Mouth 35's 3rd ee held."""
    import build_engine as E
    t0 = time.time()
    sv = m35("14")
    x = old_inputs(sv, dur)
    kern = sv.kern(FS)
    n = x["n"]; tt = np.arange(n) / FS
    f0 = 330.0
    ph = (tt * f0) % 1.0
    Ug = 60.0 + 120.0 * np.where(ph < 0.6, np.sin(np.pi * ph / 0.6) ** 2, 0.0)
    Ug = Ug + 2.0 * np.random.default_rng(3).standard_normal(n)
    Ug *= np.clip(tt / 0.005, 0, 1)
    s_t = np.zeros(n); s_out = np.zeros(int(round(n * 48000 / FS)))
    tilt = sv.snd.th.shared.get("mic_tilt", 0.0)
    p_t = np.full(n, x["ps"])

    def go(cuts, kinetic=True, opts=None):
        tubes = split_keys(sv, cuts, nkey=2)
        r = E.run_split(x["M"], p_t, tubes, s_t, sv.stiffs[0], n, FS, x["zeta"], x["dx0"], kern_lung=kern[2],
                        ufix=Ug, kinetic=kinetic, **(opts or {}))
        return r, E.sound(r, tubes, s_out, FS, 48000, tilt=tilt), tubes
    r0, p0, _ = go([])
    out = {}
    cases = [("open cut at 35", [E.Cut(35, 0)], True), ("open cut at 20", [E.Cut(20, 0)], True),
             ("two open cuts, 20 and 35", [E.Cut(20, 0), E.Cut(35, 0)], True)]
    for nm, c in (("section 35", E.Cut(35, 1)), ("sections 35-36", E.Cut(35, 2)), ("sections 34-36", E.Cut(34, 3)),
                  ("sections 29-30", E.Cut(29, 2)), ("the lips (39)", E.Cut(39, 1))):
        bare = dict(sub=1, nsub=1, warp=None, span_losses=False)
        cases += [(f"orifice {nm}, no kinetic loss (the uncut tube's physics), the bare ladder (no walls, no boundary "
                   f"layer, one step a section, no pre-warp)", [c], False, bare),
                  (f"orifice {nm}, no kinetic loss (the uncut tube's physics)", [c], False, None),
                  (f"orifice {nm}, kinetic loss on", [c], True, None)]
    cases = [c_ if len(c_) == 4 else c_ + (None,) for c_ in cases]
    for name, cuts, kin, opts in cases:
        r, p, tubes = go(cuts, kin, opts)
        m = min(len(p0), len(p)); j = slice(int(0.02 * 48000), m)
        d = dict(sound_rel_rms_diff=float(np.sqrt(np.mean((p[j] - p0[j]) ** 2) / np.mean(p0[j] ** 2))),
                 bands_db=band_db(p0[:m], p[:m], a=0.02, b=dur), kernel_len=int(tubes[0].KER.shape[2]),
                 cut_flow_dc=float(np.mean(r["UJ"][0][j.start * 3:])), glottal_dc=float(np.mean(Ug[j.start * 3:])),
                 kernel_fit_err=float(tubes[0].fit_err))
        out[name] = d
        lg(f"b3 linear {name}: {d}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_linear.json").write_text(json.dumps(out, indent=1))
    return out


def b3_open(dur=0.10):
    """The real folds against the split tube: a cut with nothing in it (span 0), and narrowings of 1-3 open sections
    (the kinetic loss off: the uncut tube's physics; on: the narrowing's own resistance, new physics), against the
    uncut tube with the same kernel fit (least squares) and against the old engine's (the window): mouth 35's 3rd
    ee (its narrowing at sections 33-36), warm, moving as in the game."""
    import build_engine as E
    import step8_moving_render as MR
    t0 = time.time()
    sv = m35("14")
    x = old_inputs(sv, dur)
    kern = sv.kern(FS)
    p_t = x["ps"] * np.exp(np.asarray(x["s_t"], float) * sv.tube.dp)
    t_out = x["tf"][0] - 0.05 + np.arange(int(round(x["n"] * 48000 / FS))) / 48000
    s_out = MR.progress(t_out, x["tf"])
    tilt = sv.snd.th.shared.get("mic_tilt", 0.0)

    def go(cuts, kinetic=True, ls=None):
        tubes = split_keys(sv, cuts, ls=ls)
        r = E.run_split(x["M"], p_t, tubes, x["s_t"], sv.stiffs[0], x["n"], FS, x["zeta"], x["dx0"], sfac=x["sfac"],
                        state=sv.states0, kern_lung=kern[2], kinetic=kinetic)
        return r, E.sound(r, tubes, s_out, FS, 48000, tilt=tilt), tubes
    r_old, p_old, t_old = go([])
    r0, p0, t_ls = go([], ls=True)
    m = min(len(p_old), len(p0))
    out = {"the old engine's kernels against least squares (uncut)": dict(
        bands_db=band_db(p_old[:m], p0[:m]),
        glottis_reflection_fit_error=dict(window=None, least_squares=float(max(t.fit_err for t in t_ls))))}
    lg(f"b3 the uncut tube, least squares against the old window: {out[next(iter(out))]}")
    cases = [("open cut at 35", [E.Cut(35, 0)], True), ("two open cuts, 20 and 35", [E.Cut(20, 0), E.Cut(35, 0)], True)]
    for nm, c in (("section 35", E.Cut(35, 1)), ("sections 35-36", E.Cut(35, 2)), ("sections 34-36", E.Cut(34, 3)),
                  ("the lips (39)", E.Cut(39, 1))):
        cases += [(f"orifice: {nm}, no kinetic loss", [c], False), (f"orifice: {nm}, kinetic loss", [c], True)]
    for name, cuts, kin in cases:
        r, p, tubes = go(cuts, kin)
        m = min(len(p0), len(p))
        d = dict(bands_db=band_db(p0[:m], p[:m]), bands_db_vs_old_engine=band_db(p_old[:m], p[:m]),
                 glottal_flow_mean_ratio=float(np.mean(r["U"]) / np.mean(r0["U"])),
                 cut_flow_mean=float(np.mean(r["UJ"][0])), glottal_flow_mean=float(np.mean(r["U"])),
                 finite=bool(np.all(np.isfinite(p))))
        out[name] = d
        lg(f"b3 {name}: {d}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_open.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*[int(a) if a.isdigit() else float(a) for a in sys.argv[2:]])
