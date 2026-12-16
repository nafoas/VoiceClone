"""One mouth Step 5: the calculator (prince_voice/onemouth/calc.py, "engine" mode: VocalTractLab's own network)
checked against the engine's time-domain answer.

The engine is the 176.4 kHz build Step 2 chose (engine/build/libVocalTractLabApi_bun_sr176400_s40.so). Each tube is
driven by a short puff of air at the closed folds (the engine's flow drive; noise and turbulence off, so the tube is
a linear system) and the radiated sound over the puff is its response H(f), read at whole hertz (0.5 s of sound,
zero-padded to 1 s). The calculator computes the same H(f) directly.

5.0 The ladder (his ũ): the stopped model's whole anatomy, then parts taken away one at a time in BOTH (the walls'
    sound, the side spaces, the nose, the [bun] losses), to find where a difference between them comes from.

    python scripts/onemouth/step5_engine.py ladder  -> analysis/onemouth/step5_ladder.json
"""
import json
import os
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "analysis/onemouth"
os.environ.setdefault("VTL_LIB", str(ROOT / "engine/build/libVocalTractLabApi_bun_sr176400_s40.so"))
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import step4_calc as SC  # noqa: E402
from prince_voice.onemouth import calc as K  # noqa: E402
import step2_engine_grain as S2  # noqa: E402

F = np.arange(50.0, 8001.0, 5.0)
BAFFLE = dict(kind="baffle")       # the engine's radiation load (a piston in a wall: R parallel L)


def _j(o):
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    raise TypeError(type(o))


def engine_H(V, fr, f=F, dur=0.5):
    """The engine's response at whole hertz f: sound out over the puff in (both as the engine's output sees them:
    the radiated flow's backward difference, its output filter and its 1e-7 scale, which is divided back out)."""
    SR, STEP = V.SR, V.STEP
    nfr = int(dur * SR) // STEP + 1; n = (nfr - 1) * STEP
    t = np.arange(n) / SR
    flow = 100.0 * np.exp(-0.5 * ((t - 0.004) / 4e-5) ** 2)
    y = V.synth_flow([fr] * nfr, flow)
    nfft = int(SR)                                   # 1 Hz bins
    Y = np.fft.rfft(y, nfft); X = np.fft.rfft(flow, nfft)
    idx = np.round(np.asarray(f)).astype(int)
    return (Y[idx] / X[idx]) / 1e-7, bool(np.all(np.isfinite(y)))


def bars(Ha, Hb, f=F, eb=None):
    """|Ha| against |Hb| in Step 1's error bars, over the band."""
    if eb is None:
        eb = np.interp(f, *S2.errbar_curve())
    d = 20 * np.log10(np.abs(Ha) / np.abs(Hb)) / eb
    return d


def _setup(full, B, D, fr, wallrad=True, sides=True, lossy=True):
    """The engine set as the stopped model for one sound (its whole nose at the sound's own scrunch: Step 2 set the
    nose's areas at the sound's scrunch but its lining and sinuses at scrunch 1), then parts taken away. Returns the
    engine and the nose it was given (the calculator gets the same)."""
    V = B.V
    fn = B.setup(D.PARTS, full)
    V.set_options(noise=False, turbulence=False)
    w = B.walls(fr["areas"], D.PARTS)
    V.set_walls(*[np.asarray(a) for a in w[0]], nose=w[1])
    if not wallrad:
        V.set_wall_radiation(False); V.set_options(skin=False)
    if not sides:
        V.set_sinuses([]); V.set_pockets([], [], [], [])
    if not lossy:
        V.set_losses(False)
    return V, fn


def calc_H(fr, fn, f=F, stiffen=True, discrete=True, SR=176400.0, theta=0.505, **kw):
    """The calculator in engine mode, as the engine hears it: optionally with the engine's narrow-wall stiffening and
    its time stepping (theta method at SR), and its output's backward difference in place of the derivative."""
    T = SC.from_engine(fr, fn, f, grain=None, mode="engine", head=BAFFLE, sub=None, sqrt_s="engine", stiffen=stiffen,
                       discrete=(SR, theta) if discrete else None, **kw).build()
    H = T.voiced()["H_tube"]
    if discrete:
        w = 2 * np.pi * np.asarray(f, float)
        H = H * ((1 - np.exp(-1j * w / SR)) / (1.0 / SR)) / (1j * T.w)   # backward difference, not s
    return H


def _row(Hc, He, eb, ok=True):
    d = bars(Hc, He, F, eb); dB = 20 * np.log10(np.abs(Hc) / np.abs(He))
    low = (F >= 100) & (F <= 700)
    return dict(finite=ok, worst_bars=round(float(np.max(np.abs(d))), 3), rms_bars=round(float(np.sqrt(np.mean(d ** 2))), 3),
                at_Hz=float(F[np.argmax(np.abs(d))]), worst_dB=round(float(np.max(np.abs(dB))), 3),
                low_band_dB_range=[round(float(dB[low].min()), 3), round(float(dB[low].max()), 3)])


def ladder():
    sm = SC.stopped_model(); B, D = sm["B"], sm["D"]
    lab, fr, _ = [s for s in sm["sounds"] if s[0] == "6_ũ"][0]
    eb = np.interp(F, *S2.errbar_curve())
    rungs = [("whole", {}),
             ("no_wall_sound", dict(wallrad=False)),
             ("no_side_spaces", dict(wallrad=False, sides=False)),
             ("no_nose", dict(wallrad=False, sides=False, nose=False)),
             ("no_bun_losses", dict(wallrad=False, sides=False, nose=False, lossy=False))]
    calcs = [("as_built", dict(stiffen=False, discrete=False)),
             ("narrow_walls_stiffened", dict(stiffen=True, discrete=False)),
             ("engine_time_steps", dict(stiffen=False, discrete=True)),
             ("both", dict(stiffen=True, discrete=True))]
    out = {}
    for name, o in rungs:
        t0 = time.time()
        frr = dict(fr, velum=0.0) if o.get("nose", True) is False else fr
        V, fn = _setup(sm["full"][lab], B, D, frr, o.get("wallrad", True), o.get("sides", True), o.get("lossy", True))
        He, ok = engine_H(V, frr)
        out[name] = {}
        for cn, co in calcs:
            Hc = calc_H(frr, fn, F, sides=o.get("sides", True), wall_radiation=o.get("wallrad", True),
                        lossy=o.get("lossy", True), **co)
            out[name][cn] = _row(Hc, He, eb, ok)
        out[name]["seconds"] = round(time.time() - t0, 1)
        print(name, json.dumps(out[name]), flush=True)
    (OUT / "step5_ladder.json").write_text(json.dumps(out, indent=1, default=_j))
    return out


if __name__ == "__main__":
    {"ladder": ladder}[sys.argv[1]]()
