"""The audit before the mold (Da Boss 12-31): where the time and memory go in every path the mold will use.

Each piece timed on his ũ (D7's tube for it, the joint fit's anatomy), on one processor, nothing else running:
  kernels   the tube's echoes for the folds (S.kernels), the old tube and the smooth wide one, at 88.2 and 176.4 kHz
  calc      the tube's exact answer in frequency (Tract.voiced) at his harmonics and on a fine grid
  folds     the folds' run against the tube (step8_engine.run): warm 0.2 s and cold 0.8 s
  read      Step 1's pipeline on a rendered stretch
  codec     ffmpeg's AAC round trip (Step 6's)
Each with cProfile's top entries. Writes analysis/onemouth/mold_audit_times.json.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMBA_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import cProfile, io, json, pstats, resource, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"


def _prof(fn, n_top=12):
    pr = cProfile.Profile(); t = time.time(); pr.enable(); r = fn(); pr.disable(); dt = time.time() - t
    s = io.StringIO(); pstats.Stats(pr, stream=s).sort_stats("cumulative").print_stats(n_top)
    lines = [l for l in s.getvalue().splitlines() if l.strip() and ("(" in l or "ncalls" in l)][:n_top + 1]
    s2 = io.StringIO(); pstats.Stats(pr, stream=s2).sort_stats("tottime").print_stats(n_top)
    own = [l for l in s2.getvalue().splitlines() if l.strip() and ("(" in l or "ncalls" in l)][:n_top + 1]
    return r, dt, lines, own


def _peak():
    return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss // 1024


def _sound(st="6"):
    import step8_rungs as R
    import step8_folds as S
    d = json.loads((OUT / "build_b7_d7_g4_ee16.json").read_text())
    nd = d["need"][st]
    cl = R.Climber("his", [st])
    snd = cl.sound(np.asarray(nd["anat"], float), st)
    th = S.Sound.with_x(snd, np.asarray(nd["x9"], float))
    return cl, snd, th, nd


def kernels(tube="wide"):
    if tube == "old":
        os.environ["STEP8_GRAIN"] = "none"; os.environ["STEP8_WIDE_MODES"] = "1"
    import step8_folds as S
    from prince_voice.onemouth import identify as I
    cl, snd, th, nd = _sound()
    out = dict(tube=tube, grain=I.engine_grain(), modes=I.wide_modes())
    for fs in (88200.0, 176400.0):
        k, dt, cum, own = _prof(lambda: S.kernels(cl.model, th, snd.shape, fs))
        out[f"{int(fs)}"] = dict(seconds=round(dt, 2), peak_MB=_peak(), kernel_lengths=[int(np.size(a)) for a in k[:2]]
                                 if isinstance(k, (tuple, list)) else None, cumulative=cum, own=own)
        print(tube, fs, round(dt, 2), "s", flush=True)
    return out


def folds():
    import step8_folds as S
    import step8_engine as E
    cl, snd, th, nd = _sound()
    kern = S.kernels(cl.model, th, snd.shape, 88200.0)
    M = S.scaled_folds(1.0)
    stiff = float(S.stiff_start(cl.model, "6")[nd["frame"]])
    out = {}
    for name, dur, state in (("cold_0.8s", 0.8, None),):
        U, st = E.run(M, S.PS0, kern, stiff, 0.05, 88200.0, len(M["freqs"]), 0.06, 0.0)   # compile
        t = time.time(); U, st = E.run(M, S.PS0, kern, stiff, dur, 88200.0, len(M["freqs"]), 0.06, 0.0); dt = time.time() - t
        osc, f0 = E.osc_f0(U, 88200.0, 0.3)
        out[name] = dict(seconds=round(dt, 3), sings=bool(osc), f0=float(f0) if osc else None)
        t = time.time(); U2, st2 = E.run(M, S.PS0, kern, stiff, 0.2, 88200.0, len(M["freqs"]), 0.06, 0.0, state=st)
        out["warm_0.2s"] = dict(seconds=round(time.time() - t, 3))
    kern2 = S.kernels(cl.model, th, snd.shape, 176400.0)
    E.run(M, S.PS0, kern2, stiff, 0.02, 176400.0, len(M["freqs"]), 0.06, 0.0)
    t = time.time(); E.run(M, S.PS0, kern2, stiff, 0.2, 176400.0, len(M["freqs"]), 0.06, 0.0); out["cold_0.2s_176k"] = round(time.time() - t, 3)
    r, dt, cum, own = _prof(lambda: S.frame_flow(M, kern, S.PS0, stiff, 0.06, 0.0, None, float(nd["f0"]),
                                                 int(max(nd["k"])), 88200.0))
    out["frame_flow"] = dict(seconds=round(dt, 2), sings=r is not None, cumulative=cum, own=own)
    print(out["cold_0.8s"], out["warm_0.2s"], out["cold_0.2s_176k"], out["frame_flow"]["seconds"], flush=True)
    return out


def calc():
    from prince_voice.onemouth import identify as I
    cl, snd, th, nd = _sound()
    fr_, fn_ = cl.model.T[snd.shape]
    out = dict(grain=I.engine_grain(), modes=I.wide_modes())
    for name, f in (("harmonics", np.asarray(nd["k"], float) * nd["f0"]), ("grid_10Hz_to_24k", np.arange(10, 24000, 10.0))):
        def one():
            T = I.build_tract(cl.model.SC, fr_, fn_, f, th, snd.shape, I.engine_grain(), "exact")
            T.build()
            return T.voiced()
        one()                                       # warm (caches, compiles)
        r, dt, cum, own = _prof(one)
        out[name] = dict(n=len(f), seconds=round(dt, 3), peak_MB=_peak(), cumulative=cum, own=own)
        print(name, len(f), out[name]["seconds"], flush=True)
    return out


def read_and_codec():
    import step1_errorbars as S1
    import step6_measure as M6
    sr = 48000
    t = np.arange(int(0.6 * sr)) / sr
    y = sum(np.sin(2 * np.pi * 266.6 * k * t) / k for k in range(1, 40)) * (1 + 0.01 * np.random.default_rng(1).standard_normal(len(t)))
    y = np.r_[np.zeros(sr), y, np.zeros(int(0.3 * sr))]
    r, dt, cum, own = _prof(lambda: S1.pipeline(y, sr, pause=(0.05, 0.95), segs=[("ũ", 1.0, 1.6)]))
    out = dict(read=dict(seconds=round(dt, 2), audio_s=round(len(y) / sr, 2), cumulative=cum, own=own))
    t0 = time.time(); M6._codec_roundtrip(y, sr, "96k", "audit", channels=2); out["codec_96k"] = round(time.time() - t0, 2)
    print("read", out["read"]["seconds"], "codec", out["codec_96k"], flush=True)
    return out


def full(st="6"):
    """The full engine's whole path for one moving stretch, as the rung checks and A ran it: the survivor (each frame
    settled at 176.4 kHz on his pitch), the moving render, and Step 1's read."""
    import step8_rung_checks as RC
    import step8_engine_audit as A
    from prince_voice.onemouth import identify as I
    spec = str(A.RAW / f"his_r2_35_spec_{st}.pkl")
    out = dict(grain=I.engine_grain(), modes=I.wide_modes())
    sv, dt, cum, own = _prof(lambda: RC.survivor(spec), 18)
    out["survivor"] = dict(seconds=round(dt, 1), peak_MB=_peak(), cumulative=cum, own=own)
    print("survivor", round(dt, 1), flush=True)
    (p, t0), dt, cum, own = _prof(lambda: sv.render(None, None, 1), 18)
    out["render"] = dict(seconds=round(dt, 1), audio_s=round(len(p) / 48000, 3), peak_MB=_peak(), cumulative=cum, own=own)
    print("render", round(dt, 1), flush=True)
    a, b = sv.seg
    fr, dt, cum, own = _prof(lambda: A.read(p, t0, 301, a, b, 1.0), 10)
    out["read"] = dict(seconds=round(dt, 1), cumulative=cum, own=own)
    print("read", round(dt, 1), flush=True)
    return out


if __name__ == "__main__":
    what = sys.argv[1]
    res = globals()[what](*sys.argv[2:])
    p = OUT / "mold_audit_times.json"
    d = json.loads(p.read_text()) if p.exists() else {}
    d[what + ("_" + "_".join(sys.argv[2:]) if len(sys.argv) > 2 else "")] = res
    p.write_text(json.dumps(d, indent=1, default=str))
