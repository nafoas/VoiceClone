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
