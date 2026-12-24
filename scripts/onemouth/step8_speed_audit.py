"""The speed audit's measurements (Da Boss 12-24: "Do a full code audit and bring back any bottlenecks, redundancies,
or anything that could be costing time. I don't want reduced detail"): docs/ONE_MOUTH_SPEED.md.

On round 1's best still fit (mouth 18, its saved vibration), one processor, nothing else running:
  1. one 0.2 s warm run of the folds: the current loop against fold_loop_fast.run_fast (identical to the last bit?);
  2. the measuring after each run (osc check, precise pitch, harmonics);
  3. a moving sound's 17 slope columns at 88.2 kHz: fold runs per frame (pitch corrections) and seconds;
  4. a tube kernel build (seconds), and one flow at each rate (runs per frame).

    python scripts/onemouth/step8_speed_audit.py
"""
import json
import os
import pickle
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
RAW = ROOT / "out/onemouth"


def best(f, k=3):
    ts = []
    for _ in range(k):
        t0 = time.time(); out = f(); ts.append(time.time() - t0)
    return min(ts), out


def main():
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    import step7_fast_full as FFP
    import step7_folds_fisher as FF
    import fold_loop_fast as FL
    from prince_voice.onemouth import folds as F
    from step7_game_lf import SH
    out = {}
    mh, th = G._model("his")
    cid = 18
    raw = json.loads((RAW / f"step8_game_raw/his_{cid}.json").read_text()); sr = raw["search"]
    st = pickle.loads((RAW / f"step8_game_raw/his_{cid}_states.pkl").read_bytes())
    t = th.copy()
    for k, v in zip(SH, raw["anat"]):
        t.shared[k] = float(v)
    snd = S.Sound(mh, t, G.ST, S.widened(mh, G.ST), S.stiff_start(mh, G.ST))
    x, Fv = np.array(sr["x"]), np.array(sr["F"])
    M = S.scale_folds(S.folds_base(), float(np.exp(Fv[0])))
    fs = S.FS_SEARCH
    tk, kern = best(lambda: S.kernels(mh, snd.with_x(x), snd.shape, fs))
    out["kernel_build_s_88k"] = tk
    state, stiff = st[0][0], st[0][1]
    sel = np.argsort(M["freqs"])[:len(M["freqs"])]
    fl = dict(F.FLOW); fa = np.array([fl["k_l"], fl["k_ex"], fl["t_visc"], fl["ks"]])
    w2 = stiff * (2 * np.pi * M["freqs"][sel]) ** 2
    ps = S.PS0 * float(np.exp(Fv[1])); zeta = float(np.exp(Fv[3])); dx0 = float(Fv[2])
    n = int(0.2 * fs)
    inc = np.full(n, float(np.sum(kern["tl"])) * ps)
    PX = np.ascontiguousarray(M["PhiX"][:, :, sel]); PZ = np.ascontiguousarray(M["PhiZ"][:, :, sel])
    Fg = np.ascontiguousarray(M["Fgrid"][sel]); ft = np.ascontiguousarray(M["ftop"][sel])

    def orig():
        q = state[0].copy(); qd = state[1].copy(); U = np.zeros(n)
        FFP._run(n, 1.0 / fs, w2, zeta, PX, PZ, Fg, ft, M["gx"] + dx0, M["gz"], M["w"], M["g"]["kc"], inc, kern["ru"],
                 kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U)
        return U, q
    PXt, PZt, FgT, ns, K_ = FL.layout(M, sel)

    def fast():
        q = state[0].copy(); qd = state[1].copy(); U = np.zeros(n)
        FL.run_fast(n, 1.0 / fs, w2, zeta, PXt, PZt, FgT, ft, M["gx"] + dx0, M["gz"], M["w"], M["g"]["kc"], inc,
                    kern["ru"], kern["rd"], kern["Ze"], kern["Zs"], fa, q, qd, U, ns, K_)
        return U, q
    orig(); fast()
    t0, (U0, q0) = best(orig); t1, (U1, q1) = best(fast)
    out["run_0p2s_88k"] = dict(current_s=t0, fast_s=t1, speedup=t0 / t1,
                               identical_to_last_bit=bool(np.array_equal(U0, U1) and np.array_equal(q0, q1)))
    print("1.", out["run_0p2s_88k"], flush=True)
    tm, m = best(lambda: F.measures(dict(U=U0, g=np.zeros((len(U0), 2)), fs=fs), tail=0.1))
    tf, f0 = best(lambda: FF.precise_f0(U0, fs, m["f0"], tail=0.1))
    ta, _ = best(lambda: FF._amps(U0, fs, f0, 20, tail=0.1))
    out["measuring_per_run_s_88k"] = dict(measures=tm, precise_f0=tf, amps=ta, total=tm + tf + ta)
    print("2.", out["measuring_per_run_s_88k"], flush=True)
    for fsx in (S.FS_SEARCH, S.FS_JUDGE):
        snd.runs = 0; t0 = time.time(); snd.flow(x, Fv, fsx, keep=False, start=st)
        out[f"flow_from_saved_state_{int(fsx)}"] = dict(seconds=time.time() - t0, runs_per_frame=snd.runs / 7)
    print("4.", {k: v for k, v in out.items() if k.startswith("flow") or k.startswith("kernel")}, flush=True)
    ms = MV.sound("his", raw["anat"], ("push", "lips", "tongue", "velum"))
    xm = np.r_[x, 0.05, 0.1, -0.1, 0.02]
    r0 = ms.flow(xm, Fv, fs, keep=False, start=st)
    steps = np.r_[S.F_STEP_FINE, ms.x_step]; z0 = np.r_[Fv, xm]
    runs, secs = [], []
    for j in range(len(z0)):
        z = z0.copy(); z[j] += steps[j]
        ms.runs = 0; t0 = time.time()
        ms.flow(z[4:], z[:4], fs, keep=False, start=r0[1])
        secs.append(time.time() - t0); runs.append(ms.runs / 7)
    out["moving_slope_columns_88k"] = dict(runs_per_frame=runs, seconds=secs, total_s=float(sum(secs)))
    print("3.", out["moving_slope_columns_88k"], flush=True)
    (ROOT / "analysis/onemouth/step8_speed_audit.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
