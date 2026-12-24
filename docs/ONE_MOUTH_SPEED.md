# The speed audit (Step 8, 12-24)

Da Boss (12-24): *"We just do one mouth at a time ... I want to optimize this process as much as physically possible,
without losing detail. I want absolutely any and every thing we could possibly do to save time on this to be done. Do
a full code audit and bring back any bottlenecks, redundancies, or anything that could be costing time. I don't want
reduced detail, though, don't let time compromise quality."*

**Measured** on round 1's best still fit (mouth 18, from its saved vibration), on one processor with nothing else
running: `scripts/onemouth/step8_speed_audit.py`, `analysis/onemouth/step8_speed_audit.json`. Round 1's own records
(58 still candidates) give the whole picture.

**The rule for every speed-up:** the same answers as before.
- **"Identical"** means to the last bit, checked.
- **"Same to round-off"** means it differs only in the last digits of the arithmetic, far below anything measured.
  *Corrected after measuring (12-24 21:40):* I had written "checked to 0.001 dB". The folds themselves are more
  sensitive than that: nudging the tube's kernels by 10⁻¹⁵ (their last bit) moves the judge-rate levels by up to
  0.026 dB, rms 0.005 dB, and the misfit by up to 0.16 of 402 (`analysis/onemouth/step8_roundoff_floor.json`). That
  is the floor of the arithmetic itself; "same to round-off" means within it.
- **"Same within its tolerance"** means the computation still meets the same requirement, at a different point
  inside it. Checked on the fake: the search must end at the same misfit, within the chance spread.

## Where the time goes now

- **A still candidate in round 1:** 21 minutes (median of 58).
  - That is 116 evaluations of its sound, 1,624 runs of the folds, and almost all of it inside the folds.
- **One evaluation of its sound:** 7 frames.
  - Each frame is one or more 0.2-second runs of the folds against the tube: 0.45 s each at 88.2 kHz, 0.97 s at
    176.4 kHz.
  - After each run, the pitch and harmonics are measured.
  - Each new mouth shape needs its tube's reflection kernels built: 0.30-0.46 s.
- **Inside one run of the folds** (measured on the faster loop, B below):
  - the folds' 40 modes summed over 8 × 64 points, three times per sample: about 70 %;
  - the airflow through the folds: 20 %;
  - the pressure along the folds: 9 %;
  - the tube's echoes: 1 %. The kernels are already cut where their energy falls below 10⁻¹².

## What can be saved without losing detail

| | What | Measured | The fix | Same answers? | Saving |
|---|---|---|---|---|---|
| A | **All four processors on the one mouth** | a moving sound's set of slopes is 17 × 7 = 119 independent frame runs; one evaluation is 7 | the frames and slope columns run side by side; each new tube shape built once and handed out | identical (the same computations) | **about 3.5-3.8×** per mouth |
| B | **The folds' inner loop** | 0.453 s per run | the modal sums laid out for the processor's vector units, unrolled by four, the additions in the same order (`fold_loop_fast.py`) | **identical to the last bit** (checked) | **1.78×** per run (0.255 s), measured |
| C | **Pitch corrections** | a frame takes 2.1 runs on average in round 1 (1.4 in a set of slopes; **3.4** when judged at 176.4 kHz from the search's vibration), to land within 0.02 % of his pitch | predict each frame's stiffness for each step from how the last slopes moved its pitch, and learn each frame's stiffness ratio between the two rates | same within its tolerance (still within 0.02 % of his pitch) | **about 1.5× fewer runs** in the search, **about 2.5×** at the judge's rate |
| D | **Building the tube's kernels** | 29 % of a moving sound's evaluation (each frame has its own shape); half of each build is products of the tube's pieces done by numpy's log-depth scan | the products compiled, straight through each frequency | same to round-off | **about 2×** per build |
| E | **Measuring after each run** | 0.043 s, 17 % of a fast run | compute only what is used (whether it vibrates, and the pitch) with the same code, and the precise pitch compiled | identical for the vibration check; the pitch the same to round-off | **about 1.15×** |
| F | **Kernels rebuilt for an unchanged shape** | in a still sound, 4 of the 13 slope columns (the folds' settings) rebuild the same tube | keep the last tube | identical | about 2 % |
| G | **Repeated judge-rate runs** | polishing near the line runs again the judge's own evaluation, then re-judges the point its last step already ran | reuse the first (the judge's own flow is the polish's starting flow); *corrected:* the second is not the same computation (a fresh judge runs its frames again from the step's settled folds), so it stays | identical | about 30 s per polished mouth |
| H | **Machine restarts** | two so far: the paused wave (58 of 256), and the replay (1 h 40 min lost, nothing saved yet) | save each mouth's progress after every downhill step, resume from it, and check every hour that work is running | identical | hours per restart, now minutes |
| I | **My own checks** | they shared the processors with the replay and slowed it | run them between mouths, not alongside | — | — |

**All together (my estimate; it is measured once built):** about **8× faster per mouth**.
- a still fit: 21 min → about 2.5-3 min;
- a moving candidate (both searches and the judging): about 90 min → about 11 min;
- judging at 176.4 kHz gains most, from C.

A and B are certain. C, D and E are estimates.

## Considered and not recommended

Each of these would lose detail, or change the method he approved:
- shorter settling runs, or a shorter measuring window;
- a looser pitch tolerance;
- fewer fold modes or points;
- single-precision arithmetic;
- a lower judging rate;
- the emulator deciding alone (already ruled: only with its own uncertainty, every survivor rechecked);
- dropping one of each candidate's two searches.

**Tried and dropped:** Newton steps for the airflow through the folds. It was no faster (0.263 s against 0.260 s).

**Possible, but it changes how the search walks (not the detail):** reusing the slopes between steps (Broyden
updates) instead of recomputing all of them after every accepted step. It could save another 1.5-2×. It risks a
search that takes worse steps, so it would come only with a test on the fake and Da Boss's OK.

## Decided by Da Boss, 12-24

*"I will give you the ok on that right now as long as it amounts to no reduced quality."*
- A-I are built, each checked as above.
- The slope reuse (Broyden updates) is built too, and kept only if the fake shows no loss: the same searches must
  end at the same misfit or better, within the chance spread. If it loses anything, it is dropped and he is told.

## Built and measured (12-24, commit eda88e0)

`scripts/onemouth/step8_speed_check.py` runs five computations on round 1's best still fit (mouth 18, from its saved
folds): its flow at 88.2 and 176.4 kHz, two downhill steps of the still sound, the same mouth moving (its flow, one
downhill step).

| | Built | Checked |
|---|---|---|
| A | `step8_folds.FramePool`: the frames and slope columns of one mouth side by side; each new tube built once | **the same to the last bit as one processor**, all five cases |
| B | `fold_loop_fast.py` through `step8_engine.run` | **identical to the old code** |
| C | `step8_folds.PitchGuide` (switch `STEP8_PITCH_GUIDE`): each frame's exponent from its own corrections; each slope's pitch shift from the last set of slopes, and an accepted step's from them; the shift between the two rates, learned at the judge | **off until the fake check** |
| D | `calc._run_product_fast` (switch `STEP8_FAST_KERNELS`) | kernels to 1.6 × 10⁻¹⁶; levels within the round-off floor (0.016 dB at 176.4 kHz, against the floor's 0.026) |
| E | `step8_engine.osc_f0`, `step8_engine.precise_f0` (switch `STEP8_FAST_F0`) | the vibration check identical; the precise pitch **the same on all 28 runs tried** (its golden section depends only on which side is lower) |
| F | kernels kept per exact shape | identical. *Found on the way:* a moving frame's kernels had been kept under its shape rounded to 12 digits, so the answer depended on when the kept kernels were cleared (0.013 dB on one slope). Now the exact shape. |
| G | the polish starts from the judge's own flow | identical |
| H | `full_lm(checkpoint=..., lam0=...)`: a save after every accepted step; the climb's driver uses it | to be used by the driver |
| I | my checks run between mouths | — |
| slope reuse | `full_lm` with `STEP8_BROYDEN`: after an accepted step the slopes are updated by Broyden's rule instead of measured again, at most 3 times in a row; a failed try on updated slopes measures them again first; a search ends only on measured slopes | **off until the fake check** |

**Measured times, the old code on one processor → all the exact speed-ups on four:**

| | old | new | |
|---|---|---|---|
| a flow at 88.2 kHz (7 frames) | 6.8 s | 3.8-5.0 s | too short to share out well |
| a flow at 176.4 kHz | 30.8 s | 8.3 s | 3.7× |
| two downhill steps, still (2 sets of 13 slopes and the tries) | 208 s | 37 s | 5.6× |
| a moving flow at 88.2 kHz | 14.3 s | 2.8 s | 5.1× |
| one downhill step, moving (17 slopes and a try) | 175 s | 26 s | 6.8× |

(The old code's runs shared the machine with one other run, so its times are a little long; on its own it was about
15 % faster.)

**A last-bit difference grows along a search**, as any tiny difference does: after two downhill steps of the still
sound the misfit was 355.0 with the old code and 355.2 with the new, the unknowns up to 0.02 apart. So the test of
the exact speed-ups as a whole is whole searches: `scripts/onemouth/step8_speed_fake.py` plays six of round 1's fake
mouths again (109, 51, 189, 179, 18, 243) and compares their ends with round 1's records. Then the same with the pitch
guide, then with the slope reuse as well.

## The fake check (12-24, `scripts/onemouth/step8_speed_fake.py`, `analysis/onemouth/step8_speed_fake.json`)

Six of round 1's fake mouths were searched again, one mouth at a time on all four processors, and compared with
round 1's own records: its best (109), a good one (51), the polished one (189), two near the line (179, 18; the
bound is 147.3) and one far above it (243).

**Found on the way, and fixed (commit 44b451d):** a rescaled copy of the base folds could carry the base size's fast
layout, so the folds were simulated at the wrong size. It showed as mouth 109 stuck at its start (961). The first
check had used one fold size only.

The judge's misfit at 176.4 kHz for each variant:

| mouth | exact (old arithmetic) | nudge (old arithmetic, kernels nudged in the last bit) | base (compiled products and pitch) | + pitch guide | + pitch guide + slope reuse |
|---|---|---|---|---|---|
| 109 | **96.08** = round 1 | 95.60 | 96.63 | 95.73 | 93.71 |
| 51 | **106.46** = round 1 | 106.87 | 106.78 | 106.92 | 106.50 |
| 189 | **129.45** = round 1 | 163.41 | 179.10 | 176.97 | 136.04 |
| 179 | **140.55** = round 1 | 151.22 | 146.97 | 148.81 | 141.52 |
| 18 | **145.49** = round 1 | 143.66 | 139.25 | 143.84 | **160.62** |
| 243 | **626.83** = round 1 | 696.98 | 779.47 | 696.66 | 530.79 |
| time for the six | 21 min | 23 min | 21 min | **18 min** | 17 min |

Round 1 took 118 minutes for the same six (one processor each).

What it says:
1. **The exact speed-ups (A, B, E, F, G) change nothing:** with the old arithmetic, all six come back to round 1 to
   the last bit, 5.5× faster.
2. **The search's end depends partly on chance.** A last-bit change alone moves it: the three no-change columns
   (exact, nudge, base) differ by about 0.5 on the two best mouths, about 5 near the line (179: 140.5, 151.2, 147.0),
   and by 25-75 on the hard ones (189, 243). **Near the line, chance alone can flip a verdict:** mouth 179 survives in
   round 1 and falls over the line with the nudge. This is not from the speed-ups (round 1 itself was one such draw).
   It is a property of the search, and is brought to Da Boss.
3. **The compiled tube products and pitch (D, E):** within that chance spread; about 1 % faster on a still sound,
   more on a moving one (where tube builds are 29 % of the time). Kept.
4. **The pitch guide (C): no loss.** On every mouth it lands inside the no-change draws' range (its distance from their
   mean is within one of their spreads on all six). It needs 1.2-1.5 runs of the folds per frame instead of 1.4-2.2,
   and the six took 18 minutes instead of 21. **Kept: on by default since 12-24.**
5. **The slope reuse: a loss, so dropped (Da Boss's rule: "if it loses anything, it is dropped and he is told").** It
   changes how the search walks, not only by chance. It ended better than every no-change draw on four mouths (109 by
   2, 189, 179, 243), but on mouth 18 it ended at 160.6, worse than every no-change draw (139-146) and over the line.
   Off by default (`STEP8_BROYDEN=1` turns it on).

**The total, measured (against the estimate of 12-16× per mouth):** a still mouth's whole search, polish and judgement
on all four processors takes about **6.5× less time** than round 1's on one (six mouths in 18 minutes against 118).
The slope reuse's 1.5-2× is not in it (dropped), and the parts that were exact give 5.5×. Since round 1 played four
mouths side by side, the machine as a whole gets through about **1.6×** more mouths per hour; the gain Da Boss's "one
mouth at a time" asks for is the 6.5× on the mouth being played. A moving downhill step: 175 s → 26 s (6.7×).

## Built in this order, each checked before use

1. B, F, G, E's vibration check, H: identical to the last bit, checked on saved runs.
2. A: the same numbers as one processor gives, checked on one search.
3. D and E's pitch: the same to round-off, checked on kernels and levels.
4. C: checked on the fake. The same searches must end at the same misfit, within the chance spread.
5. The slope reuse: checked on the fake, kept only with no loss.
6. Then the loudness measure, and the fakes and movement test redone on the faster code. That is its first full
   test.
