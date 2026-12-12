"""Step 3b, the protected search (Da Boss 12-12: "take this data and attempt to make everything go down, but use the
same rules we used a while ago that says you must fix his N's without compromising his M").

The rules are the protected search's (ROADMAP "The search's method", 2026-12-02; scripts/build/anatomy_search.py),
applied to his four held murmurs with his full nose, from capacity3d.py's best point (his m and last n closing
~1 ms more softly, Da Boss 12-10):
  - each round aims at the worst sound (the n's first; his m only when every n is stuck); all four are protected;
  - an attempt is refused if any other sound loses more than 50 % of what the aimed sound gains, if any sound ends
    worse than where this search started, or if it gains on the aimed sound while the total gets worse;
  - changes smaller than the measuring noise do not count (twice each sound's wobble under inaudible changes,
    at least 0.02 dB, measured at the start);
  - refused attempts are thrown out and not counted; they only tell the search how far they broke the rule, so it
    steers away. A hard ceiling on total tries. A counted attempt that improves the aimed sound and the total
    becomes the new best.
Each sound's score: the capacity test's (BUN_REBUILD §2): his tones re the 1st (150 Hz-4 kHz) and his bands re the
1st tone's band (0.5-1, 1-2, 2-4, 4-8 kHz, x2), the rms of all those differences, dB. There is no recogniser here
(held murmurs), so the old search's recogniser check has nothing to check.
An attempt aimed at a sound moves its own articulators (closure kept) and the shared nose:
  - the nose's open parts (capacity3d.py's ranges): each side's recess (ostium, volume), the dead-end's channel, the
    conchal sinus, the nasal cycle: one side x0.5-0.9 of the other (Da Boss asked for unequal sides, 12-10);
  - the nose's measured sizes within +-15 % (Da Boss 12-02, natural variation): passage length, flow-through volume,
    nostrils, the duct's length and area, the dead-end's volume and lining;
  - where the side spaces open (the data do not say): dead-end at passage section 1-5, recess 3-8, conchal 5-10.
Kept at the data's values (they would change his vowels, which this test cannot hear): the cheek space, the wall
thickness, the glottal gap; his voice as Da Boss set it.
Writes out/rebuild/protect3.json and models/candidates/full_nose_protected.json (a labelled candidate: the baseline
is untouched). Run from the repo root: python scripts/rebuild/protect3.py [budget of counted attempts]"""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild"))
import capacity3d as D    # noqa: E402
B, C, T, TAGS = D.B, D.C, D.T, D.TAGS

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
CAP = int(os.environ.get("CAP", 3 * BUDGET))        # hard ceiling on total tries (counted + refused)
POP, SIG, STUCK = 16, float(os.environ.get("SIGMA", 0.05)), 15
FIX = list(TAGS)                                    # aimed at, worst first (his m is the best: aimed at last)
FIXED = dict(chink_mm2=None, cheek_vol=None, cheek_open=None, lam=None)   # filled from capacity3d's best

# the shared nose: (name, low, high)
SHARED = [("ostium_L", 0.001, 0.04), ("ostium_R", 0.001, 0.04), ("recess_L", 0.15, 0.45), ("recess_R", 0.15, 0.45),
          ("congest", 0.5, 0.9), ("do2_neck", 0.002, 0.012), ("dcs_vol", 0.05, 0.14),
          ("length_x", 0.85, 1.15), ("vol_x", 0.85, 1.15), ("nostril_x", 0.85, 1.15), ("duct_len_x", 0.85, 1.15),
          ("duct_area_x", 0.85, 1.15), ("do2_vol_x", 0.85, 1.15), ("do2_surf_x", 0.85, 1.15),
          ("site_do2", 1, 5), ("site_recess", 3, 8), ("site_dcs", 5, 10)]
NS = len(SHARED)


def pose_keys(lab):
    return [k for k in D.FREE if not (lab == "m" and k in ("tip", "lips"))]


PK = [pose_keys(t["lab"]) for t in T]
OFF = np.cumsum([0] + [len(k) for k in PK])          # each sound's pose block in u, then the shared block
NU = int(OFF[-1]) + NS


def lohi():
    lo, hi = [], []
    for ks in PK:
        lo += [D.PLO[k] for k in ks]; hi += [1.0] * len(ks)
    return np.array(lo + [q[1] for q in SHARED], float), np.array(hi + [q[2] for q in SHARED], float)


LO, HI = lohi()


def decode(u):
    x = LO + np.clip(u, 0, 1) * (HI - LO)
    poses = [dict(zip(ks, x[OFF[i]:OFF[i + 1]])) for i, ks in enumerate(PK)]
    return poses, dict(zip([q[0] for q in SHARED], x[OFF[-1]:]))


def encode(poses, sh):
    x = np.r_[np.concatenate([[p[k] for k in ks] for p, ks in zip(poses, PK)]), [sh[q[0]] for q in SHARED]]
    return np.clip((x - LO) / (HI - LO), 0, 1)


def full_of(sh):
    sites = dict(do2=int(round(sh["site_do2"])), recess=int(round(sh["site_recess"])), dcs=int(round(sh["site_dcs"])))
    if len(set(sites.values())) < 3:
        return None                                   # two spaces on one section: the engine cannot wire it
    cheek = (FIXED["cheek_vol"], FIXED["cheek_open"]) if FIXED["cheek_vol"] > 1e-3 else None
    return dict(congest=sh["congest"], recess_L=(sh["ostium_L"], 0.1, sh["recess_L"]),
                recess_R=(sh["ostium_R"], 0.1, sh["recess_R"]), do2_neck=sh["do2_neck"], dcs=(0.04, 0.1, sh["dcs_vol"]),
                cheek=cheek, sites=sites, **{k: sh[k] for k in ("length_x", "vol_x", "nostril_x", "duct_len_x",
                                                               "duct_area_x", "do2_vol_x", "do2_surf_x")})


def sound(i, pose, sh, detail=False):
    """Murmur i: its score (dB) and, with detail, tones rms and bands vs his."""
    t = T[i]; f = full_of(sh)
    if f is None:
        return None
    B.LAMBDA = FIXED["lam"]; B.setup(D.PARTS, f)
    d = dict(pose)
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
                band_err=[round(float(a - b), 1) for a, b in zip(bd, t["bands"])])


def scores(u):
    poses, sh = decode(u); S = {}
    for i, g in enumerate(TAGS):
        v = sound(i, poses[i], sh)
        if v is None:
            return None
        S[g] = v
    return S


def details(u):
    poses, sh = decode(u)
    return {g: sound(i, poses[i], sh, detail=True) for i, g in enumerate(TAGS)}


NOISE = {}


def eps(k):
    """The measuring noise: changes smaller than this do not count (twice the sound's wobble, at least 0.02 dB)."""
    return max(0.02, 2.0 * NOISE.get(k, 0.0))


def violation(S, inc, start, aim):
    """How far an attempt breaks the rule (0 = allowed): it steers the search away; refused attempts are not counted."""
    d = {k: inc[k] - S[k] for k in S}; g = max(d[aim], 0.0); v = 0.0
    for k in S:
        v += max(0.0, S[k] - start[k] - eps(k))
        if k != aim:
            v += max(0.0, max(0.0, -d[k] - eps(k)) - 0.5 * g)
    return v


def rule(S, inc, start, aim):
    """Da Boss's rule. Returns (allowed, gain on the aimed sound, total gain). Scores are dB: lower is better."""
    d = {k: inc[k] - S[k] for k in S}
    gain = d[aim]; g = max(gain, 0.0)
    for k in S:
        if S[k] > start[k] + eps(k):
            return False, gain, sum(d.values())            # worse than where the search started
        if k != aim and max(0.0, -d[k] - eps(k)) > 0.5 * g:
            return False, gain, sum(d.values())            # another sound pays more than half the gain
    if gain > eps(aim) and sum(d.values()) <= 0:
        return False, gain, sum(d.values())                # gains on the aim, but the whole gets worse
    return True, gain, sum(d.values())


def dims_of(i):
    return np.r_[np.arange(OFF[i], OFF[i + 1]), np.arange(OFF[-1], NU)]


def wobble(u, rng, n=8):
    """Each sound's score under inaudible changes: every setting moved by 0.1 % of its range, at random."""
    R = [scores(np.clip(u + rng.normal(0, 0.001, len(u)), 0, 1)) for _ in range(n)]
    R = [r for r in R if r is not None]
    return {g: float(np.std([r[g] for r in R])) for g in TAGS}


if __name__ == "__main__":
    import cma
    c4 = json.load(open(ROOT / "out/rebuild/capacity3d.json")); sh4 = c4["shared"]
    FIXED.update(chink_mm2=sh4["chink_mm2"], cheek_vol=sh4["cheek_vol"], cheek_open=sh4["cheek_open"], lam=sh4["lambda"])
    sh0 = dict(ostium_L=sh4["ostium_L"], ostium_R=sh4["ostium_R"], recess_L=sh4["recess_L"], recess_R=sh4["recess_R"],
               congest=min(sh4["congest"], 0.9), do2_neck=sh4["do2_neck"], dcs_vol=sh4["dcs_vol"],
               length_x=1.0, vol_x=1.0, nostril_x=1.0, duct_len_x=1.0, duct_area_x=1.0, do2_vol_x=1.0, do2_surf_x=1.0,
               site_do2=B.FULL_SITES["do2"], site_recess=B.FULL_SITES["recess"], site_dcs=B.FULL_SITES["dcs"])
    p0 = [{k: float(c4["best"][g]["pose"][k]) for k in ks} for g, ks in zip(TAGS, PK)]
    u_inc = encode(p0, sh0)
    with Pool(4, initializer=FIXED.update, initargs=(dict(FIXED),)) as pool:
        S_start = scores(u_inc)
        NOISE.update(wobble(u_inc, np.random.default_rng(12)))
        D_start = details(u_inc)
        print("start (capacity3d's best, the sides kept unequal at x0.9):", {g: (D_start[g]["score"], D_start[g]["tones_rms"],
              D_start[g]["band_err"]) for g in TAGS}, flush=True)
        print("measuring noise (2 x wobble, dB):", {g: round(eps(g), 3) for g in TAGS}, flush=True)
        S_inc = dict(S_start); log = dict(S_start=S_start, noise={g: eps(g) for g in TAGS}, accepted=[], counted=0,
                                          refused=0, unstable=0)
        stuck, since, total, gen, t0, es, es_aim = set(), 0, 0, 0, time.time(), None, None
        while log["counted"] < BUDGET and total < CAP:
            live = [k for k in FIX if k not in stuck]
            if not live:
                print("every sound is stuck: stopping", flush=True); break
            ns = [k for k in live if k.startswith("n")]
            aim = max(ns or live, key=lambda k: S_inc[k]); i = TAGS.index(aim); dims = dims_of(i); gen += 1
            if es is None or es_aim != aim:   # a new aim: a search over its own settings, centred on the current best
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
                    log["refused"] += 1; continue               # refused: thrown out, not counted (it only steers)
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
    print("final:", {g: (D_final[g]["score"], D_final[g]["tones_rms"], D_final[g]["band_err"]) for g in TAGS}, flush=True)
    print("shared nose:", {k: round(float(v), 4) for k, v in sh.items()}, flush=True)
    log.update(S_final=S_inc, start=D_start, final=D_final, total_start=sum(S_start.values()), total_final=sum(S_inc.values()),
               shared={k: float(v) for k, v in sh.items()}, poses={g: {k: float(v) for k, v in p.items()} for g, p in zip(TAGS, poses)},
               fixed=FIXED, total_tries=total, budget=BUDGET, cap=CAP, gens=gen)
    json.dump(log, open(ROOT / "out/rebuild/protect3.json", "w"), indent=1)
    cand = dict(what="labelled candidate (not adopted): his full nose after the protected search (protect3.py)",
                parts=D.PARTS, voice_soften_ms=D.SOFT_MS, fixed=FIXED, shared=log["shared"], poses=log["poses"],
                scores_start=D_start, scores_final=D_final, noise_db=log["noise"])
    (ROOT / "models/candidates").mkdir(exist_ok=True)
    json.dump(cand, open(ROOT / "models/candidates/full_nose_protected.json", "w"), indent=1)
    print(f"total {sum(S_start.values()):.2f} -> {sum(S_inc.values()):.2f} dB; counted {log['counted']}, refused {log['refused']}, "
          f"unstable {log['unstable']}, accepted {len(log['accepted'])}, tries {total}", flush=True)
