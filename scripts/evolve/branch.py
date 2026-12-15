"""The Branched Bnuy (Da Boss 12-15, his idea and his name):

  "if progress temporarily slows, the algorithm automatically diagnoses what is wrong, if there are any continually
  repeating areas that are too far off or not improving (as with what is happening here), and then attempts to
  "Branch" off. It isn't the main mouth (yet) and the main mouth is still going, it's just that this Branched Bnuy
  attempts to see if an anatomical change in a certain direction could help him achieve this, with no rules as to how
  far the anatomy can be changed. The only rule is the one I previously wrote, that an improvement somewhere can't be
  at the expense of everything else, and, of course, that he stays small (within reason, don't forcibly block out
  changes just to keep him small, just keep his smallness in mind. Try to harmonize the change with the smallness)."

How it works (beside the main evolution, evolve2.py, which keeps going on its own cores):
 1. WATCH   the main run's log. Progress has slowed when its best improved by less than SLOW (1 %) over the last
            WINDOW (50) generations.
 2. DIAGNOSE  from the log and from his clip: each family of his identity (identity.py) that is too far off (more than
            twice the difference that counts as his) or not improving (less than STUCK, 3 %, better over the last 100
            generations, while not yet his) is flagged; they are ranked by how far off they are. The stuck family's details are written down
            (which vowel's which resonance, which sound's which band ...). The first stuck family not yet branched for
            is the aim.
 3. DIRECTION  which way to change his anatomy. For his mouth family (his vowels' resonances): his CAPACITY
            (capacity.py): for an anatomy, each vowel point's shape is re-fitted to his F1-F3 and what is left is what
            this anatomy cannot do. Every knob is tried at -2, -1, +1, +2 steps; the knobs that raise his capacity are
            then searched together (with his smallness), and the anatomy found is the branch's direction. (12-15 lesson:
            moving one knob with his way of saying it held fixed makes nearly everything worse both ways, because his
            movements fit today's anatomy; that scan, kept for other families, says little.)
 4. BRANCH  a search of its own over those knobs (no limit on how far) and how he says the phrase (all of the main
            mouth's 318 numbers, from its best), aimed at his clip in every regard (the main's total, the aim counting
            twice), in stretches: RE-LEARN (he re-learns to say it in the changed mouth), REFINE (finer steps), and
            CLOSE (aimed at the every-way test of step 6: the plain total plus every gap where the branch is behind the
            main mouth as it is now (looked at again every LEARN_EVERY generations, as the main moves on), families
            above his tolerance and sounds more than 3 dB from his, aiming 0.02 inside).
            Learning from the main mouth (Da Boss 12-15: "allow it to see what the main mouth does. Don't enforce it"):
            each generation 2 borrowed tries (the branch's best with one thing the main mouth does better: a sound's
            whole way of being said, a sound's voice, the voice everywhere, the timing of the joins, or its whole way of
            saying it) are rendered in the branch's own mouth beside the population; one is taken only if it beats the
            branch's best, and the log says what was learned.
            Da Boss 12-15: "let it do whatever. Write down specifically what rules it broke, but let it do whatever.
            Then we examine post hoc and see if the rules need to be changed": his rule ("an improvement somewhere
            can't be at the expense of everything else": no other family, and no sound, may lose more than half of
            what the aim gains) is NOT enforced; every generation records which families and sounds the best broke it
            with, by how much, and how many of the tries broke it with each.
            "He stays small": his outer sizes (head length and width, how far down his neck the larynx sits, his nose,
            his cheeks) are measured; growth costs a little (SMALL per doubling: a tie-breaker that prefers the smaller
            of two equally good mouths, never a wall), in the direction's search and in both stretches.
 5. JUDGE   when the branch stalls: it SUCCEEDS if its total beats the main's best, no family and no sound ends worse
            than where it started, and the aim got better. Every branch is saved with a listening file (his clip, the
            main mouth, the branch) and an anatomy ledger (before / after, in cm).
 6. ADOPT   (Da Boss 12-15: "If the branch itself is better in every way, then apply the change ... this should ideally
            be an autonomous process"): a branch that is better than the main mouth as it is NOW in every way (its
            total, and every family and every sound no worse; a family within his tolerance, or a sound within 3 dB of
            his, counts as matching him either way, as identity.py defines "the same") becomes the main mouth on its
            own: the main run is stopped, its state archived, the anatomy written to models/evolve/<MAIN>_anatomy.json,
            and the main run restarted from the branch's best in the new anatomy. Later branches build on it; his
            smallness is always measured against him as he was built.

Writes out/evolve/branch_state.json (what was tried), out/evolve/branch_<n>_* (scan, log, best, listening file) and
models/evolve/branch_<n>_best.json. Run from the repo root: python scripts/evolve/branch.py   (it resumes on its own)
"""
import json, os, pickle, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evolve"))
import evolve1 as E      # noqa: E402
import evolve2 as E2     # noqa: E402
import anatomy as A      # noqa: E402
import capacity as K     # noqa: E402

OUT = E.OUT; MAIN = os.environ.get("MAIN", "phrase1id")
WORKERS = int(os.environ.get("WORKERS", "2"))
SLOW, WINDOW, STUCK, FAR = 0.01, 50, 0.03, 2.0
SMALL = 0.05            # per doubling of an outer size
POP = int(os.environ.get("POP", "24")); MAXGEN = int(os.environ.get("MAXGEN", "300"))
# Da Boss 12-15: "let it do whatever. Write down specifically what rules it broke, but let it do whatever. Then we
# examine post hoc and see if the rules need to be changed": no rule is enforced; every break is recorded.
PHASES = dict(relearn=dict(art=0.02, anat=0.5, patience=40, rule=False),      # sigma: articulation (0..1), anatomy (x step)
              refine=dict(art=0.01, anat=0.25, patience=60, rule=False),
              close=dict(art=0.01, anat=0.25, patience=40, rule=False))   # close the gaps: aimed at the every-way test
MARGIN = 0.02           # "close": aim this far inside the main mouth's numbers (the main keeps improving meanwhile)
# Da Boss 12-15: "allows the branch to learn from the main mouth if the main mouth does something better, but don't make
# it a rigid target. Just allow it to see what the main mouth does. Don't enforce it though": each generation LEARN
# borrowed tries (the branch's best with one thing taken from the main mouth's best, where the main does better) are
# rendered beside the population in the branch's own mouth; one is taken only if it beats the branch's best.
LEARN, LEARN_EVERY = 2, 10        # borrowed tries per generation; how often (generations) the main is looked at again
VOICE = ("amp", "abd", "soft")
NDIR = 6                # knobs searched together for the direction
CAP_EVALS = 240         # shape re-fits per vowel point in the capacity

FAMS = ("spectrogram", "bands", "loudness", "hum", "purity", "mouth", "joins", "hiss")
OCT = [125 * 2 ** k for k in range(8)]


# --- workers ----------------------------------------------------------------------------------------------------------
_W = {}


def _init():
    import identity as I
    M = E._load(); A.install(M["B"], M["P"]); A.set_desc_args(M["sh"], 1.0, M["two"], M["sizes"])
    _W["J"] = I.Identity([(l, s, e) for l, s, e in E.SOUNDS], E.WIN); _W["M"] = M


def _points(x):
    """His way of saying it (x): the shape at each vowel point (start / middle / end of each vowel and the r)."""
    import identity as I
    at = E2.at_fn(x); out = []
    for lab, s, e in E.SOUNDS:
        if lab in I.VOWELS:
            d = e - s; out += [at(s + 0.2 * d), at(s + 0.5 * d), at(e - 0.2 * d)]
    return out


def _cap(job):
    """(x, anatomy) -> his capacity for his vowels in this anatomy (re-fitted shapes; capacity.py)."""
    x, anat = job; M = _W["M"]
    A.set_anatomy(anat)
    c, Ep = K.capacity(M["B"], M["D"], M["P"], _W["J"].his["form"], _points(x), CAP_EVALS)
    rms = lambda q: round(float(np.sqrt(np.mean(q ** 2))), 1)
    return dict(capacity=c, F1=rms(Ep[:, 0]), F2=rms(Ep[:, 1]), F3=rms(Ep[:, 2]), small=A.smallness(anat))


def _eval(job):
    """(articulation x, anatomy dict: the WHOLE anatomy) -> (families, total, per-sound spectrogram dB, smallness)."""
    x, anat = job
    try:
        A.set_anatomy(anat)
        y = E.render_at(E2.at_fn(x))
    except Exception:
        y = None
    if y is None:
        return None
    J = _W["J"]; m = J.measure(y); o = J.compare(y, m)
    if o is None:
        return None
    return dict(families=o["families"], score=o["score"], sounds=[d for _, d, _ in J.per_sound(y, m)],
                small=A.smallness(anat))


def _render(job):
    x, anat = job
    A.set_anatomy(anat); return E.render_at(E2.at_fn(x))


def _detail(job):
    """The stuck family's details for the diagnosis (his numbers and ours)."""
    x, anat = job
    A.set_anatomy(anat); y = E.render_at(E2.at_fn(x)); J = _W["J"]; m, h = J.measure(y), J.his
    vow = [l for l, _, _ in E.SOUNDS if l in ("ã", "ɐ˞", "ɹ", "ũ", "iː")]
    mouth = {}
    for i, v in enumerate(vow):
        for j, at in enumerate(("start", "middle", "end")):
            r = m["form"][3 * i + j]; q = h["form"][3 * i + j]
            mouth[f"{v} {at}"] = {f"F{k + 1}": [int(round(q[k])), int(round(r[k])) if np.isfinite(r[k]) else None,
                                               int(round(100 * np.log(r[k] / q[k]))) if np.isfinite(r[k]) else None] for k in range(3)}
    bands = {l: {f"{lo}": round(float(a - b), 1) for lo, a, b in zip(OCT, m["bands"][i], h["bands"][i])}
             for i, (l, _, _) in enumerate(E.SOUNDS)}
    hum = {l: [round(float(v), 1) for v in (a - b)] for (l, _, _), a, b in zip(E.SOUNDS, m["harm"], h["harm"])
           if a is not None and b is not None}
    pur = {l: [round(float(v), 1) for v in (a - b)] for (l, _, _), a, b in zip(E.SOUNDS, m["pur"], h["pur"])
           if a is not None and b is not None}
    snd = J.per_sound(y, m)
    return dict(mouth_his_ours_pct=mouth, bands_db_off=bands, hum_H2_H8_db_off=hum, purity_db_off_4bands=pur,
                per_sound_spectrogram_db_and_loudness_db=snd)


# --- the parts ----------------------------------------------------------------------------------------------------------
def main_state():
    S = pickle.load(open(OUT / f"{MAIN}_es.pkl", "rb"))
    return S["gen"], S["best"][0], np.array(S["best"][1]), S["best"][2]["families"]


def slowed():
    """Has the main run slowed? (Only its generations since the last adopted branch count.)"""
    L = [json.loads(l) for l in open(OUT / f"{MAIN}_log.jsonl")]
    last = max([i for i, r in enumerate(L) if r.get("adopted")] + [0]); L = L[last:]
    if len(L) < WINDOW + 1:
        return False, L
    return (L[-WINDOW - 1]["best"] - L[-1]["best"]) / L[-WINDOW - 1]["best"] < SLOW, L


def diagnose(L, fam_now):
    """Da Boss: "any continually repeating areas that are too far off or not improving": a family is flagged if it is
    too far off (more than FAR x the difference that counts as his) or not improving (less than STUCK better over the
    last 100 generations while not yet his). Most far-off first: [(family, value now, improvement)]."""
    old = L[max(0, len(L) - 101)]
    out = []
    for f in FAMS:
        v, v0 = fam_now[f], old[f"best_{f}"]
        gain = (v0 - v) / v0 if v0 > 0 else 0.0
        if v > FAR or (v > 1.0 and gain < STUCK):
            out.append((f, round(v, 3), round(gain, 4)))
    return sorted(out, key=lambda r: -r[1])


def soft(v):
    return v if v <= 5 else 5 * (1 + np.log(v / 5))


def fitness(o, base, aim, rule=True):
    """The branch's own score: the total (the aim counting twice), his rule (rule=True), his smallness."""
    if o is None:
        return 100.0, False
    f, f0 = o["families"], base["families"]
    gain = max(f0[aim] - f[aim], 0.0)
    allowed = 0.5 * gain
    over = sum(max(0.0, (f[k] - f0[k]) - allowed) for k in FAMS if k != aim)
    over += sum(max(0.0, (d - d0) / 3.0 - allowed) for d, d0 in zip(o["sounds"], base["sounds"]))   # dB -> spectrogram units
    total = (sum(soft(f[k]) for k in FAMS) + soft(f[aim])) / (len(FAMS) + 1)
    return total + (1.0 * over if rule else 0.0) + SMALL * o["small"], over == 0.0


def broken(o, base, aim):
    """His rule (12-02, 12-15: "an improvement somewhere can't be at the expense of everything else"), written down,
    not enforced: every other family, and every sound, that lost more than half of what the aim gained (by how much:
    families in their own units, sounds in dB of spectrogram distance)."""
    if o is None:
        return dict(aim_gain=None, allowed=None, broken={"render failed": None})
    f, f0 = o["families"], base["families"]
    gain = max(f0[aim] - f[aim], 0.0); allowed = 0.5 * gain; out = {}
    for k in FAMS:
        if k != aim and f[k] - f0[k] > allowed:
            out[k] = round(f[k] - f0[k], 3)
    for i, (d, d0) in enumerate(zip(o["sounds"], base["sounds"])):
        if (d - d0) / 3.0 > allowed:
            out[f"{E.SOUNDS[i][0]}@{E.SOUNDS[i][1]}"] = round(d - d0, 2)
    return dict(aim_gain=round(gain, 3), allowed=round(allowed, 3), broken=out)


def judge(o, base, main_best):
    f, f0 = o["families"], base["families"]
    worse_f = {k: round(f[k] - f0[k], 3) for k in FAMS if f[k] > f0[k]}
    worse_s = {E.SOUNDS[i][0] + f"@{E.SOUNDS[i][1]}": round(d - d0, 2) for i, (d, d0) in enumerate(zip(o["sounds"], base["sounds"])) if d > d0}
    return dict(total=round(o["score"], 4), main_best_now=round(main_best, 4), beats_main=o["score"] < main_best,
                families_worse_than_start=worse_f, sounds_worse_than_start_db=worse_s)


def scan(pool, x, aim, base, tag, skip=(), base_anat=None):
    jobs, keys = [], []
    for k in A.KNOBS:
        st = A.STEP.get(k, np.log2(1.25))
        for sg in (+1, -1):
            if k == "vestibule" and sg < 0:
                continue          # none now: it can only be added
            jobs.append((x, A.merged(base_anat, {k: sg * st}))); keys.append((k, sg * st))
    R = pool.map(_eval, jobs)
    rows = []
    for (k, v), o in zip(keys, R):
        if o is None:
            rows.append(dict(knob=k, value=v, failed=True)); continue
        rows.append(dict(knob=k, value=round(v, 3), aim_change=round(o["families"][aim] - base["families"][aim], 3),
                         total_change=round(o["score"] - base["score"], 4), small=round(o["small"], 3),
                         families={a: round(b - base["families"][a], 3) for a, b in o["families"].items()}))
    json.dump(dict(aim=aim, base=base, rows=rows), open(OUT / f"{tag}_scan.json", "w"), indent=1, ensure_ascii=False)
    ok = sorted([r for r in rows if not r.get("failed") and r["aim_change"] < 0 and r["knob"] not in skip], key=lambda r: r["aim_change"])
    direction, seen = [], set()
    for r in ok:
        if r["knob"] not in seen:
            direction.append((r["knob"], float(np.sign(r["value"])), r["aim_change"])); seen.add(r["knob"])
        if len(direction) == NDIR:
            break
    return direction, rows


def direction_mouth(pool, x, tag, skip=(), base_anat=None):
    """His capacity for his vowels: each knob alone at -2..+2 steps, then the helpful ones searched together.
    Returns (anatomy dict, record)."""
    import cma
    rows, jobs, keys = [], [(x, A.merged(base_anat))], [("none", 0)]
    for k in A.KNOBS:
        if k in skip:
            continue
        for m in (-2, -1, 1, 2):
            if k == "vestibule" and m < 0 and A.merged(base_anat).get("vestibule", 0.0) <= 0:
                continue
            jobs.append((x, A.merged(base_anat, {k: m * A.STEP.get(k, np.log2(1.25))}))); keys.append((k, m))
    cache = OUT / f"{tag}_singles.pkl"
    if cache.exists():
        R = pickle.load(open(cache, "rb"))
    else:
        R = pool.map(_cap, jobs); pickle.dump(R, open(cache, "wb"))
    c0 = R[0]["capacity"]
    for (k, m), r in zip(keys, R):
        rows.append(dict(knob=k, steps=m, **{a: (round(b, 3) if isinstance(b, float) else b) for a, b in r.items()}))
    best1 = {}
    for (k, m), r in zip(keys[1:], R[1:]):
        if r["capacity"] < c0 - 0.03 and (k not in best1 or r["capacity"] < best1[k][1]):
            best1[k] = (m * A.STEP.get(k, np.log2(1.25)), r["capacity"], r)
    top = sorted(best1, key=lambda k: best1[k][1])[:NDIR]
    rec = dict(capacity_now=R[0], singles=rows, helpful=top)
    print(f"  {tag}: his capacity for his vowels now {c0:.2f} (F1 {R[0]['F1']}%, F2 {R[0]['F2']}%, F3 {R[0]['F3']}%); "
          f"helpful alone: {[(k, round(best1[k][0], 2), round(best1[k][1], 2)) for k in top]}", flush=True)
    if not top:
        return {}, rec
    st = np.array([A.STEP.get(k, np.log2(1.25)) for k in top])
    z0 = 0.5 * np.array([best1[k][0] for k in top])
    es = cma.CMAEvolutionStrategy(z0, 1.0, {"CMA_stds": list(st), "popsize": 8, "seed": 1217, "verbose": -9})
    best = min(((best1[k][2]["capacity"] + SMALL * best1[k][2]["small"], {k: best1[k][0]}, best1[k][2]) for k in top),
               key=lambda q: q[0])      # the best single knob: the joint search's first record to beat
    hist, last = [], 0
    for g in range(1, 26):
        Z = es.ask(); RR = pool.map(_cap, [(x, A.merged(base_anat, dict(zip(top, map(float, z))))) for z in Z])
        F = [r["capacity"] + SMALL * r["small"] for r in RR]; es.tell(Z, F); i = int(np.argmin(F))
        if F[i] < best[0] - 0.01:
            last = g
        if F[i] < best[0]:
            best = (F[i], dict(zip(top, map(float, Z[i]))), RR[i])
        hist.append(round(best[0], 3))
        print(f"  {tag} direction gen {g}: capacity {best[2]['capacity']:.2f} (F1 {best[2]['F1']}%, F2 {best[2]['F2']}%, "
              f"F3 {best[2]['F3']}%) small {best[2]['small']:.2f} anatomy {{{', '.join(f'{a}: {b:.2f}' for a, b in best[1].items())}}}", flush=True)
        if g - last >= 6:
            break
    rec.update(joint=dict(anatomy=best[1], result=best[2], history=hist))
    return best[1], rec


def gaps(o, om):
    """How far o is behind the main mouth (om) where the every-way test looks (families above his tolerance, sounds more
    than 3 dB from his, the total), aiming MARGIN inside; 0 = ahead everywhere."""
    f, fm = o["families"], om["families"]
    g = {k: f[k] - (max(fm[k], 1.0) - MARGIN) for k in FAMS}
    g.update({f"{E.SOUNDS[i][0]}@{E.SOUNDS[i][1]}": (d - (max(dm, 3.0) - MARGIN)) / 3.0
              for i, (d, dm) in enumerate(zip(o["sounds"], om["sounds"]))})
    g["total"] = o["score"] - (om["score"] - MARGIN / 10)
    return {k: round(v, 4) for k, v in g.items() if v > 0}


def borrow_list(ob, om):
    """What the main mouth (om) does better than the branch (ob), as things a branch could borrow: a sound's whole way
    of being said, a sound's voice (how hard / how apart / how softly the folds), the voice everywhere (if the main's
    hum, purity or loudness is better), the timing of every join (if its joins are), and its whole way of saying it."""
    G = []
    for diff, i in sorted((om["sounds"][i] - ob["sounds"][i], i) for i in range(E.NS)):
        if diff < 0:
            G += [("sound", i), ("voice", i)]
    f, fm = ob["families"], om["families"]
    if any(fm[k] < f[k] for k in ("hum", "purity", "loudness")):
        G.append(("voice", "all"))
    if fm["joins"] < f["joins"]:
        G.append(("moves", "all"))
    G.append(("all", "all"))
    return G


def borrow_label(gr):
    kind, i = gr
    who = "every sound" if i == "all" else f"{E.SOUNDS[i][0]}@{E.SOUNDS[i][1]}"
    return dict(sound=f"how the main says {who}", voice=f"the main's voice in {who}", moves="the main's timing of every join",
                all="the main's whole way of saying it")[kind]


def borrowed(zb, xm, gr):
    """The branch's best (zb: articulation + its anatomy) with one thing (gr) taken from the main's best (xm)."""
    kind, i = gr; z = np.array(zb, float); NS, NG = E.NS, E.NG
    if kind == "all":
        idx = range(len(xm))
    elif kind == "moves":
        idx = range(2 * NS * NG, len(xm))
    else:
        sounds = range(NS) if i == "all" else [i]
        genes = range(NG) if kind == "sound" else [E.GENE.index(g) for g in VOICE]
        idx = [(2 * q + e) * NG + j for q in sounds for e in (0, 1) for j in genes]
    idx = list(idx); z[idx] = np.asarray(xm)[idx]
    return z


def run_phase(pool, tag, phase, z0, knobs, base, aim, base_anat=None):
    """One stretch of a branch (CMA over [x (318, 0..1), the knobs (unbounded)]): returns its state."""
    import cma
    cfg = PHASES[phase]; n = len(z0) - len(knobs); nk = len(knobs)
    st_path, log_path = OUT / f"{tag}_{phase}_es.pkl", OUT / f"{tag}_log.jsonl"
    own = lambda z: {k: float(v) for k, v in zip(knobs, z[n:])}
    anat_of = lambda z: A.merged(base_anat, own(z))
    if st_path.exists():
        S = pickle.load(open(st_path, "rb")); es = S["es"]; print(f"  {tag} {phase}: resumed at generation {S['gen']}", flush=True)
        target = S.get("target")
    else:
        target = None
        if phase == "close":          # the main mouth as it is now: what the every-way test will compare with
            _, _, xm, _ = main_state(); target = pool.map(_eval, [(xm, base_anat)])[0]
        stds = [cfg["art"]] * n + [cfg["anat"] * A.STEP.get(k, np.log2(1.25)) for k in knobs]
        es = cma.CMAEvolutionStrategy(z0, 1.0, {"bounds": [[0] * n + [None] * nk, [1] * n + [None] * nk], "CMA_stds": stds,
                                               "CMA_diagonal": True, "popsize": POP, "seed": 1216, "verbose": -9})
        o0 = pool.map(_eval, [(z0[:n], anat_of(z0))])[0]
        S = dict(gen=0, best=(None, np.array(z0), o0), last_gain=0, target=target)
    S["target"] = target
    if target is None:
        fit = lambda o: fitness(o, base, aim, rule=cfg["rule"])
    else:                             # close the gaps: the plain total + 5 x every gap behind the main mouth (as it is now)
        fit = lambda o: ((100.0, False) if o is None else
                         (o["score"] + 5.0 * sum(gaps(o, S["target"]).values()) + SMALL * o["small"], True))
    if S["best"][0] is None:
        S["best"] = (fit(S["best"][2])[0], S["best"][1], S["best"][2])
        print(f"  {tag} {phase}: starts at fit {S['best'][0]:.3f}, total {S['best'][2]['score'] if S['best'][2] else None}"
              + (f", behind the main mouth in {gaps(S['best'][2], target)}" if target is not None else ""), flush=True)
    Lr = S.setdefault("learn", dict(at=-LEARN_EVERY, xm=None, list=[], i=0, taken=[]))
    Lr["at"] = -LEARN_EVERY           # (re)started: look at the main mouth now
    while S["gen"] < MAXGEN:
        t0 = time.time(); S["gen"] += 1; g = S["gen"]
        if g - Lr["at"] >= LEARN_EVERY:            # look at the main mouth again (it keeps evolving)
            _, _, xm, _ = main_state(); om = pool.map(_eval, [(xm, base_anat)])[0]
            Lr.update(at=g, xm=np.array(xm), list=borrow_list(S["best"][2], om) if om and S["best"][2] else [], i=0)
            if target is not None and om is not None:   # close: the gaps follow the main mouth as it moves on
                S["target"] = target = om
                S["best"] = (fit(S["best"][2])[0], S["best"][1], S["best"][2])
        H = [Lr["list"][(Lr["i"] + j) % len(Lr["list"])] for j in range(min(LEARN, len(Lr["list"])))]
        Lr["i"] += len(H); ZH = [borrowed(S["best"][1], Lr["xm"], gr) for gr in H]
        Z = es.ask(); O = pool.map(_eval, [(z[:n], anat_of(z)) for z in list(Z) + ZH])
        FK = [fit(o) for o in O]; F = [a for a, _ in FK]
        es.tell(Z, F[:len(Z)]); k = int(np.argmin(F))
        took = None
        if F[k] < S["best"][0] * (1 - 0.002):
            S["last_gain"] = g
        if F[k] < S["best"][0]:
            zk = np.array(Z[k]) if k < len(Z) else ZH[k - len(Z)]
            S["best"] = (F[k], zk, O[k])
            if k >= len(Z):                         # a borrowed try beat the branch's best: it takes it and goes on from it
                took = borrow_label(H[k - len(Z)]); Lr["taken"].append(dict(gen=g, what=took, fit=round(F[k], 4)))
                stds = [cfg["art"]] * n + [cfg["anat"] * A.STEP.get(q, np.log2(1.25)) for q in knobs]
                es = cma.CMAEvolutionStrategy(zk, es.sigma, {"bounds": [[0] * n + [None] * nk, [1] * n + [None] * nk],
                                                             "CMA_stds": stds, "CMA_diagonal": True, "popsize": POP,
                                                             "seed": 1216 + g, "verbose": -9})
        ob = S["best"][2]
        rb = broken(ob, base, aim); cnt = {}
        for o in O:
            for key in broken(o, base, aim)["broken"]:
                cnt[key] = cnt.get(key, 0) + 1
        rec = dict(phase=phase, gen=g, fit=round(S["best"][0], 4), total=round(ob["score"], 4), aim=round(ob["families"][aim], 3),
                   rule_broken_by_best=rb, rule_broken_in_tries=dict(sorted(cnt.items(), key=lambda q: -q[1])),
                   gen_fit=round(F[k], 4), median=round(float(np.median(F)), 4), sigma=round(float(es.sigma), 4),
                   tries_breaking_rule=int(sum(not ok for _, ok in FK)), anatomy={a: round(b, 3) for a, b in own(S["best"][1]).items()},
                   small=round(ob["small"], 3), secs=round(time.time() - t0, 1), families={a: round(b, 3) for a, b in ob["families"].items()},
                   **({"behind_main": gaps(ob, S["target"])} if target is not None else {}),
                   learned_from_main=took, borrowed_tries=[borrow_label(gr) for gr in H])
        open(log_path, "a").write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"  {tag} {phase} gen {g}: fit {rec['fit']:.3f} total {rec['total']:.3f} {aim} {rec['aim']:.2f} anatomy {rec['anatomy']} "
              f"small {rec['small']:.2f} | rule broken by the best: {rb['broken'] or 'none'}"
              + (f" | behind the main: {rec['behind_main'] or 'nowhere'}" if target is not None else "")
              + (f" | LEARNED from the main: {took}" if took else "") + f" {rec['secs']}s", flush=True)
        pickle.dump(dict(S, es=es), open(str(st_path) + ".tmp", "wb")); os.replace(str(st_path) + ".tmp", st_path)
        if g - S["last_gain"] >= cfg["patience"]:
            S["why"] = "stalled"; return S
    S["why"] = "max generations"; return S


def listening3(ys, path):
    """His clip, the main mouth, the branch: each at his loudness (as evolve1.listening), 0.6 s apart."""
    import soundfile as sf
    X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
    a, b = int(E.WIN[0] * 48000), int(E.WIN[1] * 48000); rms = lambda w: np.sqrt(np.mean(w[a:b] ** 2))
    fade = np.linspace(0, 1, 480); out = []
    for s in [X] + [y * rms(X) / rms(y) for y in ys]:
        seg = s[a:b].copy(); seg[:480] *= fade; seg[-480:] *= fade[::-1]; out += [seg, np.zeros(28800)]
    z = np.concatenate(out); sf.write(path, z * 0.7 / np.abs(z).max(), 48000, subtype="PCM_24")


def every_way(o, om):
    """Is the branch (o) better than the main mouth as it is now (om) in every way? (Da Boss 12-15.) A family within his
    tolerance (<= 1), or a sound within 3 dB of his, matches him either way (identity.py's "the same")."""
    wf = {k: [round(om["families"][k], 3), round(o["families"][k], 3)] for k in FAMS
          if o["families"][k] > om["families"][k] and o["families"][k] > 1.0}
    ws = {E.SOUNDS[i][0] + f"@{E.SOUNDS[i][1]}": [round(dm, 2), round(d, 2)]
          for i, (d, dm) in enumerate(zip(o["sounds"], om["sounds"])) if d > dm and d > 3.0}
    return dict(total=[round(om["score"], 4), round(o["score"], 4)], families_worse_than_main=wf, sounds_worse_than_main_db=ws,
                better_in_every_way=bool(o["score"] < om["score"] and not wf and not ws))


def adopt(state, b, x, anat_full, ob, y):
    """The branch becomes the main mouth (Da Boss 12-15: "If the branch itself is better in every way, then apply the
    change"): stop the main run, archive its state, write the anatomy, restart the main run from the branch's best."""
    import cma, shutil, subprocess
    tag = b["tag"]
    subprocess.run(["pkill", "-f", "scripts/evolve/evolve2.py"])
    for _ in range(60):
        if subprocess.run(["pgrep", "-f", "scripts/evolve/evolve2.py"], capture_output=True).returncode != 0:
            break
        time.sleep(1)
    st = OUT / f"{MAIN}_es.pkl"
    shutil.copy(st, OUT / f"{MAIN}_es_before_{tag}.pkl")
    S = pickle.load(open(st, "rb"))
    path = A.adopted_path(MAIN)
    hist = json.load(open(path))["history"] if path.exists() else []
    hist.append(dict(branch=tag, aim=b["aim"], knobs=b["result"]["anatomy"], main_generation=S["gen"],
                     main_total_before=round(S["best"][0], 4), total_after=round(ob["score"], 4),
                     when=time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())))
    json.dump(dict(anatomy={k: round(v, 6) for k, v in anat_full.items()}, history=hist,
                   sizes=b["result"]["ledger"]["after"]), open(path, "w"), indent=1, ensure_ascii=False)
    es = cma.CMAEvolutionStrategy(np.clip(x, 0.0, 1.0), 0.03, {"bounds": [0, 1], "popsize": 32, "CMA_diagonal": True,
                                                                "seed": 1215 + 100 * len(hist), "verbose": -9})
    S.update(best=(ob["score"], np.array(x), dict(families=ob["families"], score=ob["score"])), last_gain=S["gen"],
             restarts=0, pop=32, es=es, adopted=tag)
    pickle.dump(S, open(str(st) + ".tmp", "wb")); os.replace(str(st) + ".tmp", st)
    np.save(OUT / f"{MAIN}_best.npy", y)
    json.dump(dict(gen=S["gen"], score=ob["score"], families=ob["families"], anatomy=anat_full, adopted=tag, **E2.readable(x)),
              open(OUT / f"{MAIN}_best.json", "w"), indent=1, ensure_ascii=False)
    open(OUT / f"{MAIN}_log.jsonl", "a").write(json.dumps(dict(gen=S["gen"], adopted=tag, best=round(ob["score"], 4),
                                                              **{f"best_{a}": round(v, 3) for a, v in ob["families"].items()})) + "\n")
    env = dict(os.environ, RESUME="1", TAG=MAIN, WORKERS=os.environ.get("MAIN_WORKERS", "2"))
    subprocess.Popen([sys.executable, str(ROOT / "scripts/evolve/evolve2.py")], cwd=ROOT, env=env, start_new_session=True,
                     stdout=open(OUT / f"{MAIN}_run.log", "a"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL)
    state.setdefault("adoptions", []).append(dict(branch=tag, main_generation=S["gen"], anatomy=anat_full))
    print(f"  ADOPTED {tag}: the main mouth is now this anatomy {anat_full}; main run restarted from the branch's best "
          f"({ob['score']:.3f})", flush=True)


def main():
    st_file = OUT / "branch_state.json"
    state = json.load(open(st_file)) if st_file.exists() else dict(branches=[], adoptions=[])
    save = lambda: json.dump(state, open(st_file, "w"), indent=1, ensure_ascii=False)
    with Pool(WORKERS, initializer=_init) as pool:
        while True:
            open_b = [b for b in state["branches"] if b.get("result") is None]
            if open_b:
                b = open_b[0]
            else:
                slow, L = slowed()
                if not slow:
                    time.sleep(120); continue
                gen, best, x, fam = main_state()
                stuck = diagnose(L, fam)
                epoch = len(state.get("adoptions", []))
                # branches already tried for an aim: those of this anatomy (epoch) started from a main mouth like today's
                # (within 3 %); once the main has moved on, the same direction from it is a new experiment
                done = lambda f: [bb for bb in state["branches"] if bb["aim"] == f and bb.get("epoch", 0) == epoch
                                  and abs(bb.get("main_best", best) - best) <= 0.03 * best]
                aims = [q for q in stuck if len(done(q[0])) < 3]
                if not aims:
                    print(f"no flagged family left to branch for (flagged: {stuck}); waiting", flush=True)
                    time.sleep(600); continue
                aim = aims[0][0]; nb = len(state["branches"]) + 1; tag = f"branch_{nb}"
                base_anat = A.load_adopted(MAIN)
                print(f"main run slowed at generation {gen} (best {best:.3f}); flagged: {stuck}; aim: {aim}; "
                      f"his anatomy now: {base_anat or 'as built'}", flush=True)
                base = pool.map(_eval, [(x, base_anat)])[0]
                detail = pool.map(_detail, [(x, base_anat)])[0]
                used = {k for bb in done(aim) for k in bb["knobs"]}      # each new branch for the same aim: a new direction
                if aim == "mouth":
                    anat0, drec = direction_mouth(pool, x, tag, skip=used, base_anat=base_anat)
                    json.dump(drec, open(OUT / f"{tag}_direction.json", "w"), indent=1, ensure_ascii=False)
                else:
                    direction, _ = scan(pool, x, aim, base, tag, skip=used, base_anat=base_anat)
                    anat0 = {k: 0.0 for k, _, _ in direction[:4]}
                knobs = list(anat0)
                print(f"  {tag}: direction for {aim}: {anat0}", flush=True)
                if not knobs:
                    state["branches"].append(dict(n=nb, tag=tag, aim=aim, knobs=[], epoch=epoch, main_gen=gen,
                                                  result=dict(success=False, note="no part of his anatomy moves it")))
                    save(); continue
                b = dict(n=nb, tag=tag, aim=aim, knobs=knobs, direction=anat0, base_anatomy=base_anat, epoch=epoch,
                         main_gen=gen, main_best=best, flagged=stuck,
                         start=dict(families=base["families"], score=base["score"], sounds=base["sounds"], small=base["small"]),
                         detail=detail, phases={}, result=None)
                np.save(OUT / f"{tag}_x0.npy", x)
                state["branches"].append(b); save()
            tag, aim, knobs, base_anat = b["tag"], b["aim"], b["knobs"], b.get("base_anatomy", {})
            x0 = np.load(OUT / f"{tag}_x0.npy"); base = dict(b["start"]); n = len(x0)
            z = np.r_[x0, [b["direction"][k] for k in knobs]]
            for phase in PHASES:                     # re-learn, then protect (each resumes from its own saved state)
                if phase in b["phases"]:
                    z = np.load(OUT / f"{tag}_{phase}_z.npy"); continue
                S = run_phase(pool, tag, phase, z, knobs, base, aim, base_anat)
                z = np.array(S["best"][1]); np.save(OUT / f"{tag}_{phase}_z.npy", z)
                ob = S["best"][2]
                b["phases"][phase] = dict(stopped=S["why"], generations=S["gen"], total=ob["score"], aim=ob["families"][aim],
                                          families=ob["families"], anatomy={k: float(v) for k, v in zip(knobs, z[n:])})
                save()
            why = "; ".join(f"{p_}: {v['stopped']} after {v['generations']}" for p_, v in b["phases"].items())
            own = {k: float(v) for k, v in zip(knobs, z[n:])}; full = A.merged(base_anat, own)
            ob = pool.map(_eval, [(z[:n], full)])[0]
            _, mbest, xm, _ = main_state()
            om = pool.map(_eval, [(xm, base_anat)])[0]          # the main mouth as it is now (its anatomy: base_anat)
            verdict = judge(ob, base, mbest); ev = every_way(ob, om)
            success = verdict["beats_main"] and not verdict["families_worse_than_start"] and \
                not verdict["sounds_worse_than_start_db"] and ob["families"][aim] < base["families"][aim]
            ledger = dict(before=A_describe(pool, base_anat), after=A_describe(pool, full), as_built=A_describe(pool, {}))
            y_main = pool.map(_render, [(xm, base_anat)])[0]; y_b = pool.map(_render, [(z[:n], full)])[0]
            np.save(OUT / f"{tag}_best.npy", y_b)
            listening3([y_main, y_b], OUT / f"{tag}_his_main_branch.wav")
            rec = dict(stopped=why, generations=sum(v["generations"] for v in b["phases"].values()),
                       anatomy={k: round(v, 4) for k, v in own.items()},
                       anatomy_x={k: (f"{v:+.1f} mm" if k in A.MM else f"x{2 ** v:.2f}") for k, v in own.items()},
                       ledger=ledger, families=ob["families"], aim_from_to=[base["families"][aim], ob["families"][aim]],
                       small=ob["small"], success=bool(success), every_way=ev, adopted=bool(ev["better_in_every_way"]),
                       rule_broken=broken(ob, base, aim), **verdict)
            b["result"] = rec; save()
            (ROOT / "models/evolve").mkdir(exist_ok=True)
            json.dump(dict(rec, aim=aim, knobs=knobs, base_anatomy=base_anat, start=base, **E2.readable(z[:n])),
                      open(ROOT / f"models/evolve/{tag}_best.json", "w"), indent=1, ensure_ascii=False)
            print(f"  {tag} done ({why}): {'SUCCESS' if success else 'no success'}; better than the main in every way: "
                  f"{ev['better_in_every_way']} {json.dumps(rec, ensure_ascii=False)}", flush=True)
            if ev["better_in_every_way"]:
                adopt(state, b, z[:n], full, ob, y_b); save()


def _describe_job(anat):
    return A.describe(anat)


def A_describe(pool, anat):
    return pool.map(_describe_job, [anat])[0]


if __name__ == "__main__":
    main()
