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

## Seal: the capacity test (written 2027-01-01 14:47 UTC, before running)

`scripts/onemouth/mold_capacity.py`: CMA-ES over all 28 numbers (the breath's three parts on), level 2, population
10, 40 generations, from two mouths near him: n1128 (J 3.06: texture 2.84, tonal 3.27) and n1174 (the tonally
nearest, with big folds). J = √((T² + D²)/2), each mouth rendered twice and heard twice through his chain, the same
seeds for every mouth.
1. From n1128 the search reaches J 2.0 or under (50 % confident).
2. At least one search's best has a texture distance of 2.0 or under (40 %).
3. Both bests still miss H1-H2 by more than 3 bars (70 %).
4. At least one best has its breath louder than −40 dB (70 %).
5. Neither best, with fresh seeds at level 3, comes within 1.5 bars on J (80 %): I expect a limit in the box.

## While the capacity test runs: three checks (no seal: measurements, not predictions)

**D, level 2's error on texture** (`scripts/onemouth/mold_texlevel.py`, `analysis/onemouth/mold_texlevel_report.json`).
The same three mouths (n1128, n1174, D7) at levels 2 and 3, 3 renders each heard twice. On most texture measures
level 2 is within 1.5 bars of level 3. It is off on the breath in the lowest bands (`ap_0.2-1k` by 4.7 bars rms,
`ap_1-2k` 3.2, one way on one mouth, the other way on the others), the 1-2 kHz crest (2.3), and, on D7 only, the
slow movements (2 to 3.6). So the texture bars must count level 2's error, as the tonal ones do, or texture must be
judged at level 3; the capacity test is judged at level 3 with fresh seeds.

**Can the tube alone make his harmonics?** (`scripts/onemouth/mold_tubecap.py`, `analysis/onemouth/mold_tubecap_*.json`).
His ũ's first 16 harmonic peaks fall steeply (H2 −10 dB, H3 −23, H4 −35, then H5 back up at −30, H13 at −47), fitted
by the box's tube at his pitch times a smooth source (a free H1-H2 and a free slope):

| Tube | rms miss over 16 harmonics |
|---|---|
| D7's | 8.3 dB |
| the box's 9 tube numbers fitted | 4.4 dB (best of 3 starts) |
| and the held anatomy free (size, length, walls, nose, nostrils, sinus, mic) | 4.2 dB |

Every fit gets H1-H4 within 2-5 dB but none makes his dip at H4 (1.07 kHz) with the peak at H5 (1.33 kHz); freeing
the anatomy does not help. A smooth source cannot make that pair; a source with a dip near H4 (a short open phase:
a pulse's spectrum dips near the harmonic 1/(open share)) could, or a nasal zero the box's nose cannot place.

**Where his energy sits within each cycle** (the mean cycle's envelope, 16 phases, the strike at phase 4):
- His 1-2 kHz periodic part peaks at phase 9-10, **half a cycle after the strike**, and is lowest at the strike.
- n1128, the texture-nearest mouth, does the opposite: its 1-2 kHz part peaks at the strike, with a deep null at
  phase 10. That is its crest miss (+4 to +5 bars).
- n1174 peaks at phase 12, nearer to him.
- His breath is almost flat over the cycle (±1-3 dB, a little more just before the strike); the box's breath swings
  more (±5 dB).

So the texture the box misses includes **timing within the cycle** (what the ear hears as a voice's grain), which the
harmonic levels do not score at all.

## The capacity test's first run: stopped at generation 16 and 11 (16:06 UTC), and why

The two searches were stopped early. While they ran, the texture bars were found too tight:
- They held only the chain's spread (one render heard many times).
- His clip is one realisation of his mouth's own noise (its turbulence and jitter). So the bar must also hold the
  render-to-render spread, and level 2's error.
- Measured on 5 mouths at both levels (`mold_texlevel.py`, `full_bar`), the render-to-render spread is 0.5-4 chain
  bars, depending on the measure and the mouth.
- Level 2's error, net of sampling noise, is over 1 bar on 7 measures (the low-band breath by 3.3 and 2.5).
- The full bars are 1.0-3.8 times the chain's: 1.0-1.7 on most measures, 2.2-3.8 on the low-band breath, the 1-2
  kHz crest, the slow level and the 1-4 kHz pulse.

Judged where it can be, as sealed:

| Start | J at start | J at stop | Texture (chain's bars) | Tonal | Texture (full bars) |
|---|---|---|---|---|---|
| n1128 | 3.06 | 2.51 (gen 13 of 16) | 2.34 | 2.66 | 1.73 |
| n1174 | 2.92 | 2.68 (gen 10 of 11) | 2.92 | 2.42 | 2.29 |

1. **Not reached by the stop:** J ≤ 2.0 from n1128 (the run did not reach its 40 generations).
2. **Failed so far:** a texture distance ≤ 2.0 on the sealed (chain's) bars.
3. **Failed:** the n1128 search **fixed H1-H2** (its gap 0.4 bars; n1174's 6.6). H1-H2 is not beyond the box.
4. **Failed:** the breath of both bests is −37 and −33 dB, not over −40.
5. **Not judged:** the level-3 check was not run on these.

Restarted as one search (3 workers) from n1128's best, on the full bars. Sealed below.

## Seal: the capacity test, second run (written 2027-01-01 16:06 UTC, before running)

`MOLD_TEXBAR=full MOLD_SIGMA=0.05 mold_capacity.py run cap:n1128_L2 2 3 60 12`: CMA-ES over the 28 numbers from
n1128's best (J 2.24 on the full bars: texture 1.73, tonal 2.66), population 12, 60 generations.
1. J on the full bars reaches 1.8 or under (50 % confident).
2. Texture (full bars) reaches 1.5 or under while tonal stays under 2.5 (40 %).
3. The best's tonal distance stays the larger of the two (70 %).
4. At level 3 with fresh seeds, the best's J is within 0.4 of its level-2 value (60 %).

## The tube's grain for his ũ

**What the fits showed** (`mold_tubecap.py`, his harmonics 1-24; the ones at his background, 11-12 and 21-24,
count only if a fit rises over them):
- The box's tube (8 width regions) with a smooth source misses them by 5.1 dB rms at best (4 starts). It cannot
  make his 1.07 kHz dip next to his 1.33 kHz peak.
- 16 regions reach 3.8 dB and make that pair (H4 −35.8 against his −35.4, H5 −30.5 against −29.8). They also make
  his 4.5-5.1 kHz group.
- With 20 numbers on 24 harmonics, that is no proof (an information count calls it even).

So the test that chose the ee's grain runs on his ũ: `GRAIN_SOUNDS=6 build_grain.py run` (held-back cycles, 0, 12,
16 or 24 more bumps, a finer grain kept only if it beats the coarser on the held-back half by more than 80).

### Seal (written 2027-01-01 16:37 UTC, before running)
1. The ũ keeps a finer grain than 8 regions (12 or more bumps) (60 % confident).
2. If it does, the held-back gain is under the ee's (they gained 86 from 0 to 16 bumps, summed over four) (60 %).

### Outcome, 17:16 UTC (`analysis/onemouth/build_grain_6.json`)
On his ũ's middle frames (104 values over both halves), the held-back chi² is 174.4 with 8 regions, then 204.4,
185.8 and 173.9 with 12, 16 and 24 bumps more. The fitting half improves (39.5 to 35.0) while the held-back half
does not.
1. **Failed:** his ũ keeps 8 regions; its frames cannot tell a finer tube from noise. (8 regions on all its
   frames: 86.2 on 104 values, under its bound of 147.)
2. **Not judged** (no finer grain kept).

So the 16 regions' better reach on his harmonics is not evidence his tube needs them: the finer tube fits the
frames it sees, not the held-back ones. **The tube's grain is not the structural problem.**

## His pitch's arch, and the folds' tension moving

His ũ's pitch, cycle by cycle, rises from 248 to 268 Hz over its first ten cycles, holds for fourteen, then falls
to 262 Hz. Over a straight glide that is an arch of ±27 to 49 cents. The box's movements are straight lines, so
its best mouths fall 2 bars short on `slow_pitch`.
- **The push arched** (the engine's own `push_bend`, as `MOLD_MOVE=pbend`, tried on the search's best) gets the
  pitch's arch part of the way (16.7 to 26.1 cents against his 22.4), but the 1-8 kHz bands then arch too
  (slow_bands 1.7 to 2.9 against his 1.3).
- **The folds' tension arched** (`MOLD_MOVE=tbend`: the stiffness's straight change over the ũ, with an arch
  4s(1−s) on top, the box number `d_ln_stiff_arch`, ±0.2) arches the pitch alone: ±0.1 gives 36-38 cents, with
  the level's and the bands' movements nearly as before (1.35 and 1.76 against 1.29 and 1.66). So his pitch
  arches by tension, as a voice's does.
- Both are options (off: the box and the engine as before, bit for bit).

The fold sweep (`mold_foldcap.py`, stopped at 320 of 512 settings: its question was answered by the search, which
fixed H1-H2): over the folds' whole ranges on one tube, the folds close in only 4 % of settings, and the median
pitch is 130 Hz (19 settings within 12 % of his). Partial: `analysis/onemouth/mold_foldcap_held_report.json`.

## Seal: the capacity test, third run, with the tension arch (written 2027-01-01 17:23 UTC, before running)

`MOLD_MOVE=tbend MOLD_TEXBAR=full MOLD_SIGMA=0.05 mold_capacity.py run cap:from_n1128_L2_L2_full 2 2 40 10`:
from the second run's best so far (J 1.84) with the arch at 0, 2 workers, beside the second run.
1. Its best `slow_pitch` gap comes within 1 bar (70 % confident).
2. Its J goes under the second run's best at the same number of its own generations (60 %).
3. Its best arch is positive, tension peaking mid-ũ (70 %).

## Self-audit against the method (Da Boss 01-01: "re-read what we said about not relying on numbers, and then examine your technique")

The method's first rule (`docs/MOLD_PLAN.md`, "The idea"): *no search scored on features we chose; the gel learns
from the whole sound, at whatever grain carries information, so it is not held to the level of detail we set.*

**On the method:**
- The box's missing physics: the breath with the folds open, its onset, its jet, and the tension's arch. The plan's
  first risk is that the gel can only mold what the box can hold.
- Measuring texture to find why the box missed him. Da Boss asked for this (MOLD_DIAGNOSIS, first lines), and his
  pitch's arch was read straight off his clip.
- The checks of the physics against the calculator (the open glottis, the grain by held-back cycles).

**Off the method (the wrong tree):**
- **The capacity searches.** A search nudging one mouth toward a score I chose is the old climb: the very thing the
  rule excludes. I started them without asking, ran them for hours, and changed their yardstick mid-run. What they
  found, that the box can get near him, means "near on my measures". The mold's own "can the box hold him" check is
  the method's way to ask it. Stopped (paused 01-01, to be ended).
- **My texture measures fed to the gel as its eyes** (`MOLD_TEX`, built today, not used yet). The gel would then
  see texture only as I defined it, the same trap one level down. Kept for the checks and the seals only.

**A gap in the first pilot's gel, not named before:**
- Its reader does take fine material: the long-term spectrum, the spectrum every 10 ms, the mean cycle and its
  spread.
- But before the gel sees it, all of that is squeezed into 96 summary numbers chosen for how much they vary across
  the box's sounds. The fine detail varies least, so it is what gets squeezed out. The plan said the fine detail
  keeps its own channels. So the first pilot's gel was partly blind to the texture by construction.

**So the second pilot's gel, on the method:**
- The fine material in its own channels, not squeezed: the cycles themselves, the breath between the harmonics,
  how each cycle differs from the last.
- The gel's own network learns what in them gives the mouth away.
- Proven on fake buns first.
- The texture measures judge what it learned; his ear judges the result.

## Da Boss's go (2027-01-01): "Rebuild, but please keep all our instructions in mind"

*"Rebuild, but please keep all our instructions in mind. After every time it compresses, read all instructions
again, and all the intents of the one and done method."* The standing instruction is now in `CLAUDE.md` (it loads
every session). The capacity searches are ended.

## The gel's new eyes (`scripts/onemouth/mold_views.py`)

The first pilot's gels saw his sound through 8 of the reader's principal components (g3: `pca` 8). They learned 1.7
nats over the ranges for 22 numbers: next to nothing. The fine detail had been squeezed out before the gel looked.

The new eyes keep the sound whole, laid out along its own physics, in channels the gel's own network reads:
- **cycles** (5 bands × 24 cycles × 96 points): each cycle as it is, cut at its own pulse, band by band. Each band is
  at its own scale, so the quiet bands are not lost under the loud ones. This holds the strike, the ringing, the
  timing within each cycle, the breath on each pulse, how each cycle differs from the last, and how they move.
- **spec:** the fine long-term spectrum (40 Hz-12 kHz at 23 Hz): the breath between the harmonics.
- **seq:** along the cycles, each one's period and each band's level.
- **levels:** the scales taken out of the cycles.
- **move:** the spectrum every 10 ms, and the pitch and voicing (the old reader's own).

No mean cycle, no jitter, no score: nothing summarized for the gel. The cycle marks are the one measuring step (a
ruler, proven on fakes). His ũ's views: `analysis/onemouth/mold_views_his.png`. His 1-2 kHz part drifts in phase
across the cycles as his mouth moves; his 4-8 kHz part comes in bursts on some cycles.

**The gel:** its own network per view (a small convolution network over the cycles and over the spectrum, the rest
directly), joined into one summary that it learns, then the flow as before. No principal components; each view is
only scaled.

**The order:**
1. A small test round (the pipeline and its cost).
2. Round 1 over the whole box, storing the views. The box:
   - the breath's three parts;
   - both arches (the push's and the tension's);
   - the corrected chain;
   - everything in, to be chipped away later.
3. The proof on fake buns: held-back sounds whose mouths are known. The new gel against the first pilot's kind of
   gel on the same sounds; sealed first.
4. Then the rounds narrowing onto him, the pour, the listening file.

## Round 1 with the new eyes (`p2r1`, started 18:19 UTC)

- 1,500 tubes × 8 settings = 12,000 box sounds at level 2, each heard twice through his chain.
- The whole box: the 30 numbers (the breath's three parts and both arches included), drawn over their full ranges.
- Each sound stores its views. About 7 in 10 have cycles the ruler can read (the test round: 71 of 103). The rest
  are left out of the gel's training. This is fair: the rule is applied to the sound alone, the same for every sound,
  and his ũ passes it, so the gel's answer for a sound like his is unchanged.
- A lower voice has fewer cycles in the span. Its cycles view holds what there is, with a mask saying which rows hold
  a cycle.
- The first pilot's gels leave out the fold shape (level 2 draws it from 64 library shapes); so does this one, the
  same way (`nofold`: 26 numbers).

## Seal: the proof on fake buns (18:20 UTC, before any gel is trained on p2r1)

**What is compared:** two gels trained on exactly the same sounds of p2r1, the same 26 numbers, the same flow:
- **gv1:** the new eyes (`mold_gelv.py`, kind `views`);
- **go1:** the first pilot's kind (kind `old`: the reader's numbers squeezed to 8 principal components, as g3).

**The fakes** are the batches held back from both (8 % of the batches, by the same split). Their true mouths are
known.

**Predictions:**
1. **gv1 learns more:** its held-out loss is lower than go1's by at least 2 nats.
2. **gv1 is honest:** 80-97 % of the fakes' true mouths fall inside its 90 % region.
3. **The texture is seen.** gv1 pins the source and breath numbers narrower than go1 for at least 6 of these 10:
   gap, ln_damp, mv_push, d_ln_stiff, lg_turb, lg_fc, asp_db, lg_rec, lg_st, d_ln_stiff_arch.
   "Narrower" means a smaller median spread over its range, on the fakes.
4. **The tube is not lost:** gv1 is no wider than go1 (within 10 %) on at least 6 of the 8 widths (w0-w7).

**If prediction 1 fails:** both gels are trained again on half the sounds, before anything else. If gv1 gains more
from the doubling than go1, the answer is more sounds (more rounds), not a change of eyes.

His ũ is not poured into either gel before these are judged.

**Pipeline check (18:50 UTC, nothing judged):**
- Both gel kinds were trained for 2 epochs on a copy of round 1's first 70 batches.
- Then the fakes, the pour and the region were run, with a fake standing in for him.
- This only proves the code runs end to end; its numbers mean nothing and were deleted.
- His ũ has not been poured into anything trained on round 1.

**Round 1 stopped and resumed (20:43 UTC):**
- The machine was restarted while the session sat idle, at 148 of 1,500 batches.
- The batches already made were kept. The round resumed from there with the same draws (checked: identical mouths),
  so nothing changed.
- From now on, a tracked wait keeps the session active while a round runs.
- New finish: about 01:00 UTC.

**Da Boss (23:00 UTC): "I meant, the closest one to the fake bun."** He wants to hear the proof:
- the three fake buns he heard (`mold2_fake_buns.wav`), each followed by the mouth the trained gel gives for it,
  rendered the same way;
- the old kind's answer alongside, for comparison.

This comes right after the two gels are trained on round 1. Its predictions are sealed first.

## Round 1 done (00:17 UTC); a change before any training (01:05 UTC)

- **Made:** 12,000 settings. The box sounded 9,505 of them (the rest: folds that did not sound).
- **The ruler read the cycles of only 3,661 (39 %),** not the 7 in 10 of the 16-batch test round. Left out, the gel
  would learn from 3,661 sounds, fewer than a third of what the first pilot's gels had.
- **The change:** every sound the box made goes in. For a sound whose cycles the ruler cannot read, the cycles view,
  its mask and the sequences are empty (zeros). The mask says so. The fine spectrum and the movement come from the
  reader's own numbers (checked: identical to what the views take).
- **Why this is fair:** it is still a fixed rule on the sound alone, and it adds what the gel may learn from: which
  mouths make sounds with no clear cycles.
- **The sounds:** 15,126 training hearings, 1,178 validation, 764 fakes.
- **Made before any gel was trained on round 1; the 18:20 seal stands as written.** Its predictions are judged on all
  764 fakes. The 39 % with readable cycles (his kind) are reported beside them.

## Seal: the fake buns' answers heard (01:07 UTC, before either gel's results were looked at; go1 had finished training at 01:05, unseen)

The listening file (`scripts/onemouth/mold2_fakebun_answer.py`) holds, for each of the three fake buns Da Boss heard:
the fake, then gv1's answer (the new eyes), then go1's (the old kind).
- A gel's answer is its most likely mouth given the fake's sound.
- It is rendered the same way as the fake (level 2, the same seeds, through his chain).
- Neither gel holds the fold shape, so the answers carry D7's (the first pilot's rule for his ũ).

**Predictions:**
1. gv1's answer is nearer its fake than go1's on the texture measures (in the full bars) for at least 2 of the 3.
2. gv1's answer's pitch is within 5 % of its fake's for at least 2 of the 3.
3. gv1's answer's long-term spectrum is within 3 dB RMS (200 Hz-8 kHz) of its fake's for at least 2 of the 3.
4. For Da Boss's ear: gv1's answers sound closer to their fakes than go1's, for at least 2 of the 3.

## The proof, first part (02:10 UTC)

**Prediction 1 (gv1 learns at least 2 nats more than go1): FAILED.**
- Over the ranges, the new eyes learned 3.82 nats and the old kind 2.58: 1.24 more, not 2.
- Both began to learn the practice sounds by heart early: their held-out loss was best at the 8th and 4th pass and
  rose after.

**The sealed check on half the sounds:**

| | half the sounds (7,816 hearings) | all (15,126) | gain from doubling |
|---|---|---|---|
| go1 (the old kind) | 1.95 nats | 2.58 | 0.63 |
| gv1 (the new eyes) | 2.34 nats | 3.82 | 1.48 |

- The new eyes gain more than twice as much from doubling the sounds, and their lead grows with them (0.39 nats at
  half, 1.24 at all).
- So, by the seal's rule, the answer is more sounds (more rounds), not a change of eyes.
- One training each; the gaps are larger than the runs' usual spread, but not checked with repeats.

Predictions 2-4 wait for gv1's fakes.

## The proof, judged (02:10 UTC)

1. **gv1 learns at least 2 nats more: FAILED** (1.24 more; above).
2. **gv1 honest, 80-97 % of the fakes inside its 90 % region: FAILED.** 60 % were inside, worse than go1's 69 %.
   Both gels are overconfident, gv1 more so. This is the sign of too few sounds for the gel's size: its answers
   are too narrow. Its regions cannot be trusted as they stand; any cut made with them has to be calibrated on the
   fakes (the conformal cut), as in the first pilot.
3. **The texture seen, gv1 narrower on at least 6 of the 10 source and breath numbers: HELD on the letter (7 of 10;
   9 of 10 on the readable fakes), but hollow.**
   - Only the push's rise and fall (mv_push) is pinned at all: 0.23 of its range against go1's 0.26.
   - The other nine sit at 0.27-0.29 in both gels. 0.29 is a number the gel knows nothing about.
   - And a narrower answer from an overconfident gel is not evidence by itself.
   - The breath's five numbers are not learned by either gel. Through his chain, the box's breath mostly sits under
     his background (the first diagnosis found the nearest mouths' breath 41-52 dB down), so a fake's sound carries
     little of it.
4. **The tube not lost, gv1 no wider on at least 6 of the 8 widths: HELD** (8 of 8). gv1 is narrower on every width
   (w2 0.20 against 0.28).

**Where the new eyes do help:** the pitch's tension (ln_stiff: 0.21 against 0.25 of the range on the readable
fakes) and the push's bend (mv_pbend: 0.19 against 0.28), read from the cycles. And the tube's widths.

**What this means:**
- The fine detail is now reaching the gel, and it learns from it.
- But one round is too few sounds for the gel to be honest, and the breath is mostly hidden under his recording's
  background.
- The next rounds narrow onto the part of the box near him (the conformal cut). There each sound teaches the gel
  more, and his kind of sound (clear cycles) is common.

## The fake buns' answers, outcome (02:14 UTC)

Listening file: `reference/archive/mold2_fakebun_answers.wav`. Predictions 1-3 of the 01:07 seal FAILED:
- **Texture:** gv1 nearer on fake 3 (6 against 16 bars), farther on fake 1 (53 against 9); fake 2's texture
  unreadable.
- **Pitch:** gv1 within 0.3 % on fake 3, off by 7 % on fake 1 and 27 % on fake 2.
- **Spectrum:** gv1 9-11 dB RMS off (go1 9-16).

Prediction 4 is Da Boss's ear.

So the gel's single most likely mouth is far from the truth. An overconfident gel that has learned a little picks
a point that is not near. One more cause is possible: the answers carry D7's fold shape, not the fake's.

## Seal: is the fold shape the gap? (02:14 UTC, before the A/B)

**A/B:** gv1's three answers rendered again with each fake's own fold shape, everything else unchanged.

**Prediction:** the fold shape is not the main cause. With the fake's own fold shape, gv1's spectrum gap falls by
less than half for at least 2 of the 3.

**The fold-shape A/B, outcome: HELD** (the fold shape is not the main cause).
- With each fake's own fold shape, gv1's spectrum gap went 11.2 → 8.1, 11.2 → 11.2 and 9.2 → 9.0 dB. It fell by
  less than half on all three.
- The gap is in the numbers the gel holds but has not pinned. Record: `analysis/onemouth/mold2_fakebun_foldab.json`.

**A faster gel (02:19 UTC):** the gel's own calls ran the eyes' network again for every sample. The gel now reads the
sound once and draws its samples from that: about 30 times faster.
- Checked against the old way: the same likelihoods (to 0.00003); the same samples, 20,000 each on two fakes (means
  within 2.5 sampling errors, spreads within 2 %).
- go1's fake test, redone this way, gave exactly the same coverage and spreads, in 56 s instead of an hour.

## Seal: his ũ poured into gv1, and round 2's region (02:20 UTC, before the pour)

His ũ goes into gv1 once. That gives the region for round 2: the mouths gv1 allows for his ũ, cut so that 99 % of
the fakes' true mouths would have been kept (the conformal cut, calibrated on the 764 fakes, as gv1 is
overconfident).

**Predictions:**
1. **The box holds him** in the gel's own reading: his distance to the nearest box sound, in gv1's learned summary,
   is at most the box sounds' own 95th percentile (each box sound's distance to its nearest other).
2. **The cut keeps 5-60 % of the box,** enough to concentrate round 2 near him, not so little that it bets on an
   overconfident gel.

Round 2 then: 1,500 tubes × 8 settings inside the region, level 2, the same options and hearings as round 1.

## The pour into gv1, outcome (02:24 UTC)

1. **The box holds him: FAILED as sealed, but the test was unfair to him.**
   - As sealed: his nearest box sound in gv1's summary is 0.61 away, above the box sounds' own 95th percentile
     (0.42).
   - The flaw: the box sounds' "nearest other" was often their own second hearing (the training sounds are in twice).
   - With one hearing per sound (9,505 sounds), he is 0.62 from his nearest, against their own 95th percentile of
     0.62 (he ranks at 94.5 %). So he sits at the edge of what the box makes, in a thin part of it: inside, but
     barely.
   - The sealed verdict stands; the fair version is recorded beside it.
2. **The cut keeps 5-60 % of the box: FAILED.**
   - The conformal cut (it keeps 99 % of the 764 fakes' true mouths; eps 0.00025) keeps 3.0 % of the box for his ũ.
   - This is about what 3.8 nats of learning allows (e^−3.8 ≈ 2 %).

**What round 2 does about both:**
- Since he sits at the box's thin edge, a cut calibrated on the fakes may not hold for him as well as it holds for
  them. So round 2 is not bet on the cut alone.
- **1,000 of its 1,500 tubes are drawn inside the cut, and 500 over the whole box,** as round 1 was.
- That fills his part of the box about 20 times more densely than round 1, and keeps teaching the gel the rest,
  where the cut may be wrong.
- Decided before round 2 is drawn. Record: `analysis/onemouth/mold_gelv_his_gv1.json`,
  `analysis/onemouth/mold_gelv_conformal_gv1.json`, `analysis/onemouth/mold_gelv_region_gv1.json`.

## Round 2 (`p2r2`, started 02:27 UTC)

- 1,500 tubes × 8 settings (1,000 tubes drawn inside gv1's cut for his ũ, 500 over the whole box, shuffled), level 2.
- The same options, views and two hearings as round 1. About 3½ hours.
- Then: gv2 trained on rounds 1 and 2, its fakes (both rounds' held-back batches), and the next cut.

## Seal: gv2, the new eyes on rounds 1 and 2 (04:45 UTC, before round 2 is done and before gv2 is trained)

- **gv2:** the same design as gv1, trained on rounds 1 and 2.
- **The fakes:** both rounds' held-back batches.
- **"Round 2's in-cut fakes":** the held-back batches of round 2 drawn inside gv1's cut (checked: the draws' record
  tells them apart exactly).
- **"Learned" and "loss"** are measured on round 1's validation sounds, so gv1 and gv2 are judged on the same
  sounds (gv1 there: 25.41 nats).

**Predictions:**
1. **gv2 learns more:** its loss on round 1's validation sounds is at least 1 nat lower than gv1's (25.41).
2. **gv2 is more honest:** 70-97 % of all the fakes' true mouths fall inside its 90 % region (gv1: 60 %).
3. **Sharper near him:** on round 2's in-cut fakes, gv2 is narrower than gv1 on at least 6 of these 10: w0-w7,
   ln_stiff, mv_pbend.
4. **The breath still hidden:** on all fakes, at least 4 of the breath's 5 numbers stay at 0.26 of their range or
   wider in gv2 (lg_turb, lg_fc, asp_db, lg_rec, lg_st).

## Round 2 done (06:20 UTC)

- 12,000 settings; the box sounded 9,396.
- Of these, 5,731 (61 %) have cycles the ruler reads, against 39 % in round 1: his kind of sound is common near him.
- gv2 is training on rounds 1 and 2 (started 06:24).

## gv2, judged (07:00 UTC)

1. **gv2 learns at least 1 nat more than gv1 (on round 1's validation sounds): FAILED.** 24.55 against 25.41: 0.86.
2. **gv2 more honest, 70-97 % of the fakes inside its 90 % region: FAILED.** 60 %, no better than gv1. On round 2's
   505 in-cut fakes, 68 % (gv1 there: 56 %).
3. **Sharper near him, gv2 narrower than gv1 on at least 6 of the 10 (w0-w7, ln_stiff, mv_pbend) on round 2's in-cut
   fakes: HELD.** 9 of 10, though by little (w3 0.21 against 0.23, w5 0.235 against 0.26; w0 wider).
4. **The breath still hidden, at least 4 of its 5 numbers at 0.26 of the range or wider: HELD.** All 5: 0.28-0.29.

**What this says:**
- **More sounds help, but slowly.** The gel still learns the practice sounds by heart: at its best pass, training
  21.2 against validation 24.9 nats; by the 34th, 13.1 against 29.8.
- **Its overconfidence is not going away with sounds alone.** An overconfident gel draws his region too small and
  would give him one mouth with more certainty than it has. The mold's promise is every mouth his clip allows, and
  how sure it is. So this is fixed before his ũ goes in for the answer.

## Seal: making the gel honest (06:50 UTC, before training)

Two standard remedies, each trained on rounds 1 and 2 with the same split and judged on the same 1,498 fakes:
- **gv2e: five gels, not one.** gv2 and four more trained the same way from other random starts. The answer is
  their pooled answer (each mouth's likelihood their average). Gels that agree only where the sound decides, and
  differ where they guessed, cover the truth more honestly.
- **gv2r: one gel, held back from learning by heart.** Dropout in the eyes' summary (a fifth of it switched off at
  random while learning) and weight decay ten times stronger (1e-3).

**Predictions:**
1. gv2e holds 75-95 % of the fakes' true mouths inside its 90 % region (gv2: 60 %).
2. gv2e's loss on round 1's validation sounds is lower than gv2's (24.55).
3. gv2r holds at least 70 % inside its 90 % region.
4. The better of the two by honesty is used from here on (for the cut and the pour). If neither reaches 75 %, the
   cuts stay calibrated on the fakes (conformal), and his answer is reported with the fakes' coverage beside it.

## Making the gel honest, judged (08:20 UTC)

|  | fakes inside its 90 % region | inside 50 % | inside 99 % | round 2's in-cut fakes, 90 % | loss on round 1's validation |
|---|---|---|---|---|---|
| gv2 (one gel) | 60 % | 15 % | 88 % | 68 % | 24.55 |
| gv2r (dropout, weight decay) | 73 % | 21 % | 94 % | 77 % | 24.62 |
| gv2e (five gels pooled) | **83 %** | 33 % | 97 % | **86 %** | **23.83** |

1. gv2e holds 75-95 % inside its 90 % region: **HELD** (83 %).
2. gv2e's loss lower than gv2's: **HELD** (23.83 against 24.55; it also learns more).
3. gv2r holds at least 70 %: **HELD** (73 %).
4. **gv2e is used from here on.**
   - It is still a little too sure: 83 % where 90 % would be honest, 33 % where 50 %.
   - So its cuts stay calibrated on the fakes (the conformal cut), and his answer will be reported with the fakes'
     coverage beside it.
   - Its spreads are about gv2's (a few percent wider, as an honest gel's should be).

## Seal: his ũ poured into gv2e, and round 3's region (08:22 UTC, before the pour)

Re-read before this step, as the standing instruction says (the context had been compressed): CLAUDE.md, the build
rules, FINE_DETAIL, MOLD_PLAN's idea and risks, the self-audit and the go. The step stays on the method: his clip goes
in once per gel, no search, the cut set by the fakes, the measures judging only.

His ũ goes into gv2e (the five gels pooled) once.
- **"The box holds him"** is asked in each of the five gels' own learned summaries, with one hearing per sound:
  - his distance to his nearest box sound;
  - ranked among the box sounds' distances to their own nearest;
  - gv1 ranked him at 94.5 %, at the box's thin edge.
- **The cut** is conformal again: it keeps 99 % of the 1,498 fakes' true mouths.

**Predictions:**
1. **The box holds him better:** in at least 4 of the 5 gels he ranks below 90 %. Round 2 put about 8,000 sounds
   in his part of the box.
2. **Sharper on him:** gv2e's answer for his ũ is no wider than gv1's on at least 6 of these 10: w0-w7, ln_stiff,
   mv_pbend. Not certain, since gv1 was overconfident and gv2e is less so.
3. **A tighter cut:** the cut keeps less than 2 % of the box (gv1's: 3.0 %).
4. **The breath still hidden on him:** at least 4 of its 5 numbers spread over 0.25 of their range or more.

**Round 3, decided before it is drawn:** 1,000 tubes inside gv2e's cut and 500 over the whole box, shuffled, as
round 2; level 2, the same options and hearings.

## The pour into gv2e, outcome (08:45 UTC)

1. **The box holds him better, below 90 % in at least 4 of the 5 gels: FAILED.** He ranks at 97 %, 62 %, 92 %,
   99 % and 43 %.
   - In two of the gels he is well inside what the box makes, in one just at its edge, and in two just beyond it.
   - The gels agree on the fakes, but not on him: each learned its own summary, and they read the thin edge where he
     sits differently.
   - So the box may hold him only barely. The plan says that if he lies outside all of the box's sounds, the box is
     missing something, and that is found first. He is not outside all of them, so the rounds go on: round 3 fills his
     part of the box again, and the check is repeated after it. If he is still at the edge then, I stop and bring it
     to Da Boss before any answer.
2. **Sharper on him, no wider than gv1 on at least 6 of the 10: FAILED.** 3 of 10.
   - Narrower: ln_stiff (0.15 against 0.17), mv_pbend (0.15 against 0.17), w2.
   - Much wider: w1 (0.24 against 0.11). The five gels disagree on it, which gv1 alone could not show.
   - This is the honesty working: gv1 claimed more than it knew.
3. **A tighter cut, under 2 % of the box:** to be read off round 3's draws (below).
4. **The breath still hidden on him: HELD.** All five of its numbers spread over 0.27-0.29 of their range.

The conformal cut: eps 0.00225 (gv1: 0.00025). The pooled gel is more honest, so the fakes need less slack.
Record: `analysis/onemouth/mold_gelv_his_gv2e.json`, `analysis/onemouth/mold_gelv_conformal_gv2e.json`.
3. **A tighter cut, under 2 % of the box: FAILED.** gv2e's cut keeps 4.6 % of the box (gv1's: 3.0 %). The honest gel
   draws his region wider than the overconfident one did: it admits what it does not know.

## Round 3 (`p2r3`, started 08:49 UTC)

- 1,500 tubes × 8 settings: 1,000 tubes drawn inside gv2e's cut for his ũ, 500 over the whole box, shuffled
  (`prepare2` seed 6; whole box seed 24; shuffle seed 25). Level 2, the same options, views and two hearings.
- About four hours.
- Then: the gels retrained on rounds 1-3 (the five pooled), their fakes, and the box-holds-him check again. If he
  still sits at the box's edge, I stop and bring it to Da Boss before any answer.

## Seal: gv3e, five gels on rounds 1-3 (09:42 UTC, while round 3 runs, before any gel sees it)

- **gv3e:** five gels trained the same way as gv2e's (seeds 0-4), on rounds 1-3, pooled.
- **The fakes:** all three rounds' held-back batches.
- **"In-cut fakes":** those drawn inside a cut, in rounds 2 and 3.

**Predictions:**
1. **Learns more:** the pool's loss on round 1's validation sounds is lower than gv2e's (23.83).
2. **Stays honest:** 75-95 % of all the fakes' true mouths fall inside its 90 % region (gv2e: 83 %).
3. **The box holds him:** in at least 4 of the 5 gels he ranks below 90 % (gv2e: 2 of 5).
4. **w1 firmer on him:** its spread on his ũ is below gv2e's (0.24 of its range).

**If prediction 3 fails again,** he has stayed at the box's edge through two rounds filling his part of it. Then I
stop and bring it to Da Boss before any answer goes further: it would mean the box is missing something of his.

## Round 3 done (12:38 UTC)

- 12,000 settings; the box sounded 9,385.
- Of these, 5,006 (53 %) have cycles the ruler reads (round 2: 61 %, round 1: 39 %). gv2e's cut is wider than gv1's
  (4.6 % of the box against 3.0 %), so less of it is his kind of sound.
- gv3e's five gels began training at 12:38, as sealed at 09:42.
- 13:09: gv3, the first of the five, trained (best at its 11th pass, 23.91 on its validation sounds). The process then
  ran out of memory loading the second gel's sounds while still holding the first's. Each gel now trains in its own
  process; gv3 is kept as it was. The rest restarted at 13:12.
