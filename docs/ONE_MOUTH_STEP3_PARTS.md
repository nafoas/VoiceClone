# Step 3b-3h report: his walls, windpipe, nose, hiss, head and 3D tube: how much detail each needs

WORKPLAN Steps 3b-3h, 2026-12-15 from 21:30 UTC. The folds (3a) have their own report: `docs/ONE_MOUTH_STEP3A.md`.

**The recipe is the same for every part (WORKPLAN Step 3):**
- climb the ladder of rungs, each on a small stand-alone model;
- the top rung is full detail where it can be had, and a named stand-in where it cannot;
- **the yardstick:**
  - a rung is enough if it stays within 1 of his error bars of the rung above it, everywhere up to 8 kHz;
  - and the rung below must be unable to make the property at any of its settings before the rung above is needed.
- **His error bars** are Step 1's, per frequency band: 0.3 dB at 250 Hz rising to about 3.2 dB at 3-5 kHz
  (`analysis/onemouth/step2_engine_grain.json`).
- **The engine** is the 176.4 kHz build Step 2 chose.

---

## 3b. His walls

**What walls do:** soft walls give a little under the sound's pressure. That takes energy out of every resonance
(broadening it) and lifts the lowest ones. The stopped model used Sondhi & Schroeter's yielding wall, with a fitted
factor per region.

**How it was tested** (`scripts/onemouth/step3b_walls.py`, `step3b_fit.py`):
- the stopped model's four steady sounds (ũ, iː, ã and the hum m), shapes unchanged;
- each one's response to a short puff of air, in the 176.4 kHz engine, under each wall rung:
  - rigid;
  - one yielding wall everywhere: the engine's human values (vtl_human), and Sondhi & Schroeter's human values
    (ss_human);
  - separate values per region: 16 random draws, each region's mass, damping and stiffness set to between ⅓ and 3
    times the stopped model's (larynx, throat, soft palate, mouth, gums, lips, nose).
- **The deciding test** (can the rung below make it?): for 4 of the region draws, an optimizer searched for one set of
  wall values that reproduces all four sounds at once (one anatomy for every sound):
  - one value everywhere;
  - one for the tube and one for the nose;
  - the plan's rung: one each for the throat, the mouth and the nose.

**Result 1: walls matter far beyond his error bars.** Each rung against the stopped model's walls:

| Sound | rigid: share beyond 1 bar / worst (bars) | vtl_human | ss_human | region draws (median) |
|---|---|---|---|---|
| ũ | 26 % / 18.6 | 5 % / 7.5 | 5 % / 5.4 | 7 % / 5.2 |
| iː | 17 % / 5.1 | 6 % / 5.6 | 5 % / 5.6 | 6 % / 5.1 |
| ã | 14 % / 4.7 | 5 % / 2.2 | 5 % / 3.0 | 5 % / 2.8 |
| m | 30 % / 7.7 | 8 % / 5.6 | 12 % / 4.5 | 11 % / 5.2 |

- Rigid walls sharpen every resonance 2-4 times (ũ's first: 78 Hz wide instead of 339 Hz) and add 10-17 dB peaks.
  **Rigid is not enough.**
- Even the reasonable soft walls differ from each other by 2-7 bars at the resonances. **The wall values are
  unknowns the clip must decide** (in Step 7's game), not something to take from humans.

Picture: `analysis/onemouth/step3b_walls.png`.

**Result 2: how many separate wall values?** Best fit to each region draw, worst gap in bars (all four sounds fitted
at once):

| Region draw | one value: ũ / iː / ã / m | tube + nose: ũ / iː / ã / m | throat, mouth, nose: ũ / iː / ã / m |
|---|---|---|---|
| 0 | 0.75 / 0.68 / 0.36 / **1.98** | 0.17 / 0.33 / 0.30 / 0.53 | 0.20 / 0.26 / 0.11 / 0.43 |
| 1 | **1.12** / 0.79 / 0.66 / **6.94** | 0.56 / 0.68 / 0.81 / **4.81** | 0.92 / 0.87 / 0.40 / **2.68** |
| 2 | 0.72 / 0.36 / 0.18 / 0.57 | 0.37 / 0.17 / 0.21 / 0.62 | 0.34 / 0.15 / 0.17 / 0.19 |
| 3 | **1.01** / **1.03** / 0.70 / **2.47** | 0.26 / 0.21 / 0.35 / **1.26** | 0.14 / 0.31 / 0.06 / 0.25 |

- **One value everywhere is enough for the open vowels** (worst 0.2-1.1 bars), **but not for the hum m** (2-7 bars
  in 3 of 4 draws).
- **The nose needs its own value:** with one for the tube and one for the nose, the hum comes within 1.3 bars in
  3 of 4 draws.
- **The plan's rung (throat, mouth and nose each with its own value) fits 3 of the 4 draws within 0.43 bars for
  every sound.**
- **The one miss** is draw 1, where the soft palate's wall is 2.5 times heavier than the throat's. Its hum misses by
  2.7 bars, at 1 % of frequencies (near the closed mouth's anti-resonance).
  - A fourth value, the soft palate on its own (it is the door to the nose), was then tested on that draw:
it moves the miss to 1.9 kHz (2.6 bars at 0.3 % of frequencies), and does not remove it.
- **Where the misses are decides it:**
  - the three-value rung's one miss (draw 1, the hum) lies at **100-186 Hz**, below his lowest harmonic (his pitch
    never goes under 215 Hz), so his clip has no reading there;
  - the four-value rung's miss lies in the hum's anti-resonance near 1.9 kHz, 44 dB below its peak, where Step 1
    found his m at the background (an upper limit only);
  - the one-value and two-value misses spread up to 2 kHz, where his clip does see.
  - **So the plan's rung, throat, mouth and nose each with its own wall, is enough for everything his clip can
    detect. The soft palate does not need its own.**

**The tests the plan named:**
- *How sharp each resonance is:* the wall rungs change the resonance widths by 2-4 times, far beyond what Step 1 can
  tell apart. So the clip will fix the wall values well (to be proved in Step 5).
- *The hum through a closed mouth (m):* the hardest sound for the walls. It is the one that needs the nose's own value.
- *Against full detail:*
  - the full-detail rungs (layered lining, muscle and bone, with thicknesses from scans) cannot be built: there are no
    rabbit wall-tissue measurements or scans of his walls;
  - **the stand-in evidence:** measured human walls (Ishizaka, French & Flanagan 1975, direct measurements on the
    cheek and neck) are described by one mass, one stiffness and one loss at speech frequencies. That is exactly
    what each region of the engine's wall is. So a layered wall should look like one of the engine's walls, with its
    own values.
  - Named as a stand-in in the ledger.

**The engine's own damping kept apart** (as the plan asked): with rigid walls, the 176.4 kHz engine's resonances
are 78-165 Hz wide. That is only the radiation and the air's friction. Step 2 showed the time step itself adds none.

---

## 3c. His windpipe and lungs

**Why it matters for him:** his folds are open for 83-100 % of each cycle, so whatever lies below them is heard
through them. It adds its own resonances and holes, and it changes the folds' pulse itself.

**How it was tested** (`scripts/onemouth/step3c_windpipe.py`):
- **The folds:** the fold simulator of Step 3a, with the mouth as a plain tube (9 cm × 0.5 cm²). Four fold models,
  each at his settings: r1, r2, r4, and the 3D tissue r5. The turbulent push was off, so the harmonics are clean.
- **The rungs below the folds:**
  - none: the lungs' pressure right under the folds;
  - the stopped model's windpipe: 6 cm × 0.33 cm², the lung end reflecting half;
  - a branching airway tree: Weibel's symmetric tree, generations 0-16, as its exact equivalent tube (all branches
    alike), scaled to his windpipe. Each generation loses what its air boundary layer loses, and the deepest
    airways end in absorbing lung tissue;
  - the same tree with three times the loss (soft airway walls; Ishizaka et al. 1976 found these dominate).
- **Full detail** (a measured rabbit airway impedance) is not available. The tree is the stand-in, named as one.
- **The judge:** every radiated harmonic's level up to 8 kHz (relative to the first), in his error bars.
- **The deciding test:** a plain tube with its length, width, lung-end reflection and loss all free, fitted to
  reproduce the tree's sound with the same folds (three starts, 360 tries each).

**Result 1: every step of the ladder changes his sound far beyond his error bars.** Worst / rms gap, in bars:

| Folds | none vs tube | tube vs tree | tree vs soft tree |
|---|---|---|---|
| r1 | 14.4 / 4.2 | 7.8 / 3.9 | 8.5 / 3.7 |
| r2 | 9.3 / 4.9 | 7.4 / 2.9 | 17.6 / 7.8 |
| r4 | 6.1 / 2.5 | 9.3 / 4.4 | 9.4 / 3.7 |
| r5 (3D) | 7.2 / 2.7 | 7.2 / 3.4 | 8.5 / 3.1 |

- **It reaches into the folds' own pulse.** With the same folds:
  - H1-H2 (the hum's softness) moves by 5-9 dB between rungs: r1 goes 22.7 → 14.1 → 9.6 dB (none, tube, tree); r5
    goes 8.3 → 15.0 dB (tube, tree);
  - the open quotient moves (0.80 to 1.0), and the pitch by up to 8-12 %.
- So part of what the stopped model blamed on the folds may belong to the windpipe.

**Result 2: a plain tube cannot stand in for the tree.** The best plain tube, all four of its values free:

| Folds | to the tree: worst / rms (bars) | to the soft tree |
|---|---|---|
| r1 | 3.6 / 1.3 | 3.4 / 1.5 |
| r2 | 4.4 / 2.2 | 14.7 / 6.1 |
| r4 | 8.2 / 3.7 | 8.0 / 2.4 |

- A tube has one evenly spaced set of resonances; a tree's are spaced unevenly, and the tree takes energy away
  gradually down its generations.
- **Rung chosen: the branching tree.** Its size and losses (and so how much it damps) are unknowns the clip decides.
  They move his sound 8-17 bars, so the clip should see them.
- **Named limits:**
  - a rabbit's airways branch unevenly (one main stem with side branches), not symmetrically as Weibel's human tree
    does; a measured rabbit airway impedance would replace this stand-in;
  - the plain tube was fitted with the folds held at their settings. Whether the folds' settings and the windpipe's
    trade against each other in the clip is an identifiability question for Step 5, flagged.
- **For the engine** (Step 4): VocalTractLab's windpipe is one tube. The tree needs a [bun] option: an equivalent
  tube with a per-slice loss, as in the fold simulator. The default build will stay bit-identical.

---

## 3d. His nose and sinuses

**How it was tested** (`scripts/onemouth/step3d_nose.py`):
- the stopped model's nasal sounds (n, ã, m, ũ), at 176.4 kHz, with their mouth shapes, walls and nostril scrunch
  unchanged;
- the nose built at each rung **from the same measured rabbit nose** the stopped model used: Corley's CT-measured
  rabbit nasal airway scaled to his weight, Bakici 2020's sinuses, and Xi 2019's olfactory dead end:
  - n1: one round passage holding both sides' air;
  - n2: two passages (the septum), as measured;
  - n3: n2 plus the labyrinth: the lining's true folded surface, and the olfactory dead ends;
  - n4: n3 plus the sinuses (maxillary, each as two chambers; dorsal conchal). This is the stopped model's whole
    nose; the test reproduces its sounds within 0.24 dB.
- Every rung keeps his cheek pocket off the mouth, which is not part of the nose.
  - (A first run removed it by mistake: it shares the engine's pocket slots with the nose's side chambers. Caught
    because ã's mouth resonances moved, and rerun.)
- **Full detail** (the scanned rabbit nasal cavity with every turbinate, solved in 3D) is not available here. n4,
  built from the measured volumes, surfaces and openings, is the stand-in, named as one.

**Result 1: each step changes the nasal sounds beyond his error bars.** Worst gap from one rung to the next, in bars
(share of frequencies beyond 1 bar):

| Sound | n1 → n2 (septum) | n2 → n3 (labyrinth) | n3 → n4 (sinuses) |
|---|---|---|---|
| n | 4.3 (7 %) | 7.0 (19 %) | 5.8 (23 %) |
| m | 1.9 (10 %) | 7.7 (13 %) | 5.8 (63 %) |
| ũ | 3.6 (7 %) | 7.2 (18 %) | 5.9 (23 %) |
| ã | 1.4 (3 %) | 1.7 (6 %) | 1.2 (2 %) |

- The nasal consonants and ũ feel every part of the nose; ã (a small opening into the nose) hardly does.
- The labyrinth (the folded lining's loss) and the sinuses each move them 6-8 bars.

Picture: `analysis/onemouth/step3d_nose.png`.

**Result 2: no simpler nose can stand in, at any of its own settings.** Each lower rung's passage size, length and
lining loss were fitted to reproduce the full nose's four sounds at once (worst bars / share beyond 1):

| Rung fitted to n4 | n | m | ũ | ã |
|---|---|---|---|---|
| n1 one passage (area ×1.8, length ×0.86, lining ×18) | 2.6 / 24 % | 2.7 / 37 % | 6.1 / 24 % | 1.7 / 7 % |
| n2 two passages (×1.8, ×0.90, ×14) | 3.8 / 20 % | 2.9 / 41 % | 3.6 / 18 % | 1.7 / 7 % |
| n3 labyrinth (×1.7, ×0.90, ×3.8) | 4.8 / 22 % | 4.7 / 37 % | 1.9 / 18 % | 1.3 / 5 % |

- A side chamber adds its own resonance and hole, at its own frequency. No passage size or lining loss can put them
  there.
- **Rung chosen: the full measured nose (n4):**
  - two passages;
  - the labyrinth's lining;
  - the olfactory dead ends;
  - the maxillary (two-chamber) and dorsal conchal sinuses.

  Their sizes are unknowns the clip decides (Step 7); the measured rabbit values are the starting point.
- **Named limit, and a risk:** full detail (a scanned rabbit nose solved in 3D) could not be tested. Every rung step
  here moved the nasal sounds 6-8 bars, so the 3D rung may well matter too. If a rabbit nasal scan can be had, the
  3D solver checked in 3f/3g can solve it.

---

## 3e. The hiss

**What makes his hiss:** air rushing through a narrow gap hits an obstacle (the teeth for ɕ and t; the lips for p) and
turns turbulent. The engine's rule, read from its source code (TdsModel::calcNoiseSources):
- the source is noise at the obstacle, as strong as airspeed³ × √area (Stevens);
- its spectrum is set by a low-pass with a **fixed corner:** 5 kHz for ɕ-type hiss at the teeth, 1.5 kHz for t
  bursts and 0.5 kHz for p bursts;
- its gain is cut below 0.15 cm² and above 0.5 cm² of opening. These are fixed, human-sized areas.

**The rescaled rung (the scaling laws):**
- turbulence noise's spectrum scales as airspeed over width (the Strouhal number);
- at the same push the airspeed is the same, while every width is his size times a human's;
- so every corner moves up by 1/size, and the area thresholds move by size².

**The test** (`scripts/onemouth/step3e_hiss.py`): the two rungs share the tube and the place, so they differ only by
their source. Measured in the clip's own hiss bands (Step 1: 7 bands, 0-16 kHz, each read to ±0.8-1.8 dB), each band
relative to the loudest (the clip's overall level is unknown).

| Sound | His size 0.5 | 0.65 | 0.8 (the stopped model's) |
|---|---|---|---|
| ɕ (corner 5 kHz → 5/size) | 9.5 bars, 5 of 7 bands beyond 1 | 6.2, 5 bands | 3.2, 3 bands |
| t (1.5 kHz) | 8.1, 4 bands | 5.3, 4 bands | 2.8, 3 bands |
| p (0.5 kHz) | 13.6, 6 bands | 8.4, 6 bands | 4.3, 6 bands |

- **The human hiss rule is not enough, at any size he could be.** Even at the stopped model's size (0.8), it is 3-4
  error bars off in most bands.
- The fixed area thresholds also cost his hiss 4-12 dB of level against the rescaled rule (for size 0.8 to 0.5).
- **Rung chosen:** the rule rescaled to his size:
  - corners × 1/size, thresholds × size²;
  - the corner and strength stay unknowns the clip's ɕ, t and p decide (Step 7).
  - This needs a [bun] engine option (Step 4); the default build will stay bit-identical.
- **Full detail** (measured noise sources: Shadle's obstacle measurements, Pont et al. 2019's 3D sibilants) is not
  available here as numbers that can be used. One search found only qualitative accounts.
  - The low-pass family with a free corner is the stand-in, named as one.
  - **Flag:** whether a low-pass shape can match the clip's 7 hiss bands at all is tested in Step 7. If it cannot,
    the source shape needs the measured-effects rung.

---

## 3f. His head

**What the head does:** sound leaves his mouth and spreads around his head. The stopped model treated the mouth as
a hole in an infinite wall, which sends all the sound forward. A real head is small:
- at low pitches the sound wraps round it into the whole space;
- at high ones the head acts like a wall.

So the head tilts the sound up by several dB, above a frequency set by its size.

**How it was tested** (`scripts/onemouth/step3f_head.py`, `step3f_bem.py`):
- **r0:** a piston in an infinite wall (the stopped model).
- **r1:** the mouth on a rigid sphere his head's size (radius 2.25 cm; also 1.5 and 3 cm), from the textbook series
  (Morse & Ingard). Heard at 0-90° off straight ahead: where the microphone was is not known.
- **r2, full detail:** a 3D head solved in 3D (boundary elements, bempp-cl).
  - No scan of Prince's head exists; Da Boss's own 3D model will be used when it exists.
  - Until then, a rabbit-shaped stand-in tests whether shape beyond a sphere matters: a long, round head, a snout
    and two upright ears.
  - The 3D solver was first checked against the sphere's textbook answer.
- Compared after matching the overall level (100-2000 Hz), since the clip's absolute level is unknown.

**Result 1: the infinite wall is not enough.** The sphere against the infinite wall:

| Head radius | Angle | Max (dB) | Share beyond 1 bar | Worst (bars) |
|---|---|---|---|---|
| 2.25 cm | 0° | 4.7 | 64 % | 2.1 |
| 2.25 cm | 30° | 4.5 | 50 % | 2.0 |
| 2.25 cm | 60° | 3.8 | 30 % | 1.7 |
| 2.25 cm | 90° | 1.9 | 0 % | 0.8 |
| 1.5 cm | 0° | 4.5 | 47 % | 2.0 |
| 3.0 cm | 0° | 4.4 | 64 % | 3.0 |

- The head lifts everything above about 2 kHz by 2-5 dB. That is up to 3 error bars, over half the band.
- **The head's size:** 1.5 against 2.25 cm stays within 0.94 bars; 3 cm against 2.25 cm is 1.7 bars at worst. So his
  head's size only needs to be known to about ±30 %.
- **The microphone's angle:**
  - 0° and 30° are the same (0.43 bars);
  - 60° is 1.3 bars from straight ahead, and 90° is 2.1 bars.
  - So the angle is an unknown the clip decides, like the room.
  - **Flag for Step 5:** it tilts the top of the spectrum, which the folds' own fall can also do. Whether the clip
    can tell them apart is an identifiability question for Step 5.
- **A close microphone does not change this:** at 10 cm, within 0.43 bars of the far-away answer (0.15 at 30 cm).
  So far-field radiation is enough.
- **This is his head's physics, not post-processing.** The head is part of him; the formula comes from physics, not
  from the clip. The microphone's angle is a recording condition, like the room.

![head](../analysis/onemouth/step3f_head.png)

**Result 2: a rabbit-shaped head is close to the sphere** (`step3f_bem.py`, 3D boundary elements):
- **The solver was checked first:** a mouth patch on a 2.25 cm sphere, solved in 3D, against the textbook series.
  Within 0.017 dB at every angle, 150 Hz-8 kHz.
- **The stand-in head:**
  - a long, round head 5.4 × 4.2 × 4.2 cm;
  - a snout below the front, with the mouth under its tip;
  - two upright ears, 6 cm tall.
- **Against the sphere,** each heard at the same angle:

| Angle | Worst (bars) | Share beyond 1 bar |
|---|---|---|
| 0° | 1.25 | 12 % |
| 30° | 1.19 | 8 % |
| 60° | 0.94 | 0 % |
| 90° | 0.22 | 0 % |

- With the microphone's angle free (it is an unknown anyway), the sphere matches the rabbit head at every angle within
  0.57 bars.
- **Rung chosen: the sphere his head's size, with the microphone's angle an unknown.**
  - The shape beyond a sphere (snout, ears) is worth at most about 1 bar, and the free angle absorbs it.
  - When Da Boss's 3D model of Prince exists, the checked 3D solver can run on it directly (about 50 minutes).
  - Named as a stand-in: the rabbit head here is an idealized shape, not a scan.

Numbers: `analysis/onemouth/step3f_head.json`, `step3f_bem_check.json`, `step3f_bem_rabbit.json`.

---

## 3g. His tube in 3D, and the engine against 3D

**Part 1: our 3D acoustics solver reproduces the Dresden dataset's published answers** (`step3g_dvtd.py`).
- **The setup:** the dataset's own meshes of three scanned human tracts (a, i, u), with the same equations and
  boundary values:
  - walls 500 ρc;
  - the lips' spherical-wave impedance;
  - unit velocity in at the glottis.
- **Our solver:** scikit-fem, solved by the tract's own modes (160 modes, up to 20-24 kHz) with the wall and lip
  impedances coupled.
- Their code was read as a description and never run.

| Tract | Difference from their curve, 50 Hz-8 kHz | Resonances |
|---|---|---|
| a | 0.47 dB rms (max 1.6) | all 13 within 0-30 Hz |
| i | 0.45 dB rms (max 1.3) | all 12 within 0-10 Hz |
| u | 0.60 dB rms (max 3.8) | all 16 within 0-10 Hz (one extra small peak at 4.8 kHz) |

So the 3D solver is right. That covers 3D answers here, in the head (3f), and for any future scan (his nose, his
head).

Picture: `analysis/onemouth/step3g_dvtd.png`.

**Part 2: 1D slices against 3D.**
- **The 1D model:** each tract's own area function, taken from the 3D shape by the potential-flow method. It is
  exact at low frequency: the same volume and the same resistance to flow, slice by slice.
- **The same boundary values,** then the comparison scaled to his size. A shape s times smaller has the same answer
  at 1/s times the frequency.

| Tract | 3D resonances (Hz, human size) | 1D resonances |
|---|---|---|
| a | 520, 1120, 2310, **2710**, 3260, **3530, 3870**, 4320 | 520, 1120, 2340, 3290, 3740, 4890 |
| i | 190, 1790, 2620, **3160**, 3740, **3930, 4180** | 190, 1800, 2690, 2960, 3740, 4740 |
| u | 200, 660, 1920, 2700, **3000, 3330, 3570, 3890** | 200, 670, 1890, 2760, 3440, 4100 |

- **The first two or three resonances agree to within 0-3 %.**
- **From about 2.6 kHz up (human size), the 3D tract has extra resonances the 1D tube does not.** They come from its
  side branches: the pockets beside the larynx (piriform fossae, vallecula), under the tongue, and between the teeth.
  The plain area function folds them into bulges (the tall areas near the larynx in the extracted functions) instead
  of side spaces.
- **At his size these move up by 1/size,** to about 3.3-5 kHz, still inside his band. His error bars at low
  frequencies are tight: 0.3 dB at 250 Hz, about 1 dB at 750 Hz. So even the 1-3 % shifts of the lower resonances
  are beyond them. Beyond 1 bar: 22-57 % of frequencies at sizes 0.5-0.8.
- **The plan's guess, tested:** being small helps for the sideways (cross) modes. In a tube 1-2 cm across they start
  near 8-17 kHz, above his clip's band. It does not help for side branches, which shrink with him.
- **Rung chosen: 1D slices with side branches** (the engine's side pockets, placed to the millimetre as Step 2
  found). The plain 1D tube is not enough.
- **Named gap:** whether 1D slices with side branches come within 1 bar of 3D was not tested here. That needs the
  scans' side branches cut out and hung as pockets, which is not done yet. Until then, the side branches' sizes are
  unknowns for the clip.
- **Part 3** (the engine's time-domain answer against 3D on short stretches) is folded into Step 5 (calculator
  against engine). The engine already matches the textbook tubes at 176.4 kHz (Step 2).

Numbers: `analysis/onemouth/step3g_dvtd.json`, `step3g_1d_vs_3d.json`.

---

## 3h. His habits (his shapes over time)

As planned, this is not anatomy and is not settled here. Da Boss asked whether two shapes per sound is a fine enough
grain. That is decided in Step 7 by cross-validation (plan 5.3): extra shapes are kept only if they predict held-back
cycles of the clip better. Recorded in the ledger as "decided in Step 7".
