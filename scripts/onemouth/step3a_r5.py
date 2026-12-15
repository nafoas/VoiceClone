"""One mouth Step 3a: r5 (3D tissue folds) settings scan, the free rabbit test, and his fold properties.

Shapes (each needs a new mesh and modes): the base rabbit section (folds3d.RABBIT) and variants of cover depth,
medial thickness, body/cover stiffness ratio and the underside's slope. For each shape the cheap settings are
scanned on a grid: overall stiffness (x scale; Chang et al.'s measured cover 8-12 kPa, body 60-90 kPa is scale
0.8-1.2 of the base), damping, rest gap and push, on his tubes and on the excised-larynx bench.

    python scripts/onemouth/step3a_r5.py build   -> out/onemouth/r5_<shape>.npz
    python scripts/onemouth/step3a_r5.py scan    -> out/onemouth/step3a_r5_scan.json
"""
import itertools
import json
import os
import sys
from multiprocessing import Pool
from pathlib import Path

for _v in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402

from prince_voice.onemouth import folds as F  # noqa: E402
from prince_voice.onemouth import folds3d as F3  # noqa: E402

OUT = ROOT / "out/onemouth"
SHAPES = {"base": {}, "cover03": dict(hc=0.03), "cover08": dict(hc=0.08), "thick15": dict(T=0.15),
          "thin07": dict(T=0.07), "ratio20": dict(Ec=40000.0), "steep60": dict(th_inf=60.0)}


def build_one(name):
    M = F3.build(SHAPES[name])
    g = M.pop("g")
    np.savez(OUT / f"r5_{name}.npz", g=json.dumps(g), **M)
    return name, M["freqs"][:6].round(0).tolist(), M["nnodes"]


def load(name):
    z = np.load(OUT / f"r5_{name}.npz")
    M = {k: z[k] for k in z.files if k != "g"}
    M["g"] = json.loads(str(z["g"])); M["w"] = float(M["w"])
    return M


_CACHE = {}


def sim(args):
    name, sc, zeta, dx0, ps, bench = args
    if name not in _CACHE:
        _CACHE[name] = load(name)
    M = _CACHE[name]
    tubes = F.excised() if bench else None
    try:
        r = F3.run(M, ps, dur=0.35, zeta=zeta, stiff_scale=sc, dx0=dx0, tubes=tubes)
        if not np.all(np.isfinite(r["U"])):
            return dict(osc=False, bad=True)
        m = F.measures(r, tail=0.15)
    except Exception as e:  # noqa: BLE001
        return dict(osc=False, err=str(e)[:80])
    m.pop("harm_dB", None)
    m["open_frac"] = m["g_max"] / M["g"]["L"]
    m["mode1_Hz"] = float(M["freqs"][0] * np.sqrt(sc))
    return m


def scan():
    names = [n for n in SHAPES if (OUT / f"r5_{n}.npz").exists()]
    grid = list(itertools.product(names, [0.25, 0.5, 1.0], [0.03, 0.06, 0.1, 0.15], [-0.002, 0.002, 0.008, 0.016],
                                  [4000.0, 7200.0, 10500.0, 20000.0, 30000.0], [False, True]))
    with Pool(4) as pool:
        res = pool.map(sim, grid, chunksize=4)
    rows = [dict(shape=a[0], scale=a[1], zeta=a[2], dx0=a[3], ps=a[4], bench=a[5], **r) for a, r in zip(grid, res)]
    (OUT / "step3a_r5_scan.json").write_text(json.dumps(rows))
    print("done", len(rows))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "build":
        with Pool(3) as pool:
            for r in pool.imap_unordered(build_one, [n for n in SHAPES if not (OUT / f"r5_{n}.npz").exists()]):
                print(r, flush=True)
    elif cmd == "scan":
        scan()


def summary():
    sys.path.insert(0, str(ROOT / "scripts/onemouth"))
    import step3a_folds as S
    rows = json.loads((OUT / "step3a_r5_scan.json").read_text())
    O = [r for r in rows if r.get("osc")]
    out = dict(grid=dict(scale=[0.25, 0.5, 1.0], zeta=[0.03, 0.06, 0.1, 0.15], dx0=[-0.002, 0.002, 0.008, 0.016],
                         ps=[4000, 7200, 10500, 20000, 30000], bench=[False, True]),
               note="scale 1.0 = Chang et al.'s measured stiffness (body 80, cover 10 kPa; in ratio20 the cover is 4 kPa, softer than measured)",
               shapes={})
    for shape in SHAPES:
        M = load(shape)
        d = dict(change=SHAPES[shape], first_modes_Hz=M["freqs"][:4].round(0).tolist())
        for bench in (False, True):
            R = [r for r in rows if r["shape"] == shape and r["bench"] == bench]
            Ob = [r for r in R if r.get("osc")]
            d["bench" if bench else "tube"] = dict(
                oscillating=f"{len(Ob)}/{len(R)}",
                f0_min_median_max=[round(float(x)) for x in np.percentile([r["f0"] for r in Ob], [0, 50, 100])] if Ob else None)
        for sc in (0.5, 1.0):
            R = [r for r in O if r["shape"] == shape and r["scale"] == sc and r["ps"] in (7200.0, 10500.0)]
            d[f"rabbit_test_scale{sc}"] = dict(oscillating=len(R), all_four=int(sum(S.inband(r, S.RABBIT) for r in R)),
                                               each={k: int(sum(S.inband(r, S.RABBIT, [k]) for r in R)) for k in S.RABBIT})
        R = [r for r in O if r["shape"] == shape and not r["bench"]]
        d["his_source"] = dict(each={k: int(sum(S.inband(r, S.HIS, [k]) for r in R)) for k in S.SRC},
                               together=int(sum(S.inband(r, S.HIS, S.SRC) for r in R)))
        out["shapes"][shape] = d
    (ROOT / "analysis/onemouth/step3a_r5.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1)[:3000])


if __name__ == "__main__" and sys.argv[1] == "summary":
    summary()
