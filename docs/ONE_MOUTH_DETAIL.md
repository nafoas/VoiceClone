# The detail ledger: how much of him the calculator must hold

WORKPLAN Step 3i (ONE_MOUTH_PLAN 3b.4), 2026-12-15. For every part of him it records:
- the rung chosen, with its evidence;
- what was a stand-in;
- what lies outside every measured range.

**The calculator (Step 4) is built to this ledger.** If a round of the elimination game later fails everywhere, this
is the first place to look for the missing detail.

**The yardstick:**
- his clip's error bars, from Step 1;
- a rung is enough if the next one up changes nothing his clip could detect (within 1 bar everywhere his clip has a
  reading);
- a rung is needed if the one below cannot make its sound at any of its own settings.

**The evidence:**
- `docs/ONE_MOUTH_STEP2.md` (the engine's grain);
- `docs/ONE_MOUTH_STEP3A.md` (the folds);
- `docs/ONE_MOUTH_STEP3_PARTS.md` (everything else).

## The ledger

| Part | Rung chosen | Its unknowns, for the clip to decide | Stand-in? |
|---|---|---|---|
| **Engine grain** | 176.4 kHz, 40 slices; side pockets placed to the millimetre | none | no |
| **Folds** | r5: 3D body-and-cover tissue; airflow from the M5 measurements; the jet's turbulent push | fold shape (cover depth, thickness, slope), stiffness, size, push | yes: linear tissue, idealized section, 1D air per strip |
| **Walls** | Separate yielding walls (mass, loss, stiffness) for the throat, the mouth and the nose | 9 wall values | yes: layered tissue from scans not available |
| **Windpipe and lungs** | A branching airway tree (equivalent tube, per-slice loss) ending in lung tissue | its size and losses | yes: Weibel's symmetric human tree, scaled |
| **Nose and sinuses** | The full measured rabbit nose: two passages, the labyrinth's lining, olfactory dead ends, two-chamber maxillary and dorsal conchal sinuses | their sizes and openings | yes: no 3D nasal scan; **a risk** |
| **Hiss** | The engine's noise rule rescaled to his size (corners × 1/size, thresholds × size²) | source corner and strength | yes: measured source spectra not available |
| **Head** | HEAD_RUNG | the microphone's angle; head size to ±30 % | HEAD_STANDIN |
| **The tube in 3D** | TUBE3D_RUNG | none | TUBE3D_STANDIN |
| **Habits** (shapes over time) | decided in Step 7 by cross-validation | how many shapes per sound | n/a |

## The evidence, part by part

### Engine grain (Step 2)
- At 44.1 kHz the engine pulls resonances flat by 0.7-7 % (the trapezoid warp), so 25-43 % of frequencies end up
  beyond 1 bar.
- At 176.4 kHz the error is 0.9-1.9 dB, with 0 % beyond. 40 slices are enough.
- Half a slice's shift in a side pocket moves the sound 3-4 dB.

### Folds (Step 3a)
- Every lumped rung differs from the 3D tissue by 1.5-42 bars, even when fitted to it.
- Deterministic folds make straight tones at every setting. His jitter and shimmer need a fast cause, the jet's
  turbulent push.
- The cover's depth decided the free rabbit test.

### Walls (3b)
- Rigid walls are 5-19 bars off. Human values differ from each other by 2-7 bars.
- Fitted against 4 draws of separate values per region:
  - one value everywhere misses the hum by 2-7 bars;
  - one for the tube and one for the nose: up to 4.8 bars;
  - **throat, mouth and nose: within 0.43 bars in 3 of 4 draws.** The one miss lies below his lowest harmonic,
    where his clip has no reading.
- A fourth value (the soft palate) only moves that miss into the hum's anti-resonance, where his m is at the
  background.
- **Stand-in for the layered top rung:** measured human walls (Ishizaka et al. 1975) behave as one mass, one
  stiffness and one loss, which is what each region holds.

### Windpipe and lungs (3c)
- With his folds open 83-100 % of each cycle, each step (none, tube, tree, soft tree) moves his harmonics 6-22
  bars. It also moves his folds' own pulse: H1-H2 by 5-9 dB, and the pitch by up to 12 %.
- A plain tube, with its length, width, lung reflection and loss all free, stays 1.3-6.1 bars rms from the tree.
- **Flag for Step 5:** the windpipe's values and the folds' may trade against each other in the clip.

### Nose and sinuses (3d)
- Each step (septum, labyrinth, sinuses) moves n, m and ũ 4-8 bars; ã under 1.8 bars.
- Each simpler nose, with its size, length and lining free, stays 1.9-6 bars from the full one.
- **Risk:** the 3D rung could not be tested, and every step so far mattered.

### Hiss (3e)
- The engine's fixed human corners (5, 1.5 and 0.5 kHz) are 3-14 bars off the size-scaled rule in the clip's own
  ɕ, t and p bands, at every size he could be.
- **Flag for Step 7:** whether a low-pass source can match all 7 hiss bands.

### Head (3f)
HEAD_EVIDENCE

### The tube in 3D (3g)
TUBE3D_EVIDENCE

## What the calculator (Step 4) needs that the engine does not have yet

Each item is a [bun] engine option; the default build renders bit-identically.
1. The airway tree under the folds: an equivalent tube with a loss per slice. VocalTractLab's windpipe is one tube.
2. The hiss rule scaled to his size: noise corners × 1/size, area thresholds × size².
3. The head: the sphere's radiation filter in place of the infinite wall, with the microphone's angle as a setting.
4. The folds: r5 (3D tissue) coupled to the tube. In the fold simulator it is already coupled to plain tubes.

## Outside every measured range (flagged)
- One corner of the folds' Strouhal range (highest pitch, thickest fold, least flow): 0.117, above the quasi-steady
  0.1.
- His size: the clip decides it (rules suspended, Da Boss 12-15). Every scaled stand-in (airway tree, nose, hiss
  corners) scales with the size found.

## Identifiability flags, for Step 5
- The microphone's angle against the folds' high-frequency fall: both tilt the top of the spectrum.
- The windpipe's values against the folds' settings.
- The wall values against the nose's losses: both damp the hum.
