"""The search with Da Boss's protection rule (ROADMAP "The search's method", 2026-12-02).

Scored per voiced sound (SCORECARD=2, Da Boss 2026-12-04: "a score that hears what he hears"): loudness pattern as
the ear hears it (scripts/listen/loudness.py) + where his resonances sit + how his tones ring above his breath + his
top octave (scripts/listen/his_ear.py), each scaled so checkpoint 8's average is 1, summed. The phoneme recogniser
(scripts/listen/diction.py) is a CHECK, not in the total: no sound may be heard worse than at the start by more than
the recogniser's own measured arbitrariness (models/scorecard2.json). SCORECARD=1: the old score (loudness +
pronunciation in the total), for reproducing earlier searches.
Varied: the vowels' shapes (full limits), his tissue/losses/airflow (earlier limits), and his anatomy within
+-15 % of where it starts (size, larynx depth, head, larynx space, nose length/lining/nostrils, the tube's shape
bends at most +-15 % of width each). His buzz is never touched.

The rule, for an attempt aimed at sound A (the worst vowel; the next worst if A is stuck), against the current
best mouth: refused if any other sound loses more than 50 % of A's gain, if any sound ends worse than where the
search started, or if it gains on A while the total gets worse; changes within the measuring noise (twice each
sound's measured wobble under inaudible changes, at least 0.02) do not count. An attempt aimed at A moves A's own
shape and his shared anatomy and tissue (the other vowels' shapes stay). Refused attempts are thrown out and not
counted (Da Boss); they only tell the search how far they broke the rule, so it steers away. A hard ceiling on
total tries. A counted attempt that improves A (and the total) becomes the new best mouth.

    python scripts/build/anatomy_search.py [budget of counted attempts] -> models/anatomy_search{TAG}.json
    START_FROM=models/baseline_2026-12-04/revamp_mouth.json (default) TAG=...
"""
import json
import os
import sys
import time

BUDGET = int(sys.argv[1]) if len(sys.argv) > 1 else 2400
os.environ["VTL_MOUTH"] = "1"; os.environ["LAYER"] = "0"
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "scripts", ROOT / "scripts/build", ROOT / "scripts/listen", ROOT / "analysis/physics"):
    sys.path.insert(0, str(p))
sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

TAG = os.environ.get("TAG", "")
START = os.environ.get("START_FROM", "models/baseline_2026-12-04/revamp_mouth.json")
CAP = int(os.environ.get("CAP", 3 * BUDGET))          # hard ceiling on total tries (counted + refused)
POP = 16
VOWELS = ["ã", "ɐ˞", "ũ", "i", "iː"]
VOICED = {"n", "ã", "ɐ˞", "ɹ", "m", "ũ", "i", "iː"}
REGIONS = ["larynx", "throat", "soft_palate", "mouth", "gums", "lips", "nose"]
PHYS_VARS = [(f"{r}_{k}", 0.2, 10.0 if k == "stiff" else 5.0) for r in REGIONS for k in ("mass", "damp", "stiff")] + [
    ("loss_q", 0.3, 3.0), ("nose_loss", 0.5, 4.0), ("nostril", 0.3, 3.0), ("flow_peak", 0.3, 40.0)]   # nose lining to x4 of
    # checkpoint 8's (Hummy Bnuy, 2026-12-02: a rabbit's measured nasal scrolls give x2.45, above the old x2 limit)
ANAT_REL = 0.15        # +-15 % of the starting value
SHAPE_ABS = 0.63       # a shape bend: +-0.63 in its coefficient ~ +-15 % of width where it peaks (ortho DCT, 40 sections)
_W = {}


NOISE = {}   # each sound's score wobble under inaudible changes (std; out/vtlmouth/score_noise.json, measured at the start)
SCORECARD = int(os.environ.get("SCORECARD", "2"))
CARD2 = ROOT / "models/scorecard2.json"   # scorecard 2's scales, measuring noise, recogniser allowances, the baseline's scores
ALLOW = {}   # per sound: how much worse the recogniser may hear it than at the start (its measured arbitrariness)


class Scores(dict):
    """Per-sound scores (what each sound counts with); .pron: the recogniser's verdict per sound (scorecard 2: a check,
    not in the scores); .terms: each sound's scaled terms."""
    pron = None
    terms = None


def guard(S, start):
    """The recogniser as a check (scorecard 2): how far any sound is heard worse than at the start beyond its allowance
    (0 = passes)."""
    if SCORECARD != 2 or getattr(S, "pron", None) is None or getattr(start, "pron", None) is None:
        return 0.0
    return sum(max(0.0, S.pron[k] - start.pron[k] - ALLOW.get(k, 0.5)) for k in S.pron)


def card2_start():
    """The baseline's scores under scorecard 2 (the start for the next search), from models/scorecard2.json."""
    c = json.load(open(CARD2)); S = Scores(c["start"]["total"]); S.pron = dict(c["start"]["pron"]); return S


def eps(s, k=None):
    """The measuring noise: changes smaller than this do not count. Twice the sound's measured wobble (mostly the
    phoneme recogniser, which can flip on changes no one could hear: up to 0.11 for "ũ"), at least 0.02."""
    return max(0.02, 2.0 * NOISE.get(k, 0.0)) if k is not None else max(0.02, 0.01 * s)


def setup():
    import vtl_mouth_compare as VC
    import vtl_mouth as VM
    from build_catalogue import PHRASES
    from diction import Diction
    from loudness import Loudness
    st = json.loads((ROOT / "models/perc_state.json").read_text())
    VC.load_state(st)
    s0 = json.load(open(ROOT / START))
    z0 = np.array(s0["z"], float); ph0 = dict(s0["phys"]); size0 = float(s0.get("size", st.get("size", 0.8)))
    M = VC.M; X, sr = VC.X, VC.SR
    segs = [(l, s, e) for ph in PHRASES for l, s, e, _ in ph if l in VOICED and e - s >= 0.05]
    win = [(s + 0.15 * (e - s), e - 0.15 * (e - s)) for l, s, e in segs]
    idx_v = np.r_[tuple(np.r_[np.arange(M.PO[v].start, M.PO[v].stop), np.arange(M.EX[v].start, M.EX[v].stop)] for v in VOWELS)]
    anat = [("size", None, size0 * (1 - ANAT_REL), size0 * (1 + ANAT_REL))]
    for nm, i in (("larynx depth", 0), ("head", 1), ("larynx space 1", 2), ("larynx space 2", 3), ("larynx space 3", 4),
                  ("larynx space 4", 5), ("nose length", 6), ("nostrils", 7), ("nose lining", M.NV)):
        anat.append((nm, i, z0[i] * (1 - ANAT_REL), z0[i] * (1 + ANAT_REL)))
    for j, i in enumerate(range(M.SH["shape"].start, M.SH["shape"].stop)):
        anat.append((f"shape bend {j + 1}", i, z0[i] - SHAPE_ABS, z0[i] + SHAPE_ABS))
    _W.update(VC=VC, VM=VM, M=M, st=st, z0=z0, ph0=ph0, size0=size0, X=X, sr=sr, segs=segs, win=win, idx_v=idx_v,
              anat=anat, LD=Loudness(X, sr), D=Diction(PHRASES))
    sc = ROOT / "out/vtlmouth/score_scales.json"
    if not sc.exists():   # each term scaled so checkpoint 8's average over his voiced sounds is 1
        y8 = np.load(ROOT / "out/vtlmouth/ck8_voiced.npy"); P = _W["D"].probs(y8)
        lam = dict(loud=float(np.mean([_W["LD"].distance(y8[int(a * sr): int(b * sr)], X[int(a * sr): int(b * sr)]) for a, b in win])),
                   pron=float(np.mean([_W["D"].js(P, s, e) for l, s, e in segs])))
        json.dump(lam, open(sc, "w"))
    _W["lam"] = json.load(open(sc))
    if SCORECARD == 2:
        from his_ear import HisEar
        _W["EAR"] = HisEar(X, sr, segs)
        if CARD2.exists():
            c = json.load(open(CARD2)); _W["lam"] = c["lam"]; NOISE.update(c["noise"]); ALLOW.update(c["allow"])
        return
    nz = ROOT / "out/vtlmouth/score_noise.json"
    if nz.exists():
        NOISE.update(json.load(open(nz)))


def names():
    return [f"{l}@{s:.2f}" for l, s, e in _W["segs"]]


def decode(u):
    M = _W["M"]; iv = _W["idx_v"]; nv = len(iv); u = np.clip(np.asarray(u, float), 0, 1)
    z = _W["z0"].copy()
    z[iv] = M.LO[iv] + u[:nv] * (M.HI[iv] - M.LO[iv])
    ph = {}
    for k, (n, lo, hi) in enumerate(PHYS_VARS):
        ph[n] = float(np.exp(np.log(lo) + u[nv + k] * (np.log(hi) - np.log(lo))))
    size = _W["size0"]; o = nv + len(PHYS_VARS)
    for k, (n, i, lo, hi) in enumerate(_W["anat"]):
        v = lo + u[o + k] * (hi - lo)
        if i is None:
            size = float(v)
        else:
            z[i] = v
    return z, ph, size


def encode(z, ph, size):
    M = _W["M"]; iv = _W["idx_v"]
    uz = np.clip((np.asarray(z, float)[iv] - M.LO[iv]) / (M.HI[iv] - M.LO[iv]), 0, 1)
    up = [(np.log(np.clip(ph[n], lo, hi)) - np.log(lo)) / (np.log(hi) - np.log(lo)) for n, lo, hi in PHYS_VARS]
    ua = [((size if i is None else z[i]) - lo) / (hi - lo) for n, i, lo, hi in _W["anat"]]
    return np.r_[uz, up, np.clip(ua, 0, 1)]


def render(u):
    z, ph, size = decode(u); VM, M = _W["VM"], _W["M"]
    VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=ph["loss_q"], nose_loss=ph["nose_loss"], nostril=ph["nostril"],
                   tissue={r: (ph[f"{r}_mass"], ph[f"{r}_damp"], ph[f"{r}_stiff"]) for r in REGIONS})
    M.BUNSIZE[0] = size
    return _W["VC"].render(z, _W["st"]["tp"], cons=False)


def scores(u):
    """Per-sound score (lower = more like him), or None if the engine went unstable."""
    if not _W:
        setup()
    try:
        y = render(u)
    except Exception:
        return None
    if not np.isfinite(y).all() or np.abs(y).max() > 50:
        return None
    return score_audio(y)


def score_audio(y):
    """Scores of a rendered clip (voiced sounds), as scores() gives them."""
    X, sr, lam = _W["X"], _W["sr"], _W["lam"]; P = _W["D"].probs(y)
    out = Scores(); out.pron, out.terms = {}, {}
    for k, ((l, s, e), (a, b), nm) in enumerate(zip(_W["segs"], _W["win"], names())):
        ld = _W["LD"].distance(y[int(a * sr): int(b * sr)], X[int(a * sr): int(b * sr)]) / lam["loud"]
        out.pron[nm] = _W["D"].js(P, s, e) / lam["pron"]
        if SCORECARD == 2:
            E = _W["EAR"]; d = E.distance(E.measure(y, k), k)
            t = dict(loud=ld, **{q: d[q] / lam[q] for q in ("fmt", "clar", "top") if q in d})
            out.terms[nm] = t; out[nm] = sum(t.values())
        else:
            out[nm] = ld + out.pron[nm]
    return out


def violation(S, inc, start, aim):
    """How far an attempt breaks the rule (0 = allowed): what the search learns from refused attempts, so it steers
    away from changes that cost other sounds (they are still refused and not counted)."""
    d = {k: inc[k] - S[k] for k in S}; g = max(d[aim], 0.0); v = guard(S, start)
    for k in S:
        v += max(0.0, S[k] - start[k] - eps(start[k], k))
        if k != aim:
            v += max(0.0, max(0.0, -d[k] - eps(inc[k], k)) - 0.5 * g)
    return v


def own_dims(lab):
    """The attempt's settings: the aimed vowel's own shape + his shared anatomy and tissue (Da Boss: a change aimed at
    one sound; the other vowels' shapes stay as they are)."""
    M = _W["M"]; iv = list(_W["idx_v"]); nv = len(iv)
    own = [j for j, i in enumerate(iv) if M.PO[lab].start <= i < M.PO[lab].stop or M.EX[lab].start <= i < M.EX[lab].stop]
    return np.array(own + list(range(nv, nv + len(PHYS_VARS) + len(_W["anat"]))))


def rule(S, inc, start, aim):
    """Da Boss's rule. Returns (allowed, gain on the aimed sound, total gain)."""
    d = {k: inc[k] - S[k] for k in S}
    gain = d[aim]; g = max(gain, 0.0)
    if guard(S, start) > 0:
        return False, gain, sum(d.values())                # the recogniser hears a sound worse than its allowance
    for k in S:
        if S[k] > start[k] + eps(start[k], k):
            return False, gain, sum(d.values())            # worse than where the search started
        if k != aim and max(0.0, -d[k] - eps(inc[k], k)) > 0.5 * g:
            return False, gain, sum(d.values())            # another sound pays more than half the gain
    if gain > eps(inc[aim], aim) and sum(d.values()) <= 0:
        return False, gain, sum(d.values())                # gains on the aim, but the whole gets worse
    return True, gain, sum(d.values())


if __name__ == "__main__":
    import cma
    from multiprocessing import Pool
    setup()
    u_inc = encode(_W["z0"], _W["ph0"], _W["size0"]); S_start = scores(u_inc); S_inc = dict(S_start)
    print(f"start ({START}): total {sum(S_start.values()):.2f}  " + " ".join(f"{k} {v:.2f}" for k, v in S_start.items()), flush=True)
    log = dict(start=START, S_start=S_start, accepted=[], counted=0, refused=0, unstable=0)
    dims_of = {lab: own_dims(lab) for lab in VOWELS}
    _W.clear()
    SIG = float(os.environ.get("SIGMA", 0.02))
    stuck, since, total, gen, t0 = set(), 0, 0, 0, time.time()
    es, es_aim = None, None
    with Pool(4) as pool:
        while log["counted"] < BUDGET and total < CAP:
            vows = [k for k in S_inc if k.split("@")[0] in VOWELS and k not in stuck]
            if not vows:
                print("every vowel is stuck: stopping", flush=True); break
            aim = max(vows, key=lambda k: S_inc[k]); dims = dims_of[aim.split("@")[0]]; gen += 1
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
                if gain > eps(S_inc[aim], aim) and tot > 0 and (best is None or gain > best[1]):
                    best = (np.array(u), gain, S)
            es.tell(X_, fit)
            if best is not None:
                u_new, gain, S_new = best
                ch = {k: round(S_inc[k] - S_new[k], 3) for k in S_new}
                log["accepted"].append(dict(gen=gen, aim=aim, gain=round(gain, 3), changes=ch, total=round(sum(S_new.values()), 3)))
                u_inc, S_inc = u_new, S_new; stuck.clear(); since = 0; es = None   # re-centre on the new best
                np.save(ROOT / f"out/vtlmouth/anatomy_best_u{TAG}.npy", u_inc)
                print(f"gen {gen}: aimed at {aim}, accepted (gain {gain:.3f}); total {sum(S_inc.values()):.2f}; "
                      f"counted {log['counted']}, refused {log['refused']}, {time.time() - t0:.0f} s", flush=True)
            else:
                since += 1
                if since >= 15:
                    stuck.add(aim); since = 0
                    print(f"gen {gen}: {aim} stuck (15 rounds without an allowed gain): aiming at the next worst", flush=True)
                if gen % 10 == 0:
                    print(f"gen {gen}: aimed at {aim}; total {sum(S_inc.values()):.2f}; counted {log['counted']}, "
                          f"refused {log['refused']}, {time.time() - t0:.0f} s", flush=True)
    setup()
    z, ph, size = decode(u_inc); y = render(u_inc)
    np.save(ROOT / f"out/vtlmouth/anatomy_best{TAG}.npy", y)
    anat_ch = {n: [round(float(_W["size0"] if i is None else _W["z0"][i]), 4), round(float(size if i is None else z[i]), 4)]
               for n, i, lo, hi in _W["anat"]}
    log.update(S_final=S_inc, total_start=sum(S_start.values()), total_final=sum(S_inc.values()), z=z.tolist(), phys=ph,
               size=size, anatomy_start_final=anat_ch, total_tries=total, budget=BUDGET, cap=CAP)
    json.dump(log, open(ROOT / f"models/anatomy_search{TAG}.json", "w"), indent=1, ensure_ascii=False)
    print(f"final total {sum(S_inc.values()):.2f} (start {sum(S_start.values()):.2f}); counted {log['counted']}, "
          f"refused {log['refused']}, unstable {log['unstable']}, accepted {len(log['accepted'])}", flush=True)
