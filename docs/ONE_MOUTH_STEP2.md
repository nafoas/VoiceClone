# Step 2 report: can the engine resolve a mouth his size?

WORKPLAN Step 2, done 2026-12-15 17:32 UTC. Code: `scripts/onemouth/step2_engine_grain.py`, engine variants by
`engine/build_variant.sh`. Numbers: `analysis/onemouth/step2_engine_grain.json`. Picture:
`analysis/onemouth/step2_engine_grain.png`.

**The question:** the engine was built for human mouths. Does its own grain (how often it steps in time, how many
slices it cuts the tube into) change the sound of a mouth his size by more than his clip can detect?

## What was done

- **Seven versions of the engine,** built from our own copy and identical except for grain:
  - the engine as used: 44.1 kHz, 40 slices;
  - the time step halved, quartered, and divided by 8 (the reference);
  - the slices halved (each slice split in two: the same shape, finer grain), at two time steps.
- **The normal engine stays bit-identical.** The grain became a build-time option whose default is the old
  value; a test render through both the old and the rebuilt library is identical to the bit.
- **The tubes:**
  - plain tubes 4-20 cm, hard walls and yielding walls;
  - the stopped model's ũ, iː, ã and m, with its own anatomy, nose, side pockets, walls and losses.
- **The drive:** each tube is driven by the same short puff of air at the closed folds, and the sound coming out is
  recorded. Noise and turbulence are off, so the tube is a plain linear system and the versions can be compared
  exactly.
- **The judge:** his clip's error bars from Step 1 (about 0.3 dB below 500 Hz, 1-2 dB at 1-2 kHz, 2-3.5 dB at
  2-8 kHz).

## What was found

**1. The engine's time step is too coarse for him. It pulls every resonance down, more the higher it is.**

| Resonance at | 1 kHz | 2 kHz | 3.4 kHz | 4.2 kHz | 6 kHz | 7 kHz |
|---|---|---|---|---|---|---|
| Lowered by (his ũ, iː, ã, m and the plain tubes) | 0.2 % | 0.6-0.7 % | 1.9-2.0 % | 2.7-2.8 % | 5.5-5.8 % | 7.0-7.3 % |
| Textbook distortion of this kind of time step, at 44.1 kHz | 0.2 % | 0.7 % | 1.9 % | 2.8 % | 5.5 % | 7.2 % |

- **The match with the textbook is exact enough to name the cause.** The engine's solver steps in time the way the
  trapezoid rule does. That kind of step makes a resonance at frequency f sound at (fs/π)·atan(πf/fs).
- **For a human it hardly matters:** the resonances that matter most for a human voice lie below ~3.5 kHz.
- **His reach up to 7-8 kHz,** where the engine is 5-9 % flat.
- **Against his error bars,** the engine as used is off by more than 1 error bar at **25-43 %** of frequencies up to
  8 kHz, with a worst gap of 12-21 dB (where a resonance has moved past a dip).

| Version | Worst gap from the reference | Share of frequencies beyond 1 of his error bars |
|---|---|---|
| 44.1 kHz (as used) | 12-21 dB | 25-43 % |
| 88.2 kHz | 4-14 dB | 3-28 % |
| **176.4 kHz** | **0.9-1.9 dB** (his shapes 0.9-1.4) | **0 %** (tubes up to 9 cm and all his shapes; 1.5-4 % for 12-20 cm tubes) |

**So the engine needs a time step 4 times finer (176.4 kHz) for a mouth his size.** At that grain, nothing his
clip can detect changes any more. The cost is small: rendering takes 2.2 s per second of sound instead of 0.7 s.

**2. 40 slices are enough for his tube.** Splitting every slice in two changes his shapes by at most 0.4-1.4 dB,
never beyond 1 error bar (plain tubes up to 9 cm: under 1.1 dB). Only tubes 12-20 cm long would need more.

**3. Where a side pocket hangs matters to within a millimetre.** At first, the split-slice version differed by
3-4 dB in his shapes. The cause was not the grain. Hanging each side pocket half a slice (1.2 mm) further along
the tube removed the difference (0.4-0.9 dB).
- So the clip can pin a side pocket's place very finely.
- And the calculator must place side spaces exactly where the engine does.

**4. Not the squeak, by this test.** The coarse time step moves the resonances but does not make them sharper: their
widths come out 0.8-1.3 times the fine engine's, mostly a little broader, never markedly sharper. A resonance that rings too purely (the squeak hypothesis) is not
made by the engine's grain. The squeak is still unexplained. The fold model (Step 3a) and the walls (3b) are next
in line.

## What this means for the next steps

- **All engine work for the one mouth uses the 176.4 kHz build** (`engine/build/libVocalTractLabApi_bun_sr176400_s40.so`,
  via `VTL_LIB=...`). The engine as used stays unchanged until Step 5, where an engine fix is proposed and
  tested with an isolating A/B, as planned.
- **The calculator (Step 4) does not have this distortion,** since it is exact in frequency. So Step 5 compares it
  with the 176.4 kHz engine.
- **About the stopped model:** it was evolved through the 44.1 kHz engine. Its shapes partly made up for resonances
  that came out 2-7 % flat above 3 kHz. That doesn't matter for the new method, but it is one more reason the old
  numbers were not his mouth's.
- **An isolating A/B on the squeak is now cheap,** and is offered rather than done: the stopped model's own phrase
  rendered at 44.1 kHz and at 176.4 kHz, everything else the same. This test says the coarse grain does not sharpen
  resonances, so the prediction would be "the squeak stays". Da Boss's ear would confirm or refute that. Sealed
  predictions would come first, as always.
