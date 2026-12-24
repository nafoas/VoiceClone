"""How much the game's measure loses by reading each frame re its own first harmonic (found 12-24 by the moving
render's check): the same fitted points, read both ways at the judge's rate, from their own saved vibrations.

  re H1      : the game's measure (step8_folds.frame_flow): each frame's flow harmonics in dB re its own first, one
               overall level for the ũ;
  absolute   : each frame's flow harmonics in dB of the flow itself (the folds' loudness from frame to frame kept),
               one overall level for the ũ (the recording's gain).

Both from one run of the folds per point (the same vibration). No point is refitted: this says how far each point
is under the other measure, not where that measure's best would be.

    python scripts/onemouth/step8_loudness.py
"""
import json
import os
import pickle
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
RAW = ROOT / "out/onemouth"


def frame_flow_both(M, kern, ps, stiff, zeta, dx0, state, target, K, fs, warm=0.2, cold=0.8):
    """step8_folds.frame_flow, returning also the first harmonic's own level (dB of the flow amplitude)."""
    import step7_fast_full as FFP
    import step7_folds_fisher as FF
    import step8_folds as S
    from prince_voice.onemouth import folds as F
    for it in range(7):
        if state is None:
            U, st = FFP.run(M, ps, kern, stiff, cold, fs, len(M["freqs"]), zeta, dx0); tail = 0.3
        else:
            U, st = FFP.run(M, ps, kern, stiff, warm, fs, len(M["freqs"]), zeta, dx0, state=state); tail = 0.5 * warm
        if not np.all(np.isfinite(U)):
            return None
        m = F.measures(dict(U=U, g=np.zeros((len(U), 2)), fs=fs), tail=tail)
        if not m.get("osc"):
            if state is not None and it == 0:
                state = None
                continue
            return None
        f0 = FF.precise_f0(U, fs, m["f0"], tail=tail)
        state = st
        if abs(f0 / target - 1) < S.TOL:
            break
        stiff *= (target / f0) ** 2
    if abs(f0 / target - 1) > 10 * S.TOL:
        return None
    a = FF._amps(U, fs, f0, K, tail=tail)
    return dict(L=20 * np.log10(np.maximum(a, 1e-30) / a[0]), a1_db=float(20 * np.log10(max(a[0], 1e-30))))


def flow_both(snd, x, F, fs, start):
    """Every frame's flow both ways (as Sound.flow / MovingSound.flow), or None if the folds fall silent."""
    import step8_folds as S
    x = np.asarray(x, float)
    s_f, push, dx0, zeta = float(np.exp(F[0])), float(np.exp(F[1])), float(F[2]), float(np.exp(F[3]))
    M = S.scale_folds(S.folds_base(), s_f)
    moving = hasattr(snd, "frame_shape")
    kern0 = None if moving else S.kernels(snd.model, snd.with_x(x), snd.shape, fs)
    rel, a1 = [], []
    for j, fr in enumerate(snd.frames):
        if start is not None:
            state, stiff, s_prev = start[j][0], start[j][1], start[j][2]
            stiff = stiff * (s_f / s_prev) ** 2
        else:
            state, stiff = None, snd.stiff0[j] * s_f ** 2
        if moving:
            _, dpj = snd.frame_shape(x, j)
            kern, ps = snd.kern(x, j, fs), S.PS0 * push * np.exp(dpj)
        else:
            kern, ps = kern0, S.PS0 * push
        r = frame_flow_both(M, kern, ps, stiff, zeta, dx0, state, float(fr["f0"]), int(fr["k"].max()), fs)
        if r is None:
            return None
        rel.append(r["L"][fr["k"] - 1]); a1.append(np.full(len(fr["k"]), r["a1_db"]))
    return np.concatenate(rel), np.concatenate(a1)


def score(snd, Lcat, x):
    res, g = snd.resid(Lcat, np.asarray(x, float))
    offs = np.cumsum([0] + [len(f["k"]) for f in snd.frames])
    return dict(chi2=float(res @ res), H1_resid_bars=[round(float(res[o]), 2) for o in offs[:-1]])


def main():
    import step8_folds as S
    import step8_move as MV
    from step7_game_lf import bound
    FIT = [0, 2, 4, 6]
    pts = []
    still = [json.loads(l) for l in open(RAW / "step8_game_his_wave1.jsonl") if l.strip()]
    still = sorted([r for r in still if np.isfinite(r.get("chi2") or np.inf)], key=lambda r: r["chi2"])[:5]
    for r in still:                      # round 1's best five still fits (one fixed shape, all 7 frames)
        cid = r["cid"]
        raw = json.loads((RAW / f"step8_game_raw/his_{cid}.json").read_text())
        stf = RAW / f"step8_game_raw/his_{cid}_states.pkl"
        pts.append(dict(kind="round 1 still fit, 7 frames", cid=cid, grain="none", anat=raw["anat"],
                        F=raw["search"]["F"], x=raw["search"]["x"], idx=None,
                        states=pickle.loads(stf.read_bytes()) if stf.exists() else None, game_chi2=r["chi2"]))
    for l in open(RAW / "step8_move_his.jsonl"):        # the held-back test's moving fits (frames 0 2 4 6), saved vibrations
        r = json.loads(l)
        pk = RAW / f"step8_move_raw/his_{r['cid']}_{r['grain']}.pkl"
        if r["cid"] not in (35, 0) or not r.get("ok") or not pk.exists():
            continue
        raw = json.loads((RAW / f"step8_game_raw/his_{r['cid']}.json").read_text())
        pts.append(dict(kind="held-back moving fit, frames 0 2 4 6", cid=r["cid"], grain=r["grain"], anat=raw["anat"],
                        F=r["F"], x=r["x"], idx=FIT, states=pickle.loads(pk.read_bytes()), chi2_fit=r["chi2_fit"]))
    seen = {}
    for p in pts:                        # the latest fit of each (mouth, movement) only
        seen[(p["kind"], p["cid"], p["grain"])] = p
    rows = []
    for p in seen.values():
        moves = () if p["grain"] == "none" else tuple(p["grain"].split("+"))
        snd = MV.sound("his", p["anat"], moves, idx=p["idx"])
        x = np.asarray(p["x"], float)
        if len(x) == 9 and moves:
            continue
        r = flow_both(snd, x, np.asarray(p["F"], float), S.FS_JUDGE, p["states"])
        row = {k: v for k, v in p.items() if k not in ("states", "anat", "idx", "x", "F")}
        row["n"] = int(len(snd.y)); row["bound"] = float(bound(len(snd.y)))
        if r is None:
            row["silent"] = True
        else:
            rel, a1 = r
            row["re_H1"] = score(snd, rel, x); row["absolute"] = score(snd, rel + a1, x)
            offs = np.cumsum([0] + [len(f["k"]) for f in snd.frames])
            row["flow_H1_db_by_frame"] = [round(float(a1[o] - a1[0]), 2) for o in offs[:-1]]
            row["his_H1_db_by_frame"] = [round(float(snd.y[o] - snd.y[0]), 2) for o in offs[:-1]]
        rows.append(row)
        print(json.dumps(row), flush=True)
    (OUT / "step8_loudness.json").write_text(json.dumps(rows, indent=1))


if __name__ == "__main__":
    main()
