# Step 5 report: the calculator checked against the engine

WORKPLAN Step 5, 2026-12-16 01:25-02:00 UTC. A STOP point, treated as a REPORT point per Da Boss. Two things in it
are his call (the last section).

**Code:** `scripts/onemouth/step5_engine.py`; engine changes in `engine/VocalTractLabBackend` (marked [bun]).

**Numbers:** `analysis/onemouth/step5_ladder.json`, `step5_random.json`, `step5_budget.json`,
`step5_fixed_engine.json`.

**In one paragraph:**
- **The match:** the calculator and the engine agree. Given the engine's own two rules, the calculator matches its
  time-domain answer within 0.03 error bars (median worst) on 300 random tubes. All 271 tubes with walls or losses
  pass every test (resonances within 0.44 %, levels within 0.85 dB, sharpness within 9.3 %).
- **What it found:** the engine as used is not his smooth mouth's physics. On his 10 sounds it is 3.1-4.8 error
  bars off, mostly from two causes:
  - its 40 stepped sections;
  - a rule that makes the sinus walls 68-100× stiffer than stated.
- **Fixed** (each an engine option or build, the normal engine bit-identical): within 0.5-1.2 error bars on 9 of his
  10 sounds. The 10th (the 2nd n) is off only at the bottom of a deep 5.6 kHz notch.

---

## How it was checked

- **The engine:** our 176.4 kHz build (Step 2's choice).
  - Each tube is driven by a short puff of air at the closed folds (its flow drive).
  - Noise and turbulence are off, so the tube is a linear system.
  - The sound out over the puff is read at every whole hertz, 50-8000 Hz.
- **The calculator:** in "engine" form (VocalTractLab's own network: its half-sections, its loss terms, its
  radiation) or "exact" form (the physics: exact lossy lines, a smooth tube).
- **The judge:** his error bars (Step 1). Resonances and notches are found in both answers and matched one by one.

## 5.0 A gap found first: the sinuses' walls

**What was seen:** Step 4's first look left a ~1 dB tilt at 100-700 Hz in his sounds (ũ: −1.2 dB at 250 Hz,
+1.2 dB at 600 Hz; 3.7 error bars).

**The ladder** (his ũ; parts taken away in both the engine and the calculator, one at a time):

| Taken away | Gap at 100-700 Hz | Worst over the band |
|---|---|---|
| nothing | ±1.2 dB | 3.7 bars |
| the walls' sound | ±1.2 dB | 3.8 bars |
| the side spaces (sinuses, pockets) | **−0.09 to +0.15 dB** | 0.67 bars |
| the nose | ±0.04 dB | 0.86 bars |
| the [bun] losses | ±0.04 dB | 3.3 bars (at 7.3 kHz) |

- One side space at a time: the gap is the **sinuses**. Every one adds to it; the two with a folded lining (4.4× the
  wall surface) add three times as much.
- **The cause,** in the engine's code (`TdsModel::setTube`):
  - every section narrower than 1 cm² has its wall stiffness divided by its area (at most ×100);
  - a sinus's "area" is its **neck's** (0.006-0.015 cm²);
  - so each sinus's whole cavity wall was 68-100× stiffer than stated. Nothing in the anatomy asks for that.
- **The other gap** (7.3 kHz in a lossless tube): the engine's time stepping (θ = 0.505 at 176.4 kHz), which Step 2
  found.

The calculator now has both as options: the stiffening rule, and the engine's own time stepping. With both, it
matches the engine's whole ũ **within 0.06 error bars** (0.2 dB).

## 5.1 Three hundred random tubes

**The tubes**, all with his stopped model's nose and sinuses:
- length 3-18 cm; a smooth random width (0.15-3 cm² typical), sometimes a narrowing to 1/20;
- walls: the bun's, a human's, or rigid;
- the velum shut or open;
- the losses and the walls' sound on or off;
- 0-2 random side pockets in the mouth.

**The calculator in engine form against the engine:**

| | Result |
|---|---|
| worst error bar, median over tubes | 0.026 |
| rms, median | 0.008 |
| all tubes passing every test | 289 of 300 |
| tubes with walls or losses (any real mouth) passing every test | **271 of 271** |
| the passing tubes' worst resonance or notch: frequency / level / sharpness | 0.44 % / 0.85 dB / 9.3 % |
| (the WORKPLAN's bar) | (2 % / 1 dB / 10 %) |

- **The 11 that fail are all rigid with every loss off** (of 29 such tubes). Such a tube barely loses energy.
  Rerun with a 4 s recording instead of 0.8 s:
  - **5 pass.** The short recording had cut their ringing short, which made hundreds of spurious ripples.
  - **6 still fail, unchanged.**
    - In 5 (nose shut), the lowest resonance is only 3-7 Hz wide, and its peak differs by 1.1-2.1 dB. That is about
      1 Hz of damping.
    - In the 6th (a 4 cm tube, nose open), a side pocket's resonance is 42 Hz wide in the engine and 26 Hz in the
      calculator.
    - So with every loss off, the engine keeps a little damping that the calculator's lossless setting drops.
  - A real mouth's resonances are 50-300 Hz wide, and with any loss on, every tube passes. This is a difference
    between the two lossless test settings, not in his mouth.
- **The folds:** not part of this check. The engine's own folds are not the ledger's. The ledger's folds (r5)
  coupled to the calculator's tube were checked in Step 4 against the fold simulator (0.03 error bars).

## 5.2 The engine against the physics, on his 10 sounds

Each departure alone, in error bars (worst over 50-8000 Hz; his stopped model's 10 sounds, whole anatomy):

| Departure | n | ã | n | ɐ˞ | ɹ | m | ũ | n | iː | ɕ |
|---|---|---|---|---|---|---|---|---|---|---|
| 40 stepped sections (vs a smooth tube) | 2.4 | 2.3 | 4.0 | 2.6 | 3.0 | 2.9 | 2.4 | 2.9 | 2.8 | 4.3 |
| lumped network (vs exact lines) | 0.9 | 0.8 | 1.8 | 1.0 | 0.7 | 0.9 | 0.6 | 0.7 | 0.7 | 0.6 |
| tube walls' stiffening | 0.14 | 0.05 | 0.14 | 0.11 | 0.15 | 0.10 | 0.11 | 0.10 | 0.10 | 0.18 |
| sinus walls' stiffening | 4.4 | 0.9 | 4.6 | 1.5 | 3.4 | 3.7 | 3.6 | 3.6 | 2.0 | 4.8 |
| time step (176.4 kHz) | 0.8 | 0.9 | 0.7 | 1.1 | 0.8 | 0.4 | 0.7 | 0.4 | 0.9 | 0.7 |
| **all together** | **4.4** | **3.6** | **4.6** | **3.5** | **3.4** | **3.8** | **3.8** | **3.7** | **3.1** | **4.8** |

Beyond 1 error bar over 24-52 % of the band.

**The fixes** (all [bun]; the normal engine renders bit-identically, checked: four sounds, folds-driven and
flow-driven, identical SHA-256):
1. **An option: the side spaces' walls keep their own stiffness** (`vtlTdsSetSideWallsOwnStiffness`; Python
   `vtl_tube.set_side_walls_own_stiffness`). Off by default.
2. **A 160-section build** (`bash engine/build_variant.sh 176400 64 96`). Two bugs stopped any build with this many
   sections; both are fixed, and both leave the 40-section engine exactly as it was:
   - **The solver's capacity:** the engine's matrix solver had fixed room for 40 sections, so the nose's link back
     to the throat overflowed it. Its room now grows with the section count.
   - **The side spaces' codes:** a pocket or sinus is placed by a code, where 100+k means nose section k. With 100
     or more tube sections, mouth section 115 was read as nose section 15, so the cheek pocket hung in the nose.
     The codes' base is now 1000 in such builds.
   - It runs at 9× real time (the 40-section engine: 4×).

**The engine fixed** (160 sections, side walls with their own stiffness) on his 10 sounds:

| | n | ã | n | ɐ˞ | ɹ | m | ũ | n | iː | ɕ |
|---|---|---|---|---|---|---|---|---|---|---|
| against the calculator in the same form (the network check) | 0.08 | 0.07 | 0.08 | 0.08 | 0.09 | 0.08 | 0.07 | 0.08 | 0.08 | 0.08 |
| against the physics, as VocalTractLab (sinus rule on) | 4.5 | 0.9 | 4.8 | 1.5 | 3.3 | 3.8 | 3.6 | 3.7 | 2.0 | 4.8 |
| **against the physics, fixed** | **0.8** | **0.9** | **4.8** | **1.2** | **1.0** | **0.5** | **0.9** | **1.0** | **0.9** | **0.8** |

- **9 of 10 within about 1 error bar** (beyond 1 bar over at most 1.7 % of the band).
- **The 2nd n: 4.8 bars, all at the bottom of a 24 dB-deep notch at 5.6 kHz** (a nasal zero):
  - the engine's nose is 19 lumped sections, which shift that notch slightly (3.0 bars);
  - the tube's lumped network adds 1.35, the time step 0.85.
  - At a notch that deep, a few hertz shows as many dB. Whether his clip can see it at all (it may be at his
    background) is checked in Step 6. If it can, a finer nose is the fix.
- **The time step** costs up to 1.1 bars at 176.4 kHz. The 352.8 kHz build cuts that about 4× (Step 2), at twice
  the time.

## Is this the squeak?

**Not shown.** What is measured:
- the engine as used was 3-5 error bars from his smooth mouth's physics;
- most of that was the 40 steps and the sinus rule;
- the sinus rule acts mostly below 1 kHz, on the hum.

No listening test isolates either, and no cause is claimed without one. Step 3a's finding stands as the leading
candidate, by test: every deterministic fold model makes straight tones.

## What changed in the ledger (`docs/ONE_MOUTH_DETAIL.md`)

- **Engine grain:** 176.4 kHz, **160 sections, the side walls' own stiffness** (both [bun]).
- **The identifiability flags** belong to Step 7.5 (the confounds), not Step 5.

## Your calls, when you're back

1. **The engine fixes, for his renders:** the 160-section build, and the side spaces' walls keeping their stated
   stiffness. Both bring the engine to within about 1 error bar of the physics the calculator solves. Both change
   how he sounds in the engine.
2. **Still open from Step 4:** the fast pass ("any pulse real folds could make").

**Next, Step 6:** all the measurements of his clip, at the finest grain.

Do you approve rendering him with the fixed engine (160 sections, with the sinus and pocket walls at their own
stiffness) from now on?
