"""The breath's parts on real mouths (docs/MOLD_PILOT2.md, seal 14:38): the 4 mouths nearest him by texture and D7,
level 2, each sound heard 3 times through his (corrected) chain, texture and tonal measures.

    python scripts/onemouth/mold_breath_ab.py VARIANT [MOUTHS]     # base | open | onset | jet | all; MOUTHS e.g. 0,1,2
    python scripts/onemouth/mold_breath_ab.py report
"""
import json
import os
import sys
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[k] = "1"
VAR = sys.argv[1] if len(sys.argv) > 1 else "report"
os.environ["MOLD_BREATH"] = {"base": "", "open": "open", "onset": "onset", "jet": "jet",
                             "all": "onset,jet,open"}.get(VAR, "")
os.environ["MOLD_HIGH"] = "1"
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import numpy as np  # noqa: E402

OUT = ROOT / "analysis/onemouth"
NEAR = OUT / "mold_diag_near@his84k_all.json"
HEAR = (400, 401, 402)
REC = {"onset": (500.0, 1000.0, 1500.0), "all": (500.0, 1000.0, 2000.0)}
ST = {"jet": (0.1, 0.2, 0.4), "all": (0.1, 0.2, 0.4)}
ASP = {"all": (-45.0, -35.0, -25.0, -15.0)}


def mouths():
    import mold_box as B
    d = json.loads(NEAR.read_text())
    td = np.array(d["tdist"]); TH = np.array(d["theta"])
    o = np.argsort(np.where(np.isfinite(td), td, np.inf))[:4]
    out = [(f"n{int(i)}", TH[i][:26]) for i in o]
    out.append(("D7", B.d7_theta()[:26]))
    return out, d


def settings(th26):
    """The variant's settings: (label, the full theta) for the box's numbers with the options on."""
    import mold_box as B
    ja = B.NAMES.index("asp_db")
    recs = REC.get(VAR, (None,)); sts = ST.get(VAR, (None,)); asps = ASP.get(VAR, (None,))
    out = []
    for r in recs:
        for s in sts:
            for a in asps:
                th = list(th26)
                if "onset" in os.environ["MOLD_BREATH"]:
                    th.append(float(np.log10(r)))
                if "jet" in os.environ["MOLD_BREATH"]:
                    th.append(float(np.log10(s)))
                th = np.array(th)
                if a is not None:
                    th[ja] = a
                assert len(th) == len(B.NAMES)
                out.append((dict(rec=r, st=s, asp=float(th[ja])), th))
    return out


def run(which):
    import mold_box as B
    import mold_gel as G
    import mold_hm as HM
    import mold_texture as T
    ms, d = mouths()
    his_t = np.array(d["his"]); bar = np.array(d["bar"]); use = np.array(d["use"])
    rows = []
    for mi in which:
        key, th26 = ms[mi]
        tb = B.Tube(np.asarray(th26)[B.I_TUBE], 2)
        for lab, th in settings(th26):
            p, t_a, sw = B.render(tb, th, seed=1)
            if p is None:
                rows.append(dict(variant=VAR, mouth=key, **lab, broken=True)); continue
            heard = [G.chain([p], t_a, seed=s)[0] for s in HEAR]
            tex = np.array([T.measure(y)[1] for y in heard])
            X = np.array([G.read(y) for y in heard], np.float64)
            voiced, M, names = HM.measures(X, high=True)
            dist = float(np.mean(HM.dist(X)))
            g = (np.nanmean(tex, 0) - his_t) / bar
            tdist = float(np.sqrt(np.nanmean(g[use] ** 2)))
            rows.append(dict(variant=VAR, mouth=key, **lab, broken=False, dist=dist, tdist=tdist, tex=np.nanmean(tex, 0).tolist(),
                             gap=g.tolist()))
            print(f"{VAR} {key} {lab}: texture {tdist:.2f}, tonal {dist:.2f}", flush=True)
    tag = VAR + ("_" + "".join(str(i) for i in which) if which != list(range(5)) else "")
    (OUT / f"mold_breath_ab_{tag}.json").write_text(json.dumps(dict(variant=VAR, rows=rows), indent=0))


def report():
    """The seal's five predictions, and each variant's texture and tonal distances."""
    import mold_texture as T
    ix = {n: i for i, n in enumerate(T.NAMES)}
    R = []
    for f in sorted(OUT.glob("mold_breath_ab_*.json")):
        if f.name.endswith("report.json"):
            continue
        R += json.loads(f.read_text())["rows"]
    R = [r for r in R if not r["broken"]]
    ms = sorted(set(r["mouth"] for r in R), key=lambda m: (m == "D7", m))
    base = {r["mouth"]: r for r in R if r["variant"] == "base"}
    tx = lambda r, n: r["tex"][ix[n]]
    gp = lambda r, n: r["gap"][ix[n]]
    tilt = lambda r: tx(r, "ap_4-6k") - tx(r, "ap_1-2k")
    out = dict(mouths=ms, base={m: dict(tdist=base[m]["tdist"], dist=base[m]["dist"]) for m in ms})
    print("the box as before:", ", ".join(f"{m} texture {base[m]['tdist']:.2f} tonal {base[m]['dist']:.2f}" for m in ms))
    # 1, 3: the breath's tilt
    for v, pick, need, name in (("open", lambda r: True, 5.0, "1"), ("jet", lambda r: r["st"] == 0.2, 6.0, "3")):
        ch = {m: tilt(next(r for r in R if r["variant"] == v and r["mouth"] == m and pick(r))) - tilt(base[m]) for m in ms}
        k = sum(c <= -need for c in ch.values())
        out[f"p{name}"] = dict(change=ch, n=k, held=k >= 4)
        print(f"{name}. {v}: ap_4-6k - ap_1-2k changes " + ", ".join(f"{m} {c:+.1f}" for m, c in ch.items())
              + f" dB: {k} of 5 fall {need:g} dB or more -> {'HELD' if k >= 4 else 'FAILED'}")
    # 2: the onset's pulse
    ch = {}
    for m in ms:
        rows = sorted([r for r in R if r["variant"] == "onset" and r["mouth"] == m], key=lambda r: r["rec"])
        live = [r for r in rows if tx(r, "ap_8-12k") > tx(base[m], "ap_8-12k") - 20.0]
        r = live[-1] if live else rows[0]
        ch[m] = (r["rec"], tx(r, "pulse_8-12k") - tx(base[m], "pulse_8-12k"),
                 [round(tx(q, "pulse_8-12k"), 3) for q in rows], [round(tx(q, "ap_8-12k") - tx(base[m], "ap_8-12k"), 1) for q in rows])
    k = sum(c[1] >= 0.05 for c in ch.values())
    out["p2"] = dict(change={m: c[:2] for m, c in ch.items()}, n=k, held=k >= 4)
    print("2. onset: pulse_8-12k at the highest Re_c leaving the breath (its 8-12 kHz within 20 dB of before): "
          + ", ".join(f"{m} Re_c {c[0]:.0f} {c[1]:+.3f} (pulse at 500/1000/1500 {c[2]}, breath 8-12k change {c[3]} dB)" for m, c in ch.items())
          + f" -> {k} of 5 rise 0.05 or more: {'HELD' if k >= 4 else 'FAILED'}")
    # 4: all, the best of the grid
    best = {}
    for m in ms:
        rows = [r for r in R if r["variant"] == "all" and r["mouth"] == m]
        r = min(rows, key=lambda r: r["tdist"])
        best[m] = r
    k = sum(best[m]["tdist"] <= base[m]["tdist"] - 1.0 for m in ms)
    near = min(best[m]["tdist"] for m in ms)
    out["p4"] = dict(best={m: dict(rec=best[m]["rec"], st=best[m]["st"], asp=best[m]["asp"], tdist=best[m]["tdist"],
                                   dist=best[m]["dist"]) for m in ms}, n=k, nearest=near, held=(k >= 3, near <= 2.5))
    print("4. all, the best of the grid: " + ", ".join(f"{m} {best[m]['tdist']:.2f} (was {base[m]['tdist']:.2f}; tonal "
          f"{best[m]['dist']:.2f}; Re_c {best[m]['rec']:.0f} St {best[m]['st']} breath {best[m]['asp']:.0f})" for m in ms)
          + f" -> {k} of 5 a bar nearer: {'HELD' if k >= 3 else 'FAILED'}; nearest {near:.2f}: {'HELD' if near <= 2.5 else 'FAILED'}")
    # 5: the folds' own measures
    worst = {}
    for n in ("h1h2", "crest_1-2k", "decay_0.2-1k"):
        d = [abs(gp(r, n) - gp(base[r["mouth"]], n)) for r in R if r["variant"] != "base"]
        worst[n] = float(max(d)); 
    out["p5"] = dict(worst_move_bars=worst, held=all(v < 2 for v in worst.values()))
    print("5. the folds' own measures, the largest move in any variant (bars): " + ", ".join(f"{n} {v:.2f}" for n, v in worst.items())
          + f" -> {'HELD' if out['p5']['held'] else 'FAILED'}")
    # what the best sounds still miss (texture first)
    print("\nthe best of 'all' per mouth: its largest texture gaps (bars), then the box as before's for the same measures")
    for m in ms:
        g = np.array(best[m]["gap"]); g0 = np.array(base[m]["gap"])
        use = [i for i, n in enumerate(T.NAMES) if n not in ("ap_6-8k", "ap_8-12k", "vo_6-8k", "vo_8-12k")]
        o = sorted(use, key=lambda i: -abs(g[i]))[:8]
        print(f"  {m}: " + ", ".join(f"{T.NAMES[i]} {g[i]:+.1f} ({g0[i]:+.1f})" for i in o))
    (OUT / "mold_breath_ab_report.json").write_text(json.dumps(out, indent=1, default=float))


if __name__ == "__main__":
    if VAR == "report":
        report()
    else:
        which = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(range(5))
        run(which)
