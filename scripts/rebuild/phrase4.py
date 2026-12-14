"""Hummy Bnuy's first whole phrase in his rebuilt mouth (Da Boss 12-14: "I think you're gonna have to actually put
these things together so I can see if Hummy Bnuy was a success").

Two versions, each one body (docs/BUN_REBUILD.md §12):
  A  his nose at the data's size, the maxillary sinus as two chambers, each n's own scrunch (the strict protected
     search's end, models/candidates/hummy_nose_scrunch_strict.json);
  B  12-12's smaller nose (§11's end, models/candidates/full_nose_protected.json) with each n's own scrunch
     (protect4.py's ladder, "compare" row).
Phrase 1, "Nannarmunis", 0.03-1.00 s (the "s" after it is not built, as in every earlier listening file):
  - his four murmurs: the positions the searches found (fitted in this mouth);
  - his five vowels (ã, ɐ˞, ɹ, ũ, iː): each fitted here, in this mouth with this nose (his nostrils at rest), by the
    same measure as the murmurs (his tones re the 1st, 150 Hz-4 kHz, and his bands x2), held at his pitch,
    starting from the old fitted mouth's positions for them; the mouth kept open (>= 0.02 cm2);
  - timing from his clip's labels: each sound held through its label; into an n or m the mouth closes over the
    15 ms before the murmur starts, out of it opens over 25 ms (render_his.py's CLOSE_T / REL_T); vowel to vowel
    a 40 ms glide around the boundary. His nostrils scrunch into each n and relax out of it on the same timing;
  - his voice: his buzz opening his folds (as every held test), each of his cycles re-timed to his clip's pitch at
    that moment; his m and last n closing ~1 ms more softly (Da Boss 12-10); voicing on 0.03-1.00 s with 20 / 30 ms
    ramps; through his head (the same head filter as every render). Nothing else is done to the sound.
Writes out/rebuild/phrase4_{A,B,A0}.npy (48 kHz, his clip's timeline; A0 = A with his nostrils never scrunched)
and out/rebuild/phrase4_vowels.json.
Run from the repo root: python scripts/rebuild/phrase4.py"""
import json, os, sys, time
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import parselmouth as pm
import soundfile as sf
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/rebuild")); sys.path.insert(0, str(ROOT / "scripts/build"))
sys.argv = sys.argv[:1]
import protect4 as P4     # noqa: E402
D, B, C, T, TAGS = P4.D, P4.B, P4.C, P4.T, P4.TAGS
V = B.V
import bun_vtl as BV      # noqa: E402

SR48 = 48000
HEAD_CM = float(json.load(open(ROOT / "models/trial_fixN_mouth.json"))["z"][1])
VT = json.load(open(ROOT / "out/rebuild/vowel_targets.json"))      # his vowels in phrase 1 (scratch: regenerable)
KEYS = ["jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx"]
LO = np.array([0, -1, 0, 0, -1, 0, 0, 0, 0], float); HI = np.array([1, 1, 1, 1, 1, 1, 1, 1, 1], float)
OPEN_MIN = 0.02            # cm2: a vowel keeps the mouth open
LABELS = [("n", 0.05, 0.155, "n@0.05"), ("ã", 0.155, 0.30, "ã"), ("n", 0.30, 0.375, "n@0.30"), ("ɐ˞", 0.375, 0.47, "ɐ˞"),
          ("ɹ", 0.47, 0.52, "ɹ"), ("m", 0.52, 0.61, "m@0.52"), ("ũ", 0.61, 0.73, "ũ"), ("n", 0.73, 0.79, "n@0.73"),
          ("iː", 0.79, 0.99, "i")]
VON, VOFF = 0.03, 1.00
CLOSE_T, REL_T, GLIDE_T = 0.015, 0.025, 0.040


def body(version):
    """(shared nose, two chambers?, size factors, murmur poses by tag (with lg_scrunch for the n's))."""
    if version == "A":
        A = json.load(open(ROOT / "models/candidates/hummy_nose_scrunch_strict.json"))
        return A["shared"], True, None, {g: dict(A["poses"][g]) for g in TAGS}, A["fixed"]
    S = json.load(open(ROOT / "models/candidates/full_nose_protected.json"))
    L = json.load(open(ROOT / "out/rebuild/protect4_strict.json"))["ladder"]
    cmp_ = L[[k for k in L if k.startswith("(compare)")][0]]
    po = {}
    for i, g in enumerate(TAGS):
        p = {k: S["poses"][g][k] for k in P4.P3.PK[i]}
        if T[i]["lab"] == "n":
            p["lg_scrunch"] = float(np.log10(cmp_[g]["scrunch"]))
        po[g] = p
    return S["shared"], False, {k: float(S["shared"][k]) for k in P4.SIZES}, po, S["fixed"]


_CTX = {}


def _vowel_score(x):
    """One vowel held in this mouth with this nose at rest: its capacity score (dB), or a penalty."""
    v, sh, two, sizes = _CTX["v"], _CTX["sh"], _CTX["two"], _CTX["sizes"]
    pose = dict(zip(KEYS, LO + np.clip(x, 0, 1) * (HI - LO)))
    fr = B.frame(B.P3(**pose), D.PARTS)
    shut = float(fr["areas"][16:].min())
    if shut < OPEN_MIN:
        return 50.0 + 1000.0 * (OPEN_MIN - shut)
    B.LAMBDA = P4.FIXED["lam"]; B.setup(D.PARTS, P4.full_of(sh, 1.0, two, sizes))
    drive = B.opening_at(D.OPS, v["f0"], C.DUR) + P4.FIXED["chink_mm2"] / 100.0
    y, _ = B.held(fr, drive, C.DUR, D.PARTS)
    if not np.all(np.isfinite(y)) or np.abs(y).max() > 50:
        return 60.0
    lv = C.tones_of(y, v["f0"]); bd = C.bands_of(y, v["f0"]); e = C.err(lv, v)
    return float(np.sqrt(np.mean(np.r_[e, 2.0 * (bd - np.array(v["bands"]))] ** 2)))


def _init(ctx):
    _CTX.update(ctx); P4.FIXED.update(ctx["fixed"])


def fit_vowels(version, gens=40, pop=12):
    import cma
    sh, two, sizes, _, fixed = body(version); out = {}
    for v in VT:
        x0 = np.clip((np.array(v["old_pose"]) - LO) / (HI - LO), 0.02, 0.98)
        ctx = dict(v=v, sh=sh, two=two, sizes=sizes, fixed=fixed)
        with Pool(4, initializer=_init, initargs=(ctx,)) as pool:
            f0 = pool.map(_vowel_score, [x0])[0]
            es = cma.CMAEvolutionStrategy(x0, 0.15, {"bounds": [0, 1], "popsize": pop, "verbose": -9, "seed": 14})
            best = (f0, x0)
            for _ in range(gens):
                X = es.ask(); F = pool.map(_vowel_score, X); es.tell(X, F)
                k = int(np.argmin(F))
                if F[k] < best[0]:
                    best = (float(F[k]), np.array(X[k]))
        pose = dict(zip(KEYS, (LO + best[1] * (HI - LO)).tolist()))
        out[v["lab"]] = dict(pose=pose, score=round(best[0], 3), score_old_pose=round(f0, 3))
        print(f"  {version} {v['lab']}: old mouth's position {f0:.2f} -> fitted {best[0]:.2f} dB", flush=True)
    return out


def _rc(u):
    return 0.5 - 0.5 * np.cos(np.pi * np.clip(u, 0, 1))


def timeline(poses, scr):
    """For each frame time: (pose dict, scrunch). poses / scr: per label index."""
    nas = [lab in ("n", "m") for lab, _, _, _ in LABELS]
    edges = []          # (t_start, t_end) of each boundary's movement, between label i and i + 1
    for i in range(len(LABELS) - 1):
        b = LABELS[i][2]
        if nas[i + 1] and not nas[i]:
            edges.append((b - CLOSE_T, b))
        elif nas[i] and not nas[i + 1]:
            edges.append((b, b + REL_T))
        else:
            edges.append((b - GLIDE_T / 2, b + GLIDE_T / 2))
    keys = list(poses[0])

    def at(t):
        i = 0
        while i < len(edges) and t >= edges[i][1]:
            i += 1
        if i < len(edges) and t > edges[i][0]:
            w = _rc((t - edges[i][0]) / (edges[i][1] - edges[i][0]))
            p = {k: (1 - w) * poses[i][k] + w * poses[i + 1][k] for k in keys}
            return p, float(10 ** ((1 - w) * np.log10(scr[i]) + w * np.log10(scr[i + 1])))
        return dict(poses[i]), float(scr[i])
    return at


def his_pitch():
    X, sr = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
    P = pm.Sound(X, sr).to_pitch_ac(time_step=0.0025, pitch_floor=150, pitch_ceiling=700)
    tt = P.xs(); f = P.selected_array["frequency"]; ok = f > 0
    return lambda t: float(np.interp(t, tt[ok], f[ok]))


def opening(dur, f0_at, soft_w):
    """His cycles in order, each re-timed to his pitch where it starts; ramps on/off; the softer closing blended in
    where soft_w (m, last n) says. Returns the opening (cm2 per sample at the engine's rate)."""
    ops = D.OPS; native = B.SR / np.mean([len(o) for o in ops]); out = []; j = 0
    while len(out) < dur * B.SR:
        t = len(out) / B.SR; o = ops[j % len(ops)]; n = max(8, int(round(len(o) * native / f0_at(t))))
        out.extend(np.interp(np.linspace(0, 1, n, endpoint=False), np.linspace(0, 1, len(o), endpoint=False), o)); j += 1
    d = np.array(out[: int(dur * B.SR)]); tt = np.arange(len(d)) / B.SR
    for ms, w in soft_w:
        ww = w(tt); d = (1 - ww) * d + ww * D.soften(d, ms)
    ramp = np.minimum(_rc((tt - VON) / 0.02), 1 - _rc((tt - (VOFF - 0.03)) / 0.03))
    return (d + P4.FIXED["chink_mm2"] / 100.0) * ramp


def render(version, vowels, rest=False):
    """rest: his nostrils never scrunch (the same body, for comparison)."""
    sh, two, sizes, mp, fixed = body(version); P4.FIXED.update(fixed); B.LAMBDA = P4.FIXED["lam"]
    poses, scr = [], []
    for lab, a, b, tag in LABELS:
        if tag in mp:
            p = dict(mp[tag]); s = 10 ** p.pop("lg_scrunch", 0.0)
            p = {k: float(p.get(k, 0.0)) for k in KEYS}
            p.update(folds=0.0, sides=1.0)
            if lab == "m":
                p.update(tip=0.0, lips=0.0, folds=1.0)
        else:
            p = dict(vowels[tag]["pose"], folds=0.0, sides=1.0); s = 1.0
        poses.append(p); scr.append(1.0 if rest else s)
    at = timeline(poses, scr)
    dur = 1.05; nfr = int(dur * B.SR) // V.STEP + 1; n = (nfr - 1) * V.STEP
    fr_t = np.arange(nfr) * V.STEP / B.SR
    frames, noses = [], []
    for t in fr_t:
        p, s = at(t)
        frames.append(B.frame(B.P3(**p), D.PARTS))
        fn = B.full_nose(**P4.full_of(sh, s, two, sizes)); noses.append((fn["nose_area"], fn["nose2"][2]))
    B.setup(D.PARTS, P4.full_of(sh, 1.0, two, sizes))
    w = B.walls(frames[0]["areas"], D.PARTS); V.set_walls(*w[0], nose=w[1])
    f0_at = his_pitch()
    span = lambda a, b: (lambda tt: np.clip(np.minimum((tt - a) / 0.02, (b - tt) / 0.02) + 0.5, 0, 1))
    soft = [(D.SOFT_MS["m@0.52"], span(0.52, 0.61)), (D.SOFT_MS["n@0.73"], span(0.73, 0.79))]
    drive = opening(dur, f0_at, soft)[:n]
    y, U = V.synth_area(frames, np.r_[drive, np.zeros(n)][:n], B.LUNG, B.THICK, follow=True, noses=noses)
    z = BV.head_baffle_filter(resample_poly(y, 160, 147), SR48, HEAD_CM)
    return z, dict(scrunch=[round(q, 4) for q in scr], flow_peak=round(float(U.max()), 2))


if __name__ == "__main__":
    t0 = time.time(); VJ = ROOT / "out/rebuild/phrase4_vowels.json"
    if VJ.exists() and os.environ.get("REFIT") != "1":   # the vowels already fitted (REFIT=1 fits again)
        VW = json.load(open(VJ))
    else:
        VW = {}
        for ver in ("A", "B"):
            print(f"fitting his vowels in version {ver}'s mouth:", flush=True)
            VW[ver] = fit_vowels(ver)
        json.dump(VW, open(VJ, "w"), indent=1)
    X, _ = sf.read(ROOT / "reference/source/prince_reference.wav")
    for ver in ("A", "B", "A0"):   # A0: version A with his nostrils never scrunched
        z, info = render(ver[0], VW[ver[0]], rest=(ver == "A0"))
        y = np.r_[z, np.zeros(len(X))][: len(X)]
        np.save(ROOT / f"out/rebuild/phrase4_{ver}.npy", y)
        sf.write(ROOT / f"out/rebuild/phrase4_{ver}.wav", y / np.abs(y).max() * 0.5, SR48)
        print(f"rendered {ver}: {info}; peak {np.abs(y).max():.4f}", flush=True)
    print(f"done in {time.time() - t0:.0f} s", flush=True)
