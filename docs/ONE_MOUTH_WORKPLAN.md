# The one mouth: the order of work, step by step

Da Boss (2026-12-15): *"I believe it is time, but first make a plan of which parts you plan to do in order. I want
this to be a fully fleshed out plan before we start."*

**Status (12-15 22:01): started 16:54 on Da Boss's go** (*"go ahead and start ... work until either I run out of
credits or I come back and ask for a progress report"*). His STOP points are treated as REPORT points: the work goes
on, and each is reported when he asks. Listening (Step 8) still waits for his ear.
- Done: Steps 0, 1 and 2, and 3a (the folds).
- In progress: 3b-3h. Reports: `docs/ONE_MOUTH_STEP1.md`, `_STEP2.md`, `_STEP3A.md`, `_STEP3_PARTS.md`.

The method is `docs/ONE_MOUTH_PLAN.md`. This file is the order I will carry it out in. For each step it gives:
- what the step is for;
- what I build and run;
- how I know it is done;
- when I stop and report to Da Boss.

---

## How every step is run

- **One step at a time.** The next step starts only when the last one is done, or has been reported as failed.
- **Three kinds of checkpoint:**
  - **STOP:** I report and wait for Da Boss's go.
  - **REPORT:** I tell him what was found and carry on, unless he says stop.
  - **LISTEN:** sealed predictions go in `reference/archive/README.md` first; then his ear decides.
- **Every tool is first tested on a case with a known answer,** before it is used on him.
- **Every step is logged** in `docs/NIGHT_LOG.md`, with the time from the clock, and is committed and pushed.
- **No cause is claimed without an isolating A/B.** Numbers are advisory; his ear is final.
- **If something fails,** that line of work stops and the failure is reported. It is not patched around.
- **RULE ZERO:** any change to Da Boss's ideas is asked first.
- **The old work stays stopped.** The evolution and the branches stay stopped. The stopped model is used only as a
  "before", for comparison. The gold rebuild is only ever a judge.
- **Where things go:**
  - library code: `prince_voice/onemouth/`;
  - the steps' scripts: `scripts/onemouth/`;
  - results kept (numbers and plots): `analysis/onemouth/`;
  - scratch: `out/onemouth/`.
- **No promised times.** Sizes are given as small, medium or large. Each report says how long the step took.

## The yardstick, defined once

Everything is judged in **error bars**. Step 1 gives every harmonic of every stretch of his clip its own error bar:
how sure the clip is about it. A difference is measured as so many error bars.
- **In the audit (Step 3),** a simpler rung is enough when it differs from full detail by **less than 1 error bar**
  in every harmonic and noise band. That is well inside the game's margin of 3, so a simplification can never decide
  a round of the game on its own.
- **In the game (Step 8),** a candidate is eliminated when it is **more than 3 error bars** off: history matching's
  rule. The proof (Step 7) checks that this margin never throws out the true mouth.

---

## The steps at a glance

| Step | Work | Plan section | Size | Ends with |
|---|---|---|---|---|
| 0 | Get ready: tools, data access, starting point | — | small | its results go in the Step 3 report |
| 1 | His clip's error bars: the yardstick | 4, 3b.3b | medium | **REPORT** |
| 2 | Can the engine resolve his size? | 3b.3 (test 3) | medium | **REPORT**, or **STOP** at once if it never settles |
| 3 | The detail audit, part by part, ending in the detail ledger | 3b | large | **STOP** |
| 4 | The calculator, built to the ledger | 3.1-3.5 (B) | medium-large | REPORT |
| 5 | The calculator checked against the engine | 3.6 (C) | medium | **STOP** (it may be the squeak) |
| 6 | All the measurements | 4 (D) | medium | REPORT |
| 7 | The proof on fake recordings | 5 (E) | large | **STOP** |
| 8 | The elimination game on his clip | 6 (F) | large | **LISTEN + STOP** after round 1; REPORT each round; **STOP** at the end |
| 9 | Render and listen | 7 (G) | small | **LISTEN** |

**Why this order:**
- **The error bars come first.** Every later "is this detail needed?" and "does this mouth survive?" is measured in
  them.
- **The engine comes next.** If it cannot resolve a mouth his size, every later result inherits that error, and no
  mouth could fix it. It is also the cheapest place the squeak could be found.
- **The folds come first in the audit.** They are the biggest gap (the old model had none), and the windpipe test
  needs them.
- **Data and tools for full detail are requested in Step 0,** so waiting on a download never holds up later steps.
- **The calculator is built after the audit,** so it is built at the right detail from the start.
- **The proof comes before his clip,** so the game cannot fool us.

---

## Step 0. Get ready (small)

**0.1 The starting point, recorded:** the commit, and the stopped model's files in `models/evolve/`. This is the
"before" for every comparison.

**0.2 The tools, installed and checked.**
- Install into `.venv`: scikit-fem (finite elements), gmsh (meshes), meshio. Add them to `requirements.txt`.
- Each is checked on a textbook case before use, e.g. a rigid box's resonances against the formula.
- Already here: the engine (our [bun] build), `prince_voice/mouth.py`, scipy, Praat (parselmouth), torch.

**0.3 Full-detail data: can we get it, and may we use it?** Nothing is used yet; this only checks access and
licences.
- The Dresden Vocal Tract Dataset (vocaltractlab.de).
- Rabbit nose, head and airway scans: the papers' supplementary data, and scan archives such as MorphoSource.
- The rabbit larynx and airflow measurements (Döllinger 2018, the M5 papers, Shadle, Pont 2019): the numbers needed
  from each.
- **If a source needs an account,** I tell Da Boss and ask whether he wants to fetch it or we go without.
- **If this machine's network blocks a site,** I tell him which site and why, and ask before any change.
- **Downloaded files** each go in their own folder and are treated as untrusted.

**Done when:** the tools pass their textbook checks, and there is a written list of what full-detail data we have,
what we cannot get, and what stands in for it.

---

## Step 1. His clip's error bars: the yardstick (medium)

**What for:** every later judgement is measured against how sure the clip itself is.

**1.1 The clip, read for analysis only.**
- The same mono mix of the two channels as the earlier analyses. First, how the two channels differ is checked and
  reported.
- The clip is never changed for playing.

**1.2 His cycles.**
- The moment each cycle closes, found by two independent methods:
  - Praat's point process;
  - a detector working from the waveform, which I write from the published SEDREAMS method.
- Each cycle's error bar is how much the two disagree.
- This gives his pitch track, glides and jitter: measured, not modelled.

**1.3 The background.** The noise spectrum of the pause (1.15-1.44 s), at every frequency, with how much it varies.

**1.4 The harmonics.** In each stretch of 2-3 cycles: every harmonic's strength and phase up to ~8 kHz. They are fitted
directly to the waveform, with the pitch following his cycle marks.

**1.5 The error bars.**
- For each harmonic, two things combine:
  - how strong the background is near it;
  - how much it varies from cycle to cycle in steady stretches.
- For the hiss and bursts (ɕ, p, t): averaged noise spectra over each, with their spread.

**1.6 The measuring tool is tested first.**
- It is given a fake signal with known harmonics, his pitch track and jitter, and noise at his clip's level.
- It must return the known values within its own error bars at least 95 % of the time.
- If it does not, the tool is fixed before it touches his clip.

**Outputs:**
- `analysis/onemouth/clip_errorbars` (numbers);
- plots: each sound's harmonics with error bars, the noise floor, and how fine a change the clip can detect at each
  frequency.

**REPORT, in plain words:** for example, "in the ũ, above X kHz his harmonics are within N dB of the background,
so the clip can only tell apart changes bigger than ±Y dB there."

The room's echo and the microphone are measured in Step 6, not here.

---

## Step 2. Can the engine resolve his size? (medium)

**What for:**
- The engine was built for human mouths. At his size each slice is 2.4 mm, while sound travels 7.9 mm per sample.
- If the engine's own grain changes his sound, no mouth could ever fix it. That would be a squeak candidate.

**2.1 Engine variants,** each a separate library built from our own copy of the engine:
- finer slices (more tube sections);
- a shorter time step (a higher internal sample rate).
- These are fixed numbers set when the engine is built (44,100 samples a second; 40 tube sections). If one cannot be
  changed cleanly because other parts depend on it, that is reported, not forced.
- The default build stays bit-identical ([bun] rule).

**2.2 The test tubes,** all at his size:
- plain tubes 4-20 cm long, closed at the folds and open at the lips;
- a bun-mouth shape like his ũ;
- a closed mouth with the nose open (a hum).

**2.3 Measuring each variant.** A click is sent through the engine's time-domain simulation. Then every resonance's
frequency, sharpness and level, and every hole, are read up to 8 kHz.

**2.4 Anchored to exact answers:**
- textbook resonances for plain lossless tubes (odd multiples of c/4L);
- textbook damping for lossy ones;
- the frequency-domain answer from `mouth.py`.

**Done when:** the response stops changing by more than 1 error bar as the grain gets finer. That gives the grain he
needs.

**If it never settles: STOP at once** and report. The engine is not reliable at his size, and that comes first.

**REPORT:**
- the grain he needs;
- whether the engine's resonances at his size are sharper, or ring differently, than the physics says. That would be
  a squeak candidate, confirmed only by an isolating A/B and his ear.

---

## Step 3. The detail audit, part by part (large)

**The same recipe for every part:**
1. **Climb the ladder,** each rung in a small stand-alone model: that part on a plain tube at his size, not the
   whole mouth.
2. **The top rung is full detail** (plan 3b.3a, 3b.3c) where it can be had. Where it cannot, the best stand-in is used
   and named as one.
3. **Two tests decide the rung:**
   - Does the rung differ from full detail by more than 1 error bar anywhere?
   - Can the rung below make his measured property at any setting? Its settings are searched widely, not tuned by
     hand.
4. **Write it down:** the chosen rung and its evidence go in the detail ledger.

The parts go in this order: the biggest gap first, and each part after the ones it needs.

### 3a. His folds (the largest part; needs Step 2)

**The rungs:**
- r0: the opening played back (the stopped model's way). A baseline only.
- r1: one mass per fold (Flanagan & Landgraf 1968), written as a stand-alone model.
- r2: two masses (Ishizaka & Flanagan 1972). The engine already has this model.
- r3: the engine's triangular glottis (Birkholz), and a body-cover three-mass model (Story & Titze 1995), added if
  needed.
- r4: r3 plus soft collision, a leak at the back, left-right differences and the tissue's small irregularity.
- r5, full detail:
  - 3D tissue (finite elements) shaped from the published rabbit larynx models;
  - with the rabbit fold stiffness measured by Latifi et al.;
  - driven by the airflow's measured effects (plan 3b.3c): the pressure on the fold surfaces from the M5
    measurements, where the jet separates, and the losses where air enters and leaves.

**The airflow-effects model is built first,** and checked against the M5 measurements it comes from.

**Size scaling:** the Reynolds and Strouhal numbers at his size are computed. Where they fall outside every
measured range, it is flagged as an extrapolation.

**The tests:**
- **His fold properties.** Can each rung, at any setting, make:
  - his pitch range, 215-390 Hz;
  - his hum's softness: H1-H2 13-17 dB, a fall of 11-13 dB per octave;
  - his purity: HNR 25-34 dB;
  - his "alive" wobble: jitter 0.9-2 %, shimmer 0.2-0.36 dB;
  - a soft start like his phrase's opening hum?
- **The free rabbit test.** At rabbit-larynx size, and under the air pushes the rabbit studies used, does the model
  give their measured pitch, pressure and vibration? A fold model that fails on real rabbits is flagged before it
  ever meets Prince.
- **The "straight up tones" test** (the 11-30 failure, HIS_BUZZ §4). Is the rung's pulse as irregular as his? This
  is a named test, so it cannot be a surprise.
- **The difference from full detail (r5),** in error bars.

**Optional LISTEN:** if hearing a rung on a plain tube would help Da Boss judge "organic or tonal", I offer it, with
sealed predictions first. It is not required.

### 3b. His walls (needs Step 2)

**The rungs:**
- rigid walls;
- one yielding wall: Sondhi & Schroeter, with human values scaled (the stopped model);
- separate wall values for the throat, the mouth and the nose;
- layered tissue (lining, muscle, bone), with measured tissue numbers;
- full detail: layered walls, with their thickness from the scans.

**The tests:**
- how sharp each resonance is, against the first reading of his in Step 1;
- the hum through a closed mouth;
- the difference from full detail.

The engine's own built-in damping (its solver's) is kept separate from the walls', using Step 2.

### 3c. His windpipe and lungs (needs 3a: the folds are open for part of each cycle)

**The rungs:**
- none (the folds treated as closed);
- a plain tube (the stopped model: 6 cm × 0.33 cm²);
- a tube with branching airways, ending in lung tissue;
- full detail: the measured impedance of a real airway tree. Rabbit airway scans are used if we can get them;
  otherwise human measurements, scaled.

**The test:** the extra resonance-and-hole pair, and the broader first resonance, when the folds open. The
difference is measured in error bars, with the fold rung chosen in 3a.

### 3d. His nose and sinuses

**The rungs:**
- one round passage;
- two passages (already in our [bun] engine);
- a labyrinth of fine channels (already in our [bun] engine);
- the sinuses as side spaces;
- full detail: the scanned rabbit nasal cavity with every turbinate, in 3D acoustics. The 3D solver is checked
  first on a textbook box and on the Dresden tracts (3g).

**The tests:**
- the hum of m, n and his nasal vowels (ã, ũ): the hum's cliff and the broad first resonance;
- the difference from full detail.

**If no rabbit nose scan can be had,** that is said. The stand-in is the published turbinate measurements (surface
area, channel widths) put into the labyrinth rung, flagged as a stand-in.

### 3e. The hiss

**The rungs:**
- the engine's noise rules with human-sized thresholds (the stopped model);
- the same rules rescaled to his size by the scaling laws;
- full detail, the measured-effects model (plan 3b.3c):
  - Shadle's measured noise sources;
  - Pont 2019's 3D results;
  - which give where the noise starts, and how its spectrum depends on airspeed and the teeth.

**The test:** the ɕ, p and t spectra, against Step 1's error bars.

### 3f. His head

**The rungs:**
- a piston in an infinite wall (the stopped model);
- a piston in a sphere his head's size (a textbook formula);
- full detail: a 3D head, solved in 3D. A scanned rabbit head is used now; Da Boss's own 3D model of Prince is used
  when it exists.

**The test:** how much the sound leaving him differs, up to 8 kHz, in error bars.

### 3g. His tube in 3D, and the engine against 3D

1. **Our 3D acoustics solver must reproduce the Dresden dataset's published answers on its scanned tracts.** That is
   the proof our 3D solver is right.
2. **Then 1D slices against 3D** for cavities his size: 3D shapes with the same areas, but curved and with teeth.
   - A guess to be tested, not assumed: being small helps here. In a tube 1 cm across, sideways resonances only start
     near 20 kHz, far above the 8 kHz his clip holds.
3. **The engine's time-domain answer against 3D,** on short stretches (the engine row of plan 3b.3a).

### 3h. His habits (his shapes over time)

How many shapes each sound needs, and how they move. Da Boss asked whether two shapes per sound is fine enough.
- This is not anatomy, so it is not settled here.
- It is decided by cross-validation in Step 7 (plan 5.3): extra shapes are kept only if they predict held-back cycles
  better.

### 3i. The detail ledger

`docs/ONE_MOUTH_DETAIL.md`. For each part of him, it records:
- the rung chosen, with its evidence;
- what was a stand-in;
- what was outside every measured range.

**STOP:** the ledger is reported to Da Boss. Step 4 waits for his go.

---

## Step 4. The calculator, built to the ledger (medium-large)

**4.1 The tube.** `prince_voice/onemouth/calc.py`, built on `mouth.py`:
- slices at the ledger's grain;
- side spaces anywhere;
- two nostrils;
- walls, nose and head as the ledger says.

**4.2 The folds in the calculator: two speeds.** Folds are not a fixed filter: their pulse depends on the tube they
are attached to. So the calculator works at two speeds:
- **A fast pass** (frequency domain, about 1 ms per mouth):
  - It computes the tube's exact response, with the pulse left free (any pulse shape at all).
  - It eliminates a mouth only if **no pulse whatsoever** could make the sound.
  - So it can never wrongly eliminate a mouth whose real folds could have made it.
- **A full pass** (time domain): the ledger's fold rung, coupled to the tube. It is run only for the candidates that
  survive the fast pass, and it is where the folds themselves are tested.
- **This two-speed design is my proposal, inside Da Boss's idea.** It changes how fast candidates are judged, not
  what eliminates them. It needs his OK (RULE ZERO).

**4.3 Tested:**
- each part alone, against a textbook case;
- halving the slices gives the same answer, within 1 error bar.

**4.4 Its speed, measured:** how many mouths an hour on our 4 cores. This sizes the game before it is promised.

**Done when** all of the above pass. **REPORT** (brief).

---

## Step 5. The calculator checked against the engine (medium)

**5.1** Hundreds of random tubes (small, large, odd) and fold settings: the engine's time-domain answer against the
calculator's.

**Done when:** they agree within 1 dB and 2 % in every resonance and hole up to 8 kHz, and within 10 % in
sharpness. Or the disagreement is found and explained.

**5.2 If the engine is the one that is off** (for example, resonances too sharp or ringing at his size):
- that is a cause no mouth could fix;
- an engine fix is proposed ([bun], default bit-identical) and tested with an isolating A/B.

**STOP:** reported to Da Boss either way. It may be the squeak.

---

## Step 6. All the measurements (medium)

This completes Step 1 for the whole clip:
- every voiced stretch, and the joins;
- how each sound starts and stops;
- the hiss and the bursts;
- the room's short echo, from how the endings die away;
- the microphone's tone: one smooth filter, the hardest thing to get from one clip. Step 7 tests whether it can be
  told apart from the mouth.

The room, the microphone and the noise are taken out of the numbers only. They are never applied to the clip, and
never added to a mouth's sound (plan 3.4).

**Outputs:** the measurement record, and plots for every sound. **REPORT.**

---

## Step 7. The proof on fake recordings (large)

**7.1 The fake recordings.**
- **The mouths, each with folds:**
  - a rabbit-sized bun mouth;
  - a child-sized and an adult-sized human tract;
  - several odd shapes.
- **What each says:** his exact phrase (his 19 segments, his timing, pitch track and jitter), with a room, a
  microphone and noise at his clip's level.
- **Made twice:** once by the calculator, once by the engine.

**7.2 Blind recovery.** The whole game is played on each, with the answer hidden. It passes when:
- the true mouth survives every round;
- the survivors narrow to it;
- the recovered numbers fall within their stated error bars in at least 95 % of cases;
- it never confidently returns a wrong mouth.

**7.3 The finest grain.** Width points, wall regions, side spaces and shapes per sound are added one at a time. Each
is kept only if it predicts held-back cycles better.

**7.4 Uniqueness:**
- near the answer: the Fisher information, the Cramér-Rao bounds and the profile likelihoods;
- far from it: hundreds of very different starting mouths.

**7.5 The confounds, tested on purpose:**
- pulse versus tube;
- room versus tube;
- wall softness versus size;
- nose versus side spaces;
- tube length versus overall scale;
- microphone versus mouth.

**7.6 The margin is checked:** the 3-error-bar rule must never throw out the true mouth by chance.

**STOP:** written up in plain words before his clip is touched.

---

## Step 8. The elimination game on his clip (large)

**Decided by Da Boss, 12-22 ("Build the game"), on Step 7's evidence** (docs/ONE_MOUTH_STEP7.md, 7.2):
- **New candidates are moved downhill** in their anatomy (and every played round's sounds) from the best
  survivors and near-misses, as well as made near survivors. Fixed anatomies alone found no survivor on a fake.
- **The elimination rule:** a candidate is out when its summed misfit over a round's values (in error bars) is
  beyond its 3-sigma bound, n + 3 sqrt(2n). Not "every value within 3".
- **The error bars are widened by the room's and the codec's share** (history matching's "model discrepancy"):
  each bar becomes sqrt(his bar² + the chain's share²), the share measured on Step 7.6's fake through a room
  15 dB below and AAC at 64 kbit/s.
- **His real folds** move against each candidate's own tube (the full pass). The folds start from a neighbour's
  settled state, and step at 88.2 kHz (2.7× faster, under 1 error bar rms). There is no separate fast pass.
- **An emulator** (a statistical stand-in for the full pass) may rule out candidates only with its own uncertainty
  added. Every survivor is rechecked by the full pass.
- **A finer grain is kept only if it predicts held-back cycles better by about 80** (over half his frames).
- Not part of this decision: the fixed engine for his renders (still Da Boss's call).

**Decided by Da Boss, 12-22 ("Approve both"), on Step 8b's findings** (docs/ONE_MOUTH_GAME.md, section 2):
- **The folds' grid along the folds: 64 points** (the ledger's 16 was under-resolved; 64 settles).
- **His folds' unsteadiness is finished first:** the model's folds get his irregularity (Step 3a's open item), set so
  their jitter, shimmer and frame-to-frame spread match his. Then his frames are compared with each candidate's
  average, the candidate's own spread counted in the error bars (Step 7, item 9).

**Decided by Da Boss, 12-22 ("Approve both", on docs/ONE_MOUTH_GAME.md sections 3-4):**
- **His unsteadiness is fitted per survivor**, not once before the game (it depends on each candidate's mouth and
  folds; near his levels it barely moves the averaged harmonics). The search runs on steady 64-point folds; each
  survivor gets its own push strength, push range and breath noise fitted to his jitter, shimmer and frame
  unsteadiness, and its levels are rechecked with each bar raised to its own spread where that is larger.
- **Round 1 runs in waves:** a first wave of 256 starting mouths spread over every size, proportion, nose and set of
  side spaces, then new candidates near the survivors. The fake first, then his clip, then the ABX, then STOP.

**Decided by Da Boss, 12-22 ("Keep the plan"), after onemouth1-3 (`reference/archive/README.md`):** "just tones" is
carried mainly by each cycle's harmonic levels, which the game measures; the plan stays as it is. The smaller part,
the timing within each cycle (not measured by the game), is checked at the ABX (8.3) on the best survivor of his clip:
its cycle against his, and, if it differs, a swap like onemouth3's. Adding the timing to the game's measure would come
back to Da Boss.

**Decided by Da Boss, 12-24 ("Build the movement"), on his ũ changing partway through** (docs/ONE_MOUTH_LEDGER.md;
his words: "the bun mouth we're making shouldn't just mimic the sounds as a macro, but also all the individual little
delicate bnuy mouth movements that go into each sound"):
- **Each sound may move within itself:** the air push from the lungs rising or falling smoothly across the sound, and
  the mouth moving smoothly from its starting shape toward an ending shape, along a real mouth's own movements (the
  lips, the tongue's body, the soft palate), not every width free.
- **Tested on a test recording first:** a ũ whose mouth moves and whose air changes (recovered, and told apart), and
  one where nothing moves (no movement invented).
- **On his clip, the held-back cycles decide** which movements his ũ shows: each added one at a time, kept only if it
  predicts held-back cycles better by the margin.
- **Round 1 on his clip is then replayed** with the movements kept; every later round lets each sound move the same
  way. The paused wave (58 of 256, one fixed shape, steady air) stays on record.

**Decided by Da Boss, 12-24 ("Replay with all four"):** the margin for choosing the ũ's grain by held-back cycles is
about 5 (three times the chance spread on the fakes, Step 7.3's own rule; the 80 was for the whole clip's held-back
frames). Round 1 on his clip is replayed with all four movements free for every candidate: the push, the lips, the
tongue's body and the soft palate, each moving in a straight line in time across the ũ (each kept on at least one of
the two trustworthy mouths of the paused round). Every width free is not given (refused on every mouth).
How each candidate is played (so that a search that gets lost cannot eliminate a mouth): its still fit (round 1's,
for the 58 already played; the others are played still first, which completes the paused round as a record), then
(a) the whole search with the four movements free from the game's starts and (b) a fit continuing from the still
result; the better of the two, judged at 176.4 kHz, is the candidate's misfit.
*How it is played is kept; the order is replaced by the climb below (12-24): best first, not all 256 first.*

**Decided by Da Boss, 12-24 ("yes"), after the moving render's check found the loudness gap**
(docs/ONE_MOUTH_LEDGER.md, "How much it matters"):
- **Each frame's loudness counts.** Until now the game read each frame's flow in dB re that frame's own first
  harmonic (`step8_folds.frame_flow`), so how loud a frame is never counted. From now on the flow is read in dB of
  the flow itself. One overall level for the whole sound stays fitted: the recording's volume, which the clip
  cannot tell us.
  - His ũ gets 2.8 dB louder from its first frame to its last, and a mouth must now make that too.
  - The push movement is now judged on what it mainly does: loudness.
  - Read both ways, the round's still fits were 7-25 worse with loudness kept. The push fits on mouth 0 made the ũ
    4 dB louder unchecked.
- **The movement test is redone on fakes made the same way** (the still fakes and the moving fake, remade with
  loudness kept) before his clip is played again. The fakes had been made with the same blind measure, so the
  first test could not catch this.

**Decided by Da Boss, 12-24 ("write that all up meticulously"): the climb.**

His words:
- *"Currently, the way we are basically doing it is such that we have to get done with all of the tests before
  moving on. Like, we are basically just brute forcing to an arbitrary 256 number. That could mean that his TRUE
  mouth is already done, but we're just moving on to do the others that we don't even need to do."*
- *"When it looks like a mouth is promising, instead of moving to the next mouth right away, why not move to the
  next set of tests? ... Whenever a mouth looks actually promising, why not take that mouth and use it as a starting
  point for the next series of tests, with both the mouth and then with a bunch slight mouth variations ... and keep
  going until it either reveals itself to be his true little mouth (saving tons of time), or you hit a barrier, at
  which point it goes back down into an earlier stage, re-does all the tests, and if none pass there, it goes all
  the way back down to the U stage."*
- *"Rather than "256" "256" "256", it is basically just "does this work? advance, make it the new starting point.
  advance again if it works- if not. go back to the next layer down, and down again if that also fails, back to the
  U's."*
- The safeguard: *"There is one safeguard for if it keeps getting trapped at a rung- it passes up, falls down,
  passes up again, falls down again, where an audit is done to determine why, and if no solution can be found it
  goes back to the U's at the bottom rung."*
- He agreed that a mouth that passes cannot show by itself that it is the only one. The other mouths must still be
  ruled out (the uniqueness check, kept, at the top).

**What it replaces:** playing each round to the end (all 256 starting mouths and their neighbours) before the next
round starts.

**What stays the same:**
- the rounds and their order;
- the elimination rule (n + 3√(2n)) and the widened bars;
- the real folds, and judging at 176.4 kHz;
- the four movements, and how each candidate is played;
- no rules on what his mouth may be;
- sealed predictions, the ABX, and RULE ZERO.

*The rungs* (8.4's rounds, in order):
1. the ũ;
2. the four iː's;
3. the ã;
4. the ɐ˞ and ɹ;
5. the m and the n's;
6. the ɕ, p and t;
7. the joins;
8. the whole clip.

*Passing a rung.* A mouth passes rung k when all of these hold:
- It has one anatomy for every sound.
- Its summed misfit on each of rungs 1 to k is within that rung's bound, in the widened bars, judged at 176.4 kHz.
- That holds after its own checks:
  - refined: its anatomy, folds, and every played sound's shape and movement moved downhill together;
  - its unsteadiness fitted to his;
  - its levels rechecked, with each bar raised to its own spread where that is larger.

"Looks promising" is not enough to climb: only a pass is. A mouth is out at the first rung it fails, but only after
its fit from its parent's result and its fit from the game's own starts both fail. That is the replay's rule, so a
lost search cannot eliminate a mouth.

*Round 1, best first:*
1. The 58 still fits already played are judged again with loudness kept, one run each from their saved vibrations,
   and ranked.
2. The best of them, the leader, is played with the four movements: (a) the whole search, and (b) a fit from its
   still result; the better of the two at 176.4 kHz counts. Then it gets its own checks (refine, unsteadiness,
   levels recheck).
3. If it passes, it is the first climber. If it fails, the next in the ranking is tried.
4. **One mouth at a time** (Da Boss 12-24: *"We just do one mouth at a time ... We just focus everything on one
   mouth at a time, no matter what stage it is in, and we dedicate as much time and energy as possible to this."*).
   All four processors work on the one mouth being played; nothing is played behind it. The other 198 starting
   mouths wait their turn, and are played (still first, then moving) only when the climb comes back to round 1 for
   its next mouth, or for the uniqueness check at the top.
5. New candidates near the best (12-22, "Build the game") join the line as before.
6. If none of the 256, or their neighbours, pass: nothing is loosened. It comes to Da Boss (RULE ZERO).

*The first pass of the ũ: LISTEN, then STOP* (8.3, unchanged):
- sealed predictions in `reference/archive/README.md`;
- then the ABX on the ũ;
- then Da Boss's go before anything climbs.

*Climbing.* From a mouth that passes rung k:
1. **The mouth itself** is played on rung k+1. The new sound's shape, folds and movement are found for it, and its
   anatomy is free to move downhill on rungs 1 to k+1 together, so it stays one anatomy.
2. **If it fails, its slight variations are tried.** These are other mouths around it that also pass rung k:
   - They are taken along the 8 main directions of its passing region, using the refine's curvature (how fast the
     misfit grows each way).
   - Each direction is tried both ways, at half and at the whole distance to the region's edge: 32 variations.
   - Each is first checked to pass rungs 1 to k (warm, from the parent's fits), then played on rung k+1 as in step 1.
3. **The first to pass rung k+1** becomes the new climber, and the climb goes on from it.

*Falling back.* If neither the mouth nor any of its variations passes rung k+1:
1. **Back to rung k.** The next mouth that passes rung k and has not yet been tried on rung k+1 is played on rung
   k+1. That is another passing variation, or another mouth that passed rung k.
2. **If rung k has none left, back to rung k−1.** Its untried passing mouths' variations are put through rung k
   ("re-does all the tests"), and any that pass are played on rung k+1.
3. **And so on down to the ũ**, where the next mouth in the ranking is taken.

A mouth that failed a rung stays out, because his mouth says every sound. Falling back tries other mouths; it never
rescues one that failed.

*The safeguard (Da Boss's): trapped at a rung.* The second time the climb falls back from the same rung (passes up,
falls down, passes up, falls down), it stops and audits why before anything else is tried. The audit looks at:
1. **Which values fail on that rung:** the sound, the harmonics and bands, the frames, and by how much in bars.
2. **Whether every mouth that reached the rung fails the same way.** If they all do, the cause is not the mouth.
3. **The search:** refit from other starts. A lost fit is not a failure.
4. **The rung's measurement:** its error bars, the room's and codec's share for that sound, its frames.
5. **The physics for that sound** in the detail ledger: the nose for the m and n's, the hiss for the ɕ, p and t, the
   timing of the joins.

What then:
- **A lost search**, fixed within the rules: the rung is played again.
- **A cause in the measurement, the physics or the method:** brought to Da Boss before anything changes (RULE ZERO).
- **No cause found:** back to the ũ with the next mouth in the ranking. The trapped mouths stay out, and the audit
  is recorded in the ledger.

*Every new rung on the fake first* (from "How every step is run": every tool is first tested on a case with a known
answer):
- The fake's own true mouth makes that sound with the real folds.
- The rung is played on the fake before his clip.
- The fake's true mouth must pass, and the climb from the fake's round 1 survivors must keep it.

*At the top: is it the only one?* (the stipulation Da Boss agreed to). A mouth that passes all eight rungs is the
first answer, not yet the one:
1. **Every other starting mouth is played up the rungs**, one at a time, and dropped at the first rung it fails.
   Most fail early, so this takes a fraction of the full rounds.
2. **Any other mouth that passes all eight** is a look-alike (8.6): the fact that tells them apart is found, or both
   are reported.
3. **The passing region around the answer** gives its error bars, its size included (8.6).
4. **Then 8.5** (replayed in another order) and **8.7** (the checks) as before, and the STOP.

*Reported as it goes:*
- Every pass, fall and audit goes in the ledger and the night log, with the time from the clock.
- Each rung passed is a REPORT (8.4).
- Da Boss can ask to hear the climber say what it can so far, with sealed predictions first.

*Speed without less detail* (Da Boss 12-24: *"I want to optimize this process as much as physically possible,
without losing detail. I want absolutely any and every thing we could possibly do to save time on this to be done.
Do a full code audit and bring back any bottlenecks, redundancies, or anything that could be costing time. I don't
want reduced detail, though, don't let time compromise quality."*): the audit is brought to him before the build
(`docs/ONE_MOUTH_SPEED.md`). Every speed-up must give the same answers as before, checked.

**Decided by Da Boss, 12-25 ("Widen the ranges"),** after the leader's refine took mouth 18's tube to the shortest
length allowed (0.8×) and its sinuses to the largest (4.5×): the refine's anatomy ranges are Step 7.2's (the search's
own settings, not his) made twice as wide in log about each centre (`step8_refine_move.range_climb`):
- the tube's length 0.64-1.56×;
- the walls' mass and loss, the nose's and nostrils' width and the sinuses' volume each 0.05-20×;
- the microphone's tilt ±12 dB per octave;
- the size 1.8-45 cm.
Every one is a factor on the template, so the physics is the same at any of them. Each refine's record says which
numbers ended past Step 7.2's ranges, and which at the new ends. The starting mouths keep Step 7.2's spread. Mouth 18 is
refined again from where its first refine stopped.

Taken to every range a refine reached (12-25, the same decision): mouth 35's refine reached the bottom of the push's
range (0.5×) and the end of the tongue's movement.
- The folds' size, push and damping are also twice as wide in log, and the movements twice as wide.
- The rest gap may now open to 0.08; folds closed at rest are still left out.
- The polish uses the same ranges.
- The refine may take up to 60 steps (was 24), so that it ends where it stops going down, not where its count runs out.
  Mouth 35's refine was still going down at step 24.
- **Not widened: the shape's widths.** At the end of their range (20× the template's area), mouth 18's widest part is
  5.9 cm² across. A part that wide carries its first sideways mode at 7.5 kHz, inside his band (to 8 kHz). Wider, the
  tube's one-dimensional sound would no longer hold there, so the physics would not be valid; going wider needs the 3D
  tube. Brought to Da Boss.

**Decided by Da Boss, 12-25 ("Count it, and if it doesn't turn out well, then require a match"),** on mouth 35.
- The check code passed mouth 35 at 113.2, but only on an unsteadiness far rougher than his: jitter 1.79 % against his
  0.23 %, and 39.4 over his 6 statistics against the line of 16.4. That unsteadiness's own spread raised 74 of its
  104 bars.
- The pass is counted: sealed predictions, the ABX (8.3), then STOP for his go.
- **If it doesn't turn out well at the ABX,** a match is required from then on, and mouth 35 is re-judged by it:
  - a mouth's unsteadiness must match his, its 6 statistics within the line for 6 values, before its spread may raise
    any bar;
  - when the first grid has no match, a finer grid is tried before the mouth fails, so a coarse grid cannot eliminate
    a mouth;
  - then the climb goes on to rank 3 (mouth 40).

**Decided by Da Boss, 12-26 ("Climb with mouth 35"),** after onemouth5 ("It sounds rough and tonally, but it is leaps
and bounds better than all the previous iterations of this project"): mouth 35 is the first climber, as it is, with
the checks as they are (no match required).
- Rung 2 (the four iː's) is tried on the fake first: the fake's true mouth must pass it, its four iː's coming out as
  one shape (8.7).
- **Each rung's checks are made for every sound of the rungs climbed** (`step8_rung_checks.py`), as the ũ's were:
  - each stretch's unsteadiness fitted to his same stretch's jitter, shimmer and frame unsteadiness;
  - its levels rechecked with each bar raised to its own spread;
  - each sound gets its own unsteadiness setting, as it has its own push and rest gap. Whether one setting would do
    for every sound is recorded beside it.
  - A rung passes when its stretches' checked misfits, summed, are within the bound for their values together. The
    ũ (rung 1) is checked again after the joint refine.
  - The module is first checked against `step8_leader_checks` on mouth 35's ũ, number for number.
- If mouth 35 fails rung 2, its slight variations and the falling back (above) come next. Those are built only then,
  and reported first.

*Built in this order:*
1. **The loudness measure** (`step8_folds.frame_flow`), checked: a still mouth's misfit with loudness kept must
   match `step8_loudness.py`'s reading.
2. **The fakes remade with loudness kept,** and the movement test redone on them.
3. **The 58 still fits judged again** with loudness kept, and ranked.
4. **The climb's driver:** the line, the leader's checks, the rungs, the falls, the trapped count, the record.
5. **The leader's checks made to handle a moving ũ:** refine, unsteadiness, levels recheck. The moving render they
   need is built (`scripts/onemouth/step8_moving_render.py`, checked).
6. **Round 2 (the four iː's)**, on the fake first, built while round 1's leader is checked.

**8.1 The starting players.**
- Thousands of anatomies, spread evenly over every size (tube 4-20 cm), proportion, nose and set of side spaces.
- Each with folds of every size and stiffness.
- A space-filling spread, so no region is left empty.
- No rules on what he may be.

**8.2 Round 1: the ũ.** Played best first under the climb (above, 12-24).
1. His ũ is dropped.
2. Each candidate makes its own: its best ũ shape, its own folds, and the joins into the m before and the n after.
3. Its harmonics and bands are compared within error bars, with the 3-error-bar margin.
4. Candidates that cannot make it are eliminated.
5. New candidates are made near the survivors.
6. Everything is recorded in `docs/ONE_MOUTH_LEDGER.md`.

**8.3 LISTEN (ABX) after round 1.**
- Da Boss hears his clip, and his clip with the best survivor's ũ in place of his. The ũ is played as the mouth made
  it.
- Sealed predictions are written first.
- **If he can tell them apart while the numbers say "the same", the numbers are wrong.** What he hears is found
  before going on.
- This is also the first test of the squeak, on one sound.

**STOP** after the ABX, for his go.

**8.4 Rounds 2-8**, reached by the climb (above, 12-24), each **REPORTED** with the ledger (who passed, what
failed and why):
- the four iː's;
- the ã;
- the ɐ˞ and ɹ;
- the m and the n's;
- the ɕ, p and t;
- the joins;
- the whole clip.

Every new candidate must also pass every round already played.

**8.5 Replayed in another order.** The survivors must be the same, or we find out why the order mattered.

**8.6 The ending:**
- **One survivor:** the answer, with its error bars and its size.
- **A few look-alikes:** find the fact that tells them apart. If nothing in the clip can, both are reported.
- **None:** the round that killed the last ones names what is missing, and we go back to the ledger.

**8.7 The checks:**
- what is left over looks like noise;
- held-back cycles are predicted;
- the four iː's come out as the same shape;
- the size is reported with its error bar.

**STOP:** reported. Nothing is adopted without Da Boss.

---

## Step 9. Render and listen (small)

- **The render:** through the engine, with the solved anatomy, shapes, timing and folds. No fitting, no
  post-processing.
- **LISTEN:** sealed predictions first; his ear decides.
- **If it still squeaks:** isolating A/Bs on how the folds and the tube interact, and on the pulse model (plan 7.3).
- **Then:** his way of talking, new sayings, and his 3D model driven by the same movements (ROADMAP Steps 7, 8, 10).

---

## What I need from Da Boss along the way

- **His go at each STOP:** after Steps 3, 5 and 7, after round 1 of the game, and at the game's end.
- **His ear:** at the ABX (8.3) and the render (9), and at any optional fold listening in 3a.
- **Data access decisions:** if a scan needs an account or a blocked site, whether he fetches it or we go without.
- **His 3D model of Prince,** whenever it exists: it is the top rung for his head.

## What could hold it up (said now)

- **Data access:** if scans or the Dresden data cannot be had, the stand-ins are named in the ledger.
- **The engine's built-in numbers** may not change cleanly (Step 2). That is reported.
- **3D folds that touch** are hard to simulate stably. If they cannot be made stable on this machine, the best rung
  that runs becomes the top rung, and that is reported.
- **The clip may not hold enough.** The parts with wide error bars are named.
- **Computing time:** the game's size is measured in Step 4 before anything is promised.
