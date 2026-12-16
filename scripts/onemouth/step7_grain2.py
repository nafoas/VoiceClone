"""WORKPLAN Step 7.3, the rest: wall regions, side spaces and shapes per sound, each added one at a time and kept only
if it predicts held-back cycles better (the width grain is step7_grain.py; the same design).

For each kind of detail, two known mouths:
  "detailed": the template plus that detail (the answer the finer grain should find);
  "plain":    the template alone (the finer grain should be refused).
Their numbers at his pitches and harmonics, with noise from his error bars, on two sets of frames that share no
cycle: every 6th frame from the first (fitting), every 6th from the fourth (held back). The mouth is fitted at each
grain (everything else free, as in Step 7.4, the widths at 8 regions per sound), and each fit predicts the held-back
frames.

The kinds:
  walls:  the walls' mass and loss in R smooth regions along the tube (R = 1: one factor for the whole tube, as the
          game has now; 2, 4, 8). The detailed mouth: 4 regions, each factor random (0.7 rms in log, about x2).
  side:   extra side spaces on the tube (0, 1, 2), each a neck into a cavity (its place along the tube, its neck's
          width and its volume unknown; its neck 0.3 cm long x the size). The detailed mouth: one, a quarter of the
          way from the folds, neck 0.005 cm2, 0.08 cm3 (a dip near 2.5 kHz; 1 error bar rms on the fitted half).
          Each new side space is tried from 10 starts (5 places x 2 volumes: dips near 4.2 and 1.9 kHz) and the start that fits the fitted half best is kept (the held-back half is
          never used to choose).
  moving: shapes per sound (J = 1, 2, 3 key shapes per sound, the widths moving linearly between them across the
          sound). The detailed mouth: 2 (each sound's end shape differs from its start by 0.2 rms in log width on
          each region). Each sound is cut into Q = 4 parts in time, each with its own shape (truth and fits alike).

Outputs: analysis/onemouth/step7_grain2.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
Q = 4
WALL_RS = [1, 2, 4, 8]
WALL_TRUE = 4
SIDE_TRUE = dict(u=0.25, A=float(np.log(0.1)), V=float(np.log(0.08)))
SIDE_STARTS = [(u, v) for u in (0.1, 0.3, 0.5, 0.7, 0.9) for v in (np.log(0.03), np.log(0.15))]
SIDE_A0 = float(np.log(0.1))
MOVING_JS = [1, 2, 3]
NECK_A, NECK_L = 0.05, 0.3


# ---------------------------------------------------------------------------------------------------------------
# the extra detail, read from theta's shared numbers (self-describing: the keys present say the grain)
# ---------------------------------------------------------------------------------------------------------------
def _patch(I):
    from prince_voice.onemouth import calc as K
    orig = I.build_tract
    if getattr(orig, "_grain2", False):
        return

    def build_tract(SC, fr, fn, f, th, shape, grain=4, form="exact", sub=None):
        T = orig(SC, fr, fn, f, th, shape, grain, form, sub)
        g = th.shared
        cm = [0.0] + [g[k] for k in sorted(k for k in g if k.startswith("wm_"))]
        cb = [0.0] + [g[k] for k in sorted(k for k in g if k.startswith("wb_"))]
        p = T.tube
        if len(cm) > 1 and p.wall is not None:
            Bw = I.area_basis(len(p.A), len(cm))
            M_, B_, K_ = p.wall
            p.wall = (np.asarray(M_) * np.exp(Bw @ np.array(cm)), np.asarray(B_) * np.exp(Bw @ np.array(cb)), K_)
        s = float(np.exp(g["scale"]))
        total = float(np.sum(p.L))
        for j in sorted({k.split("_")[0] for k in g if k.startswith("sx")}):
            side = K.Side(NECK_A * s * s * float(np.exp(g[f"{j}_A"])), NECK_L * s, s ** 3 * float(np.exp(g[f"{j}_V"])),
                          wall=K.SIDE_WALL, name=f"extra_{j}")
            p.kids.append((float(np.clip(g[f"{j}_u"], 0.0, 1.0)) * total, side))
        return T
    build_tract._grain2 = True
    I.build_tract = build_tract


class Moving:
    """Each sound's widths moving across it: J key shapes ("lab#j", or "lab" when J = 1) at even times through the
    sound, linear between them; each sound cut into Q parts in time, each part one shape."""

    def __init__(self, I, SC, template, data, Q):
        from prince_voice.onemouth import clip as C
        self.I, self.data, self.Q = I, data, Q
        self.parts = {}
        sub = {}
        for st, d in data.items():
            a, b = C.SEGMENTS[int(st)][1], C.SEGMENTS[int(st)][2]
            groups = {}
            for i, fr in enumerate(d["frames"]):
                q = int(np.clip((fr["t"] - a) / (b - a) * Q, 0, Q - 1))
                groups.setdefault(q, []).append(fr)
            self.parts[st] = []
            for q in sorted(groups):
                sid = f"{st}@{q}"
                sub[sid] = dict(shape=f"{d['shape']}@{q}", frames=groups[q])
                self.parts[st].append(sid)
        self.inner = I.Model(SC, {f"{lab}@{q}": template[lab] for lab in template for q in range(Q)}, sub, grain=4)

    def _derived(self, th, bases):
        I = self.I
        th2 = I.Theta(dict(th.shared), {}, {})
        for lab in bases:
            keys = sorted([k for k in th.shapes if k.split("#")[0] == lab], key=lambda k: int(k.split("#")[1]) if "#" in k else 0)
            J = len(keys)
            for q in range(self.Q):
                u = (q + 0.5) / self.Q
                if J == 1:
                    w = [1.0]
                else:
                    uj = np.linspace(0, 1, J)
                    w = [float(np.interp(u, uj, np.eye(J)[j])) for j in range(J)]
                c = sum(wj * np.asarray(th.shapes[k]["c"], float) for wj, k in zip(w, keys))
                v = sum(wj * th.shapes[k]["velum"] for wj, k in zip(w, keys))
                th2.shapes[f"{lab}@{q}"] = dict(c=np.asarray(c, float), velum=float(v))
        for st, sids in self.parts.items():
            for sid in sids:
                th2.stretches[sid] = th.stretches[st]
        return th2

    def predict(self, th, only_shapes=None):
        bases = {d["shape"] for d in self.data.values()}
        if only_shapes is not None:
            bases = {s.split("#")[0] for s in only_shapes} & bases
        th2 = self._derived(th, bases)
        P2 = self.inner.predict(th2, {f"{lab}@{q}" for lab in bases for q in range(self.Q)})
        out = {}
        for st, sids in self.parts.items():
            if self.data[st]["shape"] in bases:
                out[st] = np.concatenate([P2[s] for s in sids]) if sids else np.array([])
        return out

    def observed(self):
        return self.I.Model.observed(self)


# ---------------------------------------------------------------------------------------------------------------
# the known mouths and their fakes
# ---------------------------------------------------------------------------------------------------------------
def _sets(kind, detail, seed=0):
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    import step4_calc as SC
    _patch(I)
    sm = SC.stopped_model()
    template = {lab: (fr, fn) for lab, fr, fn in sm["sounds"]}
    z = np.load(OUT / "step1_clip.npz")
    fit_data = I.his_stretches(z, S7.SHAPE_OF, phase=0, ncyc=6)
    test_data = I.his_stretches(z, S7.SHAPE_OF, phase=3, ncyc=6)
    if kind == "moving":
        m_fit, m_test = Moving(I, SC, template, fit_data, Q), Moving(I, SC, template, test_data, Q)
    else:
        m_fit, m_test = I.Model(SC, template, fit_data, grain=4), I.Model(SC, template, test_data, grain=4)
    th = I.Theta()
    labs = sorted(set(S7.SHAPE_OF.values()))
    for lab in labs:
        th.shapes[lab] = dict(c=np.zeros(8), velum=float(template[lab][0]["velum"]))
    for st in fit_data:
        th.stretches[st] = dict(Rd=1.0, gain=0.0)
    rng = np.random.default_rng(200 + seed)
    if detail and kind == "walls":
        for j in range(1, WALL_TRUE):
            th.shared[f"wm_{j}"] = float(rng.normal(0, 0.7)); th.shared[f"wb_{j}"] = float(rng.normal(0, 0.7))
    if detail and kind == "side":
        for k, v in SIDE_TRUE.items():
            th.shared[f"sx0_{k}"] = float(v)
    if kind == "moving":
        for lab in labs:
            c0 = th.shapes.pop(lab)
            if detail:
                th.shapes[f"{lab}#0"] = dict(c=np.zeros(8), velum=c0["velum"])
                th.shapes[f"{lab}#1"] = dict(c=rng.normal(0, 0.2, 8), velum=c0["velum"])
            else:
                th.shapes[lab] = c0
    S7.fit_pulses(m_fit, th)        # the truth's pulses: his clip's, with this mouth
    for m, s in ((m_fit, 1), (m_test, 2)):
        P = m.predict(th)
        r = np.random.default_rng(1000 * s + seed)
        for st, d in m.data.items():
            i = 0
            for fr in d["frames"]:
                n = len(fr["level"]); fr["level"] = P[st][i:i + n] + r.normal(0, fr["sig"]); i += n
    return I, m_fit, m_test, th


def _start(I, truth, kind, grain, side_from=None):
    """The fit's start: the truth with its detail taken away, then the grain's own numbers at 'none'."""
    th = truth.copy()
    for k in [k for k in th.shared if k.startswith(("wm_", "wb_", "sx"))]:
        del th.shared[k]
    extra = []
    if kind == "walls":
        for j in range(1, grain):
            th.shared[f"wm_{j}"] = 0.0; th.shared[f"wb_{j}"] = 0.0; extra += [f"g:wm_{j}", f"g:wb_{j}"]
    if kind == "side" and side_from is not None:
        for k, v in side_from.items():
            th.shared[k] = float(v); extra.append(f"g:{k}")
    if kind == "moving":
        bases = sorted({k.split("#")[0] for k in truth.shapes})
        th.shapes = {}
        for lab in bases:
            v0 = (truth.shapes.get(lab) or truth.shapes[f"{lab}#0"])["velum"]
            for j in range(grain):
                th.shapes[lab if grain == 1 else f"{lab}#{j}"] = dict(c=np.zeros(8), velum=float(v0))
    return th, extra


def _fit(I, m_fit, m_test, truth, th0, extra):
    import step7_multistart as MS
    names = I.param_names(th0) + extra
    lo, hi = MS._vec_bounds(I, th0, names)
    for i, n in enumerate(names):
        if n.endswith("_u"):
            lo[i], hi[i] = 0.02, 0.98
    obs = m_fit.observed(); order = list(m_fit.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    thf, sol, c0 = MS.fit_from(I, m_fit, th0, y, sig, th0, names, lo, hi, max_nfev=200)
    ot = m_test.observed(); ordt = list(m_test.data)
    yt = np.concatenate([ot[s][0] for s in ordt]); st_ = np.concatenate([ot[s][1] for s in ordt])
    rt = (np.concatenate([m_test.predict(thf)[s] for s in ordt]) - yt) / st_
    rtt = (np.concatenate([m_test.predict(truth)[s] for s in ordt]) - yt) / st_
    rft = (np.concatenate([m_fit.predict(truth)[s] for s in order]) - y) / sig
    return thf, dict(unknowns=len(names), fit_values=int(len(y)), test_values=int(len(yt)),
                     chi2_fit=float(sol.fun @ sol.fun), chi2_fit_truth=float(rft @ rft), chi2_test=float(rt @ rt),
                     chi2_test_truth=float(rtt @ rtt), nfev=int(sol.nfev),
                     size_pct=float(100 * (np.exp(thf.shared["scale"]) - 1)),
                     extra={k: float(v) for k, v in thf.shared.items() if k.startswith(("wm_", "wb_", "sx"))})


def _helmholtz(A_log, V_log, s=1.0):
    A = NECK_A * s * s * np.exp(A_log); L = NECK_L * s; V = s ** 3 * np.exp(V_log)
    return float(35000.0 / (2 * np.pi) * np.sqrt(A / (L * V)))


def _job(task):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    kind, detail, grain, side_from, tag = task
    t0 = time.time()
    I, m_fit, m_test, truth = _sets(kind, detail)
    th0, extra = _start(I, truth, kind, grain, side_from)
    thf, row = _fit(I, m_fit, m_test, truth, th0, extra)
    row.update(kind=kind, detail=bool(detail), grain=grain, tag=tag, seconds=round(time.time() - t0))
    if kind == "moving":       # how far the fitted motion is from the true one (dB rms over the 40 sections, mid-sound)
        bases = sorted({k.split("#")[0] for k in truth.shapes})
        Bm = I.area_basis(40, 8); err = []
        for lab in bases:
            for u in (0.125, 0.875):
                def at(th):
                    keys = sorted([k for k in th.shapes if k.split("#")[0] == lab])
                    J = len(keys); uj = np.linspace(0, 1, J) if J > 1 else [0.0]
                    w = [1.0] if J == 1 else [float(np.interp(u, uj, np.eye(J)[j])) for j in range(J)]
                    return sum(wj * np.asarray(th.shapes[k]["c"]) for wj, k in zip(w, keys))
                err.append(np.mean((Bm @ (at(thf) - at(truth))) ** 2))
        row["width_err_db"] = float(8.686 * np.sqrt(np.mean(err)))
    if kind == "side":
        row["sides"] = []
        for j in sorted({k.split("_")[0] for k in thf.shared if k.startswith("sx")}):
            g = thf.shared
            row["sides"].append(dict(u=g[f"{j}_u"], neck_A_cm2=NECK_A * np.exp(g[f"{j}_A"]),
                                     V_cm3=float(np.exp(g[f"{j}_V"])),
                                     dip_Hz=_helmholtz(g[f"{j}_A"], g[f"{j}_V"], float(np.exp(g["scale"])))))
        row["state"] = {k: float(v) for k, v in thf.shared.items() if k.startswith("sx")}
    return row


def main(workers=4):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    t0 = time.time(); rows = []
    path = OUT / "step7_grain2.json"

    def save():
        json.dump(dict(Q=Q, wall_true_regions=WALL_TRUE, side_true=dict(SIDE_TRUE, dip_Hz=_helmholtz(SIDE_TRUE["A"], SIDE_TRUE["V"])),
                       rows=rows), open(path, "w"), indent=1, ensure_ascii=False)

    def run(tasks):
        got = []
        with mp.get_context("spawn").Pool(workers) as p:
            for r in p.imap_unordered(_job, tasks):
                rows.append(r); got.append(r); save()
                print(f"{time.time() - t0:.0f} s  {r['kind']} detail {r['detail']} grain {r['grain']} {r['tag']}: "
                      f"fit {r['chi2_fit']:.0f} (truth {r['chi2_fit_truth']:.0f}); held back {r['chi2_test']:.0f} "
                      f"(truth {r['chi2_test_truth']:.0f}); size {r['size_pct']:+.2f} %  [{r['seconds']} s]", flush=True)
        return got

    tasks = [("walls", d, R, None, "") for d in (True, False) for R in WALL_RS]
    tasks += [("moving", d, J, None, "") for d in (True, False) for J in MOVING_JS]
    tasks += [("side", d, 0, None, "") for d in (True, False)]
    tasks += [("side", d, 1, {"sx0_u": u, "sx0_A": SIDE_A0, "sx0_V": v}, f"start u {u} V {np.exp(v):.2f}")
              for d in (True, False) for (u, v) in SIDE_STARTS]
    run(tasks)
    # the second side space: from the best one-side fit (by the fitted half only), 10 starts again
    t2 = []
    for d in (True, False):
        best = min((r for r in rows if r["kind"] == "side" and r["detail"] == d and r["grain"] == 1),
                   key=lambda r: r["chi2_fit"])
        for (u, v) in SIDE_STARTS:
            sf = dict(best["state"]); sf.update({"sx1_u": u, "sx1_A": SIDE_A0, "sx1_V": v})
            t2.append(("side", d, 2, sf, f"start u {u} V {np.exp(v):.2f}"))
    run(t2)
    print(f"done in {time.time() - t0:.0f} s", flush=True)




def _conv_job(task):
    """The same fit with tolerances 1e-12 (the fits above stopped at ftol 1e-6) and up to nfev steps, to see how much
    of a held-back difference is the fit not having finished."""
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import step7_multistart as MS
    kind, detail, grain, side_from, tag, nfev = task
    t0 = time.time()
    I, m_fit, m_test, truth = _sets(kind, detail)
    th0, extra = _start(I, truth, kind, grain, side_from)
    import scipy.optimize as so
    orig = so.least_squares

    def tighter(*a, **k):          # the fits stopped by their tolerance (ftol 1e-6) well before their step limit
        k.update(max_nfev=nfev, ftol=1e-12, xtol=1e-12, gtol=1e-12)
        return orig(*a, **k)
    so.least_squares = tighter
    try:
        thf, row = _fit(I, m_fit, m_test, truth, th0, extra)
    finally:
        so.least_squares = orig
    row.update(kind=kind, detail=bool(detail), grain=grain, tag=tag, max_nfev=nfev, seconds=round(time.time() - t0))
    return row


def convergence(workers=4):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    d = json.loads((OUT / "step7_grain2.json").read_text())
    best_plain = min((r for r in d["rows"] if r["kind"] == "side" and not r["detail"] and r["grain"] == 1),
                     key=lambda r: r["chi2_fit"])
    u = best_plain["tag"].split()[2]; v = best_plain["tag"].split()[4]
    tasks = [("walls", False, 1, None, "", 400), ("walls", False, 4, None, "", 400), ("walls", True, 1, None, "", 400),
             ("side", False, 1, {"sx0_u": float(u), "sx0_A": SIDE_A0, "sx0_V": float(np.log(float(v)))},
              best_plain["tag"], 400)]
    out = []
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_conv_job, tasks):
            out.append(r)
            print(f"{r['kind']} detail {r['detail']} grain {r['grain']} {r['tag']}: nfev {r['nfev']} fit {r['chi2_fit']:.0f}; "
                  f"held back {r['chi2_test']:.0f}; size {r['size_pct']:+.2f} %", flush=True)
    d["convergence"] = out
    (OUT / "step7_grain2.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))


def _seed_job(task):
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    kind, detail, grain, seed = task
    t0 = time.time()
    I, m_fit, m_test, truth = _sets(kind, detail, seed)
    th0, extra = _start(I, truth, kind, grain, None)
    thf, row = _fit(I, m_fit, m_test, truth, th0, extra)
    row.update(kind=kind, detail=bool(detail), grain=grain, seed=seed, seconds=round(time.time() - t0))
    return row


def chance(workers=4):
    """How far apart can two grains' held-back misfits fall by chance, when the finer grain adds nothing? The plain
    mouth (no wall regions) fitted with 1 and with 4 wall regions, on 4 more noise draws."""
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    tasks = [("walls", False, R, seed) for seed in (1, 2, 3, 4) for R in (1, 4)]
    out = []
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_seed_job, tasks):
            out.append(r)
            print(f"seed {r['seed']} walls plain R {r['grain']}: fit {r['chi2_fit']:.0f} held back {r['chi2_test']:.0f} "
                  f"(truth {r['chi2_test_truth']:.0f}); size {r['size_pct']:+.2f} %", flush=True)
    d = json.loads((OUT / "step7_grain2.json").read_text())
    d["chance"] = out
    (OUT / "step7_grain2.json").write_text(json.dumps(d, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "chance":
        chance()
        sys.exit()
    if len(sys.argv) > 1 and sys.argv[1] == "convergence":
        convergence()
    else:
        main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
