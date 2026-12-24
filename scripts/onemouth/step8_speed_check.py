"""The speed-ups checked against the code before them (docs/ONE_MOUTH_SPEED.md): the same computations, run by the
old code and the new, must give the same numbers to the last bit.

    python scripts/onemouth/step8_speed_check.py run <scripts dir> <pool workers, 0 = none> <out.pkl>
    python scripts/onemouth/step8_speed_check.py compare <a.pkl> <b.pkl> [...]

Cases, on round 1's best still fit (mouth 18, from its saved vibration):
  still flow at 88.2 kHz and at 176.4 kHz; the search's downhill steps (2 sets of slopes and tries) at 88.2 kHz;
  the same mouth moving (push, lips, tongue, soft palate a little): its flow, and one set of slopes and a try.
"""
import os
import pickle
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")

ROOT = Path(__file__).resolve().parents[2]


def run(code_dir, workers, out):
    sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth")); sys.path.insert(0, str(code_dir))
    import json
    import numpy as np
    import step8_folds as S
    import step8_game as G
    import step8_move as MV
    from step7_game_lf import SH
    if workers > 0:
        S.use_pool(workers)
    raw = json.loads((ROOT / "out/onemouth/step8_game_raw/his_18.json").read_text()); sr = raw["search"]
    st = pickle.loads((ROOT / "out/onemouth/step8_game_raw/his_18_states.pkl").read_bytes())
    mh, th = G._model("his")
    t = th.copy()
    for k, v in zip(SH, raw["anat"]):
        t.shared[k] = float(v)
    snd = S.Sound(mh, t, G.ST, S.widened(mh, G.ST), S.stiff_start(mh, G.ST))
    x, F = np.array(sr["x"]), np.array(sr["F"])
    res, times = {}, {}

    def keep(name, r):
        res[name] = None if r is None else (np.array(r[0]), [(np.array(a[0][0]), np.array(a[0][1]), a[1], a[2])
                                                             for a in r[1]])
    t0 = time.time(); keep("still_flow_88k", snd.flow(x, F, S.FS_SEARCH, keep=False, start=st)); times["still_flow_88k"] = time.time() - t0
    t0 = time.time(); keep("still_flow_176k", snd.flow(x, F, S.FS_JUDGE, keep=False, start=st)); times["still_flow_176k"] = time.time() - t0
    r = snd.flow(x, F, S.FS_SEARCH, keep=False, start=st)
    rr, g = snd.resid(r[0], x)
    cur = dict(ok=True, F=F.copy(), x=x.copy(), chi2=float(rr @ rr), gain=g, L=r[0], states=r[1], res=rr)
    t0 = time.time(); c2 = S.full_lm(snd, cur, iters=2); times["still_lm2"] = time.time() - t0
    res["still_lm2"] = (np.r_[c2["F"], c2["x"]], c2["chi2"], np.array(c2["L"]))
    ms = MV.sound("his", raw["anat"], ("push", "lips", "tongue", "velum"))
    xm = np.r_[x, 0.05, 0.1, -0.1, 0.02]
    t0 = time.time(); r = ms.flow(xm, F, S.FS_SEARCH, keep=False, start=st); times["moving_flow_88k"] = time.time() - t0
    keep("moving_flow_88k", r)
    rr, g = ms.resid(r[0], xm)
    cur = dict(ok=True, F=F.copy(), x=xm.copy(), chi2=float(rr @ rr), gain=g, L=r[0], states=r[1], res=rr)
    t0 = time.time(); c1 = S.full_lm(ms, cur, iters=1); times["moving_lm1"] = time.time() - t0
    res["moving_lm1"] = (np.r_[c1["F"], c1["x"]], c1["chi2"], np.array(c1["L"]))
    Path(out).write_bytes(pickle.dumps(dict(res=res, times=times)))
    print(code_dir, "workers", workers, {k: round(v, 1) for k, v in times.items()}, flush=True)
    if S.POOL is not None:
        S.POOL.close()


def same(a, b):
    import numpy as np
    if a is None or b is None:
        return a is None and b is None
    if isinstance(a, (tuple, list)):
        return len(a) == len(b) and all(same(u, v) for u, v in zip(a, b))
    if isinstance(a, np.ndarray):
        return a.shape == b.shape and bool(np.array_equal(a, b))
    return a == b


def compare(files):
    base = pickle.loads(Path(files[0]).read_bytes())
    for f in files[1:]:
        other = pickle.loads(Path(f).read_bytes())
        print(f"{files[0]} vs {f}:")
        for k in base["res"]:
            print(f"  {k}: identical to the last bit: {same(base['res'][k], other['res'][k])}; "
                  f"{base['times'][k]:.1f} s -> {other['times'][k]:.1f} s")


if __name__ == "__main__":
    if sys.argv[1] == "run":
        run(sys.argv[2], int(sys.argv[3]), sys.argv[4])
    else:
        compare(sys.argv[2:])
