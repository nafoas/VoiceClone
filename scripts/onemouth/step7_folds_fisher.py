"""WORKPLAN Step 7.4 (near the answer), with the real folds as the source: does his clip still pin the mouth when
every candidate makes its own pulse with its own folds, and the folds' settings are unknowns too?

Step 7's near-answer bounds used an LF pulse (one Rd per stretch). step7_folds_fake showed that the folds' pulse
carries the tube's own ripple, which no LF pulse makes, so the game must judge each mouth with its folds (the full
pass). Here the Fisher information is taken with the full pass itself:
- the known mouth (the template at size x1, the engine's 40 sections, every sound with its windpipe and tree);
- the ledger's folds (r5, cover08), at each frame the fit sees, tuned to that frame's own pitch
  (step7_folds_pulses_frames.json);
- each frame's prediction: the folds' flow harmonics (on that sound's whole anatomy) through the same tube to the
  microphone, plus the microphone's tilt and the stretch's level.

The unknowns:
- the mouth, as in Step 7 (size, the tube's length, walls' mass and loss, nose, nostrils, sinuses, microphone; per
  sound the 8 width regions and the velum; per stretch the level);
- the folds: each stretch's push (the lungs' pressure), and, shared, the rest gap and the damping;
- the folds' stiffness at each frame is not free: it is whatever makes that frame's pitch (his pitch is measured).
  Each derivative is therefore taken at the measured pitch (the implicit function: the change at fixed stiffness,
  less the stiffness's share that puts the pitch back).

Derivatives are central differences, each a full-pass run per frame (0.8 s, read over the last 0.3 s). The folds'
pitch is read to 1e-6 by least squares on the steady part. The ɐ˞ and ɹ are left out: on them these folds never
settle into a repeating cycle (3-5 dB from one 3-cycle frame to the next), so a derivative means nothing there.

    python scripts/onemouth/step7_folds_fisher.py [workers]
        -> analysis/onemouth/step7_folds_fisher.json (out/onemouth/step7_folds_fisher_J.npz: the Jacobian)
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
GRAIN = None
DUR = 0.8                # the folds settle within ~0.2 s; read over the last 0.3 s (0.35 s runs drift by ~0.3 % in pitch)
TAIL = 0.3
STEP = {"g": 0.02, "c": 0.04, "v": 0.02, "ps": 0.04, "dx0": 0.002, "zeta": 0.1, "stiff": 0.01}
IRREGULAR = ("3_ɐ˞", "4_ɹ")   # the folds never settle into a repeating cycle on these (3-5 dB per 3-cycle frame): left out

_W = {}


def _init():
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    import step3a_r5 as R5
    import step7_folds_fake as FF
    I.FREE_LENGTH = True
    model, th = S7.setup(grain=GRAIN)
    th.shared["length"] = 0.0
    PF = json.loads((OUT / "step7_folds_pulses_frames.json").read_text())
    _W.update(I=I, model=model, th=th, M=R5.load(PF["folds"]["case"]), PF=PF, FF=FF)


def precise_f0(U, fs, f0, tail=0.12):
    """The steady part's pitch, to ~1e-6: the harmonic least-squares misfit minimised by golden section."""
    y = np.asarray(U[-int(tail * fs):], float)
    y = np.convolve(y, np.ones(4) / 4, "valid")[::4]; y = y - y.mean()     # to fs/4: the first 8 harmonics are enough
    t = np.arange(len(y)) / (fs / 4); w = np.hanning(len(y))
    k = np.arange(1, 9)

    def err(f):
        A = np.concatenate([np.cos(2 * np.pi * np.outer(t, k * f)), np.sin(2 * np.pi * np.outer(t, k * f))], 1)
        c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
        return float(np.sum(((A @ c) - y) ** 2 * w))
    a, b = f0 * 0.997, f0 * 1.003
    g = (np.sqrt(5) - 1) / 2
    c, d = b - g * (b - a), a + g * (b - a)
    fc, fd = err(c), err(d)
    for _ in range(28):
        if fc < fd:
            b, d, fd = d, c, fc; c = b - g * (b - a); fc = err(c)
        else:
            a, c, fc = c, d, fd; d = a + g * (b - a); fd = err(d)
    return 0.5 * (a + b)


def frame_levels(th, fold, shape, frames, kern=None):
    """Each frame's levels (dB, before the microphone and the level) and the folds' pitch, by the full pass with
    the folds at the frame's stored stiffness (and push x fold['ps'][stretch]), on the mouth th."""
    from prince_voice.onemouth import hybrid as H
    from prince_voice.onemouth import folds as F
    I, model, FF = _W["I"], _W["model"], _W["FF"]
    fr, fn = model.T[shape]
    if kern is None:
        kern = H.kernels(I.build_tract(model.SC, fr, fn, np.array([100.0]), th, shape, GRAIN, "exact", sub="tree"),
                         n=1 << 15)
    out = []
    for (st, i, row, frm) in frames:
        s = row["stiff"] * fold.get("stiff", 1.0)
        r = H.simulate3d(_W["M"], row["ps"] * np.exp(fold["ps"].get(st, 0.0)), kern, dur=DUR,
                         zeta=fold["zeta"], stiff_scale=s, dx0=fold["dx0"])
        m = F.measures(r, tail=TAIL)
        if not m.get("osc"):
            out.append(None)
            continue
        f0 = precise_f0(r["U"], r["fs"], m["f0"], tail=TAIL)
        a = _amps(r["U"], r["fs"], f0, int(frm["k"].max()), tail=TAIL)
        fk = frm["k"] * f0
        T = I.build_tract(model.SC, fr, fn, fk, th, shape, GRAIN, "exact", sub="tree").build()
        Hdb = 20 * np.log10(np.abs(T.voiced()["H_tube"]) + 1e-30)
        out.append(dict(f0=f0, L=20 * np.log10(np.maximum(a[frm["k"] - 1], 1e-30)) + Hdb))
    return out


def _amps(U, fs, f0, K, tail=0.12):
    y = np.asarray(U[-int(tail * fs):], float); y = y - y.mean()
    t = np.arange(len(y)) / fs; w = np.hanning(len(y))
    k = np.arange(1, K + 1)
    A = np.concatenate([np.cos(2 * np.pi * np.outer(t, k * f0)), np.sin(2 * np.pi * np.outer(t, k * f0))], 1)
    c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
    return np.hypot(c[:K], c[K:])


def _frames_of(shape=None, stretch=None):
    model, PF = _W["model"], _W["PF"]["stretches"]
    rows = []
    for st, d in model.data.items():
        if (shape is not None and d["shape"] != shape) or (stretch is not None and st != stretch):
            continue
        byi = {r["i"]: r for r in PF[st]}
        for i, frm in enumerate(d["frames"]):
            rows.append((st, i, byi[i], frm))
    return rows


def _fold0():
    return dict(ps={}, dx0=_W["PF"]["folds"]["dx0"], zeta=_W["PF"]["folds"]["zeta"])


def job(task):
    """task = (column, shape or stretch). Returns per frame (stretch, i): levels and pitch at +h and -h."""
    if not _W:
        _init()
    col, where = task
    I, th = _W["I"], _W["th"]
    t0 = time.time()
    kind = col.split(":")[0]
    if kind == "s":                          # a stretch's push: that stretch's frames
        frames = _frames_of(stretch=where); shape = _W["model"].data[where]["shape"]
    else:
        frames = _frames_of(shape=where); shape = where
    res = {}
    for sgn in (+1, -1):
        tt = th.copy(); fold = _fold0()
        if col == "base":
            if sgn < 0:
                break
        elif col == "stiff":
            fold["stiff"] = 1 + sgn * STEP["stiff"]
        elif col == "f:dx0":
            fold["dx0"] += sgn * STEP["dx0"]
        elif col == "f:zeta":
            fold["zeta"] *= np.exp(sgn * STEP["zeta"])
        elif kind == "s":
            fold["ps"][where] = sgn * STEP["ps"]
        else:
            h = STEP[kind] if kind in ("c", "v") else STEP["g"]
            tt.set(col, tt.get(col) + sgn * h)
        res[sgn] = frame_levels(tt, fold, shape, frames)
    out = []
    for j, (st, i, row, frm) in enumerate(frames):
        out.append(dict(st=st, i=i, plus=res[1][j], minus=res.get(-1, [None] * len(frames))[j]))
    return col, where, out, round(time.time() - t0, 1)


def tasks():
    I = _W["I"]; th = _W["th"]; model = _W["model"]
    shapes = sorted(set(d["shape"] for d in model.data.values()) - set(IRREGULAR))
    T = [("stiff", sh) for sh in shapes]
    shared = [f"g:{k}" for k in I.SHARED if k != "mic_tilt"] + ["g:length"]
    T += [(c, sh) for c in shared + ["f:dx0", "f:zeta"] for sh in shapes]
    for sh in shapes:
        T += [(f"c:{sh}:{i}", sh) for i in range(I.K_REGIONS)] + [(f"v:{sh}", sh)]
    T += [(f"s:{st}:ps", st) for st in model.data if model.data[st]["shape"] not in IRREGULAR]
    return T


def main(workers=4):
    import multiprocessing as mp
    t0 = time.time()
    _init()
    I, model, th = _W["I"], _W["model"], _W["th"]
    T = tasks()
    # the slowest first (shared columns cover every frame of a shape twice)
    path = SCR / "step7_folds_fisher_raw.json"
    raw = json.loads(path.read_text()) if path.exists() else {}
    todo = [t for t in T if f"{t[0]}|{t[1]}" not in raw]
    print(len(T), "tasks,", len(todo), "to do", flush=True)
    with mp.get_context("spawn").Pool(workers, initializer=_init) as pool:
        for n, (col, where, out, sec) in enumerate(pool.imap_unordered(job, todo)):
            raw[f"{col}|{where}"] = [dict(st=o["st"], i=o["i"],
                                          plus=None if o["plus"] is None else dict(f0=o["plus"]["f0"], L=list(o["plus"]["L"])),
                                          minus=None if o["minus"] is None else dict(f0=o["minus"]["f0"], L=list(o["minus"]["L"])))
                                     for o in out]
            if n % 5 == 0 or n == len(todo) - 1:
                path.write_text(json.dumps(raw))
            print(n + 1, "/", len(todo), col, where, sec, "s;", round(time.time() - t0), "s", flush=True)
    path.write_text(json.dumps(raw))
    summarise()


def summarise():
    _init()
    I, model, th = _W["I"], _W["model"], _W["th"]
    raw = json.loads((SCR / "step7_folds_fisher_raw.json").read_text())
    order = [st for st in model.data if model.data[st]["shape"] not in IRREGULAR]
    idx = {}; n = 0; sig = []; fk = []
    for st in order:
        for i, frm in enumerate(model.data[st]["frames"]):
            idx[(st, i)] = (n, n + len(frm["k"])); n += len(frm["k"])
            sig.append(frm["sig"]); fk.append(frm["k"] * frm["f0"])
    sig = np.concatenate(sig); fk = np.concatenate(fk)

    def col_vec(key, h):
        """d level / d unknown at fixed stiffness, and d pitch / d unknown, per frame."""
        dL = np.zeros(n); df = {}
        for o in raw[key]:
            a, b = idx[(o["st"], o["i"])]
            if o["plus"] is None or o["minus"] is None:
                df[(o["st"], o["i"])] = np.nan; dL[a:b] = np.nan
                continue
            dL[a:b] = (np.array(o["plus"]["L"]) - np.array(o["minus"]["L"])) / (2 * h)
            df[(o["st"], o["i"])] = (o["plus"]["f0"] - o["minus"]["f0"]) / (2 * h)
        return dL, df
    shapes = sorted(set(d["shape"] for d in model.data.values()) - set(IRREGULAR))
    dLs = np.zeros(n); dfs = {}
    for sh in shapes:
        v, d = col_vec(f"stiff|{sh}", STEP["stiff"])
        m = ~np.isnan(v) & (v != 0)
        dLs[m] = v[m]; dfs.update(d)
    names = []; cols = []
    for key in raw:
        col, where = key.split("|")
        if col in ("base", "stiff"):
            continue
        kind = col.split(":")[0]
        h = STEP["ps"] if kind == "s" else STEP["dx0"] if col == "f:dx0" else STEP["zeta"] if col == "f:zeta" else \
            STEP[kind] if kind in ("c", "v") else STEP["g"]
        dL, df = col_vec(key, h)
        name = col
        if name not in names:
            names.append(name); cols.append(np.zeros(n))
        j = names.index(name)
        for (st, i), dfi in df.items():
            a, b = idx[(st, i)]
            # at the measured pitch: the stiffness puts the pitch back
            cols[j][a:b] += dL[a:b] - dLs[a:b] * dfi / dfs[(st, i)]
    # the levels and the microphone: exact
    for st in order:
        c = np.zeros(n)
        for i in range(len(model.data[st]["frames"])):
            a, b = idx[(st, i)]; c[a:b] = 1.0
        names.append(f"s:{st}:gain"); cols.append(c)
    names.append("g:mic_tilt"); cols.append(np.log2(np.maximum(fk, 1.0) / 1000.0))
    J = np.array(cols).T / sig[:, None]
    bad = ~np.all(np.isfinite(J), 1)
    J = J[~bad]
    np.savez_compressed(SCR / "step7_folds_fisher_J.npz", J=J, names=np.array(names))
    S = I.fisher_summary(J, names)
    cr = dict(zip(names, S["cr"]))
    corr = S["corr"]
    out = dict(values=int(J.shape[0]), dropped_values=int(bad.sum()), unknowns=len(names))
    out["size_cr_pct"] = 100 * cr["g:scale"]; out["length_cr_pct"] = 100 * cr["g:length"]
    out["shared_cr"] = {k[2:]: float(v) for k, v in cr.items() if k.startswith("g:")}
    out["folds_cr"] = {"rest_gap_cm": float(cr["f:dx0"]), "damping_log": float(cr["f:zeta"]),
                       "push_log": {k.split(":")[1]: float(v) for k, v in cr.items() if k.endswith(":ps")}}
    out["widths_cr_db"] = {sh: [round(8.686 * cr[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)] for sh in shapes}
    out["velum_cr_cm2"] = {sh: float(cr[f"v:{sh}"]) for sh in shapes}
    ji = {n_: k for k, n_ in enumerate(names)}
    out["corr_size"] = {n_: float(corr[ji["g:scale"], k]) for n_, k in ji.items()
                        if abs(corr[ji["g:scale"], k]) > 0.5 and n_ != "g:scale"}
    w, V = S["eig"], S["vecs"]
    weak = []
    for i in range(min(8, len(w))):
        v = V[:, i]; top = np.argsort(-np.abs(v))[:6]
        weak.append(dict(sd_along=float(1 / np.sqrt(max(w[i], 1e-300))),
                         parts={names[t]: round(float(v[t]), 3) for t in top}))
    out["weakest"] = weak
    # against the LF pulse's bounds on the same frames, the same 40 sections (Step 7's own near-answer test)
    import step7_identify as S7
    mlf, tlf = S7.setup(grain=GRAIN)
    tlf.shared["length"] = 0.0
    for st in [st for st in mlf.data if mlf.data[st]["shape"] in IRREGULAR]:
        del mlf.data[st]; tlf.stretches.pop(st, None)
    for sh in IRREGULAR:
        tlf.shapes.pop(sh, None)
    S7.fit_pulses(mlf, tlf)
    nlf = I.param_names(tlf)
    Jl, *_ = I.jacobian(mlf, tlf, nlf)
    crl = dict(zip(nlf, I.fisher_summary(Jl, nlf)["cr"]))
    out["lf_pulse_for_comparison"] = dict(
        size_cr_pct=100 * crl["g:scale"], length_cr_pct=100 * crl["g:length"],
        shared_cr={k[2:]: float(v) for k, v in crl.items() if k.startswith("g:")},
        widths_cr_db={sh: [round(8.686 * crl[f"c:{sh}:{i}"], 2) for i in range(I.K_REGIONS)] for sh in shapes})
    med = lambda d: float(np.median([x for v in d.values() for x in v]))      # noqa: E731
    out["widths_cr_median_db"] = dict(folds=med(out["widths_cr_db"]),
                                      lf=med(out["lf_pulse_for_comparison"]["widths_cr_db"]))
    (OUT / "step7_folds_fisher.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print(json.dumps({k: out[k] for k in ("values", "dropped_values", "unknowns", "size_cr_pct", "length_cr_pct",
                                          "folds_cr", "corr_size", "lf_pulse_for_comparison")}, ensure_ascii=False))
    print(json.dumps(out["widths_cr_db"], ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "summary":
        summarise()
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
