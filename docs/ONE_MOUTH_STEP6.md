# Step 6 report: all the measurements of his clip

WORKPLAN Step 6, 2026-12-16 02:05-06:30 UTC (including an hour lost to a stalled run). A REPORT point.

**Code:** `scripts/onemouth/step6_measure.py` (CLI words: `chain`, `room`, `codec`, `shape`, `plots`).

**Numbers:** `analysis/onemouth/step6_chain.json`, `step6_codec.json`, `step6_room.json`, `step6_shape.json`.

**Pictures:** `step6_sounds.png` (every sound), `step6_joins.png`, `step6_room.png`.

Step 1 already measured every harmonic of every 3 cycles, with error bars, and the hiss per band. Step 6 adds:
- the recording chain;
- the room;
- how each sound starts and stops;
- the joins;
- the hiss and bursts at finer grain;
- what can and cannot be known about the microphone.

None of it is applied to the clip, and none of it is added to a mouth's sound (plan 3.4).

## 6.1 The recording chain: his clip came through a lossy codec

| Measured | Result |
|---|---|
| Format | 48 kHz, 16-bit, two identical channels (Step 1) |
| Clipping | none: the peak is −12.2 dBFS |
| **A brick-wall low-pass at 15.5 kHz** | His loud frames have content up to 15.25-15.5 kHz, then nothing. **The room's background drops 12 dB at the same frequency**, so the cut was applied after recording, digitally. That is a lossy encoder's signature (phone or video audio). |
| **A stretch below the room's own floor** | 2.028-2.034 s, 6 ms just before the second t's release: −85 to −88 dBFS with 15-25 % exact zeros, where the room's floor is never below −76 elsewhere. A room's noise does not stop when he closes his mouth. Encoders zero quiet content just before a sharp attack. |
| A low cut | The background falls ~10 dB per octave below ~60 Hz (−91 dB at 65-150 Hz; −104.5 at 20-40; −110 below 20) |
| The background over time | first 40 ms: 3-6 dB below the pause; just before the p: within 2.5 dB of it; after his last fade (2.40-2.50 s): 6-8 dB above it |

**How much the codec moves his readings,** measured: Step 1's fake (his pitch track, a moving mouth, his background)
put through ffmpeg's AAC encoder and measured again (`step6_codec.json`). ffmpeg's encoder cuts at 12.5 kHz at
64 kbit/s and 18 kHz at 96 kbit/s (two channels, as his clip), so his clip's encoder lies between the two:

| AAC, two channels | Low-pass | Median change | 95 % of readings within | Readings moved by more than 1 error bar |
|---|---|---|---|---|
| 64 kbit/s (harsher than his) | 12.5 kHz | 0.32 dB | 1.7 dB = 2.1 error bars | 17.5 % |
| 96 kbit/s (gentler than his) | 18 kHz | 0.15 dB | 0.7 dB = 0.9 error bars | 4.0 % |

**What this means:**
- **His harmonics up to 8 kHz are inside the codec's band.** The codec moves a typical reading by 0.15-0.3 dB, and
  4-18 % of readings by more than their error bar. That is not all inside Step 1's error bars, but it stays inside
  the game's margin of 3. **Step 7's fake recordings must go through a codec like it.**
- **Faint readings are the least trustworthy.** A codec spends fewest bits where the sound is weakest. Step 1
  already counts nothing within 10 dB of the background as a value.
- **Quiet tails can be cut short.** That limits what the endings can say about the room (6.2).
- **The background is not one fixed level.** Step 1's error bars assume the pause's level everywhere. Across the
  quiet stretches it varies from −6 to +8 dB around that, which matters only for harmonics within ~10-16 dB of it.

## 6.2 The room: at least ~15 dB below his direct sound; its exact strength is not measurable from this clip

**(a) From how the endings die away.**
- **No sound in his clip ends abruptly into silence.** His fades ramp down over 20-40 ms. The ɕ tapers at about
  0.5 dB/ms. Each release runs into 20-40 ms of breathy noise and then voicing.
- **What they do show:** at its steepest, while still well above the background, each ending falls 3.4-5.5 dB per
  ms (60 dB in 11-18 ms) somewhere in 0.5-4 kHz.
  - Within 5 ms of its peak, a release falls 13-21 dB at 0.25-2 kHz.
  - After the ɕ (90 ms of steady hiss, long enough for a room's echo to build up fully), the sound falls 11-15 dB
    within 5 ms at 0.25-4 kHz.
- **So any room is at least ~11-15 dB below the direct sound.**
- The slow tails (0.3-0.5 dB per ms) fit either his own ramp-downs or a room with T60 0.12-0.2 s. One clip can't tell
  which, and the codec may have cut quiet tails short.

**(b) From the room's ripple on his harmonics.**
- **The idea:** a room's echo adds to each harmonic a small copy of itself with a random strength and timing. That
  makes a fine ripple across frequency, a few tens of hertz wide. As his pitch glides, each harmonic slides through
  the ripple, and its level wobbles. Higher harmonics slide further and wobble more. A smooth filter (the microphone)
  cannot do this.
- **The statistic:**
  - each harmonic's level relative to his first (his shimmer moves all of them together, so it cancels);
  - as second differences over frames 3 cycles apart;
  - only harmonics more than 25 dB above the background;
  - split by frequency band and by how far the harmonic slid between frames.
- **Tested first on fake recordings with known rooms** (Step 1's fake with his jitter, 0.35 %), through rooms 30,
  20, 15 and 10 dB below the direct sound, at T60 0.15 and 0.3 s (`step6_room.json`; picture `step6_room.png`):

| Spread (dB, one frame) at 1-2 kHz, by how far the harmonic slid | 0-5 Hz | 5-15 Hz | 15-40 Hz |
|---|---|---|---|
| fakes, no room (two seeds) | 0.39-0.47 | 0.53-0.62 | 0.77-1.03 |
| fake, room 30 dB below (T60 0.15 / 0.3 s) | 0.36 / 0.38 | 0.57 / 0.58 | 1.06 / 1.15 |
| fake, room 20 dB below | 0.42 / 0.49 | 0.65 / 0.70 | 1.60 / 1.63 |
| fake, room 15 dB below | 0.50 / 0.60 | 0.74 / 0.89 | 1.69 / 1.95 |
| fake, room 10 dB below | 0.59 / 0.77 | 0.90 / 1.08 | 2.45 / 2.71 |
| **his clip** | **1.34** | **1.41** | **2.18** |

- **The test works:** a room 10 dB below is plain, 15 dB below shows, and 20-30 dB below hardly shows.
- **His clip shows the fingerprint,** in every band: the spread grows with how far the harmonic slides. It still
  grows in the steady middles of his sounds, away from the joins (`his_clip_steady`).
- **But his clip also has more spread than any fake where nothing slides:**
  - 1.3 dB at 1-2 kHz and 1.8 dB at 2-4 kHz, where no room in the fakes exceeds 0.8 and 0.9;
  - at 2-4 kHz it grows with sliding more than even the room 10 dB below makes.
  So something besides a room moves his harmonics frame to frame. Candidates: his breath noise (the fakes have
  none), the codec (above), and his mouth moving while his pitch glides. That part is already inside Step 1's error
  bars, which come from the same frame-to-frame changes.
- **Below 1 kHz**, the cleanest band, his clip falls mostly between the no-room fakes and the room 15 dB below,
  close to the room 20 dB below (0.58 / 1.13 / 1.63 dB, against 0.46 / 1.08 / 1.22 for the room 20 dB below, T60 0.3 s).

**The room, measured:** at least ~15 dB below his direct sound, and possibly much less. Its exact strength is not
measurable from this clip; the endings and the ripple agree on that bound.

**Why it still matters:**
- A room 15-20 dB below would put a ripple of 0.6-1.1 dB rms on every harmonic, different for each harmonic and
  changing as his pitch glides.
- No smooth filter can divide that out. At low frequencies, where Step 1's error bars are 0.3 dB, it is 2-3 error
  bars.
- So **Step 7's fake recordings must include a room in this range** (15-20 dB below, T60 0.15-0.3 s). Step 7.6 must
  then check that the game's 3-error-bar margin never throws out the true mouth because of it.
- If it does, the yardstick needs a room term, and that is Da Boss's call (below).

## 6.3 How each sound starts and stops

**His four voiced runs** (levels are the total of his measured harmonics; H1−H2 is his first harmonic over his
second):

| Run | Onset: first cycle re steady | Onset: rise | Onset: pitch, first → steady | Offset: last cycle re before | Offset: fall | Offset: pitch, before → last | Offset: H1−H2, before → last |
|---|---|---|---|---|---|---|---|
| 1 (0.05-1.05 s, into the ɕ) | −16.9 dB | 3.7 dB/cycle; within 3 dB in 11.6 ms | 350 → 286 Hz | −27.7 dB | 2.3 dB/cycle | 264 → 236 Hz | 9 → 22 dB |
| 2 (after the p) | −38.5 dB | 4.2 dB/cycle; 29 ms | 277 → 387 Hz | −29.5 dB | 0.7 dB/cycle | 394 → 397 Hz | (H2 at the background) |
| 3 (after the 1st t) | −17.6 dB | 4.4 dB/cycle; 11.2 ms | 365 → 350 Hz | −26.9 dB | (all in the last cycles) | 350 → 368 Hz | 19 → 21 dB |
| 4 (after the 2nd t) | −17.2 dB | 4.4 dB/cycle; 7.9 ms | 382 → 330 Hz | −24.1 dB | 1.3 dB/cycle | 332 → 308 Hz | 12 → 21 dB |

- **His voice starts in 8-12 ms** (about 3-4 cycles) at 3.7-4.4 dB a cycle, usually from a pitch 4-22 % above where
  it settles. The run after the p is the exception: it starts low (277 Hz) and quiet, and takes 29 ms.
- **His fades end softer and more sinusoidal:** H1−H2 rises by 2-13 dB in the last cycles. That is the folds' pulse
  rounding off as they stop. The fold model must be able to do this.

**The releases** (the instant the 2-8 kHz band jumps 20 dB):

| | Release | Closure before it | Voice onset time |
|---|---|---|---|
| p | 1.470 s | (after the pause) | 25 ms |
| 1st t | 1.7225 s | 37 ms | 46 ms |
| 2nd t | 2.035 s | 91 ms | 55 ms |

**The ɕ** (its 6-15 kHz band; lower bands hold the iː's own resonances):
- It rises from the iː's level (13 dB below the ɕ's plateau) to its plateau in 9 ms, starting at 1.02 s.
- It falls from 3 to 20 dB below the plateau in 26 ms, reaching −20 dB at 1.149 s.
- His voicing goes on under it until 1.050 s.

## 6.4 The joins (his first phrase)

The spectrum's path from one sound to the next, on a fixed frequency grid (300-3500 Hz) where both sounds are
measured. Progress is 0 at the first sound and 1 at the next.

| Join | Change (rms dB) | 10-90 % | Midpoint re the transcription's boundary | Off a straight path (rms dB) |
|---|---|---|---|---|
| nː\|ã | 19.0 | 12.4 ms | −1.8 ms | 3.0 |
| ã\|n | 15.4 | 37.1 ms | −1.1 ms | 1.9 |
| n\|ɐ˞ | 14.2 | 18.7 ms | +7.2 ms | 1.9 |
| ɐ˞\|ɹ | 14.1 | 42.2 ms | +10.1 ms | 2.0 |
| ɹ\|m | 4.7 | not timed | | |
| m\|ũ | 10.6 | 8.6 ms | −1.9 ms | 1.9 |
| ũ\|n | 10.0 | 30.5 ms | +4.0 ms | 2.3 |
| n\|iː | 5.9 | not timed | | |

- **Releasing a closure is fast (9-19 ms):** nː→ã, n→ɐ˞, m→ũ. **Closing into a nasal and the glide into ɹ are
  slow (30-42 ms):** ã→n, ũ→n, ɐ˞→ɹ.
- **m→ũ overshoots** to 1.3 just after the lips open, then settles.
- ɹ\|m and n\|iː are not timed. Where both sounds are measured (the nasals are blind above 2-3 kHz), they differ by
  under 8 dB rms. Their joins are still in Step 1's frames, harmonic by harmonic.
- These are what Step 7.3's "shapes per sound" and the game's movements must reproduce.

## 6.5 Hiss and bursts, finer

Third-octave bands, 400 Hz to the codec's 15.5 kHz, each above the background with an error bar from how much it
varies (`step6_shape.json`, "hiss"). In dB above the background, bands labelled by their lower edge (the first spans
0.4-0.8 kHz):

| from | 0.4 | 0.8 | 1.3 | 1.6 | 2.0 | 2.5 | 3.2 | 4.0 | 5.1 | 6.4 | 8.1 | 10.2 | 12.8 kHz |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ɕ | 16 | 5 | 4 | 16 | 21 | 33 | **41** | **41** | 31 | 36 | 34 | 29 | 26 |
| p | 34 | 28 | 30 | 40 | **48** | 43 | 33 | 28 | 23 | 23 | 13 | 22 | 24 |
| 1st t | 28 | 32 | 32 | 25 | 33 | 41 | **46** | 45 | **46** | 35 | 32 | 32 | 26 |
| 2nd t | 32 | 34 | 31 | 28 | 31 | 38 | 41 | 44 | **46** | 34 | 31 | 29 | 24 |

Error bars are mostly 0.4-2 dB; up to 3 dB in the p, and larger where a band is barely above the background.
- **The ɕ peaks at 3.2-5 kHz with a second rise at 6-10 kHz.** Above 2 kHz it grows 3-14 dB louder from its first
  third to its last.
- **The p peaks low (1.6-2.5 kHz)**, as a lip release does. **The t's peak at 3.2-6.4 kHz.**
- The 0.4 kHz band of the ɕ and the bursts holds his voicing, not hiss.

## 6.6 The microphone

- **Measured:** the chain's two edges, a low cut near 50-80 Hz and the codec's 15.5 kHz wall. At his lowest pitch
  (215 Hz), a low cut there costs his first harmonic about 0.5 dB at most. That is about its error bar, so the game
  keeps it as an unknown.
- **Not measurable from this clip alone:** the microphone's smooth tone in between. Every sound passes through the
  same filter, and the mouth's own sound is also unknown, so one clip cannot separate the two by itself (plan,
  section 2). It goes into the game as an unknown: a smooth filter with a few numbers. Step 7.5 ("microphone versus
  mouth") tests whether the clip can tell it from his mouth.

## 6.7 Step 5's question: can the clip see the 2nd n's 5.6 kHz notch?

**No.** In the 2nd n (0.30-0.38 s), every harmonic from 4.1 to 6.2 kHz is at the background: about 0 dB above it,
at the floor in 94-100 % of frames. There the clip says only "no louder than this". The engine's 19-section nose,
which shifts that notch, cannot matter against this clip for that sound.

## What this means for the next steps

**For Step 7 (the proof on fake recordings), each fake must have what his clip has:**
- his background, varying as his does (−6 to +8 dB about the pause);
- a room 15-20 dB below the direct sound (T60 0.15-0.3 s), and one with none;
- a low cut near 50-80 Hz, and an unknown smooth microphone tone;
- a pass through a lossy codec (AAC, two channels, 64-96 kbit/s as stand-ins for his clip's encoder);
- his starts, stops, releases and joins (6.3, 6.4), so the movements are tested too.

**For the folds:** his fades end with H1−H2 rising 2-13 dB, and his voice starts 4-22 % sharp and settles in
8-12 ms. A fold model must be able to do both.

**For the yardstick:** two things Step 1's error bars do not hold, each to be tested in Step 7.6 before anything is
changed:
- the room's ripple: up to 0.6-1.1 dB a harmonic, if the room is 15-20 dB below;
- the codec: 4-18 % of readings moved by more than their error bar.

## Your call, when you're back

Nothing in Step 6 needs your OK to go on. One possible change is flagged now, so it does not surprise you later. If
Step 7 shows that the room's ripple or the codec can make the game throw out the true mouth, the fix is to widen
each harmonic's error bar by the room's and the codec's share. That changes Step 1's yardstick, so I would ask you
first.
