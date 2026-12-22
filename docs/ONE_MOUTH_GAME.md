# The game, built (WORKPLAN Step 8)

Da Boss said "Build the game" on 12-22, the recommended way (written into docs/ONE_MOUTH_WORKPLAN.md, Step 8):
- new candidates moved downhill in their anatomy;
- the summed 3-sigma rule;
- error bars widened by the room's and codec's share;
- his real folds, warm starts at 88.2 kHz;
- an emulator only with its own uncertainty added;
- the grain margin of about 80.

This file records how each piece was built and checked. The rounds' records go in docs/ONE_MOUTH_LEDGER.md.

## 1. The yardstick, widened (`scripts/onemouth/step8_yardstick.py`, `analysis/onemouth/step8_yardstick.json`)

**What:** each of his error bars becomes sqrt(bar² + share²). The share is what a recording chain adds to each
harmonic's error beyond what the pipeline measures: history matching's "model discrepancy".

**Measured on** Step 7.6's engine-made fake (the true mouth known), through the worst of Step 6's brackets for his
clip: a room 15 dB below and AAC at 64 kbit/s. It is measured against the same fake without the chain, so only the
chain is counted, not the engine's own form. Frames within 20 ms of a join are left out.

**Per sound and band.** One share per band was not enough: it left the ã through the chain at 547 against its bound
of 337, because the room's effect depends on each sound's pitch and glide. Set by the ã instead, it was far too loose
for every other sound (0.4 per value). So each round's sounds have their own share in each band.

**The shares (dB):**

| Round's sounds | 0-0.5 kHz | 0.5-1 kHz | 1-2 kHz | 2-4 kHz | 4-8 kHz |
|---|---|---|---|---|---|
| ũ | 0.73 | 0.47 | 0.64 | 0.56 | 2.31 |
| the four iː's | 0.79 | 0.97 | 0.94 | 0.83 | 1.88 |
| ã | 1.12 | 1.79 | 1.48 | 4.73 | 3.11 |
| ɐ˞ and ɹ | 1.35 | 1.35 | 1.26 | 1.14 | 1.85 |
| m and the n's | 0.93 | 1.23 | 0.62 | 0.57 | 4.31 |

**The check:** the true mouth's summed misfit against the 3-sigma bound, with the widened bars, through every chain
variant of Step 7.6:

| Chain | Misfit per value before / after widening | Every round within its bound? |
|---|---|---|
| none | 0.63 / 0.16 | yes |
| room 20 dB below | 1.85 / 0.33 | yes |
| room 15 dB below | 3.64 / 0.65 | yes |
| AAC 96 kbit/s | 1.75 / 0.51 | yes |
| AAC 64 kbit/s | 1.91 / 0.55 | yes |
| room 15 + AAC 64 (the one measured on) | 3.83 / 1.00 | yes (closest: the ã, 268 of 337; the iː's, 1202 of 1344) |

**What it costs on his clip** (median bar, his / widened):
- below 500 Hz: 0.27 / 0.95 dB (×3);
- 0.5-1 kHz: 0.97 / 1.43 dB (×1.5);
- 1-2 kHz: 1.81 / 2.24 dB (×1.1);
- 2-4 kHz: 2.77 / 2.97 dB (×1.05);
- 4-8 kHz: 2.75 / 3.52 dB (×1.2).

His lowest harmonics were his most precise numbers; the unknown room takes most of that away. If his clip has no
room at all, the widened bars are generous (0.16 per value on the chain-free fake), and the game rules out less
than it could. That is the safe side.

**Limits:**
- It is measured on one fake, through one simulated room. His real room is unknown, only bounded (at least ~15 dB
  below, Step 6).
- The shares are calibrated so the true mouth sits at 1 per value through the worst bracket. The bound's 3-sigma
  allowance is the only room left for a chain worse than that bracket.

## 2. A candidate's own ũ with his real folds (`scripts/onemouth/step8_folds.py`; checks in `scripts/onemouth/step8_checks/`)

**What it is.** A candidate (an anatomy) makes its own ũ:
- its shape: 8 width regions and the velum;
- its folds: the ledger's r5 folds at any size (the modes scale exactly; a rebuilt mesh at ×1.25 agrees to 0.27 error
  bars), any push, rest gap and damping; at every frame the stiffness that gives his pitch;
- the folds move against its own tube (the full pass), warm-started, at 88.2 kHz while searching and 176.4 kHz for
  the judgement, against his bars widened by section 1.

His ũ, away from the joins: 7 frames, 104 values; the 3-sigma bound is 147. (The frames at the joins wait for the
joins' round, as Step 7 found the joins must be made, not cut.)

**The proof on a fake.** The fake: the template's anatomy, a ũ 1.3 dB rms off the template's, folds ×1.2 larger,
pushed ×1.3, rest gap 0.010 cm, damping 0.08; made at 176.4 kHz with his noise. Its own true mouth scores **76**.
The search never knows the answer.

| Search | True anatomy | Size ×1.08 | ×0.90 | ×1.25 |
|---|---|---|---|---|
| 1. folds spread (9 settings), shape by alternation, joint downhill | **190** | 149 | 163 | 346 |
| 2. the same, harmonics below 4 kHz first, then all | **252** | 242 | 198 | 360 |

**Both would throw out the true mouth** (bound 147). The searches end at fold settings far from the truth (for
example size ×1.77, push ×0.88 against ×1.2, ×1.3).

**Why (the checks):**
1. **His sound pins the folds' settings very tightly, through the harmonics above 2 kHz.** At the true shape, a
   1 % change in any setting raises the misfit from 78 to 83-104; 2 %: 97-162; 4 %: 151-231. Beyond that it stays
   high and bumpy. All of it is in 2-8 kHz: there a 2-8 % change moves the folds' flow by 4.5-12 dB; below 2 kHz,
   by under 0.2 dB.
2. **What moves:** a deep dip (10-15 dB) in the folds' flow spectrum slides about one harmonic for every 2 % change,
   and the upper harmonics tilt. Both the 88.2 and 176.4 kHz passes agree on it, so it is the folds' physics, not
   step noise. Fold size, push and damping act mostly through one combination: how abruptly the folds close (the
   spectral slope runs from −16 to −7 dB per octave over ±12 %).
3. **Below 4 kHz the misfit is a smooth bowl** with its lowest point at the truth (52 over 71 values; bound 107). The
   search works there: from the true folds and the template's shape it reaches 59; from the ledger's folds it
   reaches 66 after 9 downhill steps, still falling. But the low harmonics barely depend on the folds, so many
   fold settings fit them, and the one the search lands on can be far from the 4-8 kHz hole.
4. **The ledger's fold model is under-resolved along the folds** (the flow grid; same settings, 3 frames, 46
   values, his bars widened):

| Fold model | Misfit against the ledger's | Against the next finer | Seconds per run |
|---|---|---|---|
| ledger (16 points along the folds) | — | 175 | 1.23 |
| 32 points | 175 | 7.7 | 2.07 |
| 64 points | 163 | **1.3** (settled) | 3.05 |
| 128 points | 143 | — | 4.83 |
| 16 strips across (not 8) | 15 | | |
| 32 strips | 12 | | |
| mesh 0.02 cm (not 0.03) | its harmonics above 2 kHz moved 1-6 dB | | |

   - **With its own settings re-fitted, each finer model makes the ledger model's sound** to 11-14 over 46 values
     (0.24-0.31 per value). So the coarse grid relabels the fold settings; it does not make sounds the settled model
     cannot. Verdicts on the mouth stand.
   - But the settings it reports are not his: the 64-point model needs ×1.08 size, ×1.15 push, 0.014 cm, 0.066
     where the ledger's model needs ×1.2, ×1.3, 0.010, 0.08.
5. **Cost:** 4-10 minutes per candidate per core for the searches above.

6. **The folds in these runs are perfectly steady; his are not.** Every full pass so far has left out the
   ledger's turbulent push on the folds (Step 3a: his irregularity is the jet's turbulence). Turned on (frame 3,
   read as his clip was, in 3-cycle frames averaged over ~240 of them; `step8_checks/diag13.py`, `diag14.py`):

| Turbulent push (share of the jet's dynamic pressure) | Jitter | Shimmer | Frames' own spread, 4-8 kHz | Misfit from a 2 % / 4 % change of fold size, 4-8 kHz |
|---|---|---|---|---|
| off (all runs so far) | 0.003 % | 0.001 dB | 0.05 dB | 8.8-9.5 / 23-28 |
| 0.3 | 0.08 % | 0.013 dB | 1.6 dB | 8.1-9.1 / 23-27 |
| 1.0 (Step 3a's r5 setting) | 0.25 % | 0.033 dB | 4.6 dB | **3.5-4.3 / 12-14** |
| his (Step 1, Step 3a) | 0.2-0.8 % | 0.2-0.7 dB | his bars there: ~2.7 dB | |

   - With the push on at the jet's full pressure, the fold settings' effect on the averaged upper harmonics
     halves. Comparing his frames with each candidate's own spread added to his bars (Step 7, "What Step 7 asks of
     the game", item 9) would widen the hole further.
   - But the push alone does not make him: it reaches his jitter, not his shimmer, and its spread at 4-8 kHz is
     larger than his. Matching all of his steadiness at once is Step 3a's open item.

**Where this leaves the game:** the night log's "Your calls" (12-22, 05:30).


## 3. The 64-point folds and his folds' unsteadiness (Da Boss 12-22, "Approve both")

**The folds' grid along the folds is now 64 points** (`out/onemouth/r5_cover08_K64.npz`, built by
`scripts/onemouth/step8_irregular.py build`; the search uses it by default).

**The narrow hole was the coarse grid's.** The same check as section 2 (fold size moved ±2-8 %, the averaged upper
harmonics' misfit against size 0 in his widened bars, each frame's gain refitted; `step8_checks/diag15.py`,
`analysis/onemouth/step8_diag15_k16.json`, `step8_diag15_k64.json`):

| Folds | Push | ±2 % | ±4 % | ±8 % | (4-8 kHz misfit) |
|---|---|---|---|---|---|
| 16 points (ledger) | off | 8.5-8.6 | 21-28 | 19-27 | |
| 16 points | 0.3, to 2 kHz | 1.7 | 4.7-4.8 | 3.0-6.6 | |
| **64 points** | off | **0.2-0.4** | **0.7-1.6** | **1.5-3.6** | |
| 64 points | 0.3, to 2 kHz | 0.2 | 0.6-1.0 | 1.3-3.9 | |
| 64 points | 1.0, to 2 kHz | 0.0-0.1 | 0.1-0.4 | 0.1-1.7 | |

- With 16 points, the flow's separation point jumps from one grid point to the next as the folds move; the
  harmonics above 2 kHz jump with it. With 64 points the folds' sound changes smoothly with their settings.
- With 16 points, the turbulent push also makes the folds far more irregular (4-8 kHz spread 4.9 dB against 0.6 dB
  with 64 points at the same push).

**His own unsteadiness** (`scripts/onemouth/step8_his_unsteadiness.py`, `analysis/onemouth/step8_his_unsteadiness.json`):
per sound, his jitter and shimmer (detrended: second differences of his cycle lengths and of each cycle's
peak-to-peak level) and his frames' unsteadiness by band (Step 1's method: second differences over non-overlapping
3-cycle frames). His ũ: jitter 0.23 %, shimmer 0.15 dB, frames 0.56 / 1.73 / 3.24 / 3.58 dB at 0-1 / 1-2 / 2-4 /
4-8 kHz.

- Part of that is the recording, not him: Step 7's engine fake (steady LF pulses with his own jitter and 0.25 dB
  shimmer, his background) reads 0.11 / 0.19 / 1.02 / 1.13 dB plain and 0.52 / 0.48 / 1.95 / 1.90 dB through the
  room and codec. The rest of his 1-8 kHz unsteadiness is his voice's.

**The model read exactly as his clip was** (`step8_irregular.py`: the folds' run, the tube's sound, his ũ's level, his
background, Step 1's own pipeline; `analysis/onemouth/step8_irregular_calib1.json`). The ũ, jitter / shimmer /
frames by band:

| Mouth | Push (share of the jet's pressure, its range) | Jitter % | Shimmer dB | Frames 0-1 / 1-2 / 2-4 / 4-8 kHz (dB) |
|---|---|---|---|---|
| his ũ | | 0.23 | 0.15 | 0.56 / 1.73 / 3.24 / 3.58 |
| the fake's | 0.3, to 2 kHz | 0.39 | 0.18 | 0.04 / 0.23 / 0.50 / 1.15 |
| the fake's | 1.0, to 20 kHz | 0.41 | 0.20 | 0.06 / 0.26 / 0.55 / 1.33 |
| the fake's | 1.0, to 2 kHz | 1.32 | 0.54 | 0.13 / 0.69 / 2.16 / 3.83 |
| the template's, ledger folds | 0.3, to 2 kHz | 0.32 | 0.20 | 0.06 / 0.34 / 2.33 / 2.01 |
| the template's, ledger folds | 0.3, to 0.5 kHz | 0.50 | 0.36 | 0.08 / 0.44 / 2.97 / 3.24 |

- The push reaches his jitter, his shimmer and his 2-8 kHz unsteadiness together for some mouths and folds, not all:
  how irregular the folds sound depends on the mouth and the folds. So **the push is a fold setting each candidate
  has, found with the rest**, judged by his jitter, shimmer and unsteadiness.
- His 1-2 kHz unsteadiness (1.7 dB) is reached by none of these. The ũ's harmonics there are weak (30 dB above the
  background, against 51 dB below 1 kHz), so it depends on where the candidate's own mouth puts its weak harmonics.
- **The breath noise** (the engine's aspiration source, `TdsModel::calcNoiseSources`: a pressure source 1.5 cm above
  the folds, strength by Stevens' rule, scaled to his size as the ledger's hiss rule; his "slightly breathy up high",
  `docs/PRINCE_PHYSICS.md`) is added. On the fake's ũ at the push 1.0, to 20 kHz: at the engine's −40 dB it changes
  nothing; at −20 dB (11 dB below the voice) it brings 2-4 / 4-8 kHz to 2.2 / 3.6 dB, and jitter and shimmer to
  0.64 % and 0.52 dB.

**His unsteadiness barely moves the averaged harmonics** (`step8_checks/diag16.py`, `analysis/onemouth/step8_diag16.json`;
frame 3, 15 values, the same mouth and folds with and without it, each frame's gain refitted):
- at a push near his jitter and shimmer (0.3, to 0.5 or 2 kHz) the averaged levels move 0.1-0.6 in his widened bars
  (0.1-0.2 bars per value), on both mouths;
- a strong push (1.0, to 2 kHz, jitter 1.3 %) lowers the fake's 4-8 kHz by 3.6 dB (5.7); breath noise at −25 dB raises
  the template's 2-8 kHz by about 2 dB (3.7-4.5).
- So a steady search stands in well for the averaged levels while the unsteadiness is near his; each survivor's own
  unsteadiness is then fitted and its levels rechecked.

## 4. The inner search with the 64-point folds

**The first try failed again** (the low-to-high search of section 2 on 64-point folds; its log in
`analysis/onemouth/step8_folds_checks.json`, "step8_folds_test3"): the true anatomy judged 485, the truth itself 76.
The checks (`step8_checks/diag17-19.py`):
- **Not the step rate:** the truth scores 75.6 at 88.2 kHz, 75.7 at 132.3 kHz and 75.8 at 176.4 kHz.
- **The search kept the ledger's starting folds and bent the tube instead** (widths up to +0.74). There its folds
  only sing when started warm (a cold start there is silent): onset and offset differ, as in real folds.
- **The weak step: holding the folds' flow while the shape moves.** With the true folds held and the template's shape:
  - the alternation (flow, then shape with the flow held) wanders: 141, 186, 103, 116, 116, 93, 88, 106, 86;
  - downhill with **every slope from the full pass** (the folds' answer to the tube's change included): 141 → 70.9.
  - From the ledger's folds and the template's shape, the same downhill on folds and shape together: 470 → 70.8 in
    11 steps, on folds other than the true ones (size −3 % against +18 %, push +4 % against +26 %).

**The search now** (`step8_folds.search`): from the ledger's folds and the template's shape (space-filling fold
settings if the folds are silent there), downhill on the 4 fold settings and the 9 shape numbers together, every
slope from the full pass, on every value at 88.2 kHz; the best judged at 176.4 kHz.

**Fake test 4** (`analysis/onemouth/step8_folds_test_k64.json`; the fake made by 64-point folds; bound 147 over 104
values):

| Candidate | Searched | Judged | Fold settings found (size, push, gap, damping) | Minutes on one core |
|---|---|---|---|---|
| the truth itself | | 75.8 | (+18 %, +26 %, 0.010, 0.080) | |
| true anatomy | 70.8 | **71.2** | (−3 %, +4 %, 0.022, 0.056) | 19 |
| ×1.08 | 80.4 | 80.5 | (−3 %, 0 %, 0.024, 0.056) | 21 |
| ×0.90 | 97.3 | 97.3 | (−4 %, +6 %, 0.011, 0.052) | 15 |
| ×1.25 | 117.0 | 116.5 | (+63 %, +77 %, 0.020, 0.044) | 18 |

- **The search keeps the true anatomy**, and finds the same low misfit from the ledger's start each time.
- **The ũ alone, with the folds free, keeps every one of these sizes.** Its 104 values cannot separate the folds from
  the tube: other folds with a bent tube make the same ũ (the source-filter trade). The game's power has to come from
  the later rounds, where the same folds and the same anatomy must make every sound.
- Cost: about 19 minutes per candidate per core for the ũ (104-131 full passes of 7 frames).
