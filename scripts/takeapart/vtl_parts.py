"""Method step 1 (ROADMAP "THE METHOD NOW"): take stock VocalTractLab apart by measurement.

Part A  (controls): each of the 19 controls swept min -> max from JD3's neutral shape: where along the tube it
        changes the area, and what it does to the first resonances (VTL's own transfer function).
Part B  (N and M shapes): VTL's own closures (tt-alveolar-closure = its N/D/T, ll-labial-closure = its M/B/P,
        tt-alveolar-lateral = its L): where the seal is, how long, which articulator, the side elevation, the
        mouth cavity left behind the seal.
Part C  (knock-outs): a held N and a held M, stock VTL (JD3 man, its own geometric glottis "modal", 120 Hz),
        each physical part switched off or swapped in turn; what the murmur loses.
Part D  (side anatomy): the nose as a plain tube, its nostril narrowing, and the knock-outs at Prince's size (x0.6).
Part E  (seal place and length): held N with the tip forward/back/pressed, blade raised, body up/down, sides lowered.
Part F  (folds): VTL's geometric, two-mass and triangular glottis; held a / N / sealed D; man and x0.6 tube.
Choose parts with PARTS=ABCDEF (default ABC). Writes out/takeapart/vtl_parts[_X].json and prints the tables. Run from the repo root (venv on)."""
import json, os, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT / "scripts/build"))
import vocaltractlab_cython as v
JD3 = Path(v.DEFAULT_SPEAKER_PATH) if hasattr(v, "DEFAULT_SPEAKER_PATH") else None
os.environ["VTL_SPEAKER"] = str(JD3)
import vtl_tube as V
OUT = ROOT / "out/takeapart"; OUT.mkdir(parents=True, exist_ok=True)
INFO = v.get_param_info("tract"); NAMES = [p["name"] for p in INFO]
LO = np.array([p["min"] for p in INFO]); HI = np.array([p["max"] for p in INFO]); NEU = np.array([p["standard"] for p in INFO])


def tube(s):
    ts = v.tract_state_to_tube_state(v.tract_state_to_limited_tract_state(np.asarray(s, float)))
    return {k: (np.array(x) if isinstance(x, (list, np.ndarray)) else x) for k, x in ts.items()}


def formants(s, n=4):
    tf = v.tract_state_to_transfer_function(np.asarray(s, float), n_spectrum_samples=4096)
    mag = np.array(tf["magnitude_spectrum"]); f = np.arange(len(mag)) * 44100 / 4096
    m = (f > 100) & (f < 5500); i = np.where(m)[0]
    pk = [i[k] for k in range(1, len(i) - 1) if mag[i[k]] > mag[i[k - 1]] and mag[i[k]] > mag[i[k + 1]]]
    return [round(float(f[k])) for k in pk[:n]]


def part_a():
    base = tube(NEU); fb = formants(NEU); pos = np.cumsum(base["tube_length"]) - base["tube_length"] / 2
    rows = []
    for i, nm in enumerate(NAMES):
        r = {"name": nm, "desc": INFO[i]["description"], "range": [LO[i], HI[i]], "neutral": float(NEU[i])}
        for tag, val in (("min", LO[i]), ("max", HI[i])):
            s = NEU.copy(); s[i] = val; t = tube(s)
            if len(t["tube_area"]) != len(base["tube_area"]):
                continue
            d = np.log(np.maximum(t["tube_area"], 1e-4) / np.maximum(base["tube_area"], 1e-4))
            top = np.argsort(-np.abs(d))[:3]
            r[tag] = {"sections": [int(k) for k in top], "pos_cm": [round(float(pos[k]), 1) for k in top],
                      "dlog": [round(float(d[k]), 2) for k in top], "len_cm": round(float(t["tube_length"].sum()), 2),
                      "minA": round(float(t["tube_area"][16:].min()), 3), "minA_at": int(16 + np.argmin(t["tube_area"][16:])),
                      "F": formants(s), "velum": round(float(t["velum_opening"]), 2)}
        rows.append(r)
    return {"neutral_F": fb, "neutral_len_cm": round(float(base["tube_length"].sum()), 2), "rows": rows}


def shape(name):
    return np.array(v.get_shape(name, "tract"), float)


def part_b():
    res = {}
    for nm in ["tt-alveolar-closure(a)", "tt-alveolar-closure(i)", "tt-alveolar-closure(u)", "ll-labial-closure(a)",
               "ll-labial-closure(i)", "ll-labial-closure(u)", "tt-alveolar-lateral(a)", "a", "i", "u"]:
        s = shape(nm); t = tube(s); A = t["tube_area"]; L = t["tube_length"]; art = t["tube_articulator"]
        pos = np.cumsum(L) - L / 2; tot = float(L.sum())
        k = int(np.argmin(A[16:]) + 16); seal = np.where(A[16:] <= 0.0011)[0] + 16
        behind = float((A[16:k] * L[16:k]).sum())          # oral cavity from the velum to the seal, cm3
        front = float((A[k + 1:] * L[k + 1:]).sum())
        res[nm] = {"params": {n: round(float(x), 3) for n, x in zip(NAMES, s)}, "minA": round(float(A[k]), 4),
                   "min_at_cm_from_glottis": round(float(pos[k]), 2), "min_at_cm_from_lips": round(tot - float(pos[k]), 2),
                   "sealed_sections": [int(q) for q in seal], "seal_len_cm": round(float(L[seal].sum()), 2) if len(seal) else 0.0,
                   "articulator": int(art[k]), "ts3_elev": round(float(t["tongue_tip_side_elevation"]), 3),
                   "incisor_cm": round(float(t["incisor_position"]), 2), "tract_len": round(tot, 2),
                   "oral_cavity_behind_seal_cm3": round(behind, 2), "front_cavity_cm3": round(front, 2),
                   "areas": [round(float(a), 4) for a in A], "lengths": [round(float(x), 3) for x in L], "artic": [int(a) for a in art]}
    return res


# ---- Part C: knock-outs on a held N and M (stock VTL, its own folds)
F0 = 120.0; DUR = 0.5


def held(shape_params, velum_cm2, glot, mods=None, areas_fn=None, K=1.0, f0=None):
    t = tube(shape_params)
    fr = dict(lengths=t["tube_length"] * K, areas=t["tube_area"].copy() * K * K, artic=t["tube_articulator"].astype(np.int32),
              incisor=float(t["incisor_position"]), velum=velum_cm2, ts3=float(t["tongue_tip_side_elevation"]))
    if areas_fn:
        fr["areas"] = areas_fn(fr["areas"])
    n = int(DUR * 44100 / V.STEP) + 2
    g = np.tile(glot, (n, 1)); g[:, 0] = f0 or F0
    return V.synth([fr] * n, g)


def measure(y, sr=44100, F0=F0):
    y = y[int(0.2 * sr):]; w = np.hanning(len(y)); S = np.abs(np.fft.rfft(y * w)); f = np.fft.rfftfreq(len(y), 1 / sr)
    H = [20 * np.log10((S[(f > F0 * h - 15) & (f < F0 * h + 15)].max() if F0 * h + 15 < sr / 2 else 0.0) + 1e-12) for h in range(1, 34)]
    H = np.array(H); env = H - H[0]
    def band(a, b):
        p = (S ** 2)[(f >= a) & (f < b)].sum(); return 10 * np.log10(p + 1e-20)
    tot = band(50, 8000); lvl = 20 * np.log10(np.sqrt(np.mean(y ** 2)) + 1e-12)
    hf = F0 * np.arange(1, 34)
    pk = [int(hf[k]) for k in range(1, 32) if env[k] > env[k - 1] and env[k] > env[k + 1] and hf[k] < 4000]
    zr = [int(hf[k]) for k in range(1, 32) if env[k] < env[k - 1] and env[k] < env[k + 1] and 400 < hf[k] < 4000]
    return {"level_dB": round(lvl, 1), "H2": round(env[1], 1), "H3": round(env[2], 1), "H4": round(env[3], 1),
            "b0_5": round(band(50, 500) - tot, 1), "b5_1k": round(band(500, 1000) - tot, 1), "b1_2k": round(band(1000, 2000) - tot, 1),
            "b2_4k": round(band(2000, 4000) - tot, 1), "b4_8k": round(band(4000, 8000) - tot, 1), "peaks": pk[:6], "dips": zr[:6]}


STOCK_SINUSES = [(0.185, 0.3, 11.3), (0.185, 0.3, 6.8), (0.145, 0.45, 33.0), (0.11, 1.0, 6.2)]


def stock():
    V.OPTIONS.clear(); V.set_options(); V.set_sinuses(STOCK_SINUSES)
    if hasattr(V, "set_slit"):
        V.SLIT[0] = None; V.set_slit(0.6)


def part_c():
    glot = V.glottis_shape("modal"); res = {}
    sN = shape("tt-alveolar-closure(a)"); sM = shape("ll-labial-closure(a)"); sL = shape("tt-alveolar-lateral(a)"); sa = shape("a")
    VEL = 1.0   # cm2: VO 0.5 of JD3's 2.0 cm2 port
    def run(tag, s, vel=VEL, setup=None, areas_fn=None):
        stock()
        if setup:
            setup()
        y = held(s, vel, glot, areas_fn=areas_fn); stock()
        res[tag] = measure(y); print(tag.ljust(36), res[tag], flush=True)
    for snd, s in (("N", sN), ("M", sM)):
        t = tube(s); k = int(np.argmin(t["tube_area"][16:]) + 16)
        def nooral(a, k=k):
            a = a.copy(); a[17:k] = 1e-4; return a
        run(f"{snd}: stock", s)
        run(f"{snd}: velum shut (= D / B)", s, vel=0.0)
        run(f"{snd}: velum fully open (2 cm2)", s, vel=2.0)
        run(f"{snd}: walls rigid", s, setup=lambda: V.set_options(walls=False))
        run(f"{snd}: no skin radiation", s, setup=lambda: V.set_options(skin=False))
        run(f"{snd}: no piriform fossae", s, setup=lambda: V.set_options(fossa=False))
        run(f"{snd}: no kinetic losses", s, setup=lambda: V.set_options(turbulence=False))
        run(f"{snd}: no noise sources", s, setup=lambda: V.set_options(noise=False))
        run(f"{snd}: no paranasal sinuses", s, setup=lambda: V.set_sinuses([]))
        run(f"{snd}: no oral side branch", s, areas_fn=nooral)
        run(f"{snd}: friction slit 0.2 cm (not 0.6)", s, setup=lambda: V.set_slit(0.2))
    run("L (lateral, velum open)", sL)
    run("L (lateral, velum shut)", sL, vel=0.0)
    run("a (vowel, velum shut)", sa, vel=0.0)
    run("a (vowel, velum open)", sa)
    return res


NOSE_L = [0.6] * 19
NOSE_A = [1.63, 2.07, 2.72, 3.59, 4.24, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, 0.76, 1.41, 1.74, 1.30, 1.74, 0.76]


def part_d():
    """The nose's shape, and the same knock-outs in a mouth of Prince's size (everything x0.6, pitch x1/0.6)."""
    glot = V.glottis_shape("modal"); res = {}
    sN = shape("tt-alveolar-closure(a)"); sM = shape("ll-labial-closure(a)")
    def side(K=1.0, nose_a=NOSE_A, sinus=1.0):
        V.set_side_anatomy(23.0 * K, 2.5 * K * K, [x * K for x in NOSE_L], [x * K * K for x in nose_a], sinus * K, 2.5 * K, 1.5 * K ** 3)
    def run(tag, s, K=1.0, vel=1.0, setup=None, areas_fn=None, nose_a=NOSE_A):
        stock(); side(K, nose_a)
        if setup:
            setup()
        y = held(s, vel * K * K, glot, areas_fn=areas_fn, K=K, f0=F0 / K); stock()
        res[tag] = measure(y, F0=F0 / K); print(tag.ljust(40), res[tag], flush=True)
    flat = [float(np.mean(NOSE_A))] * 19
    open_end = NOSE_A[:-1] + [1.74]
    for snd, s in (("N", sN), ("M", sM)):
        t = tube(s); k = int(np.argmin(t["tube_area"][16:]) + 16)
        def nooral(a, k=k):
            a = a.copy(); a[17:k] = 1e-4; return a
        run(f"{snd}: stock (via side anatomy)", s)
        run(f"{snd}: nose a plain tube (same volume)", s, nose_a=flat)
        run(f"{snd}: nose without its narrow nostril", s, nose_a=open_end)
        run(f"{snd} x0.6: stock", s, K=0.6)
        run(f"{snd} x0.6: walls rigid", s, K=0.6, setup=lambda: V.set_options(walls=False))
        run(f"{snd} x0.6: no sinuses", s, K=0.6, setup=lambda: V.set_sinuses([]))
        run(f"{snd} x0.6: no oral side branch", s, K=0.6, areas_fn=nooral)
        run(f"{snd} x0.6: no skin radiation", s, K=0.6, setup=lambda: V.set_options(skin=False))
    return res


def part_e():
    """Where and how long the N's seal is: tip forward/back, pressed harder (longer contact), body lowered (a bigger
    mouth branch behind the seal). Held N, stock man."""
    glot = V.glottis_shape("modal"); res = {}; base = shape("tt-alveolar-closure(a)")
    I = {n: NAMES.index(n) for n in NAMES}
    def var(**d):
        s = base.copy()
        for k, x in d.items():
            s[I[k]] += x
        return s
    for tag, s in (("N stock", base), ("tip 0.5 cm forward", var(TTX=0.5)), ("tip 0.5 cm back", var(TTX=-0.5)),
                   ("tip 1.0 cm back", var(TTX=-1.0)), ("tip pressed 0.5 cm up", var(TTY=0.5)),
                   ("blade raised 1 cm (long seal)", var(TBY=1.0, TTY=0.3)), ("body lowered 1 cm", var(TCY=-1.0)),
                   ("body raised 0.5 cm", var(TCY=0.5)), ("tip sides lowered (TS3 -0.2)", var(TS3=-0.2)),
                   ("tip sides lowered (TS3 -0.5)", var(TS3=-0.5))):
        t = tube(s); A = t["tube_area"]; L = t["tube_length"]; pos = np.cumsum(L) - L / 2; k = int(np.argmin(A[16:]) + 16)
        seal = np.where(A[16:] <= 0.0011)[0] + 16
        stock(); y = held(s, 1.0, glot); m = measure(y)
        m.update(minA=round(float(A[k]), 4), seal_from_lips=round(float(L.sum() - pos[k]), 2), seal_len=round(float(L[seal].sum()), 2) if len(seal) else 0.0,
                 behind_cm3=round(float((A[16:k] * L[16:k]).sum()), 1))
        res[tag] = m; print(tag.ljust(32), {q: m[q] for q in ("minA", "seal_from_lips", "seal_len", "behind_cm3", "H2", "H3", "b5_1k", "b1_2k", "b2_4k", "dips")}, flush=True)
    return res


def f0_of(y, sr=44100, lo=60, hi=900):
    """Pitch the sound actually has (autocorrelation, 0.25-0.5 s), and how strong the periodicity is (0-1)."""
    y = y[int(0.25 * sr):int(0.5 * sr)]; y = y - y.mean()
    if np.sqrt(np.mean(y ** 2)) < 1e-6:
        return 0.0, 0.0
    r = np.correlate(y, y, "full")[len(y) - 1:]; r /= r[0] + 1e-12; a, b = int(sr / hi), int(sr / lo)
    k = a + int(np.argmax(r[a:b])); return round(sr / k, 1), round(float(r[k]), 2)


def part_f():
    """VTL's three vocal-fold models: the kinematic geometric glottis (JD3's default) and the two that really vibrate
    (two-mass, triangular). Each is selected in a copy of JD3; held 'a', held N (velum 1 cm2), held D (sealed, velum
    shut) at commanded 120/200/400 Hz; then the man's tube shrunk x0.6 (his size) at 200/400 Hz. Reports the pitch the
    sound actually has, its periodicity, level and the 2nd harmonic. Does each one vibrate, follow the command, and
    what does sealing the mouth do to it?"""
    import re, tempfile
    src = open(JD3).read(); res = {}; tmp = Path(tempfile.mkdtemp())
    for model in ("Geometric glottis", "Two-mass model", "Triangular glottis"):
        s = re.sub(r'(<glottis_model type="[^"]+") selected="1"', r'\1 selected="0"', src)
        s = s.replace(f'<glottis_model type="{model}" selected="0"', f'<glottis_model type="{model}" selected="1"')
        fn = tmp / (model.split()[0] + ".speaker"); open(fn, "w").write(s); V.use_speaker(fn); stock()
        glot = V.glottis_shape("modal"); a = shape("a"); n = shape("tt-alveolar-closure(a)")
        for K, f0s in ((1.0, (120, 200, 400)), (0.6, (200, 400))):
            for f0 in f0s:
                for tag, sh, vel in (("a", a, 0.0), ("N", n, 1.0), ("D sealed", n, 0.0)):
                    y = held(sh, vel, glot, K=K, f0=f0); fa, per = f0_of(y)
                    m = measure(y, F0=fa if fa else f0); key = f"{model} | x{K} | {f0} Hz | {tag}"
                    res[key] = dict(f0_actual=fa, periodicity=per, level_dB=m["level_dB"], H2=m["H2"])
                    print(key.ljust(48), res[key], flush=True)
    V.use_speaker(JD3); stock()
    return res


if __name__ == "__main__":
    out = {"speaker": str(JD3)}
    if "A" in os.environ.get("PARTS", "ABC"):
        out["A"] = part_a()
        print("neutral formants", out["A"]["neutral_F"], "length", out["A"]["neutral_len_cm"])
        for r in out["A"]["rows"]:
            print(r["name"].ljust(4), r["desc"][:26].ljust(26), "min:", r.get("min", {}).get("pos_cm"), r.get("min", {}).get("dlog"), r.get("min", {}).get("F"),
                  "| max:", r.get("max", {}).get("pos_cm"), r.get("max", {}).get("dlog"), r.get("max", {}).get("F"))
    if "B" in os.environ.get("PARTS", "ABC"):
        out["B"] = part_b()
        for k, r in out["B"].items():
            print(k.ljust(26), {q: r[q] for q in ("minA", "min_at_cm_from_lips", "seal_len_cm", "articulator", "ts3_elev", "oral_cavity_behind_seal_cm3", "front_cavity_cm3", "tract_len")})
    if "C" in os.environ.get("PARTS", "ABC"):
        out["C"] = part_c()
    if "F" in os.environ.get("PARTS", "ABC"):
        out["F"] = part_f()
    if "E" in os.environ.get("PARTS", "ABC"):
        out["E"] = part_e()
    if "D" in os.environ.get("PARTS", "ABC"):
        out["D"] = part_d()
    fn = OUT / ("vtl_parts.json" if os.environ.get("PARTS", "ABC") == "ABC" else f"vtl_parts_{os.environ['PARTS']}.json")
    json.dump(out, open(fn, "w"), indent=1, default=float)
