"""Show how his voice is computed (Da Boss 12-15: "is there a physical model ... if there is any visual
representation, may I see it?"): his bun mouth's side view (prince_voice/bunmouth.py draws it from the same geometry
the sound is computed from), the tube the engine actually simulates (its 40 sections' areas, from his folds to his
lips, and the opening into his nose), and the spectrograms (his clip vs the evolution's best).

Writes docs/figures/how_his_mouth_works.png (a still: four moments) and out/evolve/mouth_slow.mp4 (his mouth saying
the phrase, 4x slower, silent, with a cursor on the spectrogram).
Run from the repo root: python scripts/evolve/show_mouth.py [TAG]   (TAG: phrase1id = evolution 2, the default)
"""
import pickle, subprocess, sys, tempfile
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/evolve"))
import evolve1 as E      # noqa: E402
import evolve2 as E2     # noqa: E402
from prince_voice.bunmouth import BunMouth, Pose, draw   # noqa: E402

TAG = sys.argv[1] if len(sys.argv) > 1 else "phrase1id"
INK, INK2 = "#191919", "#666666"
SERIES = ["#257de0", "#f47230", "#00b894", "#6a4ce2"]          # categorical slots (direct-labelled)
BLUES = LinearSegmentedColormap.from_list("blues", ["#ffffff", "#cce3fd", "#84b9f3", "#338ced", "#2370cd", "#0e3d7e"])
SR = 48000


def spec(ax, y, title, a=0.03, b=1.14):
    w = y[int(a * SR): int(b * SR)]; w = w / np.sqrt(np.mean(w ** 2) + 1e-20)
    n, hop = 1024, 240
    fr = np.lib.stride_tricks.sliding_window_view(w, n)[::hop] * np.hanning(n)
    S = 10 * np.log10(np.abs(np.fft.rfft(fr, axis=1)) ** 2 + 1e-10).T; f = np.fft.rfftfreq(n, 1 / SR)
    S = np.clip(S - S.max(), -70, 0)
    ax.imshow(S[f <= 8000], origin="lower", aspect="auto", cmap=BLUES, vmin=-70, vmax=0,
              extent=[a, a + fr.shape[0] * hop / SR, 0, 8])
    ax.set_ylabel("kHz", color=INK2, fontsize=8); ax.set_title(title, fontsize=9, color=INK, loc="left")
    ax.tick_params(colors=INK2, labelsize=7)
    for sp in ax.spines.values():
        sp.set_visible(False)
    for l, s, e in E.SOUNDS:
        ax.text((s + e) / 2, 7.4, l, ha="center", fontsize=8, color=INK)
        ax.axvline(s, color="#9c9c9c", lw=0.5, ls=":")


def main():
    S = pickle.load(open(ROOT / f"out/evolve/{TAG}_es.pkl", "rb")); x = S["best"][1]; gen = S["gen"]
    at = E2.at_fn(x) if TAG.endswith("id") else (lambda t, sd=E.decode(x): E.values_at(t, sd[0], E.schedule(sd[1])))
    M = E._load(); B, D = M["B"], M["D"]
    sys.path.insert(0, str(ROOT / "scripts/rebuild")); import bun3   # noqa: E402
    mouth = BunMouth(bun3.SIZE, neck_mm=bun3.NECK_MM, larcav=bun3.LARCAV)
    import soundfile as sf
    X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
    Y = np.load(ROOT / f"out/evolve/{TAG}_best.npy")

    def pose_at(t):
        v = at(t)
        return v, Pose(*[v[k] for k in ("jaw", "body", "front", "tip", "root", "lips", "round", "velum", "larynx")], 0.0)

    def tube_at(v):
        fr = B.frame(B.P3(**{k: v[k] for k in E.ART}), D.PARTS)
        L = fr["lengths"]; xs = np.cumsum(L) - L / 2
        return xs, fr["areas"], fr["velum"]

    # --- the still --------------------------------------------------------------------------------------------------
    moments = [(0.10, "n", "first n"), (0.23, "ã", "ã"), (0.565, "m", "m"), (0.89, "iː", "ee")]
    fig = plt.figure(figsize=(12, 10.5), facecolor="white")
    fig.suptitle(f"How his voice is computed: his bun mouth (evolution 2, best after generation {gen})",
                 fontsize=12, color=INK, x=0.02, ha="left", y=0.985)
    for i, (t, lab, name) in enumerate(moments):
        ax = fig.add_axes([0.01 + i * 0.245, 0.61, 0.24, 0.33])
        v, p = pose_at(t); draw(ax, mouth, p, "")
        ax.set_title(f"{name}  (t = {t:.2f} s)", fontsize=10, color=SERIES[i])
        ax.set_xlim(-30, 75); ax.set_ylim(-45, 60)
    ax = fig.add_axes([0.07, 0.38, 0.88, 0.18])
    for i, (t, lab, name) in enumerate(moments):
        v, _ = pose_at(t); xs, a, port = tube_at(v)
        ax.step(xs, a, where="mid", color=SERIES[i], lw=2)
        yl = 10 ** (0.2 - 0.45 * i)                       # labels stacked at the right, never on each other
        ax.plot([xs[-1] + 0.1, xs[-1] + 0.5], [yl, yl], color=SERIES[i], lw=2)
        ax.text(xs[-1] + 0.6, yl, f"{name}: nose opening {port:.3f} cm²", fontsize=8, color=INK, va="center")
    ax.set_yscale("log"); ax.set_ylim(1e-3, 3); ax.set_xlim(0, xs[-1] * 1.45)
    ax.set_xlabel("cm from his vocal folds to his lips", fontsize=8, color=INK2)
    ax.set_ylabel("area (cm²)", fontsize=8, color=INK2)
    ax.set_title("What the engine simulates: his mouth as 40 short tube sections (log scale; a seal is the floor)",
                 fontsize=9, color=INK, loc="left")
    ax.tick_params(colors=INK2, labelsize=7); ax.grid(axis="y", color="#e6e6e6", lw=0.6)
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    spec(fig.add_axes([0.07, 0.20, 0.88, 0.12]), X, "His clip (darker = louder)")
    spec(fig.add_axes([0.07, 0.03, 0.88, 0.12]), Y, f"His mouth, evolution 2 at generation {gen} (same scale)")
    out = ROOT / "docs/figures"; out.mkdir(parents=True, exist_ok=True)
    fig.savefig(out / "how_his_mouth_works.png", dpi=110); plt.close(fig)
    print(out / "how_his_mouth_works.png", flush=True)

    # --- the slow-motion film ---------------------------------------------------------------------------------------
    FPS, SLOW = 25, 4
    tt = np.arange(0.03, 1.14, 1 / (FPS * SLOW))
    tmp = Path(tempfile.mkdtemp())
    fig = plt.figure(figsize=(9, 7.2), facecolor="white")
    axm = fig.add_axes([0.0, 0.34, 0.55, 0.58]); axt = fig.add_axes([0.62, 0.42, 0.35, 0.5])
    axs = fig.add_axes([0.07, 0.05, 0.88, 0.24]); spec(axs, Y, f"His mouth (generation {gen}), 4x slower")
    cur = axs.axvline(0.03, color="#f47230", lw=2)
    for k, t in enumerate(tt):
        v, p = pose_at(t)
        now = [l for l, s, e in E.SOUNDS if s <= t < e]
        axm.clear(); draw(axm, mouth, p, ""); axm.set_xlim(-30, 75); axm.set_ylim(-45, 60)
        axm.set_title(f"t = {t:.3f} s   {now[0] if now else ''}", fontsize=11, color=INK)
        axt.clear(); xs, a, port = tube_at(v)
        axt.step(xs, a, where="mid", color=SERIES[0], lw=2); axt.set_yscale("log"); axt.set_ylim(1e-3, 3)
        axt.set_title(f"the tube (cm²); nose opening {port:.3f}", fontsize=8, color=INK)
        axt.set_xlabel("folds → lips (cm)", fontsize=7, color=INK2); axt.tick_params(colors=INK2, labelsize=6)
        cur.set_xdata([t, t])
        fig.savefig(tmp / f"f{k:05d}.png", dpi=80)
    plt.close(fig)
    mp4 = ROOT / "out/evolve/mouth_slow.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", str(tmp / "f%05d.png"),
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-vf", "pad=ceil(iw/2)*2:ceil(ih/2)*2", str(mp4)], check=True)
    print(mp4, flush=True)


if __name__ == "__main__":
    main()
