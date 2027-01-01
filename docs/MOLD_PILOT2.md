# The mold's second pilot: his ũ again, texture first (Da Boss 01-01)

Da Boss, on the diagnosis's proposals (`docs/MOLD_DIAGNOSIS.md`): *"I want you to build this, but not stop until it
is done. Like, just take as much time as you need until you either get it or encounter some sort of structural
problem preventing it from matching."*

His last verdict on the target (the ũ): the pilot's listening file (`reference/archive/mold_pilot_u.wav`, A-D) is
still waiting for his ear. His standing verdict on every version: good, but too low resolution, tonal, too
regular (CLAUDE.md).

## The plan (14:20 UTC)

1. **A. The corrected chain is the gel's default** (done 14:25): each ũ at his clip's level, float through AAC at
   84 kb/s (his clip's 15.5 kHz wall). The pilot's chain: `MOLD_CHAIN=call MOLD_BITRATE=64k`.
2. **B. The breath's missing physics**, three parts, each an option (`MOLD_BREATH`, a comma list; unset: the box
   as before, bit for bit):
   - `onset`: the jet's noise starts only above a critical Reynolds number (Flanagan and Cherry's
     (Re² − Re_c²) form, on the engine's Stevens strength law), so it lives in the high-flow part of each cycle.
     One new number, the critical Reynolds number.
   - `jet`: the noise's spectrum follows the jet where it meets the tissue above the folds (the noise source's
     place, 1.5 cm × size up). There the jet has spread and slowed: width b = h + 0.2 x (a plane jet's spread),
     speed u = v √(h / b) (its momentum kept), corner St · u / b, following the flow sample by sample. One new
     number, the Strouhal number.
   - `open`: the noise heard through the open glottis. The box heard the breath as if the folds were shut, though
     the breath only exists while they are open. Now the noise's pressure wave reaches the folds inside the
     simulation, so the flow through the glottis carries it, and the folds feel it. No new number.
   Each checked: off bit-identical; then each part alone and together on D7 and the 4 nearest mouths, texture
   measures first.
3. **C. The folds:** why the box gives his source's shape (H1-H2, the soft strike, the smooth 1-2 kHz) only in
   pieces or only when rough, and why the folds' manner jumps. A diagnosis first; any fix an option.
4. **The capacity test before the mold** (BUILD_RULES §0 rule 1, "prove it can before fitting it"): a local search
   from the nearest mouths, with the new parts, on texture and tone together. If no mouth comes near him, the
   problem is structural: diagnose it, don't mold around it.
5. **D. Texture at level 3** wherever it decides; level 2's texture error counted in its bars where it only throws
   out.
6. **E. The lips' range** widened if the capacity test's mouths crowd it.
7. **The mold again:** rounds, gel and cuts with the texture measures in them, the pour, level 3, the listening file
   with sealed predictions.

## B, the breath: built and checked (`scripts/onemouth/mold_breath.py`; options of `mold_box`)

- **Off, the box is as before, bit for bit:** D7's tube (echoes, transfers, breath transfer) and its sound (voice,
  breath, flow, opening) identical to the committed box's.
- **open with no noise:** the voice, the flow and the opening bit-identical to the old box; the breath silent.
- **open against an independent calculation** (`analysis/onemouth/mold_breath_check_open.json`): D7 with its folds
  held still and open (overdamped, gap 0.06), the noise's whole sound from the simulation (the voice's change plus
  the breath) against the breath network solved with the glottis open into the windpipe (linearized at the mean
  flow and opening). Within 0.4-1.5 dB in 7 of 8 bands, 2.8 dB at 6-8 kHz (the linearized glottis's own
  approximation), coherence 0.97-1.00. The old breath (folds shut) is 21 dB weaker at 100-300 Hz and 9 dB at
  300-600 Hz, and 8 dB stronger at 4-6 kHz: the way the box's breath missed his.
- **jet:** the bank of low-passes follows the corner within about 1 dB of the ideal filter. At the nearest mouths'
  flow (40 m/s through a 0.5 mm slit), the jet reaches the source 2.9 mm wide at 17 m/s, so a textbook Strouhal
  number of 0.2 puts the corner at 1.1 kHz: where his clip says his breath must begin to fall (the diagnosis:
  about 1.5 kHz).
- **onset:** on a cycling flow (Re 190-1700), the noise's share in the loudest quarter of each cycle rises from 0.43
  (no onset) to 0.56, 0.73 and 0.94 at Re_c 500, 1,000 and 1,500 (`mold_breath_check_units.json`).
- Costs at level 2: a tube 26 s (was 17); a sound with open about 2 s (was 0.9).

## Seal: the breath's parts on real mouths (written 2027-01-01 14:38 UTC, before running)

The 4 mouths nearest him by texture (corrected chain, `mold_diag_near@his84k_all.json`) and D7, level 2, each sound
heard 3 times through his chain. Variants: the box as before; open alone; onset alone (Re_c 500, 1,000, 1,500);
jet alone (St 0.1, 0.2, 0.4); all three on a grid (Re_c 500, 1,000, 2,000 × St 0.1, 0.2, 0.4 × the breath's level
−45, −35, −25, −15 dB).
1. **open alone flattens the breath:** the breath at 4-6 kHz against its 1-2 kHz (ap_4-6k − ap_1-2k) falls by 5 dB
   or more in at least 4 of the 5 mouths.
2. **onset alone pulses it:** at the highest Re_c that leaves any breath, the pulse at 8-12 kHz rises by 0.05 or
   more over the box as before in at least 4 of 5.
3. **jet alone (St 0.2) darkens it:** ap_4-6k − ap_1-2k falls by 6 dB or more in at least 4 of 5.
4. **All three, the best of the grid per mouth:** the texture distance at least 1 bar nearer him than the box as
   before for at least 3 of 5; at least one mouth at 2.5 bars or nearer (50 % confident).
5. **The folds' own measures stay:** H1-H2, the 1-2 kHz crest and the low strike move by under 2 bars in every
   variant (70 % confident).

### Outcome (the breath's parts on real mouths), 14:45 UTC

`analysis/onemouth/mold_breath_ab_report.json` (`scripts/onemouth/mold_breath_ab.py`). The box as before, at level 2
through the corrected chain: the 4 nearest 3.49-3.78 bars on texture, D7 6.80.
1. **Failed:** open alone changes the breath's tilt (ap_4-6k − ap_1-2k) by +0.3, +0.5, −4.9, −1.4 and +11.6 dB.
2. **Failed:** onset alone leaves the pulse at 8-12 kHz where it was (−0.06 to +0.02).
3. **Failed:** jet alone at St 0.2 darkens one mouth by 22 dB, the others by 1-4 dB.
4. **Failed:** all three, the best of 36 settings per mouth: 2.89 (was 3.78), 3.76 (3.77), 3.62 (3.59), 3.38 (3.49),
   D7 6.34 (6.80). None within 2.5 bars.
5. **Failed:** the folds' own measures move too (H1-H2 up to 3.7 bars, the 1-2 kHz crest 9.5, the low strike 5.7), in
   the settings with loud breath.

**Why the nearest mouths barely moved:** their breath is 41-52 dB down, near the box's floor, so the aperiodic part
they carry is mostly not their breath at all (the pulse at 8-12 kHz stays where it is while the breath's own 8-12
kHz falls 1-19 dB with the onset). Their texture misses are led by the folds' shape: the best setting per mouth
still misses H1-H2 by 5-10 bars, the low strike by 4-7, the 1-2 kHz crest by 4, and the voice's spectrum at 1-6 kHz
by 4-7 (`vo_`). So **the breath was wrong but is not the main thing keeping the box from his ũ**; the folds' source
is. The breath's parts stay (physics the box lacked, checked), and the capacity test and the folds' diagnosis come
next.
