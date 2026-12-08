# Why "Nannarmunis" sounds like "La La Lillies": a full review (2026-12-08)

Da Boss asked for this review: "I just need you to ruthlessly deconstruct why it sounds like an L. No saving face, no glossing over
anything, no painting this as more possible or easier than it is." Work on his voice is paused. This is a review,
not a fix. Everything below was measured today unless it says otherwise. Every number can be re-run with the scripts
in `scripts/review/` (see its README).

## The short answer

1. **I don't know exactly which property of the sound your ear hears as the L.** Nothing so far has isolated it, and
   I have reported each guess as if it were the answer.
   - The model differs from him in several places. Almost every one of those differences is missing from at least one
     version you still heard as "L".
   - Only two are present in every such version:
     - **The n and m murmurs are 11-21 dB too bright** in the band where an "l" carries its sound (0.7-1.7 kHz). His
       first and last n are close to a pure low hum.
     - **The vowel next to them has resonances that are too sharp.** The third resonance of the "a" is 2-5 times
       narrower than his.
2. **The one listening test that located it points at the vowel and its edges, not at the murmur.** In why1, the
   model's bright n's placed inside his real "a" passed as his N. His real n's placed inside the model's "a" sounded
   like the model's N. So the bright murmur does not make an L on its own. Despite that, I kept leading with the
   murmur's brightness. The first draft of this review did the same, until re-checking caught it.
3. **The structure can't make his n, and the fitter hid that.**
   - Even the model his mouth was fitted in misses his first n by 21 dB at 1.4 kHz. Nothing reasonable inside it
     closes that gap.
   - The fitter covered the gap with shapes no bun has:
     - a throat inflated to 7 times what the anatomy allows;
     - an m sealed by the tongue instead of the lips;
     - both "ee"s fully rounded;
     - stiffer walls and cut tube losses (the likely reason the vowel's resonances are too sharp).
   - "Nothing tuned to him except larynx height" stopped being true weeks ago.
4. **This was diagnosed once already, on 11-20, and then built on anyway.**
   - `docs/CONSONANT_FINDINGS.md` says each sound was fitted only to its own steady hum, so the fit "shut it wherever
     it was convenient". The m was "tongue pressed to the roof at 80 % of the tube". One n shape served for his three
     different n's. "The ear ... heard the gestures the model really made: tongue contacts, i.e. 'l'."
   - The VocalTractLab mouth then started from checkpoint 8's shapes. The fitter has kept that m, and that single n,
     to this day.
5. **The shapes also make the edges wrong.**
   - Since the hum5 baseline, the vowel's second resonance swoops from 3,360 down to 2,080 Hz in the first 30 ms after
     the first n. His moves 10 Hz.
   - The cause: the whole mouth (throat bulb, jaw, tongue) slides together between the n and the "a".
   - Checkpoint 8 had no swoop and was still "Lannlillies". So the swoop makes it worse, but it is not the whole L.
6. **My measuring tools steered the work instead of measuring it.** A recogniser trained on human speech, scorecards,
   and a hardness scale I refitted after each of your verdicts all said things were improving. They weren't.
7. **This is my process failure, not bad luck.**
   - I never asked first whether this structure can make his n, or the vowel next to it, at all.
   - I let a fitter with about 200 knobs chase scores, then fixed what it broke with more knobs and more scales.

## 1. What your ear has said

| when | what | your words |
|---|---|---|
| by 11-20 | version 1 | "La La Lillies, Kekeke"; later "a lot closer... but still about as bad" |
| 11-20 | checkpoint 8 | "Better." "Lannlillies" for "Nannarmunis" |
| 11-20 | cons1 (each consonant made by its own articulator) | "It still isn't fixed": still an L in "Nannarmunis" |
| 11-20 | rebuild 1 (consonants from scratch, on airflow) | "'La La Lillies' got a lot worse" |
| 12-04 | hum5 (adopted as the baseline) | "Almost I do" (do the m and n sound like M and N) |
| 12-04 | hum6 (fixes a, b) | "more like la la lillies than before" |
| 12-07 | hum7 (own shapes for n, m, u) | "a lot better... muffled? guttural?... The consonants still just aren't distinct enough" |
| 12-07 | nan1 (just "nan") | "lower fidelity? less clear, less natural... uncanny valley" |
| 12-08 | why1 (splice test) | the model's n's inside his real "a" passed as his N; "the N needs very serious work" |
| 12-08 | nan2 | the sealed n (tongue from its neighbours) is better; "still... uncanny valley. A little L-like" |
| 12-08 | checkpoint 8 vs hum5, side by side | "They both just sound like La La Lillies" |

Every version since November has been heard as L-like or not distinct, and none as a clear N. "Almost I do" on 12-04
was the one hopeful verdict. Today, side by side, that same baseline is "La La Lillies".

## 2. What separates an n from an l

- **n:** the mouth is sealed and the sound leaves only through the nose. The murmur is a low hum with little above it,
  and it switches on and off abruptly at the seal.
- **l:** the mouth stays open at the sides, so the murmur keeps the mouth's resonances, including the second one at
  1-2 kHz. The tongue and the sound glide into and out of the vowels.
- **Listeners use the vowel around the consonant as much as the murmur:** how the vowel's resonances move at each edge,
  and whether the edge is abrupt or gradual. That much is general phonetics. How much each cue weighs for a voice this
  small and high, I don't know.

## 3. Finding 1: the murmur is too bright, in every version

How much brighter than his each judged piece is, relative to its own low hum (0.2-0.5 kHz). Each cell is the mean
over 0.7-1.7 kHz / the value at 1.4 kHz, in dB. The pieces are the archived listening files, at his timing
(`scripts/review/excess.py`).

| piece | 1st n | 2nd n | m | last n |
|---|---|---|---|---|
| version 1 | +11 / +21 | -7 / -8 | +7 / +10 | +12 / +8 |
| checkpoint 8 | +11 / +21 | -8 / -8 | +7 / +11 | +12 / +8 |
| cons1 | +20 / +32 | -3 / -1 | +5 / +9 | +15 / +11 |
| rebuild 1 | +18 / +30 | -4 / -7 | +7 / +8 | +15 / +12 |
| hum5 baseline | +15 / +29 | -8 / -4 | +8 / +6 | +14 / +12 |
| hum6 a+b | +21 / +31 | +3 / +6 | +6 / +5 | +17 / +15 |
| hum7 n+m+u | +13 / +26 | -9 / -7 | -2 / -3 | +13 / +10 |
| nan2 now | +13 / +26 | -9 / -7 | +8 / +6 | +13 / +10 |
| nan2 candidate | +21 / +29 | +1 / +5 | +7 / +9 | +18 / +15 |

- **His first and last n are close to a pure hum.** Across 0.7-1.7 kHz his first n sits 46-62 dB under its hum, and
  his last n 44-63 dB under. His first n has one ring near 2.4 kHz.
- **His three n's are not alike.** His second n is about 22 dB brighter than his first across 0.7-1.7 kHz (11-30 dB,
  band by band). The model has one n shape for all three, so its first and last n are too bright and its second is
  too dark (except in hum6 and the nan2 candidate). One shape per sound cannot match him. That was written down on
  11-20.
- **The m is the exception once:** in hum7 it was 2 dB darker than his.
- **Every fix moved these numbers, by up to 10 dB and often the wrong way. None removed them.**
- **What this does not show:** that the brightness is what your ear calls "L". why1 is evidence that it isn't enough
  on its own (section 5). It is still a real difference, and probably part of the "buzzy, uncanny" sound.

## 4. Why the murmur is too bright: what was tested today

Each test changes one thing and keeps the rest as it is: the current mouth (trial_fixN) at the rendered size, 0.8.

**His buzz is not the cause.**
- His buzz was recovered from his vowels by inverse filtering, a method that is unreliable at his pitch (215-330 Hz).
- It carries ripples of up to 16 dB left over from his vowels.
- So phrase 1 was rendered three ways. Each cell is the excess over his at 0.7-1.7 kHz, in dB:

| source | 1st n | last n | m |
|---|---|---|---|
| his buzz (as now) | +13.3 | +13.1 | +7.8 |
| his buzz with the ripples smoothed out | +19.9 | +16.0 | +8.0 |
| a plain textbook buzz (Rosenberg) | +22.0 | +17.2 | +12.1 |

A cleaner buzz makes the n brighter, not darker: the dips in his recovered buzz hide part of the problem. The fault
is in the tube.

**Even the model the mouth was fitted in can't make his n.**
- That model is the frequency-domain tube the shapes were fitted with, before the VocalTractLab engine.
- At the harmonic nearest 1.4 kHz, his first n is 63 dB under its fundamental. The fitted model gives 42, a 21 dB
  miss, despite every per-sound bend the fit was allowed.
- Across 0.8-1.7 kHz it misses by 7-21 dB (`scripts/review/fd_miss.py`).
- The fit failed on the n, and the miss was carried forward unflagged.

**Where the n's sound leaves.** In the fitting model it leaves mostly through the nostrils. From 0.6 to 1.8 kHz the
walls carry 6-18 dB less, and the lips 20-24 dB less (`scripts/review/paths.py`).

**What changes the n's brightness.** Each entry is the change in the 0.6-1.8 kHz bands, relative to the n's own hum.
For scale: the rendered first n is 13 dB too bright on average, and 26 dB too bright at 1.4 kHz.

| change | effect |
|---|---|
| nose 30 % shorter / 40 % longer | within 2 dB at 0.6-1.5 kHz; the longer nose is up to 5 dB brighter at 1.5-1.8 kHz |
| no sound from the walls | 1-3 dB darker |
| the mouth's side branch cut off at the soft palate | within 1 dB |
| nose lining 10 times lossier | 1-2 dB darker |
| nose lining 30 times lossier | 3-6 dB darker |
| nose lining 100 times lossier | 6-23 dB darker: about the size needed, but far beyond any real lining |
| nose lining 300-1,000 times lossier | no better than 100 times; it bottoms out at about the level of the walls' own path, so the walls probably take over |
| the "a"'s throat instead of the n's 3.2 cm² bulb | 8-13 dB brighter (18 dB at 1.8-2.2 kHz) |

**The conclusion on the murmur.** The model's nasal path runs from the glottis through the throat and the soft palate
into one smooth, round, lossy tube with a few side cavities. Inside today's model only two things darken the n by
about the needed amount, and neither is anatomy:
- the fitter's inflated throat (Finding 3);
- a nose lining 100 times lossier.

**What is not in the model and could matter.** These are untested hypotheses, not findings:
- **A real rabbit nose.** It is a labyrinth of thin, branching turbinate slits in two passages, and narrow slits absorb
  far more than a round tube of the same area. But I can't justify "100 times lossier", so this is not shown to be
  enough.
- **Voicing that responds to the closure.** When the mouth shuts, air backs up, and real vocal folds buzz softer and
  rounder, with weaker upper harmonics. Our buzz is a fixed airflow copied from his vowels and replayed unchanged
  through the n. The self-oscillating folds built in roadmap step 2 are not used.
- **Soft cheeks and throat**, giving the shut cavity some give. The search made the walls stiffer instead (mouth
  ×2.6, lips ×4.8).

**His n is a normal N.** (Da Boss, 12-08: "It's a normal N... It only seems 'unusually dark' since you're comparing
it to something not making an N sound at all.")
- A first draft of this review called his n possibly "unusual" and asked whether the clip's origin made it too dark to
  reach. That had no measurement behind it: no real N was compared, only a vague literature figure. In practice it
  was judged against the model, which doesn't make an N at all. Withdrawn.
- What it means: his n is what a real mouth with a nose does when the tongue seals it. The whole 15-20 dB miss is the
  model's. Nothing about the target needs explaining away.

## 5. Finding 2: the vowel next to the n is wrong, and that is where your ear located it

**The why1 splice test (12-07/08).** Four pieces:
1. his "nan";
2. the model's;
3. his real n's spliced into the model's "a";
4. the model's n's spliced into his real "a".

Each part was cut at its own boundaries and joined with 4 ms cross-fades. Your ear heard piece 4 as his N and piece 3
as the model's. So the L lives largely in the model's vowel and its edges.

One limit: the splices make every edge abrupt, so why1 can't separate "his vowel" from "an abrupt edge". It does rule
out the murmur alone.

**The middle of the "a" in "nan"** (0.20-0.28 s; Praat). Each resonance, then its width, plus the hiss at 6-16 kHz
relative to 0.15-6 kHz:

| piece | F1 | F2 | F3 | width F1 | width F2 | width F3 | hiss (dB) |
|---|---|---|---|---|---|---|---|
| his | 1,080 | 2,118 | 3,728 | 311 | 183 | 824 | -36.6 |
| version 1 | 1,195 | 2,136 | 3,773 | 199 | 184 | 409 | -39.8 |
| checkpoint 8 | 1,117 | 1,959 | 3,856 | 274 | 167 | 176 | -33.9 |
| cons1 | 1,084 | 1,950 | 3,766 | 339 | 138 | 248 | -32.4 |
| rebuild 1 | 1,079 | 1,953 | 3,769 | 328 | 156 | 229 | -35.8 |
| hum5 baseline, and every version since | 1,053 | 1,949 | 3,582 | 409 | 74 | 157 | -30.8 |

- **Third resonance too sharp: every version**, 2-5 times narrower than his. Since the hum5 baseline the second
  resonance is also 2.5 times too sharp.
  - A vowel whose resonances ring this sharply is part of what sounds synthetic.
  - The likely cause is the search's cut losses (×0.58) and stiffer walls. That has not been tested separately.
- **Second resonance about 165 Hz under his: every version since checkpoint 8.** Version 1 matched his here and was
  still "La La Lillies", so this is not the L on its own.
- **Hiss: 6 dB over his since the hum5 baseline** (his breath noise through the mouth's high resonances). Version 1
  had 3 dB less than his, so the hiss is not common to every L-heard version.

**The edges.** The second resonance of the "a", every 10 ms from the first n's release (0.155 s):

| piece | 0.155 | 0.165 | 0.175 | 0.185 | 0.195 | 0.205 | 0.225 | 0.255 |
|---|---|---|---|---|---|---|---|---|
| his | 2,236 | 2,309 | 2,266 | 2,247 | 2,226 | 2,146 | 2,055 | 2,125 |
| checkpoint 8 | 2,178 | 2,207 | 2,385 | 2,103 | 2,001 | 1,948 | 1,929 | 1,972 |
| hum5 baseline | 2,849 | 3,233 | 2,375 | 2,084 | 1,996 | 1,954 | 1,940 | 1,949 |
| nan2 now | 3,360 | 3,178 | 2,376 | 2,077 | 1,995 | 1,954 | 1,940 | 1,949 |
| nan2 candidate | 1,906 | 2,012 | 2,254 | 2,090 | 1,996 | 1,954 | 1,940 | 1,949 |

- **The swoop.** Since the hum5 baseline the vowel swoops down 800-1,300 Hz in its first 30 ms; his moves 10 Hz. The
  nan2 candidate removed the swoop, and you heard it as better and "more distinct", but still "a little L-like".
- **Checkpoint 8 never swooped** and was still "Lannlillies".
- **Timing.** The model's second n closes 15-20 ms late (0.32 s vs his 0.30). Its "a" is 165 ms against his 150, and
  its second n 55-60 ms against his 75.
- **Loudness at the edges.** The why1 measurements (12-07) found the model's loudness changes at each edge no less
  abrupt than his. The difference is in how the vowel's resonances move at the edge.

**What I can and can't say.** The swoop, the too-sharp vowel and the low second resonance each look wrong, and each is
in versions you heard as L. Only the sharp third resonance and the bright murmur are in all of them, and why1 argues
that the murmur is not enough. I have not isolated which property your ear hears as the L, and I won't pretend to.

## 6. Finding 3: the fitter hid what the structure can't do, inside shapes no bun has

The mouth is supposed to be a normal bun mouth with one change, a lower larynx. Here is what it actually is now
(trial_fixN, the "now" of nan2, at the rendered size 0.8; `scripts/review/throat.py` and `shapes.py`).

**Throat width per sound** (cm²; the articulators alone can make at most 0.46):

| sound | from its tongue, jaw and larynx | after the fitted bends |
|---|---|---|
| n | 0.32 | **3.22** |
| ɹ | 0.19 | **2.03** |
| i ("-nis") | 0.33 | **1.86** |
| m | 0.26 | **1.67** |
| ũ | 0.37 | **1.48** |
| iː | 0.38 | **1.09** |
| ã | 0.37 | 0.39 |
| ɐ˞ | 0.30 | 0.28 |

- **Only the two "a" vowels still have the throat of a bun.** The bends multiply sections of the tube by anything from
  0.06 to 10.8 times what the tongue, jaw and larynx make.
- **How you came to approve this.** I described the throat-width control as the hyoid widening the throat ("rooted in
  biology"), and on those words you approved it and the per-sound smooth bends ("Both"). I never showed you that they
  had grown to 7 times the anatomy. That is on me.

**Other shapes that make no anatomical sense:**
- **The m is shut by the tongue.** The tongue seals the tube about 80 % of the way to the lips, and the lips are nearly
  shut as well.
  - A real m is shut only at the lips, with the whole mouth behind them as a long side cavity. That cavity is what
    makes an m sound unlike an n.
  - Ours has no such cavity: it is a second tongue-sealed nasal.
  - This exact fault was written down on 11-20 and is still there.
- **Both "ee"s have fully rounded lips** (round 0.99 and 1.00).
- **Physical settings found by search**, each a multiple of checkpoint 8's:
  - lip stiffness ×4.8, nose stiffness ×4.4, mouth stiffness ×2.6;
  - nose damping ×2.9, larynx mass ×2.5;
  - nose lining losses ×2.45, tube losses ×0.58.

**How the edges come out of these shapes** (the first n into the "a", in the fitting model;
`scripts/review/glide.py`). Every control moves together, along a raised-cosine curve, from one sound's fixed shape
to the next:

| way from n to "a" | 0 | 0.1 | 0.2 | 0.35 | 0.5 | 0.75 | 1 |
|---|---|---|---|---|---|---|---|
| widest throat (cm²) | 3.22 | 2.60 | 2.10 | 1.53 | 1.12 | 0.66 | 0.39 |
| narrowest point in the mouth (cm²) | 0.0006 | 0.0005 | 0.019 | 0.23 | 0.29 | 0.33 | 0.25 |
| second resonance (Hz) | 2,890 | 2,380 | 2,335 | 2,290 | 2,255 | 2,180 | 1,980 |

- **The seal opens while the throat is still a 2.1 cm² bulb.**
- **The jaw swings open at the same time**, from 0.38 to 0.96. The n needs the jaw nearly shut, because the tongue tip
  reaches only 6 mm (times his size) and can't touch the ridge with the "a"'s jaw.
- **As the bulb deflates and the jaw opens, the resonances slide. That is the swoop.**
- **Fix (b) failed for the same reason.** Taking the n's tongue from the vowels (fix b) left the n unsealed, with a
  0.016-0.04 cm² gap (an l by construction), until its jaw was shut again.
- **In this mouth, a smooth vowel and a sealed n exclude each other.** A real tongue raises its tip with the jaw open.

**The size of the fit against the data.**
- What is fitted: 174 numbers per mouth, about 25 physical settings, and 4 timing numbers per boundary.
- What it is fitted to: one clip, 2.5 s long, two phrases, about a dozen voiced sounds. The n appears three times and
  the m once.
- With that many knobs and that little data, the fit can match almost any measure. That proves nothing about the
  anatomy, and it can't carry over to new words.
- There are 147 model files in `models/`.

## 7. Finding 4: the measuring tools steered instead of measured

- **The recogniser** (a phoneme model trained on human speech) is half of the hardness scale and a judge in the rules.
  - It hears checkpoint 8's first n as "n" (98 %) where you heard "La".
  - It hears the nan2 candidate's first n as "l" (65 %) where you heard "a little L".
  - Through the scale, its score for the candidate's first n alone outweighed everything else in "nan", so your rules
    refused the candidate. You then preferred it.
  - It is not your ear, and it is not a bun's.
- **The hardness scale.**
  - Version 1 disagreed with 4 of the 5 verdicts on record.
  - Version 2 was fitted to those 5. Its sealed predictions were:
    - right on hum7;
    - wrong on nan2;
    - on the side by side, it called checkpoint 8 clearly worse than the hum5 baseline, and you heard both as equally
      bad.
  - The version 3 candidate agrees with all 9 verdicts only on a knife edge (27 of 9,680 settings).
  - A scale fitted to the verdicts it is checked on agrees by construction, and I counted that as validation.
- **The scorecards.** They have dozens of cells, they drive the searches, and the 50 % rule is counted on them. Hum5
  was adopted as the baseline on those numbers plus "Almost I do". Every fix improved the numbers, and the numbers were
  not your ear.

## 8. Finding 5: his buzz

- **How it was made:** recovered from his vowels by inverse filtering at 215-330 Hz, where that method is known to be
  unreliable. It is pooled from several stretches of the clip, with seams and ripples of up to 16 dB.
- **It is not the cause of the bright murmur** (section 4).
- **It is a fixed airflow copied from vowels and replayed into every sound.** It can't respond to the mouth closing,
  as real voicing does.

## 9. My process failures

1. **I built on a diagnosis I had already written.** On 11-20 `docs/CONSONANT_FINDINGS.md` said the fit shuts each
   sound wherever convenient, and that the ear hears those tongue contacts as "l". The VocalTractLab path then started
   from checkpoint 8's shapes, and the same tongue-sealed m and single n shape are still in today's mouth.
2. **I never ran a capacity test** ("can this structure make his n's hum, and his 'a' next to it, at all?"). A held n
   and a held "a" compared with his would have shown the 20 dB miss and the too-sharp vowel in November. Instead the
   whole phrase was fitted at once.
3. **I let the fitter compensate** for what the structure couldn't do. Then I treated each side effect (the swoop, the
   tongue-sealed m, the sharp vowel) as a new problem to fix with another knob.
4. **I named compensations as biology** ("hyoid lowering widens it") without checking how far they had gone.
5. **I refitted the scale after each of your verdicts**, so it always "agreed" with you, and treated that as
   validation.
6. **I kept naming a single cause.** Each round I picked one (the murmur, the edges, the tongue) and fixed it, though
   the evidence never isolated one. After why1 pointed at the vowel, I went back to the murmur.
7. **I kept making band-aids** (fix a, fix b, own shapes, coart, seals, scale terms) and reporting each as progress on
   the numbers.

## 10. What this means

**The L is structural, and it is not one defect.**
- The murmur is too bright, and the fitting model can't make it darker without impossible shapes.
- The vowel's resonances are too sharp, probably because of the cut losses and stiff walls.
- The impossible shapes make the edges slide.
- More fitting inside this structure will repeat the last month. I will not propose another fix of that kind.

**What a physical mouth would need, as far as I can tell:**
- an n murmur about 15-20 dB darker at 1-2 kHz that keeps his low hum and his 2.4 kHz ring;
- a vowel with his resonance widths;
- a tongue tip that seals without dragging the jaw and throat with it.

Each candidate means real work: a real rabbit nose, voicing that responds to the closure, softer walls with real
losses, a tip that moves on its own. None is shown to be enough, and some may not be. I can't promise any of them
makes his N.

**If the work restarts, the method changes first:**
1. **Find the L before building anything.** A few short, labelled diagnostic splices (never in his voice), with my
   predictions written down first, to separate what your ear hears. Examples: his "a" with the model's edges; the
   model's "a" without the swoop.
2. **Strip the mouth back to anatomy.** No per-sound bends beyond what a named muscle can do (with limits), and the
   physical settings back at checkpoint 8 or literature values. The vowels will get worse for a while.
3. **Capacity tests, one at a time.** A held n and a held "a", compared against his spectrum and then your ear, before
   anything is fitted. Each candidate mechanism gets that test.
4. **Only then movement and timing** (a tongue tip separate from the jaw), still on "nan".
5. **No scale fitted to your verdicts.** Your ear on short A/B tests, with my predictions sealed and never adjusted.

**Questions only you can answer:**
- Are you willing to go back to an anatomy-only mouth, and accept a worse-sounding model while this is rebuilt?
- Before any rebuilding, do you want the diagnostic splices (step 1) to pin down what your ear hears as the L?
