# The mold's pilot: his ũ (Da Boss 12-31, "Begin")

Da Boss: *"Begin. I just want you to start and do as much as you can, either until you hit some sort of technical
limit or I run out of credits."*

The plan: `docs/MOLD_PLAN.md`, revised by `docs/MOLD_AUDIT.md`. The pilot (MOLD_PLAN 16) is the whole mold on one
sound, his ũ (his clip 0.61-0.73 s), end to end, before anything is built for all 15 stretches.

## What the pilot molds

- **Held:** the anatomy (size, length, walls, nose, nostrils, sinus, mic tilt) at the one-anatomy fit of all his
  voiced sounds (B7's joint, as D7 used it); the windpipe as it is. One sound cannot set the anatomy alone: the full
  build learns it from every stretch together (MOLD_AUDIT 12).
- **Free, 26 numbers, over the engine's own wide ranges:**
  - the ũ's tube: its 8 widths, the velum, and its movement (lips, tongue, velum);
  - **his folds' shape:** medial thickness, cover depth, underside slope, body/cover stiffness (D7's ranges);
  - the folds' size, push, rest gap, damping; the push's movement; the pitch path (the folds' stiffness at the
    ũ's start and its change across it);
  - the jet's turbulent push (strength and frequency range) and the breath noise's level.

## The parts, built and checked (12-31)

**The box** (`scripts/onemouth/mold_box.py`, `analysis/onemouth/mold_box_check.json`): the engine's physics (the
real folds against the moving tube's echoes at key shapes; the radiated sound and the breath noise through the
tube), each sound from rest with a 0.15 s lead-in holding the ũ's first shape.
- The tube's echoes: **identical bit for bit** to the engine's (`step8_folds.kernels`).
- The radiated sound from the echoes' own solve (MOLD_AUDIT 2): within **0.06 dB** of the engine's separate solve
  in every band (0.2 % rms), the difference being the engine's coarser grid.
- The breath noise: **identical** to the engine's.
- Level 2 (the coarse box: half the step rate, half the grid, fewer key shapes) against level 3 (the engine's own
  settings) on the same mouth: within 0.04, 1.05, 1.03, 0.36 dB in the 0-1, 1-2, 2-4, 4-8 kHz bands, mostly the step
  rate. A coarse level only throws out, never decides.
- Costs measured: a tube 75 s at level 3 (17 s at level 2); each setting of the folds and breath 1.7 s (0.7 s).
- **A fix to how the stiffness is measured:** D7's mouth at the game's stiffness sang at 552 Hz, not his 266, since
  a fold shape's own stiffness moves its pitch. The stiffness is now measured from each fold shape's own lowest
  mode, so every shape and size reaches the same pitches (D7's mouth then sings at 265 Hz). A ruler, not a limit.
- **The fold-shape library:** 64 shapes spread evenly over D7's ranges, each one's 3D mesh and modes built once
  (6.5 min on 4 processors).

**An engine finding (for later):** in about 1 mouth in 6 drawn from the whole range, the folds pressed shut and
then their motion grew without bound with no air flowing: from 66 to 10¹¹⁷ in 45 ms, an e-fold every 0.17 ms, at
both step rates. That is faster than any of the folds' own modes, so it is numerical, not physics: something in the
engine's closed-folds pressures or contact. These mouths are marked broken and left out. None is in his voiced
regime (his folds open every cycle), but it should be found and fixed before the full build.

**His chain and the gel's reader** (`scripts/onemouth/mold_gel.py`, `analysis/onemouth/mold_gel_check.json`):
- The chain: his ũ's level, a room (direct sound and a diffuse tail 15 dB below, 0.3 s; the tail's detail drawn
  fresh each time), his background (his pause's spectrum, drawn fresh), the AAC codec at 64 kb/s on two channels.
- **Many sounds per codec call:** 2.3× faster, and within the codec's own spread. Coding the same stream alone with
  its start shifted by a few ms moves the fine spectrum by 1.0-1.8 dB (median); batching moves it by 1.0-2.1 dB.
  The codec's noise is large and in his clip too: the gel learns it as noise.
- The reader (987 numbers in 8 ms, the same on his clip and every box sound): the fine long-term spectrum (23 Hz
  bins to 12 kHz: the harmonics and the space between them); the spectrum's movement (32 bands every 10 ms); the
  pitch and voicing every 10 ms; his cycles (the mean cycle's waveform and how cycles differ from it, jitter,
  shimmer, each band's cycle-to-cycle unsteadiness). His ũ reads at 268 Hz, D7's box mouth at 269 Hz.

**The gel** (`scripts/onemouth/mold_train.py`): a 3-layer network summarizing the reader's numbers, feeding a
neural spline flow (sbi 0.28.1, on the processors).

**The rounds** (`scripts/onemouth/mold_run.py`, `mold_round.py`): round 1 at level 2 over the whole range, 500 tubes
× 6 settings (3,000 sounds, Sobol-spread, each batch saved as it finishes); round 2 at level 3 only inside the region
round 1's gel keeps for his ũ.

## Seal: round 1's gel (2026-12-31 20:30 UTC, before it is trained)

1. Round 1's broken share: 12-22 % (the smoke test's 8 of 48).
2. The held-back fakes inside the gel's 90 % region: 80-95 % of the time.
3. Numbers the gel sets well on the fakes (spread under 0.15 of the range): the pitch (ln_stiff) at least. Numbers
   it barely sets (spread over 0.25, near the prior's 0.29): at least two of the four fold-shape numbers, and the
   turbulence's frequency range.
4. The box holds him: his reader numbers are no farther from the round's centre than 95 % of the box's sounds
   (70 % confident).
5. His ũ's pitch number (ln_stiff) inside -0.5 to 0.5.
6. The kept region's bounding box under 1 % of the prior's volume.

## The gel on round 1's first sounds: what went wrong, and the fix (12-31, 20:40-21:10 UTC)

Trial gels on round 1's first 600-1,100 sounds (one processor, while the round ran):
- **The first gel memorized.** Its best held-back loss (35.5) was worse than knowing only the ranges (34.0), and
  the fakes' true mouths fell outside its regions. Each batch's 6 sounds share one tube, and the library's fold
  shapes are 64 exact values, so a flow can learn those exact values; sbi's validation split is random across
  sounds, so its early stopping rewarded memorizing tubes it had already seen.
- **Fixed by splitting by batch** (training, validation and fakes are whole batches: a fake's tube was never seen),
  in my own training loop, with the reader's numbers compressed by a fixed linear map (principal components) and
  smaller networks. Then the truth shows: **on unseen tubes no joint gel beat the ranges alone** (28.7-30.3 against
  28.0, four designs). The information is there (a plain linear fit predicts the first width with R² 0.57, the push's
  movement 0.38, widths 2 and 3 0.37 and 0.30, the breath level 0.28 on unseen batches), but a gel learning 22
  numbers at once from ~1,000 sounds over-fits before it learns; the plan assumed tens of thousands at this stage.
- **One gel per number** beats the ranges on every number tried and is honest (the fakes inside the 90 % region
  77-91 % of the time), but at the safe 99.9 % level each still spans nearly its whole range: it would throw out
  almost nothing.
- Pitch-free measures added to the reader (the envelope through the harmonic peaks, the floor between harmonics,
  20 cepstral coefficients; from the same numbers, nothing dropped) help a little on the widths and the pitch.
- **A physics surprise:** half of the box's random mouths sing at 800 Hz or above, and their pitch barely follows the
  stiffness (correlation 0.13): with such extreme tubes the folds often lock onto the tube's own resonance.

**The fix: history matching for the throwing out** (`scripts/onemouth/mold_hm.py`), the standard method for
calibrating expensive simulators, and Da Boss's "throws out ... combinations that won't go anywhere ... chipping away
large chunks before getting more specific" made formal. For each robust measure (the pitch and its change; the
envelope at 12 frequencies; the harmonics over the breath at 6; each band's unsteadiness, jitter, shimmer; how 4
bands change across the ũ) a fast stand-in (gradient-boosted trees) learns it from the mouth's numbers; whether a
mouth is voiced, likewise. A mouth is ruled out only where his clip lies more than 3 combined error bars away on its
second-worst measure (or it is almost surely not voiced). The bars: the stand-in's own error on batches it never saw,
his chain's noise (one mouth heard 8 times), level 2's error against level 3, and a margin for what the box may lack
(2 dB on the envelope, 3 dB on the breath, 3 % on the pitch). Each wave's sounds are made only in what is left; the
gel proper then molds inside it. Of round 1's first 1,531 sounds, 41 % are voiced and 9.5 % voiced at 200-350 Hz.

## Seal: wave 1 (2026-12-31 21:09 UTC, before it runs)

1. Wave 1 keeps 1-10 % of the prior.
2. The pitch (and voicing) does most of the ruling out; the envelope next.
3. The stand-ins predict the pitch with R² over 0.6 on unseen batches; the envelope's low frequencies over 0.5.
4. D7's mouth (the old method's best for the ũ) survives wave 1 (70 % confident).

## Wave 1 (stand-ins): the seal failed (21:36-22:00 UTC)

Round 1 finished: 3,000 sounds in 65 minutes (level 2). His chain's noise and level 2's error were measured on D7's
mouth heard 8 times at each level (`analysis/onemouth/mold_hm_noise.json`). Wave 1 against its seal:
1. Kept 1-10 %: **failed**, it kept 45 %.
2. The pitch does most of the cutting: **failed**, the low band's unsteadiness did (47 %), then the 3.2 kHz envelope.
3. The pitch's stand-in R² over 0.6: **failed**, 0.43 (the envelope's low end 0.40, not over 0.5).
4. D7's mouth survives: **held**.

Why, found by isolating each part:
- **Not the stand-in's kind:** a neural net (0.38) and a Gaussian process (0.47) do no better than the trees.
- **Not the tube:** giving the stand-ins each tube's own acoustics (its transfer and the impedance the folds see,
  solved exactly at 120 frequencies) only helps the 4 kHz envelope (0.22 to 0.42). Within one batch (one tube,
  one fold shape) the pitch follows the stiffness, size and push closely (R² 0.89).
- **The reader's pitch misreads the box:** many box mouths repeat at 1-2 kHz or faster (whistles), past the reader's
  900 Hz ceiling, and the reader then reports a false lower pitch or the ceiling (a third of all sounds).
- **The box is erratic for some mouths:** the same mouth broke at two seeds and sang at 309 Hz at the third;
  another read 161, 281, 319 Hz at three seeds.
- **Almost no box sound is near him:** how clearly a sound carries harmonics at his pitch (the best harmonic comb
  within 15 % of 268 Hz; a sound at half or double scores about 0): he has 11.6 dB; round 1's sounds have over 3 dB
  6 % of the time, over 6 dB 1 %, over 9 dB 0.2 %. Many box mouths glide in pitch (16 % across the ũ, against his
  3 %) and fill the gaps between harmonics with breath.

So a stand-in for each measure's mean can never predict his value, and would rule him out. **The fix: classifier
truncation in waves** (the ABC-SMC idea; `mold_hm.cwave`): each sound's distance to him is the root mean square of
its measures' gaps in his error bars (the harmonics at his pitch now among them); in each wave the closer fifth of
the sounds in the region are labeled, a classifier learns where in the box they come from, and a region is thrown out
only where the classifier is so sure that 98 % of the held-out closer sounds (on batches it never saw) would still be
kept. Broken sounds count as far. The next round is drawn only in what is left, and the cut tightens each wave.

## Seal: classifier wave c1 (2026-12-31 22:00 UTC, before it runs)

1. c1 keeps 20-50 % of the prior.
2. The classifier's AUC on unseen batches is 0.75-0.90.
3. D7's mouth survives c1 (80 % confident).
4. The best 1 % of round 1's sounds are within 2 error bars of him on average (60 % confident).

## Classifier wave c1: result

Against its seal: kept 78 % (sealed 20-50 %: **failed**); AUC on unseen batches 0.80 (**held**); D7 survives
(**held**); the best 1 % of round 1 at 3.4 error bars (sealed under 2: **failed**; the best 0.1 % at 2.8).
D7's mouth itself is 3.3 bars from him by this distance: it has his pitch, but misses his envelope near 1.3 kHz by
~23 dB; the best random sounds miss his pitch by ~9 % instead. A hard cut keeping 98 % of the closer fifth cannot
shrink a box this wide quickly.

**Next: truncation by marginals** (`scripts/onemouth/mold_marg.py`; the method of swyft's TMNRE): one small gel
per number (26 gels, 2 minutes on round 1), his clip poured into each, each number's range shrunk to its 99.9 %
highest-density interval; the shrinks multiply; the next round is drawn uniformly in the shrunk box.

## Seal: the box m1 (2026-12-31 22:07 UTC, before his clip is poured in)

1. m1 keeps 1-20 % of the prior's volume.
2. Each number's fakes fall outside their own 99.9 % interval at most 2 % of the time.
3. D7's mouth is inside m1 (70 % confident).
4. At least 80 % of the 30 round-1 sounds nearest him are inside.

## The box m1 (per-number gels): result

Against its seal: m1 keeps 49 % of the volume (sealed 1-20 %: **failed**); the fakes outside their own 99.9 %
interval: velum 13.5 %, w1 3.8 %, w3 and w4 3.2 %, the rest 0-2 % (sealed at most 2 % each: **failed**; 35 % of
the fakes have at least one number outside); D7's mouth is outside (sealed inside: **failed**, on w1 and w3, see
below); 93 % of the 30 sounds nearest him inside (**held**). The per-number gels beat the ranges only a little (w1 by
0.7 nats, w0 0.3, w2 0.2, the breath level 0.16, the rest less) and their tails are not calibrated enough to cut on.

**The joint gel with all of round 1** (2,581 sounds, three times the first trials): two designs now beat the
ranges (by 0.4 and 0.6 nats; 860 sounds were 0.7 worse), so more sounds help; but they are overconfident (the fakes
inside their 90 % region 46-66 % of the time; 9-14 of 156 outside the kept region): not yet safe to cut on.

## My error: the box did not hold D7's mouth (fixed: box v2, 22:25 UTC)

The box's widths were -3 to 3; D7's ũ mouth has w1 3.31 and w3 3.78 (the old method's tubes for his other sounds
reach 3.8 on w0-w3 and 5.3 on w6-w7). Wave c1 "kept" D7 only because the classifier's trees extend flat past the
box's edge. His posterior from the per-number gels also crowds the box's edges (the breath level's peak at -37 dB,
the edge -40; the size near its small end; w2 near its low end; the stiffness near its high end), and so, more
mildly, do the round-1 sounds nearest him (17-20 % in the outer tenth of the breath level's and the size's ranges,
against 10 %). **Box v2:** w1 and w3 up to 4.5, the breath level down to -55 dB, the size down to e^-1.9 (2.5× the
volume); v1's ranges are kept in `mold_box` (LO1, HI1). Round **r1s** fills v2's shell (v2 outside v1) uniformly at
round 1's density (4,644 sounds, 12 settings per tube as the plan budgeted ~10), so that round 1 and r1s together are
uniform over v2. The plan's rough cast is ~20,000 coarse sounds per stretch; round 1 was 3,000.

## Cutting honestly with an overconfident gel (22:30-23:05 UTC, on round 1, while the shell round ran)

- **Conformal cut** (`mold_train.conformal`): over the held-out fakes, how deep the true mouth falls in the gel's
  own ranking; the cut keeps what 99 % of true mouths would have needed. For round 1's best joint gel the true
  mouths sit at a median depth of 0.91 (a calibrated gel: 0.5), so the honest cut keeps 73.5 % of the box. The
  gel's "can the box hold him" check: his reading is inside the box sounds' spread (26 % of box sounds farther
  out; his nearest box sound closer than the 95th percentile of the box sounds' own nearest).
- **The gel fed the 33 robust measures** besides 8 principal components of the raw reading: as good (0.59 nats
  better than the ranges) and a little better calibrated (fakes inside the 90 % region 64 %, against 46 %).
- **Balanced training** (Delaunoy et al. 2023, strength 100): no better (56 %; barely beats the ranges).
- **Per number, the joint gel is calibrated** (each fake's true number inside its own central 90 % interval 87-94 %
  of the time; velum 78 %): what is overconfident is the joint ranking over 22 numbers at once. But the box of its
  per-number 99.9 % intervals at his clip keeps 79 % of the volume (only w1 shrinks), with 20 % of the fakes having
  some number outside: at this size his clip pins no number deeply enough for a safe cut.

So the rough cast needs the plan's volume of coarse sounds (~20,000) before the gel cuts deeply; until then each
round takes only the honest cuts (the classifier's 98 % one and the gel's conformal one).

## Seal: the gel g1 on round 1 and the shell, box v2 (2026-12-31 23:22 UTC, before it is trained)

g1: the 22 numbers other than the fold shape; fed the 33 measures and 8 principal components of the raw reading;
small flow (32 wide, 3 layers); trained on round 1 and the shell (uniform over box v2).
1. g1 beats the ranges by 0.8-3 nats on held-out batches.
2. Fakes inside their own 90 % region: 55-80 %.
3. The conformal cut (99 % of held-out true mouths kept) keeps 40-75 % of box v2.
4. The classifier wave on both rounds keeps 60-85 % of box v2.
5. Of the 1 % of sounds nearest him, the share from the shell is 50-75 % (the shell is 61 % of v2's volume).

## g1 and the classifier wave c2: results

Against the seal: g1 beats the ranges by 0.86 nats (sealed 0.8-3: **held**, at the bottom); fakes inside their 90 %
region 63 % (**held**); the conformal cut keeps 53.9 % of box v2 (**held**; the held-out true mouths sit at a median
depth of 0.82, so the honest cut keeps everything down to the least likely of 40,000 samples for him); c2 keeps
74.8 % (**held**; AUC on unseen batches 0.84, up from 0.80); of the 1 % of sounds nearest him, 66 % are from the
shell (**held**; the shell's sounds are a little nearer: its 1 % quantile 3.26 bars against v1's 3.43, and its two
best, 2.2 and 2.25, are the nearest yet). The shell's sounds break more often (22 %, against 14 % in v1).
**A warning:** in g1's own reading space his clip is an outlier (only 0.3 % of box sounds lie farther out; his
nearest box sound is farther than the 95th percentile of box sounds' nearest): the box rarely makes sounds like his
(clear harmonics at his pitch, little breath), so g1 extrapolates at his clip. The rounds are what move the box's
sounds toward him.

## Seal: round 2 (2026-12-31 23:29 UTC, before it is made)

Round 2: 500 tubes × 12 settings, uniform over g1's conformal region and c2's (46 % of box v2), each sound heard
three times through his chain (training only uses the extra two).
1. Broken share 12-22 %.
2. Sounds nearer him than round 1 and the shell's 1 % quantile (3.36 bars): 1.5-4 % of round 2's (twice the rate
   or more of a uniform draw over v2 if the cut points toward him; about 1 % if it does not).
3. His clip is still an outlier for the gel trained on all three rounds (under 2 % of box sounds farther out).

## Seal: the gel g2 on rounds 1, the shell and 2 (2027-01-01 00:30 UTC, before it is trained)

g2 as g1 (the 22 numbers other than the fold shape; the 33 measures and 8 principal components; small flow), on
all three rounds (round 2's two extra hearings in training only).
1. g2 beats the ranges by 1.0-3 nats on held-out batches.
2. Fakes inside their own 90 % region: 55-80 %.
3. g2's conformal cut and the classifier wave c3 on all three rounds together keep 20-40 % of box v2.

## Round 2, g2 and c3: results

Round 2 against its seal: broken 20.5 % (sealed 12-22 %: **held**); nearer him than 3.36 bars 2.0 % of its good
sounds, 1.6 % of all (sealed 1.5-4 %: **held**; about twice the first rounds' rate, so the cut points toward him);
his clip still an outlier for g2 (1.3 % of box sounds farther out: **held**). Its two best sounds, 2.19 and 2.23
bars from him, are the nearest yet.
g2 against its seal: beats the ranges by 1.07 nats (**held**; part of it is only that round 2 was drawn in a cut
region, worth ~0.8 nats against the whole box's ranges); fakes inside their 90 % region 68 % (**held**); g2's
conformal cut keeps 64 % of box v2, and with c3 (which alone keeps 53 %, AUC 0.85) 42.7 % (sealed 20-40 %:
**failed**, just above). The honest cut can go only as deep as the gel's overconfidence allows (the held-out true
mouths at a median depth of 0.80 of the gel's ranking); the classifier's cut deepens with each round (78 %, 75 %,
53 %). His posterior (g2's medians): w1 high (2.6; D7 3.3), the breath very quiet (-41 dB; D7 -18), the folds
small (size e^-0.7; D7 e^0.09), the stiffness e^0.48, the push e^0.61.

## Seal: round 3 (2027-01-01 00:35 UTC, before it is made)

Round 3: 500 tubes × 12 settings, level 2, uniform over g2's conformal region and c3's (42.7 % of box v2), three
hearings each.
1. Broken 15-25 %.
2. Good sounds nearer him than 3.36 bars: 2-5 %.
3. Its nearest sound is under 2.2 bars (55 % confident).

## Seal: the gel g3 on all four level-2 rounds (2027-01-01 01:34 UTC, before it is trained)

g3 as g2, on rounds 1, the shell, 2 and 3.
1. g3 beats the ranges by 1.2-3 nats on held-out batches.
2. Fakes inside their own 90 % region: 60-80 %.
3. g3's conformal cut with the classifier wave c4 on all four rounds keeps 25-40 % of box v2.

## Round 3, g3 and c4: results

Round 3 against its seal: broken 16.9 % (**held**); nearer him than 3.36 bars 2.06 % of its good sounds (**held**,
barely; no better than round 2's 2.03 %: the region barely shrank, 44.9 % to 42.7 %); its nearest sound 1.93 bars
(**held**; the first under 2). g3 against its seal: beats the ranges by 1.66 nats (**held**; part of it from the
cut regions); fakes inside their 90 % region 68 % (**held**); g3's conformal cut with c4 (alone 49 %, AUC 0.85)
keeps 35.7 % of box v2 (**held**). His clip is still at the edge of what the box makes (1.9 % of box sounds farther
out). His posterior is steady from g2 to g3: w1 ~2.5, the breath very quiet (-45 dB), the folds small (e^-0.77),
the stiffness e^0.46, the lips moving (1.3).

## Seal: the fine cast f1 (2027-01-01 01:39 UTC, before it is made)

f1: 100 tubes × 12 settings at level 3 (the engine's own settings), uniform over g3's conformal region and c4's
(35.7 % of box v2), each batch a fresh continuous fold shape (uniform over its ranges), three hearings each.
1. Broken 15-25 %.
2. Good sounds nearer him than 3.36 bars: 2-5 %.
3. The levels' check: g3 (a level-2 gel) on f1's fakes (level-3 sounds), each number's central 90 % interval holds
   the true number 80-95 % of the time for at least 18 of the 22 numbers.

## The final gel's design (02:10 UTC)

A gel over all 26 numbers pre-trained on the four level-2 rounds (to be fine-tuned on the fine cast) **failed**:
its held-out loss looks 6.4 nats better than the ranges, but only because the level-2 rounds' fold shapes are the
library's 64 exact values, shared by training and held-out batches, and the gel learned them; its fakes' coverage
collapsed (inside the 90 % region 35 %; 252 of 1,123 outside the kept region). Kept as a record
(`mold_gel_gall.json`). **The final design:** the 22 numbers other than the fold shape from g3 fine-tuned on the
fine cast (level 3: the plan's "a coarse level only throws out; it never decides"); the fold shape from a small gel
trained on the fine cast alone (its 100 fold shapes are continuous), used only if it beats the ranges on held-out
batches, else D7's fold shape, reported as not set by the mold.

## Seal: the final gels (2027-01-01 02:46 UTC, before they are trained)

gfin: g3 fine-tuned on the fine cast f1 (level 3; the 22 numbers other than the fold shape). gfold: the 4 fold-shape
numbers, a small gel trained on f1 alone.
1. gfin beats the ranges on f1's held-out batches by 1.3-3 nats (the region alone is worth ~1.05).
2. f1's fakes inside gfin's 90 % region: 55-80 %.
3. gfold beats the ranges on f1's held-out batches (40 % confident: I expect it not to, with ~80 training fold
   shapes).

## The fine cast and the final gels: results

The fine cast f1 (1,200 sounds at level 3, a fresh continuous fold shape per batch): broken 19.0 % (sealed 15-25 %:
**held**); nearer him than 3.36 bars 1.95 % of its good sounds (sealed 2-5 %: **failed**, just below); nearest
2.41 bars. **The levels' check** (g3, a level-2 gel, on f1's 198 held-out level-3 sounds): each number's central
90 % interval holds the truth 80-98 % of the time, 18 of 22 numbers at 0.80-0.95 and none below (sealed: **held**;
w0, w1, w5, w7 at 0.96-1.00, a little wide). So level 2 is fine enough for the gel on these 22 numbers, and it is
about 4 times cheaper per sound.
gfin (g3 fine-tuned on f1): beats the ranges by 2.56 nats (95 % by batch 1.81-3.27; sealed 1.3-3: **held**); f1's
fakes inside its 90 % region 75 % (sealed 55-80 %: **held**). But g3 unchanged does as well on the same sounds
(2.67 nats, 1.87-3.44): the fine-tuning's best epoch was its first, and it added nothing. gfold (the fold shape
from f1 alone): 0.10 nats (95 % by batch -0.14 to 0.33; sealed "beats the ranges", 40 %: **not shown**). **The fold
shape is not set by the mold at this size** (about 80 training fold shapes); the rendered mouths take D7's, and it
is reported as not the mold's. The listening file uses gfin (the design), in c4's region.

## Seal: the listening file (2027-01-01 02:49 UTC, before any of it is rendered)

mold_pilot_u.wav: his ũ; the mold's most likely mouth (gfin's densest sample for his ũ inside c4's region, fold
shape D7's) as one breath; two more of the mold's mouths; D7 the same way. Level 3, nothing of his clip in them.
1. The mold's most likely mouth through his chain 8 times: mean distance 2.3-3.5 bars (D7: 3.0-3.6).
2. The mold's most likely mouth is nearer him than D7 (60 % confident).
3. Its pitch within 5 % of his 268 Hz (70 % confident).
4. Da Boss hears the mold's mouth as no less tonal than D7 (70 % confident): his posterior's breath is very quiet
   (-45 dB, D7's -18 dB), and the measures, like the game's, score mostly the tonal skeleton.

## The first listening file: results, and a gap it showed (03:03 UTC)

Against its seal: the mold's most likely mouth, through his chain 8 times, is 2.30 bars from him (2.19-2.49; sealed
2.3-3.5: **held**, at its edge); D7 3.31 (**held**); the mold's mouth nearer than D7 (**held**); its pitch 281 Hz
against his 268, +4.9 % (**held**, barely). The fourth (Da Boss's ear) waits for him. Its numbers: w1 3.3 (high),
the breath -52 dB (very quiet), the folds small (e^-0.72), the push strong (e^1.30), the lips moving a lot (2.9);
fold shape D7's. The two other mouths sing at 316 and 400-436 Hz (the mold's spread is still wide in pitch).

**Checked before sending it, it showed a gap in the measures.** The box's breath part is almost all at 8-16 kHz
(its source is white to ~10 kHz; the breath path lifts the highs). D7's breath is 1.8 dB louder than its voice, so
half of D7's piece is a hiss above 8 kHz; the mold's mouth is 21 dB brighter at 8-16 kHz than his clip. His ũ
stands 11-16 dB over his background at 8-14 kHz (the codec cuts only past 16 kHz), so his recording does say how
bright he is there: heard through his chain, his 8-12 kHz lies 25.6 dB under his 1-4 kHz, where the fine cast's
median box sound lies 7.7 dB under (13.5 % of box sounds as dark as he). None of the 33 measures (nor the old
game's) looks above 8 kHz, so neither the mold nor the game ever saw it. The fix, an option (off: bit for bit as
before, checked): 3 more measures, the reader's 8-12 kHz in three parts (`MOLD_HIGH=1`; the chain's noise measured
again for them; a 3 dB margin). The rounds' sounds need no new renders (the reader already holds 40 Hz-12 kHz).
The first file is kept as made (`mold_pilot_listen.json`); the mold is poured again with the high band.

**What the chain does to it (03:08).** Heard through his chain, against each sound's own 1-4 kHz: his ũ's 8-10 and
10-12 kHz lie 29 dB under; the mold's mouth's 11 and 6 dB under (18-23 dB too bright); D7's 12 and 11 dB *over*
(about 40 dB too bright). The codec keeps 8-12 kHz as it is (it cuts 12-16 kHz from the box's sounds; his recording
keeps some of 12-14 kHz, past the reader's 12 kHz). The mold's mouth's 8-16 kHz is its breath (12 dB over its
voice's there, at a breath of -52 dB, near the box's floor of -55). His spectrum falls 17 dB from 4-8 to 8-12 kHz;
the box's sounds fall 3-4 dB. So this is likely a limit of the box's breath too (its source is white to 10 kHz):
the breath he needs between his harmonics below 5 kHz may come with far too much hiss above 8 kHz. First, the mold
poured again with the high band (no new renders); then the box's breath, if it cannot reach him.

## Seal: the mold with the high band (2027-01-01 03:09 UTC, before any of it is made)

c5 (the classifier wave, the 36 measures, on all five rounds); g4 (as g3, with the 36 measures as its input, on the
four level-2 rounds); gfin2 (g4 fine-tuned on f1); his ũ poured in; its most likely mouth in c5's region rendered
as before (fold shape D7's).
1. g4 beats the ranges on held-out level-2 batches by 1.4-3 nats; fakes inside their 90 % region 60-80 %.
2. The most likely mouth, through his chain, has its 8-12 kHz within 10 dB of his (against 1-4 kHz) (50 %
   confident; the first was 18-23 dB over).
3. Its distance on the 36 measures: 2.0-3.0 bars.
4. Its breath at -45 dB or quieter (70 % confident).

## The pour with the high band: results (03:27 UTC)

c5 (36 measures, all five rounds): keeps 49.9 % of box v2 (AUC 0.86). g4: beats the ranges by 1.82 nats, fakes
inside their 90 % region 70 % (**held**). g4's conformal cut with c5 keeps 31.7 % of box v2. gfin2 (g4 fine-tuned on
f1) poured in; its most likely mouth in c5's region (`mold_pilot_listen_v2.json`, `mold_pilot_u_v2.wav`): 3.96 bars
on the 36 measures (sealed 2.0-3.0: **failed**; D7 3.67 on the same measures), its high band now within 3 bars of
his (-0.8, +2.9, -2.3), its breath -45.8 dB (**held**), but the low bands' change across the ũ 8-11 bars off and its
pitch falling 340 to 253 Hz across the breath. The seal's second prediction (8-12 kHz within 10 dB of his, against
1-4 kHz) is read from the final file's check (the same mouth, the same seeds).
**What this says:** the gel's single densest sample is a poor pick for "the mouth": his clip lies at the edge of what
the box makes (1.7 % of box sounds farther out in g4's input), where a flow's density is least reliable, and the
posterior is still broad (the honest cut keeps a third of the box). The rounds themselves made mouths nearer him:
the nearest, over its three hearings, 2.07 bars (r3/b00497, sound 4: w1 3.5, the folds small e^-0.81, the push weak
e^-1.4, the breath -46.6 dB, little damping e^-4.7, stiff e^1.04).
The dark top as his mouth's or his mic's: the chain holds a mic tilt (-0.64 dB per octave, fit to 8 kHz) but no
roll-off above it. His pause's background is near flat from 6 to 14 kHz (-100 to -102 dB), and his ũ has a deep
notch at 6-8 kHz (2 dB over the background) with a real band at 8-14 kHz after it: the shape of an anti-resonance
in a mouth, not of a mic's roll-off. Likely his mouth; not proven.

## Seal: the pilot's listening file (2027-01-01 03:27 UTC, before it is rendered)

mold_pilot_u.wav: his ũ; A the nearest mouth the mold's rounds made; B the first pour's mouth; C the pour with the
high band's; D D7. Each at level 3 as one breath (nothing of his clip in them), each through his chain 8 times.
1. A: 2.1-3.0 bars on the 36 measures; the nearest of the four (70 % confident).
2. D's 8-12 kHz (against 1-4 kHz) the brightest of the four by over 15 dB (90 %).
3. Da Boss hears at least one of A, B, C as more like him than D (60 %), and none of them as no longer tonal (80 %).

## The pilot's listening file: results (2027-01-01 03:36 UTC)

`reference/archive/mold_pilot_u.wav` (`mold_pilot_listen_final.json`), each mouth through his chain 8 times, on the
36 measures, and its 4-8 / 8-10 / 10-12 kHz against its own 1-4 kHz (his: -11.7, -29.2, -28.1 dB):

| | bars | pitch | 4-8 / 8-10 / 10-12 kHz |
|---|---|---|---|
| A: the nearest mouth the rounds made | 2.53 | 350 Hz | +0.6 / -15.1 / -6.3 |
| B: the mold's first pour | 2.55 | 281 Hz | -4.7 / -11.0 / -4.7 |
| C: the pour with the high band | 3.96 | 293 Hz | -15.2 / -13.2 / -24.3 |
| D: D7 | 3.67 | 267 Hz | +15.8 / +12.2 / +11.6 |

Against the seal: A 2.53 bars (**held**), the nearest of the four (**held**, by 0.02 over B: a tie); D the brightest
at 8-12 kHz, by 23 dB (**held**); the third waits for Da Boss's ear. The pour with the high band's second prediction
(8-12 kHz within 10 dB of his): 16 dB over at 8-10 kHz, 4 dB at 10-12 kHz (**failed**).
**A sings at 350 Hz at level 3.** At level 2, its three hearings were at his pitch, 2.07 bars from him. A mouth chosen
as the nearest of 20,000 at the coarse level is partly one whose coarse-level error fell his way (the levels agree
on average, as the gel's check showed, but not mouth by mouth near a change of regime). Any pick must be confirmed at
level 3 before it counts.

## What the pilot shows

1. **The parts work.** The box (26 numbers, 64 fold shapes plus fresh ones), his chain, the reader, the measures,
   the gels (their fakes at 68-75 % inside their 90 % regions: a little overconfident, the honest cut allowing for
   it), the classifier waves, the fine cast. Level 2 is fine enough for the gel's 22 numbers (level 3 adds nothing;
   the fine-tuning's best epoch was its first), at about a quarter of the cost per sound.
2. **The mold is not yet one and done.** 20,844 box sounds (about 5 h of rounds) narrow the box to about a third of
   its volume. His clip lies at the edge of what the box makes (under 2 % of box sounds farther out); there a gel is
   least sure, and its posterior is still broad. The fold shape is not set at all. So the gel's densest sample is not
   "the mouth": its first pour is 2.55 bars from him, its second 3.96.
3. **Nearer than D7 on the measures, and not close.** The first pour and the rounds' nearest are 2.5 bars from him,
   D7 3.7. A mouth that said his ũ would sit near 1 (the chain's own noise).
4. **A gap both the mold and the old game missed: the high band.** The box's breath is a hiss at 8-16 kHz. D7 is 40
   dB too bright there, the pours 4-23 dB. His recording carries that band (11-16 dB over his background), and his
   ũ falls 17 dB from 4-8 to 8-12 kHz, where the box's sounds fall 3-4 dB. Whether this is what his ear has called
   the extra, artificial layer is a guess, not tested. The cause is not known either: the breath's source (white to
   10 kHz; a jet through a rabbit's tiny glottis may really reach about 8 kHz), or the tube passing too much above
   8 kHz (the voice part is too bright there too, by about 18 dB).
5. **Cost.** The rounds' renders are the time (level 2: about 0.6 s per sound on 4 cores; level 3 about 3 s). The
   gels, the waves and the measures all run in minutes on the stored readings.
