# Step 1 report: his clip's error bars (the yardstick)

WORKPLAN Step 1, done 2026-12-15 17:23 UTC. Code: `prince_voice/onemouth/measure.py`,
`scripts/onemouth/step1_errorbars.py`. Numbers: `analysis/onemouth/step1_clip.json` and `.npz`, the self-test in
`step1_selftest.json`. Pictures: `step1_harmonics.png`, `step1_detectable.png`, `step1_background.png`.

**What it is:** every harmonic of every 3 cycles of his voice, read straight from the waveform, each with an error
bar saying how sure the clip is about it. From here on, every judgement ("does this detail matter?", "does this
mouth survive?") is measured in these error bars.

## 1. The measuring tool was tested first, on a fake recording with known answers

The fake had his pitch track and voiced stretches, jitter ~1.2 %, shimmer ~0.3 dB, speech-like resonances, and
background noise with the same spectrum and level as his pause.

| Test | Result | Pass? |
|---|---|---|
| Readings within 2 error bars of the truth (target ≥ 95 %) | **96.0 %** overall (5,079 readings); 95-97 % in every signal-strength class | yes |
| Readings within 1 error bar (expected ~68 %) | 81 %: the bars are slightly cautious, never too small | yes |
| Bias | under 0.15 dB in every class | yes |
| Readings "at the background" (upper limits only): truth really below the limit | 96 % | yes |
| Cycle marks: typical error | 0.07-0.08 ms (both methods) | yes |
| Cycle marks: share of cycles off by more than 0.5 ms | 21-23 % (both methods) | **individual closing instants are not trustworthy as values** |
| Jitter (true 1.2-1.4 %) | read 1.0-3.0 %: right in steady stretches, **too high by up to 1.5 points** where the resonances move fast | partly |

**Two fixes the self-test forced (before the tool touched his clip):**
- Harmonics just above the background were overstated by ~17 dB on average. That's because pure background passes
  "2 × the background" about 2 % of the time, and there are thousands of readings. **A reading must now be at
  least 10 dB above the background to count as a value.** Below that, it is only an upper limit ("his harmonic is
  no louder than this"). Pure background passes 10 dB only 0.005 % of the time.
- The second cycle-mark method (SEDREAMS) cannot measure jitter at his pitch: it misses or adds cycles. Jitter is
  now read by waveform matching (Titze & Liang 1993) and by Praat, and the two must agree.

## 2. His clip

**The two channels are the same recording** (they differ by −58 dB), so the mono mix is the clip.

**His cycles.** 465 cycles in 4 voiced runs. The two methods put the closing instant at a constant 0.7 ms apart (a
convention: where in the cycle each puts its mark). Beyond that, they disagree by 0.20 ms on a typical cycle and
0.07 ms on a typical cycle's length.

**His steadiness (a correction).** In every steady sound, his jitter is **0.2-0.5 %**. All three readings (Praat
marks, waveform matching, Praat's standard) agree within 0.1 point:

| Sound | ã | n | ɐ˞ | ɹ | m | ũ | n | iː (×4) | opening nː | fades |
|---|---|---|---|---|---|---|---|---|---|---|
| Jitter (%) | 0.5 | 0.2 | 0.3 | 0.3-0.4 | 0.4 | 0.4-0.5 | 0.6-0.8 | 0.2-0.4 | 1.5 | 1.3-2.2 |
| Shimmer (dB) | 0.68 | 0.20 | 0.37 | 0.40 | 0.23 | 0.64 | 0.67 | 0.23-0.49 | 0.60 | 0.9-1.7 |

- The plan's table (3b.1) said "jitter 0.9-2 %". That is too high for his steady sounds. It holds only for his
  opening hum and his fades, where the self-test shows the tool reads up to 1.5 points high anyway.
- PRINCE_IDENTITY's 0.7 % overall (with 0.1-0.5 % in sounds) is consistent with this.
- **For Step 3a:** a fold model must be this steady in his vowels, and no steadier than the clip shows.

**How much of him the clip holds.** These are harmonics more than 10 dB above the background, i.e. real values:

| Sound | Usable harmonics | Where the clip goes blind |
|---|---|---|
| iː (the four) | 18-23 of 19-29 | almost nowhere: they are measured to 8 kHz, with gaps near 1.5-2 kHz and 5.5-6.5 kHz |
| ã | 25 of 33 | above ~5.5 kHz |
| ɐ˞ | 22 of 36 | above ~4.5 kHz |
| ũ | 18 of 29 | 2-3.5 kHz and above 5.5 kHz (only 3.5-5 kHz in between holds a little) |
| n (three) | 12-17 | above ~2-3 kHz |
| m | 11 of 34 | above 2 kHz |
| ɹ | 12 of 37 | above 2.5 kHz |
| opening nː | 8 of 22 | above 1 kHz, except near 2-2.5 kHz |
| the fades | 1-8 | above 1 kHz |

**How small a change the clip can detect** (1 error bar), where his harmonics are above the background:
- below 1 kHz: 0.2-0.9 dB;
- 1-2 kHz: 0.7-3 dB;
- 2-5 kHz: 1.5-5 dB.

Where his sound sits at the background, the clip says only "no louder than this". A mouth that makes more there is
wrong; a mouth that makes less is not caught.

**Hiss and bursts** (per band, above the background, with the error bar of the average):
- **ɕ:** 30-38 dB above the background from 3 to 16 kHz, read to ±0.8 dB. Its voicing underneath is measured as
  harmonics only below 1 kHz.
- **the two t's:** 40-44 dB above the background at 3-8 kHz, ±1.3-1.8 dB.
- **p:** 18-40 dB above, ±0.9-1.6 dB.

## 3. What this means for the next steps

- **The yardstick exists.** Every harmonic of every 3 cycles now has an error bar, and every value or upper limit
  is marked as which it is.
- **His vowels hold the most information:** the iː's, the ã and the ɐ˞, to 4.5-8 kHz.
- **His nasals and fades hold little above 2 kHz.** Their upper limits still count: a mouth must not be louder there
  than he is.
- **The room and the microphone are not yet taken out.** That is Step 6, as planned.
- **Next: Step 2,** whether the engine resolves a mouth his size, judged against these error bars.
