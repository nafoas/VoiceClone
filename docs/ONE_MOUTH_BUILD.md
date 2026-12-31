# Building the missing parts (Da Boss 12-28: "Build the missing parts")

What the engine audit (`docs/ONE_MOUTH_ENGINE_AUDIT.md`) found missing, built in this order. Each part is an engine or
game **option**: with it off, the engine renders exactly as before (checked bit for bit). Each part has its own check
before anything uses it. No climbing until the audit has been run again on the finished engine (B7).

| | Part | What it adds | Its checks |
|---|---|---|---|
| B1 | **The folds move in time** | the rest gap (the whole fold, and its back end alone, as the arytenoids pull the folds apart), the stiffness and the push, each a path in time | paths held still = bit-identical; his fades (does the tone round off as the gap opens?) |
| B2 | **The fold shape free** | cover depth, medial thickness, the underside's slope and the body/cover stiffness ratio as numbers; each shape's mesh built on demand and kept | the r5 "cover08" numbers rebuild the game's mesh exactly; can another shape make the sources the audit's tubes needed? |
| B3 | **Hiss, closures and releases** | the tube split at its narrowings, each narrowing a real orifice (its air's mass, the jet's lost push, friction) whose width moves sample by sample; a noise source at each (the engine's rule at his size, and a jet-scaled one); the breath noise routed through the same tube | an open split = the unsplit engine; a narrowing vs the unsplit tube; the noise's spectrum vs the calculator; a closure stops the flow and fills the mouth to the lungs' push; a release makes a burst |
| B4 | **Curved movement** | every region of the tube on its own curve in time (not straight lines); the narrowings' widths exact at every sample | a straight curve = the old path |
| B5 | **The game makes starts and fades** | a stretch is judged by its sound rendered in time, from silence through the voice's start, the stretch, and its fade, read by Step 1's pipeline as his clip was; the push, stiffness and gap paths are the mouth's controls | the middles agree with the old forecast; mouth 35's iː 14 edges before and after |
| B6 | **The ee's extra resonance: its cause** | candidates tested one at a time: a notch from the room (it would sit at one frequency in every sound); the tube in 3D against 1D with side branches (Step 3g's open gap); side branches as closed tubes beside the larynx (piriform fossae) and under the tongue | each candidate kept or ruled out on his clip; any anatomy it needs goes to Da Boss |
| W | **The wide tube** (added 12-29 after B6) | each section's round cross modes, matched at every change of width: the tube right at any width | off = bit-identical; textbook steps; mouth 35's ee's against the 3D solve |
| B7 | **The audit again** | every test of the engine audit on the new engine: the real folds, every sound on one anatomy, the wide tube on | |

How the split tube works (B3): the method the engine already uses (Sondhi & Schroeter's hybrid: the folds in time,
the tube solved exactly by the calculator and met through its reflection kernels) extended as Sondhi and Schroeter
extended it for fricatives. The tube is cut at each narrowing; each piece between two cuts is solved exactly by the
calculator as a two-port (its four scattering kernels, and what each end sends to the microphone); each narrowing is
solved in time like the glottis.

## Progress

**B1 (12-28):** the paths are in the new engine (`scripts/onemouth/build_engine.py`, `run_split`: `dxu` the whole
fold's rest gap, `dxp` its back end's, tapering to nothing at the front; `sfac` the stiffness; `ps_t` the push). Held
still, the new engine is the old one bit for bit: kernels, flow, fold state and sound identical on mouth 35's iː 14,
warm and from rest (`analysis/onemouth/build_b1_identity.json`).

**B1's test, his fade (12-28):** as his voice dies after the t's, his tone rounds off (H1−H2 up 2-9 dB, Step 6.3);
held still, the engine's sharpens (the audit). Mouth 35's iː 14 from rest as the audit's best start and fade (push
rising over 40 ms; stiffness ×2 at the start, fading over 25 ms, and rising to ×2 over the fall), the rest gap
opening linearly over the fall, read by Step 1's pipeline with his background and Step 6.3's rules
(`build_checks.py b1_fade`, `analysis/onemouth/build_b1_fade.json`, `build_b1_fade2.json`):

| The folds over the fade | H1−H2, before → last | Last frame | Fall | Pitch |
|---|---|---|---|---|
| **His** | **rises 2-9 dB** | −24 to −27 dB | 1.3 dB/cycle | holds or rises |
| held still (fall 160 / 240 ms) | −5.7 / −3.6 dB | −24.2 / −20.4 dB | 0.9 / 0.75 | rises 4 % / 1 % |
| whole fold +0.1 / +0.2 / +0.4 mm (160 ms) | −4.2 / −2.8 / 0.0 dB | −26.4 / −26.0 / −28.2 dB | 1.2-1.6 | holds, −4 % |
| back end +0.2 / +0.4 / +0.8 mm (160 ms) | −4.7 / −2.6 / −2.1 dB | −25.0 to −26.7 dB | 1.1-1.4 | holds, −4 % |
| whole fold +0.4 / +0.8 mm (240 ms) | +0.5 / +2.0 dB | −27.4 / −26.9 dB | 2.0 | −7 % / −11 % |
| whole +0.4 and back end +0.8 mm (240 ms) | +2.2 dB | −27.1 dB | 2.0 | −10 % |
| **whole +0.6 and back end +1.2 mm (240 ms)** | **+2.9 dB** | −27.5 dB | 2.3 | −16 % |

- **The folds drawing apart as the voice dies round the tone off, as his do:** the further they part, the more it
  rounds, and with a slower fade it rounds by 2-3 dB, inside his 2-9. Held still, they cannot.
- What it costs: as they part, the voice dies faster (2.0-2.3 dB a cycle against his 1.3) and the pitch sinks
  (the stiffness held at ×2). These are the start-and-fade's own controls (the push's fall, the parting's timing, the
  stiffness), which the game is to set from his clip (B5); this test only asks whether the folds can do it.

**B3, the split tube (12-28), checked against the uncut engine** with the glottis an ideal flow source (a buzz at his
pitch), so the tube is a linear system and the only difference can be the split itself
(`analysis/onemouth/build_b3_linear.json`, mouth 35's iː 14, the sound in seven bands):

| Cut | Worst band vs the uncut tube |
|---|---|
| open cut at 35, at 20, at both | 0.01 / 0.05 / 0.04 dB |
| narrowing at section 35, no kinetic loss (the uncut tube's physics) | 0.01 dB |
| narrowing at 35-36 / 34-36 / 29-30, no kinetic loss | 0.09 / 0.09 / 0.05 dB |
| narrowing at the lips (39), no kinetic loss | 0.38 dB (the piece past it is the radiating opening alone; not needed by his sounds' narrowings) |

With the kinetic loss on, the narrowings differ from the uncut tube by what the old engine lacked: the jet's lost
push damps the resonances whose flow crosses the narrowing (here up to 1.1 dB at 9-15 kHz in an ee, 2.5 dB below 1 kHz
for the narrow lips).

What it took (each found by a check that failed, each fix checked):
- **The pieces' kernels.** A piece's end that is a short run of tube before an opening reflects within 2 samples;
  cut out of a band-limited window such a kernel rings before time zero, and the windowed kernels missed the exact
  response by up to 0.03 (an error of ~20 ohm at the cut, more than the narrowing's own resistance). The kernels are
  now fitted by least squares to the exact response up to fs / 2 (weight 1 below 20 kHz, 0.01 above), their slow
  tails (the walls' and the long pieces' slow modes, out to ~0.8 s) as decaying exponentials found by the matrix
  pencil, and each reflection held under 0.99 above 20 kHz (so the loop stays stable): worst error below 15 kHz now
  about 2e-3.
- **The narrowing's air.** Its springiness had been put at the pieces' ends; that made their reflections near 1 at
  high frequencies, impossible to fit causally and passively. It is now inside the narrowing: a ladder of two
  T-sections per tube section (an inertance each side of a node of air springiness), with the calculator's own
  section physics: the steady friction, the [bun] boundary-layer loss in series and shunt (the engine's sum of
  first-order terms for sqrt(s)), the soft walls at each node (heard, as the calculator hears the mouth's walls), the
  walls' moving volume; the kinetic loss on the way in (Bernoulli into the narrowest; none recovered on the way out).
  The trapezoid rule in its conserving forms (momentum d(LU)/dt, mass d(V(1 + p/rho c^2))/dt), pre-warped at 9 kHz.
  Below 1e-4 cm^2 x size^2 (VTL's minimum area) the narrowing is shut. Backward Euler had cost 1.7 dB at 9-15 kHz;
  sub-steps inside a sample damped the high resonances (rejected).
- Against its own discrete theory (a band-limited noise flow in), the narrowing's flow is right to 0.0-2 %.

**B3, the rest (12-28).**

*A two-port's kernels held passive together.* The hiss's narrowing in ɕ (sections 29-30, between two long pieces)
blew up at 88 kHz: each kernel was held under 0.99 alone, but the back piece's two-port as a whole could still give
out energy (its largest singular value 1.17 above 20 kHz). A two-port's four kernels are now fitted together and
shrunk together wherever the two-port's largest singular value passes 0.99 (`fit_two_port`). Stable; the fit no
worse (worst error below 15 kHz 2e-3 to 4e-3); every check above rerun after the change.

*The hiss against the calculator* (`b3_noise`; his ɕ's template shape on mouth 35's anatomy, the source at its
narrowing's exit, a steady 60 cm³/s in, 1 s): the sound's spectrum against the calculator's for the same source at
the same place, times the source's own spectrum, at its measured strength. Kinetic loss off: within 0.3 dB in every
band from 0.5 to 15 kHz (0.4 dB in half-kHz bands). On: up to 1.7 dB less at 3-4 kHz and 1.0 dB at 9-15 kHz; the
calculator with the kinetic loss linearized about the steady flow (a resistance ρU(1/A²min − 1/A²in) = 45.5 at
the narrowing's entry) agrees with it to 0.3 dB. So the hiss is the calculator's, and the kinetic loss damps it as a
resistance at the narrowing should.

*A closure and its release* (`b3_closure`; the m/p shape on mouth 35's anatomy, the lips (sections 34-36) shutting
over 10 ms at 140 ms, held shut 150 ms, opening over 10 ms; the real folds, voicing and held apart):

| | Velum shut (a p) | Velum as the m's template (an m) |
|---|---|---|
| flow through the lips while shut | 0 | 0 |
| flow at the folds, last 20 ms of the closure | 2.3 cm³/s (from 108) | 101 cm³/s (out through the nose) |
| pressure behind the lips at the closure's end | 99 % of the push, 90 % within 10-14 ms | 24-30 % of the push |
| that pressure over the flow | | 40.2-40.6 (the calculator's nose resistance: 41.9) |
| at the closure | a brief overshoot to 118-149 % of the push (the moving air stopped) | 49-73 % |
| after the release | the flow surges to 2.2× (1.9× apart) within 12-18 ms, then settles | 1.5× |
| sound while shut | 17 dB below the open sound (the walls, and the voice until the mouth fills) | 5-8 dB below (the nose) |

The mouth fills to the lungs' push and the voice stops, a burst of flow follows the release, and the m's air goes
on through the nose at the nose's own resistance (3-4 % below the calculator's: the kernels' accuracy near DC).

*The real folds against the split tube* (`b3_open`; mouth 35's iː 14, warm, moving as in the game). Against the
uncut tube the open cut was off by up to 1.1 dB, though with the glottis an ideal source it had been within 0.01 dB.
**The cause was the old engine itself:** its glottis's reflection kernel (the window and causal cut) misses the
exact one by 1.6-1.7 % across the band; fitted by least squares it misses by 0.07-0.17 %. Given the same fit
(`SplitTube(..., ls=True)`, an option; off, bit for bit the old), the uncut tube moves exactly as the open cut does
(the isolating A/B), and against it:

| Cut (real folds) | Worst band vs the uncut tube with the same fit |
|---|---|
| open cut at 35; at 20 and 35 | 0.17 / 0.20 dB |
| narrowing at 35 / 35-36 / 34-36, no kinetic loss | 0.34 / 0.38 / 0.37 dB |
| the lips (39), no kinetic loss | 1.08 dB |
| **the old engine's fit against least squares (no cut)** | **1.31 dB (2-3 kHz), 0.88 dB (9-15 kHz)** |
| narrowing at 35 / 35-36 / 34-36, **kinetic loss on** | **1.3 / 2.8 / 2.9 dB** (−2.9 dB at 2-3 kHz, +2.2 at 6-9 kHz) |
| the lips (39), kinetic loss on | 5.1 dB (−3.7 dB below 1 kHz, −5.1 at 4-6 kHz) |

Two findings for what comes next (B7):
- **Every mouth the climb scored was scored with the old engine's 1.6 % kernel error**, worth up to 1.3 dB in some
  bands of an ee. The least-squares fit is built; B7 should use it.
- **The kinetic loss matters for the vowels too.** Through an ee's narrowing (mouth 35's is ~0.03 cm²) the air
  loses its jet's push, and the real folds feel it: up to 2.9 dB in the ee's bands. The old engine had no such
  loss anywhere. In B7 every sound has its narrowest place as a narrowing.
- The first and last 5 ms of a record carry the sound's FFT wrap (as the old engine's do; renders keep silence at
  both ends). Inside a record, onsets and stops are exact through an open cut (0.1 % of the steady sound).

*His hiss windows against the engine's source* (`b3_his_hiss`; the calculator, which the split tube's hiss now
matches; mouth 35's anatomy; each window's template shape; Step 6.5's 12 third-octave bands, bound 27):

| Window | The engine's low-pass rule (audit: place, corner, level) | A jet's broad peak (place, peak, width, level) |
|---|---|---|
| ɕ | 415.5 | 175.5 (peak 7.0 kHz) |
| ɕ first / middle / last third | 308.2 / 222.9 / 289.3 | 142.5 / 116.0 / 144.4 |
| p | 191.2 | 144.8 |
| t (1st / 2nd) | 177.5 / 213.6 | 186.7 / 311.0 |

- A jet's broad peak (a jet striking the teeth, Stevens; Shadle) fits his ɕ better than the engine's low-pass rule
  (415 → 176), but **no source passes on the template shapes**: the fits push the peak's sharpness to its bound,
  asking for a resonance the template shapes lack. The shapes are the clip's to decide (the climb), and with the
  shape free the test is too weak to judge (as many unknowns as bands). So the hiss's source and shape are B7's to
  judge, on one anatomy, with every sound's shape free. Both sources are in the engine (`noise_signal`: the rule's
  low-pass, or `kind=("band", f0, Q)`).

B3 is built: the hiss, the closure, the release, the narrowings' own physics, each checked against the calculator or
against physics.

**B2, the folds' shape free (12-28).** `build_engine.fold_shape(T, hc, th_inf, ratio)`: the game's folds with their
shape's numbers free (the medial thickness, the cover's depth, the underside's slope, the body/cover stiffness ratio
with the cover's own stiffness held); each shape's 3D mesh and modes built once (13-16 s) and kept in
`out/onemouth/fold_shapes/`; each mode's sign fixed (the eigensolver's is arbitrary: its largest medial
displacement positive), so a shape built again is the same. The game takes a shape through `STEP8_FOLD_SHAPE`
(unset: its own folds, untouched).
- **cover08's own numbers rebuild the game's folds** (`b2_rebuild`, `analysis/onemouth/build_b2_rebuild.json`): the
  same 40 modes to round-off (frequencies 2e-15, shapes and forces ≤ 2e-13 relative), 17 of them with the other sign
  (the same motion).
- **The shape decides what the folds can make** (`b2_reach`, `analysis/onemouth/build_b2_reach.json`): the engine
  audit's D test (at each sound's middle frame, the source C's ceiling needed, against the folds' flow on C's own tube
  at the same 48 spread fold settings and mouth 35's own, one level free; chi2 in his error bars) once per shape. The
  game's shape (cover08) gives the audit's own numbers back.

| Fold shape | nː | ã | ɐ˞ | ũ | iː 8 | iː 11 | iː 14 | iː 17 | runs voiced |
|---|---|---|---|---|---|---|---|---|---|
| bound (one frame) | 14 | 39 | 40 | 31 | 45 | 33 | 42 | 40 | |
| cover08 (the game's: cover 0.8 mm, body/cover 8, underside 40°, 1 mm thick) | 52 | 117 | 363 | 460 | 367 | 78 | 111 | 301 | 79/389 |
| cover 0.5 mm | 58 | silent | silent | 712 | **263** | 362 | 516 | 599 | 18/389 |
| cover 0.3 mm | 72 | silent | silent | silent | silent | silent | silent | 874 | 3/389 |
| body/cover 20 | 63 | 69 | 877 | 651 | 520 | 110 | 230 | 459 | 55/389 |
| body/cover 4 | 45 | 90 | 530 | 642 | 612 | 79 | **85** | 368 | 78/389 |
| underside 60° | 61 | 58 | **223** | 523 | 667 | **64** | 169 | 402 | 81/389 |
| underside 25° | 46 | silent | silent | 540 | 575 | 95 | 277 | 440 | 24/389 |
| thick 1.5 mm | **37** | **50** | 263 | 582 | 457 | 80 | 109 | 362 | 68/389 |
| thin 0.7 mm | 38 | 59 | 293 | 616 | 471 | 88 | 152 | **247** | 75/389 |

  (Bold: each sound's best shape. "silent": none of the 49 settings voiced.)
- **The shape moves each sound's best by up to 3×,** and how often the folds voice at all from 3 to 81 runs in 389.
  A thinner cover voices far less often.
- **No one shape is best for every sound,** and on these spread settings (unrefined, one level free) none is inside
  any sound's bound. The audit's refined numbers for cover08 (D: nː 4.6 … iː 17 254.9) came from fitting the fold
  settings with a tilt free as well; B7 does that with the shape's four numbers free too. Which shape is his is his
  clip's to say, on one shape for every sound.

**B4, curved movement (12-28).** The game's movement gets three more moves (`step8_move.MOVES`): `bends` (an arch,
4s(1−s), per width region and the velum), `sbends` (an S per region and the velum, its turns at the same height) and
`push_bend` (an arch in the log push), each added to the straight line, nothing at the sound's ends. The moving tube
(`step8_moving_render.MovingTube`) and both renders follow the same path. In the new engine each narrowing's widths
can be exact at every sample (`exact_areas`: the shape's own on a 257-point grid of the movement's progress) instead
of blended between the 9 key shapes. Checks (`b4_check`, `analysis/onemouth/build_b4.json`, mouth 35's iː 14):
- a straight path is the old one bit for bit (every frame's shape and push, the tube's key shapes), and so is a path
  with every curve present at zero; the old engine's identity check passes after the change;
- a curved path (the narrowing's regions closing by an arch of −1 in log width, the push arching +0.2) is exactly on
  the curve at mid-sound, and so are the key shapes;
- along that path the narrowing (sections 34-36, closing from 0.034 to 0.011 cm²) blended between the key shapes is
  off by up to 4.5 % in area; exact, it is within 5e-5 of the shape built at that point; the sound moves by ≤ 0.15 dB
  (9-15 kHz), less elsewhere.

**B5, the game makes starts and fades (12-28).** `build_game.judge(sv, ctl)`: a stretch is rendered from silence
(the new engine, cold folds, nothing settled beforehand) through its voice's start, the stretch and its fade, its
controls the mouth's (`build_game.CTL0`: when the push starts against his voiced run's start, its rise; when it
falls and how fast; the stiffness at the start and over the fall; the folds parting over the fall, the whole fold
and its back end). The render is read as his clip was (Step 1's pipeline, his background added, two seeds), his
frames scored against the render's own frames (one level fitted; the middles, and the edges within 20 ms of the
stretch's ends), and Step 6.3's start and stop measures taken from the render's own voiced run.
Checks (`b5_check`, `analysis/onemouth/build_b5.json`, mouth 35's rung-2 point, a 24-point grid of the start and
fade controls, the stiffness held):

| ee | Bound | Old forecast (middle, edges) | Old render, already voicing | From silence, best (middle, edges) |
|---|---|---|---|---|
| iː 11 | 223 | 820 (308, 513) | 848 (324, 525) | 805 (278, 527) |
| iː 14 | 381 | 3423 (1541, 1882) | 3319 (1518, 1801) | 3109 (1515, 1594) |
| iː 17 | 517 | 3719 (2263, 1455) | 3703 (2222, 1481) | 3735 (2325, 1410) |

- **The middles agree with the old forecast** (within 3-10 %), as they must: B5 changes only the ends.
- **The voice now starts when his does,** within 3-10 ms of his voiced run's start (the push must start 35-45 ms
  before it: the folds take that long to start). The first trial, its push starting 4 ms before, voiced 31 ms late
  and scored 9329: a single fitted level spreads a late start over every frame.
- **The edges move a little** (iː 14 −15 %, iː 17 −3 %, iː 11 +3 %). Mouth 35's sounds are far outside their bounds in
  the middles too, so the ends are not yet what decides.
- **The clip asks the fade for what these controls did not do.** His pitch rises or holds into the fade (iː 14: 350 →
  368 Hz) and his H1−H2 rises (18.6 → 21.1, 11.8 → 21.4 dB); with the stiffness held, the render's pitch falls 20-25 %
  and its H1−H2 falls. B1's fade test found the parting folds raise H1−H2 (+2.9 dB over 240 ms); here the grid held
  the stiffness and parted the folds by at most 0.04 cm over 30-60 ms. The game sets these controls from his clip.

**B6, the ee's extra resonance: its cause (12-28).** The audit's C2 found the ee's need an extra resonance the tube
does not make (iː 8: a narrow zero at 2.80 kHz and pole at 3.12 kHz; iː 14: a broad pole at 4.75 kHz, a zero at
7.1 kHz). Each candidate tested on its own:
- **The room: ruled out as the 1st ee's pair.** *Without a mouth* (`b6_room`, `analysis/onemouth/build_b6_room.json`):
  each of his cycles' harmonics against its two neighbours, binned by frequency, in every third cycle (no two
  overlapping). There is a narrow trough near 2.78-2.83 kHz in sounds whose tubes differ (ã and ũ −8.0 ± 1.8 dB,
  ɐ˞ and ɹ −10.0 ± 3.6, the later ee's −4.3 ± 1.5; a few harmonics each), and none clear in his hiss. *On the mouth*
  (`b6_pair`, `build_b6_pair.json`): the 1st ee's pair fixed in every other sound's C2 fit (the tube and source
  refitted), against the same moved 10 % down and up. A room's notch would help every sound at its own frequency.
  It does not: the pair makes iː 14 worse by 89, the ɐ˞ by 54 and iː 11 by 11; its notch alone helps no sound by more
  than 5 and makes iː 14 worse by 103; the moved controls do as well or better. Most of the 1st ee's own gain (−205)
  is the pole at 3.12 kHz; the notch alone gives −41.
- **Closed tubes (`b6_closed`, `build_b6_closed.json`): one helps two ee's, but not on one anatomy.** One dead-end
  tube (area and length free) beside the larynx (section 4) or under the tongue (section 34), in each sound's C2 fit:

| Sound | Without | Beside the larynx | Under the tongue | Free pair |
|---|---|---|---|---|
| iː 8 | 563.9 | 549.4 | 542.1 | 355.1 |
| iː 11 | 67.6 | **37.7** | 64.2 | 35.6 |
| iː 14 | 289.3 | 271.9 | 248.5 | 175.5 |
| iː 17 | 676.8 | 555.2 | 638.5 | 454.8 |
| ɐ˞ | 196.0 | 182.3 | 171.4 | 174.6 |
| ũ | 143.3 | 137.2 | 143.2 | 125.3 |
| ã | 108.1 | 107.9 | 105.2 | 74.2 |

  Beside the larynx it does what the free pair did on iː 11 (with 2 unknowns, not 4) and takes 18 % off iː 17, but
  hardly helps iː 8 or iː 14 (the two that needed the pair most), and each sound wants a different tube (its quarter
  wave anywhere from 2.8 to 6.1 kHz): not one anatomy.
- **The tube in 3D (`build_3d.py`, `build_b6_3d.json`): the game's tube is not right at the widths the climb found.**
  Our 3D solver (Step 3g's equations; an unstructured gmsh mesh of true cylinders, real step faces, solved directly at
  every frequency) was first checked on textbook tubes: a uniform tube gives the 1D answer; a wide tube into a narrow
  one gives the 1D answer with the narrow tube lengthened by the textbook end correction (5300 against 5268 Hz).
  (A modal solve, as Step 3g used, was 1-2.5 % high here: its modes cannot open at the lips. Not used.) Then mouth
  35's own ee tubes, the same widths in 3D (its pharynx is 7.2-7.8 cm², about 31 mm across if round):

| Tube | 3D form | Resonances, 1D (Hz) | Resonances, 3D (Hz) |
|---|---|---|---|
| iː 14, mouth 35 | straight, round | 3150, 3650, 4200, 6550, 7500 | 2950, 3550, 4050, 6350, 7150 |
| | the same, mesh 3.4× finer | | 2900, 3500, 4000, 6300, 7100 |
| | straight, 2:1 wide | | 2950, 3500, 4000, 6300, 7050 |
| | flat floor (steps on top), round | | 2850, 3500, 3950, 6150, 6700; an extra dip at 7250 |
| iː 8, mouth 35 | straight, round | 3100, 4000, 4200, 6400, 7550 | 2900, 3850, 4050, 6150, 7050 |
| | flat floor, round | | 2800, 3800, 3950, 5950, 6400; an extra dip at 7300 |
| iː 14, the C2 fit (19 cm²) | flat floor, 2:1 wide | 3100, 3850, 4100, 6450, 7750 | 2700, 3300, 3750, 5750, 6200, 6450, 7200 |

  - **Every resonance above 2.5 kHz is 4-8 % lower in 3D** (6-15 % with the steps on one side), 6-14 dB rms over the
    band. The cause is the near field at the steps: his sections are 3 mm long and 10-15 mm in radius, and their widths
    jump 2-3× between neighbours. The plane-wave tube (the calculator's, so the engine's) has no near field. Step 3g
    found 1D right at the template's widths (at most 0.46 cm²); the climb took his ee's 15× wider.
  - **The textbook end corrections overshoot** (2800 against 3D's 2950 Hz: they are for one step between long tubes,
    and his are 3 mm apart), so there is no cheap fix.
  - **With the steps on one side, cross modes add pairs at 6-8 kHz.** None comes near the 1st ee's 2.80/3.12 kHz pair.
  - So **the ee's extra resonance is not explained**, and the game's tube places the ee's upper resonances 4-8 % too
    high at the widths its climb chose. Every fit on those tubes paid for that error somewhere: in its shape, its
    source, or a free pair.


**The wide tube (Da Boss 12-29: "Build the wide tube").** B6's 3D solve found the game's tube places the ee's upper
resonances 4-8 % too high at the widths the climb chose: the plane-wave tube has no near field at its steps. The wide
tube puts the near field into the calculator, so the engine follows (its kernels and its sound come from the
calculator). An option like the others: off, the engine is the old one bit for bit.

- **What it is** (`prince_voice/onemouth/multimodal.py`; `calc.py`, `Pipe.modes`, the solver's modal nodes, lines and
  steps): each section of the main tube carries, besides the plane wave, its round cross modes (the air moving across
  the tube; below their cutoffs, 10 kHz and up at his widths, they die away within a few mm of each step). At each
  change of width the pressure is matched over the narrower face and the flow through it, the rest of the wider face a
  wall (mode matching: Pagneux, Amir & Kergomard 1996), solved with reflection matrices so that the dying modes stay
  exact. The widest section carries N modes, the others in proportion to their radius. The plane wave keeps every loss
  and wall exactly as before; the nose and the pockets join on the plane wave; the folds' end and the lips meet the
  cross modes with a wall (both narrow there); the breath noise's source inside the tube lets them pass; a cut (the
  split tube) stops them, its pieces apart (a cut where a wide section steps into a narrow one sits on the narrow face).
- **The switch:** `STEP8_WIDE_MODES` (default 1, the plane tube); `identify.build_tract` gives the main tube that many
  modes. Checks: `scripts/onemouth/build_wide.py` (w0-w5), `analysis/onemouth/build_wide.json`.

| Check | Result |
|---|---|
| **Off**: the previous commit (checked out apart) against the new code, one script: 4 sounds; the calculator, the hybrid kernels, the split tube uncut and cut twice | **bit-identical** (with Python's hash seed fixed: free, the breath noise's sound differs by 6e-14 between any two runs of the old code too, an old wobble in the order its outlets are summed) |
| Off, through the game: mouth 35's ee's rendered and judged at B5's best | 3109.0, 805.1, 3734.9: B5's exactly |
| A uniform tube with a nose, a pocket and a source: the wide tube against the plain one | 3e-14 (no step, so no cross mode is stirred) |
| A stepped tube: the calculator's wide tube against the stand-alone one (`multimodal.Chain`) | 3-7e-12 |
| A source inside the wide tube: the tube's own response | unchanged (≤ 2e-14) |
| One step between long tubes against the textbook end correction | 15 → 2 mm: 5123 / 5264 Hz, the textbook's 5123 / 5264 (8 modes and up); 10 → 5 mm: 1536 against 1535 Hz |

  Mouth 35's ee tubes against the 3D solve (B6's, straight and round; the 3D runs' grid is 50 Hz):

| Tube | 1D, plain (Hz) | Wide tube, 8 modes | 16 modes | 3D | 3D, mesh 3.4× finer | 3D, finest (146k nodes) |
|---|---|---|---|---|---|---|
| iː 14, mouth 35 | 3150, 3650, 4200, 6550, 7500 | 2900, 3550, 4050, 6250, 7050 | **2900, 3500, 4000, 6250, 7050** | 2950, 3550, 4050, 6350, 7150 | 2900, 3500, 4000, 6300, 7100 | **2900, 3500, 4000, 6250, 7050** |
| iː 8, mouth 35 | 3100, 4000, 4200, 6400, 7550 | 2850, 3850, 4000, 6050, 6900 | 2850, 3850, 4000, 6050, 6900 | 2900, 3850, 4050, 6150, 7050 | | |
| iː 14, the C2 fit (19 cm²) | 3100, 3850, 4100, 6450, 7750 | 2750, 3400, 3850, 6100, 6800 | 2750, 3400, 3800, 6050, 6800 | 2800, 3450, 3850, 6150, 6950 | | |

  - **The wide tube lands on the 3D answer, and the 3D converges onto it:** as its mesh is refined (39k → 50k → 146k
    nodes) the 3D's resonances move down 50-100 Hz, onto the wide tube's at 16 modes exactly (to the 3D runs' 50 Hz
    grid). The plain tube is 150-450 Hz off. Against the finest mesh, the spectrum's rms error over 0-8 kHz is 7.0 dB
    for the plain tube, 0.9 dB for the wide one at 8 modes, 1.0 dB at 16.
  - **In his real tube** (the nose, pockets, losses and walls in; the climb's middle shape of each stretch):

| ee | Resonances above 1.5 kHz, plain tube (Hz) | Wide tube, 12 modes | 12 → 16 modes |
|---|---|---|---|
| iː 14 | 1938, 3248, 4207, 5055 | 1902, 2989, 4004, 5036 | ≤ 0.2 % |
| iː 8 | 2001, 3210, 4185, 5106 | 1955, 2911, 3945, 5110 | ≤ 0.4 % |
| iː 11 | 1671, 3258, 3616, 3896 | 1643, 3140, 3653 (the 3896 gone) | ≤ 0.1 % |
| iː 17 | 1824, 3254, 4126, 4870 | 1792, 3166, 3976, 4415 (new), 4820 | ≤ 0.1 % |

  - **Mouth 35's shapes do worse on it** (its shapes not re-solved, rendered and judged at B5's best start and fade):
    iː 14 3109 → 4657, iː 11 805 → 1283, iː 17 3735 → 4652. Expected: those shapes were solved on the plain tube, which
    put the resonances where his clip has them through the wrong physics. Re-solving them is B7's.
  - **Cost:** the calculator 0.04 → 0.3 s per 1000 frequencies at 12 modes; a stretch's render 7-14 → 25-44 s.
  - **What it leaves out:** steps off the axis (his tube bends and its floor is flat: B6's flat-floor 3D found 6-15 %
    lower resonances still, and cross-mode dips at 6-8 kHz); losses on the cross modes (they die away inside his band,
    so there is little to lose). The ee's extra 2.80 / 3.12 kHz pair is still not explained by the tube.
  - **For B7: 12 modes** (16 moves his resonances at most 0.4 % more).

**B7, the audit again (started 12-29).** First, the audit's C2 like for like (each voiced sound's tube free at mouth
35's size and length, curves in every region, a smooth source; then one free resonance pair), with the wide tube on
at 12 modes (`build_b7.py c2`; `analysis/onemouth/step8_engine_audit_sized_{st}_1_wide12.json`). Then the real
folds (D) with the fold shape free, the side pockets (C3) if the ee's still need the pair, the hiss (E) through the
new engine's narrowings, and every sound on one anatomy.

*Sealed before the run (12-29, 02:20 UTC), C2 without a pair (the plain tube's / bound → predicted):* ã 108 / 221 →
~100, passes; ũ 143 / 147 → ~130, passes; iː 11 68 / 122 → passes; **iː 14 289 / 271 → ~240, passes** (its fit no
longer pays for the plain tube's 4-8 % error); **iː 8 564 / 377 → ~450, still fails** and **iː 17 677 / 428 →
~550, still fails** (their extra 2.80 / 3.12 kHz pair is not the tube's, B6); ɐ˞ 196 / 122 → ~190, fails (it is not
wide). With one pair: every ee passes but iː 17 (~420, at its bound); the ɐ˞ still fails.

**B7's C2 with the wide tube: the results (12-29, all 7 sounds; the game's 40 steps, 12 modes).** Each sound's tube
free at mouth 35's size and length, curves in every region, a smooth source; then one free resonance pair.

| Sound | Plain tube | Wide tube | Sealed | Plain, one pair | Wide, one pair | Bound | Verdict |
|---|---|---|---|---|---|---|---|
| ũ | 143.3 | **84.7** | ~130, passes | 125.3 | 78.0 | 147 | passes, better than sealed |
| ã | 108.1 | 115.2 | ~100, passes | 74.2 | 80.9 | 221 | passes, as sealed |
| iː 11 | 67.6 | 64.0 | passes | 35.6 | 45.4 | 122 | passes, as sealed |
| iː 14 | 289.3 | **473.8** | ~240, passes | 175.5 | 236.3 | 271 | **fails: the seal was wrong** |
| iː 8 | 563.9 | **798.6** | ~450, fails | 355.1 | 381.1 | 377 | fails, far worse than sealed |
| iː 17 | 676.8 | 715.9 | ~550, fails | 454.8 | 573.1 | 428 | fails, worse than sealed |
| ɐ˞ | 196.0 | 220.2 | ~190, fails | 174.6 | 187.0 | 122 | fails, as sealed |

- **The wide tube helps the ũ, leaves the ã and the 2nd ee alone, and makes the other ee's worse.** The seal
  expected the ee's to improve, since the plain tube's resonances were 4-8 % too high there. They got worse.
- With one pair, the seal said every ee passes but iː 17. iː 14 and 11 pass; iː 8 is at its bound (381 / 377); iː 17
  fails (573 / 428).
- Each run took 0.4-6.7 hours (iː 8 the longest), against 4-43 minutes on the plain tube.
- **What it means.** The plain tube's ee fits were partly paid for by its missing physics: at those widths, a tube
  with no near field at its steps rings 4-8 % high, and the fits used that. With the physics right (checked against
  3D, B6 and the wide tube's checks), the same class of tubes cannot make iː 14, 8 or 17 at mouth 35's size. The
  ee's extra resonance is still unexplained.
- **Carried starts** (below) test whether this is the search. On iː 14 the carried start reached 423.2, not 474, so
  part of it is. But the wide stepped tube cannot remake the plain fit's own sound (it misses it by 149), so most of
  it is the tube.

**Where the free pair sits.** The 1st ee (iː 8) puts its pair in the same place on both tubes: a narrow dip at
2.80-2.83 kHz (70-140 Hz wide) and a peak at 3.09-3.12 kHz. That is a side branch's mark (the dip at the branch's
own resonance, the peak just above). The other sounds' pairs move about between the tubes (iː 14: 4.7-7.1 kHz;
iː 17: 5.3-6.3 kHz), so they are less sure.

**C3 on the wide tube** (`step8_engine_audit.py branches2 8 _wide12`, the wide tube on): the audit's two real
neck-and-cavity pockets (sections 4 and 34, 31 or 28), started tuned to the pair's dip, on iː 8's wide C2 fit.
*Sealed before it runs (12-29, 11:17 UTC):* no better than on the plain tube. iː 8 stays above ~700 (from 798.6;
the free pair reached 381), its pockets pushed out of the band or grown to a size no rabbit has.

**C3b, closed side tubes** (`build_b7.py sidetubes 8`, the wide tube on): the audit's open candidate. One closed
tube (a dead-end side passage: its area and length free) above the larynx (section 4), mid-mouth (20) or under the
front of the tongue (34), on iː 8's wide C2 fit, started at the dip by the quarter-wave rule. Checked first: with no
side tube the sound is the old one exactly. A thin side tube does little here: the main tube's soft walls damp its
ring (0.01-0.05 cm²: a dip of only 0.5-4 dB), and a 0.2 cm² one rings where the rule says (-24 dB at 2.83 kHz above
the larynx). *Sealed before it runs (12-29, 13:49 UTC):* no better than the pockets by more than about 100. iː 8
stays above ~600 at every host (the free pair: 381).

**Is the dip shared by every sound?** iː 8's dip-and-peak (2.8 / 3.1 kHz) shows faintly in the others' leftover
misfit too. On the wide tube's C2 fits, the model sits above his clip at 2.6-2.8 kHz (iː 8 +2.4 error bars,
iː 17 +1.5, ɐ˞ +1.6, iː 11 +1.6, ã +1.1, a few harmonics each) and below it at 3.0-3.1 kHz (iː 8 −2.4, ɐ˞ −2.5).
A feature at a fixed frequency in every sound would be the recording chain (the microphone or the codec; the room's
ripple is too fine for a dip 70-140 Hz wide) or a part of him that does not move between sounds (something beside
the larynx or in the nose). **The test** (`build_b7.py shared_pair`): one dip-and-peak, the same for all 7 sounds,
each tube held at its wide C2 fit, each sound's smooth source and level refitted (linear). It is compared with each
sound's own pair on the same held tubes. *Sealed before it runs (12-29, 16:10 UTC):* the shared pair lands at
2.7-2.9 kHz and recovers at least half of what the sounds' own pairs recover, summed over the 7.
- **Result (12-29, 16:11 UTC; `analysis/onemouth/build_b7_shared_pair_wide12.json`). The seal fails.** On the held
  tubes, each sound's own pair: the ã at 2736 / 2549 Hz, iː 11 at 2726 / 2689, iː 8 at 2833 / 2994, the ɐ˞ at
  2922 / 2975, the ũ at 3717 / 3668, iː 14 at 7018 / 2840 (a broad peak), iː 17 at 5540 / 5405. Four of the seven
  dips are at 2.73-2.92 kHz. But **one shared pair** lands at 5.56 / 5.31 kHz, pulled by iː 14 and iː 17, and
  recovers 36 % of the own pairs' gain (2472.1 → 2310.4, against 2027.2).
- **Held at 2.5-3.3 kHz,** the shared pair lands at 2920 / 2980 Hz. It helps iː 8 (798.2 → 681.4) and the ɐ˞
  (220.2 → 193.9), makes the ã worse (115.2 → 126.5), and leaves the rest within 8. Fitted on the four sounds whose own dip is near
  2.8 kHz, it makes the ã and iː 11 worse.
- **So the dip is not one fixed feature in every sound.** The microphone, the codec and any part of him that does
  not move are unlikely. It belongs mainly to iː 8 (and the ɐ˞).

**B7 so far (12-29, 16:12 UTC).**
- **The tube is right now.** The wide tube agrees with the 3D solver within 0.15-1 dB, on his stepped tube and on a
  smooth one; the old tube was 5-7 dB off.
- **With it, three of his four ee's still cannot be made** at mouth 35's size, and are further off than before:
  iː 14 474, iː 8 799, iː 17 716 (bounds 271, 377, 428). The ũ, the ã and iː 11 pass; the ɐ˞ still fails.
- **It is mostly the tube, not the search.** Carried over from the old fits: iː 14 423 on the steps, 566 smooth;
  iː 17 645 smooth.
- **Nothing tried so far makes the ee's extra dip and peak:** real side pockets (iː 8: 728 at best so far), closed
  side tubes (iː 8: 809, first fit), one dip shared by every sound (not shared). A free pair still does it for iː 14
  (236) and nearly for iː 8 (381 / 377).
- **Not yet tried:** his size free on the wide tube (the one-anatomy test); a finer grain for the ee's widths (the
  game has 8 regions per sound, chosen on fakes in Step 7.3; Step 7.3's own rule is that the grain is chosen by
  held-back cycles, and that has not been run on his clip).

**Found during B7 (12-29): the game plays a staircase, where the ledger chose a smooth mouth.**
- Step 4 chose a smooth tube of 160 slices (0.6 mm) for his mouth, because the engine's 40 steps were up to 4.6 error
  bars off a smooth tube (`ONE_MOUTH_DETAIL.md`, "Engine grain"). Since Step 7.2 the game, the ceiling tests and the
  engine's own tube have all been built at the 40 steps (`grain=None`).
- The plain-wave tube hid most of the difference. With the wide tube on, the steps' near field is real physics, so a
  staircase now sounds like a staircase: mouth 35's iː 14 has neighbours 2-13× apart in area, at 13 of its 39 joins.
- Mouth 35's iː 14, its resonances above 1.5 kHz (Hz):

| Tube | Plain tube | Wide tube, 12 modes |
|---|---|---|
| 40 steps (the game's) | 1938, 3248, 4207, 5055 | 1902, 2989, 4004, 5036 |
| smooth, 80 slices | 1936, 3304, 4461, 5098 | 1906, 3101, 4321, 5083 |
| smooth, 160 slices (the ledger's) | 1936, 3303, 4443, 5094 | 1911, 3124, 4321, 5082 |
| smooth, 320 slices | 1937, 3303, 4442, 5098 | 1913, 3143, 4354, 5087 |

- So the staircase moves his third resonance by 240-320 Hz. On the smooth tube the wide tube still matters (its
  second resonance 180 Hz lower).
- **The wide tube on a smooth wall, against 3D** (`build_3d.py loft_one`: the 160 x 2 slices' profile as a smooth
  cone-walled solid, centred and round, 19,027 nodes):
  - 3D: 3019, 3622, 4377, 6440, 7245 Hz.
  - The plain tube: 3170, 3673, 4428, 6641, 7597 Hz; 5.1 dB rms off.
  - The wide tube, 8 modes: 3019, 3622, 4377, 6491, 7245 Hz; 0.35 dB rms. 12 modes: 0.69 dB rms.
  - The finest mesh (140,265 nodes, 4279 s): 3D 3019, 3622, 4327, 6440, 7245 Hz. The plain tube is 5.5 dB rms off; the
    wide tube at 4 modes 2.1, at 8 modes 0.8, **at 12 modes 0.15 dB rms, every resonance the same** (on the 50 Hz
    grid), 16 modes 0.27. So 12 modes is right on a smooth wall too.
- **A switch** (`STEP8_GRAIN`, default none = the 40 steps, the game as before bit for bit; 4 = the ledger's 160
  slices) sets the grain everywhere the game and its engine build the tube. The split tube's cuts are still written
  for the 40 steps, and it refuses any other grain.
- **The ceiling test on the smooth tube** (C2 again, the same 7 sounds, 160 slices, 12 modes) runs after the stepped
  one. *Sealed before it runs (12-29, 05:55 UTC):* each sound within 20 % of its stepped wide-tube score, with the
  same passes and fails. Smooth walls give the fit less to work with than sharp steps, so if anything a little worse.
  This is a test only: making the smooth tube the game's is Da Boss's call.
  - **So far (12-29, 12:00 UTC), C2 on the smooth tube** (still / curves / one pair; the steps' wide-tube scores in
    brackets): iː 11 104.2 / 68.7 / 36.9 (100.3 / 64.0 / 45.4); ũ 200.6 / 93.7 / 87.2 (204.4 / 84.7 / 78.0).
    Both within the seal's 20 %, the same passes. Then the ã 170.6 / **97.2** / 79.9 (168.8 / 115.2 / 80.9): better
    than the steps. The ɐ˞ 329.8 / 228.9 / 190.2 (290.2 / 220.2 / 187.0): still fails. The ee's on the smooth tube
    are measured from carried starts (below).
- **A carried start** (`build_b7.py carry`). The ceiling's fits are local, and their starts (mouth 35, the template,
  two spreads) were tuned on the plain tube; on the wide tube the same shapes put the ee's resonances 5-8 % lower,
  so a fit may stop in a worse place than the class can reach. So each sound's best plain-tube fit is carried over:
  first the new tube is asked to make that fit's own sound (its levels as the target), then it is fitted to his clip
  from there, then one free pair as before. This only adds starts, so a ceiling can only come out more accurate.
  The plain fits reproduce their scores exactly (iː 11 67.6, iː 8 563.9).
  *Sealed before it runs (12-29, 07:28 UTC):* carried, the wide tube (stepped and smooth alike) reaches each sound's
  plain-tube curves score within 15 %, or better (iː 14 ≤ ~330, iː 8 ≤ ~650, iː 17 ≤ ~780), and beats the stepped
  wide tube's own C2 on every ee. Then the wide tube's worse ee scores were the search, not the tube.
  - **iː 14, the 40 steps (12-29):** the plain fit's sound remade to 149.1; at that start 469.6 against his clip;
    fitted, **423.2** (C2 473.8; the plain tube's 289.3; bound 271); one pair 272.8 (C2's 236.3). **The seal fails
    here:** carried does beat C2, but stays far from the plain tube's score.
  - **iː 14, the smooth tube (12-29):** the plain fit's sound remade only to 202.7; at that start 615.1; fitted,
    **566.4**. The smooth tube is worse than the steps for iː 14 (423.2), and further still from the plain tube.
  - **iː 17, the smooth tube:** the plain fit's sound remade to 23.7 (nearly exactly); fitted, **644.9**: better
    than the plain tube (676.8) and the steps (715.9), but over its bound (428).

## Da Boss 12-30: "Smooth and finer ee's"

Asked (12-29): "Should I switch the game to the smooth tube and test finer widths for the ee's?" Answered: "Smooth and
finer ee's".

**The switch (done 12-30).**
- The Step 8 game now plays the ledger's smooth mouth (160 slices, Step 4) with the wide tube (12 round modes). The
  defaults are set where every Step 8 script and its pool workers load them (`step8_folds`: `STEP8_GRAIN=4`,
  `STEP8_WIDE_MODES=12`). Step 7's proof scripts do not load it and keep their own world.
- `STEP8_GRAIN=none STEP8_WIDE_MODES=1` gives the old tube bit for bit (checked: iː 11's old C2 fit 67.57650812056741
  both ways; iː 8's to 5 parts in a billion, the tube cache sharing entries for shapes within 1e-12, as before).
- Files named without a tube tag hold the old tube's fits; the audit's writers now refuse to overwrite them with
  another tube's (`step8_engine_audit._old_name_ok`).
- **The consonant cuts on the smooth tube (done 12-30).** Cuts are placed by the template's 40 sections, and the
  smooth tube's 160 equal slices do not line up with them (the sections are 0.19-0.31 cm long).
  - The slices are now split exactly where a cut's sections begin and end (`build_engine._split_at`; a slice cut in
    two keeps its width, walls and losses). So the span is the same stretch of tube, and its slices carry the finer
    widths. `pieces()` also read the area behind a cut by section number; it now uses the cut's own record.
  - Checked: splitting slices at 7 places changes the tube's sound by under 1e-13 dB; two open cuts change nothing
    (1e-13 dB). Every cut's span is exactly its sections' length (e.g. 34-36: 0.725329 cm, 11 slices). On the
    40-step tube the pieces, their records and the walls' sound are unchanged bit for bit (6 cut layouts).
  - Memory: the wide tube keeps every slice's mode matrices at every frequency (about 2.4 MB per frequency on the
    smooth tube). A cut tube's kernels need 2^18 points, and the first try was killed at 12.8 GB. `pieces()` now
    solves the wide tube 512 frequencies at a time.
  - The head's radiation series is sized by the grid's top frequency, so blocks first differed from one solve by up
    to 4e-5 (above 36 kHz). Each block is now sized for the whole grid (`calc.HEAD_W_TOP`), and blocks give exactly
    one solve's numbers. The old tube still makes one solve, bit for bit.
  - A cut split tube (34-36) on the smooth wide tube builds in 401 s at 4.7 GB peak (kernel fit error 0.0012), so at
    most three can be built at once in this machine's 16 GB.

**Finer widths for the ee's** (`scripts/onemouth/build_grain.py`; `analysis/onemouth/build_grain_ee.json`).
Step 7.3's rule, that the clip's own held-back cycles choose the grain, was only ever run on fakes; the game took
8 width regions from it.
- Each ee's middle frames (iː 8, 11, 14, 17) are split into two halves that share no cycle (alternate frames).
- The class is B7's C2 (8 regions with straight and curved paths, a smooth source, mouth 35's size and length
  held), plus K finer width bumps along the tube (K = 0, 12, 16, 24), held through the sound. Each grain holds the
  coarser one exactly, so a finer fit starts where the 8-region fit ended. (Regions of different counts do not
  nest: projecting an 8-region fit onto 12 regions moves its widths by up to 0.37 in log.)
- Fitted on one half, every number as fitted (the level too), it predicts the other half.
- The 8-region fit starts from every C2 fit there is for the sound; the one that fits the fitting half best is kept.
  The held-back half never chooses.
- **The grain kept**, summed over the four ee's: walk up from no bumps, taking a finer grain only when it beats the
  one kept so far by more than 80 on the held-back half (Step 7.3's margin). Then each ee is refitted at that grain
  on all its middle frames, against its bound.
- Checked first: with no bumps the class gives B7's Ceiling numbers (to 1e-13; iː 17 to 8e-10); with bumps at zero,
  the same again. Each frame's tube is solved at its own harmonics only: the same numbers (0 dB difference) at a
  tenth of the time.

**A speed-up for every moving-shape fit (12-30).**
- In B7's fits each frame has its own shape. The tube was solved at every frequency the whole sound needs, then
  read at the frame's few harmonics. Now each frame is solved at its own harmonics alone
  (`step8_ee_audit.TubeFit.tube_db`, `PER_FRAME`), with the head's series sized as for the whole sound.
- Checked on every voiced sound with a fit, on all three tubes (the old plain tube, the 40 steps' wide tube, the
  smooth wide tube): the same misfits to the last digit (largest difference 0.0).
- 2-10× faster (iː 17 on the smooth tube: 9.5 s → 1.1 s per evaluation). The still shape keeps its one solve.

*Sealed before it runs (12-30, 02:08 UTC):*
- The held-back cycles keep finer widths than the game's 8 regions (12 or 16 bumps).
- At that grain, on all middle frames on the smooth wide tube: iː 11 still passes; iː 14 passes (below 271);
  iː 8 and iː 17 improve but still fail (above 377 and 428). iː 8's narrow dip at 2.8 kHz is not a width's work.

**Finer widths for the ee's: the held-back cycles' choice (12-30, 04:11 UTC).** On the smooth wide tube.

| Sound | Frames (fit / held) | Values (fit / held) | 8 regions | + 12 bumps | + 16 bumps | + 24 bumps |
|---|---|---|---|---|---|---|
| iː 8 | 7 / 7 | 147 / 156 | 282.8 / 367.0 | 246.8 / 338.7 | 238.7 / 331.2 | 245.4 / 335.4 |
| iː 11 | 3 / 2 | 51 / 32 | 17.2 / 60.9 | 10.1 / 66.2 | 9.8 / 66.6 | 10.5 / 63.7 |
| iː 14 | 5 / 5 | 107 / 103 | 273.2 / 304.6 | 243.0 / 290.3 | 243.5 / 289.8 | 248.3 / 286.7 |
| iː 17 | 9 / 9 | 175 / 174 | 286.3 / 325.3 | 270.6 / 300.1 | 248.2 / 284.3 | 244.7 / 282.4 |
| **Sum** | | 480 / 465 | 859.5 / **1057.8** | 770.5 / **995.3** | 740.2 / **971.9** | 748.9 / **968.2** |

(Each cell: fitting half / held back. Unknowns: 39, 51, 55, 63.)

- **Kept: 8 regions + 16 bumps.** 12 bumps beat 8 regions by 62.5 on the held-back halves (short of 80); 16 beat it
  by 85.9; 24 beats 16 by only 3.7. As sealed ("12 or 16 bumps").
- **It is a narrow call.** 16 clears the margin by 6. The fits are not fully settled: 24 bumps fit the fitting half
  worse than 16 on three of the four ee's, though they hold 16 exactly. The margin, 80, was set for about 1041
  held-back values (the whole clip); for these 465 the chance spread is about two thirds as large, and by that
  measure 12 bumps would also pass. The ranking (8 < 12 < 16 ≈ 24) is clear; where exactly to stop is not.
- **The finer widths help three ee's a little** (iː 8 by 36, iː 14 by 15, iː 17 by 41 on the held-back halves) and
  not the smallest one (iː 11, 2 held-back frames). The fitting halves stay far above their values (iː 14: 243 on 107
  values with 55 unknowns): the widths are not what these sounds lack.
- The 8-region starts: for iː 8 and iː 17 the old tube's C2 fit, refitted on the smooth wide tube, fitted their
  fitting halves best; for iː 14 the carried fit; for iː 11 the smooth C2.
- **Each ee refitted with 16 bumps on all its middle frames** (from its fitting-half fit; 12-30, 04:34 UTC):

| Sound | Old tube's C2 | 40 steps' wide C2 | Smooth, 8 regions (earlier) | **Smooth, 16 bumps** | Bound | Sealed | Verdict |
|---|---|---|---|---|---|---|---|
| iː 8 | 563.9 | 798.6 | (lost in the restart) | **488.7** | 377 | improves, fails | as sealed |
| iː 11 | 67.6 | 64.0 | 68.7 | **50.6** | 122 | passes | as sealed |
| iː 14 | 289.3 | 473.8 | 566.4 (carried) | **352.4** | 271 | passes | **fails: the seal was wrong** |
| iː 17 | 676.8 | 715.9 | 644.9 (carried) | **511.8** | 428 | improves, fails | as sealed |

  - Three of his four ee's still cannot be made one at a time, even with finer widths, on the right tube.
  - These are the best fits of the ee's on the smooth wide tube so far. But the gain over the earlier fits mixes two
    things: the finer widths and a better start (the old tube's fit refitted on the new tube). The held-back test is
    the like-for-like comparison of the widths, and it gave them 36, 15 and 41 on iː 8, 14 and 17.
  - Where the misfit sits: iː 8, still around its 2.8-3.1 kHz dip and peak (2.5-3.5 kHz: 183 of 489; as sealed, the
    widths do not make it); iː 14 and iː 17, above 4 kHz (4-9 kHz: 249 of 352 and 254 of 512).

**Next in B7: every voiced sound on one anatomy, his size free** (`build_b7.py joint`;
`analysis/onemouth/build_b7_joint_g4_ee16.json`). This is the test the C2 rounds left open.
- The tube: the smooth wide tube. The four ee's carry the 16 bumps the held-back cycles kept; the other sounds
  carry the game's 8 regions.
- The anatomy is one set for all 11 voiced sounds (nː, ã, n, ɐ˞, m, ũ, n, and the four iː), and all of it is free:
  size, length, walls, nose, sinus, mic tilt. Each sound keeps its own shape path and smooth source.
- Each sound starts from whichever of its fits is best on this tube. The n's and the m have never been fitted and
  start from the template, still. The shared eight start from mouth 35's or the mean or median of the fits' own,
  whichever the sounds fit best.
- Up to 150 steps.

*Sealed before it runs (12-30, 04:14 UTC):*
- One anatomy fails his clip overall (above 1602 over 1441 values).
- The ã, the ũ and iː 11 pass; the ɐ˞, iː 8, iː 14 and iː 17 fail. The n's and the m (16-50 values each, 33
  numbers of their own) pass.
- His size ends within ×0.8-1.5 of mouth 35's.

**Every voiced sound on one anatomy: the result (12-30, 06:07 UTC; 86 steps, settled).**

| Sound | Values | One anatomy | Bound | Alone (best so far, mouth 35's size) | Sealed | Verdict |
|---|---|---|---|---|---|---|
| nː | 50 | 57.6 | 80.0 | (never fitted) | passes | passes |
| ã | 166 | 243.7 | 220.7 | 97.2 | passes | **fails: the seal was wrong** |
| n | 45 | 126.1 | 73.5 | (never fitted) | passes | **fails: the seal was wrong** |
| ɐ˞ | 83 | 266.1 | 121.7 | 228.9 | fails | fails |
| m | 32 | 46.4 | 56.0 | (never fitted) | passes | passes |
| ũ | 104 | 129.2 | 147.3 | 93.7 | passes | passes |
| n | 16 | 53.3 | 33.0 | (never fitted) | passes | **fails: the seal was wrong** |
| iː 8 | 303 | 527.8 | 376.9 | 488.7 | fails | fails |
| iː 11 | 83 | 117.0 | 121.7 | 50.6 | passes | passes |
| iː 14 | 210 | 423.9 | 271.5 | 352.4 | fails | fails |
| iː 17 | 349 | 668.6 | 428.3 | 511.8 | fails | fails |
| **All** | 1441 | **2659.6** | 1602.1 | | fails | fails |

- One anatomy fails his clip, as sealed: 7 of 11 voiced sounds fail.
- Sharing one set of walls, nose, sinus and mic tilt costs the ã 147 and the ee's 36-157 each over their own fits.
- **His size stayed at ×0.99 of mouth 35's** (length +12 %), within the sealed ×0.8-1.5. But that is where it
  started: every sound's shape was fitted at mouth 35's size, and a local search from there does not travel far.
  The single-sound fits on the old tube found much better fits at ×1.1-3 (iː 8 444 at ×2.9, against 564; the ũ 73
  at ×2.9, against 143). **So this does not yet show that one anatomy fails at every size.** Next: the same test at
  a row of fixed sizes, each sound's shape refitted at each one (a size profile, as Step 7.4 ran on fakes).

**His size, profiled** (`build_b7.py joint_profile`; `build_b7_joint_g4_ee16_x{size}.json`). The one-anatomy test
at fixed sizes, every other number refitted at each one, walked out from the free fit (×0.99) in steps of ×1.15:
up to ×1.15, 1.32, 1.52, 1.75, 2.01, 2.31, 2.66 and 3.06, and down to ×0.87, 0.76 and 0.66 of mouth 35's.
- Each size starts from the fit at the size before, made the same tube in cm: the length set back by the step, every
  width and the nose's areas by twice it, the sinus's volume by three times it (log), the velum's opening scaled.
  Every range moves with the size, so the allowed areas and lengths in cm are the same at every size.
- What cannot be set back is real physics. The nose's length, the side pockets and the head grow with him; they have
  no number of their own. A 1.3 % step from the free fit costs 246 before refitting (the step back to its own size
  gives 2660.8, clipped only where three widths sat just inside the old range). So the nose and the pockets pin his
  size sharply, and a ×1.25 step (15759 before refitting) is too far for a local search to follow. Hence ×1.15.
- Up to 60 steps at each size.

*Sealed before it runs (12-30, 06:23 UTC):*
- The misfit is lowest above mouth 35's size, between ×1.15 and ×2.5.
- At its best size one anatomy still fails his clip (above 1602), and iː 8, iː 14 and iː 17 still fail.

**His size, profiled: the result (12-30, 14:58 UTC).** One anatomy at each size (×0.66 to
×3.06 of mouth 35's), every other number refitted; "settled" means the search stopped by itself
within its 60 steps (an unsettled size is an upper bound).

| Sound | Bound | ×0.66 | ×0.76 | ×0.87 | ×0.99 | ×1.15 | ×1.32 | ×1.52 | ×1.75 | ×2.01 | ×2.31 | ×2.66 | ×3.06 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| nː | 80 | 44 | 45 | 110 | 58 | 79 | 54 | 77 | 75 | 96 | 165 | 144 | 134 |
| ã | 221 | 265 | 248 | 312 | 244 | 286 | 237 | 277 | 338 | 348 | 383 | 433 | 664 |
| n | 74 | 115 | 120 | 150 | 126 | 102 | 78 | 71 | 114 | 134 | 282 | 237 | 203 |
| ɐ˞ | 122 | 282 | 283 | 343 | 266 | 296 | 236 | 242 | 211 | 313 | 470 | 639 | 1102 |
| m | 56 | 23 | 32 | 53 | 46 | 35 | 13 | 25 | 35 | 19 | 13 | 36 | 138 |
| ũ | 147 | 179 | 156 | 159 | 129 | 130 | 146 | 155 | 178 | 197 | 211 | 183 | 881 |
| n | 33 | 129 | 49 | 64 | 53 | 44 | 22 | 38 | 48 | 24 | 19 | 2 | 77 |
| iː 8 | 377 | 1237 | 793 | 917 | 528 | 495 | 574 | 639 | 553 | 411 | 577 | 1081 | 1422 |
| iː 11 | 122 | 142 | 109 | 185 | 117 | 140 | 88 | 211 | 135 | 94 | 86 | 80 | 208 |
| iː 14 | 272 | 703 | 813 | 979 | 424 | 736 | 729 | 814 | 758 | 729 | 698 | 803 | 792 |
| iː 17 | 428 | 709 | 632 | 927 | 669 | 936 | 1062 | 1218 | 796 | 616 | 823 | 790 | 1127 |
| **All** | 1602 | **3827** | **3280** | **4200** | **2660** | **3279** | **3238** | **3769** | **3242** | **2981** | **3728** | **4428** | **6749** |
| Settled | | no | yes | no | yes | no | yes | no | yes | yes | yes | no | yes |

- **No size fits his clip on one anatomy.** Every size fails (2660 at best, against 1602).
- **Nothing in the walk beats mouth 35's size** (×0.99: 2660). The next best are ×2.01 (2981) and ×0.76 (3280).
  The seal said the lowest would be between ×1.15 and ×2.5: **wrong.**
- At every size the fit keeps the mouth tube itself nearly the same length in cm (×0.87-0.99 of the free fit's).
  His formants pin that. What the size moves is everything that grows with him: the nose's length, the side
  pockets, the head.
- The sounds pull different ways. The n's and the m fit better in a bigger head (the m 46 → 13 at ×1.32; the 2nd n
  passes from ×1.32 up). iː 8 is best at ×2.01 (411). iː 14 is best at ×0.99 (424) and 700-980 everywhere else.
  The ɐ˞ is best at ×1.75 (211).
- **A limit of this walk.** iː 14's 424 at ×0.99 comes from its own searches (the grain test). One ×1.15 step lost it
  (736), and no other size had searches of its own. So the profile says that one anatomy, followed out from mouth
  35's, does no better elsewhere. It does not say that no other size could; that would need each sound's own search
  at each size.
- At its best size one anatomy fails his clip, and iː 8, 14 and 17 fail, as sealed.

**Next in B7: the real folds on the one-anatomy tubes (D7)** (`build_b7.py d7`; `build_b7_d7_g4_ee16.json`).
- The question: can the folds make the source each sound's tube needs at its middle frame, as the engine audit
  (D) asked, now with the fold shape free (B2)?
- The tubes and the needed sources are the one-anatomy fit's (×0.99, the best of the profile). The ee's tubes carry
  their 16 bumps (D7 checked to build the same tube as the fit, to 1e-13 dB).
- One fold shape and fold size for every sound: medial thickness, cover depth, the underside's slope and the
  body/cover stiffness ratio, found by Nelder-Mead from the game's own (r5 cover08), up to 80 shapes. At each shape,
  every sound's push, gap and damping are fitted, with a level and a mic tilt free.
- Each sound is scored on its middle frame against that frame's bound (14-45 by sound).
- Built for it: the folds' kernels on the wide tube are solved in frequency blocks (exactly the same numbers; 5.8 GB
  → 2.2 GB a sound, so four run at once); each worker keeps every sound's kernels.

*Sealed before it runs (12-30, 15:08 UTC):*
- With the shape free, the folds make the source for 4-6 of the 11 voiced sounds within their frame's bound. With
  the game's own shape, 2-3 (the engine audit: 2 of 8).
- The ũ, the ɐ˞, iː 8 and iː 17 still fail.
- The best shape is not cover08.
- *Restarted (12-30, 15:42 UTC; the seal above unchanged).* The first run scored the nː, the n and the ɐ˞
  silent at every shape. Their starting settings were the engine audit's, fitted on folds a quarter the size, or a
  default. Neither voices at the game's fold size, and the fallback tried only 8 spread settings. Now a silent
  sound first tries the other sounds' settings, then 32 spread ones. The nː at the first shape: silent → 0.5 (its
  bound 14).

**Next in B7: his hiss on the one anatomy (E)** (`build_b7.py hiss7`; `build_b7_hiss_g4_ee16.json`).
- *First, his hiss measured finer* (`step6_hiss_fine.py`; `step6_hiss_fine.json`). With each window's shape free,
  Step 6.5's 12 third-octave bands are about as many values as the fit has unknowns, so a fit to them can hardly
  fail. The method is to measure the clip at the finest grain it supports.
  - The estimate: multitaper over each window's own samples (7 tapers, NW 4), in 1/12-octave bands from 0.8 to
    15.5 kHz, merged where the record is too short to resolve them (each band two resolution cells or wider); the
    pause's background subtracted; error bars jackknifed over the tapers, never below the band's time-bandwidth
    limit.
  - Bands kept: the ɕ 38, each third of it 21, the p 18, the t's 27 and 29 (Step 6.5: 12 each).
  - Checked: summed onto Step 6.5's bands it gives Step 6.5's levels back (one offset free): the ɕ chi2 3.9 on 11,
    the t's 2.3 and 3.8, the thirds and the p 7-16.
- *The recording chain's share at those bands* (`step6_hiss_fine_chain.json`, as Step 8a's for the harmonics).
  - The engine-made fake, with noise bursts in his hiss windows (his fine spectrum, envelope and level), through a
    room 15 dB below and AAC 64k and 96k (two channels), 8 seeds. The share is the bias and spread of the chain's
    reading against the clean one, each window's level offset removed.
  - His encoder cut at 15.5 kHz, between those two (64k cuts at 12.46 kHz). Above 0.95 × 12.46 kHz only the 96k is
    his chain.
  - Shares: the p and the t's 0.4-2.3 dB; the ɕ median 2-3 dB. The ɕ's 0.8-1.4 kHz bands get 5-13 dB: the
    preceding iː's reverb and the codec's leakage, into its weakest bands.
- *The fits.*
  - Each window on the one anatomy (the joint fit's, ×0.99), its shape free (8 widths and the velum).
  - Free with it: the source's place, its spectrum (the engine's low-pass rule, or a jet's broad peak), the level,
    and the new engine's kinetic loss. The loss is a resistance ρU(1/A²min − 1/A²in) at the narrowing just behind
    the source (the template section ending there, as the engine cuts it), the flow free.
  - Both grains: Step 6.5's bands (like for like) and the fine bands with the widened bars.
  - Checked: set up as B3 (mouth 35, template shape, no kinetic loss, the old tube), it gives B3's numbers back
    exactly (the ɕ 175.48, the p 144.84, the t's 186.72 and 310.98).

*Sealed before it runs (12-30, 16:16 UTC). Bounds: Step 6.5's bands 27; the fine bands: the ɕ 64, each third
40, the p 36, the t's 49 and 52.*
- Step 6.5's bands (more unknowns than values): with the jet every window passes. With the low-pass rule the ɕ and
  its thirds still fail, as in the audit; the p and the t's pass.
- The fine bands with the jet: the p, the t's and the ɕ's thirds pass. The whole ɕ fails, narrowly: it is three
  shapes in one window.
- The fine bands with the low-pass rule: the ɕ and its thirds fail; the p and the t's pass.
- For the ɕ, the source sits just behind the teeth (template sections 29-34), and the fitted flow is 20-300 cm³/s.
- *Restarted (12-30, 17:58 UTC; the seal above unchanged).* The first run's starts put the source only in the
  mouth (places 0.5-0.95). A t's window is its whole segment (40 ms up to the voice), so most of its noise is
  probably aspiration, the engine's breath noise 1.5 cm × size above the folds. Its shape-free stage also began
  from the best 3 template fits, which can all sit at one place.
  - Now: a start at the breath noise's place and one at 0.3 as well, and the shape-free stage begins from the best
    fit at each of the 4 best places.
  - The first run's fine-band jet fits (kept in `out/onemouth/build_b7_hiss_g4_ee16_first_starts.json`): the ɕ's
    thirds 30.6, 20.0, 17.7 (bound 40); the whole ɕ 106.9 (64); the p 73.4 (36); the t's 435.8 and 423.8 (49, 52).

**The real folds on the one-anatomy tubes (D7): the result (12-31, 03:06 UTC; 80 shapes, 11.4 h).** Each sound's
middle frame; chi2 in his error bars, one level and a tilt free; bold: over the bound.

| Sound | Values (middle frame) | Bound | The game's folds (cover08, ×0.95) | cover08, ×1.23 | The best shape (×1.09) |
|---|---|---|---|---|---|
| nː | 5 | 14 | 0.5 | 0.1 | 0.0 |
| ã | 20 | 39 | 32.9 | 31.9 | 24.4 |
| n | 15 | 31 | silent | **314.7** | **179.4** |
| ɐ˞ | 21 | 40 | **74.7** | **83.9** | **76.4** |
| m | 8 | 20 | **40.9** | **24.7** | **31.3** |
| ũ | 15 | 31 | **111.6** | **92.1** | **51.1** |
| n | 8 | 20 | **121.1** | **22.9** | 19.4 |
| iː 8 | 24 | 45 | **129.6** | **200.7** | **66.1** |
| iː 11 | 16 | 33 | **201.0** | **189.5** | **174.0** |
| iː 14 | 22 | 42 | **207.4** | **255.2** | **150.8** |
| iː 17 | 21 | 40 | **214.1** | **266.2** | **243.9** |
| **Total** | | | **14634** | **1482** | **1017** |

- **Passes: 3 of 11 with the shape free** (nː, ã, the second n), against 2 with the game's own folds. The seal said
  4-6 with the shape free (**wrong**) and 2-3 with the game's (right). The ũ, the ɐ˞, iː 8 and iː 17 still fail, as
  sealed.
- **The best shape is near the game's own:** the same thickness (1.01 mm against 1 mm), the cover
  0.88 mm deep (0.8), the underside 36° (40°), the body 10.9× as stiff as the cover
  (8×); the folds ×1.14 the game's size. Sealed "not cover08": right, but only
  just.
- **The first n (sound 2) does not sing at all on the game's own folds.** Its flow is perfectly steady at every push,
  gap and damping in the ranges. It sings with folds ×1.2 or with a stiffer body, but even then it is 5-10× its
  bound (179 at best).
- **The ee's are where the folds fall short most:** 66-244 against bounds of 33-45. iː 8 improves most with the
  shape (130 → 66).
- Most sounds' best rest gap is at its lower bound (0, the folds pressed together); only the first n, the ũ, iː 11
  and iː 17 open it.
- Limits: each shape's inner fits start from the previous shape's, so a total depends a little on the path (the
  same shape scored 1100-1300 on different visits); the numbers are what the search found, upper bounds. 25 of the
  80 shapes left the first n silent, and those cliffs slowed the search.
- **What it says.** Even with their shape free, the game's folds cannot make the source most of the one-anatomy
  tubes need. Either the tubes need a different split between tube and source (the joint fit chose its sources with
  a smooth curve, not with the folds), or the folds lack something his have. The way to tell them apart is to fit
  the tubes with the folds in the loop, every sound on one anatomy.

**His hiss on the one anatomy (E): the result (12-31, 03:56 UTC; 28 fits, 10 h).** Each window's shape free on the
joint fit's anatomy; chi2 in his error bars (Step 6.5's own; the fine bands' widened by the chain's share); bold:
over the bound. Unknowns: 14 with the jet, 13 with the low-pass rule.

| Window | Step 6.5's bands: bound | jet | low-pass | Fine bands: values | bound | jet | low-pass |
|---|---|---|---|---|---|---|---|
| ɕ, whole | 27 | 22.4 | **43.8** | 38 | 64 | **81.1** | **79.0** |
| ɕ, first third | 27 | **27.6** | **44.9** | 21 | 40 | 30.6 | 14.2 |
| ɕ, middle third | 27 | 2.1 | **32.5** | 21 | 40 | 20.0 | 35.9 |
| ɕ, last third | 27 | **74.6** | **32.2** | 21 | 40 | 17.7 | 23.7 |
| p | 27 | 5.4 | 14.0 | 18 | 36 | **73.0** | 33.4 |
| t (1st) | 27 | 20.4 | 26.3 | 27 | 49 | **118.6** | **142.5** |
| t (2nd) | 27 | **50.7** | **33.1** | 29 | 52 | **219.2** | **106.0** |

- **On the fine bands, the engine's hiss can make each third of his ɕ, with either source, and his p's burst with the
  low-pass rule** (33.4 against 36).
- **The whole ɕ fails** (79-81 against 64) though its thirds pass. One window holds a moving tube (the thirds' spectra
  differ by several dB), and no single shape makes their average. The thirds are the fair test.
- **Both t's fail badly on the fine bands, with either source** (106-219 against 49-52). Each t window is its whole
  40 ms segment: the closure, the burst and the aspiration. One steady source in one shape cannot make them all.
  They need the time grain the ɕ got (the burst and the aspiration apart, each its own source), before they say
  anything about the engine.
- **Step 6.5's bands are not the weaker test after all.** Their bars carry no chain share (~1 dB against the fine
  bands' 1-3), so the last third and the second t fail there, and the first third by 0.9.
- **The source's place is not pinned.** The same window puts it near the folds on one grain and near the teeth on
  the other (the ɕ: 2.9 cm against 8.5 of 11.3). Most fits put the source where the tube does not narrow behind it,
  so the kinetic loss is mostly zero and the flow undetermined (often at its bound).
- *Against the seal:*
  - Step 6.5's bands: "with the jet every window passes" was **wrong** (3 of 7 fail). "The low-pass fails the ɕ and
    its thirds" was right; "the p and the t's pass" was right for the p and the first t, wrong for the second.
  - The fine bands, jet: the thirds pass and the whole fails (right), but the p and the t's fail (**wrong**).
  - The fine bands, low-pass: "the thirds fail" (**wrong**: they pass); "the p passes" (right); "the t's pass"
    (**wrong**).
  - "The ɕ's source sits behind the teeth, the flow 20-300 cm³/s": right for the fine fits, **wrong** for Step 6.5's
    (near the folds); the flow mostly sits at a bound.

**Last in B7: does the game hear the engine's real sound, on the new tube (A)** (`step8_engine_audit.py forecast`,
`step8_engine_audit_forecast_wide12_g4.json`).
- Like for like with the audit's A: mouth 35's five sounds rendered in time on the smooth wide tube (as the rung
  checks render them, no unsteadiness) and read by Step 1's pipeline as his clip was, nearly clean and with his
  background (4 seeds). Against the game's frame-by-frame forecast on the same tube, one level fitted.
- Checked first: iː 11 renders and reads on the new tube (all 168 values; 29 min, 2.3 GB).
- On the old tube (the audit): with his background, ũ 2.7, iː 8 16.0, iː 11 24.8, iː 14 104.6, iː 17 108.8; the edge
  frames carried most of iː 14 and 17's.

*Sealed before it runs (12-31, 04:06 UTC):*
- In the middles the render and the forecast agree within 1.5 dB by band, as on the old tube.
- With his background, render against forecast: the ũ under 10, iː 8 under 30, iː 11 under 40, iː 14 and 17 near
  100 (mostly the edges). All below their bounds (147-517).
- His misfit against mouth 35 is larger on the new tube than on the old (mouth 35 was fitted on the old), whether
  scored against the render or the forecast, and the two agree within 5 %.

**Does the game hear the engine's real sound, on the new tube: the result (12-31, 04:37 UTC; 25 renders, 26 min).**
Render against forecast, chi2 in his bars (one level fitted); in brackets, the old tube's (the audit's A).

| Sound | Values | Bound | Nearly clean | With his background | Of it, edges / middle | His clip vs render | His clip vs forecast |
|---|---|---|---|---|---|---|---|
| ũ | 104 | 147 | 0.7 (0.6) | 2.8 (2.7) | 0.0 / 2.8 | 202 (165) | 203 (165) |
| iː 8 | 303 | 416 | 3.8 (2.8) | **206.6** (16.0) | 1.6 / 205.0 | 3757 (2470) | 4431 (2503) |
| iː 11 | 83 | 223 | 12.3 (28.6) | 21.9 (24.8) | 7.8 / 14.1 | 1150 (857) | 1261 (820) |
| iː 14 | 210 | 381 | 61.7 (105.7) | 147.2 (104.6) | 41.5 / 105.7 | 5194 (3312) | 5418 (3423) |
| iː 17 | 349 | 517 | 210.6 (105.9) | 187.0 (108.8) | 129.2 / 57.9 | 3924 (3706) | 3826 (3719) |

- **The game still hears the engine's real sound.** Every sound's render agrees with its forecast within its bound.
  Clean, in the middles, within 1 dB by band (0.03-0.94).
- **His background is what moves iː 8:** the same renders, clean 3.8, with his background 206.6 (an isolating A/B).
  It is in the middle frames and the top band (4-8 kHz: 1.7 dB on average, against 0.3 clean). Mouth 35's iː 8
  sits further from his clip on the new tube (4431 against 2503). A plausible reading, not checked: its top
  harmonics are weaker on this tube and his background fills them. The forecast leaves his background out, so for a
  mouth whose top sits near his floor it reads too low. A mouth that matches him has his levels, so the gap should
  shrink near the answer.
- iː 14's middle with his background, 5 → 106: the same kind, smaller. iː 17's edges doubled clean (70 → 145).
- *Against the seal:*
  - "Within 1.5 dB by band in the middles": right clean; **wrong** for iː 8 with his background (1.7 in its top band).
  - "The ũ under 10, iː 11 under 40": right. "iː 8 under 30": **wrong** (206.6). "iː 14 and 17 near 100, mostly the
    edges": **wrong** (147 and 187; iː 14's is mostly the middle). "All below their bounds": right.
  - "His misfit against mouth 35 is larger on the new tube": right for all five. "Render and forecast agree within
    5 %": right for the ũ, iː 14 and iː 17; **wrong** for iː 8 (15 %) and iː 11 (9 %).

## B7, the audit again: what it found (12-31)

**In plain words.** On the finished engine, his clip still cannot be made, and now it is clearer where.

- **The tube is right** (the wide tube, smooth, within 1 dB of the 3D solver), and **the game hears the engine's
  real sound** (A, above).
- **One anatomy for every voiced sound fails at every size** (size profile: best 2660 against 1602, at ×0.99 of
  mouth 35's). 7 of 11 sounds fail there. Nothing in the walk beat mouth 35's size.
- **The ee's and the ɐ˞ cannot be made even alone**, at mouth 35's size, with 16 finer widths and the right tube
  (iː 8 489, iː 14 352, iː 17 512, ɐ˞ 229 against 377, 272, 428, 122). They still need an extra dip and peak that no
  tube tried has. The 1st ee's sits at 2.80 / 3.12 kHz (narrow), a side branch's mark. Ruled out so far: the room,
  real side pockets, one closed side tube shared by every sound.
- **The folds (D7): with their shape free, they make the source for 3 of the 11 one-anatomy tubes** (2 with the
  game's own shape). The best shape is close to the game's, a little stiffer in the body, and ×1.14 its size. The
  first n does not sing on the game's own folds at all.
- **The hiss (E): the engine's hiss can make each third of his ɕ, and his p's burst, on the one anatomy.** His t's
  are not yet tested fairly: one steady source cannot make a closure, a burst and an aspiration in one window.

**What stands between the engine and his one mouth, most first:**
1. **The ee's extra dip and peak** (4 of his 11 voiced sounds; two thirds of his voiced values). Without it no mouth
   can pass them, alone or together. Its cause is still unknown.
2. **The folds in the tube's fit.** The tubes were fitted with a smooth source the folds cannot make. The fair test
   fits the tubes with the folds in the loop. It is slow (each sound's folds run in time), but it is the test.
3. **The t's in time:** the closure, the burst and the aspiration as their own windows, each with its own source.

**A lead for the ee's dip and peak: his windpipe (12-31; for Da Boss to decide, not run).**
- Every tube fit so far (the audit's C and C2, B7's C2, the joint fit and its size profile) drives the tube with an
  ideal flow source (`identify.build_tract`, sub=None). With that, nothing below his folds can be heard. In his real
  voice the folds are open 83-100 % of each cycle (Step 3c), so his windpipe is joined to his mouth through them. A
  windpipe's resonances then cut narrow dips into the voice, each with a peak just beside it. That is the mark the
  ee's free pair made, and the pair sits in the ee's (front vowels), where it is known to be strongest in people.
- **It fits B6's finding:** a narrow trough near 2.80 kHz in voiced sounds whose tubes differ, and none clear in his
  hiss. A room would put it in his hiss too. A windpipe acts only on the voice, so it cannot reach a hiss made in
  the mouth. B6 tested the pair as a room's (the same zero and pole fixed in every sound). A windpipe's pair moves
  and deepens with each sound's tube and glottis, so that test could not see it.
- **The engine's windpipe is fixed at 6.0 cm × 0.33 cm²** (`TRACHEA`), not scaled with his size and not free. Seen
  from the folds it resonates at 1.10, 2.43, 3.74, 4.97 kHz (`calc.airway_tree`). His clip's second differences
  (B6's) have troughs in both pools near 1.0, 2.3-2.4, 2.7-2.8 and 3.8-4.1 kHz. That is suggestive only: the formants
  make troughs in that statistic too.
- **The test (isolating):** each ee alone at mouth 35's size, its fit exactly as B7's C2 but with the windpipe and
  the open glottis in (its mean opening and flow per sound; the windpipe's length and width free and shared). Against
  the same fits without. If the ee's pass with it, the one-anatomy fit follows with the windpipe in.

