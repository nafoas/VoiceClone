"""Checks of the missing parts as they are built (docs/ONE_MOUTH_BUILD.md). Each writes
analysis/onemouth/build_<name>.json.

    python scripts/onemouth/build_checks.py b1_identity     no paths, no cuts: the new loop gives the old numbers
    python scripts/onemouth/build_checks.py b3_open         a cut with nothing in it: the same sound as no cut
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


def lg(s):
    print(time.strftime("%H:%M", time.gmtime()), s, flush=True)


def m35(st="14"):
    import step8_rung_checks as RC
    return RC.survivor(str(RAW / f"his_r2_35_spec_{st}.pkl"))


def split_keys(sv, cuts, fs=FS, asp=False, nkey=None):
    import build_engine as E
    tube = sv.tube
    keys = tube.s_keys if nkey is None else np.linspace(0, 1, nkey)
    return [E.SplitTube(sv.snd.model, tube.th(s), sv.snd.shape, cuts, fs, asp=asp) for s in keys]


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
    """A cut with nothing in it (span 0), and an orifice lumping 1 or 3 open sections, against the uncut tube:
    mouth 35's 3rd ee (its narrowing at sections 33-36), warm, moving as in the game."""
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

    def go(cuts):
        tubes = split_keys(sv, cuts)
        r = E.run_split(x["M"], p_t, tubes, x["s_t"], sv.stiffs[0], x["n"], FS, x["zeta"], x["dx0"], sfac=x["sfac"],
                        state=sv.states0, kern_lung=kern[2])
        return r, E.sound(r, tubes, s_out, FS, 48000, tilt=tilt), tubes
    r0, p0, _ = go([])
    out = {}
    for name, cuts in (("open cut at 35", [E.Cut(35, 0)]), ("two open cuts, 20 and 35", [E.Cut(20, 0), E.Cut(35, 0)]),
                       ("orifice: section 35", [E.Cut(35, 1)]), ("orifice: sections 34-36", [E.Cut(34, 3)]),
                       ("orifice: the lips (39)", [E.Cut(39, 1)])):
        r, p, tubes = go(cuts)
        m = min(len(p0), len(p)); j = slice(int(0.02 * 48000), m)
        d = dict(flow_rel_rms_diff=float(np.sqrt(np.mean((r["U"] - r0["U"]) ** 2) / np.mean(r0["U"] ** 2))),
                 sound_rel_rms_diff=float(np.sqrt(np.mean((p[j] - p0[j]) ** 2) / np.mean(p0[j] ** 2))),
                 bands_db=band_db(p0[:m], p[:m]), lead_terms_dropped=float(max(np.abs(t.lead).max() for t in tubes)),
                 orifice_flow_vs_glottis=float(np.sqrt(np.mean(r["UJ"][0] ** 2) / np.mean(r["U"] ** 2))))
        out[name] = d
        lg(f"b3 {name}: {d}")
    out["seconds"] = round(time.time() - t0)
    (OUT / "build_b3_open.json").write_text(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    globals()[sys.argv[1]](*[float(a) for a in sys.argv[2:]])
