"""The judge for the evolution (Da Boss 12-14: "go back to the algorithm concept ... with the clip as the goal").

The overnight tuning's listener-models (docs/OVERNIGHT_REPORT.md, scripts/listen/perc.py), aimed at one phrase of
his clip. Each measure compares a render with his clip over the same stretch, on the clip's timeline:
  diction   per sound: how differently a phoneme recogniser (wav2vec2 lv-60 espeak) hears ours and his (Jensen-
            Shannon, 0 .. 0.69), mean over his sounds; `worst` = mean of the 4 worst
  speaker   WavLM speaker-verification likeness to his clip (0..1)
  age       apparent age (audeering), years away from his clip's
  envelope  loudness every 10 ms vs his (dB rms; quiet parts included)
  warmth    energy below 600 Hz vs 600-3000 Hz in his voiced sounds, dB away from his
  timbre    third-octave balance to 12.8 kHz in his voiced sounds, rms dB away from his (tinny / muffled / hiss)
  spec      mel spectrogram, frame by frame, dB away from his (80 bands to 16 kHz, his loudness kept)
  mos       predicted naturalness (torchaudio SQUIM), how far below his clip's
  words     the whole phrase: how unlikely the recogniser finds his clip's own reading of it ("nadʌmuːnis") in ours
            (CTC, per sound; his clip 0.42), above his clip's
One number (lower is better), the overnight weights except (12-14, run 1's lesson): `words` added and weighted so
being heard as his sounds leads; naturalness 1.0 (was 1.5); apparent age: run 1 (scored on one window, 0.3 / year)
picked lucky readings (1 % nudges moved it +-5.5 years near the start) while losing his words; run 2 (unscored)
drifted to an adult voice (~57 years, steady to +-1.2; his clip 16.6). So (run 2, generation 50 on): the mean over
3 windows, free within +-5 years of his, 0.15 / year beyond (rule 0: he is small).
Numbers are advisory: Da Boss's ear is the judge.
"""
import os
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
import torch.nn as nn
from scipy.signal import resample_poly

ROOT = Path(__file__).resolve().parents[2]
torch.set_num_threads(int(os.environ.get("TORCH_THREADS", "4")))
from transformers import (AutoFeatureExtractor, Wav2Vec2ForCTC, Wav2Vec2Model, Wav2Vec2PreTrainedModel,  # noqa: E402
                          Wav2Vec2Processor, WavLMForXVector)
import torchaudio  # noqa: E402

SR, SR16 = 48000, 16000
X = sf.read(ROOT / "reference/source/prince_reference.wav")[0].mean(1)


class _Head(nn.Module):
    def __init__(self, c, n):
        super().__init__()
        self.dense = nn.Linear(c.hidden_size, c.hidden_size); self.dropout = nn.Dropout(c.final_dropout)
        self.out_proj = nn.Linear(c.hidden_size, n)

    def forward(self, x):
        return self.out_proj(self.dropout(torch.tanh(self.dense(self.dropout(x)))))


class AgeGender(Wav2Vec2PreTrainedModel):
    def __init__(self, c):
        super().__init__(c)
        self.config = c; self.wav2vec2 = Wav2Vec2Model(c); self.age = _Head(c, 1); self.gender = _Head(c, 3); self.post_init()

    def forward(self, x):
        h = self.wav2vec2(x)[0].mean(1)
        return self.age(h), torch.softmax(self.gender(h), 1)


_PH = "facebook/wav2vec2-lv-60-espeak-cv-ft"
ph_proc = Wav2Vec2Processor.from_pretrained(_PH); ph_model = Wav2Vec2ForCTC.from_pretrained(_PH).eval()
VOCAB = {v: k for k, v in ph_proc.tokenizer.get_vocab().items()}; BLANK = ph_proc.tokenizer.pad_token_id
sv_fe = AutoFeatureExtractor.from_pretrained("microsoft/wavlm-base-plus-sv")
sv_model = WavLMForXVector.from_pretrained("microsoft/wavlm-base-plus-sv").eval()
_AG = "audeering/wav2vec2-large-robust-24-ft-age-gender"
ag_proc = Wav2Vec2Processor.from_pretrained(_AG); ag_model = AgeGender.from_pretrained(_AG).eval()
_MOS = torchaudio.pipelines.SQUIM_SUBJECTIVE.get_model().eval()
# non-matching clean speech for SQUIM: the SPARC tool's own voice (as the overnight's out/listen/SPARC.wav)
_MOS_REF = torch.tensor(sf.read(ROOT / "reference/archive/sparc_resynth_his_movements.wav")[0], dtype=torch.float32)[None]

AGE_WIN = [(0.0, 0.0), (0.02, -0.02), (0.04, -0.04)]
AGE_FREE = 5.0     # years either side of his clip's apparent age that cost nothing
# Stage 1 (Da Boss 12-14 on evolve1_g74: "one problem at a time. Keep working until he says the right phonemes at
# least"): his phonemes lead; his voice's quality (speaker, timbre, warmth, naturalness) only guards, at half weight.
# Was: diction 14, worst 6, words 3, speaker 2, warmth 0.3, timbre 0.5, mos 1.0.
W = dict(diction=20.0, worst=8.0, words=8.0, age=0.15, speaker=1.0, spec=0.2, envelope=0.3, warmth=0.15, timbre=0.25, mos=0.5)
QUIET = ("ɕ", "tʰ", "p", "_")


def to16(y):
    return resample_poly(y, 1, 3)


class Judge:
    """sounds: [(label, start, end)] on the clip's timeline; win: (a, b) seconds, the stretch judged."""

    def __init__(self, sounds, win):
        self.sounds, self.win = sounds, win
        self.voiced = [(l, s, e) for l, s, e in sounds if l not in QUIET]
        self._mel_fb = None
        c = self._prep(X)
        ids = c["P"].argmax(1); self.his_ids, prev = [], None
        for i in ids:
            if i != prev and i != BLANK:
                self.his_ids.append(int(i))
            prev = i
        self.clip = dict(words=self._words(c["P"]), P=c["P"], dist=[self._seg(c["P"], s, e) for _, s, e in sounds], sv=c["sv"], age=c["age"],
                         env=self._env(X), warm=self._warmth(X), tb=self._tb(X), mel=self._mel(X), mos=c["mos"])

    # --- pieces ------------------------------------------------------------------------------------------------
    def _w(self, y):
        a, b = self.win
        return y[int(a * SR): int(b * SR)]

    def _prep(self, y, full=True):
        """Recogniser posteriors on the clip's timeline (0 .. win end), speaker vector, age, naturalness."""
        a, b = self.win
        w = y[: int(b * SR)]; w = w / np.sqrt(np.mean(self._w(y) ** 2) + 1e-20) * 0.05
        w16 = to16(w); p16 = to16(self._w(y) / np.sqrt(np.mean(self._w(y) ** 2) + 1e-20) * 0.05)
        with torch.no_grad():
            x = ph_proc(w16, sampling_rate=SR16, return_tensors="pt").input_values
            P = torch.softmax(ph_model(x).logits[0], -1).numpy()
            e = sv_model(**sv_fe(p16, sampling_rate=SR16, return_tensors="pt")).embeddings[0]
            sv = (e / e.norm()).numpy()
            ages = []
            for da, db in AGE_WIN:   # the age model is jumpy: its mean over 3 windows of the stretch
                seg = y[int(max(a + da, 0) * SR): int((b + db) * SR)]
                seg = to16(seg / np.sqrt(np.mean(seg ** 2) + 1e-20) * 0.05)
                ag, _ = ag_model(ag_proc(seg, sampling_rate=SR16, return_tensors="pt").input_values)
                ages.append(float(ag[0, 0]) * 100)
            mos = float(_MOS(torch.tensor(p16, dtype=torch.float32)[None], _MOS_REF)) if full else None
        return dict(P=P, sv=sv, age=float(np.mean(ages)), mos=mos)

    def _words(self, P):
        lp = torch.log(torch.tensor(P, dtype=torch.float32) + 1e-12)[:, None, :]
        T = torch.tensor(self.his_ids)[None]
        return float(torch.nn.functional.ctc_loss(lp, T, torch.tensor([lp.shape[0]]), torch.tensor([T.shape[1]]),
                                                  blank=BLANK, reduction="sum")) / T.shape[1]

    @staticmethod
    def _seg(P, s, e):
        k = slice(int(s / 0.02), max(int(s / 0.02) + 1, int(round(e / 0.02))))
        p = P[k].mean(0).copy(); p[BLANK] = 0
        return p / max(p.sum(), 1e-9)

    def _env(self, y):
        n = int(0.01 * SR); a, b = self.win
        out = np.array([10 * np.log10(np.mean(y[int(t * SR) - n: int(t * SR) + n] ** 2) + 1e-12)
                        for t in np.arange(a + 0.01, b - 0.01, 0.01)])
        return np.maximum(out - out.max(), -45.0)

    def _warmth(self, y):
        out = []
        for _, s, e in self.voiced:
            seg = y[int(s * SR): int(e * SR)]
            S = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))) ** 2; f = np.fft.rfftfreq(len(seg), 1 / SR)
            out.append(10 * np.log10(S[f < 600].sum() / (S[(f >= 600) & (f < 3000)].sum() + 1e-20)))
        return float(np.mean(out))

    _TBN = 2048
    _TBF = np.fft.rfftfreq(2048, 1 / SR)
    _TBE = [f for f in 200 * 2 ** (np.arange(0, 19) / 3) if f <= 12800]

    def _tb(self, y):
        out = []
        for _, s, e in self.voiced:
            for t in np.arange(s + 0.01, e - 0.01, 0.01):
                c = int(t * SR); S = np.abs(np.fft.rfft(y[c - 1024: c + 1024] * np.hanning(2048))) ** 2; S /= S.sum() + 1e-30
                out.append([10 * np.log10(S[(self._TBF >= lo) & (self._TBF < hi)].mean() + 1e-30)
                            for lo, hi in zip(self._TBE[:-1], self._TBE[1:])])
        return np.mean(out, 0)

    def _mel(self, y):
        """80-band mel spectrogram (60 Hz-16 kHz), 10 ms hop, dB, the stretch's loudness normalised to his."""
        if self._mel_fb is None:
            n = 1024; f = np.fft.rfftfreq(n, 1 / SR)
            m = lambda hz: 2595 * np.log10(1 + hz / 700); im = lambda mm: 700 * (10 ** (mm / 2595) - 1)
            edges = im(np.linspace(m(60), m(16000), 82))
            fb = np.zeros((80, len(f)))
            for i in range(80):
                lo, c, hi = edges[i: i + 3]
                fb[i] = np.clip(np.minimum((f - lo) / (c - lo), (hi - f) / (hi - c)), 0, None)
            self._mel_fb = fb
        w = self._w(y); w = w / np.sqrt(np.mean(w ** 2) + 1e-20)
        fr = np.lib.stride_tricks.sliding_window_view(w, 1024)[::480] * np.hanning(1024)
        S = np.abs(np.fft.rfft(fr, axis=1)) ** 2
        return 10 * np.log10(S @ self._mel_fb.T + 1e-10)

    # --- the judge -----------------------------------------------------------------------------------------------
    def judge(self, y, full=True):
        if not np.all(np.isfinite(y)) or np.sqrt(np.mean(self._w(y) ** 2)) < 1e-12:
            return None
        c = self._prep(y, full)
        dd = []
        for (l, s, e), p in zip(self.sounds, self.clip["dist"]):
            q = self._seg(c["P"], s, e); m = 0.5 * (p + q)
            kl = lambda a, b: float(np.sum(a * (np.log(a + 1e-9) - np.log(b + 1e-9))))
            dd.append(0.5 * kl(p, m) + 0.5 * kl(q, m))
        v = np.sort(dd)[::-1]
        M, Mc = self._mel(y), self.clip["mel"]; n = min(len(M), len(Mc))
        floor = Mc[:n].max() - 60
        spec = float(np.mean(np.abs(np.maximum(M[:n], floor) - np.maximum(Mc[:n], floor))))
        o = dict(diction=float(np.mean(dd)), worst=float(np.mean(v[:4])), speaker=float(np.dot(self.clip["sv"], c["sv"])),
                 age=c["age"], envelope=float(np.sqrt(np.mean((self._env(y) - self.clip["env"]) ** 2))),
                 warmth=self._warmth(y) - self.clip["warm"], timbre=float(np.sqrt(np.mean((self._tb(y) - self.clip["tb"]) ** 2))),
                 spec=spec, mos=c["mos"], words=self._words(c["P"]), per_sound=dd)
        o["score"] = self.score(o)
        return o

    def score(self, o):
        return float(W["diction"] * o["diction"] + W["worst"] * o["worst"] + W["words"] * max(0.0, o["words"] - self.clip["words"])
                     + W["age"] * max(0.0, abs(o["age"] - self.clip["age"]) - AGE_FREE)
                     + W["speaker"] * (1 - o["speaker"]) + W["spec"] * o["spec"] + W["envelope"] * o["envelope"]
                     + W["warmth"] * abs(o["warmth"]) + W["timbre"] * o["timbre"]
                     + W["mos"] * max(0.0, self.clip["mos"] - (o["mos"] if o["mos"] is not None else self.clip["mos"])))

    def heard(self, y, top=2):
        """What the recogniser hears in each of his sounds (for reports)."""
        P = self._prep(y, full=False)["P"]
        return [" ".join(f"{VOCAB[int(i)]}:{self._seg(P, s, e)[i]:.2f}" for i in np.argsort(-self._seg(P, s, e))[:top])
                for _, s, e in self.sounds]

    def phone_errors(self, y):
        """Phone edit distance between what the recogniser hears in ours and in his clip ("nadʌmuːnis")."""
        P = self._prep(y, full=False)["P"]; ids = P.argmax(1); got, prev = [], None
        for i in ids:
            if i != prev and i != BLANK:
                got.append(int(i))
            prev = i
        a, b = got, self.his_ids; d = list(range(len(b) + 1))
        for i in range(1, len(a) + 1):
            p, d[0] = d[0], i
            for j in range(1, len(b) + 1):
                p, d[j] = d[j], min(d[j] + 1, d[j - 1] + 1, p + (a[i - 1] != b[j - 1]))
        return d[-1]

    def transcript(self, y):
        P = self._prep(y, full=False)["P"]; ids = P.argmax(1); out = []; prev = None
        for i in ids:
            if i != prev and i != BLANK:
                out.append(VOCAB[int(i)])
            prev = i
        return "".join(out)
