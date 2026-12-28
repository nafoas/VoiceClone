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


def b2_rebuild():
    """B2's first check: cover08's own numbers, built afresh by fold_shape, give the game's 64-point folds exactly (each
    mode up to its sign, the eigensolver's arbitrary choice)."""
    import tempfile
    import build_engine as E
    import step8_irregular as R
    t0 = time.time()
    base = R.load_k64()
    g = base["g"]
    M = E.fold_shape(T=g["T"], hc=g["hc"], th_inf=g["th_inf"], ratio=g["Eb"] / g["Ec"], cache=tempfile.mkdtemp())
    out = dict(seconds_to_build=round(time.time() - t0))
    # each mode's sign is the eigensolver's arbitrary choice: compare each mode up to one sign, the same for its
    # shapes and forces
    PX0, PX1 = np.asarray(base["PhiX"], float), np.asarray(M["PhiX"], float)
    sg = np.sign(np.einsum("ijk,ijk->k", PX0, PX1))
    out["mode_signs_flipped"] = int(np.sum(sg < 0))
    out["mode_correlation_min"] = float(np.min(np.abs(np.einsum("ijk,ijk->k", PX0, PX1)) /
                                               np.sqrt(np.einsum("ijk,ijk->k", PX0, PX0) * np.einsum("ijk,ijk->k", PX1, PX1))))
    for k, ax in (("freqs", None), ("PhiX", 2), ("PhiZ", 2), ("Fgrid", 0), ("ftop", 0), ("gx", None), ("gz", None)):
        a, b = np.asarray(base[k], float), np.asarray(M[k], float)
        if ax is not None:
            sh = [1] * b.ndim; sh[ax] = -1
            b = b * sg.reshape(sh)
        out[k] = dict(identical=bool(a.shape == b.shape and np.array_equal(a, b)),
                      max_rel_diff=float(np.max(np.abs(a - b)) / max(np.max(np.abs(a)), 1e-300)) if a.shape == b.shape
                      else None)
    out["w_identical"] = bool(base["w"] == M["w"])
    lg(f"b2 rebuild: {out}")
    (OUT / "build_b2_rebuild.json").write_text(json.dumps(out, indent=1))
    return out


SHAPES_B2 = {"cover08 (the game's)": {}, "cover 0.5 mm": dict(hc=0.05), "cover 0.3 mm": dict(hc=0.03),
             "body/cover 20": dict(ratio=20.0), "body/cover 4": dict(ratio=4.0), "underside 60 deg": dict(th_inf=60.0),
             "underside 25 deg": dict(th_inf=25.0), "thick 1.5 mm": dict(T=0.15), "thin 0.7 mm": dict(T=0.07)}


def b2_one(name):
    """Mouth 35 (round 2's survivor) scored on rungs 1-2's stretches as the climb scores it (step8_rungs.start_point:
    cold, a stretch that will not start kicked with a harder push and settled back), with the fold shape `name`
    (SHAPES_B2); the same pool and pass as the climb."""
    import pickle
    if SHAPES_B2[name]:
        os.environ["STEP8_FOLD_SHAPE"] = json.dumps(SHAPES_B2[name])
    else:
        os.environ.pop("STEP8_FOLD_SHAPE", None)
    import step8_folds as S
    import step8_rungs as R
    t0 = time.time()
    if SHAPES_B2[name]:
        import build_engine as E
        E.fold_shape(**SHAPES_B2[name])                 # built once here, before the workers load it
    M0 = S.folds_base()
    S.use_pool(4)
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    out = dict(shape=name, numbers=SHAPES_B2[name], lowest_mode_hz=float(M0["freqs"][0]), stretches={})
    for st in cl.sts:
        sp = R.start_point(cl, c["z"], None, sts=[st])        # cold, kicked with a harder push if it will not start
        r = sp["per"][st] if sp["ok"] else None
        out["stretches"][st] = None if r is None else dict(chi2=r["chi2"], n=len(r["res"]), kick=sp["kicks"].get(st),
                                                           L=np.asarray(r["L"], float).tolist())
        lg(f"b2 {name}: {st} " + ("silent" if r is None else f"{r['chi2']:.1f} / {len(r['res'])}"
                                  + (f" (started with a x{sp['kicks'][st]} push)" if st in sp["kicks"] else "")))
    S.close_pool()
    out["seconds"] = round(time.time() - t0)
    fn = OUT / "build_b2_shapes.json"
    allr = json.loads(fn.read_text()) if fn.exists() else {}
    allr[name] = out
    fn.write_text(json.dumps(allr, indent=1, default=float))
    return out


B2_STS = ("6", "8", "11", "14", "17")
B2_PUSH = (0.6, 0.8, 1.0, 1.3, 1.7, 2.2)
B2_GAP = (0.0, 0.005, 0.01, 0.016, 0.025, 0.035)
B2_SIZE = (0.8, 1.0, 1.25)


def _b2_frame(task):
    import step8_engine_audit as A
    return A._reach_job(task)


def b2_source_one(i):
    """B2's second check, for one fold shape (SHAPES_B2, by index): the middle frame of each of rungs 1-2's stretches
    on mouth 35's tube, the folds' push, rest gap and size on a grid (damping mouth 35's, the pitch tuned to his by the
    stiffness as the game does). Each run's flow levels at his harmonics against the source the audit's tube ceiling
    needed (mouth 35's own flow there, on cover08, plus the ceiling's smooth correction with the tube on curves: its
    cubic in log frequency; its drift term is ~0 mid-sound), the level free: the rms miss in dB over the harmonics
    below 10 kHz."""
    import multiprocessing as mp
    import pickle
    name = list(SHAPES_B2)[int(i)]
    if SHAPES_B2[name]:
        os.environ["STEP8_FOLD_SHAPE"] = json.dumps(SHAPES_B2[name])
        import build_engine as E
        E.fold_shape(**SHAPES_B2[name])
    else:
        os.environ.pop("STEP8_FOLD_SHAPE", None)
    import step8_rungs as R
    t0 = time.time()
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    tasks, meta = [], []
    for st in B2_STS:
        F35, x = cl.parts(c["z"], st)
        F35 = np.asarray(F35, float)
        j = len(cl.sound(np.asarray(c["z"][:8], float), st).frames) // 2
        for pf in B2_PUSH:
            for dg in B2_GAP:
                for sf in B2_SIZE:
                    F = F35.copy(); F[0] += np.log(sf); F[1] += np.log(pf); F[2] = dg
                    tasks.append((st, list(map(float, c["z"][:8])), list(map(float, x[:9])), F, j, 88200.0))
                    meta.append((st, pf, dg, sf))
    with mp.get_context("spawn").Pool(4) as pool:
        res = pool.map(_b2_frame, tasks, chunksize=1)
    out = dict(shape=name, numbers=SHAPES_B2[name], runs=[dict(st=m[0], push_x=m[1], gap_cm=m[2], size_x=m[3],
                                                               La=r["La"], f0=r.get("f0")) for m, r in zip(meta, res)],
               seconds=round(time.time() - t0))
    fn = OUT / "build_b2_source_runs.json"
    allr = json.loads(fn.read_text()) if fn.exists() else {}
    allr[name] = out
    fn.write_text(json.dumps(allr, indent=1, default=float))
    lg(f"b2 source, {name}: {sum(r['La'] is not None for r in res)} of {len(res)} runs voiced, {out['seconds']} s")
    return out


def b2_source():
    """Every fold shape's runs (each in its own process), then the misses against the needed sources."""
    import subprocess
    import pickle
    import step8_rungs as R
    fn = OUT / "build_b2_source_runs.json"
    done = json.loads(fn.read_text()) if fn.exists() else {}
    for k, name in enumerate(SHAPES_B2):
        if name not in done:
            subprocess.run([sys.executable, "-u", __file__, "b2_source_one", str(k)], check=False,
                           stdin=subprocess.DEVNULL)
    runs = json.loads(fn.read_text())
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    base = runs["cover08 (the game's)"]["runs"]
    out = dict(note=b2_source_one.__doc__, stretches={})
    for st in B2_STS:
        F35, _ = cl.parts(c["z"], st)
        snd = cl.sound(np.asarray(c["z"][:8], float), st)
        fr = snd.frames[len(snd.frames) // 2]
        fk = np.asarray(fr["k"], float) * float(fr["f0"])
        use = fk < 10000.0
        u = np.log2(fk / 1000.0)
        q = json.loads((OUT / f"step8_engine_audit_ceiling_{st}.json").read_text())["runs"]["curves_smooth_source"]["q"]
        src = q[-4] * u + q[-3] * u ** 2 + q[-2] * u ** 3
        # mouth 35's own flow: the grid point at its own settings on cover08
        own = [r for r in base if r["st"] == st and r["push_x"] == 1.0 and r["size_x"] == 1.0 and
               abs(r["gap_cm"] - float(F35[2])) < 1e-9]
        if not own or own[0]["La"] is None:     # mouth 35's rest gap is not on the grid: the nearest grid gap
            cand = [r for r in base if r["st"] == st and r["push_x"] == 1.0 and r["size_x"] == 1.0 and r["La"]]
            own = sorted(cand, key=lambda r: abs(r["gap_cm"] - float(F35[2])))[:1]
        target = np.asarray(own[0]["La"], float) + src
        res = {}
        for name, R_ in runs.items():
            best = None
            nv = 0
            for r in R_["runs"]:
                if r["st"] != st or r["La"] is None:
                    continue
                nv += 1
                d = (target - np.asarray(r["La"], float))[use]
                rms = float(np.sqrt(np.mean((d - d.mean()) ** 2)))
                if best is None or rms < best["rms_db"]:
                    best = dict(rms_db=rms, push_x=r["push_x"], gap_cm=r["gap_cm"], size_x=r["size_x"], f0=r["f0"])
            res[name] = dict(voiced_runs=nv, best=best)
        d0 = src[use] - src[use].mean()
        out["stretches"][st] = dict(needed_correction_rms_db=float(np.sqrt(np.mean(d0 ** 2))),
                                    mouth35_settings_gap_cm=float(F35[2]), shapes=res)
        lg(f"b2 source, {st}: the correction the tube needed, rms {out['stretches'][st]['needed_correction_rms_db']:.2f} dB; "
           + "; ".join(f"{k} {v['best']['rms_db']:.2f}" if v["best"] else f"{k} silent" for k, v in res.items()))
    (OUT / "build_b2_source.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def b2_reach_one(i):
    """The engine audit's D test (step8_engine_audit.reach) with fold shape i of SHAPES_B2: at each sound's middle
    frame, the source C's ceiling needed (on C's own tube and anatomy, as reach stored it) against the folds' flow at
    the same 48 spread fold settings (and mouth 35's own), a level free; chi2 in his error bars."""
    import multiprocessing as mp
    import pickle
    from scipy.stats import qmc
    name = list(SHAPES_B2)[int(i)]
    if SHAPES_B2[name]:
        os.environ["STEP8_FOLD_SHAPE"] = json.dumps(SHAPES_B2[name])
        import build_engine as E
        E.fold_shape(**SHAPES_B2[name])
    else:
        os.environ.pop("STEP8_FOLD_SHAPE", None)
    import step8_refine_move as RM
    import step8_rungs as R
    t0 = time.time()
    need = json.loads((OUT / "step8_engine_audit_reach.json").read_text())["stretches"]
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
    lo, hi = RM.fold_range_climb()
    grid = [lo + u * (hi - lo) for u in qmc.Sobol(4, scramble=True, seed=5).random(48)]
    jobs = []
    for st, nd in need.items():
        Fs = ([np.asarray(cl35.parts(c["z"], st)[0], float)] if st in c["per"] else []) + list(grid)
        jobs += [(st, nd["anat"], nd["x9"], list(map(float, F)), nd["frame"], 88200.0) for F in Fs]
    with mp.get_context("spawn").Pool(4) as pool:
        res = pool.map(_b2_frame, jobs, chunksize=1)
    out = dict(shape=name, numbers=SHAPES_B2[name], stretches={}, seconds=round(time.time() - t0))
    for st, nd in need.items():
        y = np.asarray(nd["need"]); sg = np.asarray(nd["sig"]); w = 1 / sg ** 2
        rows = []
        for r in res:
            if r["st"] != st or r["La"] is None:
                continue
            d_ = np.asarray(r["La"]) - y
            g = float(np.sum(w * d_) / np.sum(w))
            z = (d_ - g) / sg
            rows.append(dict(F=r["F"], chi2=float(z @ z)))
        rows.sort(key=lambda r: r["chi2"])
        out["stretches"][st] = dict(n=nd["n"], bound=nd["bound"], sang=len(rows),
                                    tried=sum(1 for r in res if r["st"] == st), best=rows[:3])
        lg(f"b2 reach, {name}, {st}: best {rows[0]['chi2'] if rows else None} of {len(rows)} singing (bound "
           f"{nd['bound']:.0f})")
    fn = OUT / "build_b2_reach.json"
    allr = json.loads(fn.read_text()) if fn.exists() else {}
    allr[name] = out
    fn.write_text(json.dumps(allr, indent=1, default=float))
    return out


def b2_reach():
    import subprocess
    fn = OUT / "build_b2_reach.json"
    done = json.loads(fn.read_text()) if fn.exists() else {}
    for k, name in enumerate(SHAPES_B2):
        if name not in done:
            subprocess.run([sys.executable, "-u", __file__, "b2_reach_one", str(k)], check=False,
                           stdin=subprocess.DEVNULL)


def b2_shapes():
    """Every shape of SHAPES_B2, each in its own process (the folds are loaded once per process and its workers)."""
    import subprocess
    for name in SHAPES_B2:
        subprocess.run([sys.executable, "-u", __file__, "b2_one_by_index", str(list(SHAPES_B2).index(name))],
                       check=False, stdin=subprocess.DEVNULL)


def b2_one_by_index(i):
    return b2_one(list(SHAPES_B2)[int(i)])


def b4_check(dur=0.23):
    """B4's checks on mouth 35's iː 14 (its moves: push, lips, tongue, velum). (a) A straight path is the old one bit
    for bit (each frame's shape and push, the moving tube's key shapes), and with every curve present at zero.
    (b) A curved path: its narrowing's regions (c6, c7) closing on an arch (log width -1 at mid-sound) and the push
    arching up (+0.2): the frames and the key shapes on the curve. (c) The narrowing (sections 34-36) cut, its widths
    exact at every sample against blended between the 9 key shapes; the sound both ways (real folds, warm)."""
    import build_engine as E
    import step8_folds as S
    import step8_move as MV
    import step8_moving_render as MR
    t0 = time.time()
    sv = m35("14")
    snd, x = sv.snd, np.asarray(sv.x, float)
    dc, dv, dp = snd.delta(x)
    nf = len(snd.frames)
    a1 = all(np.array_equal(snd.frame_shape(x, j)[0], np.r_[x[:8] + snd.s[j] * dc, max(x[8] + snd.s[j] * dv, 0.0)])
             and snd.frame_shape(x, j)[1] == snd.s[j] * dp for j in range(nf))
    tb = sv.tube
    a2 = all(np.array_equal(tb.shape(s_), np.r_[tb.x[:8] + s_ * tb.dc, max(float(tb.x[8]) + s_ * tb.dv, 0.0)])
             for s_ in tb.s_keys) and np.array_equal(tb.log_push(tb.s_keys), tb.s_keys * tb.dp)
    snd_b = MV.MovingSound(sv.model, sv.th, "14", S.widened(sv.model, "14"), S.stiff_start(sv.model, "14"),
                           moves=tuple(snd.moves) + ("bends", "sbends", "push_bend"))
    xb0 = np.r_[x, np.zeros(19)]
    a3 = all(np.array_equal(snd_b.frame_shape(xb0, j)[0], snd.frame_shape(x, j)[0]) and
             snd_b.frame_shape(xb0, j)[1] == snd.frame_shape(x, j)[1] for j in range(nf))
    out = dict(straight_frames_bit_identical=bool(a1), straight_tube_bit_identical=bool(a2),
               zero_curves_bit_identical=bool(a3))
    bend = np.zeros(19); bend[6] = -1.0; bend[7] = -1.0; bend[18] = 0.2
    xb = np.r_[x, bend]
    mid = snd_b.path(xb, 0.5)
    out["curve_at_mid_sound"] = dict(width_change=(mid[0] - snd.path(x, 0.5)[0]).round(12).tolist(),
                                     push_change=float(mid[1] - snd.path(x, 0.5)[1]))
    tube_b = MR.MovingTube(snd_b, xb)
    out["key_shapes_on_the_curve"] = bool(all(np.array_equal(tube_b.shape(s_), snd_b.path(xb, s_)[0])
                                              for s_ in tube_b.s_keys))
    cuts = [E.Cut(34, 3)]
    tubes = [E.SplitTube(sv.model, tube_b.th(s_), snd.shape, cuts, FS, asp=False, ls=True) for s_ in tube_b.s_keys]
    at = E.exact_areas(sv.model, tube_b, snd.shape, cuts)
    xi = old_inputs(sv, dur)
    s_t = np.asarray(xi["s_t"], float); n = xi["n"]
    ka, wa = MR.key_weights(s_t, len(tubes)); k1 = np.minimum(ka + 1, len(tubes) - 1)
    As = np.array([t.info[0]["A"] for t in tubes])
    blend = ((1 - wa)[None, :] * As[ka].T + wa[None, :] * As[k1].T).min(0)
    exact = at(s_t)[0]["A"].min(0)
    # the grid's own error: exact_areas at a progress between its grid points against the shape built there
    s_mid = 0.5 * (1.0 / 256)
    Tm = E._base_tract(sv.model, tube_b.th(s_mid), snd.shape, np.array([1e3]))
    grid_err = float(np.max(np.abs(at(np.array([s_mid]))[0]["A"][:, 0] - E._cut_tube(Tm, cuts, None)[1][0]["A"]) /
                            E._cut_tube(Tm, cuts, None)[1][0]["A"]))
    out["narrowing"] = dict(blend_vs_exact_max_rel=float(np.max(np.abs(blend - exact) / exact)),
                            exact_grid_max_rel_error=grid_err, exact_min_cm2=float(exact.min()),
                            exact_max_cm2=float(exact.max()))
    t_out = xi["tf"][0] - 0.05 + np.arange(int(round(n * 48000 / FS))) / 48000
    s_out = MR.progress(t_out, xi["tf"])
    p_t = xi["ps"] * np.exp(tube_b.log_push(s_t))
    kern = sv.kern(FS)
    snds = {}
    for name, a_ in (("blended", None), ("exact", at)):
        r = E.run_split(xi["M"], p_t, tubes, s_t, sv.stiffs[0], n, FS, xi["zeta"], xi["dx0"], sfac=xi["sfac"],
                        state=sv.states0, kern_lung=kern[2], areas_at=a_)
        snds[name] = E.sound(r, tubes, s_out, FS, 48000, tilt=sv.snd.th.shared.get("mic_tilt", 0.0))
    m = min(len(v) for v in snds.values())
    out["sound_exact_vs_blended_db"] = band_db(snds["blended"][:m], snds["exact"][:m], a=0.05, b=0.18)
    out["seconds"] = round(time.time() - t0)
    lg(f"b4: {out}")
    (OUT / "build_b4.json").write_text(json.dumps(out, indent=1, default=float))
    return out


B5_GRID = [dict(t_on=t_on, fall=fall, t_off=t_off, gap_u=g, gap_p=2 * g)
           for t_on in (-0.045, -0.035, -0.025) for fall in (0.03, 0.06) for t_off in (0.0, 0.02) for g in (0.0, 0.04)]


_SV = {}


def _b5_job(task):
    st, ctl = task
    import build_game as G
    if st not in _SV:                         # each worker loads a stretch once (its folds settled: ~2 min)
        _SV[st] = m35(st)
    sv = _SV[st]
    if ctl is None:                           # the old render (already voicing), read the same way
        p, t0 = sv.render(None, None, 1)
        o = G.judge(sv, p=p, t0=t0, seeds=(1, 2))
    else:
        o = G.judge(sv, ctl, seeds=(1, 2))
    o.update(st=st, ctl=ctl)
    return o


def b5_check(workers=4):
    """B5's checks on mouth 35 (round 2's point): each of rung 2's stretches that starts from silence and fades (iː 11,
    14, 17: after the p and the t's) judged by its sound rendered from silence through its fade (build_game.judge,
    his background, two seeds), on a small grid of the start and fade controls (when the push starts against his
    run's start; the fall's length and its end; the folds parting over it); against the old game's forecast and the
    old render (already voicing). The middles must agree with the old forecast; the edges are what B5 is for."""
    import multiprocessing as mp
    import build_game as G
    t0 = time.time()
    sts = ("11", "14", "17")
    tasks = [(st, None) for st in sts] + [(st, c) for st in sts for c in B5_GRID]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_b5_job, tasks, chunksize=1)
    out = dict(note=b5_check.__doc__, stretches={})
    for st in sts:
        sv = m35(st)
        fc = G.forecast_chi2(sv)
        old = next(r for r in res if r["st"] == st and r["ctl"] is None)
        new = sorted([r for r in res if r["st"] == st and r["ctl"] is not None], key=lambda r: r["chi2"])
        b = new[0]
        out["stretches"][st] = dict(forecast={k: v for k, v in fc.items()}, old_render=old, best=b,
                                    grid=[dict(ctl=r["ctl"], chi2=r["chi2"], middle=r["middle"], edges=r["edges"])
                                          for r in new])
        lg(f"b5 {st}: forecast {fc['chi2']:.0f} (middle {fc['middle']:.0f}, edges {fc['edges']:.0f}); old render "
           f"{old['chi2']:.0f} ({old['middle']:.0f}, {old['edges']:.0f}); from silence, best {b['chi2']:.0f} "
           f"({b['middle']:.0f}, {b['edges']:.0f}) at {b['ctl']}; bound {b['bound']:.0f}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b5.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def b6_room(snr_min=10.0, bw=25.0):
    """B6, the room (model-free): a notch made by the room sits at one frequency in every sound. Each of his cycles'
    harmonics (Step 1, SNR >= snr_min dB) against the mean of its two neighbours (a second difference, dB), binned by
    the harmonic's frequency (bw Hz), in two pools: the ee's (stretches 8, 11, 14, 17 and their fades) and the sounds
    before them (0-7), whose tubes differ. A room notch is a trough at the same frequency in both pools; one of the
    ee's own tube only in the ee's. And his hiss (the ɕ, the p and t bursts), the same room's only continuous
    spectrum: its level per 47 Hz against the mean of the 300 Hz either side."""
    from scipy.signal import welch
    from prince_voice.onemouth import clip as C
    z = np.load(OUT / "step1_clip.npz", allow_pickle=True)
    t, f0, seg, amp, snr = z["t"], z["f"], z["seg"], z["amp"], z["snr_db"]
    edges = np.arange(1000.0, 8000.0 + bw, bw)
    pools = dict(ees=lambda sg: sg >= 8, before=lambda sg: (sg >= 0) & (sg <= 7))
    out = dict(note=b6_room.__doc__, bin_hz=bw, pools={})
    for name, sel in pools.items():
        fk, dk = [], []
        for i in np.where(sel(seg) & (f0 > 0))[0]:
            L = 20 * np.log10(np.maximum(amp[i], 1e-30))
            ok = (snr[i] >= snr_min) & (amp[i] > 0)
            for k in range(1, len(L) - 1):             # harmonic k+1 (index k), its neighbours both good
                if ok[k] and ok[k - 1] and ok[k + 1]:
                    fk.append((k + 1) * f0[i]); dk.append(L[k] - 0.5 * (L[k - 1] + L[k + 1]))
        fk, dk = np.array(fk), np.array(dk)
        j = np.digitize(fk, edges) - 1
        rows = []
        for b in range(len(edges) - 1):
            m = j == b
            if m.sum() >= 4:
                rows.append([float(edges[b] + bw / 2), int(m.sum()), float(dk[m].mean()), float(dk[m].std() / np.sqrt(m.sum()))])
        rows = np.array(rows)
        out["pools"][name] = dict(n_harmonics=int(len(fk)), cycles=int(np.sum(sel(seg) & (f0 > 0))),
                                  bins=rows.round(3).tolist())
    x, sr, _ = C.load()
    hiss = {}
    for nm, (a, b) in dict(ɕ=(1.02, 1.11), p=(1.47, 1.52), t1=(1.72, 1.76), t2=(2.04, 2.08), pause=(1.2, 1.4)).items():
        ff, P = welch(x[int(a * sr):int(b * sr)], sr, nperseg=int(sr / 47), noverlap=int(sr / 94))
        Ld = 10 * np.log10(P + 1e-30)
        rel = np.array([Ld[i] - np.mean(Ld[(np.abs(ff - ff[i]) <= 300) & (np.abs(ff - ff[i]) > 60)]) for i in range(len(ff))])
        m = (ff >= 1000) & (ff <= 8000)
        hiss[nm] = dict(f=ff[m].round(1).tolist(), rel_db=rel[m].round(2).tolist())
    out["hiss"] = hiss
    (OUT / "build_b6_room.json").write_text(json.dumps(out, indent=1))
    for name, d in out["pools"].items():
        r = np.array(d["bins"])
        lo = r[np.argsort(r[:, 2])[:6]]
        lg(f"b6 room, {name}: {d['n_harmonics']} harmonics in {d['cycles']} cycles; deepest bins "
           + ", ".join(f"{a:.0f} Hz {c:+.1f}±{e:.1f} dB (n {n:.0f})" for a, n, c, e in lo))
        near = r[(r[:, 0] > 2650) & (r[:, 0] < 3300)]
        lg("   2.65-3.3 kHz: " + ", ".join(f"{a:.0f}:{c:+.1f}" for a, n, c, e in near))
    for nm, d in hiss.items():
        ff, rel = np.array(d["f"]), np.array(d["rel_db"])
        m = (ff > 2650) & (ff < 3300)
        lg(f"b6 room, {nm} spectrum 2.65-3.3 kHz (re its neighbours): " + ", ".join(f"{a:.0f}:{c:+.1f}" for a, c in zip(ff[m], rel[m])))
    return out


B6_STS = ("8", "11", "14", "17", "3", "6", "1")
B6_PAIR = (2798.0, 70.0, 3119.0, 232.0)          # iː 8's free pair at mouth 35's size (the audit's C2)


def b6_variants():
    fz, bz, fp, bp = B6_PAIR
    return {"none": None, "iː 8's pair": B6_PAIR, "its notch alone": (fz, bz, fz, bp),
            "the pair x0.9": (0.9 * fz, bz, 0.9 * fp, bp), "the pair x1.1": (1.1 * fz, bz, 1.1 * fp, bp),
            "the notch x0.9": (0.9 * fz, bz, 0.9 * fz, bp), "the notch x1.1": (1.1 * fz, bz, 1.1 * fz, bp)}


def _c2(st):
    """The engine audit's C2 setting of stretch st (step8_engine_audit.sized at mouth 35's size): its Ceiling with the
    size and length held, and its stored best fit (the tube's curves and a smooth source free)."""
    import pickle
    import step8_engine_audit as A
    import step8_rungs as R
    c = pickle.loads((RAW / "his_r2_35_final.pkl").read_bytes())
    cl = R.Climber("his", [st])
    anat0 = np.asarray(c["z"][:8], float).copy()
    shape = cl.model.data[st]["shape"]
    tmpl = np.r_[np.zeros(8), cl.th.shapes[shape]["velum"]]
    if st in c["per"]:
        cl35 = R.Climber("his", R.RUNGS[1] + R.RUNGS[2])
        x0 = np.asarray(cl35.parts(c["z"], st)[1][:9], float)
        L = np.asarray(c["per"][st]["L"], float)
    else:
        x0 = tmpl
        L = -12.0 * np.log2(np.concatenate([f["k"] for f in cl.sound(anat0, st).frames]))
    C = A.Ceiling(cl, st, L, anat0, x0)
    for j in (0, 1):
        C.T.alo = C.T.alo.copy(); C.T.ahi = C.T.ahi.copy()
        C.T.alo[j] = anat0[j] - 1e-4; C.T.ahi[j] = anat0[j] + 1e-4
    d = json.loads((OUT / f"step8_engine_audit_sized_{st}_1.json").read_text())
    return C, np.asarray(d["runs"]["curves_smooth_source"]["q"], float), d


def _b6_pair_job(task):
    st, name, pz = task
    import step8_ee_audit as EA
    C, q0, d = _c2(st)
    if pz is not None:
        C.T.L = C.T.L + EA.pz_db(C.T.fk, *pz)
    fk = C.T.fk
    near = int(np.sum(np.abs(fk - B6_PAIR[0]) < 150))
    f = C.fit("D_all_curves", q0, max_nfev=60)
    return dict(st=st, name=name, pz=pz, chi2=f["chi2"], nfev=f["nfev"], n=len(C.T.y), harmonics_near_notch=near,
                by_band=C.band_misfit("D_all_curves", f["q"]), stored=d["runs"]["curves_smooth_source"]["best"])


def b6_pair(workers=4):
    """B6, the room (on the mouth): iː 8's free pair (and its notch alone), fixed, put into every other sound's C2 fit
    (mouth 35's size; the tube's curves and a smooth source refitted), against the same moved 10 % down and up. A
    room's notch helps every sound at its own frequency and not moved; the ee's own anatomy only the ee."""
    import multiprocessing as mp
    t0 = time.time()
    tasks = [(st, nm, pz) for st in B6_STS for nm, pz in b6_variants().items()]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_b6_pair_job, tasks, chunksize=1)
    out = dict(note=b6_pair.__doc__, pair=B6_PAIR, stretches={})
    for st in B6_STS:
        rows = {r["name"]: r for r in res if r["st"] == st}
        out["stretches"][st] = rows
        base = rows["none"]["chi2"]
        lg(f"b6 pair, {st} ({rows['none']['n']} values, {rows['none']['harmonics_near_notch']} within 150 Hz of "
           f"{B6_PAIR[0]:.0f}): " + ", ".join(f"{nm} {r['chi2'] - base:+.1f}" for nm, r in rows.items() if nm != "none")
           + f" (none {base:.1f}, stored {rows['none']['stored']:.1f})")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b6_pair.json").write_text(json.dumps(out, indent=1, default=float))
    return out


def H_closed(model, th, shape, stretches, closed):
    """model.H_shape's tube ('exact' form, as the ceiling fits use it) with closed side tubes [(host section, area cm2,
    length cm)] in real sizes, each joined at the end of its host section: a dead-end tube (the piriform fossae beside
    the larynx, a space under the tongue), its zero where it is a quarter wave long."""
    from prince_voice.onemouth import calc as K
    from prince_voice.onemouth import identify as I
    fs = np.unique(np.concatenate([model.freqs[s_] for s_ in stretches]))
    fr, fn = model.T[shape]
    Bd = I.build_tract(model.SC, fr, fn, fs, th, shape, model.grain, model.form)
    g = th.shared
    ends = np.cumsum(np.asarray(fr["lengths"], float)) * float(np.exp(g["scale"])) * float(np.exp(g.get("length", 0.0)))
    for host, a, l in closed:
        Bd.tube.kids.append((float(ends[int(host)]), K.Pipe(np.array([float(a)]), np.array([float(l)]), wall=None,
                                                            loss=Bd.tube.loss, lining=Bd.tube.lining, end="closed",
                                                            name=f"closed{int(host)}")))
    T = Bd.build()
    return fs, 20 * np.log10(np.abs(T.voiced()["H_tube"]) + 1e-30)


CL_LO = np.log([0.003, 0.1]); CL_HI = np.log([0.5, 4.0])


def _closed_ceiling(st, hosts):
    import step8_engine_audit as A
    C0, q0, d = _c2(st)

    class CeilingClosed(A.Ceiling):
        def layout(self, v):
            n, lo, hi = super().layout(v)
            return n + 2 * len(hosts), np.r_[lo, np.tile(CL_LO, len(hosts))], np.r_[hi, np.tile(CL_HI, len(hosts))]

        def resid(self, v, q):
            import step8_folds as S
            from prince_voice.onemouth import identify as I
            T = self.T
            n0 = T.layout(v)[0]
            b = np.exp(np.asarray(q[n0 + self.NSRC:], float)).reshape(len(hosts), 2)
            closed = [(h, *bb) for h, bb in zip(hosts, b)]
            snd = T.cl.sound(q[:8], T.st)
            cache, tube = {}, []
            for (xj, lev), f in zip(T.shapes(v, q[:n0]), T.frames):
                key = tuple(np.round(xj, 12))
                if key not in cache:
                    cache[key] = H_closed(T.cl.model, S.Sound.with_x(snd, xj), T.shape, [T.st], closed)
                fs, Hdb = cache[key]
                tube.append(np.interp(f["k"] * f["f0"], fs, Hdb) + lev)
            c = q[n0:n0 + self.NSRC]
            src = c[0] * self.u + c[1] * self.u ** 2 + c[2] * self.u ** 3 + c[3] * self.sv * self.u
            p = T.L + np.concatenate(tube) + I.mic_db(T.fk, snd.th.shared["mic_tilt"]) + src
            w = 1 / T.sw ** 2
            g = float(np.sum(w * (T.y - p)) / np.sum(w))
            return (p + g - T.y) / T.sw

        fit = A.CeilingBranch.fit
    C = CeilingClosed.__new__(CeilingClosed)
    C.__dict__.update(C0.__dict__)
    return C, q0, d


def _b6_closed_job(task):
    st, hosts, starts = task
    C, q0, d = _closed_ceiling(st, hosts)
    fits = []
    for st0 in starts:
        f = C.fit("D_all_curves", np.r_[q0, np.log(np.asarray(st0, float)).ravel()], max_nfev=60)
        n0 = len(q0)
        f["closed"] = np.exp(np.asarray(f["q"][n0:])).reshape(len(hosts), 2).tolist()
        f["start"] = st0
        f.pop("q")
        fits.append(f)
    return dict(st=st, hosts=list(hosts), fits=fits, stored=d["runs"]["curves_smooth_source"]["best"],
                stored_pair=d["runs"]["curves_smooth_source_one_pair"]["best"], n=len(C.T.y))


def b6_closed(workers=4):
    """B6, closed tubes: one dead-end tube (area and length free) beside the larynx (joined at section 4's end, as the
    audit's C3 joined its pocket) or under the tongue (section 34), in each sound's C2 fit (mouth 35's size; the
    tube's curves and a smooth source refitted), started a quarter wave from 2.8, 4.5 and 6.5 kHz. Against the C2 fit
    without it and with the free pair."""
    import multiprocessing as mp
    t0 = time.time()
    c_ = 35000.0
    starts = [[[0.05, c_ / (4 * f)]] for f in (2800.0, 4500.0, 6500.0)]
    tasks = [(st, (h,), starts) for h in (4, 34) for st in B6_STS]
    with mp.get_context("spawn").Pool(workers) as pool:
        res = pool.map(_b6_closed_job, tasks, chunksize=1)
    out = dict(note=b6_closed.__doc__, runs=res, seconds=round(time.time() - t0))
    (OUT / "build_b6_closed.json").write_text(json.dumps(out, indent=1, default=float))
    for r in res:
        b = min(r["fits"], key=lambda f: f["chi2"])
        a, l = b["closed"][0]
        lg(f"b6 closed, {r['st']} at section {r['hosts'][0]}: {b['chi2']:.1f} (without {r['stored']:.1f}, free pair "
           f"{r['stored_pair']:.1f}; {r['n']} values) with {a:.3f} cm2 x {l:.2f} cm (quarter wave {c_ / (4 * l):.0f} Hz)")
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
