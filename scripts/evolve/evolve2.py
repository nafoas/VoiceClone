"""Evolution 2, phrase 1: "Nannarmunis" aimed at his clip in every regard (Da Boss 12-15: "scrap this, and attempt the
algorithm again, except it is explicitly trying to make him sound like him and the way he says things in as many ways
as possible. The goal is an identical 1:1 correspondence in every single major objectively verifiable aspect - the
spectrogram, the bands, everything. We either get there, or we eventually hit a wall, and we figure out how we can get
further").

What changed from evolve1.py (which stays as the record):
- The judge is his clip itself, in every measurable way (scripts/evolve/identity.py: spectrogram, bands, loudness,
  his hum, his purity, his mouth's resonances and glides, his joins, his s). No listener-models in the score.
- The way he says things: each sound now has a START and an END shape (all 15 of its settings each), and glides from
  one to the other while it is held, as he does (his sounds melt; his vowels glide). Still a mouth saying it (two
  targets per sound and the movements between them), never a frame-by-frame trace of the clip.
- Fresh from the same textbook gestures (start = end).
318 numbers. The mouth, the voice, his pitch and timing: as evolve1.py.

Writes (out/evolve/): phrase1id_log.jsonl, phrase1id_best.json / .npy, phrase1id_es.pkl, phrase1id_gNNNN.wav.
Run from the repo root: python scripts/evolve/evolve2.py   (RESUME=1 continues)
"""
import json, os, pickle, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evolve"))
import evolve1 as E      # noqa: E402  (the mouth, the voice, the sounds, the textbook gestures, the listening file)
import anatomy as A      # noqa: E402  (the anatomy adopted from Branched Bnuys, if any)

OUT = E.OUT; TAG = os.environ.get("TAG", "phrase1id")
SOUNDS, GENE, LO, HI = E.SOUNDS, E.GENE, E.LO, E.HI
NS, NG, NB = E.NS, E.NG, E.NB
DIM = 2 * NS * NG + 2 * NB


def _init_worker():
    """His mouth, with the anatomy adopted from branches (models/evolve/<TAG>_anatomy.json); without that file the
    mouth is exactly as built."""
    M = E._load(); a = A.load_adopted(TAG)
    if a:
        A.install(M["B"], M["P"]); A.set_anatomy(a)
    return M


def decode(x):
    x = np.clip(np.asarray(x, float), 0, 1)
    val = lambda i, j: {g: LO[g] + x[i + k] * (HI[g] - LO[g]) for k, g in enumerate(GENE)}
    start = [val(2 * s * NG, 0) for s in range(NS)]
    end = [val((2 * s + 1) * NG, 0) for s in range(NS)]
    tb = x[2 * NS * NG:].reshape(NB, 2)
    moves = [dict(off=-E.OFF + 2 * E.OFF * a, dur=E.DMIN + b * (E.DMAX - E.DMIN)) for a, b in tb]
    return start, end, moves


def x_seed():
    seed = [E.SEED[l] for l, _, _ in SOUNDS]
    x = []
    for s in seed:
        v = [(s[g] - LO[g]) / (HI[g] - LO[g]) for g in GENE]
        x += v + v                                   # start = end
    x += [0.5, (0.03 - E.DMIN) / (E.DMAX - E.DMIN)] * NB
    return np.clip(np.array(x), 0.02, 0.98)


def at_fn(x):
    start, end, moves = decode(x); sch = E.schedule(moves)
    holds = [((sch[i - 1][1] if i > 0 else 0.0), (sch[i][0] if i < NB else E.DUR)) for i in range(NS)]

    def at(t):
        i = 0
        while i < NB and t >= sch[i][1]:
            i += 1
        if i < NB and t > sch[i][0]:                 # moving from sound i's end shape to sound i+1's start shape
            u = (t - sch[i][0]) / (sch[i][1] - sch[i][0]); w = 0.5 - 0.5 * np.cos(np.pi * min(max(u, 0), 1))
            return {g: (1 - w) * end[i][g] + w * start[i + 1][g] for g in GENE}
        h0, h1 = holds[i]; u = min(max((t - h0) / max(h1 - h0, 1e-6), 0), 1)
        return {g: (1 - u) * start[i][g] + u * end[i][g] for g in GENE}   # held: gliding from its start to its end
    return at


def render(x):
    return E.render_at(at_fn(x))


def readable(x):
    start, end, moves = decode(x)
    return dict(sounds=[dict(sound=l, at=[s, e], start={g: round(float(a[g]), 4) for g in GENE},
                             end={g: round(float(b[g]), 4) for g in GENE}) for (l, s, e), a, b in zip(SOUNDS, start, end)],
                moves=[dict(between=f"{SOUNDS[i][0]}>{SOUNDS[i + 1][0]}", off_ms=round(m["off"] * 1000, 1),
                            dur_ms=round(m["dur"] * 1000, 1)) for i, m in enumerate(moves)])


def main():
    import cma
    import identity as I
    J = I.Identity([(l, s, e) for l, s, e in SOUNDS], E.WIN)
    pop = int(os.environ.get("POP", "32")); maxgen = int(os.environ.get("MAXGEN", "100000"))
    patience = int(os.environ.get("PATIENCE", "200")); every = int(os.environ.get("EVERY", "50"))
    st_path, log_path = OUT / f"{TAG}_es.pkl", OUT / f"{TAG}_log.jsonl"
    if os.environ.get("RESUME") == "1" and st_path.exists():
        S = pickle.load(open(st_path, "rb")); es = S["es"]
        print(f"resumed at generation {S['gen']}, best {S['best'][0]:.3f}"
              + (f", adopted anatomy {A.load_adopted(TAG)}" if A.load_adopted(TAG) else ""), flush=True)
    else:
        x0 = x_seed()
        es = cma.CMAEvolutionStrategy(x0, 0.2, {"bounds": [0, 1], "popsize": pop, "CMA_diagonal": True, "seed": 1215, "verbose": -9})
        S = dict(gen=0, best=(np.inf, x0, None), last_gain=0, restarts=0, pop=pop)
        log_path.unlink(missing_ok=True)
        with Pool(1, initializer=_init_worker) as p1:
            y0 = p1.map(render, [x0])[0]
        o0 = J.compare(y0); S["best"] = (o0["score"], x0, o0)
        print(f"generation 0 (the textbook start): {o0['score']:.3f} " + " ".join(f"{k} {v:.2f}" for k, v in o0["families"].items()), flush=True)
        E.listening(y0, OUT / f"{TAG}_g0000.wav"); np.save(OUT / f"{TAG}_best.npy", y0)
    with Pool(int(os.environ.get("WORKERS", "4")), initializer=_init_worker) as pool:
        while S["gen"] < maxgen:
            t0 = time.time(); S["gen"] += 1; g = S["gen"]
            X = es.ask(); Y = pool.map(render, X)
            O = [J.compare(y) if y is not None else None for y in Y]
            F = [o["score"] if o is not None else 100.0 for o in O]
            es.tell(X, F); k = int(np.argmin(F))
            if F[k] < S["best"][0] * (1 - 0.002):
                S["last_gain"] = g
            if F[k] < S["best"][0]:
                S["best"] = (F[k], np.array(X[k]), O[k]); np.save(OUT / f"{TAG}_best.npy", Y[k])
                json.dump(dict(gen=g, score=F[k], families=O[k]["families"], **readable(X[k])),
                          open(OUT / f"{TAG}_best.json", "w"), indent=1, ensure_ascii=False)
            fb = S["best"][2]["families"]
            rec = dict(gen=g, best=round(S["best"][0], 4), gen_best=round(F[k], 4), gen_median=round(float(np.median(F)), 4),
                       sigma=round(float(es.sigma), 4), failed=int(sum(f >= 100 for f in F)), secs=round(time.time() - t0, 1),
                       **{f"best_{a}": round(b, 3) for a, b in fb.items()})
            open(log_path, "a").write(json.dumps(rec) + "\n")
            print(f"gen {g}: best {S['best'][0]:.3f} (this gen {F[k]:.3f}, median {np.median(F):.3f}) sigma {es.sigma:.3f} "
                  f"{rec['secs']}s", flush=True)
            if g % every == 0:
                yb = np.load(OUT / f"{TAG}_best.npy"); E.listening(yb, OUT / f"{TAG}_g{g:04d}.wav")
                print(f"  checkpoint {g}: best {S['best'][0]:.3f} | " + " ".join(f"{a} {b:.2f}" for a, b in fb.items())
                      + f" | at his (<=1): {sum(b <= 1 for b in fb.values())}/{len(fb)}", flush=True)
                print("    per sound (spectrogram dB off, loudness dB vs his): "
                      + " ".join(f"{l} {d} {L:+}" for l, d, L in J.per_sound(yb)), flush=True)
            pickle.dump(dict(S, es=es), open(str(st_path) + ".tmp", "wb")); os.replace(str(st_path) + ".tmp", st_path)
            if g - S["last_gain"] >= patience:
                if S["restarts"] >= 2:
                    print(f"stalled for {patience} generations after 2 restarts: a wall, at generation {g}", flush=True)
                    break
                S["restarts"] += 1; S["pop"] *= 2; S["last_gain"] = g
                es = cma.CMAEvolutionStrategy(np.clip(S["best"][1], 0.01, 0.99), 0.1,
                                              {"bounds": [0, 1], "popsize": S["pop"], "CMA_diagonal": True,
                                               "seed": 1215 + S["restarts"], "verbose": -9})
                print(f"stalled: restart {S['restarts']} from the best, population {S['pop']}", flush=True)
    print(f"best {S['best'][0]:.3f}", flush=True)


if __name__ == "__main__":
    main()
