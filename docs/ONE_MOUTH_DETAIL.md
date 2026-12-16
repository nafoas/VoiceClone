# The detail ledger: how much of him the calculator must hold

WORKPLAN Step 3i (ONE_MOUTH_PLAN 3b.4), 2026-12-15. For every part of him it records:
- the rung chosen, with its evidence;
- what was a stand-in;
- what lies outside every measured range.

**In plain words:** almost every part of him matters to his sound, more than his clip's error bars allow a shortcut:
- his folds need real 3D tissue and the air's turbulent push (that is where "alive" comes from);
- below the folds, a branching airway tree;
- in his nose, both passages, the folded lining and the sinuses;
- around his mouth, his head;
- in his mouth, its side pockets.

Only the walls and the head can be simpler than full detail:
- three wall values (throat, mouth, nose) are enough for what his clip can hear;
- a sphere is enough for his head.

What each part's sizes are is left for his clip to decide.

**This is a STOP point in the workplan.** Per Da Boss's instruction to keep working, it is treated as a REPORT point:
it is reported when he asks, and the work goes on to Step 4.

**The calculator (Step 4) is built to this ledger.** If a round of the elimination game later fails everywhere, this
is the first place to look for the missing detail.

**The yardstick:**
- his clip's error bars, from Step 1;
- a rung is enough if the next one up changes nothing his clip could detect (within 1 bar everywhere his clip has a
  reading);
- a rung is needed if the one below cannot make its sound at any of its own settings.

**The evidence:**
- `docs/ONE_MOUTH_STEP2.md` (the engine's grain);
- `docs/ONE_MOUTH_STEP3A.md` (the folds);
- `docs/ONE_MOUTH_STEP3_PARTS.md` (everything else).

## The ledger

| Part | Rung chosen | Its unknowns, for the clip to decide | Stand-in? |
|---|---|---|---|
| **Engine grain** | 176.4 kHz; **160 slices (0.6 mm) for a smooth mouth** (Step 4; the engine's 160-section build, Step 5); **the side spaces' walls at their own stiffness** (Step 5); side pockets placed to the millimetre | none | no |
| **Folds** | r5: 3D body-and-cover tissue; airflow from the M5 measurements; the jet's turbulent push | fold shape (cover depth, thickness, slope), stiffness, size, push | yes: linear tissue, idealized section, 1D air per strip |
| **Walls** | Separate yielding walls (mass, loss, stiffness) for the throat, the mouth and the nose | 9 wall values | yes: layered tissue from scans not available |
| **Windpipe and lungs** | A branching airway tree (equivalent tube, per-slice loss) ending in lung tissue | its size, losses **and walls** (Step 4) | yes: Weibel's symmetric human tree, scaled |
| **Nose and sinuses** | The full measured rabbit nose: two passages, the labyrinth's lining, olfactory dead ends, two-chamber maxillary and dorsal conchal sinuses | their sizes and openings | yes: no 3D nasal scan; **a risk** |
| **Hiss** | The engine's noise rule rescaled to his size (corners × 1/size, thresholds × size²) | source corner and strength | yes: measured source spectra not available |
| **Head** | A rigid sphere his head's size (radiation filter), heard at an unknown angle | the microphone's angle; head size (±30 % is enough) | yes: rabbit-shaped 3D head tested (≤1.25 bars); Da Boss's 3D model replaces it when ready |
| **The tube in 3D** | 1D slices **with side branches** (pockets: beside the larynx, under the tongue, between the teeth) | the side branches' sizes and places | yes: no scan of his mouth; 1D+branches against 3D not yet tested |
| **Habits** (shapes over time) | decided in Step 7 by cross-validation | how many shapes per sound | n/a |

## The evidence, part by part

### Engine grain (Step 2)
- At 44.1 kHz the engine pulls resonances flat by 0.7-7 % (the trapezoid warp), so 25-43 % of frequencies end up
  beyond 1 bar.
- At 176.4 kHz the error is 0.9-1.9 dB, with 0 % beyond. Cutting each of the 40 steps in two changes nothing
  beyond 1 bar.
- Half a slice's shift in a side pocket moves the sound 3-4 dB.
- **Step 4 (the calculator, a smooth mouth):** the 40 steps themselves are up to 4.6 bars off a smooth tube (2nd n,
  ɕ 4.0, ɹ 2.8, ũ 2.1; beyond 1 bar over up to 46 % of the band). Halving a smooth tube changes nothing beyond
  1 bar from 160 slices on (80 vs 160: 1.5 bars in the 2nd n; 160 vs 320: at most 0.66). **160 slices.** The engine
  needs a 160-slice build to play a smooth mouth (Step 5).
- **Step 5 (the engine against the physics, `docs/ONE_MOUTH_STEP5.md`):**
  - The engine as used was 3.1-4.8 bars off his smooth mouth's physics. The two big causes:
    - the 40 steps (2.3-4.3 bars);
    - a VocalTractLab rule that stiffens every wall narrower than 1 cm² by 1/area. A sinus's "area" is its neck's,
      so its whole cavity wall was 68-100× stiffer than stated (0.9-4.8 bars, mostly at 100-700 Hz).
  - The same rule on the tube's own narrow walls is negligible (≤ 0.18 bars).
  - Fixed: a 160-section build, and an option giving the side spaces' walls their own stiffness (both [bun]; the
    normal engine bit-identical). With both, 9 of 10 sounds are within 0.5-1.2 bars of the physics.
  - **The nose's 19 lumped sections** shift the 2nd n's deep 5.6 kHz notch (24 dB) by enough for 3 bars. A finer
    nose is the fix, if his clip can see that notch (Step 6).
  - **The time step** at 176.4 kHz costs up to 1.1 bars. 352.8 kHz cuts that about 4×.
- **Step 4:** the airway tree's walls move its first resonance by up to +170 Hz (human size: 360 Hz rigid, 530 Hz
  with the engine's windpipe wall). They join the windpipe's unknowns.

### Folds (Step 3a)
- Every lumped rung differs from the 3D tissue by 1.5-42 bars, even when fitted to it.
- Deterministic folds make straight tones at every setting. His jitter and shimmer need a fast cause, the jet's
  turbulent push.
- The cover's depth decided the free rabbit test.

### Walls (3b)
- Rigid walls are 5-19 bars off. Human values differ from each other by 2-7 bars.
- Fitted against 4 draws of separate values per region:
  - one value everywhere misses the hum by 2-7 bars;
  - one for the tube and one for the nose: up to 4.8 bars;
  - **throat, mouth and nose: within 0.43 bars in 3 of 4 draws.** The one miss lies below his lowest harmonic,
    where his clip has no reading.
- A fourth value (the soft palate) only moves that miss into the hum's anti-resonance, where his m is at the
  background.
- **Stand-in for the layered top rung:** measured human walls (Ishizaka et al. 1975) behave as one mass, one
  stiffness and one loss, which is what each region holds.

### Windpipe and lungs (3c)
- With his folds open 83-100 % of each cycle, each step (none, tube, tree, soft tree) moves his harmonics 6-22
  bars. It also moves his folds' own pulse: H1-H2 by 5-9 dB, and the pitch by up to 12 %.
- A plain tube, with its length, width, lung reflection and loss all free, stays 1.3-6.1 bars rms from the tree.
- **Flag for Step 7.5 (the confounds):** the windpipe's values and the folds' may trade against each other in the clip.

### Nose and sinuses (3d)
- Each step (septum, labyrinth, sinuses) moves n, m and ũ 4-8 bars; ã under 1.8 bars.
- Each simpler nose, with its size, length and lining free, stays 1.9-6 bars from the full one.
- **Risk:** the 3D rung could not be tested, and every step so far mattered.

### Hiss (3e)
- The engine's fixed human corners (5, 1.5 and 0.5 kHz) are 3-14 bars off the size-scaled rule in the clip's own
  ɕ, t and p bands, at every size he could be.
- **Flag for Step 7:** whether a low-pass source can match all 7 hiss bands.

### Head (3f)
- The infinite wall (the stopped model's) is 2-3 bars off above 2 kHz, so a head is needed.
- Sphere size 1.5-3 cm stays within 0.94-1.7 bars of 2.25 cm.
- The microphone's angle moves things 1.3-2.1 bars (60-90°), so it is an unknown.
- Near field: within 0.43 bars at 10 cm.
- The 3D solver matches the textbook sphere within 0.017 dB. A rabbit-shaped head (snout, ears) is within 1.25 bars
  of the sphere at the same angle, and within 0.57 bars with the angle free.

### The tube in 3D (3g)
- Our 3D solver reproduces the Dresden dataset's published answers on three scanned tracts: 0.45-0.6 dB rms,
  resonances within 0-30 Hz.
- The plain 1D tube (each tract's own area function) matches 3D on the first 2-3 resonances (0-3 %).
- It misses the side branches' resonances from about 2.6 kHz at human size, which is 3.3-5 kHz at his. At his
  sizes, 22-57 % of frequencies are beyond 1 bar.
- Cross modes start above his band at his size; side branches do not.
- **Gap:** 1D+branches against 3D, not yet tested.

## What the calculator (Step 4) needs that the engine does not have yet

**Step 4 status:** the calculator (`prince_voice/onemouth/calc.py`) has all five below, plus 160 slices; the full
pass (`hybrid.py`) couples r5 to it. The engine has none of items 1-5 yet (item 6 done in Step 5). Each, when added, is a [bun] engine option;
the default build renders bit-identically.
1. The airway tree under the folds: an equivalent tube with a loss per slice. VocalTractLab's windpipe is one tube.
2. The hiss rule scaled to his size: noise corners × 1/size, area thresholds × size².
3. The head: the sphere's radiation filter in place of the infinite wall, with the microphone's angle as a setting.
4. The folds: r5 (3D tissue) coupled to the tube. In the fold simulator it is already coupled to plain tubes.
5. More side-pocket slots: the cheek, the sinuses' chambers and the dorsal conchal sinuses already fill most of them,
   and the tube's side branches (beside the larynx, under the tongue, between the teeth) need their own.
6. 160 slices (Step 4). **Done in Step 5:** a 160-section [bun] build, and the side spaces' walls at their own
   stiffness (an option).
- Already in the engine: walls per region (throat, mouth, nose), the full measured nose, side pockets, and the
  176.4 kHz grain.

## Between his mouth and the clip (Step 6, `docs/ONE_MOUTH_STEP6.md`)

Not parts of his mouth. Each is an unknown of the recording that the game carries, and each must be in Step 7's fakes:
- **A lossy codec:** a 15.5 kHz wall and quiet content zeroed before a sharp attack. It moves 4-18 % of his readings
  by more than their error bar (ffmpeg AAC bracketing it).
- **The room:** at least ~15 dB below his direct sound; its exact strength is not measurable from this clip. At
  15-20 dB below it would ripple each harmonic by 0.6-1.1 dB rms, which no smooth filter divides out.
- **The microphone:** a low cut near 50-80 Hz (≤ 0.5 dB on his first harmonic); its smooth tone in between is not
  measurable from one clip (Step 7.5).
- **The background:** −6 to +8 dB about the pause's level across the quiet stretches.

## Outside every measured range (flagged)
- One corner of the folds' Strouhal range (highest pitch, thickest fold, least flow): 0.117, above the quasi-steady
  0.1.
- His size: the clip decides it (rules suspended, Da Boss 12-15). Every scaled stand-in (airway tree, nose, hiss
  corners) scales with the size found.

## Identifiability flags, for Step 7.5 (the confounds)
- The room's ripple against the mouth's fine detail (side branches' narrow notches) and his frame-to-frame scatter
  (Step 6).
- The microphone's angle against the folds' high-frequency fall: both tilt the top of the spectrum.
- The windpipe's values against the folds' settings.
- The wall values against the nose's losses: both damp the hum.

## What Step 7 found for the game (`docs/ONE_MOUTH_STEP7.md`)
- **The joins carry the consonants.** A frame whose 3-cycle window straddles a join hears two shapes. On an
  engine-made fake, those frames misfit 33× their error bars, while every other frame reads back honestly. Without
  them his vowels stay pinned, but his n's, ɹ and m are not. **The game must make each join (the mouth moving from one
  shape to the next), or leave those frames out and accept that the consonants are then unpinned.**
- **The tube's length is its own unknown**, apart from the overall size (which also scales the nose, sinuses and
  head). Without it, a tube 10 % longer is read as a mouth 4 % bigger. With it, his clip still pins both (length
  0.6 %, size 0.33 % at his template's size).
- **The microphone's smooth tone and the pulse's shape are the real confounds.** A 3 dB colouring at 3 kHz, or a
  sharper closure than Fant's line, is invisible and moves the size 0.5-0.6 % and the microphone tilt 7-16 bars.
  The size stays within 0.7 % in every case tested.
- **A room 15-20 dB below shows as misfit rather than moving the mouth.** It raises the true mouth's misfit by
  25-80 %, which the margin must allow for (Da Boss's call on widening the error bars).
- **Wall softness vs size and nose vs side spaces are not confounds** on fakes: each change comes back alone.
- **The width grain is chosen by held-back cycles, and it works on fakes:** a plain mouth gets the coarsest grain
  (finer only fits noise), a mouth with detail on 16 regions gets 12. Too fine a grain lets the noise move the size
  about 1 %; with fine detail, half the cycles admit look-alike mouths (size 1-2 % off) that the held-back half
  exposes. Wall regions, side spaces and shapes per sound are still to be tested the same way.
- **No look-alike of another size or length, but the search needs the game.** 200 blind starting mouths (size
  4-20 cm, length and everything else random) found no mouth of another size or length that fits as well; the
  best really different one is +737 worse. But a downhill fit found the true mouth from 1 start in 200, and only
  starts within ~10 % of its size got near: **the game must keep candidates spread over every size and length,
  and narrow them in rounds.**
