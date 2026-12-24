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
  Checked to 0.001 dB on the levels.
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
| G | **Repeated judge-rate runs** | polishing near the line runs again the judge's own evaluation, then re-judges the point its last step already ran | reuse both | identical | about 1 min per polished mouth |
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

## Built in this order, each checked before use

1. B, F, G, E's vibration check, H: identical to the last bit, checked on saved runs.
2. A: the same numbers as one processor gives, checked on one search.
3. D and E's pitch: the same to round-off, checked on kernels and levels.
4. C: checked on the fake. The same searches must end at the same misfit, within the chance spread.
5. The slope reuse: checked on the fake, kept only with no loss.
6. Then the loudness measure, and the fakes and movement test redone on the faster code. That is its first full
   test.
