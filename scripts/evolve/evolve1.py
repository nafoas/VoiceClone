"""Evolution, phrase 1: "Nannarmunis" (Da Boss 12-14: "abandon the previous month's stuff entirely. This is a new
mouth where he says things a different way ... Go back to the algorithm concept. Make an algorithm that iterates him
saying these vowels and consonants, with the clip as the goal, and iterate it many many times until it reaches a point
where it sounds the best, generation at a time").

The mouth: his rebuilt bun mouth as it stands (docs/BUN_REBUILD.md §10-12: his full rabbit nose at the data's size
with the scrunch, the two-chamber maxillary sinus, the bun seals, his buzz through his folds; anatomy held as built).
How he says things is NOT carried over: every sound starts from a plain textbook gesture (SEED below, written fresh,
nothing from last month's fits), and the evolution finds how he says it in this mouth.

The genome, for each of his 10 sounds (n ã n ɐ˞ ɹ m ũ n iː ɕ, his clip's labels):
  11 mouth controls: jaw, tongue body / front / tip / root, lips, rounding, soft palate (velum), larynx height,
     lip folds (the bun M seal), tongue sides
  his nostrils: scrunch (x1 at rest .. x0.005)
  his folds: how hard they vibrate (x0 .. x1.5 of his buzz), how far apart they are held (0 .. 0.05 cm2: breathy,
     voiceless), how softly they close (0 .. 1.5 ms)
and for each change from one sound to the next: when the movement is centred (his boundary +-30 ms) and how long it
takes (5-80 ms). 168 numbers.
His pitch and each sound's place in time come from his clip (as before; ROADMAP step 7 is later). His voice is his
recovered buzz. Nothing is done to the sound after his mouth and head.

The search: CMA-ES (an evolution strategy: each generation a population of variations of the current best guess is
rendered and judged; the best of them move the guess; repeat), separable form for 168 numbers. The judge:
scripts/evolve/ear.py (the overnight listener-models against his clip, with the whole-phrase word check leading; run 1,
12-14, stopped at generation 25: it was picking lucky apparent-age readings while losing his words). When it stalls it restarts from the best with
a bigger population, twice; then it stops.

Writes (out/evolve/, scratch): phrase1_log.jsonl (every generation), phrase1_best.json (the best so far, readable),
phrase1_es.pkl (the search's state, to resume), phrase1_best.npy and phrase1_gNNNN.wav (the best, at checkpoints).
Run from the repo root: python scripts/evolve/evolve1.py   (RESUME=1 continues from phrase1_es.pkl)
"""
import json, os, pickle, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "out/evolve"; OUT.mkdir(parents=True, exist_ok=True)
TAG = os.environ.get("TAG", "phrase1")

SOUNDS = [("n", .05, .155), ("ã", .155, .30), ("n", .30, .375), ("ɐ˞", .375, .47), ("ɹ", .47, .52), ("m", .52, .61),
          ("ũ", .61, .73), ("n", .73, .79), ("iː", .79, .99), ("ɕ", 1.02, 1.11)]
WIN = (0.03, 1.14)                 # the stretch judged (his voice starts 0.03; the ɕ ends 1.11)
DUR = 1.20
VON, VOFF = 0.03, 1.11             # his voice: on (20 ms ramp) .. off (30 ms ramp)
ART = ["jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx", "folds", "sides"]
GENE = ART + ["lg_scrunch", "amp", "abd", "soft"]
LO = dict(jaw=0, body=-1, front=0, tip=0, root=-1, lips=0, round=0, velum=0, larynx=0, folds=0, sides=0,
          lg_scrunch=np.log10(0.005), amp=0.0, abd=0.0, soft=0.0)
HI = dict(jaw=1, body=1, front=1, tip=1, root=1, lips=1, round=1, velum=1, larynx=1, folds=1, sides=1,
          lg_scrunch=0.0, amp=1.5, abd=0.05, soft=1.5)
OFF, DMIN, DMAX = 0.03, 0.005, 0.08

# textbook gestures (IPA articulation, written fresh for this mouth; the evolution moves everything)
_V = dict(jaw=.4, body=0, front=.5, tip=0, root=0, lips=.6, round=0, velum=0, larynx=0, folds=0, sides=1,
          lg_scrunch=0, amp=1, abd=0, soft=0)
SEED = {
    "n": dict(_V, jaw=.15, body=.2, front=.6, tip=1, velum=.8),                      # tip sealed at the ridge, nose open
    "ã": dict(_V, jaw=.7, body=-.4, front=.4, lips=.8, velum=.4),                     # open, nasalised
    "ɐ˞": dict(_V, jaw=.5, front=.4, tip=.5, root=-.2, round=.2, velum=.1),           # central, tip curled up
    "ɹ": dict(_V, jaw=.35, body=.2, front=.4, tip=.6, root=-.3, lips=.5, round=.4),   # tip up, root back, lips rounded
    "m": dict(_V, jaw=.2, lips=0, folds=1, velum=.8),                                 # lips and folds sealed, nose open
    "ũ": dict(_V, jaw=.3, body=.6, front=.1, lips=.3, round=.8, velum=.4),            # high back rounded, nasalised
    "iː": dict(_V, jaw=.2, body=.8, front=.9, tip=.1, root=.2, lips=.7),              # high front spread
    "ɕ": dict(_V, jaw=.15, body=.8, front=.85, tip=.3, root=.2, lips=.5, round=.2, amp=.3, abd=.025),  # tongue blade
}                                                                                     # near the palate, folds apart
NS, NG, NB = len(SOUNDS), len(GENE), len(SOUNDS) - 1
DIM = NS * NG + 2 * NB


def decode(x):
    x = np.clip(np.asarray(x, float), 0, 1)
    snd = [{g: LO[g] + x[i * NG + j] * (HI[g] - LO[g]) for j, g in enumerate(GENE)} for i in range(NS)]
    tb = x[NS * NG:].reshape(NB, 2)
    moves = [dict(off=-OFF + 2 * OFF * a, dur=DMIN + b * (DMAX - DMIN)) for a, b in tb]
    return snd, moves


def encode(snd, moves):
    x = [(s[g] - LO[g]) / (HI[g] - LO[g]) for s in snd for g in GENE]
    for m in moves:
        x += [(m["off"] + OFF) / (2 * OFF), (m["dur"] - DMIN) / (DMAX - DMIN)]
    return np.array(x)


def x_seed():
    return np.clip(encode([SEED[l] for l, _, _ in SOUNDS], [dict(off=0.0, dur=0.03)] * NB), 0.02, 0.98)


def schedule(moves):
    """Each change's (start, end), in order, never overlapping."""
    out, last = [], 0.0
    for i, m in enumerate(moves):
        b = 0.5 * (SOUNDS[i][2] + SOUNDS[i + 1][1]) + m["off"]
        a, e = b - m["dur"] / 2, b + m["dur"] / 2
        a = max(a, last + 1e-4); e = max(e, a + 1e-3); out.append((a, e)); last = e
    return out


def values_at(t, snd, sch):
    """Every gene's value at time t (raised-cosine movements between sounds)."""
    i = 0
    while i < len(sch) and t >= sch[i][1]:
        i += 1
    if i < len(sch) and t > sch[i][0]:
        u = (t - sch[i][0]) / (sch[i][1] - sch[i][0]); w = 0.5 - 0.5 * np.cos(np.pi * min(max(u, 0), 1))
        return {g: (1 - w) * snd[i][g] + w * snd[i + 1][g] for g in GENE}
    return dict(snd[i])


# --- the mouth (worker side) -----------------------------------------------------------------------------------------
_M = {}


def _load():
    if _M:
        return _M
    sys.path.insert(0, str(ROOT / "scripts/rebuild")); sys.path.insert(0, str(ROOT / "scripts/build"))
    argv = sys.argv; sys.argv = sys.argv[:1]
    import phrase4 as P   # noqa: E402  (his rebuilt mouth, version A: hummy_nose_scrunch_strict's body)
    sys.argv = argv
    sh, two, sizes, _, fixed = P.body("A"); P.P4.FIXED.update(fixed); P.B.LAMBDA = P.P4.FIXED["lam"]
    B, D, V = P.B, P.D, P.V
    f0_at = P.his_pitch()
    # his cycles re-timed to his pitch, once (the same for every genome); and the same softened by 1.5 ms
    ops = D.OPS; native = B.SR / np.mean([len(o) for o in ops]); out = []; j = 0
    while len(out) < DUR * B.SR:
        t = len(out) / B.SR; o = ops[j % len(ops)]; n = max(8, int(round(len(o) * native / f0_at(t))))
        out.extend(np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, len(o), endpoint=False), o)); j += 1
    raw = np.array(out[: int(DUR * B.SR)])
    _M.update(P=P, B=B, D=D, V=V, sh=sh, two=two, sizes=sizes, raw=raw, soft=D.soften(raw, HI["soft"]),
              chink=P.P4.FIXED["chink_mm2"] / 100.0, head=P.HEAD_CM)
    return _M


def _rc(u):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))


def render(x):
    """48 kHz audio on his clip's timeline (0 .. DUR), or None if the mouth went unstable."""
    snd, moves = decode(x); sch = schedule(moves)
    return render_at(lambda t: values_at(t, snd, sch))


def render_at(at):
    """The same, from at(t) -> every gene's value at time t."""
    M = _load(); P, B, D, V = M["P"], M["B"], M["D"], M["V"]
    nfr = int(DUR * B.SR) // V.STEP + 1; n = (nfr - 1) * V.STEP; ft = np.arange(nfr) * V.STEP / B.SR
    frames, noses, vo = [], [], []
    for t in ft:
        v = at(t)
        frames.append(B.frame(B.P3(**{k: v[k] for k in ART}), D.PARTS))
        fn = B.full_nose(**P.P4.full_of(M["sh"], 10 ** v["lg_scrunch"], M["two"], M["sizes"]))
        noses.append((fn["nose_area"], fn["nose2"][2])); vo.append((v["amp"], v["abd"], v["soft"]))
    B.setup(D.PARTS, P.P4.full_of(M["sh"], 1.0, M["two"], M["sizes"]))
    w = B.walls(frames[0]["areas"], D.PARTS); V.set_walls(*w[0], nose=w[1])
    tt = np.arange(n) / B.SR; vo = np.array(vo)
    amp, abd, sw = (np.interp(tt, ft, vo[:, k]) for k in range(3))
    sw = sw / HI["soft"]
    d = ((1 - sw) * M["raw"][:n] + sw * M["soft"][:n]) * amp + abd + M["chink"]
    d *= np.minimum(_rc((tt - VON) / 0.02), 1 - _rc((tt - VOFF) / 0.03))
    try:
        y, U = V.synth_area(frames, d, B.LUNG, B.THICK, follow=True, noses=noses)
    except Exception:
        return None
    if not np.all(np.isfinite(y)) or np.abs(y).max() > 50:
        return None
    z = P.BV.head_baffle_filter(resample_poly(y, 160, 147), 48000, M["head"])
    return np.r_[z, np.zeros(48000)][: int(DUR * 48000)]


def readable(x):
    snd, moves = decode(x)
    return dict(sounds=[dict(sound=l, at=[s, e], **{g: round(float(v[g]), 4) for g in GENE}) for (l, s, e), v in zip(SOUNDS, snd)],
                moves=[dict(between=f"{SOUNDS[i][0]}>{SOUNDS[i + 1][0]}", off_ms=round(m["off"] * 1000, 1),
                            dur_ms=round(m["dur"] * 1000, 1)) for i, m in enumerate(moves)])


def listening(y, path):
    """His clip's stretch, then ours, each at his loudness over the judged stretch (10 ms fades, 0.6 s gap)."""
    X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
    a, b = int(WIN[0] * 48000), int(WIN[1] * 48000); rms = lambda w: np.sqrt(np.mean(w[a:b] ** 2))
    fade = np.linspace(0, 1, 480); out = []
    for s in (X, y * rms(X) / rms(y)):
        seg = s[a:b].copy(); seg[:480] *= fade; seg[-480:] *= fade[::-1]; out += [seg, np.zeros(28800)]
    z = np.concatenate(out); sf.write(path, z * 0.7 / np.abs(z).max(), 48000, subtype="PCM_24")


def main():
    import cma
    sys.path.insert(0, str(ROOT / "scripts/evolve"))
    import ear
    J = ear.Judge([(l, s, e) for l, s, e in SOUNDS], WIN)
    pop = int(os.environ.get("POP", "24")); maxgen = int(os.environ.get("MAXGEN", "100000"))
    patience = int(os.environ.get("PATIENCE", "150")); every = int(os.environ.get("EVERY", "25"))
    st_path, log_path = OUT / f"{TAG}_es.pkl", OUT / f"{TAG}_log.jsonl"
    if os.environ.get("RESUME") == "1" and st_path.exists():
        S = pickle.load(open(st_path, "rb")); es = S["es"]
        print(f"resumed at generation {S['gen']}, best {S['best'][0]:.3f}", flush=True)
        if os.environ.get("REJUDGE") == "1":   # the judge changed: the best so far is judged again by it
            with Pool(1, initializer=_load) as p1:
                yb = p1.map(render, [S["best"][1]])[0]
            ob = J.judge(yb); S["best"] = (ob["score"], S["best"][1], ob); S["last_gain"] = S["gen"]
            print(f"  re-judged by the new judge: best {ob['score']:.3f} (age {ob['age']:.1f})", flush=True)
    else:
        x0 = x_seed()
        es = cma.CMAEvolutionStrategy(x0, 0.2, {"bounds": [0, 1], "popsize": pop, "CMA_diagonal": True, "seed": 1214, "verbose": -9})
        S = dict(gen=0, best=(np.inf, x0, None), last_gain=0, restarts=0, pop=pop)
        log_path.unlink(missing_ok=True)
        with Pool(1, initializer=_load) as p1:
            y0 = p1.map(render, [x0])[0]
        o0 = J.judge(y0); S["best"] = (o0["score"], x0, o0)
        print(f"generation 0 (the textbook start): {o0['score']:.3f}  heard {J.transcript(y0)}", flush=True)
        listening(y0, OUT / f"{TAG}_g0000.wav"); np.save(OUT / f"{TAG}_best.npy", y0)
    with Pool(4, initializer=_load) as pool:
        while S["gen"] < maxgen:
            t0 = time.time(); S["gen"] += 1; g = S["gen"]
            X = es.ask(); Y = pool.map(render, X)
            O = [J.judge(y) if y is not None else None for y in Y]
            F = [o["score"] if o is not None else 100.0 for o in O]
            es.tell(X, F); k = int(np.argmin(F)); improved = F[k] < S["best"][0] - 1e-9
            if F[k] < S["best"][0] * (1 - 0.002):
                S["last_gain"] = g
            if improved:
                S["best"] = (F[k], np.array(X[k]), O[k]); np.save(OUT / f"{TAG}_best.npy", Y[k])
                json.dump(dict(gen=g, score=F[k], measures={a: b for a, b in O[k].items()}, **readable(X[k])),
                          open(OUT / f"{TAG}_best.json", "w"), indent=1, ensure_ascii=False)
            o = O[k] or {}
            rec = dict(gen=g, best=round(S["best"][0], 4), gen_best=round(F[k], 4), gen_median=round(float(np.median(F)), 4),
                       sigma=round(float(es.sigma), 4), failed=int(sum(f >= 100 for f in F)), secs=round(time.time() - t0, 1),
                       **{a: round(b, 4) for a, b in o.items() if isinstance(b, float)})
            open(log_path, "a").write(json.dumps(rec) + "\n")
            print(f"gen {g}: best {S['best'][0]:.3f} (this gen {F[k]:.3f}, median {np.median(F):.3f}) sigma {es.sigma:.3f} "
                  f"{rec['secs']}s", flush=True)
            if g % every == 0:
                yb = np.load(OUT / f"{TAG}_best.npy"); listening(yb, OUT / f"{TAG}_g{g:04d}.wav")
                ob = S["best"][2] or {}
                print(f"  checkpoint {g}: best {S['best'][0]:.3f} heard {J.transcript(yb)} ({J.phone_errors(yb)} phone errors "
                      f"vs his {''.join(ear.VOCAB[i] for i in J.his_ids)}) | words {ob.get('words', 0):.2f} "
                      f"diction {ob.get('diction', 0):.3f} age {ob.get('age', 0):.1f} (his {J.clip['age']:.1f})", flush=True)
            pickle.dump(dict(S, es=es), open(str(st_path) + ".tmp", "wb")); os.replace(str(st_path) + ".tmp", st_path)
            if g - S["last_gain"] >= patience:
                if S["restarts"] >= 2:
                    print(f"stalled for {patience} generations after 2 restarts: done at generation {g}", flush=True)
                    break
                S["restarts"] += 1; S["pop"] *= 2; S["last_gain"] = g
                es = cma.CMAEvolutionStrategy(np.clip(S["best"][1], 0.01, 0.99), 0.1,
                                              {"bounds": [0, 1], "popsize": S["pop"], "CMA_diagonal": True,
                                               "seed": 1214 + S["restarts"], "verbose": -9})
                print(f"stalled: restart {S['restarts']} from the best, population {S['pop']}", flush=True)
    print(f"best {S['best'][0]:.3f}", flush=True)


if __name__ == "__main__":
    main()
