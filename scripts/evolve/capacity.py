"""Can this anatomy make his vowels at all? (The Branched Bnuy's diagnosis for his mouth family, 12-15.)

The first scan (branch_1_scan.json) moved each anatomy knob with his way of saying it held fixed: nearly every change
made the mouth family worse in BOTH directions, which is what a tuned mouth does (its movements fit today's anatomy),
so it says little about what a changed anatomy could do once he re-learns to say it. This asks the question directly:
for an anatomy, re-fit each vowel's shape (all of his mouth controls, the nose shut) so that its resonances come as
close as they can to his F1-F3 (his clip's, the identity's targets: each vowel and the r at its start, middle and end).
What is left is this anatomy's CAPACITY for his vowels, in the mouth family's units (rms % / 5).

The resonances are the tube's own (chain matrices from the folds to the lips with wall and air losses, his cheek space
as a side resonator), not the rendered sound's: so it also tells whether the rendered sound's formants (Burg, on the
render) agree with what the tube does (if they don't, the stuck family is the spectrum or the tracker, not the shape).
"""
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from prince_voice.mouth import _section_matrices, _radiation, RHO, C   # noqa: E402

FQ = np.arange(100.0, 8000.0, 10.0)
W = 2 * np.pi * FQ
CTRL = ("jaw", "body", "front", "tip", "root", "lips", "round", "larynx", "folds", "sides")
LO = dict(jaw=0, body=-1, front=0, tip=0, root=-1, lips=0, round=0, larynx=0, folds=0, sides=0)
HI = dict(jaw=1, body=1, front=1, tip=1, root=1, lips=1, round=1, larynx=1, folds=1, sides=1)


def response(fr, cheek=None):
    """|U_lips / U_folds| over FQ for an engine frame (40 sections), the velum shut; cheek = (section, opening cm2,
    neck cm, volume cm3) as a side resonator."""
    a, l = np.maximum(fr["areas"], 1e-4), fr["lengths"]
    A, B, Cm, D = _section_matrices(a, l, W)
    K = np.zeros((2, 2, len(W)), complex); K[0, 0] = K[1, 1] = 1
    for s in range(len(a)):
        if cheek is not None and s == cheek[0]:
            M = RHO * cheek[2] / cheek[1]; Cc = cheek[3] / (RHO * C ** 2)
            Y = 1.0 / (1j * W * M + 1.0 / (1j * W * Cc) + 50.0 / cheek[1])
            K = np.einsum("ijf,jkf->ikf", K, np.array([[np.ones_like(Y), np.zeros_like(Y)], [Y, np.ones_like(Y)]]))
        K = np.einsum("ijf,jkf->ikf", K, np.array([[A[s], B[s]], [Cm[s], D[s]]]))
    Zl = _radiation(a[-1], W)
    return np.abs(1.0 / (K[1, 0] * Zl + K[1, 1]))


def peaks(h, n=3):
    lh = np.log(h + 1e-30)
    i = np.where((lh[1:-1] > lh[:-2]) & (lh[1:-1] >= lh[2:]))[0] + 1
    f = list(FQ[i][:n])
    return np.array(f + [np.nan] * (n - len(f)))


def err(f, his):
    r = 100 * np.log(np.where(np.isfinite(f), f, 1.0) / his)
    r = np.where(np.isfinite(f), r, 30.0)
    return np.clip(r, -60, 60)


def fit_point(B, D, his, start, cheek, evals=360, seed=0):
    """Re-fit one vowel point's shape to his F1-F3: (best error vector, best controls)."""
    import cma
    lo = np.array([LO[k] for k in CTRL], float); hi = np.array([HI[k] for k in CTRL], float)
    x0 = np.clip((np.array([start[k] for k in CTRL]) - lo) / (hi - lo), 0.02, 0.98)

    def f(x):
        v = dict(zip(CTRL, lo + np.clip(x, 0, 1) * (hi - lo)))
        fr = B.frame(B.P3(velum=0.0, **v), D.PARTS)
        if fr["areas"][16:].min() < 0.005:          # a vowel keeps the mouth open
            return 1e3
        return float(np.sqrt(np.mean(err(peaks(response(fr, cheek)), his) ** 2)))
    best = (f(x0), x0)
    es = cma.CMAEvolutionStrategy(x0, 0.15, {"bounds": [0, 1], "popsize": 12, "verbose": -9, "seed": 1 + seed,
                                             "maxfevals": evals})
    while not es.stop():
        X = es.ask(); F = [f(x) for x in X]; es.tell(X, F)
        k = int(np.argmin(F))
        if F[k] < best[0]:
            best = (F[k], np.array(X[k]))
    v = dict(zip(CTRL, lo + best[1] * (hi - lo)))
    fr = B.frame(B.P3(velum=0.0, **v), D.PARTS)
    return err(peaks(response(fr, cheek)), his), v


def capacity(B, D, P, his_form, starts, evals=360):
    """This anatomy's capacity for his vowels: rms of the re-fitted errors over every point / 5 (the mouth family's
    units); and each point's errors (%)."""
    cheek = (28, P.P4.FIXED["cheek_open"], 0.2, P.P4.FIXED["cheek_vol"]) if P.P4.FIXED["cheek_vol"] > 1e-3 else None
    E = [fit_point(B, D, his_form[i], starts[i], cheek, evals, seed=i)[0] for i in range(len(his_form))]
    E = np.array(E)
    return float(np.sqrt(np.mean(E ** 2))) / 5.0, E


def as_is(B, D, P, his_form, shapes):
    """The tube's own resonances for the given shapes, unfitted: (rms / 5, errors %, resonances Hz)."""
    cheek = (28, P.P4.FIXED["cheek_open"], 0.2, P.P4.FIXED["cheek_vol"]) if P.P4.FIXED["cheek_vol"] > 1e-3 else None
    F = np.array([peaks(response(B.frame(B.P3(**{k: s[k] for k in s if k in B.P3.__dataclass_fields__}), D.PARTS), cheek)) for s in shapes])
    E = np.array([err(f, h) for f, h in zip(F, his_form)])
    return float(np.sqrt(np.mean(E ** 2))) / 5.0, E, F
