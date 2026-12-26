"""A climber's slight variations (WORKPLAN Step 8, the climb, step 2; Da Boss 12-26, "Try its variations"): when the
mouth itself fails rung k+1, "other mouths around it that also pass rung k":
  - taken along the 8 main directions of its passing region, using the refine's curvature (how fast the misfit grows
    each way);
  - each direction tried both ways, at half and at the whole distance to the region's edge: 32 variations;
  - each first checked to pass rungs 1 to k (warm, from the parent's fits), then played on rung k+1 as the mouth was.
The first to pass rung k+1 becomes the new climber.

Here k = 1 (the ũ), for round 1's climber (mouth 35):
  - the curvature: the refine's own (the ũ's misfit at 88.2 kHz in the widened bars, every slope by the full pass) at
    the climber's ũ point, over its 25 unknowns. The mouth is its shared part (the anatomy, 8; the folds' size and
    damping): the ũ's own unknowns (push, rest gap, shape, movements) are let follow, so the region's directions are
    those of the mouth with its ũ refitted (the curvature with the ũ's own part solved out);
  - the region's edge: where the misfit has grown by the climber's margin at rung 1 (its bound minus its counted
    checked misfit: 147.3 - 113.2 = 34.1, Da Boss 12-25, "Count it");
  - the 8 directions in which the misfit grows slowest, in the order of how slowly; each +1/2, -1/2, +1, -1 of the
    way to the edge (kept inside the ranges by shortening the step, recorded);
  - each variation: its ũ refitted in its own unknowns (warm: from the lower of the climber's ũ fit as it is and as
    it follows the change), to its end; judged at 176.4 kHz, checked
    (step8_rung_checks, k = 1); if it passes, rung 2 (step8_rungs.rung2_core), each iː from the climber's own fit of
    it and from the game's start (the ledger's; space-filling if silent), the joint refine, then the checks on every
    sound (k = 2).

    python scripts/onemouth/step8_variations.py directions his 35   (the 32 variations; analysis/..._variations_35.json)
    python scripts/onemouth/step8_variations.py play his 35 <i>     (one variation)
    python scripts/onemouth/step8_variations.py loop his 35         (each in order, one at a time, to the first pass)
"""
import json
import os
import pickle
import subprocess
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step8_folds as S  # noqa: E402

OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
RAW = SCR / "step8_climb_raw"
NS = 10
WAYS = [(+1, 0.5), (-1, 0.5), (+1, 1.0), (-1, 1.0)]
ITERS_U = 150         # the ũ refit runs to its end (12-26: 40 steps had cut variation 1's short, still descending)
MARGIN_COUNTED = {35: 147.26661530556788 - 113.16417947521828}      # Da Boss 12-25, "Count it"


def lg(s, f=None):
    line = time.strftime("%m-%d %H:%M ") + s
    print(line, flush=True)
    if f is not None:
        with open(f, "a") as fh:
            fh.write(line + "\n")


def base(mode, cid):
    """The climber's layout, its ũ point (its refine's anatomy, folds, ũ shape and movements) and settled folds."""
    import step8_rungs as R
    cl = R.Climber(mode, R.RUNGS[1] + R.RUNGS[2])
    r = json.loads((OUT / f"step8_climb_{mode}_refine_{cid}.json").read_text())
    states = pickle.loads((RAW / f"{mode}_r1_{cid}_refined_states.pkl").read_bytes())
    F, x = np.asarray(r["F"], float), np.asarray(r["x"], float)
    z = cl.pack(r["anat"], F[0], F[3], {"6": (F, x)})
    return cl, z, states


def jacobian(cl, cur, free, fs=S.FS_SEARCH):
    """The ũ's slopes at cur (as step8_rungs.lm: one-sided steps, warm, the pitch guide), on the ũ's own values."""
    import step8_refine_move as RM
    items, hs = [], []
    for j in free:
        z = cur["z"].copy(); h = cl.steps[j] if z[j] + cl.steps[j] <= cl.hi[j] else -cl.steps[j]
        z[j] += h; hs.append(h)
        F, x = cl.parts(z, "6")
        sh = cl.guides["6"].col_pred(fs, j, h) if S.GUIDE else None
        items.append((cl.sound(z[:8], "6"), x, F, cur["per"]["6"]["states"], sh, S.GUIDE))
    rs, infs = RM.flows_across(items, fs)
    J = np.zeros((len(cur["per"]["6"]["res"]), len(free)))
    for c, (j, h, r, inf, it) in enumerate(zip(free, hs, rs, infs, items)):
        if S.GUIDE:
            cl.guides["6"].learn_col(fs, j, h, inf)
        if r is not None:
            J[:, c] = (it[0].resid(r[0], it[1])[0] - cur["per"]["6"]["res"]) / h
    return J, np.array(hs)


def directions(mode, cid, out_path=None):
    import step8_rungs as R
    t0 = time.time()
    S.use_pool(4)
    cl, z, states = base(mode, cid)
    p = R.start_point(cl, z, {"6": states}, sts=["6"])
    assert p.get("ok"), "the climber's ũ silent"
    free = list(range(NS)) + cl.block("6")
    J, hs = jacobian(cl, p, free)
    S.close_pool()
    D = cl.steps[free] * 3                               # the refine's own scaling (step8_rungs.lm)
    Js = J * D
    res = p["per"]["6"]["res"]
    g = Js.T @ res; H = Js.T @ Js
    s, q = np.arange(NS), np.arange(NS, len(free))
    Hpp = H[np.ix_(q, q)]; Hsp = H[np.ix_(s, q)]; Hss = H[np.ix_(s, s)]
    eps = 1e-9 * np.trace(Hpp) / len(q)
    Hpp_i = np.linalg.pinv(Hpp, rcond=1e-8, hermitian=True)   # (a movement the ũ cannot see stays where it is)
    Heff = Hss - Hsp @ Hpp_i @ Hsp.T                     # the mouth's curvature with the ũ's own part refitted
    lam, V = np.linalg.eigh(Heff)
    order = np.argsort(lam)
    margin = MARGIN_COUNTED[cid]
    gl = float(g @ np.linalg.lstsq(H + eps * np.eye(len(free)), g, rcond=None)[0])   # what one more step would gain
    names = ["scale", "length", "wall_m", "wall_b", "nose_A", "nostril_A", "sinus_V", "mic_tilt", "fold_size",
             "fold_damping"]
    dirs, variations = [], []
    for rank, i in enumerate(order[:8]):
        li = float(max(lam[i], 1e-12))
        t = np.sqrt(margin / li)
        dirs.append(dict(rank=rank, curvature=li, distance_to_edge_scaled=float(t),
                         direction={n: round(float(v), 4) for n, v in zip(names, V[:, i])}))
        for sign, frac in WAYS:
            du_s = sign * frac * t * V[:, i]
            du_p = -Hpp_i @ Hsp.T @ du_s
            dz = np.r_[du_s, du_p] * D
            lo, hi = cl.lo[free], cl.hi[free]
            alpha = 1.0                                  # the mouth kept inside its ranges by shortening the step;
            for j in range(NS):                          # the ũ's own part (refitted anyway) is only clipped
                zj = z[free[j]]
                if dz[j] > 0 and zj + dz[j] > hi[j]:
                    alpha = min(alpha, (hi[j] - zj) / dz[j])
                if dz[j] < 0 and zj + dz[j] < lo[j]:
                    alpha = min(alpha, (lo[j] - zj) / dz[j])
            zv = z.copy(); zv[free] = z[free] + alpha * dz
            own = np.array(free[NS:])
            clipped = [int(j) for j in own if not cl.lo[j] <= zv[j] <= cl.hi[j]]
            zv[own] = np.clip(zv[own], cl.lo[own], cl.hi[own])
            variations.append(dict(i=len(variations), direction=rank, sign=sign, frac=frac, shortened_to=alpha,
                                   u_own_clipped=clipped,
                                   predicted_rise=float((alpha * frac) ** 2 * margin),
                                   shared_change={n: round(float(v), 4) for n, v in zip(names, (alpha * dz)[:NS])},
                                   z=zv.tolist()))
    out = dict(mode=mode, cid=cid, chi2_search=p["chi2"], margin=margin, gain_left_in_one_step=gl,
               curvatures_all=sorted(float(v) for v in lam), directions=dirs, variations=variations,
               hs=hs.tolist(), seconds=round(time.time() - t0),
               note="the curvature of the ũ's misfit (88.2 kHz, widened bars) over the mouth's shared part, the ũ's "
                    "own unknowns solved out; scaled as the refine's steps (x3); edge at the counted margin")
    Path(out_path or OUT / f"step8_climb_{mode}_variations_{cid}.json").write_text(
        json.dumps(out, indent=1, default=float))
    lg(f"variations of {cid}: curvatures {[round(d['curvature'], 3) for d in dirs]}; gain left {gl:.2f}; "
       f"{sum(v['shortened_to'] < 1 for v in variations)} shortened by the ranges ({out['seconds']} s)")
    return out


def play(mode, cid, i):
    """One variation: its ũ refitted warm and checked (rung 1); if it passes, rung 2 and its checks."""
    import step8_rungs as R
    import step8_rung_checks as RC
    t0 = time.time()
    V = json.loads((OUT / f"step8_climb_{mode}_variations_{cid}.json").read_text())["variations"][i]
    name = f"v{cid}_{i:02d}"
    rec_f = OUT / f"step8_climb_{mode}_{name}.json"
    rec = json.loads(rec_f.read_text()) if rec_f.exists() else dict(mode=mode, cid=cid, i=i, variation={
        k: v for k, v in V.items() if k != "z"})
    LOG = SCR / f"step8_variations_{cid}.log"
    say = lambda s: lg(f"{name}: {s}", LOG)  # noqa: E731
    cl, _, states = base(mode, cid)
    zv = np.asarray(V["z"], float)
    allv = json.loads((OUT / f"step8_climb_{mode}_variations_{cid}.json").read_text())["variations"]
    same = [j for j in range(i) if np.max(np.abs(np.asarray(allv[j]["z"], float) - zv)) < 1e-9]
    if same and "rung1" not in rec:                      # the same mouth (both stopped at the same range end)
        prev = json.loads((OUT / f"step8_climb_{mode}_v{cid}_{same[0]:02d}.json").read_text())
        rec.update({k: prev[k] for k in ("rung1", "rung2") if k in prev}, same_as=same[0])
        rec_f.write_text(json.dumps(rec, indent=1, default=float))
        say(f"the same mouth as variation {same[0]} (both at the same range end): its result")
    uf = RAW / f"{mode}_{name}_u.pkl"
    if "rung1" not in rec:
        if uf.exists():
            cur = pickle.loads(uf.read_bytes())
        else:
            S.use_pool(4)
            _, z35, _ = base(mode, cid)
            zu = zv.copy(); b6 = cl.block("6"); zu[b6] = z35[b6]   # the parent's ũ fit as it is
            starts = {}
            for kind, zz in (("followed", zv), ("parent", zu)):
                q = R.start_point(cl, zz, {"6": states}, sts=["6"])
                starts[kind] = q
                say(f"ũ start ({kind}): {q.get('chi2')}")
            ok = {k: q for k, q in starts.items() if q.get("ok")}
            if not ok:
                rec["rung1"] = dict(ok=False, why="the ũ silent"); rec_f.write_text(json.dumps(rec, indent=1))
                say("the ũ silent: out"); return rec
            kind = min(ok, key=lambda k: ok[k]["chi2"]); p = ok[kind]
            c0 = p["chi2"]
            cur = R.lm(cl, p, cl.block("6"), iters=ITERS_U)        # to its end (two small steps running)
            cur["chi2_start"] = c0; cur["start_kind"] = kind
            cur["starts"] = {k: q.get("chi2") for k, q in starts.items()}
            J1 = R.judge(cl, cur)
            cur["judge1"] = J1
            uf.write_bytes(pickle.dumps(cur))
        say(f"ũ refitted: {cur['chi2_start']:.1f} -> {cur['chi2']:.1f} (search rate); judged "
            f"{cur['judge1']['rungs'][1]['chi2']:.1f}")
        S.use_pool(4)
        specs = RC.specs_from_climber(mode, f"{name}_r1", cur, ["6"])      # (closes the pool)
        c1 = RC.run(mode, name, specs, k=1, out_name=f"{name}_r1")
        rec["rung1"] = dict(ok=True, chi2_start=cur["chi2_start"], start_kind=cur.get("start_kind"),
                            starts=cur.get("starts"), steps=len(cur.get("hist", [])) - 1,
                            converged=bool(len(cur.get("hist", [])) >= 3 and
                                           (cur["hist"][-2] - cur["hist"][-1]) / cur["hist"][-2] < 0.003),
                            chi2_search=cur["chi2"],
                            chi2_steady=cur["judge1"]["rungs"][1]["chi2"],
                            chi2_checked=c1["rungs"]["1"]["chi2_checked"], bound=c1["rungs"]["1"]["bound"],
                            unsteadiness=c1["stretches"]["6"]["chosen"],
                            unsteadiness_misfit=c1["stretches"]["6"]["unsteadiness_misfit"], passes=c1["passes"],
                            mouth=R.describe(cl, cur))
        rec_f.write_text(json.dumps(rec, indent=1, default=float))
    r1 = rec["rung1"]
    say(f"rung 1: steady {r1.get('chi2_steady')}, checked {r1.get('chi2_checked')} against {r1.get('bound')}: "
        f"{'passes' if r1.get('passes') else 'out'}")
    if not r1.get("passes"):
        return rec
    if "rung2" not in rec:
        cur = pickle.loads(uf.read_bytes())
        S.use_pool(4)
        fin35 = pickle.loads((RAW / f"{mode}_r2_{cid}_final.pkl").read_bytes())
        warm = {}
        for st in R.RUNGS[2]:
            b = cl.block(st)
            warm[st] = (fin35["z"][b[0]:b[-1] + 1], fin35["per"][st]["states"])
        out = R.rung2_core(mode, cl, cur, name, [(S.F_LEDGER[1], S.F_LEDGER[2])], warm=warm,
                           log=lambda s: say(s))
        (OUT / f"step8_climb_{mode}_{name}_r2.json").write_text(json.dumps(out, indent=1, default=float))
        if not out.get("ok"):
            S.close_pool()
            rec["rung2"] = dict(ok=False, why=out.get("why")); rec_f.write_text(json.dumps(rec, indent=1))
            say(f"rung 2: {out.get('why')}: out"); return rec
        fin = pickle.loads((RAW / f"{mode}_{name}_final.pkl").read_bytes())
        specs = RC.specs_from_climber(mode, f"{name}_r2", fin, R.RUNGS[1] + R.RUNGS[2])  # (closes the pool)
        c2 = RC.run(mode, name, specs, k=2, out_name=f"{name}_r2")
        rec["rung2"] = dict(ok=True, steady={str(k): v["chi2"] for k, v in out["after"]["judge"]["rungs"].items()},
                            checked={k: v["chi2_checked"] for k, v in c2["rungs"].items()},
                            bounds={k: v["bound"] for k, v in c2["rungs"].items()}, passes=c2["passes"])
        rec_f.write_text(json.dumps(rec, indent=1, default=float))
    r2 = rec["rung2"]
    say(f"rung 2: {json.dumps(r2, default=float)}; {round(time.time() - t0)} s")
    return rec


def loop(mode, cid):
    """Each variation in order (the slowest-growing direction first; +1/2, -1/2, +1, -1), one at a time on all
    processors, each a fresh process; stops at the first that passes rung 2 (the new climber)."""
    LOG = SCR / f"step8_variations_{cid}.log"
    vf = OUT / f"step8_climb_{mode}_variations_{cid}.json"
    if not vf.exists():
        subprocess.run([sys.executable, "-u", __file__, "directions", mode, str(cid)], cwd=ROOT,
                       stdout=open(SCR / f"step8_variations_{cid}_directions.log", "a"), stderr=subprocess.STDOUT)
    n = len(json.loads(vf.read_text())["variations"])
    for i in range(n):
        name = f"v{cid}_{i:02d}"
        rec_f = OUT / f"step8_climb_{mode}_{name}.json"
        rec = json.loads(rec_f.read_text()) if rec_f.exists() else {}
        done = ("rung1" in rec and not rec["rung1"].get("passes")) or "rung2" in rec
        if not done:
            subprocess.run([sys.executable, "-u", __file__, "play", mode, str(cid), str(i)], cwd=ROOT,
                           stdout=open(SCR / f"step8_variations_{cid}_{i:02d}.log", "a"), stderr=subprocess.STDOUT)
            rec = json.loads(rec_f.read_text()) if rec_f.exists() else {}
        if rec.get("rung2", {}).get("passes"):
            lg(f"variation {i} passes rung 2: THE NEW CLIMBER; the climb stops for the report", LOG)
            return
        if not rec:
            lg(f"variation {i}: did not finish; see its log", LOG)
    lg(f"no variation of {cid} passes rung 2; VARIATIONS DONE", LOG)


if __name__ == "__main__":
    cmd, mode, cid = sys.argv[1], sys.argv[2], int(sys.argv[3])
    if cmd == "directions":
        directions(mode, cid, sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "play":
        play(mode, cid, int(sys.argv[4]))
    elif cmd == "loop":
        loop(mode, cid)
