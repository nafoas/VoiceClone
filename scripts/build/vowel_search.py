"""ROADMAP Step 6 on the new base, vowels first (Da Boss, 2026-12-02: "Maybe we turn it on for the vowel part,
until we get something nice?"; his ear on vtl_mouth1: "a lot better... the humminess... could be a tiny bit
softer and more bnuy").

The mouth is checkpoint 8's with VocalTractLab's physics added (vtl_mouth.py); his buzz is his own and is never
touched. An autonomous search (CMA-ES) varies, within limits:
  - each vowel's mouth shape: the bun controls of "ã", "ɐ˞", "ũ", "i", "iː" (pose 9 + extras 3 each);
  - the physics the engine brought: his tissue per region (mass, damping, stiffness x checkpoint 8's walls),
    the tube losses, the nose lining, the nostril damping, his airflow.
Not varied: his buzz, his anatomy (sizes, cavities), the other sounds' shapes, the movements' timing.

Scored per vowel on its own (Da Boss: "score each individual sound, plus the thing as a whole"), each cell in
units of its band, the worst cell x3 + the mean:
  band balance 1-2.5 / 2.5-5 / 5-9 kHz vs his (3 dB), hum H1-H2 (3 dB), clean tone HNR (3 dB), the buzz cells
  (mid_buzz, upper 3 dB; purity per band 4 dB, one-sided where his clip is near its noise floor), colour
  movement (1.5 dB); plus the whole voiced phrase (all voiced sounds' band balance, rms, 4 dB) as a guard.

    python scripts/build/vowel_search.py [iterations] -> models/vowel_search{TAG}.json, out/vtlmouth/vowel_best{TAG}.npy
"""
import json
import os
import sys

ITERS = int(sys.argv[1]) if len(sys.argv) > 1 else 150
os.environ["VTL_MOUTH"] = "1"; os.environ["LAYER"] = "0"
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
from pathlib import Path  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
for p in (ROOT, ROOT / "scripts", ROOT / "scripts/build", ROOT / "scripts/listen", ROOT / "analysis/physics"):
    sys.path.insert(0, str(p))
sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

TAG = os.environ.get("TAG", "")
VOWELS = ["ã", "ɐ˞", "ũ", "i", "iː"]
REGIONS = ["larynx", "throat", "soft_palate", "mouth", "gums", "lips", "nose"]
# physics: name, lo, hi (log-scaled multipliers of checkpoint 8's; flow in cm3/s)
PHYS_VARS = [(f"{r}_{k}", 0.2, 10.0 if k == "stiff" else 5.0) for r in REGIONS for k in ("mass", "damp", "stiff")] + [   # stiffness to x10 (round 1: lips at x4.8 of x5)
    ("loss_q", 0.3, 3.0), ("nose_loss", 0.5, 2.0), ("nostril", 0.3, 3.0), ("flow_peak", 0.3, 40.0)]   # airflow from 0.3 (round 1: at its 1.0 limit)
BAND = dict(band=3.0, hum=3.0, hnr=3.0, mid_buzz=3.0, upper=3.0, purity=4.0, move=1.5, whole=4.0, diction=0.08)
# Diction (2026-12-02): the first vowel round reshaped "ɐ˞" and "ũ" a lot; pronunciation was not scored. Now each
# vowel is also scored on how a phoneme recogniser hears it vs his clip (scripts/listen/diction.py: JS distance;
# checkpoint 8: 0.01-0.14), and the other voiced sounds ("n", "m", "ɹ") are guarded: no worse than where this
# round starts (+0.03). DICTION=0 turns it off.
DICTION = os.environ.get("DICTION", "1") == "1"
_W = {}


def bands(w, sr):
    S = np.abs(np.fft.rfft(w * np.hanning(len(w)))) ** 2; f = np.fft.rfftfreq(len(w), 1 / sr)
    tot = S[(f > 80) & (f < 9000)].sum() + 1e-30
    return np.array([10 * np.log10(S[(f >= lo) & (f < hi)].sum() / tot + 1e-30) for lo, hi in ((1000, 2500), (2500, 5000), (5000, 9000))])


def movement(w, sr):
    F = int(0.015 * sr); lev = []
    for i in range(0, len(w) - F, F // 2):
        lev.append(bands(w[i:i + F], sr)[:2])
    return float(np.mean(np.std(lev, axis=0))) if len(lev) > 2 else 0.0


def setup():
    import vtl_mouth_compare as VC
    import voice_cells as C
    import voice_quality as Q
    from build_catalogue import PHRASES
    st = json.loads((ROOT / "models/perc_state.json").read_text())
    z0 = VC.load_state(st)
    X, sr = VC.X, VC.SR
    floor = C.recording_floor(X, sr)
    tg, allv = [], []
    for ph in PHRASES:
        for lab, s, e, _ in ph:
            if lab in VC.M.SOUNDS and e - s >= 0.05:
                a, b = s + 0.15 * (e - s), e - 0.15 * (e - s)
                allv.append((a, b, bands(X[int(a * sr): int(b * sr)], sr)))
                if lab in VOWELS:
                    w = X[int(a * sr): int(b * sr)]; q = Q.measure(w, sr)
                    tg.append(dict(lab=lab, s=s, e=e, a=a, b=b, f0=q["f0"], his_b=bands(w, sr), his_q=q,
                                   his_c=C.cells(w, sr, q["f0"]), one=C.floor_limited(X, sr, (a, b), floor),
                                   his_m=movement(X[int(s * sr): int(e * sr)], sr)))
    if DICTION:
        from diction import Diction
        _W["D"] = Diction(PHRASES)
        _W["dsegs"] = [(lab, s, e) for ph in PHRASES for lab, s, e, _ in ph if lab in VC.M.SOUNDS]
        gp = ROOT / f"out/vtlmouth/dguard{TAG}.json"
        if gp.exists() and os.environ.get("_GUARD_READY") == "1":
            _W["dguard"] = json.load(open(gp))
    idx = np.r_[tuple(np.r_[np.arange(VC.M.PO[v].start, VC.M.PO[v].stop), np.arange(VC.M.EX[v].start, VC.M.EX[v].stop)] for v in VOWELS)]
    _W.update(VC=VC, C=C, Q=Q, st=st, z0=np.array(z0, float), tg=tg, allv=allv, idx=idx, sr=sr)


def decode(u):
    VC = _W["VC"]; M = VC.M; idx = _W["idx"]; nz = len(idx)
    z = _W["z0"].copy()
    z[idx] = M.LO[idx] + np.clip(u[:nz], 0, 1) * (M.HI[idx] - M.LO[idx])
    ph = {}
    for (n, lo, hi), q in zip(PHYS_VARS, np.clip(u[nz:], 0, 1)):
        ph[n] = float(np.exp(np.log(lo) + q * (np.log(hi) - np.log(lo))))
    return z, ph


def encode_start():
    VC = _W["VC"]; M = VC.M; idx = _W["idx"]
    uz = np.clip((_W["z0"][idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1)
    up = []
    for n, lo, hi in PHYS_VARS:
        v = 5.0 if n == "flow_peak" else 1.0
        up.append((np.log(v) - np.log(lo)) / (np.log(hi) - np.log(lo)))
    return np.r_[uz, up]


def encode(z, ph):
    VC = _W["VC"]; M = VC.M; idx = _W["idx"]
    uz = np.clip((np.asarray(z, float)[idx] - M.LO[idx]) / (M.HI[idx] - M.LO[idx]), 0, 1)
    up = [(np.log(np.clip(ph[n], lo, hi)) - np.log(lo)) / (np.log(hi) - np.log(lo)) for n, lo, hi in PHYS_VARS]
    return np.r_[uz, up]


def apply_phys(ph):
    import vtl_mouth as VM
    VM.PHYS.update(flow_peak=ph["flow_peak"], loss_q=ph["loss_q"], nose_loss=ph["nose_loss"], nostril=ph["nostril"],
                   tissue={r: (ph[f"{r}_mass"], ph[f"{r}_damp"], ph[f"{r}_stiff"]) for r in REGIONS})


def evaluate(u, detail=False, keep=False):
    if not _W:
        setup()
    VC, C, Q, sr = _W["VC"], _W["C"], _W["Q"], _W["sr"]
    z, ph = decode(np.asarray(u, float)); apply_phys(ph)
    try:
        y = VC.render(z, _W["st"]["tp"], cons=False)
    except Exception as ex:   # an unstable engine try
        return (1e3, {"render": str(ex)[:80]}) if detail else 1e3
    if not np.isfinite(y).all() or np.abs(y).max() > 50:
        return (1e3, {"render": "unstable"}) if detail else 1e3
    cells = {}
    for t in _W["tg"]:
        nm = f"{t['lab']}@{t['s']:.2f}"; w = y[int(t["a"] * sr): int(t["b"] * sr)]
        if np.sqrt(np.mean(w ** 2)) < 1e-7:
            return (1e3, {nm: "silent"}) if detail else 1e3
        mb = bands(w, sr)
        for k, lab in enumerate(("1-2.5k", "2.5-5k", "5-9k")):
            cells[f"{nm} band {lab}"] = (mb[k], t["his_b"][k], BAND["band"], 0)
        q = Q.measure(w, sr)
        if np.isfinite(q["h1h2"]):
            cells[f"{nm} hum"] = (q["h1h2"], t["his_q"]["h1h2"], BAND["hum"], 0)
        if np.isfinite(q["hnr"]):
            cells[f"{nm} clean tone"] = (q["hnr"], t["his_q"]["hnr"], BAND["hnr"], 0)
        mc = C.cells(w, sr, t["f0"])
        for k in ("mid_buzz", "upper", "purity_1-2.5k", "purity_2.5-5k", "purity_5-9k"):
            if np.isfinite(mc[k]) and np.isfinite(t["his_c"][k]):
                cells[f"{nm} {k}"] = (mc[k], t["his_c"][k], BAND["purity" if k.startswith("purity") else k], 1 if t["one"].get(k) else 0)
        cells[f"{nm} movement"] = (movement(y[int(t["s"] * sr): int(t["e"] * sr)], sr), t["his_m"], BAND["move"], 0)
    if DICTION:
        dd = _W["D"].per_sound(y, _W["dsegs"]); guard = _W.get("dguard", {})
        for (lab, s, e_), (k, v) in zip(_W["dsegs"], dd.items()):
            if lab in VOWELS:
                cells[f"{k} diction"] = (v, 0.0, BAND["diction"], 0)
            elif k in guard:   # guard: no worse than at the start of this round (+0.03)
                cells[f"{k} diction guard"] = (max(v, guard[k]), guard[k], BAND["diction"], 0)
        _W["last_dd"] = dd
    e = [bands(y[int(a * sr): int(b * sr)], sr) - hb for a, b, hb in _W["allv"]]
    cells["whole voiced phrase"] = (float(np.sqrt(np.mean(np.square(e)))), 0.0, BAND["whole"], 0)
    ex = {}
    for k, (v, his, band, one) in cells.items():
        d = max(0.0, his - v) if one else abs(v - his)
        ex[k] = max(0.0, d - band) / band
    J = 3 * max(ex.values()) + float(np.mean(list(ex.values())))
    if keep:
        _W["last_y"] = y
    if detail:
        return J, {k: (round(float(cells[k][0]), 2), round(float(cells[k][1]), 2), round(ex[k], 2)) for k in cells}
    return J


if __name__ == "__main__":
    import cma
    from multiprocessing import Pool
    setup(); u0 = encode_start()
    if os.environ.get("START_FROM"):   # a saved result (models/vowel_search*.json)
        _s = json.load(open(os.environ["START_FROM"])); u0 = encode(_s["z"], _s["phys"])
    if DICTION:   # the guards: the other voiced sounds as they are at this round's start
        z_, ph_ = decode(u0); apply_phys(ph_); y_ = _W["VC"].render(z_, _W["st"]["tp"], cons=False)
        dd = _W["D"].per_sound(y_, _W["dsegs"])
        _W["dguard"] = {k: v + 0.03 for (lab, s, e), (k, v) in zip(_W["dsegs"], dd.items()) if lab not in VOWELS}
        json.dump(_W["dguard"], open(ROOT / f"out/vtlmouth/dguard{TAG}.json", "w"))
    J0, d0 = evaluate(u0, detail=True)
    print(f"start: J {J0:.3f}  variables {len(u0)}", flush=True)
    for k, v in sorted(d0.items(), key=lambda kv: -kv[1][2])[:12]:
        print(f"   {k:30} model {v[0]:7.2f}  his {v[1]:7.2f}  excess {v[2]}", flush=True)
    _W.clear(); os.environ["_GUARD_READY"] = "1"   # workers load this round's guards
    es = cma.CMAEvolutionStrategy(u0, float(os.environ.get("SIGMA", 0.08)),
                                  {"bounds": [0, 1], "popsize": 16, "maxiter": ITERS, "verbose": -9, "seed": 5})
    best = (J0, u0)
    with Pool(4) as pool:
        while not es.stop():
            U = es.ask(); Js = pool.map(evaluate, U); es.tell(U, Js)
            k = int(np.argmin(Js))
            if Js[k] < best[0]:
                best = (Js[k], np.array(U[k]))
            print(f"iter {es.countiter}: best J {best[0]:.3f}", flush=True)
            np.save(ROOT / f"out/vtlmouth/vowel_best_u{TAG}.npy", best[1])
    J, det = evaluate(best[1], detail=True, keep=True)
    z, ph = decode(best[1])
    np.save(ROOT / f"out/vtlmouth/vowel_best{TAG}.npy", _W["last_y"])
    json.dump(dict(J=J, J_start=J0, cells=det, cells_start=d0, z=z.tolist(), phys=ph, vowels=VOWELS,
                   start_from=os.environ.get("START_FROM", "checkpoint 8 + engine"), diction=DICTION),
              open(ROOT / f"models/vowel_search{TAG}.json", "w"), indent=1, ensure_ascii=False)
    print(f"final J {J:.3f} (start {J0:.3f})", flush=True)
