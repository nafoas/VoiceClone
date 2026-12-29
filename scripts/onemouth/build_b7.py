"""B7, the engine audit again on the finished engine (docs/ONE_MOUTH_BUILD.md).

    python scripts/onemouth/build_b7.py c2 [modes]    the audit's C2 (each voiced sound's tube free at mouth 35's size
                                                      and length, a smooth source, then one free pair) with the wide
                                                      tube on: step8_engine_audit_sized_{st}_1_wide{modes}.json
"""
import os
import sys

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import multiprocessing as mp
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))

C2_STS = ("17", "8", "14", "6", "11", "1", "3")     # the longest first


def lg(msg):
    print(time.strftime("%H:%M ") + msg, flush=True)


def _c2_job(task):
    st, modes = task
    os.environ["STEP8_WIDE_MODES"] = str(modes)
    import step8_engine_audit as A
    t = time.time()
    out = A.sized(st, 1.0, suffix=f"_wide{modes}")
    return st, {k: round(v["best"], 1) for k, v in out["runs"].items()}, out["bound"], round(time.time() - t)


def c2(modes="12", workers=4):
    modes = int(modes)
    ctx = mp.get_context("spawn")
    with ctx.Pool(int(workers)) as pool:
        for st, best, bound, sec in pool.imap_unordered(_c2_job, [(st, modes) for st in C2_STS]):
            lg(f"b7 c2 {st} ({modes} modes): {best}, bound {bound:.0f}, {sec} s")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
