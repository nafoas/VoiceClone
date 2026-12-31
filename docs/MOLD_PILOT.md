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
