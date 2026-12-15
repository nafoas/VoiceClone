"""Why he is squeaky (Da Boss 12-15: "it's like I'm hearing a squeaky door opening and the phonemes are an audio illusion
... Could you help figure out why?"). An isolating A/B, diagnosis only: nothing here is adopted.

The main mouth's best articulation, rendered three ways; only his folds' input differs:
  A  as evolved
  B  his folds closing crisply: "soft" (the blur of their closing, 0 .. 1.5 ms) set to 0 in every sound
  D  as B, with his buzz's top (above 5 kHz; HIS_BUZZ §2: "not his", the recovery's) removed before it enters his folds
Prints each one's identity families, per-sound spectrogram dB and energy share per band (his clip's beside them);
WAV=path writes his clip | A | B | D (each at his loudness); PNG=path draws their spectrograms.
Run from the repo root: python scripts/evolve/squeak_ab.py
"""
import json, os, pickle, sys
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, sosfiltfilt, spectrogram, welch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/evolve"))
import branch as B     # noqa: E402
import evolve1 as E    # noqa: E402
import evolve2 as E2   # noqa: E402

BANDS = [(0, 400), (400, 800), (800, 1500), (1500, 3000), (3000, 5000), (5000, 8000), (8000, 16000)]


def share(s, fs=48000):
    f, P = welch(s, fs, nperseg=4096)
    return [round(float(10 * np.log10(P[(f >= lo) & (f < hi)].sum() / P.sum())), 1) for lo, hi in BANDS]


def main():
    B._init(); J = B._W["J"]; M = E._load()
    S = pickle.load(open(ROOT / "out/evolve/phrase1id_es.pkl", "rb")); x = np.array(S["best"][1])
    print(f"the main mouth's best: generation {S['gen']}, total {S['best'][0]:.3f}", flush=True)
    base = E2.at_fn(x)

    def soft0(t):
        v = dict(base(t)); v["soft"] = 0.0; return v

    raw0 = M["raw"].copy(); ys = {}
    ys["A"] = E.render_at(base)
    ys["B"] = E.render_at(soft0)
    M["raw"] = sosfiltfilt(butter(6, 5000, fs=M["B"].SR, output="sos"), raw0)
    ys["D"] = E.render_at(soft0)
    M["raw"] = raw0
    X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
    a, b = int(E.WIN[0] * 48000), int(E.WIN[1] * 48000)
    res = dict(gen=S["gen"], his=dict(bands=share(X[a:b])),
               his_buzz=dict(opening=share(raw0 - raw0.mean(), M["B"].SR), kick=share(np.diff(raw0), M["B"].SR)))
    for k, y in ys.items():
        m = J.measure(y); o = J.compare(y, m)
        res[k] = dict(total=round(o["score"], 3), families={q: round(w, 2) for q, w in o["families"].items()},
                      bands=share(y[a:b]), sounds=[d for _, d, _ in J.per_sound(y, m)])
        np.save(E.OUT / f"squeak_{k}.npy", y)
    print(json.dumps(res, ensure_ascii=False, indent=1))
    json.dump(res, open(E.OUT / "squeak_ab.json", "w"), ensure_ascii=False, indent=1)
    if os.environ.get("WAV"):
        B.listening3([ys["A"], ys["B"], ys["D"]], os.environ["WAV"]); print("wrote", os.environ["WAV"])
    if os.environ.get("PNG"):
        import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
        rows = [("His clip", X[a:b]), ("A: as evolved (squeaky)", ys["A"][a:b]),
                ("B: his folds closing crisply", ys["B"][a:b]), ("D: crisp, his buzz's top (>5 kHz) removed", ys["D"][a:b])]
        fig, ax = plt.subplots(len(rows), 1, figsize=(11, 12), dpi=100, sharex=True)
        for i, (name, s) in enumerate(rows):
            f, t, P = spectrogram(s, 48000, nperseg=256, noverlap=208, window="hann")
            L = 10 * np.log10(P + 1e-14); L -= np.percentile(L, 99.5)
            ax[i].pcolormesh(t + E.WIN[0], f / 1000, L, vmin=-60, vmax=0, cmap="magma", shading="auto")
            ax[i].set_ylim(0, 12); ax[i].set_ylabel("kHz"); ax[i].set_title(name, loc="left", fontsize=11)
            ax[i].axhspan(0.8, 5, xmin=0, xmax=0.012, color="#4cc9f0")
            for lab, s0, _ in E.SOUNDS:
                ax[i].axvline(s0, color="w", lw=0.4, alpha=0.4); ax[i].text(s0 + 0.004, 11.0, lab, color="w", fontsize=10)
        ax[-1].set_xlabel("seconds (blue tick: 0.8-5 kHz, where vowels and consonants live)")
        plt.tight_layout(); plt.savefig(os.environ["PNG"]); print("wrote", os.environ["PNG"])


if __name__ == "__main__":
    main()
