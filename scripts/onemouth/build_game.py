"""B5 (docs/ONE_MOUTH_BUILD.md, Da Boss 12-28 "Build the missing parts"): the game judges a stretch by its sound
rendered in time, from silence through the voice's start, the stretch and its fade, read by Step 1's pipeline as his
clip was (his background added), instead of frame by frame from settled folds (the forecast, which starts already
voicing and never stops).

The mouth's controls for a stretch (CTL0's names): the push rising from nothing over `rise` s, starting `t_on` s after
his voiced run's start; falling to nothing over `fall` s, ending `t_off` s after the run's end; the stiffness x k_on at
the start (fading over tau_on s) and rising to x k_off over the fall; the rest gap opening over the fall by gap_u cm
(the whole fold) and gap_p cm (its back end). Everything else is the stretch's mouth as the game has it (its anatomy,
folds, tube and movement, its frames' pitch).

    judge(sv, ctl): the stretch's frames (his model frames) read from the render against his, in his widened bars,
    one level fitted (all frames, the middles, the edges within 20 ms of the stretch's ends), and Step 6.3's start
    and stop measures of the run against his.
"""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SR = 48000
FS = 176400.0
CTL0 = dict(t_on=-0.004, rise=0.04, t_off=0.0, fall=0.10, k_on=2.0, tau_on=0.025, k_off=1.0, gap_u=0.0, gap_p=0.0)
PRE, POST = 0.08, 0.06        # silence rendered before the push starts and after the run's end


def his_run(st):
    """His voiced run (Step 1) holding stretch st, and its Step 6.3 start and stop measures."""
    from prince_voice.onemouth import clip as C
    a, b = C.SEGMENTS[int(st)][1:]
    runs = json.loads((OUT / "step6_shape.json").read_text())["starts_stops"]["runs"]
    r = next(r for r in runs if r["start_s"] <= a + 0.02 and r["end_s"] >= b - 0.02)
    return r


def paths(sv, ctl, fs=FS):
    """The render's time line (his clip's times), the push, stiffness and gap paths and the movement's progress."""
    import step8_folds as S
    import step8_moving_render as MR
    c = dict(CTL0, **(ctl or {}))
    run = his_run(sv.st)
    ra, rb = float(run["start_s"]), float(run["end_s"])
    t_up = ra + c["t_on"]; t_dn = rb + c["t_off"]
    t_a = t_up - PRE; t_b = t_dn + POST
    n = int((t_b - t_a) * fs)
    t = t_a + np.arange(n) / fs
    tf = np.array([f["t"] for f in sv.frames])
    F = sv.F
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    up = np.clip((t - t_up) / c["rise"], 0, 1)
    fall = np.clip((t - (t_dn - c["fall"])) / c["fall"], 0, 1)
    kick = getattr(sv, "kick", 1.0)
    env = up * (1 - fall) * (1 + (kick - 1) * np.exp(-np.maximum(t - t_up, 0) / 0.04))
    sfac = np.exp(np.interp(t, tf, np.log(sv.stiffs))) / sv.stiffs[0]
    sfac = sfac * (1 + (c["k_on"] - 1) * np.exp(-np.maximum(t - t_up, 0) / c["tau_on"])) * (1 + (c["k_off"] - 1) * fall)
    s_t = MR.progress(t, tf)
    ps_t = S.PS0 * push * np.exp(sv.tube.log_push(s_t)) * env
    dxu = dx0 + c["gap_u"] * fall
    dxp = c["gap_p"] * fall if c["gap_p"] else None
    return dict(t=t, n=n, s_t=s_t, ps_t=ps_t, sfac=sfac, dxu=dxu, dxp=dxp, s_f=s_f, zeta=zeta, run=run, tf=tf, ctl=c)


def render(sv, ctl=None, fs=FS, ls=None):
    """The stretch rendered from silence (the new engine, the tube uncut; ls: its kernels by least squares). Returns
    the sound at 48 kHz and the time of its first sample in his clip."""
    import build_engine as E
    import step8_folds as S
    import step8_moving_render as MR
    P = paths(sv, ctl, fs)
    M = S.scale_folds(S.folds_base(), P["s_f"])
    tube = sv.tube
    tubes = [E.SplitTube(sv.snd.model, tube.th(s), sv.snd.shape, [], fs, asp=False, ls=ls) for s in tube.s_keys]
    r = E.run_split(M, P["ps_t"], tubes, P["s_t"], sv.stiffs[0], P["n"], fs, P["zeta"], P["dxu"], dxp=P["dxp"],
                    sfac=P["sfac"], state=None, kern_lung=sv.kern(fs)[2])
    t_out = P["t"][0] + np.arange(int(round(P["n"] * SR / fs))) / SR
    p = E.sound(r, tubes, MR.progress(t_out, P["tf"]), fs, SR, tilt=sv.snd.th.shared.get("mic_tilt", 0.0))
    return p, float(P["t"][0]), P


def read(p, t0, seg, seed, background=1.0):
    """The render read as his clip was (step8_engine_audit.read: his background, the level of his over the stretch),
    returning Step 1's frames in his clip's times and the whole voiced run's (for Step 6.3's rules)."""
    import step1_errorbars as S1
    import step8_irregular as I
    lead, tail = 1.0, 0.30
    nl, nt = int(lead * SR), int(tail * SR)
    nz, x, sr0 = I.background(nl + len(p) + nt, SR, seed)
    y = np.r_[np.zeros(nl), p, np.zeros(nt)]
    a, b = seg
    ia, ib = nl + int((a - t0) * SR), nl + int((b - t0) * SR)
    y *= I.his_level(x, sr0, (a, b)) / np.sqrt(np.mean(y[ia:ib] ** 2))
    res = S1.pipeline(y + background * nz, SR, pause=(0.05, lead - 0.05), segs=[("ũ", lead, lead + len(p) / SR)])
    for f in res["frames"]:
        f["t_his"] = f["t"] - lead + t0
    return res, lead


def judge(sv, ctl=None, seeds=(1, 2), ls=None, p=None, t0=None):
    """The stretch's frames and its run's starts and stops, from the render read with his background (each seed's
    background; the levels averaged over seeds)."""
    import step8_engine_audit as A
    from prince_voice.onemouth import clip as C
    from step7_game_lf import bound
    if p is None:
        p, t0, P = render(sv, ctl, ls=ls)
        run = P["run"]
    else:
        run = his_run(sv.st)
    seg = tuple(C.SEGMENTS[int(sv.st)][1:])
    snd = sv.snd
    Ls, rules, dts = [], [], []
    for sd in seeds:
        res, lead = read(p, t0, seg, sd + 300)
        tfr = np.array([f["t_his"] for f in res["frames"]])
        L = []
        for m in sv.frames:
            j = int(np.argmin(np.abs(tfr - m["t"])))
            g = np.asarray(res["frames"][j]["amp"]); k = np.asarray(m["k"])
            amp = np.where(k <= len(g), g[np.minimum(k, len(g)) - 1], np.nan)
            L.append(20 * np.log10(np.maximum(amp, 1e-30))); dts.append(float(1000 * abs(tfr[j] - m["t"])))
        Ls.append(np.concatenate(L))
        if res["runs"]:
            rr = max(res["runs"], key=len)
            o = A.step6_rules(A._levels(res["frames"]), float(rr[0]), float(rr[-1]))
            o["run_ms"] = 1000 * float(rr[-1] - rr[0])
            o["run_start_his_s"] = float(rr[0]) - lead + t0
            rules.append(o)
    Lm = np.nanmean(np.array(Ls), 0)
    sig = snd.sig_w
    d = Lm - snd.y
    ok = np.isfinite(d)
    w = 1 / sig ** 2
    g = float(np.sum((w * d)[ok]) / np.sum(w[ok]))
    z = np.where(ok, (d - g) / sig, 0.0)
    nk = [len(f["k"]) for f in sv.frames]
    fid = np.repeat(np.arange(len(nk)), nk)
    a, b = seg
    edge = np.array([(f["t"] - a) < 0.02 or (b - f["t"]) < 0.02 for f in sv.frames])[fid]
    n = len(z)
    out = dict(chi2=float(z @ z), middle=float(z[~edge] @ z[~edge]), edges=float(z[edge] @ z[edge]), n=n,
               n_edges=int(edge.sum()), bound=float(bound(n)), missing=int(np.sum(~ok)), frame_match_ms=max(dts),
               per_frame=[round(float(z[fid == j] @ z[fid == j]), 1) for j in range(len(nk))])
    his = run
    out["his_run"] = dict(start_s=his["start_s"], end_s=his["end_s"], onset=his["onset"], offset=his["offset"])
    out["render_run"] = rules
    return out


def forecast_chi2(sv):
    """The old game's score of the stretch (its frame-by-frame forecast), split the same way."""
    from prince_voice.onemouth import clip as C
    snd = sv.snd
    r0, _ = snd.resid(sv.L, sv.x)
    nk = [len(f["k"]) for f in sv.frames]
    fid = np.repeat(np.arange(len(nk)), nk)
    a, b = C.SEGMENTS[int(sv.st)][1:]
    edge = np.array([(f["t"] - a) < 0.02 or (b - f["t"]) < 0.02 for f in sv.frames])[fid]
    return dict(chi2=float(r0 @ r0), middle=float(r0[~edge] @ r0[~edge]), edges=float(r0[edge] @ r0[edge]),
                per_frame=[round(float(r0[fid == j] @ r0[fid == j]), 1) for j in range(len(nk))])
