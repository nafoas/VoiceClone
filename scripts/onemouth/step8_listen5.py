"""The ABX on the climb's first ũ pass (WORKPLAN 8.3; Da Boss 12-25, "Count it"): mouth 35 of round 1, refined, with
the unsteadiness its checks chose (push turbulence 1.0 of the jet's pressure to 0.5 kHz, no breath noise; render seed
5, the first of its level renders). reference/archive/onemouth5.wav.

    python scripts/onemouth/step8_listen5.py measure   renders the pieces, measures them (out/onemouth/onemouth5_*),
                                                       no listening file
    python scripts/onemouth/step8_listen5.py make      writes the listening file from those renders

Pieces (0.6 s of silence between; 1.2 s between the three sections):
  A. his clip;  B. his clip with mouth 35's ũ in place of his (0.61-0.73 s, cut at the upward zero crossings nearest
     both ends; the ũ as the mouth made it: no room, no background, one gain to his ũ's loudness);
  X1-X6: each A or B (a fixed shuffle of three of each, the key in reference/archive/README.md);
  then his ũ in its word (0.56-0.78 s), the same with mouth 35's ũ in place;
  then his ũ alone (0.61-0.73 s); mouth 35's ũ alone with its unsteadiness; mouth 35's ũ alone, steady;
  then the cycle timing (8.3, as onemouth3): his cycle at the middle of his ũ repeated 32 times; his cycle's harmonic
  levels with mouth 35's timing within the cycle (its harmonics' phases; its steady cycle at the same instant).
Nothing else is done to any sound; his clip is used only as the test."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(k, "1")
import json, sys
from pathlib import Path
import numpy as np
import soundfile as sf
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "scripts/onemouth"))
from prince_voice.onemouth import clip as C

CID = 35
A, B = 0.61, 0.73
SETTING = (1.0, 500.0, None)
SEED = 5
PARTS = ROOT / "out/onemouth/onemouth5_parts.npz"
INFO = ROOT / "out/onemouth/onemouth5_info.json"
def _key(seed=1225):
    """Three A's and three B's in a fixed shuffle, with no run longer than two (so the order gives no change point)."""
    rng = np.random.default_rng(seed)
    while True:
        k = rng.permutation(list("AAABBB"))
        if all(len(set(k[i:i + 3])) > 1 for i in range(4)):
            return k


KEY = _key()


def zc(y, i, w=96):
    """The upward zero crossing nearest sample i (within w samples)."""
    lo, hi = max(i - w, 1), min(i + w, len(y) - 1)
    c = np.flatnonzero((y[lo - 1:hi - 1] < 0) & (y[lo:hi] >= 0)) + lo
    return int(c[np.argmin(np.abs(c - i))]) if len(c) else i


def cycle_at(y, t, n_ref, sr, w=24):
    """One cycle of y from the upward zero crossing nearest t to the one nearest a period of n_ref samples later."""
    c0 = zc(y, int(t * sr), w)
    return y[c0:zc(y, c0 + n_ref, w)]


def measure():
    import step8_leader_checks as LC
    import step8_irregular as R
    x, sr, _ = C.load()
    assert sr == 48000
    lvl = R.his_level(x, sr, (A, B))
    i0, i1 = zc(x, int(A * sr)), zc(x, int(B * sr))
    sv = LC.survivor("his", CID)
    t, fc, a = SETTING
    pu, _ = sv.render((t, fc, SEED), a, SEED, t_a=A - 0.01, t_b=B + 0.01)
    ps, _ = sv.render(None, None, SEED, t_a=A - 0.01, t_b=B + 0.01)
    out = {}
    for name, p in (("unsteady", pu), ("steady", ps)):
        k0 = zc(p, int(0.01 * sr)); k1 = zc(p, k0 + (i1 - i0))
        out[name] = p[k0:k1]
    z = np.load(ROOT / "analysis/onemouth/step1_clip.npz")
    mk = z["marks_praat"]; mid = 0.5 * (A + B)
    j = int(np.argmin(np.abs(mk - mid)))
    c0, c1 = zc(x, int(mk[j] * sr), 24), zc(x, int(mk[j + 1] * sr), 24)
    ch = x[c0:c1]
    cm = cycle_at(ps, mk[j] - (A - 0.01), len(ch), sr)        # the steady render starts at A - 0.01 s
    n = len(ch); K = min(len(ch), len(cm)) // 2
    Xh = np.fft.rfft(ch - ch.mean()); Xm = np.fft.rfft(cm - cm.mean())

    def cyc(mag, ph):
        X = np.zeros(n // 2 + 1, complex); X[1:K + 1] = mag * np.exp(1j * ph)
        return np.fft.irfft(X, n)
    cA = cyc(np.abs(Xh[1:K + 1]), np.angle(Xh[1:K + 1]))
    cB = cyc(np.abs(Xh[1:K + 1]), np.angle(Xm[1:K + 1]))
    corr = max(float(np.dot(cA, np.roll(cB, s)) / np.dot(cA, cA)) for s in range(n))
    crest = lambda q: float(np.max(np.abs(q)) / np.sqrt(np.mean(q ** 2)))
    hi2k = lambda q: float(10 * np.log10(np.sum(np.abs(np.fft.rfft(q)[np.fft.rfftfreq(len(q), 1 / sr) > 2000]) ** 2)
                                         / np.sum(np.abs(np.fft.rfft(q)) ** 2)))
    his = x[i0:i1]
    np.savez(PARTS, his=his, unsteady=out["unsteady"], steady=out["steady"], cA=cA, cB=cB, i0=i0, i1=i1, lvl=lvl)
    info = dict(cid=CID, setting=list(SETTING), seed=SEED, his_ms=1000 * len(his) / sr,
                mouth_ms={k: 1000 * len(v) / sr for k, v in out.items()},
                cycle=dict(his_samples=len(ch), mouth_samples=len(cm), harmonics=K,
                           crest_his=crest(cA), crest_his_levels_mouth_timing=crest(cB),
                           best_shifted_correlation=corr),
                energy_above_2k_db=dict(his=hi2k(his), unsteady=hi2k(out["unsteady"]), steady=hi2k(out["steady"])),
                finite=bool(all(np.all(np.isfinite(v)) for v in out.values())))
    if (ROOT / "out/onemouth/onemouth2_cycles.npz").exists():   # the test mouth of onemouth3, the same measure
        z2 = np.load(ROOT / "out/onemouth/onemouth2_cycles.npz")
        h2, m2 = z2["his"], z2["mouth"]; n2 = len(h2); K2 = min(len(h2), len(m2)) // 2
        X2h = np.fft.rfft(h2 - h2.mean()); X2m = np.fft.rfft(m2 - m2.mean())

        def cyc2(mag, ph):
            X = np.zeros(n2 // 2 + 1, complex); X[1:K2 + 1] = mag * np.exp(1j * ph)
            return np.fft.irfft(X, n2)
        a2 = cyc2(np.abs(X2h[1:K2 + 1]), np.angle(X2h[1:K2 + 1])); b2 = cyc2(np.abs(X2h[1:K2 + 1]), np.angle(X2m[1:K2 + 1]))
        info["cycle"]["onemouth3_test_mouth"] = dict(
            crest_his_levels_mouth_timing=crest(b2),
            best_shifted_correlation=max(float(np.dot(a2, np.roll(b2, s)) / np.dot(a2, a2)) for s in range(n2)))
    INFO.write_text(json.dumps(info, indent=1))
    print(json.dumps(info, indent=1))


def make(part5=False):
    x, sr, _ = C.load()
    z = np.load(PARTS)
    i0, i1, lvl = int(z["i0"]), int(z["i1"]), float(z["lvl"])
    g = lambda q: q * lvl / np.sqrt(np.mean(q ** 2))
    mu, ms = g(z["unsteady"]), g(z["steady"])
    spliced = np.r_[x[:i0], mu, x[i1:]]
    w0, w1 = int(0.56 * sr), int(0.78 * sr)
    word_his = x[w0:w1]
    word_b = np.r_[x[w0:i0], mu, x[i1:w1]]
    reps = lambda c: g(np.tile(c, 32))
    gap, sec = np.zeros(int(0.6 * sr)), np.zeros(int(1.2 * sr))
    ab = {"A": x, "B": spliced}
    pieces = [x, gap, spliced, sec] + sum(([ab[k], gap] for k in KEY), [])[:-1] + [sec] \
        + [word_his, gap, word_b, sec, g(z["his"]), gap, mu, gap, ms, sec, reps(z["cA"]), gap, reps(z["cB"])]
    y = np.concatenate(pieces)
    y *= 0.9 / np.max(np.abs(y))
    if part5:              # Da Boss 12-25, "may I hear 5 again?": the ũ alone (his; mouth 35's unsteady; steady),
        n_pre = sum(len(q) for q in pieces[:20])          # cut from the same file at the same scale, played twice
        sec5 = y[n_pre:n_pre + sum(len(q) for q in pieces[20:25])]
        assert pieces[19] is sec and pieces[25] is sec and pieces[22] is mu and pieces[24] is ms
        y5 = np.concatenate([sec5, sec, sec5])
        out = ROOT / "reference/archive/onemouth5_part5.wav"
        sf.write(out, y5.astype(np.float32), sr, subtype="PCM_16")
        print("written", out, round(len(y5) / sr, 2), "s")
        return
    out = ROOT / "reference/archive/onemouth5.wav"
    sf.write(out, y.astype(np.float32), sr, subtype="PCM_16")
    print("written", out, round(len(y) / sr, 2), "s; key", "".join(KEY), "finite", bool(np.all(np.isfinite(y))))


if __name__ == "__main__":
    {"measure": measure, "make": make, "part5": lambda: make(True)}[sys.argv[1]]()
