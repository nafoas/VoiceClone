# Step 4 report: the calculator, built to the ledger

WORKPLAN Step 4, 2026-12-15 23:15 to 12-16 01:25 UTC. A REPORT point (brief). One part of it needs Da Boss's OK
before it is used: the fast pass (section 6, RULE ZERO).

**Code:**
- `prince_voice/onemouth/calc.py`: the calculator.
- `prince_voice/onemouth/hybrid.py`: the full pass (folds in time, tube from the calculator).
- `scripts/onemouth/step4_calc.py`: textbook tests, the stopped model converted, halving, speed.
- `scripts/onemouth/step4_full.py`: the full pass checked, and run on his whole anatomy.

**Numbers:** `analysis/onemouth/step4_tests.json`, `step4_halve.json`, `step4_speed.json`, `step4_full_check.json`,
`step4_full_his.json`.

**In one paragraph:** the calculator gives the exact sound of any tube made of the ledger's parts, from the folds
to the microphone, voiced or hissed. It matches every exact textbook case to 0.01 % or better. It needs 160 slices
(0.6 mm at his size) before halving changes nothing beyond 1 error bar. It does one sound in 8 ms: about 80,000
whole mouths an hour on our 4 cores. The full pass couples the ledger's folds (r5) to the calculator's tube. On the
fold simulator's own tubes it matches the simulator within 0.03-0.09 error bars. Two findings change the ledger:
the engine's 40 stepped slices are up to 4.6 error bars off a smooth tube, and the airway tree's walls are a new
unknown.

---

## 1. What the calculator is (4.1)

**A tube of slices with things attached, solved exactly at each frequency.**
- **The slices:** each slice is an exact lossy piece of pipe (not a lumped stand-in), so its answer does not depend
  on how finely it is cut. Only the shape's own detail needs the slices.
- **Losses:**
  - the stopped model's [bun] losses (air friction and heat, the nose's folded lining);
  - or textbook Kirchhoff losses (used in the airway tree).
- **Walls:** each slice has its own yielding wall (mass, loss, stiffness), as the ledger asks (three regions).
- **The walls' own sound:** the moving walls radiate sound too. It is carried exactly through joined slices.
- **Side spaces anywhere:** pockets and sinuses as Helmholtz resonators (a neck and a chamber), and a chamber behind
  a chamber. Branches can carry branches.
- **The nose:** a shared duct, then two passages, each ending at its own nostril.
- **Below the folds:** the airway tree.
  - Weibel's branching tree, each generation with its own losses, ending in the lungs.
  - Its size and walls are settings.
- **The folds' slit:** a resistance plus the air's inertia in it (for the fast pass), or the r5 folds themselves
  (the full pass).
- **The hiss:** a noise source in series at any point (just past a narrowing, or at the teeth), heard through
  everything on both sides of it. Its spectrum is the engine's rule with the corner as a setting (the ledger: the
  human corner ÷ his size).
- **His head:** a sphere his head's size, exact to every order (Morse & Ingard), heard at any angle. The mouth and
  both nostrils are caps on it, each at its own place.
- **Speed trick:** a run of slices between branch points is joined into one piece by a log-depth product, so a
  sound walks about 70 pieces, not thousands.

**Two modes:**
- **"exact":** the smooth mouth, for the game.
- **"engine":** a copy of the engine's own network (its half-slices, junctions and radiation), for Step 5.

**The stopped model converted:** `step4_calc.from_engine` turns any engine shape (the stopped model's 10 sounds,
with all its anatomy) into a calculator tube, at the engine's 40 steps or smoothed at any grain.

## 2. Textbook tests, each part alone (4.3)

All pass. `analysis/onemouth/step4_tests.json`.

| Test | Textbook answer | Calculator off by |
|---|---|---|
| t1 a plain tube, closed at the folds, open end (1, 7, 40 slices) | 1/cos(kL) | 4e-11 dB |
| t2 two tubes joined | 8 resonances to 7.7 kHz | 0.009 % |
| t3 a closed side branch | its quarter-wave hole, 2916.7 Hz | 0.003 % |
| t4 a Helmholtz pocket | 3216.1 Hz | 0.002 % |
| t5 the closed tract's wall resonance | 176.695 Hz | 0.0006 % |
| t6 a uniform lossy tube, 1 slice vs 40 | identical | 2e-13 dB |
| t7 the engine's network against exact (40, 80, 160, 320 slices) | converges as 1/N² | 1.68, 0.41, 0.099, 0.023 dB (ratio 4.3) |
| t8 the head: a cap on a 20 cm sphere vs the baffled piston | near-equal above 2 kHz | 2.2 % (the curvature) |
| t8 the head's far field vs Step 3f's | identical | 6e-5 dB |
| t8 a tiny sphere's load vs a free source | ρck²/4π | 0.01 % |
| t10 the walls' sound through joined slices vs every slice | identical | 1e-6 dB |
| t11 the hiss: a source 3.7 cm up a plain tube (inside a slice) | j sin(ks) / (Z0 cos(kL)) | 2e-10 dB; its zero 4729.73 Hz exact |
| t11 the hiss in the engine's network (160, 320 slices) | converges as 1/N² | 0.31, 0.079 dB (ratio 3.9) |

**t9, plausibility only (no exact textbook answer):** the human-size airway tree seen from the folds.
- Rigid walls: resonances 360, 1136, 1838 Hz.
- With the engine's windpipe wall: 530, 1248, 1914 Hz.
- Measured in people: about 640, 1400, 2100 Hz.
- **Finding:** the tree's walls move its first resonance up to +170 Hz. So the airway walls are part of the
  windpipe's unknowns (ledger updated).

## 3. Halving the slices (4.3)

**The test:** his 10 sounds from the stopped model, with all their anatomy:
- the two-passage nose, the sinuses and their chambers, the cheek pocket;
- the walls, the airway tree and the sphere head;
- the folds' slit held still (0.01 cm², 15 cm³/s).

The shape is smoothed through the engine's sections and cut into 40, 80, 160 and 320 slices. The judge is his
error bars, 50-8000 Hz.

| Sound | 40 vs 80 | 80 vs 160 | 160 vs 320 | engine's 40 steps vs smooth 320 |
|---|---|---|---|---|
| n (1st) | 0.28 | 0.10 | 0.02 | 0.75 |
| ã | 1.17 | 0.15 | 0.10 | 1.67 (16 % beyond 1) |
| n (2nd) | **5.41** | **1.54** | 0.19 | **4.59** |
| ɐ˞ | 0.24 | 0.09 | 0.02 | 0.94 |
| ɹ | **3.12** | 0.24 | 0.32 | **2.83** (26 % beyond 1) |
| m | 0.53 | 0.08 | 0.01 | 1.15 |
| ũ | 1.85 | 0.13 | 0.17 | **2.11** (17 % beyond 1) |
| n (3rd) | 0.74 | 0.14 | 0.02 | 1.06 |
| iː | 0.65 | 0.08 | 0.06 | 1.30 |
| ɕ | **5.10** | 0.20 | 0.66 | **4.03** (46 % beyond 1) |

(worst error bars over the band.)

- **160 slices are needed:** about 0.6 mm each at his size. From 160 on, halving changes nothing beyond 1 error bar.
- **The engine's 40 steps are not his smooth mouth:**
  - Its stepped tube is up to 4.6 error bars off the smooth one, beyond 1 bar over up to 46 % of the band (ɕ).
  - Step 2 found "40 slices enough". It cut each step in two, so it kept the steps.
  - So the engine needs a finer build (a 160-slice variant) to play a smooth mouth. That is Step 5's to test.

## 4. Speed (4.4)

`analysis/onemouth/step4_speed.json`; one Python process per core.
- **One sound** (32 harmonics, 160 slices, full anatomy, sphere head): **8 ms**.
- **One mouth** (19 stretches of his clip): 0.15 s.
- **On 4 cores:** 426 sounds a second, about **80,000 mouths an hour**.
- A dense spectrum (1591 points, for pictures and checks) takes 0.38 s per sound.

This sizes the game: 1,000,000 candidate mouths is about 12 hours of fast pass.

## 5. The full pass: his folds coupled to the calculator's tube (4.2)

**Why it is needed:** the folds' pulse depends on the tube they push against, so the folds cannot be a fixed filter.

**How:** the folds run in time (r5, 3D tissue, the ledger's rung) exactly as in the fold simulator. The tubes above
and below are replaced by their exact echoes, computed by the calculator:
- the echo the folds hear from above;
- the echo from below;
- the lungs' push arriving through the tree.

This is Sondhi & Schroeter's 1987 hybrid method. The sound at the microphone is the folds' flow through the
calculator's whole path to the microphone.

**Checked against the fold simulator's own tubes** (identical plain tubes, each fold rung at his settings):

| Rung | Worst harmonic, error bars | Pitch off |
|---|---|---|
| r1 | 0.06 | -0.01 % |
| r2 | 0.09 | -0.01 % |
| r5 (the ledger's) | **0.03** | 0.00 % |
| r3 | 1.91 | 0.02 % |

- **r3's 1.91 is r3's own unsteadiness, not the method:** in the fold simulator alone at these settings:
  - the lungs' push ×1.0001 moves its harmonics by 3.2 bars;
  - 0.35 s against 0.5 s of sound moves them 2.4 bars.
- **The ledger's rung (r5) agrees to 0.03 error bars.**

**His whole anatomy against plain tubes,** same r5 folds and settings (his ũ, 160 slices):

| | plain tubes | his ũ's whole anatomy |
|---|---|---|
| pitch | 298.6 Hz | 297.3 Hz |
| H1-H2 (the hum's strength over the 2nd harmonic) | 4.2 dB | 7.8 dB |
| the pulse's closing (NAQ; smaller = more abrupt) | 0.165 | 0.084 |
| mean flow | 29.0 cm³/s | 34.7 cm³/s |
| harmonics apart | | 12.7 error bars worst, 5.1 rms, 88 % beyond 1 |

- **The anatomy reshapes the folds' own pulse,** not just the filter after it (it closes about twice as abruptly). This
  is why the folds must be solved with the mouth, as Step 3c found.
- **Cost:** 1.9 s to compute the echoes for one shape, then 0.8 s for 0.35 s of sound. That is about 50 s per mouth
  per core: some 280 mouths an hour on 4 cores (estimated from the one ũ; not yet timed over a whole mouth).

## 6. The fast pass: a proposal that needs your OK (RULE ZERO)

**The WORKPLAN's fast pass** judges a mouth with "the pulse left free (any pulse shape at all)", and eliminates it
only if no pulse whatsoever could make the sound.

**What building it showed:** with any pulse at all allowed, every mouth passes.
- For any tube, the pulse that makes his sound is simply his sound divided by the tube's response.
- So the fast pass as written could never eliminate anything, and the game would be left to the full pass (about
  280 mouths an hour).

**My proposal:**
- **"Any pulse real folds could make":** the fast pass allows every pulse the ledger's folds (r5) make across all
  their settings, plus a margin.
  - The settings: shape, stiffness, size, push and the slit's opening.
  - The pulse is measured as its spectrum's shape.
- **A mouth is eliminated** only if no such pulse matches his sound within k error bars.
- **The safety check** is Step 7's fake recordings: the true mouth must always survive. If it ever does not, the
  margin widens.
- **The full pass** then judges every survivor with the folds themselves, as planned.

**What changes:** what "any pulse" means: physically possible pulses, not every mathematically possible one. Nothing
else changes:
- the clip still decides;
- the full pass still has the last word;
- no rule on his mouth comes back.

## 7. A first look at Step 5 (not the full check)

The calculator in "engine" mode against the engine's own responses from Step 2 (176.4 kHz, 40 slices):
- **Plain tubes:**
  - a hard 6 cm tube agrees within 0.01 dB below 2 kHz;
  - with walls (their sound left out), also within 0.01 dB.
- **His sounds (ũ, iː, ã, m):** 0.2-0.6 error bars rms, worst 1.0-3.8 bars.
  - The worst is always at 100-250 Hz, a smooth ~1 dB tilt (ũ: -1.2 dB at 250 Hz, +1.2 dB at 600 Hz).
  - It is not the output chain, not the walls' sound (×1 fits best), and not the nose lining.
  - Open; Step 5 finds it.

## 8. What changed in the ledger (`docs/ONE_MOUTH_DETAIL.md`)

- **Tube grain:** 160 slices (0.6 mm) for a smooth mouth. The engine's 40 steps are up to 4.6 bars off, so the
  engine needs a finer build to play one.
- **The airway tree's walls:** an unknown (they move its first resonance by up to +170 Hz).
- **The head:** the sphere's exact load and far field, both in the calculator.

## Next

**Step 5:** the calculator against the engine on hundreds of random tubes, starting with the 100-250 Hz tilt and a
160-slice engine build. Step 5 is a STOP point: reported to you either way, because it may find the squeak.

**Your call, when you're back:** should the fast pass judge each mouth with any pulse real folds (r5, across all
its settings, plus a margin) could make, instead of any pulse at all? It would then eliminate only mouths that fail
with every such pulse.
