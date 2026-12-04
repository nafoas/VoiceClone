"""Add one of his mouth's missing spaces under Da Boss's rule (ROADMAP "His mouth's missing spaces", 2026-12-02).

A space is tried at several sizes on the search's starting mouth (models/vowel_search.json). Every voiced sound is
scored as in the protected search (loudness as the ear hears it + pronunciation by the recogniser). A size is
allowed only if no sound (served or not) loses more than 50 % of what the served sounds gain together, no sound
falls below where it started (noise allowance as measured), and the total gets better. The best allowed size is
kept; if none is allowed, the space is not added (a finding).

    python scripts/build/space_trial.py sinus|fossa|... -> out/vtlmouth/space_<name>.json
"""
import json
import os
import sys

SPACE = sys.argv[1] if len(sys.argv) > 1 else None
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1"); os.environ.setdefault("HF_HUB_OFFLINE", "1")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.argv = sys.argv[:1]
import numpy as np  # noqa: E402

import anatomy_search as A  # noqa: E402

NASAL = ["n@0.05", "ã@0.15", "n@0.30", "m@0.52", "ũ@0.61", "n@0.73"]
EE = ["i@0.79", "iː@1.52", "iː@1.77", "iː@2.09"]
# name -> (sounds it serves, list of settings: dict of vtl_mouth.PHYS entries)
SPACES = {
    "sinus": (NASAL, [dict(sinus=s) for s in (0.15, 0.25, 0.35, 0.45, 0.55)]),   # his maxillary + conchal sinuses
    "fossa": (EE, [dict(fossa=(l, v)) for l in (0.6, 1.0, 1.4) for v in (0.05, 0.15, 0.3)]),   # piriform fossae
    # the space under his tongue (r-colouring): a pocket in front of the tongue tip's narrowing, opening as the tip lifts
    "sublingual": (["ɐ˞@0.38", "ɹ@0.47"], [dict(pockets=[dict(at=at, neck=nk, neck_len=0.2, volume=vol, open_by="tip", lo=0.5, hi=0.75)])
                                         for at in (36, 37) for nk in (0.02, 0.06) for vol in (0.05, 0.15, 0.3)]),
    # the same, tuned: the pocket's own resonance f = (c / 2 pi) sqrt(neck / (volume x neck length)) at 1.8 / 2.2 / 2.6 kHz
    # (his "ɐ˞" carries extra loudness at 2.0-2.3 kHz); a bun-sized cavity (0.3 cm3) and a larger, hybrid one (0.6 cm3)
    "sublingual_tuned": (["ɐ˞@0.38", "ɹ@0.47"], [dict(pockets=[dict(at=at, neck=(f / 5570.0) ** 2 * vol * 0.2, neck_len=0.2, volume=vol,
                                                                   open_by="tip", lo=0.5, hi=0.75)])
                                               for at in (35, 36, 37) for vol in (0.3, 0.6) for f in (1800.0, 2200.0, 2600.0)]),
    # rabbit-shaped sinuses: the maxillary sinus (2 compartments) and the conchal sinus, each a pocket on the nose;
    # neck for a resonance f: neck = (f / 5570)^2 x volume x neck length (neck 0.1 cm)
    "sinus_rabbit": (NASAL, [dict(sinuses=[((fm / 5570.0) ** 2 * vm * 0.1, 0.1, vm), ((fm / 5570.0) ** 2 * vm * 0.1, 0.1, vm),
                                           ((fc / 5570.0) ** 2 * vc * 0.1, 0.1, vc)])
                             for vm in (0.05, 0.15) for fm in (3000.0, 5500.0) for vc in (0.03, 0.08) for fc in (6000.0,)]),
    # his cheek spaces (the vestibule beside the cheek teeth; always open), for the "ee" cluster
    "cheek": (EE, [dict(pockets=[dict(at=at, neck=(f / 5570.0) ** 2 * vol * 0.2, neck_len=0.2, volume=vol)])
                   for at in (28, 31, 34) for vol in (0.1, 0.25) for f in (3500.0, 4500.0)]),
    # Hummy Bnuy: his nose as a rabbit's (Xi et al. 2016, NZW rabbit, scaled to his nose length): the breathing scrolls'
    # lining (x9.5 of a round tube: nose_loss 2.45), both lateral recesses (0.85 cm3, slit ostium 0.04 cm2), the olfactory
    # labyrinth (dead-end, volume not measured: 0.5 or 1.0 cm3)
    "rabbit_nose": (NASAL, [dict(nose_loss=2.45, sinuses=[[0.04, 0.1, 0.85], [0.04, 0.1, 0.85]]),
                            dict(nose_loss=2.45, sinuses=[[0.04, 0.1, 0.85], [0.04, 0.1, 0.85], [0.1, 0.2, 0.5]]),
                            dict(nose_loss=2.45, sinuses=[[0.04, 0.1, 0.85], [0.04, 0.1, 0.85], [0.1, 0.2, 1.0]]),
                            dict(sinuses=[[0.04, 0.1, 0.85], [0.04, 0.1, 0.85]])]),
    # robustness: the neighbourhood of a candidate size (a space counts only if sizes near it are allowed too)
    "fossa_near": (EE, [dict(fossa=(l, v)) for l, v in ((1.2, 0.25), (1.2, 0.35), (1.6, 0.25), (1.6, 0.35), (1.4, 0.22), (1.4, 0.4), (1.3, 0.3), (1.5, 0.3))]),
}


def run(setting):
    if not A._W:
        A.setup()
    import vtl_mouth as VM
    setting = dict(setting); ph = dict(A._W["ph0"])
    for k in ("nose_loss", "loss_q", "nostril", "flow_peak"):   # settings the render takes from the search's variables
        if k in setting:
            ph[k] = setting.pop(k)
    VM.PHYS.update(setting)
    u0 = A.encode(A._W["z0"], ph, A._W["size0"])
    return A.scores(u0)


CAP = 1.5   # Da Boss (2026-12-02): "ideally we get all of these without any sounds being 50 percent worse than they
#             were when we started": every sound <= 1.5 x its score at the start of the revamp (+ noise)


def start_scores():
    """Every sound's score at the start (scorecard 2: the baseline of 2026-12-04, models/scorecard2.json; scorecard 1:
    the start of the revamp, the protected search's starting mouth without spaces, cached)."""
    if A.SCORECARD == 2:
        return A.card2_start()
    path = "out/vtlmouth/S_start.json"
    if not os.path.exists(path):
        import vtl_mouth as VM
        keep = dict(VM.PHYS); VM.PHYS.update(sinus=None, fossa=None, pockets=[])
        S = A.scores(A.encode(A._W["z0"], A._W["ph0"], A._W["size0"])); VM.PHYS.clear(); VM.PHYS.update(keep)
        json.dump(S, open(path, "w"), indent=1, ensure_ascii=False)
    return json.load(open(path))


def judge_cap(S, S0, served, S_start):
    """The revamp's test: the served sounds and the total improve on the current mouth, and no sound ends more than
    50 % worse than at the start. Also reports Da Boss's per-change rule (no sound loses > half the served gain)."""
    d = {k: S0[k] - S[k] for k in S}
    gain = sum(d[k] for k in served); why = []
    for k in S:
        if S[k] > CAP * S_start[k] + A.eps(S_start[k], k):
            why.append(f"{k} {S[k] / S_start[k] * 100 - 100:+.0f}% vs its start")
    if gain <= 0:
        why.append(f"the served sounds do not gain ({gain:+.2f})")
    if sum(d.values()) <= 0:
        why.append(f"the total gets worse ({-sum(d.values()):+.2f})")
    if A.guard(S, S_start) > 0:
        why.append("the recogniser hears a sound worse than its allowance: " + ", ".join(
            k for k in S.pron if S.pron[k] - S_start.pron[k] > A.ALLOW.get(k, 0.5)))
    rule = all(max(0.0, -d[k] - A.eps(S0[k], k)) <= 0.5 * max(gain, 0.0) for k in S)
    return (not why), gain, sum(d.values()), why, rule


def judge(S, S0, served):
    d = {k: S0[k] - S[k] for k in S}
    gain = sum(d[k] for k in served)
    why = []
    for k in S:   # Da Boss's rule from the start (= the cumulative form of the floor, corrected 2026-12-02)
        if max(0.0, -d[k] - A.eps(S0[k], k)) > 0.5 * max(gain, 0.0):
            why.append(f"{k} loses {-d[k]:.2f} (> half the gain {0.5 * max(gain, 0):.2f})")
    if gain <= 0:
        why.append(f"the served sounds do not gain ({gain:+.2f})")
    if sum(d.values()) <= 0:
        why.append(f"the total gets worse ({-sum(d.values()):+.2f})")
    return (not why), gain, sum(d.values()), why


if __name__ == "__main__":
    from multiprocessing import Pool
    served, settings = SPACES[SPACE]
    A.setup()
    with Pool(4) as pool:
        R = pool.map(run, [dict()] + settings)   # the base: his mouth with the spaces accepted so far
    S0, res = R[0], []; S_start = start_scores()
    print(f"{SPACE}: serves {', '.join(served)}; current total {sum(S0.values()):.2f} (start of the revamp {sum(S_start.values()):.2f})")
    for st, S in zip(settings, R[1:]):
        if S is None:
            print(f"   {st}: unstable"); continue
        ok, gain, tot, why, rule = judge_cap(S, S0, served, S_start)
        why = why + ([] if rule else ["(per-change rule: no)"])
        res.append(dict(setting={k: v for k, v in st.items()}, allowed=ok, gain=round(gain, 3), total_gain=round(tot, 3),
                        why=why, changes={k: round(S0[k] - S[k], 3) for k in S}))
        print(f"   {st}: {'ALLOWED' if ok else 'refused'}  served gain {gain:+.2f}, total {tot:+.2f}" + ("" if ok else "  <- " + "; ".join(why[:3])))
        print("      per sound (+ = better): " + " ".join(f"{k} {S0[k] - S[k]:+.2f}" for k in S))
    allowed = [r for r in res if r["allowed"]]
    best = max(allowed, key=lambda r: r["total_gain"]) if allowed else None
    print("best allowed:", best["setting"] if best else "none: the space is not added")
    json.dump(dict(space=SPACE, served=served, S0=S0, trials=res, best=best), open(f"out/vtlmouth/space_{SPACE}.json", "w"), indent=1, ensure_ascii=False)
