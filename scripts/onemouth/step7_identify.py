"""WORKPLAN Step 7.4-7.5 (near the answer): how well his clip pins each number of a mouth.

The "true" mouth: the stopped model's anatomy (the template), with each stretch's LF pulse (Rd) and level fitted to
his clip; also the same mouth 1.5x and 2x larger (a child's and an adult's size). Around each, the Fisher
information of his harmonics (values only, non-overlapping frames, Step 1's error bars) gives:
  - each unknown's best possible error bar (Cramér-Rao),
  - the weakest combinations of unknowns (what the clip cannot separate),
  - the named confounds' correlations (plan 5.5 / WORKPLAN 7.5).

Outputs: analysis/onemouth/step7_identify.json
"""
import json, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import identify as I
import step4_calc as SC

OUT = ROOT / "analysis/onemouth"
# clip segment -> the stopped model's shape (the four iː's share one shape)
SHAPE_OF = {0: "0_n", 1: "1_ã", 2: "2_n", 3: "3_ɐ˞", 4: "4_ɹ", 5: "5_m", 6: "6_ũ", 7: "7_n",
            8: "8_iː", 11: "8_iː", 14: "8_iː", 17: "8_iː"}
RD_GRID = np.round(np.arange(0.3, 2.701, 0.05), 3)


def setup(grain=4, z=None, form="exact", edge_s=0.0):
    """The model over his clip's numbers (or another recording's, z: Step 1's arrays of it); edge_s: leave out the
    frames within edge_s of a join (see identify.his_stretches)."""
    sm = SC.stopped_model()
    template = {lab: (fr, fn) for lab, fr, fn in sm["sounds"]}
    z = np.load(OUT / "step1_clip.npz") if z is None else z
    data = I.his_stretches(z, SHAPE_OF, edge_s=edge_s)
    model = I.Model(SC, template, data, grain=grain, form=form)
    th = I.Theta()
    for lab in sorted(set(SHAPE_OF.values())):         # sorted: the same order in every process
        th.shapes[lab] = dict(c=np.zeros(I.K_REGIONS), velum=float(template[lab][0]["velum"]))
    for st in data:
        th.stretches[st] = dict(Rd=1.0, gain=0.0)
    return model, th


def fit_pulses(model, th):
    """Each stretch's Rd (grid then refine) and level, with the mouth fixed: the truth's pulse."""
    obs = model.observed()
    fits = {}
    for st, d in model.data.items():
        y, sg = obs[st]
        if len(y) == 0:
            continue
        best = None
        for Rd in RD_GRID:
            th.stretches[st] = dict(Rd=float(Rd), gain=0.0)
            p = model.predict(th, {d["shape"]})[st]
            w = 1 / sg ** 2
            gain = float(np.sum(w * (y - p)) / np.sum(w))
            chi2 = float(np.sum(w * (y - p - gain) ** 2))
            if best is None or chi2 < best[0]:
                best = (chi2, float(Rd), gain)
        th.stretches[st] = dict(Rd=best[1], gain=best[2])
        fits[st] = dict(shape=d["shape"], Rd=best[1], gain_db=round(best[2], 2), chi2_per_value=round(best[0] / len(y), 2),
                        values=int(len(y)), frames=len(d["frames"]))
    return fits


def analyse(model, th, label):
    t0 = time.time()
    names = I.param_names(th)
    J, sig, offs, order = I.jacobian(model, th, names)
    S = I.fisher_summary(J, names)
    cr = dict(zip(names, S["cr"]))
    out = dict(label=label, scale=float(np.exp(th.shared["scale"])), unknowns=len(names), values=int(J.shape[0]),
               seconds=round(time.time() - t0))
    out["shared_cr"] = {n[2:]: float(cr[n]) for n in names if n.startswith("g:")}
    # per shape: the area coefficients' CR (dB of area = 8.686 x log) and the velum's (cm^2)
    out["shapes_cr"] = {}
    for sh in th.shapes:
        cc = [8.686 * cr[f"c:{sh}:{i}"] for i in range(I.K_REGIONS)]
        out["shapes_cr"][sh] = dict(area_db=[round(x, 2) for x in cc], velum_cm2=float(cr[f"v:{sh}"]))
    out["stretches_cr"] = {st: dict(Rd=float(cr[f"s:{st}:Rd"]), gain_db=float(cr[f"s:{st}:gain"]))
                           for st in th.stretches}
    # the weakest combinations: the 8 smallest eigenvalues, each with its largest parts
    w, V = S["eig"], S["vecs"]
    weak = []
    for i in range(min(8, len(w))):
        v = V[:, i]; top = np.argsort(-np.abs(v))[:6]
        weak.append(dict(eigenvalue=float(w[i]), sd_along=float(1 / np.sqrt(max(w[i], 1e-300))),
                         parts={names[j]: round(float(v[j]), 3) for j in top}))
    out["weakest"] = weak
    # the named confounds (plan 5.5): correlations from the covariance
    C = S["corr"]; ix = {n: i for i, n in enumerate(names)}
    def corr(a, b):
        return float(C[ix[a], ix[b]])
    conf = {}
    for sh in th.shapes:
        conf[f"scale vs mean width of {sh}"] = float(np.mean([corr("g:scale", f"c:{sh}:{i}") for i in range(I.K_REGIONS)]))
    conf["wall_m vs scale (wall softness vs size)"] = corr("g:wall_m", "g:scale")
    conf["wall_b vs scale"] = corr("g:wall_b", "g:scale")
    conf["nose_A vs sinus_V (nose vs side spaces)"] = corr("g:nose_A", "g:sinus_V")
    conf["nostril_A vs nose_A"] = corr("g:nostril_A", "g:nose_A")
    conf["mic_tilt vs scale"] = corr("g:mic_tilt", "g:scale")
    if "g:length" in ix:
        conf["tube length vs overall size"] = corr("g:length", "g:scale")
        conf["tube length vs microphone"] = corr("g:length", "g:mic_tilt")
        for sh in th.shapes:
            conf[f"tube length vs mean width of {sh}"] = float(np.mean([corr("g:length", f"c:{sh}:{i}")
                                                                       for i in range(I.K_REGIONS)]))
    for st in th.stretches:
        conf[f"mic_tilt vs Rd of stretch {st} (microphone vs pulse)"] = corr("g:mic_tilt", f"s:{st}:Rd")
    for st in th.stretches:
        sh = th.shapes and model.data[st]["shape"]
        conf[f"Rd of {st} vs its shape's widths (pulse vs tube), largest |r|"] = float(
            max((corr(f"s:{st}:Rd", f"c:{sh}:{i}") for i in range(I.K_REGIONS)), key=abs))
    out["confounds_corr"] = conf
    # how much of each unknown's information comes from its own sound only vs the shared ones: CR with the shared
    # unknowns known (conditional) against free (marginal)
    shared_ix = [ix[n] for n in names if n.startswith("g:")]
    rest = [i for i in range(len(names)) if i not in shared_ix]
    Fr = S["F"][np.ix_(rest, rest)]
    cr_cond = np.sqrt(np.maximum(np.diag(np.linalg.pinv(Fr, rcond=1e-12)), 0))
    out["shape_cr_if_shared_known_median_db"] = float(np.median(
        [8.686 * cr_cond[rest.index(ix[n])] for n in names if n.startswith("c:")]))
    out["shape_cr_free_median_db"] = float(np.median([8.686 * cr[n] for n in names if n.startswith("c:")]))
    return out, J, names


def main(edge_s=0.0, length=False):
    I.FREE_LENGTH = length
    t0 = time.time()
    model, th = setup(edge_s=edge_s)
    fits = fit_pulses(model, th)
    print("pulses:", json.dumps(fits, ensure_ascii=False), flush=True)
    res = dict(pulses=fits, sizes=[], edge_s=edge_s, free_length=length)
    for s in (1.0, 1.5, 2.0):
        t = th.copy(); t.shared["scale"] = float(np.log(s))
        r, J, names = analyse(model, t, f"stopped model x {s}")
        res["sizes"].append(r)
        print(json.dumps({k: v for k, v in r.items() if k in ("label", "unknowns", "values", "seconds", "shared_cr",
                                                               "shape_cr_free_median_db",
                                                               "shape_cr_if_shared_known_median_db")}), flush=True)
        if s == 1.0 and edge_s == 0 and not length:
            np.savez_compressed(ROOT / "out/onemouth/step7_J.npz", J=J, names=np.array(names))
    res["seconds"] = round(time.time() - t0)
    name = "step7_identify" + (f"_joins_out_{int(round(edge_s * 1000))}ms" if edge_s else "") + \
        ("_free_length" if length else "") + ".json"
    json.dump(res, open(OUT / name, "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main(float(sys.argv[1]) if len(sys.argv) > 1 else 0.0, len(sys.argv) > 2 and sys.argv[2] == "length")
