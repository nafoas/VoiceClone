"""Does his folds' unsteadiness move the averaged harmonics? The same mouth and folds, steady and with the turbulent
push (and the breath noise): the averaged levels (3-cycle frames of the radiated sound, each frame's gain refitted,
averaged in dB) against the steady folds' own levels, in his widened bars over frame 3's values. Two mouths (the
fake's, the template's with the ledger's folds), 64-point folds, 176.4 kHz, frame 3's pitch.
    python diag16.py <workers>"""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[k] = "1"
import sys, json
import numpy as np
sys.path.insert(0, '/home/user/VoiceClone/scripts/onemouth'); sys.path.insert(0, '/home/user/VoiceClone')

SETTINGS = [(0.3, 2000, None), (0.3, 500, None), (1.0, 2000, None), (0.3, 2000, -25.0), (0.3, 500, -25.0)]


def levels(which, setting, steady_from=None):
    import step8_folds as S
    import step8_irregular as R
    import step7_folds_fisher as FF
    turbf, fc, asp = setting
    model, thx, F, stiff0 = R.mouth(which)
    fs = S.FS_JUDGE
    fr = model.data["6"]["frames"][3]; f0t = float(fr["f0"])
    kern = S.kernels(model, thx, "6_ũ", fs)
    s_f = float(np.exp(F[0])); M = S.scale_folds(R.load_k64(), s_f)
    ps, zeta, dx0 = S.PS0 * np.exp(F[1]), float(np.exp(F[3])), float(F[2])
    r = S.frame_flow(M, kern, ps, stiff0 * s_f ** 2, zeta, dx0, None, f0t, 32, fs)
    U, _, A = R.run(M, ps, kern, r["stiff"], 1.3, fs, zeta, dx0, turb=(turbf, fc, 1), area=True)
    i0 = int(0.3 * fs)
    p = R.radiate(U[i0:], fs, model, thx, "6_ũ", sr_out=int(fs))
    if asp is not None:
        p = p + R.aspiration(U[i0:], A[i0:], fs, model, thx, "6_ũ", asp, 8, sr_out=int(fs))
    mk = R.cycles(U[i0:], fs, f0t)
    L = []
    for i in range(0, len(mk) - 3):
        a, b = mk[i], mk[i + 3]
        amp = FF._amps(p[:b], fs, 3 * fs / (b - a), 30, tail=(b - a) / fs)
        L.append(20 * np.log10(np.maximum(amp, 1e-30)))
    return np.array(L)


def job(args):
    which, setting = args
    return dict(which=which, setting=list(setting), L=levels(which, setting).tolist())


if __name__ == "__main__":
    import multiprocessing as mp
    import step8_folds as S
    model, th = S._setup()
    snd = S.Sound(model, th, "6", S.widened(model, "6"), S.stiff_start(model, "6"))
    fr = model.data["6"]["frames"][3]; kk = np.asarray(fr["k"]); f0t = float(fr["f0"])
    i3 = int(np.cumsum([0] + [len(f["k"]) for f in model.data["6"]["frames"]])[3])
    sig = np.asarray(snd.sig_w[i3:i3 + len(kk)])
    tasks = [(w, s) for w in ("fake", "ledger") for s in [(0.0, None, None)] + SETTINGS]
    with mp.get_context("spawn").Pool(int(sys.argv[1])) as pool:
        res = pool.map(job, tasks, chunksize=1)
    f = kk * f0t; w = 1 / sig ** 2
    bands = {"0-2k": (0, 2000), "2-4k": (2000, 4000), "4-8k": (4000, 8001)}
    out = {}
    for which in ("fake", "ledger"):
        st = {tuple(r["setting"]): np.array(r["L"])[:, kk - 1] for r in res if r["which"] == which}
        mean = {s: np.mean(L - (L @ w / w.sum())[:, None], 0) for s, L in st.items()}
        sd = {s: np.std(L - (L @ w / w.sum())[:, None], 0) for s, L in st.items()}
        base = mean[(0.0, None, None)]
        for s in SETTINGS:
            d = mean[s] - base; d = d - (d @ w) / w.sum()
            bw = np.maximum(sig, sd[s])
            row = dict(chi2_his_bars=round(float(np.sum((d / sig) ** 2)), 1),
                       chi2_bars_raised=round(float(np.sum((d / bw) ** 2)), 1), n=len(d),
                       by_band={b: round(float(np.sum((d[(f >= lo) & (f < hi)] / sig[(f >= lo) & (f < hi)]) ** 2)), 1)
                                for b, (lo, hi) in bands.items()},
                       shift_db_by_band={b: round(float(np.mean(d[(f >= lo) & (f < hi)])), 2) for b, (lo, hi) in bands.items()},
                       spread_db_by_band={b: round(float(np.median(sd[s][(f >= lo) & (f < hi)])), 2) for b, (lo, hi) in bands.items()})
            out[f"{which} {s}"] = row
            print("RESULT", which, s, json.dumps(row), flush=True)
    json.dump(dict(k=kk.tolist(), f0=f0t, out=out), open("/home/user/VoiceClone/analysis/onemouth/step8_diag16.json", "w"), indent=1)
