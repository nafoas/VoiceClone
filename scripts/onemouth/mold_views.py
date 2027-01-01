"""The gel's eyes for the second pilot (docs/MOLD_PILOT2.md, "The gel's new eyes"; Da Boss 01-01 "Rebuild").

The method's first rule (docs/MOLD_PLAN.md): the gel learns from the whole sound, at whatever grain carries
information, not from measures we chose. The first pilot's gel squeezed its reader into 96 summary numbers chosen
for how much they vary across the box, which squeezes out the fine detail first. Here the sound is kept whole, laid
out along its own physics, in channels the gel's own network reads:

  cycles  (5 bands and a mask, K cycles, N points): each cycle as it is, cut at its own pulse and laid on N points, band by
          band, each band scaled by its own level over the span (so the quiet bands are not lost under the loud):
          the strike, the ringing, the timing within the cycle, the breath on each pulse, how each cycle differs
          from the last and how they move, all in their raw form
  spec    the fine long-term spectrum, 40 Hz to 12 kHz at 23 Hz (the breath between the harmonics)
  seq     along the cycles: each one's period (cents about their mean) and each band's level (dB about its mean)
  levels  each band's level over the span and the period (the scales taken out of the cycles), and the whole
          span's level
  move    the spectrum every 10 ms in 32 bands, and the pitch and voicing every 10 ms (the old reader's own)

Nothing here is a summary chosen for the gel: no mean cycle, no jitter, no score. The cycle marks (where each pulse
falls) are the one measuring step, as a ruler: mold_texture's template match, proven on fakes.

    python scripts/onemouth/mold_views.py his        # his ũ's views: shapes, finite, a picture of his cycles
"""
import os
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))

SR = 48000
K = 24                       # cycles (his ũ has 29 in its span; the middle K)
KMIN = 6                     # the fewest (a voice at 80 Hz has about 9 in the span)
N = 96                       # points per cycle (his cycle, 3.75 ms, at 39 us a point: to 12.8 kHz)
BANDS = [(60, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 12000)]


def _band(y, a, b):
    from scipy import signal
    sos = signal.butter(4, [a, min(b, 0.45 * SR)], btype="band", fs=SR, output="sos")
    return signal.sosfiltfilt(sos, y)


def views(y):
    """One span (48 kHz) -> dict of the views (float32), or None if it has no clear cycles."""
    import mold_texture as T
    import mold_gel as G
    y = np.asarray(y, float)
    y = y - y.mean()
    marks = None
    for lo, win in ((150.0, 0.02), (80.0, 0.035)):             # the ruler as proven; then for a lower voice
        try:
            marks, clar = T.marks_of(y, SR, lo=lo, win=win)
        except Exception:                                       # cycles the ruler cannot read (as measure())
            marks = None
        if marks is not None and len(marks) >= KMIN + 3:
            break
    if marks is None or len(marks) < KMIN + 3:
        return None
    # the middle k whole cycles (k = K, or all there are: a lower voice has fewer in the span), each from its pulse
    # less a quarter to the next's less a quarter (the strike a quarter in, as mold_texture cuts them); set in the
    # middle rows of K, the rest zero, with a mask (the sixth channel) saying which rows hold a cycle
    per = np.diff(marks)
    t_end = (len(y) - 1) / SR
    kk = np.arange(len(marks), dtype=float)
    for k in range(min(K, len(marks) - 3), KMIN - 1, -1):
        m0 = (len(marks) - 1 - k) // 2
        grid = (m0 - 0.25 + np.arange(k)[:, None] + np.arange(N)[None, :] / N).ravel()
        tk = np.interp(grid, kk, marks).reshape(k, N)
        if tk[0, 0] >= 0 and tk[-1, -1] <= t_end:
            break
    else:
        return None
    pk = per[m0:m0 + k]
    if np.any(pk <= 0):
        return None
    r0 = (K - k) // 2
    rms_all = float(np.sqrt(np.mean(y ** 2))) + 1e-30
    cyc = np.zeros((len(BANDS) + 1, K, N), np.float32)
    cyc[-1, r0:r0 + k] = 1.0
    seq = np.zeros((1 + len(BANDS), K), np.float32)
    lev = []
    for i, (a, b) in enumerate(BANDS):
        yb = _band(y, a, b)
        C = T._cycles(yb, tk)                                   # (k, N)
        r = float(np.sqrt(np.mean(C ** 2))) + 1e-30
        cyc[i, r0:r0 + k] = C / r
        lev.append(20 * np.log10(r / rms_all))
        e = 10 * np.log10(np.mean(C ** 2, 1) + 1e-30)
        seq[1 + i, r0:r0 + k] = (e - e.mean()) / 6.0
    seq[0, r0:r0 + k] = 1200 * np.log2(pk / np.mean(pk)) / 50.0
    x = G.read(y)                                               # the old reader: its spectrum and its movement
    out = dict(cycles=cyc, seq=seq.ravel(),
               levels=np.r_[np.array(lev) / 20.0, 1000.0 * np.mean(pk) / 4.0, 20 * np.log10(rms_all) / 20.0,
                            k / K].astype(np.float32))
    sp, mv = split_reader(x)
    out["spec"] = sp
    out["move"] = mv
    return out


def split_reader(x):
    """The old reader's numbers -> (its fine long-term spectrum, its movement: the 10 ms spectrum, pitch and
    voicing). Its cycle part (a mean cycle, spreads: summaries) is left out; the cycles view replaces it."""
    import mold_gel as G
    n_ltas, n_spec, n_f0 = G.reader_parts()
    x = np.asarray(x, np.float32)
    sp = x[:n_ltas]
    mv = x[n_ltas:n_ltas + n_spec + 2 * n_f0]
    return sp, mv


def flat(v):
    """The views as one vector, in a fixed order (cycles, spec, seq, levels, move), for storage and the gel."""
    return np.concatenate([v["cycles"].ravel(), v["spec"], v["seq"], v["levels"], v["move"]]).astype(np.float32)


def layout():
    """The sizes of the views in flat(): dict name -> (start, stop), and the cycles' shape."""
    import mold_gel as G
    n_ltas, n_spec, n_f0 = G.reader_parts()
    sizes = [("cycles", (len(BANDS) + 1) * K * N), ("spec", n_ltas), ("seq", K * (1 + len(BANDS))),
             ("levels", len(BANDS) + 3), ("move", n_spec + 2 * n_f0)]
    out, i = {}, 0
    for n, s in sizes:
        out[n] = (i, i + s); i += s
    return out, (len(BANDS) + 1, K, N)


def his():
    import json
    import mold_texture as T
    v = views(T.his_span())
    assert v is not None
    for k, a in v.items():
        print(f"{k:7s} {a.shape}  finite {bool(np.all(np.isfinite(a)))}  range {float(a.min()):+.2f} .. {float(a.max()):+.2f}")
    f = flat(v)
    lay, shp = layout()
    print("flat", f.shape, "layout", lay, "cycles", shp)
    OUT = ROOT / "analysis/onemouth"
    (OUT / "mold_views_his.json").write_text(json.dumps(dict(layout={k: list(v) for k, v in lay.items()},
                                                             cycles_shape=shp, K=K, N=N, bands=BANDS), indent=1))
    # a picture: his cycles, band by band (each cycle a row)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, len(BANDS), figsize=(14, 3.6), dpi=110)
    print("cycles held:", int(v["cycles"][-1, :, 0].sum()), "of", K)
    for i, (a, b) in enumerate(BANDS):
        ax[i].imshow(v["cycles"][i], aspect="auto", cmap="RdBu_r", vmin=-3, vmax=3)
        ax[i].set_title(f"{a}-{b} Hz", fontsize=9)
        ax[i].set_xlabel("within the cycle (strike at 1/4)", fontsize=8)
        ax[i].set_ylabel("cycle" if i == 0 else "", fontsize=8)
        ax[i].tick_params(labelsize=7)
    fig.suptitle("His ũ as the gel's cycles view sees it: 24 cycles, each band at its own scale", fontsize=10)
    fig.tight_layout()
    fig.savefig(ROOT / "analysis/onemouth/mold_views_his.png")
    print("picture: analysis/onemouth/mold_views_his.png")


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
