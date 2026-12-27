# The one-mouth game: the ledger

Every round of the elimination game (WORKPLAN Step 8), candidate by candidate: who played, who was eliminated and
why, who survived. The raw records are in `analysis/onemouth/step8_game_*.json`; the method in
`docs/ONE_MOUTH_GAME.md`.

**The rules as played** (Da Boss 12-22):
- each candidate is an anatomy: size (tube 4-20 cm), the tube's length against its size, the walls' mass and loss,
  the nose's and nostrils' width, the sinuses' volume, the microphone's tilt (Step 7.2's ranges);
- it makes its own ũ with his real folds (the 64-point r5 folds, steady) against its own tube: folds (size, push,
  rest gap, damping) and the ũ's shape (8 widths, velum) searched together, every slope from the full pass at
  88.2 kHz; judged at 176.4 kHz on all 104 values of his ũ (7 frames, joins left out);
- error bars widened by the room's and codec's share (Step 8a);
- eliminated if its misfit is beyond the summed 3-sigma bound, n + 3 sqrt(2n) = 147.3 for 104 values; a candidate
  just over the line is first polished at 176.4 kHz;
- round 1 in waves: 256 starting mouths (scrambled Sobol), then new candidates near the survivors, moved downhill in
  their anatomy;
- each survivor's unsteadiness (push strength, push range, breath noise) is fitted to his jitter, shimmer and
  frame unsteadiness; its levels are rechecked with each bar raised to its own spread where that is larger.

## Round 1 (the ũ) on the fake

The fake: a known mouth (the template's size and length; walls, nose, nostrils, sinuses and microphone tilt drawn as
Step 7.2's first fake; its ũ 1.3 dB rms off the template's widths), its folds 1.2× larger, pushed 1.3× harder, rest
gap 0.010, damping 0.08; made by the same 64-point folds at 176.4 kHz; his frames; noise at his plain bars.

**Smoke test** (`analysis/onemouth/step8_game_smoke.json`), before the wave:

| Candidate | Tube | Misfit (bound 147.3) | Verdict | Minutes |
|---|---|---|---|---|
| the truth's own anatomy | 9.7 cm | 79.3 | survives | 19 |
| the truth's, smallest size | 4.0 cm | 1393 | eliminated | 29 |
| the truth's, largest size | 20.0 cm | 508 | eliminated | 33 |
| one in between | 7.3 cm | 1045 | eliminated | 20 |

**Wave 1** (256 starting mouths, Sobol over every size 4-20 cm, proportion, nose, side spaces and microphone tilt;
12-22 19:41 to 12-23 17:33 UTC, about 20 minutes per candidate per core). Results:
`analysis/onemouth/step8_game_fake_wave1.json`, summary `analysis/onemouth/step8_game_fake_wave1_report.txt`.
The session's worker restarted at 12-23 02:05 UTC and stopped the wave at 59 of 256; every finished candidate was
saved, and the wave was resumed at 02:09 (the four under way restarted from scratch).

**19 of 256 survive** (bound 147.3), tubes 7.5-16.1 cm, median 10.3; the truth (9.7 cm) is inside:

| Tube | Played | Survive | Best misfit |
|---|---|---|---|
| 4-6 cm | 64 | 0 | 582 |
| 6-8 cm | 47 | 3 | 123 |
| 8-9 cm | 18 | 2 | 96 |
| 9-10 cm | 16 | 4 | 107 |
| 10-11 cm | 16 | 1 | 96 |
| 11-12 cm | 14 | 3 | 102 |
| 12-14 cm | 24 | 3 | 113 |
| 14-17 cm | 31 | 3 | 127 |
| 17-20 cm | 26 | 0 | 212 |

Survivors (candidate, tube, misfit): 109 8.7 cm 96.1; 163 10.3 cm 96.4; 235 11.6 cm 102.0; 51 9.6 cm 106.5; 43 11.9 cm
112.2; 84 12.1 cm 113.3; 115 9.6 cm 119.0; 93 8.0 cm 123.3; 12 9.8 cm 126.4; 96 14.3 cm 126.6; 189 7.6 cm 129.4; 196
12.3 cm 130.4; 111 16.1 cm 136.4; 11 11.1 cm 139.3; 179 9.4 cm 140.5; 194 7.5 cm 142.9; 95 14.7 cm 143.2; 123 12.5 cm
145.5; 18 8.9 cm 145.5. Closest misses: 37 6.1 cm 147.6; 252 10.5 cm 153.1; 171 12.0 cm 154.1; 224 14.2 cm 154.4.

25 could not be scored: their folds, settled in the search at 88.2 kHz, were silent at the judge's 176.4 kHz. One of
them (60, 10.7 cm) came within twice the bound by the search (150.4); judged again from cold, it is silent there too,
so it stays unscored (eliminated).

As Step 8b found, the ũ alone keeps a spread of sizes (here x0.77 to x1.66 the truth's): it throws out the smallest
and largest mouths, and the later rounds (the same anatomy and folds for every sound) have to do the narrowing.

**New candidates near the survivors** (`scripts/onemouth/step8_round1.py refine`; 12-23 17:48-19:30 UTC;
`analysis/onemouth/step8_round1_fake_refine.json`): the 12 best survivors each moved downhill in anatomy, folds and ũ
shape together, every slope from the full pass, judged at 176.4 kHz. 11 survive, all closer than before:

| Candidate | Tube before → after | Misfit before → after |
|---|---|---|
| 115 | 9.6 → 9.71 cm | 119.0 → 69.1 |
| 196 | 12.3 → 11.69 cm | 130.4 → 75.3 |
| 163 | 10.3 → 10.39 cm | 96.4 → 75.5 |
| 51 | 9.6 → 9.63 cm | 106.5 → 76.3 |
| 84 | 12.1 → 11.87 cm | 113.3 → 78.4 |
| 93 | 8.0 → 8.16 cm | 123.3 → 78.7 |
| 109 | 8.7 → 8.62 cm | 96.1 → 80.0 |
| 96 | 14.3 → 14.41 cm | 126.6 → 80.6 |
| 235 | 11.6 → 11.56 cm | 102.0 → 92.2 |
| 43 | 11.9 → 11.84 cm | 112.2 → 95.3 |
| 189 | 7.6 → 7.87 cm | 129.4 → 102.0 |
| 12 | 9.8 → 9.97 cm | 126.4 → 353.6 (not a verdict: see below) |

The truth's own misfit is 75.8; misfits below it are the noise fitted. Sizes barely move: on the ũ alone a tube from
x0.81 to x1.49 the truth's makes its ũ as well as the truth does.

Notes: the search's settled folds were not saved in this wave, so each refinement started its folds from rest.
Two (109, 189) do not start from rest at their push: started 30 % firmer, then settled at their own push. One (12)
started from rest into another vibration (misfit 694 at the start, not the wave's 126) and stayed in it, so its
refinement says nothing about it; its wave verdict stands. From now on the search's settled folds are saved, and the
refinement continues from them.

**The unsteadiness fitted to the best survivor (115)**, on the fake (`step8_round1.py unsteady`, `step8_recheck.py`;
`analysis/onemouth/step8_round1_fake_unsteady.json`, `step8_recheck_fake_115.json`): the target is the truth's own
mouth rendered with a known unsteadiness (push 0.3 of the jet's pressure to 0.5 kHz, breath -30 dB; 4 renders, read
through the room and codec like his clip): jitter 0.52 %, shimmer 0.30 dB, frame unsteadiness 0.39 / 1.02 / 2.26 /
4.76 dB by band. On the grid of 21 settings (4 renders each), the four best confirmed with 8 more renders:

| Push, its range, breath | Misfit, 4 renders | Misfit, 8 more |
|---|---|---|
| 0.3, to 2 kHz, -30 dB | 8.0 | **1.2** (every measure within 0.8 of its spread) |
| 0.3, to 2 kHz, -22 dB | 6.1 | 7.5 |
| 0.1, to 2 kHz, -22 dB | 10.7 | 11.3 |
| 0.3, to 2 kHz, none | 15.0 | 18.4 |

The push's strength and the breath are recovered; its range is not (2 kHz for the truth's 0.5 kHz): on another
mouth and other folds the same unsteadiness takes other settings (the truth's own setting gives this survivor a
jitter of 0.87 %). That is why it is fitted per survivor: the question is what makes this survivor as unsteady as
the clip, not what the truth was set to.

**Its levels rechecked** with that unsteadiness (8 renders steady, 8 unsteady, read like his clip without the room and
codec; the unsteadiness's shift of the averaged levels added to the full pass's steady prediction; the overall level
refitted): steady 69.0; unsteady in his bars 77.1; **each bar raised to the survivor's own spread 74.4 (bound 147.3):
it survives.** The unsteadiness lowers the averaged 2-4 kHz by 0.4 dB and 4-8 kHz by 0.7 dB; its own spread there is
1.5 and 2.4 dB, raising 5 of the 104 bars.

**Round 1 on the fake, in sum:** the game keeps the truth's size (9.7 cm) among 11 survivors from 7.9 to 14.4 cm,
throws out every mouth under 6 cm or over 17 cm, and its best survivor (9.71 cm) is the closest to the truth's size.
The unsteadiness fit finds settings that make that survivor as unsteady as the target, and with them it still
survives. Next: the same on his clip.

## Round 1 (the ũ) on his clip

**Wave 1** (the same 256 starting mouths, his clip's ũ, his widened bars): running since 12-23 19:34 UTC.

**Seen at 55 of 256 (12-24 00:40 UTC), no cause claimed:** no survivor yet (best 402, an 8.9 cm tube; bound 147).
The best candidates miss the same way. His ũ's 5th harmonic (~1.33 kHz) is 15 dB stronger in its last four frames
(0.666-0.700 s) than in its first three (0.632-0.655 s), relative to the 1st; the pitch barely changes (256-268 Hz).
One fixed ũ shape (the grain Step 7.3 chose on fakes: one shape per sound) cannot do both, and the best candidates
split the difference: their 5th harmonic 3-8 dB too strong in the first three frames and 2-10 dB too weak in the last
four; their 4th 5-7 dB too strong throughout. Harmonics 4-5 carry about a third of their misfit, and the first and last
frames the most. The first frames are 22-45 ms after the m's release: likely the mouth still moving out of the m
(Step 7: "the motion lives at the joins"). Tube only (no folds): over the whole anatomy range, the nose, nostrils,
sinus and walls give the 4th harmonic a dip of at most 4 dB below its neighbours; his, in the last four frames, is 10-13
dB (`out/onemouth/his_wave1_best_resid.json`).

**Paused at 58 of 256** (12-24 00:40 UTC; the machine restarted at 01:04 and stopped it, as Da Boss had just decided to
pause it): no survivor; best 402 (8.9 cm), 422 (18.7 cm), 426 (10.2 cm), 443 (9.6 cm), 449 (13.5 cm). Kept on record as
round 1 with one fixed ũ shape and steady air. Next: movement within each sound (WORKPLAN Step 8, decided 12-24).

## Movement within a sound: the test on fakes (Da Boss 12-24, "Build the movement")

Built: `scripts/onemouth/step8_move.py`. Across a sound's frames, a candidate's sound may change in a straight line in
time from its start to its end, along: the air push (log of the lungs' pressure), the lips (log area at the lips), the
tongue's body (throat wider and mouth narrower, or the reverse), the soft palate (the opening into the nose), or every
width and the velum free (for comparison). Each frame's folds move against that frame's own tube at that frame's push.
Checked: with no movement it gives the still sound exactly (84.348 both).

Fakes (`scripts/onemouth/step8_move_test.py`; the round-1 fake's mouth and folds; fitted on frames 0, 2, 4, 6 and
judged on 1, 3, 5):
- `fake`, `still1`, `still2`: nothing moves (three noise draws);
- `movefake`: the lips open +0.6, the soft palate +0.08 cm², the push +0.2; worth 62 in his widened bars (about 3 dB by
  the end);
- `movefake2`, nearer his ũ's size: the soft palate closes 0.1 cm², the lips +0.6, the push +0.2; worth 194 (up to
  9 dB at the 4th harmonic by the end). His own 5th harmonic moves 15 dB.

**First test, each movement added afterwards to the still fit (a local fit; held-back misfit, fitted misfit in
brackets; `none` is the still fit given the same further steps):**

| Fake | still | none | push | lips | tongue | velum | all widths |
|---|---|---|---|---|---|---|---|
| fake | 36.2 (48.1) | 35.6 (47.7) | 35.6 (47.7) | 35.5 (47.7) | 35.4 (47.7) | 35.6 (47.6) | 35.4 (46.2) |
| still1 | 42.7 (34.5) | 42.7 (34.5) | 44.6 (29.9) | 45.2 (34.0) | 41.4 (32.3) | 46.6 (32.8) | 44.2 (25.0) |
| still2 | 49.1 (40.7) | 46.0 (38.5) | 51.2 (30.6) | 46.6 (39.1) | 46.5 (38.6) | 45.6 (38.2) | 47.9 (31.2) |
| movefake | 37.2 (51.4) | 37.4 (51.3) | 38.2 (49.2) | 41.6 (40.9) | 37.9 (47.8) | 38.5 (40.5) | 41.9 (27.6) |
| movefake2 | 46.0 (67.9) | 45.9 (66.6) | 46.3 (66.4) | 46.1 (66.6) | 44.8 (66.3) | 41.0 (54.9) | 38.2 (47.7) |

What it says:
1. **No movement invented where none is:** on `fake` every movement comes out at about zero (push −0.005, lips +0.001,
   tongue −0.005, soft palate +0.002); on the two other draws a needless movement predicts the frames between worse
   (up to 5.2) or better by at most 1.3. One spurious push (−0.30 on still1) fits its own frames 4.6 better and
   predicts the others 1.9 worse: the held-back cycles refuse it.
2. **`movefake`'s movement is below what his bars can see:** the true moving mouth itself predicts the frames between
   at 37.6, the still fit at 37.2. No method could keep it.
3. **On `movefake2` the still fit found the wrong folds** (push at the top of its range, 2.5x against the true 1.3x;
   size 1.58x against 1.2x): 67.9 on its frames where the truth gets 47.5, and 46.0 on the frames between where the
   truth gets 23.3. Movements added afterwards stay near that wrong place (the soft palate closes 0.024 of the true
   0.1). **So a movement must be free during the whole search, not added to a still fit.** The test continues that
   way (the whole search, from the game's starts, with the movement free from the beginning; and, on `movefake2`, from
   its true folds, to separate what the held-back cycles can see from what the search can find).

**Second test, the whole search with the movement free from the start** (`joint` in the same file; step8_folds.search,
24 steps downhill in folds, shape and movement together; held-back misfit, fitted misfit in brackets):

| Fake | none | push | lips | tongue | velum | push+lips+velum | all widths |
|---|---|---|---|---|---|---|---|
| fake | 36.2 (48.1) | 35.6 (46.7) | 36.1 (47.7) | 37.3 (48.6) | 36.6 (48.2) | 36.3 (47.7) | 36.2 (45.1) |
| still1 | 42.6 (34.5) | 43.3 (34.3) | 42.9 (34.8) | 40.8 (33.8) | 44.2 (33.9) | 45.5 (33.4) | 44.5 (33.0) |
| still2 | 48.5 (40.3) | 53.8 (34.3) | 46.0 (42.3) | 48.6 (31.0) | 44.8 (42.8) | 51.7 (33.9) | 47.5 (35.3) |
| movefake | 37.4 (51.3) | 39.9 (48.3) | 39.1 (42.4) | 38.4 (47.4) | 38.4 (39.2) | 41.8 (28.9) | 41.4 (28.9) |
| movefake2 | 46.0 (66.3) | 48.5 (64.8) | 47.1 (67.2) | 44.1 (59.9) | **29.4 (36.5)** | 29.5 (33.3) | 30.1 (31.0) |

From movefake2's true folds instead of the game's starts: none 53.6 (65.9); soft palate 29.8 (35.1), closing 0.090;
push, lips and soft palate 28.4 (32.2), with push +0.23, lips −0.46 (true +0.6), soft palate −0.085.

What it says:
1. **A his-size movement is found from the game's own starts**, once it is free during the whole search: on movefake2
   the soft palate closes 0.102 cm² (true 0.1), and the frames between are predicted 16.5 better than with nothing
   moving. Adding the push and lips on top changes nothing seen (29.5; push +0.26 of the true 0.2, lips +0.10 of the
   true 0.6): those two are below his bars here, as on movefake.
2. **The lips are not told apart** at this size: from the true folds their sign came out wrong (−0.46 of +0.6). The
   soft palate and the push are.
3. **The chance spread** (each single movement on the three still fakes, against none): mean +0.1, spread 2.3, the
   best chance gain 3.7, the worst loss 5.3. By Step 7.3's own rule (three times the spread) the margin for the ũ
   alone is about 7. (The margin of about 80 was set the same way, but for the whole clip's held-back frames; the ũ's
   held-back misfit is only 30-50 in all.) By about 7, the his-size movement is kept (16.5), movefake's is refused
   (too small to be seen), and no needless movement is kept. **The margin is Da Boss's call.**

Next: one at a time on every fake (each other movement added to the best set), then his clip's best five mouths of
the paused round (18, 40, 35, 51, 0) the same way.

**Third test, one at a time** (`forward`; each other movement added to the set that predicts the frames between
best, the whole search each time; the held-back misfit along each fake's path):

| Fake | Path (held-back misfit) | Kept, by a margin of about 7 |
|---|---|---|
| fake | none 36.2 → push 35.6 → push+tongue 35.3 → +velum 36.3 → all four 35.9 | nothing |
| still1 | none 42.6 → tongue 40.8 → lips+tongue 42.1 → +push 45.3 → all four 45.6 | nothing |
| still2 | none 48.5 → velum 44.8 → lips+velum 46.7 → +tongue 47.9 → all four 50.9 | nothing |
| movefake | none 37.4 → velum 38.4 → tongue+velum 38.3 → +push 39.5 → all four 39.8 | nothing (too small to see) |
| movefake2 | none 46.0 → **velum 29.4** → push+velum 29.0 → +tongue 29.2 → all four 28.9 | **the soft palate, −0.102 (true −0.1)** |

So the method keeps the movement his bars can show (and finds its size), keeps nothing on the still fakes, and does
not invent the movements too small to be seen. On movefake2 the push is found (+0.27 of the true +0.2) but adds only
0.4; the lips are not pinned (+0.95 with all four free, true +0.6).

**The nesting rule (added while his clip's test ran):** a fit with one more movement can always do what the same mouth
with one fewer did, so if its search comes out worse on its own frames, it is fitted again from that simpler fit, and
the better of the two by the fitted frames only is kept (the frames between never choose). Mouth 0's tongue was the
clear case: its search fitted its frames at 1038, the still mouth at 508; refitted, 446 (tongue back −0.68), and the
frames between 266.5 against 317.0. Folds silent from rest are started with a harder push (1.3, 1.6, 2x) and settled
back at their own, as in round 1. The fakes' rows get the same refit (queued). Also seen on the fakes: the folds' push
often sits at the top of its range (2.5x; true 1.3x) over four frames, including the fit that found movefake2's soft
palate exactly; fold settings over four frames are loosely pinned (as Step 7 found).

### On his clip: the best five mouths of the paused round (`scripts/onemouth/step8_move_his.py`)

Fitted on frames 0, 2, 4, 6, judged on 1, 3, 5 (the held-back misfit along each mouth's one-at-a-time path;
**preliminary**: before mouth 40's refits with the kick start, mouth 35's tongue refit with its range doubled, and the
held-back predictions again at the judge's step rate):

| Mouth | Path (held-back misfit) | Kept by about 7 | All widths free |
|---|---|---|---|
| 18 (8.9 cm) | none 130.4 → tongue 114.7 → tongue+velum **102.4** → +lips 102.9 → all four 97.5 | tongue −0.95, soft palate +0.02 | 110.6 |
| 35 (10.2 cm) | none 181.0 → push **122.3** → push+tongue 119.5 → +velum 116.4 → all four 114.3 | push +0.23 | 146.0 |
| 51 (9.6 cm) | none 142.9 → lips **110.2** → lips+tongue 130.5 → +velum 130.5 → all four 385.4 | lips +0.83 | 146.4 |
| 0 (13.5 cm) | none 317.0 → push 228.6 → push+velum **211.9** → +lips 211.9 → all four 213.7 | push +0.39, soft palate −0.16 | 237.0 |
| 40 (18.7 cm) | none (folds silent on the frames between) → tongue 182.4 → push+tongue 170.8 → +lips 164.4 → all four 194.8 | (no still baseline) | 221.0 |

What it says (preliminary):
1. **His ũ moves**, on every mouth that can be judged: the held-back frames are predicted 28 to 105 better with the
   kept movements than with none, 3 to 13 times the margin.
2. **The real mouth's own movements beat every width free** on every mouth (110.6 against 102.4, 146.0 against 122.3,
   146.4 against 110.2, 237.0 against 211.9).
3. **Which movement depends on the mouth**: the tongue's body moving back (18), the push rising (35, 0; Da Boss's
   first idea), the lips opening (51), the soft palate (18, 0). Movement and anatomy trade off: the clip, judged one
   mouth at a time, does not yet say which it was. No cause claimed.
4. Mouth 35's tongue sits at the edge of its range (−1.5; the range is a search setting); refitted with it doubled.
5. No mouth reaches the bound yet: mouth 18 with its kept movements is about 255 over the whole ũ (152.3 + 102.4)
   against 147.3; without movement its round-1 judgement was 402.

**The fakes again, with the nesting rule** (19 rows refitted; the one-at-a-time paths then rerun where they changed):

| Fake | Path (held-back misfit) | Kept |
|---|---|---|
| fake | none 36.2 → tongue 35.4 (−0.008) → lips+tongue 33.4 → +velum 35.6 → all four 36.9 | nothing |
| still1 | none 42.6 → tongue 40.8 → lips+tongue 42.1 → +push 41.8 → all four 41.9 | nothing |
| still2 | none 48.5 → tongue 48.6 → lips+tongue 46.3 → +velum 47.9 → all four 47.9 | nothing |
| movefake | none 37.4 → velum 38.4 → tongue+velum 38.3 → +push 39.5 → all four 39.8 | nothing |
| movefake2 | none 46.0 → **velum 29.4** (−0.102) → push+velum 29.0 → +tongue 29.3 → all four 29.3 | the soft palate |

The chance spread, single movements on the three still fakes against none: mean +0.5, spread 1.8, the best chance gain
1.8 (still2's 3.7 before was a lost search: refitted, its soft palate is −0.008 and it predicts 0.5 worse). Three
times the spread: about 5. Every kept movement, on the fakes and on his clip, wins by 12 or more; every refused one by
3 or less: a margin anywhere from 5 to 12 keeps the same.

**The held-back predictions again at the judge's step rate (176.4 kHz;** `scripts/onemouth/step8_move_rejudge.py`; each
fit's own vibration found again from its saved folds, from rest, or from start-up pushes, checked by its fitted misfit
to 1 %):
- **On the fakes** 67 of 69 fits reproduce, and the two rates agree within 1 (movefake2: none 46.0/46.0, soft palate
  29.5/29.5). The chance spread at the judge's rate: mean +0.1, spread 1.1, the best chance gain 2.0 (three times the
  spread: about 3).
- **On his clip** 49 of 65 reproduce. Mouths 35 and 0 reproduce in every fit, and the finer rate keeps their story:

| Mouth | none | + push | next | next |
|---|---|---|---|---|
| 35, search / judge | 181.0 / 183.0 | 122.4 / **127.9** | + tongue 116.3 / 121.6 | + lips 110.1 / 115.5 (+ velum 115.4) |
| 0, search / judge | 317.2 / 314.7 | 228.7 / **240.7** | + soft palate 212.1 / **212.9** | + lips 211.9 / 213.1 |

  Mouths 18, 40 and 51 sit in fragile vibrations: their still fits do not reproduce from any start (18, 40), or their
  kept movements do not (51's lips), and at the finer rate 18's tongue+soft palate goes from 102.4 to 309.3 (the soft
  palate's gain on 18 was the coarser rate's). Their numbers are not trusted either way.

**What his ũ shows, on the two mouths that can be trusted** (judge's rate; margin about 5, or 3 at the judge's rate):
the push rising across the ũ (55.1 and 74.0 better: Da Boss's first idea), then on 35 the tongue's body moving back
(6.3) and the lips opening (6.1), on 0 the soft palate (27.8). By a margin of 7, 35 keeps the push alone. No cause
claimed beyond this: which movement a mouth needs depends on its anatomy.

### Round 1 replayed with movement (Da Boss 12-24, "Replay with all four")

Started 12-24 18:18 UTC (`python scripts/onemouth/step8_game.py hismove 4`; `step8_game.candidate_move`): each of the
256 starting mouths gets its still fit (round 1's for the 58 played; the others played still first), then the whole
search with the push, lips, tongue and soft palate free to move across the ũ, and a fit continuing from the still
result; the better of the two, judged at 176.4 kHz, is its misfit. A one-step test on mouth 18 ran the whole path
(from its still 402.0 to 321.1 in one step from the still result).

**A moving ũ rendered in one piece** (`scripts/onemouth/step8_moving_render.py`, for the unsteadiness fit, the levels
recheck and listening): the folds keep vibrating while the tube changes under them (its reflection kernels at 9 shapes
along the movement, blended sample by sample; the sound leaving the mouth blended the same way) and the lungs'
pressure follows the push. Checked on movefake2's true moving mouth, against the game's frame-by-frame levels (each
frame's own tube), in the widened bars over 104 values:

| | each frame re its own first harmonic (the game's measure) | one overall level |
|---|---|---|
| no movement, the new renderer | 0.80 (the still renderer: 0.80, the same to the last digit) | 2.36 (2.36) |
| each frame's shape held, through the blending | **0.05** | 15.0 |
| the movement in time | **6.0** (the folds following a changing tube) | 38.1 |

So the blending is exact for any shape on the path, and moving in time differs from a string of held shapes by 6.0.

**Found by this check: the game discards the folds' own loudness from frame to frame.** The flow of each frame is
measured re its own first harmonic (step8_folds.frame_flow), with one overall level for the whole ũ; his clip's levels
are absolute, and his first harmonic rises 2.7 dB across the ũ (−19.0 to −16.4 dB; widened bar 0.75 dB). In round 1
every mouth's first harmonic ends 1.5-2.3 dB too quiet (its share of the misfit 5.7, 8.7, 14.7 on mouths 18, 35, 0).
With movement it matters more: a rising push makes the ũ louder (32 of the 38 above), and the measure cannot see it.

**How much it matters** (`scripts/onemouth/step8_loudness.py`, `analysis/onemouth/step8_loudness.json`): the same
fitted points read both ways at the judge's rate, from one run of their own saved vibrations, nothing refitted. His
ũ gets 2.8 dB louder from its first frame to its last (all harmonics' power; its first harmonic +2.7 dB).

| point | the flow's loudness, first frame to last | misfit re each frame's first harmonic (the game's) | misfit with loudness kept |
|---|---|---|---|
| round 1 still fits, mouths 18 / 40 / 35 / 51 / 0 (7 frames, bound 147.3) | −0.26 / −0.49 / −0.16 / −0.26 / −0.51 dB | 402 / 422 / 426 / 443 / 449 | 412 / 447 / 433 / 450 / 472 |
| mouth 35, push + soft palate (frames 0 2 4 6, bound 94.1) | +1.95 dB | 168 | **155** |
| mouth 35, push + tongue | −1.33 dB | 121 | 129 |
| mouth 35, push + lips + tongue | −1.45 dB | 116 | 128 |
| mouth 0, push + soft palate | +4.14 dB | 283 | 325 |
| mouth 0, push + lips | +3.81 dB | 322 | 354 |

The still mouths cannot get louder, and their pitch rise makes them slightly quieter: 7-25 worse each. The push
movements were chosen for what they do to the sound's shape alone; their loudness went unchecked, sometimes the
right way (mouth 35 with the soft palate, +2.0 dB) and sometimes the wrong way (mouth 35 with the tongue, −1.3 dB) or
too far (mouth 0, +4 dB). The fakes were made with the same measure, so the movement test on fakes could not catch
this. **Brought to Da Boss 12-24 (RULE ZERO); the replay keeps running meanwhile.**

### The climb's round 1, step 1: the still fits judged again with loudness kept (12-24)

Decided by Da Boss 12-24 ("yes": each frame's loudness counts; the climb, best first). The game now reads the flow in
dB of itself (`step8_folds.LOUD`). Checked against `step8_loudness.py` on its five mouths: within 0.03 (the folds'
last-bit floor), three of them to 10⁻¹⁰.

`scripts/onemouth/step8_rejudge_loud.py` (`analysis/onemouth/step8_rejudge_loud.json`): the 58 still fits already
played on his clip, one judge-rate run each from their saved vibrations, ranked. Bound 147.3 (7 frames, 104 values).

| rank | mouth | tube | still, loudness kept | still, re first harmonic (round 1) |
|---|---|---|---|---|
| 1 | **18** | 8.87 cm | **411.6** | 402.0 |
| 2 | 35 | 10.24 cm | 433.3 | 426.0 |
| 3 | 40 | 18.67 cm | 446.8 | 422.3 |
| 4 | 51 | 9.59 cm | 450.4 | 442.6 |
| 5 | 3 | 10.50 cm | 465.7 | 462.7 |
| 6 | 27 | 13.32 cm | 472.1 | 459.2 |
| 7 | 0 | 13.49 cm | 472.3 | 449.2 |
| 8 | 20 | 11.57 cm | 513.6 | 505.4 |
| 9 | 15 | 15.45 cm | 527.8 | 510.7 |
| 10 | 36 | 12.92 cm | 545.6 | 532.2 |

50 of the 58 are scored; 8 had folds that fell silent at the judge's step rate (1, 12, 14, 21, 25, 33, 42, 49).
**The leader is mouth 18.** It is played with the four movements once the movement test on the loud fakes is done
(the workplan's order: the fakes before his clip).

### The moving render with loudness kept (12-24, `step8_moving_render.py check`, `..._check_loud.json`)

The render check again, on the fakes remade with loudness kept, the game's levels now in dB of the flow itself
(widened bars, 104 values):

| | each frame re its own first harmonic | one overall level (before: the game re first harmonic) |
|---|---|---|
| no movement (still fake's truth) | 0.81 | **1.02** (2.36) |
| movefake2's true movement, in time | 6.0 | **6.5** (38.1) |
| each frame's shape held, through the blending | 0.05 | (each held render is scaled to his level on its own: not comparable) |

So the render and the game now agree on loudness too: the moving ũ differs from the game's frame-by-frame reading by
6.5, nearly all of it the folds following a tube that changes under them (6.0 without the loudness). The leader's
unsteadiness fit and levels recheck use this render (`scripts/onemouth/step8_leader_checks.py`).

**Also built for the leader's checks:** `scripts/onemouth/step8_refine_move.py` (anatomy, folds, shape and movement
downhill together, every slope of every candidate side by side on the pool; checked to the last bit against one flow
at a time). Found while building them: the still recheck told the steady renders apart by "no push turbulence", which
would also take in a breath-only best; fixed (mouth 115's recheck, push 0.3, was not affected).

### The movement test again, on the fakes remade with loudness kept (12-25, `step8_move_test.py`, `step8_move_loud_summary.py`)

Decided by Da Boss 12-24 ("yes"): the movement test redone on fakes made with each frame's loudness kept, before his
clip is played again. The same fakes, frames and searches as the first test (fitted on frames 0, 2, 4, 6; judged on 1,
3, 5; the whole search with the movements free from the start, then one at a time; the nesting rule), one search at
a time on all four processors (68 searches, 2 h 50 min; the first test took 18 CPU-hours). The one-at-a-time paths
(held-back misfit), the movements kept by the margin of about 5:

| Fake | Path, loudness kept | Kept | First test's kept |
|---|---|---|---|
| fake | none 35.0 → lips 35.0 → lips+tongue 36.3 → +push 36.9 → all four 37.0 | nothing | nothing |
| still1 | none 43.8 → tongue 41.5 → lips+tongue 42.1 → +push 42.1 → all four 43.3 | nothing | nothing |
| still2 | none 43.9 → lips 44.9 → push+lips 43.4 → +velum 44.2 → all four 47.0 | nothing | nothing |
| movefake (lips +0.6, soft palate +0.08, push +0.2) | none 48.0 → **tongue 38.6** (−1.00) → tongue+velum 38.8 → +push 40.4 → all four 42.3 | **the tongue (wrong)** | nothing (too small to see) |
| movefake2 (soft palate −0.1, lips +0.6, push +0.2) | none 74.5 → **push 44.4** (+0.32) → **push+velum 29.4** (+0.27, −0.100) → +lips 29.5 → all four 29.3 | **the push and the soft palate** | the soft palate |

The chance spread (single movements on the three still fakes, against none): mean +0.5, spread 1.5, the best chance
gain 2.3, the worst loss 2.3; three times the spread is still about 5.

What it says:
1. **No movement invented where none is**, as before.
2. **The push is now found** on movefake2 (+0.27 of the true +0.2, and the soft palate −0.100 of −0.1), because the
   push mainly changes loudness and loudness now counts. The lips stay unpinned at this size (+0.02 with all four).
3. **On movefake the movement is now visible** (the held-back frames 48.0 with nothing moving against 38-42 with
   movement), **but the one-at-a-time choice picks a stand-in:** the tongue alone predicts the frames between best
   (38.6) while fitting its own frames far worse (58.4) than the true set (push, lips, soft palate: 28.4, found at
   +0.23, +0.65, +0.11 of the true +0.2, +0.6, +0.08). The true set predicts the frames between at 42.6: 4.0 worse than
   the tongue, about 2.6 times the chance spread, so the choice between near-equal single movements is partly chance.
4. **With all four free (as the climb plays every mouth)** the fit finds the true movement on movefake: push +0.22,
   lips +0.62, tongue −0.03, soft palate +0.11. On movefake2: push +0.29, lips +0.02, tongue +0.07, soft palate −0.094.

So for the climb (all four free on every mouth, Da Boss 12-24) the movements are found. Which movements his ũ "shows"
by the one-at-a-time rule is less certain than the first test suggested: the earlier his-clip choices (18's tongue,
35's push, 51's lips, 0's push and soft palate) can be stand-ins for each other. **Brought to Da Boss; nothing
changed.**

### The moving refine's known-answer test (12-25, `step8_refine_move.py fake_test`)

The loud fake's true mouth, its size moved +5 %, length +3 %, walls, nose and nostrils by 0.15, push +10 %, the four
movements free: refined from 256.3 to 64.4 in 16 steps (6 min). The truth's own misfit is 84.5, so the refine reaches
the noise floor and goes 20 below the truth by fitting the noise with its 25 extra unknowns (as expected). Size came
back to +2.6 % (length −1.5 %), but the walls, nose and nostrils did not (wall mass −1.51 at its range's end, wall loss
−1.02, nose +0.32, nostrils +0.32, sinuses −0.39), and the lips moved +0.58 on a fake where nothing moves. **The ũ
alone does not pin the walls, nose and sinuses** (as Step 7 found: that is what the other sounds are for). The
refine works as a downhill search; a mouth it moves within the ũ's own valley is checked again by every later rung.

### The leader's checks' known-answer test (12-25, `step8_leader_checks.py fake_truth`)

The loud fake's true mouth (the four movements free, at zero), its unsteadiness made known (push turbulence 0.3 to
500 Hz, breath −30 dB, as step8_round1's fake test): the unsteadiness fit, rendered moving in one piece, **chose the
true setting** (0.3, 500, −30; confirmed with 8 more renders at 1.4, the next 9.7). The levels recheck: steady 85.0,
with the unsteadiness 89.9 in his bars, 89.8 with each bar raised to the renders' own spread (one bar raised), bound
147.3: **passes**. 13 minutes on all four processors.

### Round 2's fake (12-25, `step8_rungs.py make_fake2`)

The loud fake's mouth (its anatomy, fold size and damping) saying his four iː's (stretches 8, 11, 14, 17; 16, 11, 16 and
24 frames; 1242 values): one iː shape (the template's widths 1.3 dB rms off), each stretch's own push (1.3× the
ledger's, spread 0.1), the fake's rest gap; the last iː moving (lips +0.3, push +0.15). Made by the 64-point folds at
176.4 kHz from cold, settled once more, noise at his plain bars (2.4 min). The truth's own misfit in the widened bars:
252.6, 112.2, 243.0, 262.6 (870.4 in all; rung 2's bound 1391.5).

### The climb's round 1 on his clip, best first (from 12-25 02:47 UTC; `step8_climb.py loop his`, `step8_climb_his_round1.json`)

One mouth at a time on all four processors: (a) the whole search with the four movements free from the game's
starts, (b) a fit from its still result, the better at 176.4 kHz; then its refine (anatomy, folds, shape and
movements together), its unsteadiness fitted to his, its levels rechecked with each bar raised to its own spread.
Bound 147.3 (104 values).

| Rank | Mouth | Still, loud | (a) / (b) | Refined | Checked | Verdict |
|---|---|---|---|---|---|---|
| 1 | 18 (8.87 cm → 8.98 cm) | 411.6 | **258.8** / 745.2 | 227.7 | 224.1 | out |

Mouth 18 (30 minutes in all):
- Its movements: tongue back −1.08, lips −0.28, push +0.02, soft palate −0.05.
- The refine took it from 300.5 to 225.5 at the search's rate, and the polish to 227.7 at the judge's rate. It took
  two of the anatomy's numbers to the ends of the search's ranges: the tube's length to 0.8× (the shortest allowed)
  and the sinuses to 4.5× (the largest). **The best mouth near 18 may lie outside the ranges.** The ranges are the
  search's settings from Step 7.2, not his; brought to Da Boss.
- Its unsteadiness: breath noise at −30 dB, no push turbulence (15.9 over his 6 statistics). That raised 5 bars
  (spread 1.8-2.1 dB above 2 kHz) and moved the levels by under 0.1 dB.

**The ranges widened (Da Boss 12-25, "Widen the ranges"; WORKPLAN):** the refine's anatomy ranges are twice as wide
in log. Mouth 18's refine with Step 7.2's ranges stays on record (`step8_climb_his_refine_18_narrow.json`, checks
`..._checks_18_narrow.json`). It is refined again from where that one stopped, then checked again.

| Rank | Mouth | Still, loud | (a) / (b) | Refined | Checked | Verdict |
|---|---|---|---|---|---|---|
| 1 | 18, wide ranges (9.10 cm) | 411.6 | (as above) | 215.8 | 227.6 | out |
| 2 | 35 (10.24 cm → 10.28 cm) | 433.3 | 269.5 / **251.0** | 166.2 after 24 steps, still going down | (stopped) | refine continued |

Mouth 18's unsteadiness with the wide ranges was again breath noise only. Mouth 35's first refine (24 steps) is kept as
`step8_climb_his_refine_35_short.json`. It reached the bottom of the push's range and the end of the tongue's movement,
which were then widened too (WORKPLAN, 12-25).

**Mouth 35's continued refine and its checks (12-25):**
- Its refine converged at 164.5, after 16 more steps with the wide ranges. Nothing is at a range's end, and nothing is
  past Step 7.2's ranges. Tube 10.17 cm. Movements: push +0.17, lips −0.37, tongue −1.47, soft palate +0.02.
- **The check code passed it, 113.2 against 147.3, but the pass rests on an unsteadiness his clip does not have:**
  - the unsteadiness fit chose the grid's roughest push turbulence, 1.0 to 0.5 kHz;
  - its statistics against his: jitter 1.79 % (his 0.23 %), shimmer 0.79 dB (his 0.15), frame unsteadiness
    1.69 / 3.89 / 3.63 / 4.05 dB (his 0.56 / 1.73 / 3.24 / 3.58);
  - its misfit there is 39.4 over 6 values, against the line of 16.4 for 6;
  - its renders' own spread (median 1.3 / 4.1 / 2.9 / 5.7 dB by band) then raised 74 of the 104 bars;
  - unraised: 164.5 steady and 297.6 with that unsteadiness's shift, both over the line.
- The plan says each survivor's unsteadiness is "set so their jitter, shimmer and frame-to-frame spread match his".
  The code takes the grid's closest setting, but never asks whether it matches.
- **So it is not counted as a pass:** no sealed predictions and no ABX yet. Brought to Da Boss.
- A finer grid on mouth 35 (push 0.01-0.05, breath noise to −14 dB) is a diagnostic only:
  `step8_climb_his_unsteady_fine_35.json`.

**The finer unsteadiness grid on mouth 35 (diagnostic; `step8_climb_his_unsteady_fine_35.json`):**
- 33 more settings: push turbulence 0.01 to 0.05 of the jet's pressure, to 0.5 or 2 kHz, with breath noise from none to
  −18 dB, plus breath noise alone at −26, −18 and −14 dB.
- None matches his. The best, breath noise at −18 dB, gives 90.9 over his 6 values (the line is 16.4).
  - jitter 0.16 % (his 0.23); shimmer 0.08 dB (his 0.15);
  - frame unsteadiness 0.24 / 0.99 / 2.24 / 3.49 dB (his 0.56 / 1.73 / 3.24 / 3.58).
- **Mouth 35's ũ is either too steady or far too rough:**
  - any push turbulence strong enough to give his frame unsteadiness below 2 kHz gives 3-8× his jitter;
  - anything gentler leaves it steadier than him.
- His clip pairs low jitter with large frame-to-frame unsteadiness below 2 kHz. Mouth 18 came close to that pairing
  (15.9 over the 6, within the line).

**The ABX on mouth 35 (onemouth5.wav, 12-25).** Da Boss: "It sounds rough and tonally, but it is leaps and bounds
better than all the previous iterations of this project. The tones are getting richer, more bnuy, and are slowly
forming into a shape that is reminiscent of a little bun."
- The roughness he hears is what the numbers flagged: its unsteadiness is 8× his jitter and 5× his shimmer.
- Its tone colour (steady misfit 164.5, the nearest yet) is heard as the best so far.
- The climb waits for his go: mouth 35 climbs, or a match is required and the climb goes on to mouth 40.

### Rung 2 (the four iː's) on the fake, its true mouth (12-26; `step8_round2_fake_truth.json`)

The fake's true ũ mouth starts the climb. Each iː is found for it, with the template's shape, from two starts, and the
other unknowns held. Then the whole mouth (85 unknowns) is moved downhill on rungs 1 and 2 together.

| | Rung 1 (ũ) | Rung 2 (4 iː's) |
|---|---|---|
| The truth's own misfit | 84.5 | 870.4 |
| Each iː found, the rest held | 85.0 | 836.2 |
| After the joint refine (4 steps, then it stopped going down) | 72.3 | 835.5 |
| Bound | 147.3 | 1391.5 |

Each iː: 249.5, 100.5, 226.2, 259.4. **It passes.**

What it found, against the truth:
- **The folds:** size 1.206 (truth 1.2), damping 0.0803 (0.08).
- **The anatomy** stays near the truth (it started there). The walls' mass moved −0.18 (log). Nose, nostrils, sinuses
  and tilt are within 0.03.
- **The four iː shapes (8.7: one shape?):**
  - each is 0.05 / 0.16 / 0.12 / 0.06 rms (log width) from the truth's one shape;
  - each is 0.06-0.12 from their own mean, and that mean is 0.06 from the truth;
  - for scale, the truth's shape is 0.15 rms from the template.
- **The pushes:** 1.30 / 1.39 / 1.31 / 1.56 (truth 1.27 / 1.41 / 1.38 / 1.39).
- **The movements are not pinned down on the iː's:**
  - the moving iː (17) found push +0.11 and lips +0.64 (truth +0.15 and +0.30);
  - two still iː's found lip movements of +0.33 and +0.58, which they do not have.
  - This is the stand-in seen on the ũ's fakes: the iː's levels hold the movements loosely.

It took 37 minutes: 31 for the four iː's, 6 for the joint refine. (The first run crashed after the joint refine, while
reading the truth with the wrong layout; it was fixed, and the run resumed from its record.)

### The rung checks on the fake's rung-2 result (12-26; `step8_climb_fake_r2_truth_checks.json`)

`step8_rung_checks.py` first reproduced `step8_leader_checks` on mouth 35's ũ, number for number: 164.5, 297.6 and
113.2, the same setting, 74 bars. It did so before and after the fix below.

On the fake's true mouth after rung 2 (the true unsteadiness is push 0.3 to 0.5 kHz with breath noise −30 dB, in every
stretch):

| Stretch | Chosen unsteadiness | Its misfit (6 values; line 16.4) | Steady | Checked | Bound | Bars raised |
|---|---|---|---|---|---|---|
| ũ 6 | 0.1, 0.5 kHz, −22 dB | 5.4 | 72.2 | 78.1 | 147.3 | 7 |
| iː 8 | breath −30 dB only | 1.7 | 249.3 | 315.7 | 416.0 | 43 |
| iː 11 | 0.1, 2 kHz, −22 dB | 2.0 | 100.7 | 129.7 | 223.0 | 40 |
| iː 14 | 0.3, 2 kHz, −22 dB | 0.6 | 226.2 | 244.5 | 381.3 | 91 |
| iː 17 | **0.3, 0.5 kHz, −30 dB (the truth's)** | 4.6 | 259.3 | 262.2 | 516.9 | 71 |

- **Rung 1: 78.1 against 147.3. Rung 2: 952.1 against 1391.5. It passes**, and every stretch's unsteadiness matches.
- **The setting itself is not pinned down:** settings near the truth's match as well, and only iː 17 chose the truth's
  own. The statistics fix how unsteady a sound is, not which mix of push turbulence and breath noise makes it.
- **The checked misfit rises above the steady one on this fake** (835 → 952 on rung 2). The fake's levels were made
  steady, while its unsteadiness targets come from unsteady renders, so adding the unsteadiness's shift moves the
  prediction away from levels that never had it. In his clip, his levels carry his own unsteadiness. This is a limit
  of the fake, recorded.

**A fix found here:** the iː's were first read at the ũ's place in the clip (silence) and at the ũ's level, because
two helpers assumed the ũ. They now read each stretch in its own segment, at his level there. Nothing on the ũ
changed (checked again after the fix).

### Mouth 35 on rung 2 of his clip, first try (12-26; `out/onemouth/step8_climb2_his_35_first.log`)

| | Starts tried | Result |
|---|---|---|
| iː 8 (16 frames, f0 262-268 Hz) | 17649 from the ũ's push and gap; 17341 from the ledger's | the better start moved downhill: **2544.6** (bound for its 338 values about 416) |
| iː 11 (11 frames, f0 371-392 Hz, his highest) | both | **silent**: the folds would not start, even pushed 1.3×, 1.6× and 2× |

**The rule wasn't fully followed:** each new sound had been fitted only from its better start, with no space-filling
starts when every start was silent. The climb's rule is that a mouth is out only after its fit from its parent's
result and its fit from the game's own starts both fail. Round 1 gives every candidate both:
- the game's starts;
- space-filling fold settings when it is silent at all of them.

**Fixed (`step8_rungs.play_new`)**:
- every start that sings is now fitted on its own, and the better fit is kept;
- when every start is silent, up to 16 space-filling (push, rest gap) points are tried, as `step8_folds.search` does.

The first attempts are kept as `his_r2_35_{8,11}_first.pkl`. Mouth 35's iː's are replayed with the fix. The fake's
rung 2 had passed with the narrower version; the fix only adds fits.

### Mouth 35 on rung 2 of his clip, with the fix (12-26; `step8_climb_his_r2_35.json`, `..._r2_35_checks.json`)

Each iː was found with mouth 35's anatomy and folds held, from every start that sang. Then all 85 unknowns were moved
together (the joint refine), then the checks were run on all five sounds.

| Stretch | How it sang | Found | After the joint refine | Checked (its unsteadiness, misfit over 6) | Bound |
|---|---|---|---|---|---|
| ũ 6 | (rung 1) | 164.5 | 164.5 | **158.1** (0.3 to 0.5 kHz, −22 dB; 17.2), 20 bars raised | 147.3 |
| iː 8 | both starts; the ledger's better | 2516.6 | 2503.7 | 1776.6 (breath −30 dB; 47.7) | 416.0 |
| iː 11 | only a space-filling start, push 4× | 817.2 | 820.4 | 231.4 (1.0 to 0.5 kHz, −30 dB; 18.8), 147 of 168 raised | 223.0 |
| iː 14 | only a space-filling start, push 4× | 3397.7 | 3423.2 | 2476.2 (breath −30 dB; 23.8) | 381.3 |
| iː 17 | only a space-filling start, push 4× | 3546.6 | 3722.2 | 3186.2 (0.1 to 2 kHz, −30 dB; 10.1) | 516.9 |

- **Rung 1: 158.1 against 147.3. Rung 2: 7670.4 against 1391.5. Mouth 35 is out** (both its fits, from the parent's
  start and from the game's, failed on every iː).
- **The joint refine found no step downhill:** every step it tried was worse, down to the smallest, so it stopped at
  its start. The fake's joint refine, which started close to its answer, did go down.
- **Why the iː's fail:**
  - **Its folds:** mouth 35's folds, fitted on the ũ alone, are heavily damped (0.175, about 3× the ledger's 0.06). At
    the iː's higher pitches (331-389 Hz against the ũ's ~270), they only vibrated when pushed 4× the ledger's push.
    They ended at 4.8-5.6×, and iː 17's push is at the top of its range.
  - **Its tube:** the iː shapes reach the end of the widths' range (20× the template's area) in one or two regions
    each. That end is the 1-D tube's limit in his band.
- **The ũ's verdict did not hold on its re-check:** 113.2 in its first checks, 158.1 here.
  - The mouth is the same (the joint refine did not move it). Its settled folds were carried to 176.4 kHz another way,
    so the renders differed in their last bits.
  - The unsteadiness that won changed: (1.0, 0.5 kHz, none), 39.4 over his 6 values, in the first; (0.3, 0.5 kHz,
    −22 dB), 17.2, here.
  - The rough setting's spread had raised 74 bars; this one raises 20.
  - **So the pass at rung 1 rested on a choice between unsteadiness settings that chance can flip.** iː 11 shows the
    same: the roughest push turbulence raised 147 of its 168 bars and cut 820 to 231.

### Mouth 35's 32 variations (Da Boss 12-26, "Try its variations"; `step8_variations.py`, `..._variations_35.json`)

- **How they are found:**
  - The curvature is the refine's own, measured at mouth 35's ũ point: the ũ's misfit at 88.2 kHz in the widened bars,
    every slope by the full pass.
  - It is taken over the mouth's shared part: the anatomy (8), the folds' size and damping.
  - The ũ's own unknowns are solved out, so each direction is a change of mouth with its ũ refitted.
  - The region's edge is where the misfit has grown by mouth 35's counted margin at rung 1: 147.3 − 113.2 = 34.1.
- **Shortening:** a variation is shortened only where the mouth itself would leave its ranges. 7 of the 32 are
  shortened: the sinus volume or the nostrils, at their ends. The ũ's own part is only clipped, since it is refitted
  anyway.
  - The first build had also shortened 15 more, because the ũ's shape at the lips end (2.82 of 3) or its rest gap
    (0.0005) was near its end; some came out at 4 % of their length.
  - Recomputed (12-26): the curvatures were identical to the last bit, and so were the 17 variations the fix does not
    touch.
- **The 8 directions, slowest-growing first** (curvature; the main parts):

| | Curvature | Main parts |
|---|---|---|
| 1 | 0.009 | the sinus volume |
| 2 | 0.017 | the nostrils and nose |
| 3 | 0.036 | the folds' size down with their damping up (or the reverse), the walls' mass |
| 4 | 0.104 | the mic tilt, the walls' mass, the fold size |
| 5 | 0.118 | the nose against the nostrils, the damping |
| 6 | 0.213 | the fold size and damping together, the nose |
| 7 | 0.594 | the scale against the length, the walls' damping |
| 8 | 1.645 | the length against the walls' damping |

- **Played in that order** (each direction +½, −½, +1, −1), one at a time on all four processors. The first to pass
  rung 2 is the new climber.
- **Each variation:**
  1. its ũ refitted to its end (warm, from the lower of mouth 35's ũ fit as it is and as it follows the change),
     judged, then checked (rung 1);
  2. if it passes, each iː found from mouth 35's own fit of it and from the ledger's start (space-filling if silent);
  3. the joint refine;
  4. the checks on every sound.

### Mouth 35's variations: the result (12-27; `step8_climb_his_v35_NN.json`)

**None of the 32 passes rung 2.** Two passed rung 1 (13 and 21), and both then failed rung 2 by about 6.7×. The other 30
are out at rung 1. Each ũ was fitted from its parent's fit and from the game's own starts; the better fit was kept and
checked.

| Variation | Direction | Way | Foretold rise | ũ from the parent's fit | ũ from the game's starts | Checked | Unsteadiness misfit (line 16.4) | Rung 2 checked (1391.5) |
|---|---|---|---|---|---|---|---|---|
| 0 | 1 | +½ (×0.54) | 2.5 | 166.2 | 332.9 | 167.5 | 26.8 | — |
| 1 | 1 | −½ (×0.84) | 6.1 | 360.5 | 2318.4 | 455.9 | 17.8 | — |
| 2 (= 0) | 1 | +1 (×0.27) | 2.5 | 166.2 | 332.9 | 167.5 | 26.8 | — |
| 3 (= 1) | 1 | −1 (×0.42) | 6.1 | 360.5 | 2318.4 | 455.9 | 17.8 | — |
| 4 | 2 | +½ | 8.5 | 224.7 | 1241.6 | 221.0 | 30.0 | — |
| 5 | 2 | −½ (×0.89) | 6.7 | 324.0 | 674.2 | 305.6 | 24.1 | — |
| 6 | 2 | +1 (×0.64) | 13.8 | 233.6 | 2226.1 | 221.5 | 15.5 | — |
| 7 (= 5) | 2 | −1 (×0.44) | 6.7 | 324.0 | 674.2 | 305.6 | 24.1 | — |
| 8 | 3 | +½ | 8.5 | 183.4 | 1576.2 | 183.7 | 30.1 | — |
| 9 | 3 | −½ | 8.5 | 241.4 | 1602.2 | 206.8 | 25.4 | — |
| 10 | 3 | +1 | 34.1 | 207.3 | 268.7 | 175.7 | 50.1 | — |
| 11 | 3 | −1 | 34.1 | silent | 528.8 | 533.2 | 6.7 | — |
| 12 | 4 | +½ | 8.5 | 171.2 | 534.0 | 174.5 | 18.5 | — |
| 13 | 4 | −½ | 8.5 | 193.3 | 1208.0 | **134.2** | 36.8 | 9287.5 |
| 14 | 4 | +1 | 34.1 | 214.2 | 1540.9 | 207.6 | 20.0 | — |
| 15 | 4 | −1 | 34.1 | 301.1 | 393.7 | 237.0 | 35.1 | — |
| 16 | 5 | +½ | 8.5 | 423.9 | 443.7 | 298.3 | 21.2 | — |
| 17 | 5 | −½ | 8.5 | 172.4 | 571.2 | 170.1 | 16.4 | — |
| 18 | 5 | +1 | 34.1 | 229.0 | 2063.1 | 172.7 | 31.1 | — |
| 19 | 5 | −1 | 34.1 | 589.9 | 487.8 | 451.2 | 12.4 | — |
| 20 | 6 | +½ | 8.5 | 178.4 | 563.9 | 180.4 | 18.9 | — |
| 21 | 6 | −½ | 8.5 | 164.5 | 712.8 | **110.7** | 32.6 | 9398.9 |
| 22 | 6 | +1 | 34.1 | 231.0 | 246.2 | 208.8 | 27.8 | — |
| 23 | 6 | −1 | 34.1 | 184.9 | 490.9 | 175.3 | 18.7 | — |
| 24 | 7 | +½ | 8.5 | 164.4 | 318.9 | 178.3 | 24.8 | — |
| 25 | 7 | −½ | 8.5 | 180.6 | 463.7 | 150.3 | 18.7 | — |
| 26 | 7 | +1 | 34.1 | 172.9 | 427.1 | 213.0 | 19.0 | — |
| 27 | 7 | −1 | 34.1 | 222.2 | 512.3 | 183.5 | 29.2 | — |
| 28 | 8 | +½ | 8.5 | 166.7 | 495.6 | 168.9 | 38.4 | — |
| 29 | 8 | −½ | 8.5 | 180.0 | 425.1 | 173.1 | 14.4 | — |
| 30 | 8 | +1 | 34.1 | 170.4 | 442.8 | 184.6 | 22.1 | — |
| 31 | 8 | −1 | 34.1 | 200.7 | 422.7 | 194.5 | 19.8 | — |

(Mouth 35 itself: the ũ 164.5 steady; its counted check 113.2, its re-check 158.1; rung 2 checked 7670.4.)

- **The curvature did not foretell the misfit.**
  - The rises it foretold were 2.5 to 34.1. The rises found, from the parent's fit, were 0 to 425.
  - The directions are long, because the ũ barely sees them at mouth 35. The sinus volume changes up to 39×, and
    over those distances the misfit is far from the curvature's bowl.
  - So most of the 32 were not mouths that pass rung 1, which is what the method asks of them. For the next
    climber's variations, the edge could be found by walking each direction with the ũ refitted, until the misfit
    has grown by the margin. **A method change, for Da Boss (RULE ZERO).**
- **The game's own starts never did better than the parent's fit**, except where the parent's start was silent or
  much worse (11, 19). Neither of those passed.
- **Both rung-1 passes rested on an unmatched rough unsteadiness:**
  - Variation 13: 36.8 over 6, 68 bars raised.
  - Variation 21: 32.6, 80 bars raised.
  - Every variation whose unsteadiness was matched (6, 11, 17, 19, 29) is out at rung 1.
  - Variation 21's ũ, checked again at rung 2, failed (168.6). 13's passed again (113.8).
  - Under Da Boss's 12-25 rule ("require a match"), neither would have passed.
- **The three mouths of this family that reached rung 2 fail it the same way:**

| Mouth | iː 8 (bound 416) | iː 11 (223) | iː 14 (381) | iː 17 (517) |
|---|---|---|---|---|
| 35 | 1777 | 231 | 2476 | 3186 |
| Variation 13 | 2180 | 411 | 2211 | 4485 |
| Variation 21 | 2250 | 537 | 3256 | 3357 |

  - Their folds were fitted on the ũ, and they only sing at the iː's pitches pushed hard.
  - The fake's true mouth passes rung 2.
  - These three are one family, so this is not yet the safeguard's "every mouth that reached the rung".
- **Falling back (the climb's rule):** no other mouth has passed rung 1, so the climb goes back to round 1's ranking.
  The next mouth is 40.

### The rung-2 audit: why every mouth fails the ee's (Da Boss 12-27, "Check the ee's first"; `step8_ee_audit.py`)

The safeguard's five points, on mouth 35's rung-2 point (its variations 13 and 21 fail the same way).

**1. Which values fail.**

| ee | Values | Bound | Mouth 35 | Edge frames (within 20 ms of the stretch's ends) | Middle | Middle's bound |
|---|---|---|---|---|---|---|
| 8 | 338 | 416 | 2517 | 263 (2 frames) | 2254 | 377 |
| 11 | 168 | 223 | 817 | 514 (6 of its 11 frames) | 304 | 122 |
| 14 | 307 | 381 | 3398 | 1922 (6 frames) | 1476 | 271 |
| 17 | 429 | 517 | 3547 | 1370 (6 frames) | 2176 | 428 |

- **The edges:** the first frame after a "t" (the voice starting) and the last frames into the fade (the voice dying)
  misfit at 16-55 per value. The ũ's and iː 8's joins with voiced sounds already leave out 20 ms; voice onsets after
  stops and the fades do not.
- **The middles:** still 4-9 per value.
  - Most of it is his frame-to-frame change: 3-10× the bars, against mouth 35's near-steady sound.
  - It is mostly smooth (frame to next frame correlated 0.2-0.5). A straight line in time removes little of it; a curve
    removes much more.
  - The rest is the average shape: 1-4 kHz, by 4-8 dB.

**2. Every mouth that reached the rung fails it the same way:** mouth 35, variations 13 and 21 (one family; edges and
middles alike).

**3. The search:**
- The climb's own joint refine stalls (every step rejected), and so does a free mouth per ee (25 unknowns): 2513 to
  2374 on iː 8, 3401 to 3397 on iː 14.
- From a new start, mouth 35's iː 14 was refitted at 2939 (the climb's: 3398), still far over. A lost-search element,
  not the cause.

**4. The measurement:**
- The bars are right for his cycle-to-cycle changes: his own second differences come to 0.8-1.4 bars² per value.
- Not in the bars, by design: his slower swells, over a few frames (25-90 ms).
- The frames: see the edges above.

**5. The physics, tested on the tube alone:**
- **The test:** mouth 35's folds' flow at each harmonic is held, and the tube made as free as each test asks (its
  anatomy too, per ee), least squares from several starts.
- **A ceiling, not a mouth:** the real folds change with the tube. At the best tube shape found with mouth 35's
  anatomy held, the real folds give 3061 on iː 8 and 7668 on iː 14, and on iː 17 they do not sing at all.

| ee: the middle (bound) | Mouth 35 | Still | The climb's movements (straight lines) | Every region, straight lines | Every region, curves | Curves + one pole and zero |
|---|---|---|---|---|---|---|
| 8 (377) | 2249 | 832 | 623 | 571 | 441 | **329**: zero 2.77 kHz, pole 2.97 kHz |
| 11 (122) | 279 | **107** | **91** | **76** | **63** | **49**: zero 2.75 kHz, pole 2.83 kHz |
| 14 (271) | 1359 | 504 | 417 | 381 | 323 | 279: zero 3.38 kHz, pole 3.28 kHz |
| 17 (428) | 2144 | 1802 | 1244 | 781 | 696 | 513: zero 3.87 kHz, pole 3.25 kHz |

On all frames (edges included), the best (every region on curves) stays 1.3-2.5× over: 590 (416), 301 (223),
952 (381), 1231 (517).

- **The widths' 1-D limit does not bind:** opening the widths' range changes the best by 0-5 %.
- **What the best tubes reach for:** without the pole and zero, every ee's tube asks for a nose about 25× wider. The
  leftover sits at 2-4 kHz.
- **One free pole and zero** (the mark of a side branch) brings two middles within their bounds and a third to its
  bound.
  - iː 8 and 11 put its zero at the same frequency (2.75-2.77 kHz) on their own.
  - **The ledger's open item 5:** the tube's side branches (beside the larynx, under the tongue) are not in the engine.
    At his size they act at 3.3-5 kHz (Step 3g).
- **After everything,** iː 17's middle is still 1.2× over, mostly in slow frame-to-frame swells.

**The audit's finding: the cause is not the mouth.** No tube in the current physics passes the ee's, even as free as
these tests make it. The causes are three changes, each brought to Da Boss before anything changes (RULE ZERO):
1. **Frames (the measurement):** voice onsets after stops and fades are left in.
2. **The movement (the method):** a straight line in three directions; his ee's move along curves, in more regions.
3. **The side branches (the physics):** not yet in the engine.

### The engine audit: can the engine ever make his sounds? (Da Boss 12-27; `docs/ONE_MOUTH_ENGINE_AUDIT.md`)

Every test on his own clip; a fake made by the engine cannot show what the engine cannot make.
- **The game hears the engine's real sound** (its forecast and its render agree within 1 dB in the middles). But it
  renders every sound already voicing: the frames after each t and into each fade could never match.
- **The engine can start a voice as he does** (his swell, from a 40 ms push rise). **It cannot round off as he
  stops:** the rest gap is fixed for a whole sound.
- **The tube's ceiling at mouth 35's size** (curves, any smooth source):
  - the ã, the ũ and the 2nd ee fit;
  - the 1st and 3rd ee only with an extra free resonance pair;
  - the ɐ˞ and the 4th ee not even then (1.4×, 1.06×).
  - Real neck-and-cavity side pockets did not supply that pair.
- **The folds cannot make the source the best tubes need** on 6 of 8 sounds. The game has one fold shape (the ledger
  leaves the shape to the clip).
- **The ɕ, p and t:** the game's engine has no hiss in the mouth and no closure or burst. In the calculator the
  engine's noise rule makes the p, nearly the t's, and misses the ɕ by 3-5 dB in a few bands.
- **Proposed** (Da Boss to decide), before any more climbing:
  - in the engine: hiss and stops; the rest gap moving; the fold shape free; the ee's extra resonance once its cause
    is found (1D against 3D with pockets);
  - in the game: voice starts and fades; curved movement;
  - then this audit again.
