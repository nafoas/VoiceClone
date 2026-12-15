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
            twice the difference that counts as his) and not improving (less than STUCK, 3 %, better over the last 100
            generations) is stuck; they are ranked by how far off they are. The stuck family's details are written down
            (which vowel's which resonance, which sound's which band ...). The first stuck family not yet branched for
            is the aim.
 3. SCAN    every part of his anatomy (anatomy.py, 16 knobs), one step each way, with the main mouth's best way of
            saying it: which parts, changed which way, move the aim toward his clip. The best few (up to 4) are this
            branch's DIRECTION.
 4. BRANCH  a search of its own: those parts of his anatomy (no limit on how far) and how he says the phrase (all of
            the main mouth's 318 numbers, from its best, so he can re-learn to say it in the changed mouth), aimed at his
            clip in every regard (the main's total, the aim counting twice), under his rule:
              - "an improvement somewhere can't be at the expense of everything else": no other family, and no sound
                (its spectrogram distance), may lose more than half of what the aim gains (a try that does is
                refused);
              - "he stays small": his outer sizes (head length and width, how far down his neck the larynx sits, his
                nose, his cheeks) are measured; growth costs a little (SMALL per doubling: a tie-breaker that prefers the
                smaller of two equally good mouths, never a wall).
 5. JUDGE   when the branch stalls: it SUCCEEDS if its total beats the main's best, no family and no sound ends worse
            than where it started, and the aim got better. A success is NOT made the main mouth: it is saved with a
            listening file (his clip, the main mouth, the branch) and an anatomy ledger (before / after, in cm) for
            Da Boss's ear and OK (BUILD_RULES §5). Then the next direction, or the next stuck family.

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

OUT = E.OUT; MAIN = os.environ.get("MAIN", "phrase1id")
WORKERS = int(os.environ.get("WORKERS", "2"))
SLOW, WINDOW, STUCK, FAR = 0.01, 50, 0.03, 2.0
SMALL = 0.05            # per doubling of an outer size
POP = int(os.environ.get("POP", "24")); PATIENCE = int(os.environ.get("PATIENCE", "60")); MAXGEN = int(os.environ.get("MAXGEN", "400"))
NDIR = 4
FAMS = ("spectrogram", "bands", "loudness", "hum", "purity", "mouth", "joins", "hiss")
OCT = [125 * 2 ** k for k in range(8)]


# --- workers ----------------------------------------------------------------------------------------------------------
_W = {}


def _init():
    import identity as I
    M = E._load(); A.install(M["B"], M["P"]); A.set_desc_args(M["sh"], 1.0, M["two"], M["sizes"])
    _W["J"] = I.Identity([(l, s, e) for l, s, e in E.SOUNDS], E.WIN)


def _eval(job):
    """(articulation x, anatomy dict) -> (families, total, per-sound spectrogram dB, smallness) or None."""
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
    L = [json.loads(l) for l in open(OUT / f"{MAIN}_log.jsonl")]
    if len(L) < WINDOW + 1:
        return False, L
    return (L[-WINDOW - 1]["best"] - L[-1]["best"]) / L[-WINDOW - 1]["best"] < SLOW, L


def diagnose(L, fam_now):
    """Stuck families, most far-off first: [(family, value now, improvement over the last 100 generations)]."""
    old = L[max(0, len(L) - 101)]
    out = []
    for f in FAMS:
        v, v0 = fam_now[f], old[f"best_{f}"]
        gain = (v0 - v) / v0 if v0 > 0 else 0.0
        if v > FAR and gain < STUCK:
            out.append((f, round(v, 3), round(gain, 4)))
    return sorted(out, key=lambda r: -r[1])


def soft(v):
    return v if v <= 5 else 5 * (1 + np.log(v / 5))


def fitness(o, base, aim):
    """The branch's own score: the total (the aim counting twice), his rule, his smallness."""
    if o is None:
        return 100.0, False
    f, f0 = o["families"], base["families"]
    gain = max(f0[aim] - f[aim], 0.0)
    allowed = 0.5 * gain
    over = sum(max(0.0, (f[k] - f0[k]) - allowed) for k in FAMS if k != aim)
    over += sum(max(0.0, (d - d0) / 3.0 - allowed) for d, d0 in zip(o["sounds"], base["sounds"]))   # dB -> spectrogram units
    total = (sum(soft(f[k]) for k in FAMS) + soft(f[aim])) / (len(FAMS) + 1)
    return total + 1.0 * over + SMALL * o["small"], over == 0.0


def judge(o, base, main_best):
    f, f0 = o["families"], base["families"]
    worse_f = {k: round(f[k] - f0[k], 3) for k in FAMS if f[k] > f0[k]}
    worse_s = {E.SOUNDS[i][0] + f"@{E.SOUNDS[i][1]}": round(d - d0, 2) for i, (d, d0) in enumerate(zip(o["sounds"], base["sounds"])) if d > d0}
    return dict(total=round(o["score"], 4), main_best_now=round(main_best, 4), beats_main=o["score"] < main_best,
                families_worse_than_start=worse_f, sounds_worse_than_start_db=worse_s)


def scan(pool, x, aim, base, tag, skip=()):
    jobs, keys = [], []
    for k in A.KNOBS:
        st = A.STEP.get(k, np.log2(1.25))
        for sg in (+1, -1):
            if k == "vestibule" and sg < 0:
                continue          # none now: it can only be added
            jobs.append((x, {k: sg * st})); keys.append((k, sg * st))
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


def run_branch(pool, tag, x0, knobs, aim, base, steps):
    """CMA over [x (318, bounded 0..1), the knobs (unbounded)]; returns (best record, stop reason)."""
    import cma
    st_path, log_path = OUT / f"{tag}_es.pkl", OUT / f"{tag}_log.jsonl"
    n = len(x0); nk = len(knobs)
    anat_of = lambda z: {k: float(v) for k, v in zip(knobs, z[n:])}
    if st_path.exists():
        S = pickle.load(open(st_path, "rb")); es = S["es"]; print(f"  {tag}: resumed at generation {S['gen']}", flush=True)
    else:
        z0 = np.r_[x0, np.zeros(nk)]                      # the main mouth's best, exactly
        stds = [0.03] * n + [steps[k] for k in knobs]
        es = cma.CMAEvolutionStrategy(z0, 1.0, {"bounds": [[0] * n + [None] * nk, [1] * n + [None] * nk], "CMA_stds": stds,
                                               "CMA_diagonal": True, "popsize": POP, "seed": 1216, "verbose": -9})
        S = dict(gen=0, best=(fitness(base, base, aim)[0], z0, base), last_gain=0)
    while S["gen"] < MAXGEN:
        t0 = time.time(); S["gen"] += 1; g = S["gen"]
        Z = es.ask(); O = pool.map(_eval, [(z[:n], anat_of(z)) for z in Z])
        FK = [fitness(o, base, aim) for o in O]; F = [a for a, _ in FK]
        es.tell(Z, F); k = int(np.argmin(F))
        if F[k] < S["best"][0] * (1 - 0.002):
            S["last_gain"] = g
        if F[k] < S["best"][0]:
            S["best"] = (F[k], np.array(Z[k]), O[k])
        ob = S["best"][2]
        rec = dict(gen=g, fit=round(S["best"][0], 4), total=round(ob["score"], 4), aim=round(ob["families"][aim], 3),
                   gen_fit=round(F[k], 4), median=round(float(np.median(F)), 4), sigma=round(float(es.sigma), 4),
                   refused=int(sum(not ok for _, ok in FK)), anatomy={a: round(b, 3) for a, b in anat_of(S["best"][1]).items()},
                   small=round(ob["small"], 3), secs=round(time.time() - t0, 1), families={a: round(b, 3) for a, b in ob["families"].items()})
        open(log_path, "a").write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"  {tag} gen {g}: fit {rec['fit']:.3f} total {rec['total']:.3f} {aim} {rec['aim']:.2f} anatomy {rec['anatomy']} "
              f"small {rec['small']:.2f} refused {rec['refused']}/{len(F)} {rec['secs']}s", flush=True)
        pickle.dump(dict(S, es=es), open(str(st_path) + ".tmp", "wb")); os.replace(str(st_path) + ".tmp", st_path)
        if g - S["last_gain"] >= PATIENCE:
            return S, "stalled"
    return S, "max generations"


def listening3(ys, path):
    """His clip, the main mouth, the branch: each at his loudness (as evolve1.listening), 0.6 s apart."""
    import soundfile as sf
    X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
    a, b = int(E.WIN[0] * 48000), int(E.WIN[1] * 48000); rms = lambda w: np.sqrt(np.mean(w[a:b] ** 2))
    fade = np.linspace(0, 1, 480); out = []
    for s in [X] + [y * rms(X) / rms(y) for y in ys]:
        seg = s[a:b].copy(); seg[:480] *= fade; seg[-480:] *= fade[::-1]; out += [seg, np.zeros(28800)]
    z = np.concatenate(out); sf.write(path, z * 0.7 / np.abs(z).max(), 48000, subtype="PCM_24")


def main():
    st_file = OUT / "branch_state.json"
    state = json.load(open(st_file)) if st_file.exists() else dict(branches=[])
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
                done = lambda f: [bb for bb in state["branches"] if bb["aim"] == f]
                aims = [s for s in stuck if len(done(s[0])) < 3 and not any((bb.get("result") or {}).get("success") for bb in done(s[0]))]
                if not aims:
                    print(f"no stuck family left to branch for (stuck: {stuck}); waiting", flush=True)
                    time.sleep(600); continue
                aim = aims[0][0]; nb = len(state["branches"]) + 1; tag = f"branch_{nb}"
                print(f"main run slowed at generation {gen} (best {best:.3f}); stuck: {stuck}; aim: {aim}", flush=True)
                base = pool.map(_eval, [(x, {})])[0]
                detail = pool.map(_detail, [(x, {})])[0]
                used = {k for bb in done(aim) for k in bb["knobs"]}      # each new branch for the same aim: a new direction
                direction, _ = scan(pool, x, aim, base, tag, skip=used)
                knobs = [k for k, _, _ in direction]
                print(f"  {tag}: scan's direction for {aim}: {direction}", flush=True)
                if not knobs:
                    state["branches"].append(dict(n=nb, aim=aim, knobs=[], result="no part of his anatomy moves it (scan)",
                                                  main_gen=gen)); json.dump(state, open(st_file, "w"), indent=1, ensure_ascii=False)
                    continue
                b = dict(n=nb, tag=tag, aim=aim, knobs=knobs, direction=direction, main_gen=gen, main_best=best,
                         stuck=stuck, start=dict(families=base["families"], score=base["score"], sounds=base["sounds"],
                                                 small=base["small"]), detail=detail, result=None)
                np.save(OUT / f"{tag}_x0.npy", x)
                state["branches"].append(b); json.dump(state, open(st_file, "w"), indent=1, ensure_ascii=False)
            tag, aim, knobs = b["tag"], b["aim"], b["knobs"]
            x0 = np.load(OUT / f"{tag}_x0.npy"); base = dict(b["start"])
            steps = {k: A.STEP.get(k, np.log2(1.25)) for k in knobs}
            S, why = run_branch(pool, tag, x0, knobs, aim, base, steps)
            n = len(x0); zb = S["best"][1]; anat = {k: float(v) for k, v in zip(knobs, zb[n:])}
            ob = S["best"][2]; _, mbest, xm, _ = main_state()
            verdict = judge(ob, base, mbest)
            success = verdict["beats_main"] and not verdict["families_worse_than_start"] and \
                not verdict["sounds_worse_than_start_db"] and ob["families"][aim] < base["families"][aim]
            ledger = dict(before=A_describe(pool, {}), after=A_describe(pool, anat))
            y_main = pool.map(_render, [(xm, {})])[0]; y_b = pool.map(_render, [(zb[:n], anat)])[0]
            np.save(OUT / f"{tag}_best.npy", y_b)
            listening3([y_main, y_b], OUT / f"{tag}_his_main_branch.wav")
            rec = dict(stopped=why, generations=S["gen"], anatomy={k: round(v, 4) for k, v in anat.items()},
                       anatomy_x={k: (f"{v:+.1f} mm" if k in A.MM else f"x{2 ** v:.2f}") for k, v in anat.items()},
                       ledger=ledger, families=ob["families"], aim_from_to=[base["families"][aim], ob["families"][aim]],
                       small=ob["small"], success=bool(success), **verdict)
            b["result"] = rec
            json.dump(state, open(st_file, "w"), indent=1, ensure_ascii=False)
            (ROOT / "models/evolve").mkdir(exist_ok=True)
            json.dump(dict(rec, aim=aim, knobs=knobs, start=base, **E2.readable(zb[:n])),
                      open(ROOT / f"models/evolve/{tag}_best.json", "w"), indent=1, ensure_ascii=False)
            print(f"  {tag} done ({why}): {'SUCCESS' if success else 'no success'} {json.dumps(rec, ensure_ascii=False)}", flush=True)


def _describe_job(anat):
    return A.describe(anat)


def A_describe(pool, anat):
    return pool.map(_describe_job, [anat])[0]


if __name__ == "__main__":
    main()
