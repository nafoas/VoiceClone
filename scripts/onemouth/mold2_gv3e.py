"""After round 3: the five gels of gv3e (seeds 0-4) on rounds 1-3, the pool's loss on round 1's validation sounds,
its fakes, and his ũ poured in once (the box-holds-him check). As sealed at 09:42 UTC (docs/MOLD_PILOT2.md).

Each gel trains in its own process (13:10: one process for all five ran out of memory at the second, holding the
first's copy of the sounds): `python mold2_gv3e.py train K` for member K, then `python mold2_gv3e.py test`."""
import os
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import mold_gelv as GV  # noqa: E402

TAGS = "p2r1,p2r2,p2r3"
t = time.time()
if sys.argv[1] == "train":
    k = int(sys.argv[2])
    n = GV.ENSEMBLES["gv3e"][k]
    GV.train(n, TAGS, "nofold", "views", threads=4, seed=k)
    print("trained", n, round(time.time() - t), flush=True)
else:
    print("VAL_R1 gv3e", GV.ens_val_loss(GV.ENSEMBLES["gv3e"], "p2r1"), flush=True)
    GV.ens_fakes(GV.ENSEMBLES["gv3e"], "mold_gelv_fakes_gv3e.json")
    GV.pool_his("gv3e")
    print("done", round(time.time() - t), flush=True)
