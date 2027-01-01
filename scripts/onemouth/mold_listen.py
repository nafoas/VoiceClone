"""The mold's answer heard (the pilot on his ũ): the molded mouths rendered by the full box (level 3) and checked
against his ũ on the gel's own measure, then a listening file for Da Boss.

  - the mold's most likely mouth (the gel's sample with the highest density for his ũ, inside the kept region), and
    two more of its mouths (to hear the mold's spread);
  - each rendered as the box renders (the folds from rest, his ũ's span), and as one breath (the ũ's first shape held
    0.35 s before, its last 0.2 s after, the push rising and falling): his voice from the box alone, nothing of his
    clip in it, no processing (only the level set to his ũ's);
  - the check: the most likely mouth through his chain 8 times (fresh noise each time) on the gel's reader, his ũ
    against that spread, part by part.

    python scripts/onemouth/mold_listen.py make g2 r2
"""
import json
import os
import sys
import time
from pathlib import Path

for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import numpy as np  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
import mold_box as B  # noqa: E402

OUT = ROOT / "analysis/onemouth"


def picks(gel, region_gel=None, n_more=2, seed=4):
    import mold_train as TR
    d = np.load(TR.GELS / f"{gel}_his.npz")
    s, lp = d["s"], d["lp"]
    cols = [int(c) for c in d["cols"]]
    if len(cols) < len(B.NAMES):                    # a gel over some of the numbers: the rest from D7 (reported)
        full = np.tile(B.d7_theta(), (len(s), 1)); full[:, cols] = s; s = full
    if region_gel:                                  # a classifier wave's region (mold_hm.cwave)
        import mold_hm as HMW
        m = HMW.load_cwave(region_gel)(s)
        s, lp = s[m], lp[m]
    order = np.argsort(-lp)
    best = s[order[0]]
    rng = np.random.default_rng(seed)
    more = s[rng.choice(len(s), n_more, replace=False)]
    return best, more, len(s)


def breath(tb, th, seed=1, hold0=0.35, hold1=0.2, fall=0.04, sr_out=48000):
    """The mouth's ũ as one breath: its first shape held hold0 before his ũ's first frame, the movement across his
    ũ's frames, its last shape held hold1 after; the push rising over RISE and falling over fall."""
    import step8_folds as S
    import step8_moving_render as MR
    v = dict(zip([n for n, _, _ in B.SET], np.asarray(th)[B.I_SET]))
    fq = np.asarray(th)[B.I_FOLD]
    fs = tb.L["fs"]
    M = S.scale_folds(B.fold_model(fq), float(np.exp(v["ln_size"])))
    tf = B.frames_t()
    t_a, t_b = tf[0] - hold0, tf[-1] + hold1
    n = int((t_b - t_a + 0.06) * fs)
    t = t_a + np.arange(n) / fs
    s_t = MR.progress(t, tf)
    T = t_b - t_a
    env = np.clip((t - t_a) / B.RISE, 0, 1) * np.clip((T - (t - t_a)) / fall, 0, 1)
    tb.mt.dp = float(v["mv_push"])
    U, _, A = MR.run_moving(M, S.PS0 * float(np.exp(v["ln_push"])), tb.mt, B.stiffness(fq, v["ln_size"], v["ln_stiff"]),
                            n, fs, float(np.exp(v["ln_damp"])), float(v["gap"]), s_t, state=None,
                            turb=(float(10 ** v["lg_turb"]), float(10 ** v["lg_fc"]), int(seed)), env=env,
                            sfac=np.exp(v["d_ln_stiff"] * s_t), kern=tb.kern())
    Uc = U - U.mean()
    t_out = t_a + np.arange(int(round(n * sr_out / fs))) / sr_out
    p = B._blend([B._through(Uc, fs, tb.fk, h) for h in tb.HT], MR.progress(t_out, tf))
    pa = B._blend([B._through(B._asp_source(U, A, fs, tb.scale, float(v["asp_db"]), int(seed) + 7), fs, tb.fg, h)
                   for h in tb.HA], MR.progress(t_out, tf))
    m = min(len(p), len(pa))
    return p[:m] + pa[:m], t_a


def check_against_him(tb, th, n=8):
    """The mouth through his chain n times (fresh noise each), read by the gel's reader; his ũ's reader numbers as z
    against that spread, part by part (the fine spectrum, its movement, the pitch, the cycles)."""
    import mold_gel as G
    sounds, t_a = [], None
    for i in range(n):
        p, t_a, sw = B.render(tb, th, seed=101 + i)
        sounds.append(p)
    heard = G.chain(sounds, t_a, seed=777)
    F = np.array([G.read(y) for y in heard])
    h = G.his_features()
    nl = len(F[0]) - (10 * G.NB + 20 + 2 * G.NCYC + 2 + len(G.STAB) + 2)
    parts = {"fine spectrum": slice(0, nl), "spectrum's movement": slice(nl, nl + 10 * G.NB),
             "pitch and voicing": slice(nl + 10 * G.NB, nl + 10 * G.NB + 20),
             "cycles": slice(nl + 10 * G.NB + 20, len(h))}
    sd = F.std(0) + 1e-6
    z = (h - F.mean(0)) / sd
    out = {k: dict(rms_z=float(np.sqrt(np.mean(z[sl] ** 2))), median_abs_diff=float(np.median(np.abs(h[sl] - F.mean(0)[sl]))))
           for k, sl in parts.items()}
    out["fine spectrum"]["median_abs_db"] = out["fine spectrum"].pop("median_abs_diff")
    import mold_hm as HMW
    dd = HMW.dist(F.astype(np.float64))
    out["distance_bars"] = dict(mean=float(np.mean(dd)), each=[float(v) for v in dd])
    _, Mm, mn = HMW.measures(F.astype(np.float64)); _, Mh, _ = HMW.measures(h[None].astype(np.float64))
    _, bar = HMW.bars()
    gap = (Mm.mean(0) - Mh[0]) / bar
    out["measures_gap_bars"] = {n: float(v) for n, v in zip(mn, gap)}
    fl = np.fft.rfftfreq(2048, 1 / G.SR); fl = fl[(fl >= 40) & (fl <= 12000)]

    def _rel(v):                                    # the reader's fine spectrum: bands against its 1-4 kHz (dB)
        L = lambda a, b: 10 * np.log10(np.sum(10 ** (v[:nl][(fl >= a) & (fl < b)] / 10)))
        return [float(L(a, b) - L(1000, 4000)) for a, b in ((4000, 8000), (8000, 10000), (10000, 12000))]
    out["bands_over_1_4k"] = dict(bands="4-8, 8-10, 10-12 kHz", his=_rel(h), mouth=list(np.mean([_rel(v) for v in F], 0)))
    out["his f0"] = float(np.median(h[parts["pitch and voicing"]][:10][h[parts["pitch and voicing"]][:10] > 0]) * 300)
    out["mouth f0"] = float(np.median(F[:, parts["pitch and voicing"]][:, :10]) * 300)
    return out


def make(gel, region_gel=None, with_d7=True):
    import soundfile as sf
    import mold_gel as G
    t0 = time.time()
    best, more, n_kept = picks(gel, region_gel or None)
    res = dict(gel=gel, region=region_gel, n_kept=n_kept, best=dict(zip(B.NAMES, map(float, best))),
               more=[dict(zip(B.NAMES, map(float, m))) for m in more])
    h = G.his()
    x = h["x"]; lvl = h["lvl"]
    gap = np.zeros(int(0.6 * G.SR))
    pieces = [x[int(0.56 * G.SR):int(0.78 * G.SR)]]
    names = ["his ũ (his clip 0.56-0.78 s, the m before and n after it)"]
    checks = {}
    mouths = [best] + list(more) + ([B.d7_theta()] if with_d7 else [])
    for k, th in enumerate(mouths):
        tb = B.Tube(th[B.I_TUBE], 3)
        if k == 0:
            checks["best"] = check_against_him(tb, th)
        if with_d7 and k == len(mouths) - 1:
            checks["d7"] = check_against_him(tb, th)
        p, t_a = breath(tb, th, seed=11 + k)
        i0 = int((B.SEG[0] - t_a) * G.SR); i1 = int((B.SEG[1] - t_a) * G.SR)
        p = p * lvl / np.sqrt(np.mean(p[i0:i1] ** 2))
        pieces.append(p)
        names.append("the mold's most likely mouth, his ũ as one breath" if k == 0 else
                     ("D7: the old method's best ũ mouth, the same way (for comparison)" if with_d7 and k == len(mouths) - 1
                      else f"another of the mold's mouths ({k})"))
    y = np.concatenate([np.r_[q, gap] for q in pieces])
    y *= 0.9 / np.max(np.abs(y))
    fn = ROOT / "reference/archive/mold_pilot_u.wav"
    sf.write(fn, y.astype(np.float32), G.SR, subtype="PCM_16")
    res.update(check=checks, file=str(fn.relative_to(ROOT)), order=names, seconds=time.time() - t0)
    B._merge("mold_pilot_listen.json", res)
    print(json.dumps(res, indent=1), flush=True)


def final():
    """The pilot's listening file: his ũ; A the nearest mouth the mold's rounds made (mold_nearest.json); B the
    mold's first pour (v1); C its pour with the high band (v2); D D7. Each at level 3 as one breath, each checked."""
    import soundfile as sf
    import mold_gel as G
    t0 = time.time()
    nr = json.loads((OUT / "mold_nearest.json").read_text())
    v1 = json.loads((OUT / "mold_pilot_listen_v1.json").read_text())
    v2 = json.loads((OUT / "mold_pilot_listen_v2.json").read_text())
    mouths = {"A: the nearest mouth the mold's rounds made": np.array(nr["theta"]),
              "B: the mold's first pour (33 measures)": np.array([v1["best"][n] for n in B.NAMES]),
              "C: the mold's pour with the high band (36 measures)": np.array([v2["best"][n] for n in B.NAMES]),
              "D: D7, the old method's best ũ mouth": B.d7_theta()}
    h = G.his(); x = h["x"]; lvl = h["lvl"]
    gap = np.zeros(int(0.6 * G.SR))
    pieces = [x[int(0.56 * G.SR):int(0.78 * G.SR)]]
    names = ["his ũ (his clip 0.56-0.78 s, the m before and n after it)"]
    checks = {}
    for k, (nm, th) in enumerate(mouths.items()):
        tb = B.Tube(th[B.I_TUBE], 3)
        checks[nm] = check_against_him(tb, th)
        p, t_a = breath(tb, th, seed=11 + k)
        i0 = int((B.SEG[0] - t_a) * G.SR); i1 = int((B.SEG[1] - t_a) * G.SR)
        pieces.append(p * lvl / np.sqrt(np.mean(p[i0:i1] ** 2)))
        names.append(nm + ", his ũ as one breath")
        print(nm, f"{checks[nm]['distance_bars']['mean']:.2f} bars ({time.time() - t0:.0f} s)", flush=True)
    y = np.concatenate([np.r_[q, gap] for q in pieces])
    y *= 0.9 / np.max(np.abs(y))
    fn = ROOT / "reference/archive/mold_pilot_u.wav"
    sf.write(fn, y.astype(np.float32), G.SR, subtype="PCM_16")
    res = dict(mouths={k: dict(zip(B.NAMES, map(float, v))) for k, v in mouths.items()}, check=checks,
               file=str(fn.relative_to(ROOT)), order=names, seconds=time.time() - t0)
    (OUT / "mold_pilot_listen_final.json").write_text(json.dumps(res, indent=1))
    print(json.dumps(dict(order=names, seconds=res["seconds"]), indent=1), flush=True)


if __name__ == "__main__":
    globals()[sys.argv[1]](*sys.argv[2:])
