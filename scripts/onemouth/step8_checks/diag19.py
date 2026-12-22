"""64-point folds, the fake's truth anatomy: where does the inner search lose the way?
  A: the true folds held, the template's shape: the alternation (flow on the shape, then the shape with the flow held)
  B: the true folds held, the template's shape: downhill on the shape with every slope from the full pass itself
     (the folds' answer to the tube's change included)
  C: the ledger's folds, the template's shape: downhill on folds and shape together, every slope from the full pass
All at 88.2 kHz on all values (widened bars). The truth itself scores 75.6.
    python diag19.py A|B|C"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json, copy, time
import numpy as np
sys.path.insert(0, '/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0, '/home/user/VoiceClone')
import step8_folds as S

mode = sys.argv[1]
fake = S.make_fake()
model, th = S._setup()
model = copy.copy(model); model.data = copy.deepcopy(model.data)
i = 0
for fr in model.data[S.ST]["frames"]:
    n = len(fr["k"]); fr["level"] = fake["y"][i:i + n]; i += n
snd = S.Sound(model, th, S.ST, S.widened(model, S.ST), S.stiff_start(model, S.ST))
x0 = np.r_[np.zeros(8), th.shapes["6_ũ"]["velum"]]
t0 = time.time()
log = lambda s: print(f"{time.time() - t0:6.0f}s {s}", flush=True)


def point(F, x, start=None):
    r = snd.flow(x, F, keep=False, start=start)
    if r is None:
        return None
    res, g = snd.resid(r[0], x)
    return dict(F=np.array(F, float), x=np.array(x, float), chi2=float(res @ res), res=res, L=r[0], states=r[1])


def full_lm(cur, free_F, iters):
    """Levenberg-Marquardt, every slope by the full pass (one-sided, warm from the current point)."""
    idx = ([0, 1, 2, 3] if free_F else []) + list(range(4, 13))
    steps = np.r_[S.F_STEP_FINE, np.full(8, 0.03), 0.02]
    lo = np.r_[S.F_LO, S.X_LO]; hi = np.r_[S.F_HI, S.X_HI]
    lam = 1.0; need = True
    for it in range(iters):
        z0 = np.r_[cur["F"], cur["x"]]
        if need:
            J = np.zeros((len(cur["res"]), len(idx)))
            for c, j in enumerate(idx):
                z = z0.copy(); h = steps[j] if z[j] + steps[j] <= hi[j] else -steps[j]
                z[j] += h
                p = point(z[:4], z[4:], cur["states"])
                J[:, c] = 0.0 if p is None else (p["res"] - cur["res"]) / h
            D = steps[idx] * 3
            Js = J * D
            g = Js.T @ cur["res"]; A = Js.T @ Js
            need = False
        stp = -np.linalg.solve(A + lam * np.diag(np.maximum(np.diag(A), 1e-9)), g) * D
        z = z0.copy(); z[idx] += stp; z = np.clip(z, lo, hi)
        p = point(z[:4], z[4:], cur["states"])
        c = np.inf if p is None else p["chi2"]
        log(f"LM {it}: lam {lam:.2g} try {c:.1f} (now {cur['chi2']:.1f}) F {np.round(z[:4], 3).tolist()}")
        if c < cur["chi2"]:
            cur = p; lam = max(lam / 3, 1e-3); need = True
        else:
            lam *= 4
            if lam > 1e4:
                break
    return cur


if mode == "A":
    b = snd.at_folds(fake["F_true"], x0, alternations=8)
    log(f"RESULT A alternation history {b['hist']} best {b['chi2']:.1f}")
    out = dict(hist=b["hist"], best=b["chi2"], x=b["x"].tolist())
elif mode == "B":
    cur = point(fake["F_true"], x0); log(f"start {cur['chi2']:.1f}")
    cur = full_lm(cur, False, 10)
    log(f"RESULT B full-slope downhill on the shape: {cur['chi2']:.1f}")
    out = dict(best=cur["chi2"], x=cur["x"].tolist())
else:
    cur = point(S.F_LEDGER, x0); log(f"start {cur['chi2']:.1f}")
    cur = full_lm(cur, True, 12)
    log(f"RESULT C full-slope downhill on folds and shape: {cur['chi2']:.1f} F {np.round(cur['F'], 3).tolist()}")
    out = dict(best=cur["chi2"], x=cur["x"].tolist(), F=cur["F"].tolist())
json.dump(out, open(f"/home/user/VoiceClone/out/onemouth/diag19_{mode}.json", "w"))
