"""The proof heard (Da Boss 01-01: "I meant, the closest one to the fake bun"): the three fake buns he heard
(reference/archive/mold2_fake_buns.wav), each followed by the mouth the new gel (gv1) gives for it, then the old
kind's (go1), each rendered the same way as its fake (level 2, the fake's own render and chain seeds, heard through
his chain). A gel's mouth is its most likely of 4,000 samples given the fake's sound. The fold shape is not in the
gels (level 2 draws it from the library), so the answers carry D7's, as the first pilot did for his ũ; the fake keeps
its own. Checked against the fake: the texture measures (RMS in the full bars, over the used ones), the long-term
spectrum (RMS in dB, 200 Hz-8 kHz) and the pitch.

    MOLD_TEXBAR=full MOLD_HIGH=1 MOLD_BREATH=onset,jet,open MOLD_MOVE=pbend,tbend \\
        python scripts/onemouth/mold2_fakebun_answer.py make gv1 go1
"""
import json
import os
import sys
import zlib
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402

FAKES = [("b00007.npz", 0), ("b00014.npz", 5), ("b00021.npz", 0)]
TAG, SEED = "p2r1", 21
OUT = ROOT / "analysis/onemouth"


def heard(theta, batch_i, j, n_in_batch):
    """The sound as the round made and heard it (its render seed and the batch's chain seed)."""
    import mold_gel as G
    seeds = [SEED * 1000003 + batch_i * 97 + q for q in range(n_in_batch)]
    tb = B.Tube(np.asarray(theta[B.I_TUBE], float), 2)
    p, t_a, _ = B.render(tb, np.asarray(theta, float), seed=int(seeds[j]))
    if p is None:
        return None
    hs = [None] * n_in_batch; hs[j] = p
    return G.chain(hs, t_a, seed=int(seeds[0]) + 99991)[j]


def describe(y):
    import mold_texture as T
    import mold_views as MV
    import mold_gel as G
    from scipy import signal
    tex = T.measure(y)[1]
    f, P = signal.welch(y, 48000, nperseg=2048)
    m = (f >= 200) & (f <= 8000)
    v = MV.views(y)
    f0 = None if v is None else float(1.0 / (v["levels"][-3] * 4e-3))
    return dict(tex=tex, ltas=10 * np.log10(P[m] + 1e-30), f0=f0)


def compare(a, b, bar, use):
    g = (a["tex"] - b["tex"]) / bar
    d = a["ltas"] - b["ltas"]
    return dict(texture_bars=float(np.sqrt(np.nanmean(g[use] ** 2))),
                spectrum_db=float(np.sqrt(np.mean((d - d.mean()) ** 2))),
                pitch_ratio=(None if a["f0"] is None or b["f0"] is None else float(a["f0"] / b["f0"])))


def answer(gel, z_i):
    import mold_gelv as GV
    import mold_train as TR
    torch = TR._torch()
    g = GV.load(gel)
    xo = torch.tensor(z_i, dtype=torch.float32)
    s = g["post"].sample((4000,), x=xo, show_progress_bars=False)
    lp = g["post"].log_prob(s, x=xo, norm_posterior=False).numpy()
    return g, s.numpy()[int(np.argmax(lp))]


def make(gv="gv1", go="go1"):
    import soundfile as sf
    import mold_capacity as CAP
    import mold_gelv as GV
    import mold_views as MV
    import mold_texture as T
    _, bar, use = CAP._his()
    d7 = B.d7_theta()
    gap = np.zeros(int(0.5 * 48000))
    pieces, names, res = [], [], []
    for fname, j in FAKES:
        z = np.load(B.SCR / TAG / fname)
        i = int(fname[1:6])
        theta = z["theta"][j]
        y_f = heard(theta, i, j, len(z["ok"]))
        v = MV.views(y_f)
        V = (MV.flat(v) if v is not None else GV.fill_views(z["x"][j:j + 1])[0])[None]
        X = z["x"][j:j + 1].astype(float)
        df = describe(y_f)
        row = dict(fake=f"{fname} #{j}", truth=dict(zip(B.NAMES, map(float, theta))), fake_pitch=df["f0"])
        pieces += [y_f]; names += [f"fake bun {fname} #{j}"]
        for gel in (gv, go):
            g = GV.load(gel)
            zi = GV.gel_input(g, V, X)[0]
            _, best = answer(gel, zi)
            th = theta.copy()
            th[:] = np.nan
            th[g["cols"]] = best
            th[B.I_FOLD] = d7[B.I_FOLD]
            y_a = heard(th, i, j, len(z["ok"]))
            if y_a is None:
                row[gel] = dict(silent=True, mouth=dict(zip(B.NAMES, map(float, th))))
                pieces.append(np.zeros(int(0.12 * 48000))); names.append(f"{gel}'s answer (silent)")
                continue
            c = compare(describe(y_a), df, bar, use)
            row[gel] = dict(mouth=dict(zip(B.NAMES, map(float, th))), **c,
                            number_error={B.NAMES[c_]: float(th[c_] - theta[c_]) for c_ in g["cols"]})
            pieces.append(y_a); names.append(f"{gel}'s answer ({'new eyes' if gel == gv else 'old kind'})")
            print(fname, j, gel, json.dumps(c), flush=True)
        res.append(row)
    y = np.concatenate([np.r_[np.asarray(q, float) / (np.max(np.abs(q)) + 1e-12) * 0.5, gap] for q in pieces])
    fn = ROOT / "reference/archive/mold2_fakebun_answers.wav"
    sf.write(fn, y.astype(np.float32), 48000, subtype="PCM_16")
    out = dict(gels=[gv, go], order=names, fakes=res, file=str(fn.relative_to(ROOT)))
    (OUT / "mold2_fakebun_answers.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(dict(order=names), indent=1), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
