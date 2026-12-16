"""WORKPLAN Step 7.3: the finest grain, decided by held-back cycles (cross-validation), on fakes with a known answer.

The known mouth: the stopped model at size x1 with extra detail along the tube that the template does not have
(each sound's log-width moved by smooth random bumps on 16 regions, 25 % rms), or without it (the template's own
widths: no detail beyond 8 regions). Its numbers at his pitches and harmonics, with noise from his error bars, on two
sets of frames that share no cycle: every 6th frame from the first (fitting), every 6th from the fourth (held back).
The mouth is fitted with K = 4, 6, 8, 12, 16 and 24 width regions per sound (everything else free as in Step 7.4), and
each fit predicts the held-back frames. The grain kept is the one that predicts them best: finer grain is kept only
if it pays for itself on cycles it never saw.

Outputs: analysis/onemouth/step7_grain.json
"""
import json, os, sys, time
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
KS = [4, 6, 8, 12, 16, 24]
K_TRUE = 16


def _sets(detail, seed=0):
    from prince_voice.onemouth import identify as I
    import step7_identify as S7
    import step4_calc as SC
    sm = SC.stopped_model()
    template = {lab: (fr, fn) for lab, fr, fn in sm["sounds"]}
    z = np.load(OUT / "step1_clip.npz")
    fit_data = I.his_stretches(z, S7.SHAPE_OF, phase=0, ncyc=6)
    test_data = I.his_stretches(z, S7.SHAPE_OF, phase=3, ncyc=6)
    m_fit = I.Model(SC, template, fit_data, grain=None)
    m_test = I.Model(SC, template, test_data, grain=None)
    # the truth: pulses fitted to his clip on the fitting frames, the template's widths (+ detail)
    th = I.Theta()
    for lab in sorted(set(S7.SHAPE_OF.values())):
        th.shapes[lab] = dict(c=np.zeros(K_TRUE), velum=float(template[lab][0]["velum"]))
    for st in fit_data:
        th.stretches[st] = dict(Rd=1.0, gain=0.0)
    S7.fit_pulses(m_fit, th)
    rng = np.random.default_rng(100 + seed)
    if detail:
        for lab in th.shapes:
            th.shapes[lab]["c"] = rng.normal(0, 0.25, K_TRUE)
    for m, s in ((m_fit, 1), (m_test, 2)):
        P = m.predict(th)
        r = np.random.default_rng(1000 * s + seed)
        for st, d in m.data.items():
            i = 0
            for fr in d["frames"]:
                n = len(fr["level"]); fr["level"] = P[st][i:i + n] + r.normal(0, fr["sig"]); i += n
    return I, m_fit, m_test, th


def _job(args):
    detail, K = args
    os.environ.setdefault("OMP_NUM_THREADS", "1")
    import step7_multistart as MS
    t0 = time.time()
    I, m_fit, m_test, truth = _sets(detail)
    th0 = truth.copy()
    for lab in th0.shapes:
        th0.shapes[lab]["c"] = np.zeros(K)               # start from the template (no detail) at this grain
    names = I.param_names(th0)
    lo, hi = MS._vec_bounds(I, th0, names)
    obs = m_fit.observed(); order = list(m_fit.data)
    y = np.concatenate([obs[s][0] for s in order]); sig = np.concatenate([obs[s][1] for s in order])
    thf, sol, c0 = MS.fit_from(I, m_fit, th0, y, sig, th0, names, lo, hi, max_nfev=200)
    ot = m_test.observed(); ordt = list(m_test.data)
    yt = np.concatenate([ot[s][0] for s in ordt]); st_ = np.concatenate([ot[s][1] for s in ordt])
    Pt = m_test.predict(thf)
    rt = (np.concatenate([Pt[s] for s in ordt]) - yt) / st_
    Ptrue = m_test.predict(truth)
    rtt = (np.concatenate([Ptrue[s] for s in ordt]) - yt) / st_
    # how far the fitted widths are from the true ones, along the tube (dB rms over 40 sections)
    werr = {}
    for lab in truth.shapes:
        Bt = I.area_basis(40, K_TRUE); Bf = I.area_basis(40, K)
        werr[lab] = float(8.686 * np.sqrt(np.mean((Bf @ thf.shapes[lab]["c"] - Bt @ truth.shapes[lab]["c"]) ** 2)))
    return dict(detail=bool(detail), K=K, unknowns=len(names), fit_values=int(len(y)), test_values=int(len(yt)),
                chi2_fit=float(sol.fun @ sol.fun), chi2_test=float(rt @ rt), chi2_test_truth=float(rtt @ rtt),
                nfev=int(sol.nfev), seconds=round(time.time() - t0),
                size_pct=float(100 * (np.exp(thf.shared["scale"]) - 1)), width_err_db=werr)


def main(workers=4):
    import multiprocessing as mp
    for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
        os.environ[v] = "1"
    t0 = time.time(); rows = []
    tasks = [(d, K) for d in (True, False) for K in KS]
    with mp.get_context("spawn").Pool(workers) as p:
        for r in p.imap_unordered(_job, tasks):
            rows.append(r)
            print(f"{time.time() - t0:.0f} s  detail {r['detail']} K {r['K']}: fit chi2 {r['chi2_fit']:.0f} "
                  f"({r['fit_values']} values, {r['unknowns']} unknowns); held-back chi2 {r['chi2_test']:.0f} "
                  f"(the truth's {r['chi2_test_truth']:.0f}); size {r['size_pct']:+.2f} %", flush=True)
            json.dump(dict(K_true=K_TRUE, rows=sorted(rows, key=lambda q: (not q["detail"], q["K"]))),
                      open(OUT / "step7_grain.json", "w"), indent=1, ensure_ascii=False)


if __name__ == "__main__":
    main()
