"""What Da Boss's ear told us to listen for (Hummy Bnuy, 2026-12-04), measured per sound against his clip.

His words: "through a wall ... darker, deeper" (hum3), "it's clear, it's just not as tonally rich or bright" (hum4).
The loudness pattern (loudness.py) barely heard either: it stops at 12 kHz, weighs the top octave lightly, and
cannot tell a ringing tone from breath of the same loudness. Three measures, each against his own sound:

- resonances: where his resonances sit (Praat Burg F1-F3, median over the sound's middle 60 %), mean distance in
  Bark over the three; sounds with his mouth open only (in "m" and "n" the tracker follows the nose, not his mouth).
- clarity: how far his tones (harmonics, at his own pitch) stand above the breath between them, in 2-4, 4-6, 6-9 and
  9-13 kHz; mean |dB difference| over the four regions ("tonally rich": his upper tones ring, his top is breath).
- top: his 8-13 kHz level relative to his 1-4 kHz, |dB difference| ("through a wall": the top octave).
His recording's own background (the mean spectrum of its quietest stretches) is taken out of every spectrum before
clarity and top are measured, his and the model's alike: it is not his voice and must not be copied (as loudness.py).

    E = HisEar(clip, sr, segs); m = E.measure(y, k); d = E.distance(m, k) -> dict(fmt=..., clar=..., top=...)
"""
import numpy as np
import parselmouth as pm

NASAL = {"n", "m"}
CLAR_G = [(2000, 4000), (4000, 6000), (6000, 9000), (9000, 13000)]


def bark(f):
    f = np.asarray(f, float)
    return 13 * np.arctan(0.00076 * f) + 3.5 * np.arctan((f / 7500) ** 2)


class HisEar:
    def __init__(self, clip, sr, segs, N=2048, n_quiet=6):
        self.sr, self.segs, self.N = sr, segs, N
        clip = np.asarray(clip, float); hop = N // 2
        e = np.array([np.mean(clip[i:i + N] ** 2) for i in range(0, len(clip) - N, hop)])
        self.floor = np.mean([self.psd(clip[i * hop: i * hop + N]) for i in np.argsort(e)[:n_quiet]], axis=0)
        self.f = np.fft.rfftfreq(8 * N, 1 / sr)
        self.pitch = pm.Sound(np.asarray(clip, float), sr).to_pitch_ac(time_step=0.005, pitch_floor=150, pitch_ceiling=800)
        self.his = [self.measure(clip, k) for k in range(len(segs))]

    def psd(self, w):
        """Power spectral density on one grid (8 N points), independent of the window's length."""
        w = np.asarray(w, float); h = np.hanning(len(w))
        return np.abs(np.fft.rfft(w * h, 8 * self.N)) ** 2 / np.sum(h ** 2)

    def voice(self, w):
        """The spectrum without his recording's background (kept at least at 1 % of it)."""
        return np.maximum(self.psd(w) - self.floor, 0.01 * self.floor)

    def window(self, k):
        l, s, e = self.segs[k]
        return s + 0.15 * (e - s), e - 0.15 * (e - s)

    def formants(self, y, k):
        l, s, e = self.segs[k]
        if l in NASAL:
            return None
        sr = self.sr; snd = pm.Sound(np.asarray(y[int((s - 0.03) * sr): int((e + 0.03) * sr)], float), sr)
        F = snd.to_formant_burg(time_step=0.005, max_number_of_formants=4, maximum_formant=6500, window_length=0.02)
        ts = [t for t in F.ts() if 0.03 + 0.2 * (e - s) <= t <= 0.03 + 0.8 * (e - s)]
        return np.array([np.nanmedian([F.get_value_at_time(i, t) for t in ts]) if ts else np.nan for i in (1, 2, 3)])

    def clarity(self, y, k):
        sr, N = self.sr, self.N; a, b = self.window(k)
        starts = np.arange(a, b - N / sr + 1e-9, 0.01) if b - a >= N / sr else [0.5 * (a + b) - 0.5 * N / sr]
        ff = self.f; rows = []
        for t in starts:
            f0 = self.pitch.get_value_at_time(t + 0.5 * N / sr)
            if not f0 or np.isnan(f0):
                continue
            S = self.voice(y[int(t * sr): int(t * sr) + N])
            row = []
            for lo, hi in CLAR_G:
                ks = np.arange(max(1, int(np.ceil(lo / f0))), int(hi / f0))
                pk = [S[(ff > (q - 0.15) * f0) & (ff < (q + 0.15) * f0)].max() for q in ks]
                vl = [S[(ff > (q + 0.35) * f0) & (ff < (q + 0.65) * f0)].mean() for q in ks]
                row.append(10 * np.log10(np.mean(pk) / max(np.mean(vl), 1e-30)))
            rows.append(row)
        return np.nanmean(rows, 0) if rows else np.full(len(CLAR_G), np.nan)

    def top(self, y, k):
        sr = self.sr; a, b = self.window(k); S = self.voice(y[int(a * sr): int(b * sr)]); f = self.f
        return 10 * np.log10(S[(f >= 8000) & (f < 13000)].mean() / max(S[(f >= 1000) & (f < 4000)].mean(), 1e-30) + 1e-12)

    def measure(self, y, k):
        return dict(fmt=self.formants(y, k), clar=self.clarity(y, k), top=self.top(y, k))

    def distance(self, m, k):
        h = self.his[k]; d = {}
        if h["fmt"] is not None:
            fm = np.where(np.isfinite(m["fmt"]), m["fmt"], np.nan); ok = np.isfinite(h["fmt"])
            diff = np.abs(bark(fm[ok]) - bark(h["fmt"][ok]))
            d["fmt"] = float(np.mean(np.where(np.isfinite(diff), diff, 2.0)))   # a resonance the tracker cannot find: 2 Bark
        ok = np.isfinite(h["clar"]) & np.isfinite(m["clar"])
        d["clar"] = float(np.mean(np.abs(m["clar"][ok] - h["clar"][ok]))) if ok.any() else 0.0
        d["top"] = float(abs(m["top"] - h["top"]))
        return d
