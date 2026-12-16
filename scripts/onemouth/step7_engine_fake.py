"""WORKPLAN Step 7.1 (made by the engine), 7.6 (the margin) and the error bars' honesty: a fake recording of his
phrase made by the ENGINE, measured by Step 1's own pipeline, then read back by the calculator.

The fake (a known mouth saying his voiced stretches):
  - the mouth: the stopped model at size x1 (Step 2's 176.4 kHz engine, 40 sections; noise and turbulence off),
    each sound in its own shape (the template's), set up exactly as Step 5 checked it;
  - the pulse: an LF flow (Fant's Rd) per stretch, at the Rd and relative level step7_identify fitted to his clip,
    one pulse per period of HIS OWN glottal closure times (Step 1's marks: his timing, pitch track and jitter),
    plus 0.25 dB of random shimmer per cycle (Step 6's fake);
  - his voiced stretches only (nː ã n ɐ˞ ɹ m ũ n iː and the three later iː's), each made by the engine on its own
    and joined to the next with a 20 ms crossfade (his joins take 9-42 ms); the hiss, bursts and fades are silent;
  - his clip's level, then background noise with his pause's spectrum and level (as Step 6's fakes);
  - no room and no codec (Step 7.5 tests those separately).
Then Step 1's pipeline measures it exactly as it measured his clip (marks, frames, harmonics, error bars from the
cycle-to-cycle variation and the pause).

The read-back: the calculator in the engine's own form (Step 5: the engine's baffle, wall stiffening and time steps,
checked to match it) with the true mouth and each stretch's pulse and level fitted. If the error bars are honest,
the misfit per value is ~1 and ~0.3 % of values fall beyond 3 bars; the margin rule (7.6) must keep the true mouth.
Then the mouth is fitted from the truth: does the engine-made, pipeline-measured fake give back the true mouth?

    python scripts/onemouth/step7_engine_fake.py make     -> out/onemouth/step7_fake_engine.wav (scratch)
    python scripts/onemouth/step7_engine_fake.py measure  -> out/onemouth/step7_fake_engine.npz
    python scripts/onemouth/step7_engine_fake.py read     -> analysis/onemouth/step7_engine_fake.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
os.environ.setdefault("VTL_LIB", str(ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
WAV = SCR / "step7_fake_engine.wav"
NPZ = SCR / "step7_fake_engine.npz"
PARTS = SCR / "step7_fake_engine_parts.npz"
# the recording chain on the same fake (Step 6): rooms (time domain, on his voice only) and AAC (both channels, the
# whole recording), as his clip may have had
VARIANTS = {"room20": dict(room=20.0), "room15": dict(room=15.0), "codec96": dict(codec="96k"),
            "codec64": dict(codec="64k"), "room15_codec64": dict(room=15.0, codec="64k")}


def _paths(variant=None):
    if not variant:
        return WAV, NPZ
    return SCR / f"step7_fake_engine_{variant}.wav", SCR / f"step7_fake_engine_{variant}.npz"


def chain(variant):
    """The fake through a room and/or a codec (our own fake only; ffmpeg as in Step 6)."""
    import soundfile as sf
    from scipy import signal
    import step6_measure as S6
    import step7_confounds as CF
    P = np.load(PARTS); y, nz, sr = P["y"], P["nz"], int(P["sr"])
    v = VARIANTS[variant]
    if "room" in v:
        y = signal.fftconvolve(y, CF.room_ir(sr, v["room"], 0.3, seed=107))[:len(y)]
    x = y + nz
    if "codec" in v:
        x, lag = S6._codec_roundtrip(x, sr, v["codec"], f"step7_{variant}", channels=2)
    sf.write(_paths(variant)[0], x.astype(np.float32), sr, subtype="FLOAT")
    print(f"{variant}: written", flush=True)
XFADE = 0.020
PAD = 0.030


def _truth_pulses():
    """The truth's pulse per stretch (Rd, level), as step7_identify fits it at the engine's 40 sections."""
    import step7_identify as S7
    model, th = S7.setup(grain=None, form="engine")
    fits = S7.fit_pulses(model, th)
    return {st: dict(Rd=v["Rd"], gain=th.stretches[st]["gain"]) for st, v in fits.items()}


def lf_flow_shape(Rd, N=8192):
    """One period of the LF flow (T0 = 1), from the derivative (zero net change over the period), peak 1."""
    from prince_voice.onemouth import identify as I
    E = I.lf_derivative(Rd, N)
    u = np.cumsum(E) / N
    u = u - u.min()
    return u / u.max()


def make(seed=1):
    import soundfile as sf
    from scipy import signal
    from prince_voice.onemouth import clip as C
    import step1_errorbars as S1
    import step4_calc as SC
    import step5_engine as S5
    import step7_identify as S7
    t0 = time.time()
    x, sr, _ = C.load()
    real = S1.pipeline(x, sr)                      # his closure times (Step 1's marks), once
    print(f"his marks: {len(real['runs'])} runs, {time.time() - t0:.0f} s", flush=True)
    pulses = _truth_pulses()
    print("pulses:", json.dumps(pulses), flush=True)
    sm = SC.stopped_model(); B, D = sm["B"], sm["D"]
    sounds = {lab: (fr, fn) for lab, fr, fn in sm["sounds"]}
    V = B.V; ESR, STEP = V.SR, V.STEP
    rng = np.random.default_rng(seed)
    gci = np.concatenate([np.asarray(r, float) for r in real["runs"]])
    run_id = np.concatenate([np.full(len(r), i) for i, r in enumerate(real["runs"])])
    shim = 10 ** (rng.normal(0, 0.25, len(gci)) / 20)
    g_mean = np.mean([p["gain"] for p in pulses.values()])
    n_out = len(x)
    y = np.zeros(n_out)
    segs = C.SEGMENTS
    used = sorted(int(s) for s in pulses)
    checks = {}
    for si in used:
        lab, a, b = segs[si]
        shape = S7.SHAPE_OF[si]
        fr, fn_t = sounds[shape]
        V_, fn = S5._setup(sm["full"][shape], B, D, fr)
        checks[shape] = float(max(np.max(np.abs(np.asarray(fn["nose_area"]) - np.asarray(fn_t["nose_area"]))),
                                  np.max(np.abs(np.asarray(fn["nose_len"]) - np.asarray(fn_t["nose_len"])))))
        prev_join = si - 1 in used and segs[si - 1][2] == a       # joined to the sound before (no gap)
        next_join = si + 1 in used and segs[si + 1][1] == b
        ta = a - (PAD if prev_join else 0.0); tb = b + (PAD if next_join else 0.0)
        # his periods overlapping [ta, tb], within one run
        k = np.where((gci[:-1] < tb) & (gci[1:] > ta) & (run_id[:-1] == run_id[1:]))[0]
        if len(k) == 0:
            continue
        t_start = gci[k[0]]; t_end = gci[k[-1] + 1]
        nfr = int(np.ceil((t_end - t_start + 0.03) * ESR / STEP)) + 1
        n = (nfr - 1) * STEP
        tt = t_start + np.arange(n) / ESR
        flow = np.zeros(n)
        u = lf_flow_shape(pulses[str(si)]["Rd"])
        amp = 200.0 * 10 ** ((pulses[str(si)]["gain"] - g_mean) / 20)
        for j in k:
            m = (tt >= gci[j]) & (tt < gci[j + 1])
            ph = (tt[m] - gci[j]) / (gci[j + 1] - gci[j])
            flow[m] = amp * shim[j] * np.interp(ph, np.linspace(0, 1, len(u), endpoint=False), u)
        out = V.synth_flow([fr] * nfr, flow)
        # to 48 kHz on his clip's time axis
        o48 = signal.resample_poly(out, 40, 147)
        t48 = t_start + np.arange(len(o48)) / sr
        # the stretch's weight: 1 inside, raised-cosine crossfades at joins, its own start and end where it is alone
        w = np.ones(len(t48))
        if prev_join:
            w *= np.clip(0.5 - 0.5 * np.cos(np.pi * np.clip((t48 - (a - XFADE / 2)) / XFADE, 0, 1)), 0, 1)
        else:
            w *= (t48 >= t_start)
        if next_join:
            w *= np.clip(0.5 + 0.5 * np.cos(np.pi * np.clip((t48 - (b - XFADE / 2)) / XFADE, 0, 1)), 0, 1)
        else:   # alone at its end: the voice stops at the stretch's end, the tube rings out (10 ms)
            w *= np.clip(0.5 + 0.5 * np.cos(np.pi * np.clip((t48 - b) / 0.010, 0, 1)), 0, 1)
        i0 = int(round(t_start * sr))
        nn = min(len(o48), n_out - i0)
        y[i0:i0 + nn] += (o48 * w)[:nn]
        print(f"  {si} {lab} ({shape}): {len(k)} periods, Rd {pulses[str(si)]['Rd']}, {time.time() - t0:.0f} s",
              flush=True)
    # his level over his voiced stretches, then his background
    vm = np.zeros(n_out, bool)
    for si in used:
        vm[int(segs[si][1] * sr):int(segs[si][2] * sr)] = True
    y *= np.sqrt(np.mean(x[vm] ** 2)) / np.sqrt(np.mean(y[vm] ** 2))
    pz = x[int(C.PAUSE[0] * sr):int(C.PAUSE[1] * sr)]
    f_w, P = signal.welch(pz, sr, nperseg=1024)
    Wf = np.fft.rfft(rng.normal(0, 1, n_out)); frq = np.fft.rfftfreq(n_out, 1 / sr)
    nz = np.fft.irfft(Wf * np.sqrt(np.interp(frq, f_w, P)), n_out)
    nz *= np.sqrt(np.mean(pz ** 2)) / np.sqrt(np.mean(nz ** 2))
    SCR.mkdir(parents=True, exist_ok=True)
    sf.write(WAV, (y + nz).astype(np.float32), sr, subtype="FLOAT")
    np.savez_compressed(PARTS, y=y, nz=nz, sr=sr)
    json.dump(dict(pulses=pulses, nose_check_max_diff=checks, seconds=round(time.time() - t0)),
              open(SCR / "step7_fake_engine_make.json", "w"), indent=1, ensure_ascii=False)
    print(f"made {WAV} in {time.time() - t0:.0f} s; nose check {checks}", flush=True)


def measure(variant=None):
    import soundfile as sf
    import step1_errorbars as S1
    t0 = time.time()
    wav, npz = _paths(variant)
    y, sr = sf.read(wav)
    res = S1.pipeline(y, sr)
    fr = res["frames"]
    np.savez_compressed(npz, t=np.array([f["t"] for f in fr]), f=np.array([f["f"] for f in fr]),
                        seg=np.array(res["seg_of"]),
                        amp=np.array([np.pad(f["amp"], (0, 40 - f["K"])) for f in fr]),
                        sig_db=np.array([np.pad(f["sig_db"], (0, 40 - f["K"]), constant_values=np.nan) for f in fr]),
                        floor=np.array([np.pad(f["floor"], (0, 40 - f["K"]), constant_values=True) for f in fr]),
                        snr_db=np.array([np.pad(f["snr_db"], (0, 40 - f["K"]), constant_values=np.nan) for f in fr]),
                        K=np.array([f["K"] for f in fr]))
    print(f"measured {len(fr)} frames in {time.time() - t0:.0f} s", flush=True)


def read(edge_s=0.0, variant=None):
    from scipy.optimize import least_squares
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    import step7_multistart as MS
    t0 = time.time()
    mk = json.load(open(SCR / "step7_fake_engine_make.json"))
    z = dict(np.load(_paths(variant)[1]))
    zh = np.load(OUT / "step1_clip.npz")
    out = dict(made=mk)
    # the fake's error bars against his (same frames' harmonics, median per segment)
    out["error_bars_median_db"] = {}
    for si in sorted(S7.SHAPE_OF):
        a = z["sig_db"][z["seg"] == si]; b = zh["sig_db"][zh["seg"] == si]
        fa = z["floor"][z["seg"] == si]; fb = zh["floor"][zh["seg"] == si]
        out["error_bars_median_db"][str(si)] = dict(fake=float(np.nanmedian(np.where(fa, np.nan, a))),
                                                    his=float(np.nanmedian(np.where(fb, np.nan, b))),
                                                    frames_fake=int(np.sum(z["seg"] == si)),
                                                    frames_his=int(np.sum(zh["seg"] == si)))
    model, th = S7.setup(grain=None, z=z, form="engine", edge_s=edge_s)
    out["edge_s"] = edge_s
    for st, p in mk["pulses"].items():
        if st in th.stretches:
            th.stretches[st] = dict(Rd=p["Rd"], gain=0.0)
    MS.set_gains(model, th)                        # the truth: the template mouth, the true pulses, levels matched
    order = list(model.data)
    obs = model.observed()
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])

    def resid_of(t):
        P = model.predict(t)
        return (np.concatenate([P[s] for s in order]) - y) / sig
    r = resid_of(th)
    offs = np.cumsum([0] + [len(obs[s][0]) for s in order])
    out["truth"] = dict(values=int(len(r)), chi2=float(r @ r), chi2_per_value=float(r @ r / len(r)),
                        beyond_3_bars_pct=float(100 * np.mean(np.abs(r) > 3)),
                        beyond_3_bars_expected_pct=0.27,
                        by_stretch={s: dict(values=int(offs[i + 1] - offs[i]),
                                            chi2_per_value=float(np.mean(r[offs[i]:offs[i + 1]] ** 2)),
                                            beyond_3_pct=float(100 * np.mean(np.abs(r[offs[i]:offs[i + 1]]) > 3)),
                                            mean_resid_bars=float(np.mean(r[offs[i]:offs[i + 1]])))
                                    for i, s in enumerate(order)})
    # by band: where the misfit sits
    fk = np.concatenate([np.concatenate([fr["k"] * fr["f0"] for fr in model.data[s]["frames"]]) for s in order])
    out["truth"]["by_band"] = {f"{a}-{b}": dict(values=int(np.sum((fk >= a) & (fk < b))),
                                                chi2_per_value=float(np.mean(r[(fk >= a) & (fk < b)] ** 2)),
                                                mean_resid_bars=float(np.mean(r[(fk >= a) & (fk < b)])))
                               for a, b in ((0, 1000), (1000, 2000), (2000, 4000), (4000, 8001))}
    # the true pulse's Rd refitted too (the pipeline may see the pulse differently)
    th2 = th.copy()
    S7.fit_pulses(model, th2)
    r2 = resid_of(th2)
    out["truth_Rd_refit"] = dict(chi2=float(r2 @ r2), chi2_per_value=float(r2 @ r2 / len(r2)),
                                 Rd={s: [mk["pulses"][s]["Rd"], th2.stretches[s]["Rd"]] for s in order})
    # the mouth fitted from the truth
    names = I.param_names(th)
    lo, hi = MS._vec_bounds(I, th, names)
    thf, sol, c0 = MS.fit_from(I, model, th, y, sig, th, names, lo, hi, max_nfev=200)
    J, *_ = I.jacobian(model, th, names)
    cr = dict(zip(names, I.fisher_summary(J, names)["cr"]))
    dx = {n: thf.get(n) - th.get(n) for n in names}
    zc = np.array([dx[n] / cr[n] for n in names if n.startswith("c:")])
    out["fit"] = dict(chi2=float(sol.fun @ sol.fun), nfev=int(sol.nfev),
                      size_pct=float(100 * (np.exp(thf.shared["scale"]) - 1)),
                      size_cr_pct=float(100 * cr["g:scale"]),
                      shared={k: dict(shift=float(dx["g:" + k]), cr=float(cr["g:" + k]),
                                      z=float(dx["g:" + k] / cr["g:" + k])) for k in I.SHARED},
                      width_unknowns_beyond_3_bars=int(np.sum(np.abs(zc) > 3)), width_unknowns=int(len(zc)),
                      width_shift_db={sh: [round(8.686 * dx[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)]
                                      for sh in th.shapes},
                      width_cr_db={sh: [round(8.686 * cr[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)]
                                   for sh in th.shapes})
    out["seconds"] = round(time.time() - t0)
    path = OUT / "step7_engine_fake.json"
    allr = json.load(open(path)) if path.exists() else {}
    if "edge_s" not in allr.get("all_frames", {}) and "truth" in allr:      # the first run's file (all frames)
        allr = {"all_frames": allr}
    key = "all_frames" if edge_s == 0 else f"away_from_joins_{int(round(edge_s * 1000))}ms"
    allr[key if not variant else f"{variant}_{key}"] = out
    json.dump(allr, open(path, "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: out[k] for k in ("truth_Rd_refit",)}, ensure_ascii=False)[:600])
    print(json.dumps({k: v for k, v in out["truth"].items() if k != "by_stretch"}, ensure_ascii=False))
    print(json.dumps({k: v for k, v in out["fit"].items() if k not in ("width_shift_db", "width_cr_db")},
                     ensure_ascii=False))


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(float(sys.argv[2]) if len(sys.argv) > 2 else 0.0, sys.argv[3] if len(sys.argv) > 3 else None)
    elif sys.argv[1] == "measure":
        measure(sys.argv[2] if len(sys.argv) > 2 else None)
    elif sys.argv[1] == "chain":
        chain(sys.argv[2])
    else:
        make()
