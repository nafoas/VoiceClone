"""WORKPLAN Step 8 (decided by Da Boss 12-22): his error bars widened by the recording chain's share.

The chain's share ("model discrepancy" in history matching): what a room 15 dB below and AAC at 64 kbit/s (the worst
of Step 6's brackets for his clip) add to each harmonic's error, beyond the error bars the pipeline itself measures.
Measured on Step 7.6's engine-made fake (the true mouth known), read back by the calculator in the engine's own form,
frames within 20 ms of a join left out:
  - per sound (each round's sounds) and band (0-0.5, 0.5-1, 1-2, 2-4, 4-8 kHz), the share s is the extra error, in
    dB, that brings the true mouth's misfit per value through the chain back to what it is without the chain (so
    the engine's own form is not counted, only the chain): mean(d^2 / (bar^2 + s^2)) = max(1, the no-chain misfit
    per value) there. Per sound, because one share per band was too tight for the a and, set by the a, far too
    loose for the rest (the room's effect depends on each sound's pitch and glide);
  - a widened bar is sqrt(bar^2 + s(sound, f)^2).
Checked: the true mouth through every chain variant, with the widened bars, against the summed 3-sigma bound, whole
clip and sound by sound (the game's rounds).

Outputs: analysis/onemouth/step8_yardstick.json
"""
import json, sys
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
OUT = ROOT / "analysis/onemouth"
SCR = ROOT / "out/onemouth"
BANDS = [0.0, 500.0, 1000.0, 2000.0, 4000.0, 8001.0]
CHAIN = "room15_codec64"
VARIANTS = [None, "room20", "room15", "codec96", "codec64", "room15_codec64"]
ROUNDS = {"u": ["6_ũ"], "ee": ["8_iː"], "a": ["1_ã"], "er r": ["3_ɐ˞", "4_ɹ"], "m n": ["0_n", "2_n", "5_m", "7_n"]}


def bound(n):
    return n + 3.0 * np.sqrt(2.0 * n)


def residuals(variant):
    """The true mouth's misfit on the fake through `variant`: per value, the difference (dB), its bar, frequency,
    and its sound."""
    import step7_identify as S7
    import step7_multistart as MS
    mk = json.load(open(SCR / "step7_fake_engine_make.json"))
    npz = SCR / ("step7_fake_engine.npz" if not variant else f"step7_fake_engine_{variant}.npz")
    z = dict(np.load(npz))
    model, th = S7.setup(grain=None, z=z, form="engine", edge_s=0.02)
    for st, p in mk["pulses"].items():
        if st in th.stretches:
            th.stretches[st] = dict(Rd=p["Rd"], gain=0.0)
    MS.set_gains(model, th)
    P = model.predict(th)
    d, sig, f, shape = [], [], [], []
    for st, dd in model.data.items():
        i = 0
        for fr in dd["frames"]:
            n = len(fr["level"])
            d.append(P[st][i:i + n] - fr["level"]); sig.append(fr["sig"]); f.append(fr["k"] * fr["f0"])
            shape += [dd["shape"]] * n
            i += n
    return np.concatenate(d), np.concatenate(sig), np.concatenate(f), np.array(shape)


def share_of(d, sig, target):
    """s >= 0 with mean(d^2 / (sig^2 + s^2)) = target (0 if already at or below)."""
    g = lambda s: np.mean(d ** 2 / (sig ** 2 + s ** 2)) - target
    if g(0.0) <= 0:
        return 0.0
    lo, hi = 0.0, 1.0
    while g(hi) > 0:
        hi *= 2
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        lo, hi = (mid, hi) if g(mid) > 0 else (lo, mid)
    return 0.5 * (lo + hi)


def share_db(f, shares):
    """The chain's share (dB) at frequencies f, band by band (shares: one per band)."""
    idx = np.clip(np.searchsorted(BANDS, np.asarray(f, float), side="right") - 1, 0, len(shares) - 1)
    return np.asarray(shares, float)[idx]


ROUND_OF = {lab: name for name, labs in ROUNDS.items() for lab in labs}


def widen(sig, f, shape, table):
    """Widened bars for values of sound `shape` (a label or an array of labels) at f; table: round -> shares."""
    shape = np.broadcast_to(np.asarray(shape), np.shape(f))
    out = np.array(sig, float, copy=True)
    for lab in np.unique(shape):
        m = shape == lab
        out[m] = np.sqrt(out[m] ** 2 + share_db(np.asarray(f)[m], table[ROUND_OF[str(lab)]]) ** 2)
    return out


def load_table():
    return json.loads((OUT / "step8_yardstick.json").read_text())["shares_db"]


def main():
    R = {v: residuals(v) for v in VARIANTS}
    d0, s0, f0, _ = R[None]
    dc, sc, fc, _ = R[CHAIN]
    table, rows = {}, []
    for name, labs in ROUNDS.items():
        table[name] = []
        for a, b in zip(BANDS[:-1], BANDS[1:]):
            m0 = (f0 >= a) & (f0 < b) & np.isin(R[None][3], labs); mc = (fc >= a) & (fc < b) & np.isin(R[CHAIN][3], labs)
            base = float(np.mean(d0[m0] ** 2 / s0[m0] ** 2)) if m0.sum() else 1.0
            sh = share_of(dc[mc], sc[mc], max(1.0, base)) if mc.sum() >= 5 else 0.0
            table[name].append(sh)
            rows.append(dict(round=name, band=f"{a:.0f}-{b:.0f}", values=int(mc.sum()), no_chain_misfit_per_value=base,
                             chain_misfit_per_value=float(np.mean(dc[mc] ** 2 / sc[mc] ** 2)) if mc.sum() else None,
                             share_db=sh))
        print(name, [round(x, 2) for x in table[name]], flush=True)
    check = {}
    for v in VARIANTS:
        d, sig, f, shape = R[v]
        w = widen(sig, f, shape, table)
        r0, r1 = d / sig, d / w
        out = dict(values=int(len(d)), misfit_per_value=float(np.mean(r0 ** 2)),
                   misfit_per_value_widened=float(np.mean(r1 ** 2)),
                   whole_clip=dict(chi2=float(r1 @ r1), bound=float(bound(len(d))), ok=bool(r1 @ r1 <= bound(len(d)))),
                   beyond_3_pct_widened=float(100 * np.mean(np.abs(r1) > 3)))
        for name, labs in ROUNDS.items():
            m = np.isin(shape, labs)
            out[name] = dict(values=int(m.sum()), chi2=float(r1[m] @ r1[m]), bound=float(bound(m.sum())),
                             ok=bool(r1[m] @ r1[m] <= bound(m.sum())))
        check[v or "none"] = out
        print(v, {k: (round(x["chi2"]), round(x["bound"]), x["ok"]) for k, x in out.items() if isinstance(x, dict)},
              round(out["misfit_per_value"], 2), "->", round(out["misfit_per_value_widened"], 2), flush=True)
    # what it does to his own bars (the game's sounds)
    import step7_identify as S7
    from prince_voice.onemouth import identify as I
    data = I.his_stretches(np.load(OUT / "step1_clip.npz"), S7.SHAPE_OF)
    fh = np.concatenate([fr["k"] * fr["f0"] for d in data.values() for fr in d["frames"]])
    bh = np.concatenate([fr["sig"] for d in data.values() for fr in d["frames"]])
    shh = np.concatenate([[d["shape"]] * len(fr["k"]) for d in data.values() for fr in d["frames"]])
    wh = widen(bh, fh, shh, table)
    his = []
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        m = (fh >= a) & (fh < b)
        his.append(dict(band=f"{a:.0f}-{b:.0f}", values=int(m.sum()), his_bar_median_db=float(np.median(bh[m])),
                        widened_median_db=float(np.median(wh[m])), factor_median=float(np.median(wh[m] / bh[m]))))
    res = dict(chain=CHAIN, bands_hz=BANDS, shares_db=table, bands=rows, check=check, his_bars=his,
               note="widened bar = sqrt(bar^2 + share(sound, f)^2); shares per round's sounds and band, measured on "
                    "Step 7.6's engine-made fake through a room 15 dB below and AAC 64 kbit/s, against the same fake "
                    "without the chain (frames within 20 ms of a join left out)")
    (OUT / "step8_yardstick.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    for h in his:
        print(h)


if __name__ == "__main__":
    main()
