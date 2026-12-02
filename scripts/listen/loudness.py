"""Loudness pattern of a sound, as the ear hears it, vs his (Da Boss, 2026-12-02: the search scored on loudness and
pronunciation).

How loud each part of the spectrum is, the way the ear takes it in: power in each critical band (Zwicker's
Bark bands up to 12 kHz), weighted by the ear's sensitivity (A-weighting at the band's centre), compressed like
loudness (specific loudness ~ intensity^0.23, Zwicker), with everything under his recording's own noise floor
carrying no loudness (it is inaudible in his clip and must not be copied). The distance between two sounds:
how much of his loudness is in the wrong place, sum |N_model - N_his| / sum N_his (0 = the same pattern).

    L = Loudness(clip, sr); L.pattern(w) -> specific loudness per band; L.distance(w_model, w_his)
"""
import numpy as np

EDGES = np.array([20, 100, 200, 300, 400, 510, 630, 770, 920, 1080, 1270, 1480, 1720, 2000, 2320, 2700, 3150,
                  3700, 4400, 5300, 6400, 7700, 9500, 12000], float)
EXP = 0.23


def _a_weight(f):
    f2 = f ** 2
    ra = 12194.0 ** 2 * f2 ** 2 / ((f2 + 20.6 ** 2) * np.sqrt((f2 + 107.7 ** 2) * (f2 + 737.9 ** 2)) * (f2 + 12194.0 ** 2))
    return (ra / 0.7943) ** 2   # power gain, 0 dB at 1 kHz


def band_power(w, sr):
    """Power per critical band (power spectral density x bandwidth; independent of the window's length)."""
    w = np.asarray(w, float); win = np.hanning(len(w))
    S = np.abs(np.fft.rfft(w * win)) ** 2 / (sr * np.sum(win ** 2)); f = np.fft.rfftfreq(len(w), 1 / sr)
    return np.array([S[(f >= lo) & (f < hi)].mean() * (hi - lo) if np.any((f >= lo) & (f < hi)) else 0.0
                     for lo, hi in zip(EDGES[:-1], EDGES[1:])])


class Loudness:
    def __init__(self, clip, sr, L_s=0.04, n=6):
        self.sr = sr
        fc = np.sqrt(EDGES[:-1] * EDGES[1:]); self.wgt = _a_weight(fc)
        L = int(L_s * sr); hop = L // 2   # his recording's noise floor: the mean of its quietest windows
        e = np.array([np.mean(clip[i:i + L] ** 2) for i in range(0, len(clip) - L, hop)])
        self.floor = np.mean([band_power(clip[i * hop: i * hop + L], sr) for i in np.argsort(e)[:n]], axis=0)

    def pattern(self, w):
        p = band_power(w, self.sr) * self.wgt; t = self.floor * self.wgt
        return np.maximum(0.0, p ** EXP - t ** EXP)

    def distance(self, w_model, w_his):
        nm, nh = self.pattern(w_model), self.pattern(w_his)
        return float(np.sum(np.abs(nm - nh)) / max(np.sum(nh), 1e-30))
