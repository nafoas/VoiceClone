# What keeps him from making consonants (honest review, 2026-12-02)

Da Boss: *"every consonant still sounds like L ... We need to actually make him be able to make more complicated
consonants than L, since L is the easiest one to make- you just put your tongue up ... just do a full and honest
review of what sounds he can't make, and how to earnestly allow him to make that sound. Like, just look up exactly
what makes those sounds possible, and why he isn't able to do them."*

Baseline reviewed: models/baseline_2026-12-02 (checkpoint 8's mouth + VocalTractLab's physics + the revamp).

## 1. The short answer
An "l" is the one consonant that needs nothing but the tongue tip going up while the voice keeps going: no air
pressure, no noise, no change in the voice. That is exactly the only kind of consonant the current model can
make. Every consonant that needs **air** (pressure built up behind a closure, a burst when it opens, hiss from a
narrow gap, a breathy puff from open folds) collapses into that tongue gesture, so tongue-tip consonants (t, d,
s, n) come out as "l", lip consonants as soft "w/m"-like glides, and the rest as vowel-ish glides.

And one thing I should have said plainly before: **the files since the engine switch did not make his voiceless
consonants at all.** The engine was built for the voiced sounds only ("voiced sounds only" files); where his "tʰ"
and his unreleased final "t"s are, the baseline is digitally silent (-70 to -117 dB), his soft "s" is a weak voiced
murmur, his "p" a faint "f".

## 2. Measured: how each of his consonants is heard (phoneme recogniser; his clip as the reference)

| sound | his clip | checkpoint 8 (full) | baseline (voiced only) | baseline + checkpoint 8's noise layer |
|---|---|---|---|---|
| n (x3) | n 0.85-0.99 | n 0.95-0.98 | n 0.92-0.98 | n 0.93-0.98 |
| ɹ | r 0.81 | r 0.60 | r 0.86 | r 0.93 |
| m | m 0.98 | m 0.71 | m 0.87 | m 0.80 |
| ɕ (soft s) | s 0.74 | s 0.84 | a 0.21, i 0.13 | s 0.77 |
| p | p 0.91 | p 0.83 | f 0.28, p 0.16 | **k 0.88** |
| tʰ (x2) | t 0.85 / 0.52 | t 0.91 / i 0.17 | k 0.20 / t 0.25 (silent) | t 0.86 / t 0.17 |
| final t, unreleased (x2) | t 0.83 / 0.73 | t 0.91 / 0.88 | i 0.32 / t 0.27 (silent) | t 0.87 / 0.85 |

Levels in the consonants' own windows vs the loudest vowel: his tʰ -15 dB (the burst), the baseline -76 and -117 dB.

The recogniser is lenient on consonants: it hears checkpoint 8's pasted-on noise as "s, t, p", while Da Boss's ear
heard the same layer as "L / K". So consonants cannot be judged by the recogniser alone (section 6).

## 3. What makes each consonant, what he does, why the model cannot

### Stops: p, t (tʰ), and later b, d, k, g
**What makes a stop.** (1) A complete closure (lips for p/b, tongue tip on the ridge for t/d, tongue back on the
soft palate for k/g). (2) Air keeps coming from the lungs, so pressure builds behind the closure (for voiceless
stops the folds are held open and voicing stops; for voiced ones it dies away as the pressure evens out). (3) The
closure opens fast (a few ms): the trapped air rushes out as a **burst**, a short transient plus turbulence noise
at the opening, whose spectrum tells where the closure was (lips: low/flat; tip: high, ~4 kHz for him; back: a mid
peak). Listeners use about the first 20 ms of the burst. (4) For aspirated stops (his tʰ) the folds are still open
after the release: breathy **aspiration** noise until the voice starts (voice onset time, VOT). (5) The resonances
glide from the closure's place into the vowel (formant transitions), the other place cue.
**His.** tʰ: tip seals; crisp burst 40-60 ms, ~80 % noise, centred 4.2-4.5 kHz. p: soft, ~1 % noise, mostly voiced
(his split lip leaks 0.03-0.04 cm2). Final t: never fully closes; the vowel drops ~20 dB, then a hum tail.
**Why the model cannot.**
- **No air (the main reason).** His buzz enters the engine as a prescribed airflow at the top of his folds: no
  lungs, no pressure, no folds that can open. Nothing builds up behind a closure, so there is nothing to burst,
  and outside voiced stretches the flow is simply zero (silence). The engine's own physics for all of this (lung
  pressure, a glottis that opens, airflow through constrictions, the burst) is switched off by that choice.
- **No noise.** VocalTractLab makes turbulence noise where fast air passes a narrow gap, placed by articulator
  (tongue tip, teeth, lips). It needs real airflow; ours is ~1 cm3/s (the vowel searches drove it to the minimum).
- **Too slow.** Closures and releases are smoothed like vowel-to-vowel movements (~15 ms ramps); a release takes a
  few ms. A slow release with the voice on is an "l" (tip) or a "w" (lips).
- **Voicing through closures is a rule, not physics.** How the voice fades in a closure is set by hand-tuned gains
  (render_his FLOOR_CL, TAU_CL), not by pressure behind the closure.

### Fricatives: his soft s (ɕ), and later f, v, s, z, ʃ, ʒ, θ, ð, h
**What makes a fricative.** A narrow gap held for 50-150 ms with strong airflow through it: the air leaves as a
jet; where the jet becomes turbulent (at the gap, or where it hits an obstacle such as the teeth for s) it makes
noise, and the small cavity in front of the gap tunes it (s ~4-8 kHz in people; his ɕ ~3.9-4.4 kHz, ~16 dB under
his vowels, with his voice humming under it). Sibilants (s, ʃ, ɕ) need a grooved tongue: a narrow channel down the
middle aiming the jet at the teeth. h is turbulence at the open folds themselves.
**Why the model cannot.** No airflow (as above), so no noise at all. The bun tongue has no groove control (a 1-D
tube only knows area, not a channel aimed at the teeth); his ɕ gap ~2 cm behind the lips has to be made by the
tongue blade, and the model was never asked to make it.

### Nasals: n, m (and later ŋ)
**What makes them.** A full closure in the mouth, the soft palate open: the voice leaves through the nose (a low
murmur), the closed mouth behind the closure takes energy out at its own resonance (an anti-resonance that tells
where the closure is: m low, n higher), plus the transitions in and out. **Now:** heard right (n 0.92-0.98, m 0.87).
ŋ needs the tongue back on the soft palate: the bun tongue can (round 1 found a back closure for "ũ").

### Approximants: r (ɹ), and later l, w, j
**What makes them.** Voice on, a narrowing that never closes. r: a lowered third resonance (r-colouring: his
~2.5 kHz; three narrowings: lips, palate, throat, or a bunched/curled tongue). l: the tip touches the ridge but air
flows round its sides (side channels), giving its own anti-resonance and a high third resonance. w: lips rounded
and narrow, tongue back. j: tongue body high and front.
**Now:** his r is heard as r (0.86) since it no longer seals; "ɐ˞" still lacks the r-colouring. A real "l" (side
channels) exists in the engine (tongue-tip side lowering) but is unused, which is right for his phrase; for new
material it should be a control, not an accident.

### Affricates (later: tʃ, dʒ)
A stop released into a fricative at the same place: needs both of the above.

## 4. The root causes, in order of weight
1. **No air.** The source is a prescribed airflow (his buzz) with no lungs, no pressure and no opening folds.
   Stops, fricatives, aspiration and h are all air effects. This alone explains "everything is an l".
2. **No noise** (follows from 1): the engine's turbulence noise needs real airflow.
3. **Consonant timing:** releases and closures move like vowels (too slow); his consonant gestures (fast tip and
   lip releases, closure durations) are not separate from the vowels' movements in the new engine (the earlier
   gesture code is off).
4. **Tongue shapes the bun model lacks:** a groove (sibilants), controlled side channels (l), clear places of
   closure (lips / tip on the ridge / back on the soft palate), the blade narrowing for his ɕ.
5. **Judging consonants:** the recogniser is lenient on them; his measured consonant facts (burst centre, length,
   noise share, VOT, hiss level and centre) are not yet scores.

## 5. How to earnestly let him make them (proposed order; each step heard by Da Boss)
1. **Lungs and folds that can open, keeping his buzz.** Drive his mouth from lung pressure through a glottis whose
   opening follows his own recorded buzz (opening ~ his airflow / sqrt(2 x lung pressure / air density), so under
   steady pressure the flow through it is his buzz again), plus a per-consonant **opening of the folds** (held
   apart for voiceless sounds: no buzz, strong airflow, aspiration). Then pressure builds behind closures, bursts
   happen at releases, voicing fades physically in closures, and the airflow for hiss exists. Check first that his
   vowels are unchanged by ear (A/B), since his buzz now enters as an opening rather than a flow.
2. **The engine's noise sources on**, with real airflow; their strength calibrated once against his tʰ burst and
   his ɕ (level, centre frequency, length).
3. **Consonant gestures with their own timing:** fast releases (a few ms), closure lengths and the final t's
   non-closing from his clip; the earlier gesture code (render_his GEST) brought into the new engine.
4. **Tongue shapes:** a groove control for sibilants, the blade narrowing for his ɕ, side channels as a control,
   clean closures at the three places (and later f/v: lower lip to the upper incisors; his split lip).
5. **Consonant scores from his clip** (burst centre 4.2-4.5 kHz, 40-60 ms, ~80 % noise; ɕ 3.9-4.4 kHz, -16 dB, hum
   under it; p ~1 % noise; final t -20 dB then hum) next to loudness and the recogniser; then the protected search
   over vowels and consonants together.

## Sources
- Stops: bursts and transitions as place cues, VOT and aspiration: Dorman & Studdert-Kennedy 1977
  (https://link.springer.com/article/10.3758/BF03198744); Coleman, Acoustic structure of consonants
  (https://www.phon.ox.ac.uk/jcoleman/consonant_acoustics.htm); Stevens & Blumstein's ~20 ms burst window and
  Kewley-Port's burst features as summarised in https://pmc.ncbi.nlm.nih.gov/articles/PMC3283903.
- Noise sources in VocalTractLab (placed by the structure that confines the tract; strength matched to real
  fricatives; plosive releases as a dynamic case): Birkholz 2014
  (https://tu-dresden.de/ing/elektrotechnik/ias/stks/ressourcen/dateien/forschung/publikationen/birkholz-2014-issp.pdf),
  https://gepris.dfg.de/gepris/projekt/572918001, https://orbi.uliege.be/bitstream/2268/319000/1/ISSP_2024_article_v3.pdf;
  plosive frication as turbulence with a step at its leading edge: Jackson 2000
  (https://eprints.soton.ac.uk/254111/1/Jackson_PhD00.pdf).
- His consonants: docs/PRINCE_IDENTITY.md, docs/PRINCE_PHYSICS.md, docs/CONSONANT_FINDINGS.md (2026-11-20).
