"""One mouth Step 5: the calculator (prince_voice/onemouth/calc.py, "engine" mode: VocalTractLab's own network)
checked against the engine's time-domain answer.

The engine is the 176.4 kHz build Step 2 chose (engine/build/libVocalTractLabApi_bun_sr176400_s40.so). Each tube is
driven by a short puff of air at the closed folds (the engine's flow drive; noise and turbulence off, so the tube is
a linear system) and the radiated sound over the puff is its response H(f), read at whole hertz (0.5 s of sound,
zero-padded to 1 s). The calculator computes the same H(f) directly.

5.0 The ladder (his ũ): the stopped model's whole anatomy, then parts taken away one at a time in BOTH (the walls'
    sound, the side spaces, the nose, the [bun] losses), to find where a difference between them comes from.

    python scripts/onemouth/step5_engine.py ladder  -> analysis/onemouth/step5_ladder.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/onemouth"
os.environ.setdefault("VTL_LIB", str(ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step4_calc as SC  # noqa: E402
from prince_voice.onemouth import calc as K  # noqa: E402
import step2_engine_grain as S2  # noqa: E402

F = np.arange(50.0, 8001.0, 5.0)
BAFFLE = dict(kind="baffle")       # the engine's radiation load (a piston in a wall: R parallel L)


def _j(o):
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    raise TypeError(type(o))


def engine_H(V, fr, f=F, dur=0.5):
    """The engine's response at whole hertz f: sound out over the puff in (both as the engine's output sees them:
    the radiated flow's backward difference, its output filter and its 1e-7 scale, which is divided back out)."""
    SR, STEP = V.SR, V.STEP
    nfr = int(dur * SR) // STEP + 1; n = (nfr - 1) * STEP
    t = np.arange(n) / SR
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / 4e-5) ** 2)
    y = V.synth_flow([fr] * nfr, flow)
    k = max(1, int(np.ceil(n / SR)))                 # whole seconds of record, so no ringing is cut by the FFT
    nfft = k * int(SR)                               # 1/k Hz bins; every k-th is a whole hertz
    Y = np.fft.rfft(y, nfft); X = np.fft.rfft(flow, nfft)
    idx = k * np.round(np.asarray(f)).astype(int)
    return (Y[idx] / X[idx]) / 1e-7, bool(np.all(np.isfinite(y)))


def bars(Ha, Hb, f=F, eb=None):
    """|Ha| against |Hb| in Step 1's error bars, over the band."""
    if eb is None:
        eb = np.interp(f, *S2.errbar_curve())
    d = 20 * np.log10(np.abs(Ha) / np.abs(Hb)) / eb
    return d


def _setup(full, B, D, fr, wallrad=True, sides=True, lossy=True):
    """The engine set as the stopped model for one sound (its whole nose at the sound's own scrunch: Step 2 set the
    nose's areas at the sound's scrunch but its lining and sinuses at scrunch 1), then parts taken away. Returns the
    engine and the nose it was given (the calculator gets the same)."""
    V = B.V
    fn = B.setup(D.PARTS, full)
    V.set_options(noise=False, turbulence=False, walls=True, skin=False)   # skin: VocalTractLab's larynx-skin filter
    # (used only with the walls' sound off; not part of the ledger or the calculator)
    w = B.walls(fr["areas"], D.PARTS)
    V.set_walls(*[np.asarray(a) for a in w[0]], nose=w[1])
    if not wallrad:
        V.set_wall_radiation(False)
    if not sides:
        V.set_sinuses([]); V.set_pockets([], [], [], [])
    if not lossy:
        V.set_losses(False)
    return V, fn


def calc_H(fr, fn, f=F, stiffen=True, discrete=True, SR=176400.0, theta=0.505, grain=None, **kw):
    """The calculator in engine mode, as the engine hears it: optionally with the engine's narrow-wall stiffening and
    its time stepping (theta method at SR), and its output's backward difference in place of the derivative."""
    T = SC.from_engine(fr, fn, f, grain=grain, mode="engine", head=BAFFLE, sub=None, sqrt_s="engine", stiffen=stiffen,
                       discrete=(SR, theta) if discrete else None, **kw).build()
    H = T.voiced()["H_tube"]
    if discrete:
        w = 2 * np.pi * np.asarray(f, float)
        H = H * ((1 - np.exp(-1j * w / SR)) / (1.0 / SR)) / (1j * T.w)   # backward difference, not s
    return H


def _row(Hc, He, eb, ok=True):
    d = bars(Hc, He, F, eb); dB = 20 * np.log10(np.abs(Hc) / np.abs(He))
    low = (F >= 100) & (F <= 700)
    return dict(finite=ok, worst_bars=round(float(np.max(np.abs(d))), 3), rms_bars=round(float(np.sqrt(np.mean(d ** 2))), 3),
                at_Hz=float(F[np.argmax(np.abs(d))]), worst_dB=round(float(np.max(np.abs(dB))), 3),
                low_band_dB_range=[round(float(dB[low].min()), 3), round(float(dB[low].max()), 3)])


def ladder():
    sm = SC.stopped_model(); B, D = sm["B"], sm["D"]
    lab, fr, _ = [s for s in sm["sounds"] if s[0] == "6_ũ"][0]
    eb = np.interp(F, *S2.errbar_curve())
    rungs = [("whole", {}),
             ("no_wall_sound", dict(wallrad=False)),
             ("no_side_spaces", dict(wallrad=False, sides=False)),
             ("no_nose", dict(wallrad=False, sides=False, nose=False)),
             ("no_bun_losses", dict(wallrad=False, sides=False, nose=False, lossy=False))]
    calcs = [("as_built", dict(stiffen=False, discrete=False)),
             ("narrow_walls_stiffened", dict(stiffen=True, discrete=False)),
             ("engine_time_steps", dict(stiffen=False, discrete=True)),
             ("both", dict(stiffen=True, discrete=True))]
    out = {}
    for name, o in rungs:
        t0 = time.time()
        frr = dict(fr, velum=0.0) if o.get("nose", True) is False else fr
        V, fn = _setup(sm["full"][lab], B, D, frr, o.get("wallrad", True), o.get("sides", True), o.get("lossy", True))
        He, ok = engine_H(V, frr)
        out[name] = {}
        for cn, co in calcs:
            Hc = calc_H(frr, fn, F, sides=o.get("sides", True), wall_radiation=o.get("wallrad", True),
                        lossy=o.get("lossy", True), **co)
            out[name][cn] = _row(Hc, He, eb, ok)
        out[name]["seconds"] = round(time.time() - t0, 1)
        print(name, json.dumps(out[name]), flush=True)
    (OUT / "step5_ladder.json").write_text(json.dumps(out, indent=1, default=_j))
    return out


# ---------------------------------------------------------------------------------------------------------------
# 5.1 random tubes
# ---------------------------------------------------------------------------------------------------------------
F1 = np.arange(50.0, 8001.0, 1.0)
HUMAN = (2.4, 5000.0, 1e5)


def random_tube(seed):
    """A random tube with the stopped model's nose and sinuses: length 3-18 cm; a smooth random width (log-uniform
    0.15-3 cm2, 4 sine terms), sometimes a narrowing down to 1/20; the walls the bun's, a human's or rigid; the velum
    shut or open; the [bun] losses and the walls' sound on or off; 0-2 random side pockets in the mouth."""
    rng = np.random.default_rng(seed)
    Lt = float(rng.uniform(3.0, 18.0)); x = (np.arange(40) + 0.5) / 40
    lg = np.log(np.exp(rng.uniform(np.log(0.15), np.log(3.0)))) * np.ones(40)
    for k in range(1, 5):
        lg += rng.normal(0, 0.5 / k) * np.sin(k * np.pi * x + rng.uniform(0, 2 * np.pi))
    if rng.uniform() < 0.3:
        lg -= rng.uniform(0, np.log(20.0)) * np.exp(-((x - rng.uniform(0.2, 0.95)) / rng.uniform(0.03, 0.12)) ** 2)
    areas = np.clip(np.exp(lg), 0.02, 8.0)
    fr = dict(lengths=np.full(40, Lt / 40), areas=areas, artic=np.full(40, 4, np.int32), incisor=Lt - 0.5,
              velum=0.0 if rng.uniform() < 0.5 else float(rng.uniform(0.02, 0.4)), ts3=0.0)
    walls = ["bun", "human", "rigid"][int(rng.integers(3))]
    lossy = bool(rng.uniform() < 0.75)
    wallrad = bool(walls != "rigid" and rng.uniform() < 0.5)
    pk = []
    codes = rng.choice(np.arange(17, 39), size=2, replace=False)   # one side space per section (the engine's wiring)
    for slot, code in zip((0, 5), codes):
        if rng.uniform() < (0.5 if slot == 0 else 0.3):
            pk.append((slot, (int(code), float(rng.uniform(0.01, 0.2)), float(rng.uniform(0.1, 0.5)),
                              float(rng.uniform(0.1, 2.0)))))
    return dict(seed=seed, length=round(Lt, 2), fr=fr, walls=walls, lossy=lossy, wallrad=wallrad, pockets=pk)


def features(H, f=F1):
    """Resonances (peaks) and holes (dips) of |H| with their -3 dB bandwidths."""
    d = 20 * np.log10(np.abs(H))
    return S2.peaks(d, f), [dict(x, level=-x["level"]) for x in S2.peaks(-d, f)]


def match(A, B):
    """Each feature of A (the engine's) against the nearest of B (the calculator's)."""
    rows = []
    for a in A:
        if not B:
            rows.append(None); continue
        b = min(B, key=lambda q: abs(q["f"] - a["f"]))
        if abs(b["f"] - a["f"]) > 0.1 * a["f"]:
            rows.append(None); continue
        rows.append(dict(f=a["f"], df_pct=100 * (b["f"] - a["f"]) / a["f"], dlevel_dB=b["level"] - a["level"],
                         dbw_pct=100 * (b["bw"] - a["bw"]) / a["bw"] if a["bw"] >= 20 else None))
    return rows


def _job(seed, dur=0.8):
    sm = SC.stopped_model(); B, D = sm["B"], sm["D"]
    lab = "6_ũ"
    t = random_tube(seed); fr = t["fr"]
    V, fn = _setup(sm["full"][lab], B, D, fr, t["wallrad"], True, t["lossy"])
    import copy
    fn = copy.deepcopy(fn)
    pockets = list(fn["pockets"]) + [(-1, 1e-4, 0.01, 1e-4)] * (8 - len(fn["pockets"]))
    pockets[0] = (-1, 1e-4, 0.01, 1e-4)
    for slot, p in t["pockets"]:
        pockets[slot] = p
    fn["pockets"] = pockets
    c, a, l, v = zip(*pockets); V.set_pockets(list(c), list(a), list(l), list(v))
    wspec = None
    if t["walls"] == "rigid":
        V.set_options(walls=False); wspec = "rigid"
    elif t["walls"] == "human":
        V.set_walls(*[np.full(40, x) for x in HUMAN], nose=HUMAN); wspec = HUMAN
    else:
        w = B.walls(fr["areas"], D.PARTS); wspec = tuple(float(np.asarray(q)[0]) for q in w[0])
    He, ok = engine_H(V, fr, F1, dur=dur)
    kw = dict(sides=True, wall_radiation=t["wallrad"], lossy=t["lossy"], walls=wspec)
    Hc = calc_H(fr, fn, F1, stiffen=True, discrete=True, **kw)
    Hx = SC.from_engine(fr, fn, F1, grain=None, mode="exact", head=BAFFLE, sub=None, sqrt_s="exact",
                        **kw).build().voiced()["H_tube"]
    eb = np.interp(F1, *S2.errbar_curve())
    out = dict({k: t[k] for k in ("seed", "length", "walls", "lossy", "wallrad")}, velum=fr["velum"],
               pockets=len(t["pockets"]), min_area=round(float(fr["areas"].min()), 3), finite=ok)
    for name, H in (("calc_engine_form", Hc), ("exact_physics", Hx)):
        d = bars(H, He, F1, eb); dB = 20 * np.log10(np.abs(H) / np.abs(He))
        pe, ze = features(He); pc, zc = features(H)
        mp, mz = match(pe, pc), match(ze, zc)
        allm = [m for m in mp + mz if m is not None]
        out[name] = dict(
            worst_bars=float(np.max(np.abs(d))), rms_bars=float(np.sqrt(np.mean(d ** 2))),
            worst_dB=float(np.max(np.abs(dB))),
            features=len(mp) + len(mz), unmatched=sum(m is None for m in mp + mz),
            worst_df_pct=max([abs(m["df_pct"]) for m in allm], default=0.0),
            worst_dlevel_dB=max([abs(m["dlevel_dB"]) for m in allm], default=0.0),
            worst_dbw_pct=max([abs(m["dbw_pct"]) for m in allm if m["dbw_pct"] is not None], default=0.0),
            resonances=[(round(m["f"]), round(m["df_pct"], 3), round(m["dlevel_dB"], 2),
                         None if m["dbw_pct"] is None else round(m["dbw_pct"], 1)) for m in mp if m is not None])
        o = out[name]
        o["passes"] = bool(o["unmatched"] == 0 and o["worst_df_pct"] < 2 and o["worst_dlevel_dB"] < 1
                           and o["worst_dbw_pct"] < 10)
    return out


def random_tubes(n=300, workers=4):
    import multiprocessing as mp
    t0 = time.time(); rows = []
    with mp.get_context("spawn").Pool(workers) as pool:
        for i, r in enumerate(pool.imap_unordered(_job, range(n))):
            rows.append(r)
            if (i + 1) % 25 == 0:
                ok = sum(x["calc_engine_form"]["passes"] for x in rows)
                print(f"{i + 1}/{n} {time.time() - t0:.0f}s engine-form passes {ok}", flush=True)
    rows.sort(key=lambda r: r["seed"])
    summ = {}
    for name in ("calc_engine_form", "exact_physics"):
        R = [r[name] for r in rows]
        summ[name] = dict(passes=sum(x["passes"] for x in R), of=len(R),
                          worst_bars_median=float(np.median([x["worst_bars"] for x in R])),
                          worst_bars_max=float(np.max([x["worst_bars"] for x in R])),
                          rms_bars_median=float(np.median([x["rms_bars"] for x in R])),
                          worst_df_pct_max=float(np.max([x["worst_df_pct"] for x in R])),
                          worst_dlevel_dB_max=float(np.max([x["worst_dlevel_dB"] for x in R])),
                          worst_dbw_pct_max=float(np.max([x["worst_dbw_pct"] for x in R])),
                          unmatched_total=int(sum(x["unmatched"] for x in R)))
    out = dict(summary=summ, tubes=rows, seconds=round(time.time() - t0))
    print(json.dumps(summ, indent=1))
    (OUT / "step5_random.json").write_text(json.dumps(out, indent=1, default=_j))
    return out


# ---------------------------------------------------------------------------------------------------------------
# 5.2 the engine against the physics, on his 10 sounds: each of its departures alone
# ---------------------------------------------------------------------------------------------------------------
def budget():
    """For each of the stopped model's 10 sounds (whole anatomy, the engine's head, no airway tree), the calculator
    walks from the physics (a smooth tube, 160 exact slices) to the engine's form one departure at a time; each step
    in error bars:
      steps:       the engine's 40 stepped sections (exact lines) against the smooth tube
      network:     the engine's lumped network (half-sections, its sqrt(s) terms) on those 40 steps
      stiff_tube:  its wall stiffening of tube and nose sections narrower than 1 cm2
      stiff_sides: the same rule on the side spaces (by their necks' area)
      time_steps:  its time stepping (theta = 0.505 at 176.4 kHz)
    and the total (the engine's form against the physics)."""
    sm = SC.stopped_model()
    eb = np.interp(F, *S2.errbar_curve())
    common = dict(head=BAFFLE, sub=None)
    out = {}
    for lab, fr, fn in sm["sounds"]:
        H = {}
        H["physics"] = SC.from_engine(fr, fn, F, grain=4, mode="exact", sqrt_s="exact", **common).build().voiced()["H_tube"]
        H["steps"] = SC.from_engine(fr, fn, F, grain=None, mode="exact", sqrt_s="exact", **common).build().voiced()["H_tube"]
        H["network"] = calc_H(fr, fn, F, stiffen=False, discrete=False)
        H["stiff_tube"] = calc_H(fr, fn, F, stiffen="tube", discrete=False)
        H["stiff_sides"] = calc_H(fr, fn, F, stiffen=True, discrete=False)
        H["time_steps"] = calc_H(fr, fn, F, stiffen=True, discrete=True)
        keys = list(H)
        row = {}
        for a, b in zip(keys[:-1], keys[1:]):
            d = bars(H[b], H[a], F, eb)
            row[b] = dict(worst=round(float(np.max(np.abs(d))), 2), share_over_1=round(float(np.mean(np.abs(d) > 1)), 3),
                          at_Hz=float(F[np.argmax(np.abs(d))]))
        d = bars(H["time_steps"], H["physics"], F, eb)
        row["total"] = dict(worst=round(float(np.max(np.abs(d))), 2), share_over_1=round(float(np.mean(np.abs(d) > 1)), 3),
                            at_Hz=float(F[np.argmax(np.abs(d))]))
        out[lab] = row
        print(lab, json.dumps(row), flush=True)
    (OUT / "step5_budget.json").write_text(json.dumps(out, indent=1, default=_j))
    return out


# ---------------------------------------------------------------------------------------------------------------
# 5.2 the engine fixed: 160 sections (engine/build_variant.sh 176400 64 96) and the side walls' own stiffness
# ---------------------------------------------------------------------------------------------------------------
def fine_frame(fr, g=4):
    """The 40-section frame cut into 40 g (each section in g), its width joined smoothly (as the calculator's
    per_section slicing): the nose still at the throat's end, every pocket at the end of slice g c + g - 1."""
    from scipy.interpolate import PchipInterpolator
    L40 = np.asarray(fr["lengths"], float); A40 = np.maximum(np.asarray(fr["areas"], float), 1e-4)
    ends = np.cumsum(L40); mids = ends - 0.5 * L40
    L = np.repeat(L40 / g, g); xc = np.cumsum(L) - 0.5 * L
    A = np.maximum(PchipInterpolator(mids, A40)(np.clip(xc, mids[0], mids[-1])), 1e-4)
    return dict(fr, lengths=L, areas=A, artic=np.repeat(np.asarray(fr["artic"]), g).astype(np.int32))


def _code(x, g, base):
    """A 40-section engine's side code in a build with g times the tube sections: a tube section c -> the end of slice
    g c + g - 1 (the same place); a side code 100 j + k -> base j + k (TdsModel::SIDE_CODE_BASE)."""
    x = int(x)
    if x < 0:
        return x
    return g * x + g - 1 if x < 100 else base * (x // 100) + x % 100


def _patch_codes(V, g):
    base = 100 if V.NT < 100 else 1000
    if getattr(V, "_codes_patched", False):
        return
    _sp, _sc = V.set_pockets, V.set_sinus_coupling
    V.set_pockets = lambda c, a, l, v: _sp([_code(x, g, base) for x in c], a, l, v)
    V.set_sinus_coupling = lambda c: _sc([_code(x, g, base) for x in c])
    V._codes_patched = True


def fixed_engine():
    """Run with VTL_LIB = the 160-section build. His 10 sounds (whole anatomy, the engine's head, no airway tree):
      the engine at 160 sections, side walls with and without their own stiffness,
      against the calculator in the same engine form (the network check at 160),
      and against the physics (the smooth tube, exact lines, no stiffening, continuous time)."""
    sm = SC.stopped_model(); B, D = sm["B"], sm["D"]
    V = B.V; g = V.NT // 40
    assert g > 1, "run with VTL_LIB set to a finer build"
    _patch_codes(V, g)
    eb = np.interp(F, *S2.errbar_curve())
    out = {}
    for lab, fr, _ in sm["sounds"]:
        f160 = fine_frame(fr, g); row = {}
        Hp = None
        for own in (False, True):
            V, fn = _setup(sm["full"][lab], B, D, f160)
            V.set_side_walls_own_stiffness(own)
            He, ok = engine_H(V, f160)
            V.set_side_walls_own_stiffness(False)
            Hf = calc_H(fr, fn, F, stiffen="tube" if own else True, discrete=True, grain=g, nose_grain=None,
                        slicing="per_section")
            if Hp is None:
                Hp = SC.from_engine(fr, fn, F, grain=g, mode="exact", head=BAFFLE, sub=None, sqrt_s="exact",
                                    slicing="per_section").build().voiced()["H_tube"]
            key = "own_side_walls" if own else "as_vocaltractlab"
            for name, Hc in (("vs_calc_engine_form", Hf), ("vs_physics", Hp)):
                d = bars(He, Hc, F, eb)
                row[f"{key}_{name}"] = dict(worst=round(float(np.max(np.abs(d))), 2),
                                            rms=round(float(np.sqrt(np.mean(d ** 2))), 3),
                                            share_over_1=round(float(np.mean(np.abs(d) > 1)), 3),
                                            at_Hz=float(F[np.argmax(np.abs(d))]), finite=ok)
        out[lab] = row
        print(lab, json.dumps(row), flush=True)
    (OUT / "step5_fixed_engine.json").write_text(json.dumps(out, indent=1, default=_j))
    return out


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "ladder":
        ladder()
    elif a == "random":
        random_tubes(int(sys.argv[2]) if len(sys.argv) > 2 else 300)
    elif a == "fixed":
        fixed_engine()
    elif a == "budget":
        budget()
    elif a == "one":
        print(json.dumps(_job(int(sys.argv[2]), *[float(x) for x in sys.argv[3:4]]), indent=1, default=_j))
