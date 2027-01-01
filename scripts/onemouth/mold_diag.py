"""Why the box does not make his ũ (docs/MOLD_DIAGNOSIS.md): texture first, then the tonal measures.

    python scripts/onemouth/mold_diag.py bars        # D7 at level 3: 4 seeds x 4 hearings -> each measure's spread
    python scripts/onemouth/mold_diag.py physics     # D7 with one physical number moved at a time
    python scripts/onemouth/mold_diag.py sounds TAG N [region]   # N fresh box sounds (level 2) with texture read
    python scripts/onemouth/mold_diag.py near        # the nearest mouths at level 3, 4 hearings each

Every sound is heard through his chain (room, background, codec) exactly as his ũ was; the measures are read on what
is heard. Texture: mold_texture (30 measures). Tonal: mold_hm.measures with the high band (36).
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
os.environ.setdefault("MOLD_HIGH", "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth/mold/diag"
SR = 48000


def read_all(heard):
    """Texture (30) and tonal (36) measures of heard ũ spans."""
    import mold_gel as G
    import mold_hm as HM
    import mold_texture as T
    tex = np.array([T.measure(y)[1] for y in heard])
    X = np.array([G.read(y) for y in heard], np.float32)
    voiced, M, names = HM.measures(X, high=True)
    ton = np.where(voiced[:, None], np.asarray(M, float), np.nan)
    return tex, ton, names


def hear(p, t_a, seeds):
    import mold_gel as G
    return [G.chain([p], t_a, seed=int(s))[0] for s in seeds]


_TUBES = {}


def render(theta, level=3, seed=1):
    import mold_box as B
    key = (tuple(np.round(np.asarray(theta, float)[B.I_TUBE], 12)), level)
    if key not in _TUBES:
        _TUBES.clear()
        _TUBES[key] = B.Tube(np.asarray(theta, float)[B.I_TUBE], level)
    p, t_a, sw = B.render(_TUBES[key], theta, seed=seed)
    return p, t_a


def his_all():
    import mold_gel as G
    import mold_box as B
    import mold_texture as T
    h = G.his()
    y = h["x"][int(B.SEG[0] * SR):int(B.SEG[1] * SR)]
    tex, ton, _ = read_all([y])
    return tex[0], ton[0]


def bars():
    """D7 at level 3: 4 seeds (the box's own randomness: the turbulent push, the breath) x 4 hearings (the chain)."""
    import mold_box as B
    import mold_texture as T
    th = B.d7_theta()
    rows_t, rows_o, who = [], [], []
    for sd in (1, 2, 3, 4):
        p, t_a = render(th, 3, sd)
        tex, ton, tnames = read_all(hear(p, t_a, [500 + 10 * sd + k for k in range(4)]))
        rows_t.append(tex); rows_o.append(ton)
        print(f"seed {sd} done", flush=True)
    Tt = np.array(rows_t); To = np.array(rows_o)            # (seed, hearing, measure)
    def split(A):
        within = np.sqrt(np.nanmean(np.nanvar(A, 1, ddof=1), 0))        # the chain's share
        between = np.nanstd(np.nanmean(A, 1), 0, ddof=1)                 # the seed's share (plus chain / 2)
        total = np.nanstd(A.reshape(-1, A.shape[-1]), 0, ddof=1)
        return within, between, total
    wt, bt, tt = split(Tt); wo, bo, to = split(To)
    his_t, his_o = his_all()
    mt, mo = np.nanmean(Tt, (0, 1)), np.nanmean(To, (0, 1))
    res = dict(texture=dict(names=T.NAMES, d7_mean=mt.tolist(), chain_sd=wt.tolist(), seed_sd=bt.tolist(),
                            total_sd=tt.tolist(), his=his_t.tolist()),
               tonal=dict(names=tnames, d7_mean=mo.tolist(), chain_sd=wo.tolist(), seed_sd=bo.tolist(), total_sd=to.tolist(),
                          his=his_o.tolist()))
    (OUT / "mold_diag_bars.json").write_text(json.dumps(res, indent=1))
    print("texture: D7 (mean), its spread from the chain and from its own seed; his value; his gap in D7's spreads")
    for i, n in enumerate(T.NAMES):
        print(f"  {n:14s} D7 {mt[i]:8.2f}  chain {wt[i]:6.2f}  seed {bt[i]:6.2f}  his {his_t[i]:8.2f}  gap {(his_t[i] - mt[i]) / max(tt[i], 1e-9):+7.1f}")


PHYS = [("asp_db", +10.0, "the breath 10 dB louder"), ("asp_db", -10.0, "the breath 10 dB softer"),
        ("lg_turb", +1.0, "the turbulent push x10"), ("lg_turb", -1.0, "the turbulent push /10"),
        ("gap", +0.02, "the folds' rest gap +0.02"), ("ln_damp", +1.0, "the folds' damping x2.7"),
        ("ln_push", +0.4, "the push x1.5")]


def physics():
    """D7 with one number moved at a time, 2 seeds x 2 hearings each, against D7 the same way."""
    import mold_box as B
    import mold_texture as T
    th0 = B.d7_theta()
    def run(th):
        A = []
        for sd in (1, 2):
            p, t_a = render(th, 3, sd)
            if p is None:
                return None
            tex, _, _ = read_all(hear(p, t_a, [700 + 10 * sd, 701 + 10 * sd]))
            A.append(tex)
        return np.nanmean(np.concatenate(A), 0)
    base = run(th0)
    res = dict(names=T.NAMES, base=base.tolist(), moves=[])
    for name, d, what in PHYS:
        th = th0.copy(); j = B.NAMES.index(name)
        th[j] = np.clip(th[j] + d, B.LO[j], B.HI[j])
        v = run(th)
        res["moves"].append(dict(name=name, d=d, what=what, value=float(th[j]),
                                 change=None if v is None else (v - base).tolist()))
        print(what, "broke" if v is None else "", flush=True)
        (OUT / "mold_diag_physics.json").write_text(json.dumps(res, indent=1))
    print(f"{'':14s}" + "".join(f"{m['what'][:18]:>20s}" for m in res["moves"]))
    for i, n in enumerate(T.NAMES):
        print(f"{n:14s}" + "".join(f"{(m['change'][i] if m['change'] else float('nan')):20.2f}" for m in res["moves"]))


def _resound(args):
    """One stored round file, rendered again with its own seeds and heard through the same chains: the texture of
    every hearing, and the reader's numbers checked against the stored ones (the same sounds)."""
    tag, fname = args
    import mold_box as B
    import mold_gel as G
    import mold_texture as T
    out = SCR / (tag + chain_suffix()) / fname
    if out.exists():
        return str(out)
    z = np.load(B.SCR / tag / fname)
    level = 3 if tag.startswith("f") else 2
    th, seeds, ok0 = z["theta"], z["seeds"], z["ok"]
    t0 = time.time()
    try:
        tb = B.Tube(np.asarray(th[0][B.I_TUBE], float), level)
    except Exception:
        np.savez(out, tex=np.full((len(th), 1, len(T.NAMES)), np.nan), ok=np.zeros(len(th), bool), xdiff=np.nan)
        return str(out)
    sounds, ok = [], []
    t_a = B.SEG[0] - B.LEAD
    for t_, sd in zip(th, seeds):
        try:
            p, t_a, sw = B.render(tb, np.asarray(t_, float), seed=int(sd))
        except Exception:
            p = None
        sounds.append(p); ok.append(p is not None and np.all(np.isfinite(p)))
    ok = np.array(ok)
    H = 1 + (z["xk"].shape[1] if "xk" in z.files else 0)
    tex = np.full((len(th), H, len(T.NAMES)), np.nan)
    xdiff = np.nan
    xnew = np.full((len(th), z["x"].shape[1]), np.nan, np.float32)
    if ok.any():
        for k in range(H):
            heard = G.chain([p if o else None for p, o in zip(sounds, ok)], t_a, seed=int(seeds[0]) + 99991 + 7919 * k)
            for i in np.flatnonzero(ok):
                tex[i, k] = T.measure(heard[i])[1]
            if k == 0:
                X = np.array([G.read(heard[i]) for i in np.flatnonzero(ok)])
                xs = z["x"][np.flatnonzero(ok)]
                xdiff = float(np.nanmax(np.abs(X - xs))) if xs.shape[1] == X.shape[1] else np.nan
                if X.shape[1] == xnew.shape[1]:
                    xnew[np.flatnonzero(ok)] = X
    # x: the reader's numbers of the first hearing through this chain (the stored ones are the pilot's chain's)
    np.savez(out, tex=tex, ok=ok, ok0=ok0, xdiff=xdiff, theta=th, x=xnew, seconds=time.time() - t0)
    return str(out)


def chain_suffix():
    """The re-hearings' folder suffix: none for the pilot's chain, else the chain's level and codec bitrate
    (docs/MOLD_DIAGNOSIS.md: "his" level at 84 kb/s matches his clip's codec wall)."""
    import mold_gel as G
    return "" if (G.CHAIN_LEVEL == "call" and G.BITRATE == "64k") else f"@{G.CHAIN_LEVEL}{G.BITRATE}"


def sounds(tag, spec="every:5", workers="4"):
    """Stored round files rendered again with texture read. spec: every:K (every K-th file), first:K, or names."""
    import multiprocessing as mp
    import mold_box as B
    fs = sorted(p.name for p in (B.SCR / tag).glob("b*.npz"))
    if spec.startswith("every:"):
        fs = fs[::int(spec[6:])]
    elif spec.startswith("first:"):
        fs = fs[:int(spec[6:])]
    else:
        fs = spec.split(",")
    (SCR / (tag + chain_suffix())).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        for j, r in enumerate(pool.imap_unordered(_resound, [(tag, f) for f in fs])):
            if (j + 1) % 10 == 0:
                print(f"{tag}: {j + 1}/{len(fs)} files, {time.time() - t0:.0f} s", flush=True)


def load_tex(tag):
    """The re-rendered files of a round: theta (n, 26), texture per hearing (n, H, 30), the tonal distance (n,) from
    the stored reader's numbers, the stored tonal measures (n, 36)."""
    import mold_box as B
    import mold_hm as HM
    TH, TX, D, M = [], [], [], []
    base = tag.split("@")[0]
    for fn in sorted((SCR / tag).glob("b*.npz")):
        z = np.load(fn)
        if z["tex"].shape[-1] == 1:
            continue
        zs = np.load(B.SCR / base / fn.name)
        xx = z["x"] if ("@" in tag and "x" in z.files) else zs["x"]   # a re-hearing through another chain: its own
        ok = z["ok"] & np.all(np.isfinite(xx), 1) if xx.shape[1] > 1 else np.zeros(len(z["ok"]), bool)
        if not ok.any():
            continue
        X = xx[ok].astype(np.float64)
        TH.append(z["theta"][ok]); TX.append(z["tex"][ok]); D.append(HM.dist(X))
        v, Mm, _ = HM.measures(X, high=True)
        M.append(np.where(v[:, None], Mm, np.nan))
    Hm = max(t.shape[1] for t in TX)
    TX = [np.concatenate([t, np.full((t.shape[0], Hm - t.shape[1], t.shape[2]), np.nan)], 1) for t in TX]
    return np.concatenate(TH), np.concatenate(TX), np.concatenate(D), np.concatenate(M)


def outside(tags="r1,r3,f1"):
    """Is he outside what the box makes? For every texture measure, his value against the box's sounds (the mean of
    each sound's hearings): the share of sounds below him, and how far he lies beyond the box's range in its
    hearing-to-hearing spread (the chain's bar)."""
    import mold_texture as T
    his_t, his_o = his_all()
    res = dict(names=T.NAMES, his=his_t.tolist(), tags={})
    chain_sd = None
    for tag in tags.split(","):
        if not (SCR / tag).exists():
            continue
        TH, TX, D, M = load_tex(tag)
        mean = np.nanmean(TX, 1)
        if TX.shape[1] > 1:
            sd = np.nanmedian(np.nanstd(TX, 1, ddof=1), 0)
            chain_sd = sd if chain_sd is None else chain_sd
        res["tags"][tag] = dict(n=int(len(mean)), dist=D.tolist(), theta=TH.tolist(), mean=mean.tolist())
    sd = chain_sd
    res["chain_sd"] = sd.tolist()
    print(f"{'measure':14s} {'his':>8s} {'bar':>6s} | " + " | ".join(f"{t}: below him, nearest gap (bars), 5-95 %" for t in res["tags"]))
    summ = {}
    for i, n in enumerate(T.NAMES):
        row = f"{n:14s} {his_t[i]:8.2f} {sd[i]:6.2f} | "
        summ[n] = {}
        for tag, r in res["tags"].items():
            x = np.asarray(r["mean"])[:, i]; x = x[np.isfinite(x)]
            below = float(np.mean(x < his_t[i])) if len(x) else np.nan
            gap = float(np.min(np.abs(x - his_t[i])) / max(sd[i], 1e-9)) if len(x) else np.nan
            lo, hi = (np.percentile(x, [5, 95]) if len(x) else (np.nan, np.nan))
            summ[n][tag] = dict(below=below, nearest_gap_bars=gap, p5=float(lo), p95=float(hi), n=int(len(x)))
            row += f"{tag}: {below:5.1%} {gap:5.1f} [{lo:7.2f},{hi:7.2f}] | "
        print(row)
    res["summary"] = summ
    (OUT / f"mold_diag_outside{chain_suffix()}.json").write_text(json.dumps(res))
    return res


def edges(n="30", tags=""):
    """Is the box big enough, and in the right place? Among the n sounds nearest him by texture (mold_diag_near, this
    chain), the share of each box number in the outer tenth of the current box's range (bottom and top), against
    the same share among all the sounds near() looked at (the draws), with the chance of so many by luck (binomial,
    one-sided). Only the current box's range counts (round 1's box v1 was narrower on w1, w3, ln_size, asp_db)."""
    import mold_box as B
    from scipy import stats
    d = json.loads((OUT / f"mold_diag_near{chain_suffix()}.json").read_text())
    td = np.asarray(d["tdist"], float); TH = np.asarray(d["theta"], float); TG = np.asarray(d["tag"])
    keep = np.isfinite(td) & (np.isin(TG, tags.split(",")) if tags else True)
    td, TH, TG = td[keep], TH[keep], TG[keep]
    n = int(n)
    o = np.argsort(td)[:n]
    span = B.HI - B.LO
    lo_b, hi_b = B.LO + 0.1 * span, B.HI - 0.1 * span
    rows = []
    for j, nm in enumerate(B.NAMES):
        for side, m_all in (("bottom", TH[:, j] <= lo_b[j]), ("top", TH[:, j] >= hi_b[j])):
            p0 = float(np.mean(m_all)); k = int(np.sum(m_all[o]))
            pv = float(stats.binom.sf(k - 1, n, p0)) if p0 > 0 else (0.0 if k else 1.0)
            rows.append(dict(name=nm, side=side, near=k / n, draws=p0, p=pv))
    rows.sort(key=lambda r: r["p"])
    print(f"the {n} texture-nearest ({len(td)} sounds; nearest {td[o[0]]:.2f}, {n}-th {td[o[-1]]:.2f} bars), share in the "
          f"outer tenth of the box's range:")
    for r in rows[:12]:
        print(f"  {r['name']:11s} {r['side']:6s}  nearest {r['near']:5.0%}  draws {r['draws']:5.0%}  chance {r['p']:.3f}")
    (OUT / f"mold_diag_edges{chain_suffix()}.json").write_text(json.dumps(dict(n=n, rows=rows), indent=1))
    return rows


READABLE = None   # the texture measures his chain lets through (docs/MOLD_DIAGNOSIS.md): set in near()


def near(tags="r3,f1", cuts="3,4,5", label=""):
    """The box's sounds near him in the tonal measures (distance under each cut, in bars): his texture against
    theirs. Bars: each measure's hearing-to-hearing spread among the sounds under the widest cut (the chain's), plus
    the level's and margin where known. Also a texture distance (RMS of the gaps in bars over the measures his
    chain lets through) and the nearest sounds by it."""
    import mold_texture as T
    his_t, _ = his_all()
    TH, TX, D, M, TG = [], [], [], [], []
    for tag in tags.split(","):
        if not (SCR / tag).exists():
            continue
        th, tx, d, m = load_tex(tag)
        TH.append(th); TX.append(tx); D.append(d); M.append(m); TG += [tag] * len(d)
    Hm = max(t.shape[1] for t in TX)
    TX = [np.concatenate([t, np.full((t.shape[0], Hm - t.shape[1], t.shape[2]), np.nan)], 1) for t in TX]
    TH, TX, D = np.concatenate(TH), np.concatenate(TX), np.concatenate(D)
    TG = np.array(TG)
    mean = np.nanmean(TX, 1)
    cuts = [float(c) for c in cuts.split(",")]
    wide = D < max(cuts)
    sd = np.nanmedian(np.nanstd(TX[wide], 1, ddof=1), 0)
    # the measures his chain lets through (the fakes: the breath between harmonics and the voice's spectrum above
    # 6 kHz sit on the chain's floor)
    use = np.array([not (n in ("ap_6-8k", "ap_8-12k", "vo_6-8k", "vo_8-12k")) for n in T.NAMES])
    gap = (mean - his_t) / np.maximum(sd, 1e-9)
    tdist = np.sqrt(np.nanmean(gap[:, use] ** 2, 1))
    res = dict(names=T.NAMES, his=his_t.tolist(), bar=sd.tolist(), use=use.tolist(), cuts={})
    print(f"bars: the hearing-to-hearing spread among the {int(wide.sum())} sounds under {max(cuts):g} bars")
    for c in cuts:
        sel = D < c
        print(f"\n== {int(sel.sum())} sounds under {c:g} bars (tonal) ==")
        print(f"{'measure':14s} {'his':>8s} {'bar':>6s} {'below him':>10s} {'median gap':>11s} {'nearest gap':>12s}  range (5-95 %)")
        out = {}
        for i, n in enumerate(T.NAMES):
            x = mean[sel, i]; x = x[np.isfinite(x)]
            if not len(x):
                continue
            g = (x - his_t[i]) / max(sd[i], 1e-9)
            out[n] = dict(below=float(np.mean(x < his_t[i])), median_gap=float(np.median(g)),
                          nearest_gap=float(g[np.argmin(np.abs(g))]), p5=float(np.percentile(x, 5)), p95=float(np.percentile(x, 95)))
            flag = "" if use[i] else "  (chain's floor)"
            print(f"{n:14s} {his_t[i]:8.2f} {sd[i]:6.2f} {out[n]['below']:10.1%} {out[n]['median_gap']:+11.1f} {out[n]['nearest_gap']:+12.1f}  [{out[n]['p5']:.2f}, {out[n]['p95']:.2f}]{flag}")
        res["cuts"][str(c)] = dict(n=int(sel.sum()), per=out)
    o = np.argsort(tdist)
    print("\nnearest by texture (RMS gap over the readable texture measures, bars) and their tonal distance:")
    for k in o[:10]:
        print(f"  texture {tdist[k]:5.2f}  tonal {D[k]:5.2f}  ({TG[k]})")
    print("nearest by tonal and their texture distance:")
    for k in np.argsort(D)[:10]:
        print(f"  tonal {D[k]:5.2f}  texture {tdist[k]:5.2f}  ({TG[k]})")
    res["tdist"] = tdist.tolist(); res["dist"] = D.tolist(); res["tag"] = TG.tolist(); res["theta"] = TH.tolist()
    res["mean"] = mean.tolist()
    (OUT / f"mold_diag_near{chain_suffix()}{label}.json").write_text(json.dumps(res))


ANAT_NAMES = ["scale", "length", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt"]
ANAT_STEP = [0.3, 0.1, 1.0, 1.0, 1.0, 1.0, 1.0, 3.0]


def _anat_one(args):
    """One near mouth with one held anatomy number moved (level 2), heard through his chain twice: texture, the
    tonal measures and distance."""
    key, theta, seed, j, d = args
    import mold_box as B
    import mold_gel as G
    import mold_hm as HM
    import mold_texture as T
    out = SCR / ("anat" + chain_suffix()) / f"{key}_{j}_{d:+.2f}.npz"
    if out.exists():
        return str(out)
    B.climber()
    base = np.asarray(json.loads((OUT / "build_b7_d7_g4_ee16.json").read_text())["need"][B.ST]["anat"], float)
    a = base.copy()
    if j >= 0:
        a[j] += d
    B._CL["anat"] = a
    try:
        tb = B.Tube(np.asarray(theta, float)[B.I_TUBE], 2)
        p, t_a, sw = B.render(tb, np.asarray(theta, float), seed=int(seed))
    except Exception:
        p = None
    if p is None or not np.all(np.isfinite(p)):
        np.savez(out, ok=False)
        return str(out)
    heard = [G.chain([p], t_a, seed=int(seed) + 31 * k)[0] for k in range(2)]
    tex = np.array([T.measure(y)[1] for y in heard])
    X = np.array([G.read(y) for y in heard], np.float64)
    dist = HM.dist(X)
    v, Mm, _ = HM.measures(X, high=True)
    np.savez(out, ok=True, tex=tex, dist=dist, tonal=np.where(v[:, None], Mm, np.nan), anat=a)
    return str(out)


def anat(n="8", workers="4"):
    """The held anatomy moved: the n mouths nearest him by texture (mold_diag_near.json), each of the 8 held numbers
    moved down and up by ANAT_STEP, and unmoved (level 2)."""
    import multiprocessing as mp
    import mold_box as B
    d = json.loads((OUT / f"mold_diag_near{chain_suffix()}.json").read_text())
    td = np.array(d["tdist"]); TH = np.array(d["theta"]); tg = d["tag"]
    o = np.argsort(np.where(np.isfinite(td), td, np.inf))[:int(n)]
    # each mouth's seed: from its stored round file
    seeds = {}
    for tag in set(tg[k] for k in o):
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            for th_, sd in zip(z["theta"], z["seeds"]):
                seeds[tuple(np.round(th_, 9))] = int(sd)
    jobs = []
    for k in o:
        sd = seeds.get(tuple(np.round(TH[k], 9)), 1)
        key = f"m{k}"
        jobs.append((key, TH[k].tolist(), sd, -1, 0.0))
        for j, st in enumerate(ANAT_STEP):
            for sg in (-1, 1):
                jobs.append((key, TH[k].tolist(), sd, j, sg * st))
    (SCR / ("anat" + chain_suffix())).mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        for i, r in enumerate(pool.imap_unordered(_anat_one, jobs)):
            if (i + 1) % 16 == 0:
                print(f"{i + 1}/{len(jobs)} {time.time() - t0:.0f} s", flush=True)
    anat_report(n)


def anat_report(n="8"):
    import mold_texture as T
    d = json.loads((OUT / f"mold_diag_near{chain_suffix()}.json").read_text())
    his_t = np.array(d["his"]); bar = np.array(d["bar"]); use = np.array(d["use"])
    td = np.array(d["tdist"])
    o = np.argsort(np.where(np.isfinite(td), td, np.inf))[:int(n)]
    key_m = ["h1h2", "pulse_8-12k", "pulse_4-8k", "decay_0.2-1k", "crest_1-2k", "slope", "unst_6-8k", "vo_1-2k"]
    ix = [T.NAMES.index(k) for k in key_m]
    def load(k, j, dd):
        f = SCR / ("anat" + chain_suffix()) / f"m{k}_{j}_{dd:+.2f}.npz"
        if not f.exists():
            return None
        z = np.load(f)
        if not bool(z["ok"]):
            return None
        g = (np.nanmean(z["tex"], 0) - his_t) / bar
        return dict(tdist=float(np.sqrt(np.nanmean(g[use] ** 2))), dist=float(np.mean(z["dist"])), g=g)
    base = {k: load(k, -1, 0.0) for k in o}
    rows = []
    print(f"moving each held number on the {n} mouths nearest him by texture (level 2): the change, median over the"
          " mouths, of the tonal distance, the texture distance, and the key texture gaps (bars; negative: nearer him)")
    print(f"{'move':22s} {'tonal':>7s} {'texture':>8s} " + " ".join(f"{k[:11]:>11s}" for k in key_m))
    for j, (nm, st) in enumerate(zip(ANAT_NAMES, ANAT_STEP)):
        for sg in (-1, 1):
            ch = []
            for k in o:
                b, m = base[k], load(k, j, sg * st)
                if b is None or m is None:
                    continue
                ch.append([m["dist"] - b["dist"], m["tdist"] - b["tdist"]] +
                          [abs(m["g"][i]) - abs(b["g"][i]) for i in ix])
            if not ch:
                continue
            med = np.nanmedian(ch, 0)
            rows.append(dict(name=nm, d=sg * st, n=len(ch), median_change=med.tolist()))
            print(f"{nm + f' {sg * st:+g}':22s} {med[0]:+7.2f} {med[1]:+8.2f} " + " ".join(f"{x:+11.2f}" for x in med[2:]))
    bl = [b for b in base.values() if b]
    print("unmoved: tonal", np.round([b["dist"] for b in bl], 2), "texture", np.round([b["tdist"] for b in bl], 2))
    (OUT / f"mold_diag_anat{chain_suffix()}.json").write_text(json.dumps(dict(key=key_m, rows=rows, n=int(n)), indent=1))


def _pitch(p):
    import mold_box as B
    import mold_texture as T
    lead = int(B.LEAD * SR); n_u = int((B.SEG[1] - B.SEG[0]) * SR)
    m, _ = T.marks_of(p[lead:lead + n_u])
    return float(1.0 / np.median(np.diff(m))) if m is not None and len(m) > 4 else np.nan


def _f0_gel(p):
    """The pitch of a dry render's ũ span as the gel reads it: mold_hm's harmonic sieve on the reader's numbers (the
    quantity his tonal "log pitch" is compared on); NaN where the sieve finds no clear harmonics. (05:48: the
    autocorrelation below jumped with the seed on the nearest mouths, e.g. 166 and 226 Hz where the marks read 305.)"""
    import mold_box as B
    import mold_gel as G
    import mold_hm as HM
    lead = int(B.LEAD * SR); n_u = int((B.SEG[1] - B.SEG[0]) * SR)
    # the sieve's own grid is his pitch ± 15 %, too narrow to steer a search: a wide grid (a sieve scores about 0 at
    # half or double the pitch), and the pitch counted only where the cycle marks agree within 6 %
    grid = np.geomspace(100.0, 1500.0, 400)
    sp = HM.sieve_pitch(G.read(np.asarray(p[lead:lead + n_u], float))[None].astype(np.float64), grid=grid)
    if not sp[0, 1] > HM.HARM_MIN:
        return np.nan
    fm = _pitch(p)
    return float(sp[0, 0]) if np.isfinite(fm) and abs(np.log(sp[0, 0] / fm)) < np.log(1.06) else np.nan


def _f0_ac(p):
    """(Not used: unreliable on sounds with strong breath, 05:48.) The pitch of a dry render's ũ span by normalized
    autocorrelation (120-900 Hz, 30 ms windows every 10 ms): the
    median over frames whose peak is at least 0.5; NaN if fewer than half the frames are voiced."""
    import mold_box as B
    lead = int(B.LEAD * SR); n_u = int((B.SEG[1] - B.SEG[0]) * SR)
    y = np.asarray(p[lead:lead + n_u], float); y = y - y.mean()
    win, hop = int(0.03 * SR), int(0.01 * SR)
    lo, hi = int(SR / 900.0), int(SR / 120.0)
    f0s = []
    hw = np.hanning(win)
    cw = np.correlate(hw, hw, "full")[win - 1:]; cw = cw / cw[0]     # the window's own (Boersma 1993)
    for s0 in range(0, len(y) - win + 1, hop):
        w = y[s0:s0 + win] * hw
        c = np.correlate(w, w, "full")[win - 1:]
        c = c / (c[0] + 1e-30) / np.maximum(cw, 1e-3)
        j = lo + int(np.argmax(c[lo:hi]))
        if c[j] >= 0.5:
            a, b, cc = c[j - 1], c[j], c[j + 1]
            d = 0.5 * (a - cc) / (a - 2 * b + cc) if (a - 2 * b + cc) != 0 else 0.0
            f0s.append(SR / (j + d))
    n = len(range(0, len(y) - win + 1, hop))
    return float(np.median(f0s)) if len(f0s) >= max(1, n // 2) else np.nan


def _sweep_one(args):
    """One near mouth: the folds' size stepped, the stiffness re-solved at each size for his pitch (level 2); each
    heard twice: texture, tonal measures and distance."""
    key, theta, seed, sizes, f_his, sweep_dir = args
    import mold_box as B
    import mold_gel as G
    import mold_hm as HM
    import mold_texture as T
    out = SCR / sweep_dir / f"{key}.json"
    if out.exists():
        return str(out)
    th0 = np.asarray(theta, float)
    tb = B.Tube(th0[B.I_TUBE], 2)
    js, jk = B.NAMES.index("ln_size"), B.NAMES.index("ln_stiff")
    rows = []
    for ls in sizes:
        th = th0.copy(); th[js] = ls
        # the stiffness for his pitch (fixed 05:10 and 05:48, docs/MOLD_DIAGNOSIS.md): the pitch by the gel's sieve on
        # the ũ (the cycle marks and then the autocorrelation failed on sounds not cleanly voiced), a grid over the stiffness, then the secant between
        # the two grid points that bracket his pitch
        def f(k):
            th[jk] = k
            try:
                p, t_a, sw = B.render(tb, th, seed=int(seed))
            except Exception:
                p = None
            f0 = _f0_gel(p) if p is not None and np.all(np.isfinite(p)) else np.nan
            return (np.log(f0) - np.log(f_his)) if np.isfinite(f0) else np.nan, p
        grid = np.arange(-4.0, 4.01, 1.0)
        G_ = [f(k) for k in grid]
        E = np.array([g[0] for g in G_])
        cand = [(abs(e), k, g[1]) for e, k, g in zip(E, grid, G_) if np.isfinite(e)]
        best = min(cand, key=lambda c: c[0]) if cand else (np.inf, th0[jk], None)
        for i in range(len(grid) - 1):
            if np.isfinite(E[i]) and np.isfinite(E[i + 1]) and E[i] * E[i + 1] < 0:
                k0, e0, k1, e1 = grid[i], E[i], grid[i + 1], E[i + 1]
                for _ in range(4):
                    k2 = float(k1 - e1 * (k1 - k0) / (e1 - e0)) if e1 != e0 else 0.5 * (k0 + k1)
                    e2, p2 = f(k2)
                    if not np.isfinite(e2):
                        break
                    if abs(e2) < best[0]:
                        best = (abs(e2), k2, p2)
                    if e2 * e0 < 0:
                        k1, e1 = k2, e2
                    else:
                        k0, e0 = k2, e2
                    if best[0] < 0.01:
                        break
        err, k, p = best
        pitch_grid = [float(e) for e in E]
        if p is None:
            rows.append(dict(ln_size=float(ls), ok=False)); continue
        th[jk] = k
        heard = [G.chain([p], B.SEG[0] - B.LEAD, seed=int(seed) + 17 * q)[0] for q in range(2)]
        tex = np.nanmean([T.measure(y)[1] for y in heard], 0)
        X = np.array([G.read(y) for y in heard], np.float64)
        rows.append(dict(ln_size=float(ls), ln_stiff=float(k), pitch_err_cents=float(1200 * err / np.log(2)), ok=True,
                         pitch_grid_cents=[float(1200 * e / np.log(2)) for e in pitch_grid],
                         dist=float(np.mean(HM.dist(X))), tex=tex.tolist()))
    out.write_text(json.dumps(dict(key=key, theta=th0.tolist(), rows=rows)))
    return str(out)


def sweep(n="4", workers="4", near_file=""):
    """The folds' size along his pitch, on the n mouths nearest him by texture (mold_diag_near.json, or near_file:
    another near list, e.g. the one a seal named; its results then carry that file's name)."""
    import multiprocessing as mp
    import mold_box as B
    import mold_texture as T
    global _SWEEP_DIR
    _SWEEP_DIR = "sweep" + chain_suffix() + (("_" + Path(near_file).stem) if near_file else "")
    d = json.loads((Path(near_file) if near_file else OUT / f"mold_diag_near{chain_suffix()}.json").read_text())
    td = np.array(d["tdist"]); TH = np.array(d["theta"]); tg = d["tag"]
    his_t = np.array(d["his"]); bar = np.array(d["bar"]); use = np.array(d["use"])
    o = np.argsort(np.where(np.isfinite(td), td, np.inf))[:int(n)]
    seeds = {}
    for tag in set(tg[k] for k in o):
        for fn in sorted((B.SCR / tag).glob("b*.npz")):
            z = np.load(fn)
            for th_, sd in zip(z["theta"], z["seeds"]):
                seeds[tuple(np.round(th_, 9))] = int(sd)
    f_his = 266.4
    sizes = [-2.3, -1.9, -1.3, -0.7, -0.1, 0.5, 1.1]
    jobs = [(f"m{k}", TH[k].tolist(), seeds.get(tuple(np.round(TH[k], 9)), 1), sizes, f_his) for k in o]
    (SCR / _SWEEP_DIR).mkdir(parents=True, exist_ok=True)
    jobs = [j + (_SWEEP_DIR,) for j in jobs]
    with mp.get_context("spawn").Pool(int(workers)) as pool:
        list(pool.imap_unordered(_sweep_one, jobs))
    key_m = ["h1h2", "pulse_8-12k", "pulse_4-8k", "decay_0.2-1k", "crest_1-2k", "slope", "vo_1-2k", "jitter"]
    ix = [T.NAMES.index(k) for k in key_m]
    res = []
    print("the folds' size along his pitch (level 2): tonal distance, texture distance, and key gaps (bars)")
    for k in o:
        r = json.loads((SCR / _SWEEP_DIR / f"m{k}.json").read_text())
        print(f"mouth m{k} (its own size {r['theta'][B.NAMES.index('ln_size')]:+.2f}):")
        print(f"  {'ln_size':>7s} {'stiff':>6s} {'cents':>6s} {'tonal':>6s} {'texture':>7s} " + " ".join(f"{q[:11]:>11s}" for q in key_m))
        for row in r["rows"]:
            if not row.get("ok"):
                print(f"  {row['ln_size']:+7.2f} broke"); continue
            g = (np.array(row["tex"]) - his_t) / bar
            row["tdist"] = float(np.sqrt(np.nanmean(g[use] ** 2)))
            row["gaps"] = {q: float(g[i]) for q, i in zip(key_m, ix)}
            print(f"  {row['ln_size']:+7.2f} {row['ln_stiff']:+6.2f} {row['pitch_err_cents']:6.0f} {row['dist']:6.2f} {row['tdist']:7.2f} " + " ".join(f"{g[i]:+11.1f}" for i in ix))
        res.append(r)
    (OUT / f"mold_diag_{_SWEEP_DIR}.json").write_text(json.dumps(dict(key=key_m, mouths=res), indent=1))


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
