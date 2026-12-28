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
| B7 | **The audit again** | every test of the engine audit on the new engine: the real folds, every sound on one anatomy | |

How the split tube works (B3): the method the engine already uses (Sondhi & Schroeter's hybrid: the folds in time,
the tube solved exactly by the calculator and met through its reflection kernels) extended as Sondhi and Schroeter
extended it for fricatives. The tube is cut at each narrowing; each piece between two cuts is solved exactly by the
calculator as a two-port (its four scattering kernels, and what each end sends to the microphone); each narrowing is
solved in time like the glottis.

## Progress

**B1 (12-28):** the paths are in the new engine (`scripts/onemouth/build_engine.py`, `run_split`: `dxu` the whole
fold's rest gap, `dxp` its back end's, tapering to nothing at the front; `sfac` the stiffness; `ps_t` the push). Held
still, the new engine is the old one bit for bit: kernels, flow, fold state and sound identical on mouth 35's iː 14,
warm and from rest (`analysis/onemouth/build_b1_identity.json`). Still to do: the fade test.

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

Still to do in B3: the noise's spectrum against the calculator; a closure fills the mouth to the lungs' push and stops
the flow; a release makes a burst; the real folds against the split tube; then his p, t and ɕ.
