"""The Consonant Hardness Scale (Da Boss, 2026-12-04: "how distinct his consonants are", not only which sound he
technically made; no more "La La Lillies" or "a generic garbled tongue-up consonant").

Every other measure in the score looks at the middle of a sound. A consonant's hardness is at its edges: the voice
leaves his mouth suddenly, stays out while he hums through his nose, and comes back at the release; a muffled "l"
glides in and out and never drops far. Per consonant, against his clip, on his own timing (the labelled segments):

- contrast: how far the consonant sits below the vowels beside it in the band his mouth speaks in (0.8-7 kHz), dB
  (the median over the middle 60 % of each; consonant neighbours are not counted).
- snap: how fast the mouth band falls into it and rises out of it, dB per 10 ms (the steepest change within
  +-25 ms of the labelled edge; only edges shared with a vowel).
- colour: the shape of its sound between 0.5 and 4 kHz, each band relative to its own hum (0-0.5 kHz): what tells
  m from n from l (an l is open at the sides and lets 1-4 kHz through); mean |dB| from his over 0.5-1, 1-2, 2-4 kHz.
- hum: how far the hum band (0-0.5 kHz) drops from the vowels beside it (he hums straight through n, m and r): a
  guard, not a target.
The target is HIS hardness, not the most (Da Boss approved, 2026-12-04): too hard is as wrong as too soft.
His recording's background (the mean spectrum of its quietest stretches) is taken out of every spectrum, his and
the model's alike (as his_ear.py and loudness.py): it is not his voice.

    H = Hardness(clip, sr, labelled); r = H.measure(y); H.percent(r) -> % of his; H.distance(r) -> per consonant
"""
import numpy as np

CONS = ("n", "m", "ɹ")
VOWEL = {"ã", "ɐ˞", "ũ", "i", "iː"}
MOUTH = (800, 7000)
HUM = (0, 500)
COLOUR = [(500, 1000), (1000, 2000), (2000, 4000)]


class Hardness:
    def __init__(self, clip, sr, labelled, win_s=0.008, hop_s=0.001, n_quiet=6):
        """labelled: [(label, start, end)] for the whole clip in order (every sound, voiced or not)."""
        self.sr, self.lab = sr, list(labelled)
        self.N = int(win_s * sr); self.hop = int(hop_s * sr); self.nfft = 1024
        self.f = np.fft.rfftfreq(self.nfft, 1 / sr); self.h = np.hanning(self.N)
        clip = np.asarray(clip, float); n = self.N
        e = np.array([np.mean(clip[i:i + n] ** 2) for i in range(0, len(clip) - n, n // 2)])
        self.floor = np.mean([self._psd(clip[i * (n // 2): i * (n // 2) + n]) for i in np.argsort(e)[:n_quiet * 8]], 0)
        self.cons = [k for k, (l, s, e_) in enumerate(self.lab) if l in CONS]
        self.his = self.measure(clip)

    def _psd(self, w):
        return np.abs(np.fft.rfft(w * self.h, self.nfft)) ** 2 / np.sum(self.h ** 2)

    def frames(self, y):
        """Band levels (dB) every hop: the mouth band, the hum band and the colour bands, background taken out."""
        y = np.asarray(y, float); n = self.N
        idx = np.arange(0, len(y) - n, self.hop)
        W = np.lib.stride_tricks.sliding_window_view(y, n)[idx] * self.h
        P = np.abs(np.fft.rfft(W, self.nfft, axis=1)) ** 2 / np.sum(self.h ** 2)
        P = np.maximum(P - self.floor, 0.01 * self.floor)
        f = self.f; band = lambda lo, hi: 10 * np.log10(P[:, (f >= lo) & (f < hi)].sum(1) + 1e-20)
        t = (idx + n / 2) / self.sr
        return t, band(*MOUTH), band(*HUM), [band(lo, hi) for lo, hi in COLOUR]

    @staticmethod
    def _mid(t, v, s, e):
        m = (t >= s + 0.2 * (e - s)) & (t < e - 0.2 * (e - s))
        return float(np.median(v[m]))

    def measure(self, y):
        t, mo, hu, co = self.frames(y); out = {}
        for k in self.cons:
            l, s, e = self.lab[k]
            nb = [self.lab[j] for j in (k - 1, k + 1) if 0 <= j < len(self.lab) and self.lab[j][0] in VOWEL
                  and abs(self.lab[j][1 if j > k else 2] - (e if j > k else s)) < 0.01]
            r = dict(contrast=np.nan, hum=np.nan, snap_in=np.nan, snap_out=np.nan)
            if nb:
                r["contrast"] = float(np.mean([self._mid(t, mo, a, b) for _, a, b in nb]) - self._mid(t, mo, s, e))
                r["hum"] = float(np.mean([self._mid(t, hu, a, b) for _, a, b in nb]) - self._mid(t, hu, s, e))
            d = lambda tt: np.interp(tt + 0.005, t, mo) - np.interp(tt - 0.005, t, mo)
            for q, (_, a, b) in [(q, n_) for n_ in nb for q in (("in",) if n_[2] <= s + 0.01 else ("out",))]:
                edge, sign = (s, -1.0) if q == "in" else (e, 1.0)
                r[f"snap_{q}"] = float(np.max(sign * d(np.arange(edge - 0.025, edge + 0.025, 0.001))))
            hm = self._mid(t, hu, s, e)
            r["colour"] = np.array([self._mid(t, c, s, e) - hm for c in co])
            out[f"{l}@{s:.2f}"] = r
        return out

    def percent(self, r):
        """Contrast and snap as a percentage of his (100 % = as hard as he is)."""
        p = {}
        for k, m in r.items():
            h = self.his[k]
            sn = [m[q] / h[q] for q in ("snap_in", "snap_out") if np.isfinite(h[q])]
            p[k] = dict(contrast=100 * m["contrast"] / h["contrast"], snap=100 * float(np.mean(sn)) if sn else np.nan)
        return p

    def distance(self, r):
        """Per consonant, how far from his: contrast (|dB|), snap (mean |dB per 10 ms| over its vowel edges),
        colour (mean |dB| over the three bands), hum (|dB|; the guard)."""
        d = {}
        for k, m in r.items():
            h = self.his[k]
            sn = [abs(m[q] - h[q]) for q in ("snap_in", "snap_out") if np.isfinite(h[q])]
            d[k] = dict(contrast=abs(m["contrast"] - h["contrast"]), snap=float(np.mean(sn)) if sn else 0.0,
                        colour=float(np.mean(np.abs(m["colour"] - h["colour"]))), hum=abs(m["hum"] - h["hum"]))
        return d


def labelled():
    """Every labelled sound of his clip in order (build_catalogue.PHRASES), pauses left out."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from build_catalogue import PHRASES
    return [(l, s, e) for ph in PHRASES for l, s, e, _ in ph if l != "_"]


if __name__ == "__main__":
    import sys
    from pathlib import Path
    import soundfile as sf
    ROOT = Path(__file__).resolve().parents[2]
    X, sr = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
    H = Hardness(X, sr, labelled())
    print("his:", "  ".join(f"{k} contrast {m['contrast']:.1f} dB, snap {m['snap_in']:.0f}/{m['snap_out']:.0f}" for k, m in H.his.items()))
    for p in sys.argv[1:]:
        y = np.load(p) if p.endswith(".npy") else sf.read(p)[0]
        r = H.measure(y); P = H.percent(r); D = H.distance(r)
        print(f"\n{p}")
        for k in r:
            print(f"  {k:8} contrast {r[k]['contrast']:6.1f} dB ({P[k]['contrast']:4.0f} % of his)  snap {P[k]['snap']:4.0f} %  "
                  f"| from his: contrast {D[k]['contrast']:5.1f}  snap {D[k]['snap']:5.1f}  colour {D[k]['colour']:5.1f}  hum {D[k]['hum']:4.1f}")
