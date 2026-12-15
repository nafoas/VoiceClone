"""His identity, measured from his clip, as the evolution's goal (Da Boss 12-15: "it aims for the clip in every regard
... explicitly trying to make him sound like him and the way he says things in as many ways as possible. The goal is
an identical 1:1 correspondence in every single major objectively verifiable aspect - the spectrogram, the bands,
everything. We either get there, or we eventually hit a wall, and we figure out how we can get further").

No listener-models in the score (12-15 lesson: the recogniser's reading of his clip has a "d" for his second n, and
trusting it made a hard D). Every measure is made the same way on his clip and on a render, on the clip's timeline, and
compared directly. Each family's score is the rms of its differences divided by its tolerance (a difference that small
counts as the same): a family at <= 1 matches him. The total is the mean over families, so every family counts.

Families (what makes him him: docs/PRINCE_IDENTITY.md, measured from this clip in November):
  spectrogram  80-band mel (60 Hz-16 kHz), every 10 ms, his loudness kept; each sound's frames count equally  3 dB
  bands        octave bands 125 Hz-16 kHz, each sound, re the phrase                                          2 dB
  loudness     every 10 ms, re the phrase's loudest                                                           1.5 dB
  hum          his harmonics H2..H8 re H1, each voiced sound (H1-H2, the cliff after H2)                       3 dB
  purity       harmonic vs between-harmonic energy in 0-0.5 / 0.5-1.5 / 1.5-2.5 / 2.5-3.5 kHz, each voiced sound
               (his HNR; breathiness)                                                                         3 dB
  mouth        F1, F2, F3 in each vowel and the r (his vowel space, his size), at its start, middle and end
               (his glides)                                                                                    5 %
  joins        how fast the sound changes (mel flux) through each join, +-30 ms (his slow, melting joins)     1 dB / 10 ms
  hiss         his s: centroid, peak, and level re the vowel before it                                        5 % / 2 dB
His pitch and each sound's place in time are taken from his clip, as before. Checked before use (12-15): his clip
scores 0 in every family; 1 % nudges to a mouth move the total by 0.1-0.16 (differences are 4-9); the hard-D version
(evolve1_stage1_g268) is caught (its second n 11 dB off his spectrogram, its joins too abrupt).
"""
from pathlib import Path

import numpy as np
import parselmouth as pm
import soundfile as sf

ROOT = Path(__file__).resolve().parents[2]
SR = 48000
X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)
TOL = dict(spectrogram=3.0, bands=2.0, loudness=1.5, hum=3.0, purity=3.0, mouth=5.0, joins=1.0, hiss=1.0)
VOWELS = ("ã", "ɐ˞", "ɹ", "ũ", "iː")
NOISY = ("ɕ", "p", "tʰ")
_N = 2048
_F = np.fft.rfftfreq(_N, 1 / SR)


def _mel_fb(n=1024):
    f = np.fft.rfftfreq(n, 1 / SR)
    m = lambda hz: 2595 * np.log10(1 + hz / 700); im = lambda mm: 700 * (10 ** (mm / 2595) - 1)
    e = im(np.linspace(m(60), m(16000), 82)); fb = np.zeros((80, len(f)))
    for i in range(80):
        lo, c, hi = e[i: i + 3]
        fb[i] = np.clip(np.minimum((f - lo) / (c - lo), (hi - f) / (hi - c)), 0, None)
    return fb


_FB = _mel_fb()


class Identity:
    def __init__(self, sounds, win):
        self.sounds, self.win = sounds, win
        a, b = win
        self.ft = np.arange(a, b - 0.0105, 0.01)                  # frame times (s): 10 ms frames over the stretch
        P = pm.Sound(X, SR).to_pitch_ac(time_step=0.005, pitch_floor=120, pitch_ceiling=900)
        self._pt, self._pf = P.xs(), P.selected_array["frequency"]
        # frame weights: each labelled sound's frames share one unit; frames between labels share one unit
        lab = np.full(len(self.ft), -1)
        for k, (_, s, e) in enumerate(sounds):
            lab[(self.ft + 0.005 >= s) & (self.ft + 0.005 < e)] = k
        w = np.zeros(len(self.ft))
        for k in set(lab):
            w[lab == k] = 1.0 / np.sum(lab == k)
        self.fw = w / w.sum()
        self.his = self.measure(X)

    # --- measuring -------------------------------------------------------------------------------------------------
    def f0(self, t):
        ok = self._pf > 0
        v = np.interp(t, self._pt[ok], self._pf[ok])
        near = np.min(np.abs(self._pt[ok][None, :] - np.atleast_1d(t)[:, None]), 1) < 0.01
        return np.where(near, v, np.nan)

    def _norm(self, y):
        a, b = self.win
        return y / np.sqrt(np.mean(y[int(a * SR): int(b * SR)] ** 2) + 1e-20)

    def measure(self, y):
        y = self._norm(np.r_[y, np.zeros(SR)])
        out = {}
        # spectrogram + loudness + joins (10 ms frames, 1024-point windows)
        fr = np.stack([y[int(t * SR): int(t * SR) + 1024] * np.hanning(1024) for t in self.ft])
        S = np.abs(np.fft.rfft(fr, axis=1)) ** 2
        out["mel"] = 10 * np.log10(S @ _FB.T + 1e-10)
        lv = 10 * np.log10(np.mean(fr ** 2, 1) + 1e-12)
        out["loud"] = lv
        out["flux"] = np.convolve(np.mean(np.abs(np.diff(out["mel"], axis=0)), 1), np.ones(3) / 3, "same")
        # per sound: octave bands; harmonics and purity (voiced); hiss (noisy)
        oct_e = [125 * 2 ** k for k in range(8)]
        tot = 10 * np.log10(np.mean(y[int(self.win[0] * SR): int(self.win[1] * SR)] ** 2) + 1e-20)
        bands, harm, pur, hiss = [], [], [], {}
        for lab, s, e in self.sounds:
            seg = y[int(s * SR): int(e * SR)]
            P = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR)
            P /= len(seg)
            bands.append([10 * np.log10(P[(f >= lo) & (f < lo * 2)].sum() + 1e-20) - tot for lo in oct_e])
            if lab in NOISY:
                m = f > 500; c = float(np.sum(f[m] * P[m]) / np.sum(P[m]))
                k = max(1, int(300 / (f[1] - f[0])))                         # the peak of a 300 Hz-smoothed spectrum
                Ps = np.convolve(P, np.ones(k) / k, "same"); pk = float(f[m][np.argmax(Ps[m])])
                hiss[lab] = (c, pk)
                harm.append(None); pur.append(None)
                continue
            hs, ps = [], []
            for t in np.arange(s + 0.01, e - 0.01 - _N / SR / 2, 0.01):
                f0 = float(self.f0(t + _N / SR / 2)[0])
                if not np.isfinite(f0):
                    continue
                x = y[int(t * SR): int(t * SR) + _N] * np.hanning(_N)
                Z = np.abs(np.fft.rfft(x)) ** 2
                h = [Z[(_F > k * f0 - f0 / 4) & (_F < k * f0 + f0 / 4)].max() for k in range(1, 9)]
                hs.append(10 * np.log10(np.array(h[1:]) / h[0] + 1e-20))
                fk = _F / f0; near = np.abs(fk - np.round(fk)) < 0.25; mid = np.abs(fk - np.round(fk)) > 0.35
                row = []
                for lo, hi in ((60, 500), (500, 1500), (1500, 2500), (2500, 3500)):
                    bnd = (_F >= lo) & (_F < hi)
                    row.append(10 * np.log10(Z[bnd & near].mean() / (Z[bnd & mid].mean() + 1e-30) + 1e-20))
                ps.append(row)
            harm.append(np.median(hs, 0) if hs else None); pur.append(np.median(ps, 0) if ps else None)
        out["bands"], out["harm"], out["pur"], out["hiss"] = np.array(bands), harm, pur, hiss
        # the s's level re the vowel before it
        for k, (lab, s, e) in enumerate(self.sounds):
            if lab in NOISY and k > 0:
                _, ps_, pe_ = self.sounds[k - 1]
                lvl = lambda a, b: 10 * np.log10(np.mean(y[int(a * SR): int(b * SR)] ** 2) + 1e-20)
                out["hiss"][lab] = out["hiss"][lab] + (lvl(s, e) - lvl(ps_, pe_),)
        # formants (Burg, as docs/PRINCE_IDENTITY.md): F1-F3 at start / middle / end of each vowel and the r
        snd = pm.Sound(y, SR)
        Fm = snd.to_formant_burg(time_step=0.005, max_number_of_formants=5, maximum_formant=8000)
        fm = []
        for lab, s, e in self.sounds:
            if lab not in VOWELS:
                continue
            d = e - s
            for a_, b_ in ((s + 0.1 * d, s + 0.3 * d), (s + 0.4 * d, s + 0.6 * d), (e - 0.3 * d, e - 0.1 * d)):
                tt = np.arange(a_, b_ + 1e-9, 0.005)
                fm.append([np.nanmedian([Fm.get_value_at_time(i, t) for t in tt]) for i in (1, 2, 3)])
        out["form"] = np.array(fm)
        return out

    # --- comparing -------------------------------------------------------------------------------------------------
    def compare(self, y, m=None):
        """m: this render's measure(), if already made (the same numbers, measured once)."""
        if not np.all(np.isfinite(y)) or np.sqrt(np.mean(y ** 2)) < 1e-12:
            return None
        m, h = (self.measure(y) if m is None else m), self.his
        fam = {}
        floor = h["mel"].max() - 60
        d = np.abs(np.maximum(m["mel"], floor) - np.maximum(h["mel"], floor)).mean(1)
        fam["spectrogram"] = float(np.sqrt(np.sum(self.fw * d ** 2))) / TOL["spectrogram"]
        fam["bands"] = float(np.sqrt(np.mean((np.maximum(m["bands"], -60) - np.maximum(h["bands"], -60)) ** 2))) / TOL["bands"]
        L, Lh = np.maximum(m["loud"] - m["loud"].max(), -45), np.maximum(h["loud"] - h["loud"].max(), -45)
        fam["loudness"] = float(np.sqrt(np.sum(self.fw * (L - Lh) ** 2))) / TOL["loudness"]
        hd = [np.maximum(a, -60) - np.maximum(b, -60) for a, b in zip(m["harm"], h["harm"]) if a is not None and b is not None]
        fam["hum"] = float(np.sqrt(np.mean(np.concatenate(hd) ** 2))) / TOL["hum"] if hd else 10.0
        pd = [a - b for a, b in zip(m["pur"], h["pur"]) if a is not None and b is not None]
        fam["purity"] = float(np.sqrt(np.mean(np.concatenate(pd) ** 2))) / TOL["purity"] if pd else 10.0
        r = 100 * np.log(np.where(np.isfinite(m["form"]), m["form"], 1.0) / h["form"])
        r = np.where(np.isfinite(m["form"]) & np.isfinite(h["form"]), r, 30.0)       # a formant not found: 30 %
        fam["mouth"] = float(np.sqrt(np.mean(np.clip(r, -60, 60) ** 2))) / TOL["mouth"]
        jd = []
        for k in range(len(self.sounds) - 1):
            b = 0.5 * (self.sounds[k][2] + self.sounds[k + 1][1])
            sel = np.abs(self.ft[1:] - b) <= 0.03
            jd.append(m["flux"][sel] - h["flux"][sel])
        fam["joins"] = float(np.sqrt(np.mean(np.concatenate(jd) ** 2))) / TOL["joins"]
        hs = []
        for lab, v in h["hiss"].items():
            u = m["hiss"][lab]
            hs += [100 * np.log(u[0] / v[0]) / 5.0, 100 * np.log(u[1] / v[1]) / 5.0] + ([(u[2] - v[2]) / 2.0] if len(v) > 2 else [])
        fam["hiss"] = float(np.sqrt(np.mean(np.square(hs)))) if hs else 0.0
        fam = {k: min(v, 50.0) for k, v in fam.items()}
        soft = lambda v: v if v <= 5 else 5 * (1 + np.log(v / 5))   # far beyond his (x5 the tolerance): compressed,
        return dict(families=fam, score=float(np.mean([soft(v) for v in fam.values()])))   # so one family can't drown the rest

    def per_sound(self, y, m=None):
        """For reports: each sound's spectrogram distance (dB) and loudness difference (dB) vs his."""
        m, h = (self.measure(y) if m is None else m), self.his; floor = h["mel"].max() - 60
        d = np.abs(np.maximum(m["mel"], floor) - np.maximum(h["mel"], floor)).mean(1)
        L, Lh = m["loud"] - m["loud"].max(), h["loud"] - h["loud"].max()
        out = []
        for lab, s, e in self.sounds:
            sel = (self.ft + 0.005 >= s) & (self.ft + 0.005 < e)
            out.append((lab, round(float(d[sel].mean()), 1), round(float((L - Lh)[sel].mean()), 1)))
        return out
