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

**Wave 1** (256 starting mouths, Sobol over every size 4-20 cm, proportion, nose, side spaces and microphone tilt;
12-22 19:41 to 12-23 17:33 UTC, about 20 minutes per candidate per core). Results:
`analysis/onemouth/step8_game_fake_wave1.json`, summary `analysis/onemouth/step8_game_fake_wave1_report.txt`.
The session's worker restarted at 12-23 02:05 UTC and stopped the wave at 59 of 256; every finished candidate was
saved, and the wave was resumed at 02:09 (the four under way restarted from scratch).

**19 of 256 survive** (bound 147.3), tubes 7.5-16.1 cm, median 10.3; the truth (9.7 cm) is inside:

| Tube | Played | Survive | Best misfit |
|---|---|---|---|
| 4-6 cm | 64 | 0 | 582 |
| 6-8 cm | 47 | 3 | 123 |
| 8-9 cm | 18 | 2 | 96 |
| 9-10 cm | 16 | 4 | 107 |
| 10-11 cm | 16 | 1 | 96 |
| 11-12 cm | 14 | 3 | 102 |
| 12-14 cm | 24 | 3 | 113 |
| 14-17 cm | 31 | 3 | 127 |
| 17-20 cm | 26 | 0 | 212 |

Survivors (candidate, tube, misfit): 109 8.7 cm 96.1; 163 10.3 cm 96.4; 235 11.6 cm 102.0; 51 9.6 cm 106.5; 43 11.9 cm
112.2; 84 12.1 cm 113.3; 115 9.6 cm 119.0; 93 8.0 cm 123.3; 12 9.8 cm 126.4; 96 14.3 cm 126.6; 189 7.6 cm 129.4; 196
12.3 cm 130.4; 111 16.1 cm 136.4; 11 11.1 cm 139.3; 179 9.4 cm 140.5; 194 7.5 cm 142.9; 95 14.7 cm 143.2; 123 12.5 cm
145.5; 18 8.9 cm 145.5. Closest misses: 37 6.1 cm 147.6; 252 10.5 cm 153.1; 171 12.0 cm 154.1; 224 14.2 cm 154.4.

25 could not be scored: their folds, settled in the search at 88.2 kHz, were silent at the judge's 176.4 kHz. One of
them (60, 10.7 cm) came within twice the bound by the search (150.4); judged again from cold, it is silent there too,
so it stays unscored (eliminated).

As Step 8b found, the ũ alone keeps a spread of sizes (here x0.77 to x1.66 the truth's): it throws out the smallest
and largest mouths, and the later rounds (the same anatomy and folds for every sound) have to do the narrowing.
