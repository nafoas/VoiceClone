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

**Wave 1** (256 starting mouths): running since 12-22 19:41 UTC. At 22:15, 20 played; survivors so far:

| Candidate | Tube | Misfit |
|---|---|---|
| 12 | 9.8 cm | 126.4 |
| 11 | 11.1 cm | 139.3 |
| 18 | 8.9 cm | 145.5 |

The first survivor's ũ is heard in `reference/archive/onemouth1.wav` (piece 5), beside the truth's (piece 3).

The session's worker restarted at 12-23 02:05 UTC and stopped the wave at 59 of 256; every finished candidate was
saved (resumable), and the wave was resumed at 02:09 UTC (the four candidates under way restarted from scratch).
