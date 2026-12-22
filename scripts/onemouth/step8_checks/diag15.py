"""With his folds' unsteadiness (the 64-point folds, the jet's turbulent push limited to its range fc, and the
engine's aspiration source), how sharply do the averaged upper harmonics still depend on the fold settings?
Frame 3 of his ũ (266.6 Hz), the fake's true shape and folds; fold size moved 0, ±2, ±4, ±8 %. The radiated sound's
3-cycle frames (each with its own gain), averaged in dB over ~250 frames; misfit of each size against size 0, with his
widened bars, and with each bar raised to the candidate's own frame spread where that is larger.
    python diag15.py <workers>"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np
sys.path.insert(0, '/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0, '/home/user/VoiceClone')

SETTINGS = [(0.0, None, None), (0.3, 2000, None), (0.3, 500, None), (1.0, 2000, None), (0.3, 2000, -25.0)]
GRID = os.environ.get("DIAG15_GRID", "64")   # "16": the ledger's 16-point folds, the same method
SIZES = (0, -2, 2, -4, 4, -8, 8)


def job(args):
    (turbf, fc, asp), m = args
    import step8_folds as S
    import step8_irregular as R
    import step7_folds_fisher as FF
    model, thx, F, stiff0 = R.mouth("fake")
    fs = S.FS_JUDGE
    fr = model.data["6"]["frames"][3]; f0t = float(fr["f0"])
    kern = S.kernels(model, thx, "6_ũ", fs)
    F = F.copy(); F[0] += 0.01 * m
    s_f = float(np.exp(F[0])); M = S.scale_folds(R.load_k64() if GRID == "64" else S.folds_base(), s_f)
    ps, zeta, dx0 = S.PS0 * np.exp(F[1]), float(np.exp(F[3])), float(F[2])
    r = S.frame_flow(M, kern, ps, stiff0 * s_f ** 2, zeta, dx0, None, f0t, 32, fs)
    U, _, A = R.run(M, ps, kern, r["stiff"], 1.3, fs, zeta, dx0, turb=(turbf, fc, 1), area=True)
    i0 = int(0.3 * fs)
    p = R.radiate(U[i0:], fs, model, thx, "6_ũ", sr_out=int(fs))
    if asp is not None:
        p = p + R.aspiration(U[i0:], A[i0:], fs, model, thx, "6_ũ", asp, 8, sr_out=int(fs))
    mk = R.cycles(U[i0:], fs, f0t)       # the flow's cycles mark the radiated frames
    levels = []
    for i in range(0, len(mk) - 3):
        a, b = mk[i], mk[i + 3]
        f = 3 * fs / (b - a)
        amp = FF._amps(p[:b], fs, f, 30, tail=(b - a) / fs)
        levels.append(20 * np.log10(np.maximum(amp, 1e-30)))
    L = np.array(levels)
    return dict(setting=[turbf, fc, asp], m=m, frames=len(L), L=L.tolist())


if __name__ == "__main__":
    import multiprocessing as mp
    import step8_folds as S
    model, th = S._setup()
    snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
    fr = model.data["6"]["frames"][3]; kk = np.asarray(fr["k"]); f0t = float(fr["f0"])
    i3 = int(np.cumsum([0] + [len(f["k"]) for f in model.data["6"]["frames"]])[3])
    sig = np.asarray(snd.sig_w[i3:i3 + len(kk)])
    sets = SETTINGS if len(sys.argv) < 3 else [SETTINGS[int(i)] for i in sys.argv[2].split(",")]
    SETTINGS = sets
    with mp.get_context("spawn").Pool(int(sys.argv[1])) as pool:
        res = pool.map(job, [(s, m) for s in SETTINGS for m in SIZES], chunksize=1)
    f = kk * f0t
    bands = {"0-2k": (0, 2000), "2-4k": (2000, 4000), "4-8k": (4000, 8001)}
    out = {}
    for s in SETTINGS:
        R_ = {r["m"]: np.array(r["L"])[:, kk - 1] for r in res if tuple(r["setting"]) == s}
        w = 1 / sig ** 2
        mean = {m: np.mean(L - (L @ w / w.sum())[:, None], 0) for m, L in R_.items()}
        sd = {m: np.std(L - (L @ w / w.sum())[:, None], 0) for m, L in R_.items()}
        row = {}
        for m in R_:
            d = mean[m] - mean[0]
            d = d - (d @ w) / w.sum()                       # the gain refitted
            bw = np.maximum(sig, sd[m])
            row[m] = {b: [round(float(np.sum((d[(f >= lo) & (f < hi)] / sig[(f >= lo) & (f < hi)]) ** 2)), 1),
                          round(float(np.sum((d[(f >= lo) & (f < hi)] / bw[(f >= lo) & (f < hi)]) ** 2)), 1)]
                      for b, (lo, hi) in bands.items()}
        spread = {b: round(float(np.median(sd[0][(f >= lo) & (f < hi)])), 2) for b, (lo, hi) in bands.items()}
        out[str(s)] = dict(misfit=row, spread_db=spread, frames=len(R_[0]))
        print("RESULT", s, "spread", spread, "| misfit vs size 0 [his bars, bars raised to its spread]:", row, flush=True)
    json.dump(dict(k=kk.tolist(), f0=f0t, sig=sig.tolist(), out=out),
              open(f"/home/user/VoiceClone/out/onemouth/diag15_k{GRID}.json", "w"), indent=1)
