"""Diction cell: how a phoneme recogniser hears each of his sounds, model vs his clip (the measure checkpoint 8's
perceptual tuning used, scripts/listen/perc.py judge(): facebook/wav2vec2-lv-60-espeak-cv-ft, per-sound
phoneme distribution, Jensen-Shannon distance to the clip's for the same stretch). Loads only the recogniser.

    D = Diction(); D.per_sound(y, segs) -> {name: JS distance}; D.heard(y, s, e) -> top phonemes
"""
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from scipy.signal import resample_poly
from transformers import Wav2Vec2FeatureExtractor, Wav2Vec2ForCTC

ROOT = Path(__file__).resolve().parents[2]
SR, SR16 = 48000, 16000
_PH = "facebook/wav2vec2-lv-60-espeak-cv-ft"


class Diction:
    def __init__(self, phrases):
        torch.set_num_threads(1)
        # the audio front-end and the phoneme list only (the tokenizer would need the espeak program to turn text into
        # phonemes, which this measure never does)
        import json
        from huggingface_hub import hf_hub_download
        self.proc = Wav2Vec2FeatureExtractor.from_pretrained(_PH); self.model = Wav2Vec2ForCTC.from_pretrained(_PH).eval()
        voc = json.load(open(hf_hub_download(_PH, "vocab.json")))
        self.vocab = {v: k for k, v in voc.items()}; self.blank = voc.get("<pad>", 0)
        self.phr = [(ph[0][1] - 0.02, ph[-1][2] + 0.03) for ph in phrases]
        X, _ = sf.read(ROOT / "reference/source/prince_reference.wav"); X = X.mean(1)
        self.PX = self.probs(X)

    def _w16(self, y):   # the phrases, at the clip's loudness reference (as perc.judge)
        ph = np.concatenate([y[int(a * SR): int(b * SR)] for a, b in self.phr])
        return resample_poly(y / np.sqrt(np.mean(ph ** 2) + 1e-20) * 0.05, 1, 3)

    def probs(self, y):
        with torch.no_grad():
            x = self.proc(self._w16(y), sampling_rate=SR16, return_tensors="pt").input_values
            return torch.softmax(self.model(x).logits[0], -1).numpy()

    def dist(self, P, s, e):
        k = slice(int(s / 0.02), max(int(s / 0.02) + 1, int(round(e / 0.02))))
        p = P[k].mean(0).copy(); p[self.blank] = 0
        return p / max(p.sum(), 1e-9)

    def js(self, P, s, e):
        p, q = self.dist(self.PX, s, e), self.dist(P, s, e); m = 0.5 * (p + q)
        kl = lambda a, b: float(np.sum(a * (np.log(a + 1e-9) - np.log(b + 1e-9))))
        return 0.5 * kl(p, m) + 0.5 * kl(q, m)

    def per_sound(self, y, segs):
        P = self.probs(y)
        return {f"{l}@{s:.2f}": self.js(P, s, e) for l, s, e in segs}

    def heard(self, y, s, e, n=3, P=None):
        P = self.probs(y) if P is None else P
        d = self.dist(P, s, e)
        return " ".join(f"{self.vocab[int(i)]}:{d[i]:.2f}" for i in np.argsort(-d)[:n])
