"""The capacity test before the mold (docs/MOLD_PILOT2.md; BUILD_RULES §0 rule 1, "prove it can before fitting it"):
can any mouth in the box, with the breath's new parts on, reach his ũ on texture and tone together? A local search
(CMA-ES over all the box's numbers, scaled to their ranges) from a mouth near him, each mouth heard as the mold
hears it (his corrected chain), scored on both families at once:

    J = sqrt((T^2 + D^2) / 2),  T: the texture distance (RMS gap in bars over the 31 measures his chain lets
                                   through), D: the tonal distance (the 36 measures, as the pilot's)

Common random numbers: every mouth is rendered with the same 2 seeds and each heard twice with the same chain
seeds, so two mouths differ only by their numbers. The best is checked afterwards with fresh seeds.

    python scripts/onemouth/mold_capacity.py run START LEVEL WORKERS GENS [POP]   # START: n1128, n1174, ... or D7
    python scripts/onemouth/mold_capacity.py check TAG                             # a search's best (TAG as its file:
                                                                                   # n1128_L2, from_n1128_L2_L2_full),
                                                                                   # fresh seeds, level 2 and 3
    MOLD_TEXBAR=full: the texture bars with the render's own noise and level 2's error (mold_texlevel.py)
    START cap:TAG: from a search's best so far
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
os.environ.setdefault("MOLD_BREATH", "onset,jet,open")
os.environ["MOLD_HIGH"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth/mold/capacity"
NEAR = OUT / "mold_diag_near@his84k_all.json"
SEEDS = (1, 2)              # the renders'
HEAR = (400, 401)           # each render's hearings
SIGMA0 = float(os.environ.get("MOLD_SIGMA", "0.08"))   # the search's first step, a share of each range
# 01-01 the texture bars: "chain" (the chain's spread alone, as the pilot's) or "full" (the render's own noise, the
# chain's and level 2's error: mold_texlevel.py; his clip is one realisation of his mouth's noise)
TEXBAR = os.environ.get("MOLD_TEXBAR", "chain")


def _his():
    d = json.loads(NEAR.read_text())
    bar = np.array(d["bar"])
    if TEXBAR == "full":
        bar = np.array(json.loads((OUT / "mold_texlevel_report.json").read_text())["full_bar"])
    return np.array(d["his"]), bar, np.array(d["use"])


def start_theta(key):
    """A start mouth's numbers: its own 26, and the breath's new ones at its best setting in the A/B (or the
    middle of their ranges)."""
    import mold_box as B
    if key.startswith("cap:"):               # a search's best so far (mold_capacity_<key>_L<level>.json)
        th = np.array(json.loads((OUT / f"mold_capacity_{key[4:]}.json").read_text())["theta"])
        if len(th) < len(B.NAMES):           # a box with more numbers (an option on): each new one at its middle
            th = np.r_[th, 0.5 * (B.LO[len(th):] + B.HI[len(th):])]
        return np.clip(th, B.LO, B.HI)
    th26 = None
    if key == "D7":
        th26 = B.d7_theta()[:26]
    else:
        d = json.loads(NEAR.read_text())
        th26 = np.array(d["theta"][int(key[1:])])[:26]
    th = list(th26)
    best = json.loads((OUT / "mold_breath_ab_report.json").read_text())["p4"]["best"].get(key)
    for n, lo, hi in B.SET[len(B.SET) - len(B.BR.new_numbers()):]:
        if best is not None and n == "lg_rec":
            th.append(float(np.log10(best["rec"])))
        elif best is not None and n == "lg_st":
            th.append(float(np.log10(best["st"])))
        else:
            th.append(0.5 * (lo + hi))
    th = np.array(th)
    if best is not None:
        th[B.NAMES.index("asp_db")] = best["asp"]
    return np.clip(th, B.LO, B.HI)


def score(theta, level, seeds=SEEDS, hear=HEAR):
    """T, D, J and the texture gaps for one mouth (None if it broke)."""
    import mold_box as B
    import mold_gel as G
    import mold_hm as HM
    import mold_texture as T
    his, bar, use = _his()
    theta = np.asarray(theta, float)
    tb = B.Tube(theta[B.I_TUBE], level)
    heard = []
    for s in seeds:
        p, t_a, sw = B.render(tb, theta, seed=int(s))
        if p is None:
            return None
        heard += [G.chain([p], t_a, seed=int(h) + 10 * int(s))[0] for h in hear]
    tex = np.array([T.measure(y)[1] for y in heard])
    X = np.array([G.read(y) for y in heard], np.float64)
    D = float(np.mean(HM.dist(X)))
    g = (np.nanmean(tex, 0) - his) / bar
    Tt = float(np.sqrt(np.nanmean(g[use] ** 2)))
    if not (np.isfinite(Tt) and np.isfinite(D)):
        return None
    return dict(T=Tt, D=D, J=float(np.sqrt((Tt ** 2 + D ** 2) / 2)), gap=g.tolist(), tex=np.nanmean(tex, 0).tolist())


def _job(args):
    x, level = args
    import mold_box as B
    th = B.LO + np.clip(x, 0, 1) * (B.HI - B.LO)
    t0 = time.time()
    try:
        r = score(th, level)
    except Exception as e:                       # a mouth the engine cannot make counts as far
        r = None
        print("error", repr(e), flush=True)
    return r, time.time() - t0


def run(key, level=2, workers=4, gens=40, pop=10):
    import multiprocessing as mp
    import cma
    import mold_box as B
    import mold_texture as T
    SCR.mkdir(parents=True, exist_ok=True)
    tag = (f"{key.replace('cap:', 'from_')}_L{level}" + ("_full" if TEXBAR == "full" else "")
           + "".join(f"_{m}" for m in sorted(B.MOVE_OPTS)))
    th0 = start_theta(key)
    x0 = (th0 - B.LO) / (B.HI - B.LO)
    log = (SCR / f"{tag}.jsonl").open("a")
    es = cma.CMAEvolutionStrategy(list(np.clip(x0, 0.001, 0.999)), SIGMA0,
                                  dict(bounds=[0, 1], popsize=int(pop), seed=int(abs(hash(key)) % 10000) + 1,
                                       maxiter=int(gens), verbose=-9))
    best = None
    names = T.NAMES
    use = _his()[2]
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        r0, _ = pool.apply(_job, ((x0, level),))
        print(f"{tag} start: J {r0['J']:.2f} (texture {r0['T']:.2f}, tonal {r0['D']:.2f})", flush=True)
        best = dict(x=x0.tolist(), **r0, gen=0)
        gen = 0
        while not es.stop():
            gen += 1
            X = es.ask()
            res = pool.map(_job, [(np.array(x), level) for x in X])
            f = [r["J"] if r is not None else 50.0 for r, _ in res]
            es.tell(X, f)
            for x, (r, dt) in zip(X, res):
                log.write(json.dumps(dict(gen=gen, x=list(map(float, x)), dt=dt, **(r or dict(J=50.0)))) + "\n")
                if r is not None and r["J"] < best["J"]:
                    best = dict(x=list(map(float, x)), **r, gen=gen)
            log.flush()
            g = np.array(best["gap"])
            worst = sorted([i for i in range(len(names)) if use[i]], key=lambda i: -abs(g[i]))[:5]
            nb = sum(r is None for r, _ in res)
            print(f"{tag} gen {gen}: best J {best['J']:.2f} (texture {best['T']:.2f}, tonal {best['D']:.2f}; "
                  f"gen's median {np.median(f):.2f}, broken {nb}); its worst: "
                  + ", ".join(f"{names[i]} {g[i]:+.1f}" for i in worst), flush=True)
            (OUT / f"mold_capacity_{tag}.json").write_text(json.dumps(dict(
                key=key, level=level, start=dict(x=x0.tolist(), **r0), best=best, gens=gen,
                theta=(B.LO + np.array(best["x"]) * (B.HI - B.LO)).tolist(), names=B.NAMES), indent=0))
    log.close()


def check(key, level=2):
    """The search's best with fresh seeds (renders 11-14, each heard twice), at level 2 and 3."""
    import mold_box as B
    f = OUT / f"mold_capacity_{key}.json"
    d = json.loads(f.read_text())
    th = np.array(d["theta"])
    out = {}
    for lev in (2, 3):
        r = score(th, lev, seeds=(11, 12, 13, 14), hear=(700, 701))
        out[lev] = r
        print(f"{key} best at level {lev}, fresh seeds: J {r['J']:.2f}, texture {r['T']:.2f}, tonal {r['D']:.2f}")
    d["check"] = out
    f.write_text(json.dumps(d, indent=0))


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "run":
        run(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]) if len(sys.argv) > 6 else 10)
    elif cmd == "check":
        check(sys.argv[2])
