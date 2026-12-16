"""One mouth Step 4.2: the full pass (prince_voice/onemouth/hybrid.py) checked, and run on his whole anatomy.

check: the same folds (his r1, r2, r3 settings from Step 3a, no turbulent push) on the same plain tubes (windpipe
       6 cm x 0.33 cm2 with lungs reflecting -0.5; tube 9 cm x 0.5 cm2 radiating from the lips; a flat loss of
       0.9995 per 0.198 cm slice), once on the fold simulator's own Kelly-Lochbaum lines (folds.simulate) and once
       on the calculator's exact lines through their reflection kernels (hybrid.simulate). Two independent
       solutions of one physics: they should agree within his error bars.
full:  r2 folds on his stopped model's ũ with the ledger's whole anatomy (two-passage nose, sinuses and chambers,
       cheek pocket, walls, the airway tree, the sphere head), 160 slices.

    python scripts/onemouth/step4_full.py check -> analysis/onemouth/step4_full_check.json
    python scripts/onemouth/step4_full.py full  -> analysis/onemouth/step4_full_his.json
"""
import json
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import calc as K  # noqa: E402
from prince_voice.onemouth import folds as F  # noqa: E402
from prince_voice.onemouth import hybrid as H  # noqa: E402
import step3a_folds as S  # noqa: E402
import step3a_vs_r5 as VR  # noqa: E402

OUT = ROOT / "analysis/onemouth"
AN = OUT


def _j(o):
    if isinstance(o, np.generic):
        return o.item()
    raise TypeError(type(o))


def plain_tract(alpha=0.9995, r_lung=-0.5, sub_len=6.0, sub_area=0.33, sup_len=9.0, sup_area=0.5):
    dx = F.C / F.FS
    a = -np.log(alpha) / dx
    nsup, nsub = len(F.tube(sup_len, sup_area)), len(F.tube(sub_len, sub_area))
    sup = K.Pipe(np.full(nsup, sup_area), np.full(nsup, dx), wall=None, loss="none", visc=False, atten=a,
                 end="radiate", name="lips")
    Zs = K.RHO * K.C / sub_area
    sub = K.Pipe(np.full(nsub, sub_area), np.full(nsub, dx), wall=None, loss="none", visc=False, atten=a,
                 end="load", load=Zs * (1 + r_lung) / (1 - r_lung), name="lungs")
    return K.Tract(sup, np.array([100.0]), sub=sub, head=dict(kind="baffle"))


def check():
    d0 = json.loads((AN / "step3a_optimise.json").read_text())
    t0 = time.time()
    kern = H.kernels(plain_tract())
    tk = time.time() - t0
    out = dict(kernels=dict(seconds=round(tk, 2), n_up=len(kern["ru"]), n_down=len(kern["rd"]), n_lung=len(kern["tl"])),
               folds={})
    for fold in ("r1", "r2", "r3"):
        d = d0[f"{fold}_his"]["settings"]
        p, flow = S.settings(fold, d); p["turbf"] = 0.0
        t0 = time.time()
        kl = F.simulate(S.RUNGS[fold], p, d["ps"], dur=0.35, flow=flow, tubes=(F.tube(6.0, 0.33), F.tube(9.0, 0.5)),
                        r_lung=-0.5)
        t1 = time.time()
        hy = H.simulate(S.RUNGS[fold], p, d["ps"], kern, dur=0.35, flow=flow)
        t2 = time.time()
        a, b = VR.harm(kl), VR.harm(hy)
        c = VR.compare(hy, kl) if False else VR.compare(b, a)
        tail = int(0.12 * F.FS)
        ua, ub = kl["U"][-tail:], hy["U"][-tail:]
        row = dict(compare=c, f0_KL=None if a is None else round(a["f0"], 2), f0_hybrid=None if b is None else round(b["f0"], 2),
                   mean_flow_KL=round(float(ua.mean()), 3), mean_flow_hybrid=round(float(ub.mean()), 3),
                   peak_flow_KL=round(float(ua.max()), 3), peak_flow_hybrid=round(float(ub.max()), 3),
                   seconds_KL=round(t1 - t0, 2), seconds_hybrid=round(t2 - t1, 2))
        out["folds"][fold] = row
        print(fold, json.dumps(row, default=_j), flush=True)
    # r5, the ledger's folds (Step 3c's settings: cover08, 4000 dyn/cm2, zeta 0.06, stiffness x0.25, rest gap +0.016)
    import step3a_r5 as R5
    from prince_voice.onemouth import folds3d as F3
    M = R5.load("cover08")
    t0 = time.time()
    kl = F3.run(M, 4000.0, dur=0.35, zeta=0.06, stiff_scale=0.25, dx0=0.016, tubes=(F.tube(6.0, 0.33), F.tube(9.0, 0.5)),
                r_lung=-0.5)
    t1 = time.time()
    hy = H.simulate3d(M, 4000.0, kern, dur=0.35, zeta=0.06, stiff_scale=0.25, dx0=0.016)
    t2 = time.time()
    a, b = VR.harm(kl), VR.harm(hy)
    tail = int(0.12 * F.FS)
    row = dict(compare=VR.compare(b, a), f0_KL=None if a is None else round(a["f0"], 2),
               f0_hybrid=None if b is None else round(b["f0"], 2), mean_flow_KL=round(float(kl["U"][-tail:].mean()), 3),
               mean_flow_hybrid=round(float(hy["U"][-tail:].mean()), 3), seconds_KL=round(t1 - t0, 2),
               seconds_hybrid=round(t2 - t1, 2))
    out["folds"]["r5"] = row
    print("r5", json.dumps(row, default=_j), flush=True)
    out["note"] = ("r3 at these settings is unsettled in the fold simulator itself: x1.0001 on the lungs' push moves "
                   "its harmonics up to 3.2 bars, and 0.35 s against 0.5 s up to 2.4 bars")
    (OUT / "step4_full_check.json").write_text(json.dumps(out, indent=1, default=_j))



def full():
    """r5 (cover08, Step 3c's settings) on his stopped model's u~ with the ledger's whole anatomy, 160 slices, against
    the same folds on the plain tubes of the check: how much his anatomy changes the pulse and the sound."""
    import step4_calc as SC
    import step3a_r5 as R5
    sm = SC.stopped_model()
    _, fr, fn = sm["sounds"][6]
    M = R5.load("cover08")
    out = {}
    for lab, tract in (("plain_tubes", plain_tract()),
                       ("his_anatomy_u", SC.from_engine(fr, fn, np.array([100.0]), grain=4))):
        t0 = time.time()
        kern = H.kernels(tract, n=1 << 15)
        tk = time.time() - t0
        tails = {k: float(np.sum(kern[k][-200:] ** 2) / max(np.sum(kern[k] ** 2), 1e-300)) for k in ("ru", "rd", "tl")}
        t0 = time.time()
        r = H.simulate3d(M, 4000.0, kern, dur=0.35, zeta=0.06, stiff_scale=0.25, dx0=0.016)
        ts = time.time() - t0
        h = VR.harm(r)
        m = F.measures(r)
        out[lab] = dict(kernel_seconds=round(tk, 2), sim_seconds=round(ts, 2),
                        kernel_lengths={k: len(kern[k]) for k in ("ru", "rd", "tl")},
                        kernel_last200_energy_share=tails,
                        f0=None if h is None else round(h["f0"], 2),
                        H1_H2_dB=None if h is None else round(float(-h["dB"][1]), 2),
                        measures={k: (round(float(v), 4) if isinstance(v, (int, float, np.floating)) else v)
                                  for k, v in m.items() if not isinstance(v, (list, np.ndarray, dict))},
                        harmonics_dB=None if h is None else [round(float(x), 2) for x in h["dB"][:20]])
        out[lab]["_h"] = h
        print(lab, json.dumps({k: v for k, v in out[lab].items() if k != "_h"}, default=_j)[:600], flush=True)
    a, b = out["plain_tubes"].pop("_h"), out["his_anatomy_u"].pop("_h")
    out["his_anatomy_vs_plain"] = VR.compare(b, a)
    print(out["his_anatomy_vs_plain"])
    (OUT / "step4_full_his.json").write_text(json.dumps(out, indent=1, default=_j))


if __name__ == "__main__":
    globals()[sys.argv[1]]()
