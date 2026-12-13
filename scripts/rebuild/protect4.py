"""Step 3c, Hummy Bnuy's nose (Da Boss 12-13: "what if instead of making his nose smaller, he can just scrunch his
nose? ... You should do a full sinus rework so Hummy Bnuy can really be born"; then "let him scrunch as much as
needed to make an N").

What changes from protect3.py's end point (models/candidates/full_nose_protected.json):
  - his nose back to the data's size (every size factor x1: Corley's rabbits scaled to his 1.49 kg, Xi's nostrils);
    the narrowing the n's asked for comes from his own nose's muscles instead: a SCRUNCH per n, each nostril (and
    the last 0.6 cm of each side, the vestibule, which follows it) narrowed from rest (x1) down to nearly shut
    (x0.005, about 0.0002 cm2): as much as the n needs, no artificial limit. His m and vowels stay at rest;
  - the full sinus rework, from the anatomy (docs/BUN_REBUILD.md §12):
      * each side's maxillary sinus as the rabbit has it: TWO chambers (dorsal and ventral, either side of the
        nasolacrimal canal, joined), one oval opening at the base of the dorsal chamber at the back of the
        ethmoturbinates (Ozkadif & Eken 2012); its volume inside the data (Bakici 2020 scaled: 0.31-0.40 cm3 a
        side; searched 0.30-0.41); the split and the join searched (the data do not give them); its opening in
        the back third of the passage;
      * the dorsal conchal sinus inside its data (0.105-0.14 cm3 a side; searched 0.104-0.14);
      * the olfactory dead-end as built (Corley 2009); no frontal, sphenoid or ethmoid sinus (none in an adult
        rabbit); the cheek space kept.
The ladder first (each part added alone, the articulators held, so each step is an isolating A/B), then the
protected search (protect3.py's rules, Da Boss 12-02) from the ladder's end, then each part taken back out alone.
Writes out/rebuild/protect4.json and models/candidates/hummy_nose_scrunch.json (a labelled candidate; nothing
adopted). Run from the repo root: python scripts/rebuild/protect4.py [budget of counted attempts]
NOISE_1212=1: each sound's measuring-noise allowance capped at 12-12's (the m's at 0.03 dB), so no sound can drift
inside an allowance inflated by settings sitting on sharp spots; writes *_strict."""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
from scipy.optimize import minimize_scalar

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import protect3 as P3     # noqa: E402  (its rules, its measuring noise)
D, B, C, T, TAGS = P3.D, P3.B, P3.C, P3.T, P3.TAGS
rule, violation, eps = P3.rule, P3.violation, P3.eps

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
CAP = int(os.environ.get("CAP", 3 * BUDGET))
POP, SIG, STUCK = 16, float(os.environ.get("SIGMA", 0.05)), 15
TAG = "_strict" if os.environ.get("NOISE_1212") == "1" else ""   # NOISE_1212=1: each sound's allowance <= 12-12's
FIX = list(TAGS)
FIXED = P3.FIXED                                     # chink, cheek, wall thickness: protect3's (from capacity3d)
CAND = json.load(open(ROOT / "models/candidates/full_nose_protected.json"))
SIZES = ("length_x", "vol_x", "nostril_x", "duct_len_x", "duct_area_x", "do2_vol_x", "do2_surf_x")
LG_SCRUNCH = (np.log10(0.005), 0.0)                  # rest (x1) down to nearly shut (x0.005)

# the shared nose: (name, low, high); the sizes are the data's (x1), not searched
SHARED = [("ostium_L", 0.001, 0.04), ("ostium_R", 0.001, 0.04), ("recess_L", 0.30, 0.41), ("recess_R", 0.30, 0.41),
          ("congest", 0.5, 0.9), ("do2_neck", 0.002, 0.012), ("dcs_vol", 0.104, 0.14),
          ("site_do2", 1, 5), ("site_recess", 1, 5), ("site_dcs", 5, 10),
          ("max_split", 0.3, 0.7), ("lg_link", -3.0, np.log10(0.2))]
NS = len(SHARED)


def pose_keys(lab):
    return P3.pose_keys(lab) + (["lg_scrunch"] if lab == "n" else [])


PK = [pose_keys(t["lab"]) for t in T]
OFF = np.cumsum([0] + [len(k) for k in PK])
NU = int(OFF[-1]) + NS


def lohi():
    lo, hi = [], []
    for ks in PK:
        for k in ks:
            if k == "lg_scrunch":
                lo.append(LG_SCRUNCH[0]); hi.append(LG_SCRUNCH[1])
            else:
                lo.append(D.PLO[k]); hi.append(1.0)
    return np.array(lo + [q[1] for q in SHARED], float), np.array(hi + [q[2] for q in SHARED], float)


LO, HI = lohi()


def decode(u):
    x = LO + np.clip(u, 0, 1) * (HI - LO)
    poses = [dict(zip(ks, x[OFF[i]:OFF[i + 1]])) for i, ks in enumerate(PK)]
    return poses, dict(zip([q[0] for q in SHARED], x[OFF[-1]:]))


def encode(poses, sh):
    x = np.r_[np.concatenate([[p[k] for k in ks] for p, ks in zip(poses, PK)]), [sh[q[0]] for q in SHARED]]
    return np.clip((x - LO) / (HI - LO), 0, 1)


def full_of(sh, scrunch=1.0, two=True, sizes=None):
    """rabbit_full's settings. two: the maxillary sinus as two chambers (else one, as protect3); sizes: the size
    factors (None = the data's, x1)."""
    sites = dict(do2=int(round(sh["site_do2"])), recess=int(round(sh["site_recess"])), dcs=int(round(sh["site_dcs"])))
    if len(set(sites.values())) < 3:
        return None
    cheek = (FIXED["cheek_vol"], FIXED["cheek_open"]) if FIXED["cheek_vol"] > 1e-3 else None
    f = dict(congest=sh["congest"], recess_L=(sh["ostium_L"], 0.1, sh["recess_L"]), recess_R=(sh["ostium_R"], 0.1, sh["recess_R"]),
             do2_neck=sh["do2_neck"], dcs=(0.04, 0.1, sh["dcs_vol"]), cheek=cheek, sites=sites, scrunch=float(scrunch),
             max_split=float(sh["max_split"]) if two else None, max_link=float(10 ** sh["lg_link"]) if two else 0.02)
    f.update({k: (1.0 if sizes is None else sizes[k]) for k in SIZES})
    return f


def sound(i, pose, sh, detail=False, two=True, sizes=None):
    """Murmur i: its score (dB) and, with detail, tones rms and bands vs his. pose may carry lg_scrunch."""
    t = T[i]; d = dict(pose); s = 10 ** d.pop("lg_scrunch", 0.0)
    f = full_of(sh, s, two, sizes)
    if f is None:
        return None
    B.LAMBDA = FIXED["lam"]; B.setup(D.PARTS, f)
    if t["lab"] == "m":
        d.update(tip=0.0, lips=0.0, folds=1.0)
    drive = D.soften(B.opening_at(D.OPS, t["f0"], C.DUR), D.SOFT_MS.get(TAGS[i], 0.0)) + FIXED["chink_mm2"] / 100.0
    y, U = B.held(B.frame(B.P3(**d), D.PARTS), drive, C.DUR, D.PARTS)
    if not np.all(np.isfinite(y)) or np.abs(y).max() > 50:
        return None
    lv = C.tones_of(y, t["f0"]); bd = C.bands_of(y, t["f0"]); e = C.err(lv, t)
    r = np.r_[e, 2.0 * (bd - np.array(t["bands"]))]; sc = float(np.sqrt(np.mean(r ** 2)))
    if not detail:
        return sc
    return dict(score=round(sc, 3), tones_rms=round(float(np.sqrt(np.mean(e ** 2))), 2),
                band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])], scrunch=round(s, 4))


def scores(u):
    poses, sh = decode(u); S = {}
    for i, g in enumerate(TAGS):
        v = sound(i, poses[i], sh)
        if v is None:
            return None
        S[g] = v
    return S


def details(u, **kw):
    poses, sh = decode(u)
    return {g: sound(i, poses[i], sh, detail=True, **kw) for i, g in enumerate(TAGS)}


def dims_of(i):
    return np.r_[np.arange(OFF[i], OFF[i + 1]), np.arange(OFF[-1], NU)]


def wobble(u, rng, n=8):
    R = [scores(np.clip(u + rng.normal(0, 0.001, len(u)), 0, 1)) for _ in range(n)]
    R = [r for r in R if r is not None]
    return {g: float(np.std([r[g] for r in R])) for g in TAGS}


def _show(name, Dd):
    print(f"  {name}: " + " | ".join(f"{g} {Dd[g]['score']:.2f} (tones {Dd[g]['tones_rms']:.2f}, bands {Dd[g]['band_err']}"
                                     + (f", scrunch x{Dd[g]['scrunch']:.3f}" if Dd[g]["scrunch"] != 1 else "") + ")" for g in TAGS)
          + f" | total {sum(Dd[g]['score'] for g in TAGS):.2f}", flush=True)


def best_scrunch(i, pose, sh, sizes=None, two=True):
    """One n's own scrunch, its articulators held: a sweep from rest to nearly shut, then refined. Returns
    (lg_scrunch, score, the sweep)."""
    grid = np.linspace(LG_SCRUNCH[1], LG_SCRUNCH[0], 14)
    sw = []
    for lg in grid:
        v = sound(i, dict(pose, lg_scrunch=lg), sh, sizes=sizes, two=two); sw.append((round(10 ** lg, 4), None if v is None else round(v, 3)))
    ok = [(lg, v) for lg, (_, v) in zip(grid, sw) if v is not None]
    lg0 = min(ok, key=lambda q: q[1])[0]; step = grid[0] - grid[1]
    lo_, hi_ = max(LG_SCRUNCH[0], lg0 - step), min(LG_SCRUNCH[1], lg0 + step)
    r = minimize_scalar(lambda lg: sound(i, dict(pose, lg_scrunch=lg), sh, sizes=sizes, two=two) or 1e3,
                        bounds=(lo_, hi_), method="bounded", options=dict(xatol=0.01))
    best = min([(lg0, min(v for _, v in ok)), (float(r.x), float(r.fun))], key=lambda q: q[1])
    return best[0], best[1], sw


if __name__ == "__main__":
    import cma
    FIXED.update(CAND["fixed"])
    c_sh = CAND["shared"]; c_po = [{k: float(CAND["poses"][g][k]) for k in P3.PK[i]} for i, g in enumerate(TAGS)]
    c_sizes = {k: float(c_sh[k]) for k in SIZES}
    out = dict(ladder={}, sweeps={})
    # ---- the ladder: one part at a time, the articulators held (isolating A/Bs) ----
    print("THE LADDER (articulators held at protect3's end):", flush=True)
    L = {}
    L["L0 protect3's end (nose x0.85 volume, x0.89 nostrils)"] = {g: sound(i, c_po[i], c_sh, True, two=False, sizes=c_sizes) for i, g in enumerate(TAGS)}
    L["L1 his nose back to the data's size"] = {g: sound(i, c_po[i], c_sh, True, two=False) for i, g in enumerate(TAGS)}
    sh2 = dict(c_sh, recess_L=float(np.clip(c_sh["recess_L"], 0.30, 0.41)), recess_R=float(np.clip(c_sh["recess_R"], 0.30, 0.41)),
               dcs_vol=float(np.clip(c_sh["dcs_vol"], 0.104, 0.14)), site_recess=float(np.clip(c_sh["site_recess"], 1, 5)),
               max_split=0.5, lg_link=float(np.log10(0.2)))
    L["L2 + sinus volumes inside the data"] = {g: sound(i, c_po[i], sh2, True, two=False) for i, g in enumerate(TAGS)}
    L["L3 + each maxillary sinus as two chambers (half and half, wide join)"] = {g: sound(i, c_po[i], sh2, True) for i, g in enumerate(TAGS)}
    po4 = [dict(p) for p in c_po]
    for i, t in enumerate(T):
        if t["lab"] == "n":
            lg, v, sw = best_scrunch(i, c_po[i], sh2); po4[i]["lg_scrunch"] = lg; out["sweeps"][TAGS[i]] = sw
            print(f"  {TAGS[i]} scrunch sweep (x, score): {sw}; best x{10 ** lg:.4f} -> {v:.3f}", flush=True)
    L["L4 + each n's own scrunch (his m at rest)"] = {g: sound(i, po4[i], sh2, True) for i, g in enumerate(TAGS)}
    # the comparison Da Boss's question asks: the scrunch with the SMALLER nose kept too
    po_s = [dict(p) for p in c_po]
    for i, t in enumerate(T):
        if t["lab"] == "n":
            lg, v, sw = best_scrunch(i, c_po[i], c_sh, sizes=c_sizes, two=False); po_s[i]["lg_scrunch"] = lg
            out["sweeps"][TAGS[i] + " (smaller nose)"] = sw
    L["(compare) protect3's smaller nose + each n's own scrunch"] = {g: sound(i, po_s[i], c_sh, True, two=False, sizes=c_sizes) for i, g in enumerate(TAGS)}
    for k, v in L.items():
        _show(k, v)
    out["ladder"] = L
    if os.environ.get("LADDER_ONLY") == "1":
        json.dump(out, open(ROOT / "out/rebuild/protect4_ladder.json", "w"), indent=1); sys.exit(0)
    # ---- the protected search from the ladder's end ----
    for p in po4:
        p.setdefault("lg_scrunch", 0.0)
    u_inc = encode([{k: p[k] for k in ks} for p, ks in zip(po4, PK)], sh2)
    with Pool(4) as pool:
        S_start = scores(u_inc)
        P3.NOISE.update(wobble(u_inc, np.random.default_rng(13)))
        if os.environ.get("NOISE_1212") == "1":   # the allowance capped at 12-12's (protect3's start): the settings left on
            for g in TAGS:                         # sharp spots make the wobble 5x bigger, which would let his m drift
                P3.NOISE[g] = min(P3.NOISE[g], CAND["noise_db"][g] / 2.0)
        D_start = details(u_inc)
        _show("search start (= L4)", D_start)
        print("measuring noise (2 x wobble, dB):", {g: round(eps(g), 3) for g in TAGS}, flush=True)
        S_inc = dict(S_start); log = dict(S_start=S_start, noise={g: eps(g) for g in TAGS}, accepted=[], counted=0, refused=0, unstable=0)
        stuck, since, total, gen, t0, es, es_aim = set(), 0, 0, 0, time.time(), None, None
        while log["counted"] < BUDGET and total < CAP:
            live = [k for k in FIX if k not in stuck]
            if not live:
                print("every sound is stuck: stopping", flush=True); break
            ns = [k for k in live if k.startswith("n")]
            aim = max(ns or live, key=lambda k: S_inc[k]); i = TAGS.index(aim); dims = dims_of(i); gen += 1
            if es is None or es_aim != aim:
                es = cma.CMAEvolutionStrategy(u_inc[dims], SIG, {"bounds": [0, 1], "popsize": POP, "verbose": -9, "seed": 9 + gen})
                es_aim = aim
            X_ = es.ask(); U = []
            for x in X_:
                u = u_inc.copy(); u[dims] = x; U.append(u)
            R = pool.map(scores, U); total += len(U); fit, best = [], None
            for u, S in zip(U, R):
                if S is None:
                    log["unstable"] += 1; fit.append(1e3); continue
                ok, gain, tot = rule(S, S_inc, S_start, aim)
                fit.append(S[aim] + 0.1 * float(np.mean(list(S.values()))) + 3.0 * violation(S, S_inc, S_start, aim))
                if not ok:
                    log["refused"] += 1; continue
                log["counted"] += 1
                if gain > eps(aim) and tot > 0 and (best is None or gain > best[1]):
                    best = (np.array(u), gain, S)
            es.tell(X_, fit)
            if best is not None:
                u_new, gain, S_new = best
                ch = {k: round(S_inc[k] - S_new[k], 3) for k in S_new}
                log["accepted"].append(dict(gen=gen, aim=aim, gain=round(gain, 3), changes=ch, total=round(sum(S_new.values()), 3)))
                u_inc, S_inc = u_new, S_new; stuck.clear(); since = 0; es = None
                print(f"gen {gen}: aimed at {aim}, accepted (gain {gain:.2f} dB); " + " ".join(f"{k} {v:.2f}" for k, v in S_inc.items())
                      + f"; counted {log['counted']}, refused {log['refused']}, {time.time() - t0:.0f} s", flush=True)
            else:
                since += 1
                if since >= STUCK:
                    stuck.add(aim); since = 0
                    print(f"gen {gen}: {aim} stuck ({STUCK} rounds without an allowed gain): aiming at the next worst", flush=True)
                if gen % 10 == 0:
                    print(f"gen {gen}: aimed at {aim}; " + " ".join(f"{k} {v:.2f}" for k, v in S_inc.items())
                          + f"; counted {log['counted']}, refused {log['refused']}, {time.time() - t0:.0f} s", flush=True)
        D_final = details(u_inc)
    poses, sh = decode(u_inc)
    _show("final", D_final)
    print("shared nose:", {k: round(float(v), 4) for k, v in sh.items()}, flush=True)
    # ---- each part taken back out alone, at the final point (isolating: nothing re-fitted) ----
    p_start, sh_start = decode(encode([{k: p[k] for k in ks} for p, ks in zip(po4, PK)], sh2))
    rev = {}
    rest = [{k: v for k, v in p.items() if k != "lg_scrunch"} for p in poses]
    rev["scrunch back to rest (the n's)"] = {g: sound(i, rest[i], sh, True) for i, g in enumerate(TAGS)}
    rev["one-chamber maxillary sinus (same volume)"] = {g: sound(i, poses[i], sh, True, two=False) for i, g in enumerate(TAGS)}
    sh_j = dict(sh, max_split=sh_start["max_split"], lg_link=sh_start["lg_link"])
    rev["the two chambers' split and join back to the start"] = {g: sound(i, poses[i], sh_j, True) for i, g in enumerate(TAGS)}
    sh_o = dict(sh_start, max_split=sh["max_split"], lg_link=sh["lg_link"])
    rev["the other open nose parts back to the start"] = {g: sound(i, poses[i], sh_o, True) for i, g in enumerate(TAGS)}
    keep_s = [dict(p_start[i], lg_scrunch=poses[i]["lg_scrunch"]) if "lg_scrunch" in poses[i] else p_start[i] for i in range(len(TAGS))]
    rev["articulators back to the start (scrunch kept)"] = {g: sound(i, keep_s[i], sh, True) for i, g in enumerate(TAGS)}
    print("EACH PART BACK OUT ALONE (at the final point):", flush=True)
    for k, v in rev.items():
        _show(k, v)
    log.update(S_final=S_inc, start=D_start, final=D_final, total_start=sum(S_start.values()), total_final=sum(S_inc.values()),
               shared={k: float(v) for k, v in sh.items()}, poses={g: {k: float(v) for k, v in p.items()} for g, p in zip(TAGS, poses)},
               fixed=FIXED, total_tries=total, budget=BUDGET, cap=CAP, gens=gen, reverts=rev)
    out.update(search=log)
    json.dump(out, open(ROOT / f"out/rebuild/protect4{TAG}.json", "w"), indent=1, default=float)
    cand = dict(what="labelled candidate (not adopted): Hummy Bnuy's nose at the data's size, each n's own scrunch, the "
                     "maxillary sinus as two chambers (protect4.py)",
                parts=D.PARTS, voice_soften_ms=D.SOFT_MS, fixed=FIXED, sizes="the data's (x1)", shared=log["shared"],
                poses=log["poses"], scrunch={g: D_final[g]["scrunch"] for g in TAGS}, scores_start=D_start,
                scores_final=D_final, noise_db=log["noise"], ladder=L)
    json.dump(cand, open(ROOT / f"models/candidates/hummy_nose_scrunch{TAG}.json", "w"), indent=1, default=float)
    print(f"total {sum(S_start.values()):.2f} -> {sum(S_inc.values()):.2f} dB; counted {log['counted']}, refused {log['refused']}, "
          f"unstable {log['unstable']}, accepted {len(log['accepted'])}, tries {total}", flush=True)
