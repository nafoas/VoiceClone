# The engine audit: can the engine ever make his sounds? (Da Boss 12-27)

**His question:** "Which frames count? What? That seems separate to the mouth thing entirely, and points to engine
errors with how we're doing this. Can you do a full audit to ensure we're not wasting time with something that can
never actually produce these bnuy sounds due to the limitations of the engine itself?"

**Why this was needed:** every proof of the method so far (Step 7, and every rung tried on the fake first) used
recordings the engine made itself. A fake made by the engine can never show what the engine cannot make. **Every
test here is on his own clip.**

**Code:** `scripts/onemouth/step8_engine_audit.py` (one word per test; its docstring has the details).
**Numbers:** `analysis/onemouth/step8_engine_audit_*.json`.

## In plain words

**As built, the engine cannot make his whole clip, and no mouth would change that.** Part of what is missing is
missing from the engine. Part is the engine able to do it while the game never asks.

**What the engine cannot do at all yet:**
1. **The ɕ, p and t (E).** The game's engine has no hiss in the mouth, no closure and no burst. Until it does, no
   mouth can make them. Its calculator can shape a p's burst and nearly a t's. The ɕ is off by 3-5 dB in a few bands.
2. **His voice rounding off as it stops (B).** In the engine the rest gap is fixed for the whole sound, so the folds
   cannot draw apart while the voice dies. His tone gets rounder as he fades; the engine's gets sharper.
3. **More than one fold shape (D).** The plan says his clip decides his folds' shape. The game has one, only scaled
   in size, and on 6 of 8 sounds those folds cannot make the source the best tubes ask for.
4. **The side pockets (beside the larynx, under the tongue):** the detail ledger chose them; they were never put into
   the game's mouth (its tube has only the cheek pocket). Whether they are what his ee's need is not settled (C3).

**What the engine can do but the game never asks of it:**
5. **Starting and stopping his voice (A, B).** The game makes every sound as if his voice were already going. That
   is why the first frames after each t and the last frames into each fade could never match. The engine can start
   a voice from silence with his own swell (−17 dB first frame, 4 dB a cycle, 9 ms). For the pitch to start sharp as
   his does, the folds' stiffness must move at the start too.
6. **Moving on curves (C).** The game moves the mouth along straight lines in three directions. Even the ũ needs
   curves.

**What a tube can make, as free as it can be (C, C2), with his size held at mouth 35's:**
- The ã, the ũ and the 2nd ee: yes. So can the nasals (they have few values, so they test little).
- The 1st and 3rd ee: only with one extra resonance the tube does not have. The side pockets tried do not supply it.
- The ɐ˞ and the 4th ee: not even with that extra resonance (1.4× and 1.06× their bounds).
- The ɹ cannot be tested: his clip has one frame of it.

**What works:** the game hears the engine's real sound correctly (A). Its forecast and the engine's own sound agree
within 1 dB in the middles.

## A. Does the game hear the engine's real sound? Yes.

The game judges a mouth by a forecast: each frame's folds settled on that frame's tube. Mouth 35's five sounds were
rendered in time, as the rung checks render them (no unsteadiness), and read by Step 1's pipeline exactly as his clip
was (`forecast`).

| Sound | Values | Bound | Render vs forecast, nearly clean | With his background (4 seeds) | Of it, edge frames |
|---|---|---|---|---|---|
| ũ | 104 | 147 | 0.6 | 2.7 | 0.0 |
| iː 8 | 338 | 416 | 2.8 | 16.0 | 0.1 |
| iː 11 | 168 | 223 | 28.6 | 24.8 | 13.9 |
| iː 14 | 307 | 381 | 105.7 | 104.6 | 99.5 |
| iː 17 | 429 | 517 | 105.9 | 108.8 | 68.8 |

- In the middles the engine's sound and the forecast agree to 0.04-1.2 dB by band (a misfit between them of 2.7-40,
  against bounds of 147-517).
- His misfit is the same scored either way (iː 8: 2470 against the render, 2503 against the forecast).
- **But the render starts already voicing.** Every sound is rendered from its first frame's settled folds, 50 ms
  before the sound begins. The game's mouth never starts or stops its voice. His does: after each t, and into each
  fade.

## B. Can the engine start and stop a voice as he does? Start: yes. Stop: not quite.

Mouth 35's iː 14 (its own tube and folds) from silence: the push rising, held, then falling to silence (`onset`,
`onset2`, `onset2b`), read by Step 1's pipeline with his background and measured by Step 6.3's own rules.

| | First frame re steady | Rise | Within 3 dB | Pitch, first vs steady | Last frame re before | Fall | H1-H2, before → last |
|---|---|---|---|---|---|---|---|
| **His (after the t's)** | −17.2 to −17.6 dB | 4.4 dB/cycle | 7.9-11.2 ms | 4-16 % sharp | −24 to −27 dB | 1.3 dB/cycle | **rises** 2-9 dB |
| Engine: push rise 40 ms, fall 160 ms | −17.3 dB | 4.0 | 9.0 ms | 10 % flat | −22 dB | 1.2 | falls 7 dB |
| + stiffness ×2 fading over 25 ms; ×2 at the end | −18.2 dB | 4.0 | 8.2 ms | 1 % flat | −24 dB | 0.9 | falls 6 dB |

- **The start's loudness is his own**, from a 40 ms push rise (a 10-20 ms rise starts too steep: −22 to −29 dB,
  5-7.5 dB/cycle).
- **The start's pitch:** the engine's voice starts flat. Extra stiffness at the start (the pitch is set by it) pulls it
  up; shaped further, it would start sharp as his does. A control the game would set, not a missing part.
- **The fade:** with the stiffness rising as he fades, the pitch holds or rises as his does. **But his tone rounds off
  as it dies (H1−H2 up 2-9 dB) and the engine's sharpens (down 6-7 dB).**
- **Can the engine's folds round off at all?** (`gap`, the folds held steady on mouth 35's iː 14.) Only right at the
  edge of falling silent: there H1−H2 rises 2-7 dB, but 15-25 dB quieter. Opening the rest gap at full push makes the
  tone *sharper* (16 → 11 dB), not rounder. In a render the rest gap is fixed for the whole sound: **the folds cannot
  draw apart as his voice stops.**

## C. The tube's ceiling: can any tube make each of his voiced sounds?

Each voiced sound on its own, in its middle frames (no voice starting or fading), with the tube made as free as it
can be (`ceiling`):
- the whole anatomy free, per sound;
- every region of the tube moving on a curve;
- the source *any* smooth spectrum (a cubic in log frequency, its tilt moving in time) on mouth 35's flow, or on a
  plain −12 dB/octave where mouth 35 never made the sound;
- then one, and two, free resonance-and-anti-resonance pairs (the mark a side pocket leaves).

If a sound fails even this, no tube in the engine can make it.

| Sound | Values | Bound | Still tube | Curves | + 1 pair | + 2 pairs | Fitted size (× mouth 35's) |
|---|---|---|---|---|---|---|---|
| nː | 50 | 80 | 19.8 | 2.7 | 0.9 | 0.3 | 2.7 |
| ã | 166 | 221 | 143.9 | 83.2 | 79.5 | 72.0 | 1.3 |
| n | 45 | 73 | 28.1 | 3.5 | 2.3 | 0.6 | 2.4 |
| ɐ˞ | 83 | 122 | 319.3 | **207.2** | 112.7 | 39.6 | 2.8 |
| ɹ | 9 | | (1 frame: not testable) | | | | |
| m | 32 | 56 | 18.3 | 0.2 | 0.0 | 0.0 | 2.5 |
| ũ | 104 | 147 | **166.6** | 73.3 | 54.7 | 49.1 | 2.9 |
| n | 16 | 33 | 6.5 | 0.0 | 0.0 | 0.0 | 1.7 |
| iː 8 | 303 | 377 | **765.2** | **443.8** | 374.7 | 345.8 | 2.9 |
| iː 11 | 83 | 122 | 84.5 | 63.9 | 32.9 | 30.7 | 1.1 |
| iː 14 | 210 | 271 | **457.8** | **285.8** | 231.6 | 165.4 | 1.1 |
| iː 17 | 349 | 428 | **1360** | **614.9** | **562.0** | **493.0** | 3.0 |

(Unknowns: still 21, curves 41, +1 pair 45, +2 pairs 49. Bold: over the bound.)

- **The nasals (nː, n, m, n) and the ã fit even with the tube still.** They have few values (16-50), so this says
  little either way.
- **The ũ needs the tube to move on a curve.**
- **The ɐ˞, iː 8 and iː 14 need a side pocket's mark** even with everything else free.
- **The last ee (iː 17) fits nothing,** even with two pairs: 1.15× its bound. Its leftover is spread over all its
  frames (not its fade), at 3-4 kHz and 6-9 kHz.
- **A warning about the passes:** these per-sound fits wandered to mouths up to 3× mouth 35's size (8× its cross
  section), with microphone tilts of +5 to +8 dB/octave. One anatomy must make every sound, so C2 holds the size.

### C2. The same, with his size held at mouth 35's

Mouth 35's size and tube length held (`sized`); the rest of the anatomy, the tube's curves and the smooth source free
per sound, as in C.

| Sound | Values | Bound | Still tube | Curves | + 1 free pair | The pair |
|---|---|---|---|---|---|---|
| ã | 166 | 221 | 170.7 | 108.1 | 74.2 | broad |
| ɐ˞ | 83 | 122 | **306.7** | **196.0** | **174.6** | |
| ũ | 104 | 147 | **197.5** | 143.3 | 125.3 | |
| iː 8 | 303 | 377 | **841.9** | **563.9** | 355.1 | narrow: zero 2.80 kHz (70 Hz wide), pole 3.12 kHz (230 Hz) |
| iː 11 | 83 | 122 | 97.0 | 67.6 | 35.6 | |
| iː 14 | 210 | 271 | **521.3** | **289.3** | 175.5 | broad: pole 4.75 kHz (2 kHz wide), zero 7.1 kHz |
| iː 17 | 349 | 428 | **1603.9** | **676.8** | **454.8** | |

- **At his size the ɐ˞ fails even with a free pair** (it passed only in a mouth 2.8× bigger).
- **The 4th ee fails by 6 %,** its closest yet.
- **The 1st and 3rd ee need an extra resonance,** but not the same kind: a narrow one near 2.8 kHz for the 1st, a
  broad one for the 3rd.

### C3. Would real side pockets do what the free pairs did?

Two side pockets of the kind the detail ledger chose (a neck into a cavity: width, length and volume free), one
on the tube just above the larynx (section 4), one under the front of the tongue (section 34 or 31), on C's or C2's
fit (`branches`, `branches2`):

| Sound | Size | Without | With the free pair | With real pockets | The pockets |
|---|---|---|---|---|---|
| iː 8 | mouth 35's | 563.9 | 355.1 | 537.7 | back one ~1.3 kHz; front one pushed out of the band |
| iː 14 | 1.14× | 285.8 | 231.6 | 268.6 | both pushed out of the band or to 6.4 kHz |
| ɐ˞ | 2.8× | 207.2 | 112.7 | 105.5 | 7.0 and 4.5 cm³: as big as that whole (2.8×) mouth |

- **Real neck-and-cavity pockets do not do what the free pair did on the ee's,** even when started at the pair's
  own frequency.
- **The ɐ˞ takes them only at a size no rabbit has.**
- **So the extra resonance is real, but what makes it is open.** It could be pockets of another form (closed tubes
  beside the larynx rather than neck-and-cavity), the tube's 3D shape (Step 3g: "1D+branches against 3D, not yet
  tested"), the nose's coupling, or a stronger room than Step 6 could measure (the detail ledger flags the room's
  ripple as able to make narrow notches).

## D. Can the folds make the source the tube needs? Mostly not, as the game has them.

At each sound's middle frame, the source C's ceiling needed, against the real folds' flow on C's own tube and anatomy
(`reach`: 48 fold settings spread over the climb's ranges, and mouth 35's own; `refine`: the four fold settings then
fitted to it, with a level and a microphone tilt free).

| Sound | Values (one frame) | Bound | The folds' best |
|---|---|---|---|
| nː | 5 | 14 | 4.6 |
| ã | 20 | 39 | 66.5 |
| ɐ˞ | 21 | 40 | 137.1 |
| ũ | 15 | 31 | 117.0 |
| iː 8 | 24 | 45 | 137.3 |
| iː 11 | 16 | 33 | 30.5 |
| iː 14 | 22 | 42 | 85.1 |
| iː 17 | 21 | 40 | 254.9 |

- **On 6 of 8 sounds the folds cannot make the source C's ceiling used** (1.7-6× a frame's bound). So C's ceilings are
  generous: real folds are stricter.
- **This is not a final answer about the folds.** The tube and the source trade against each other, and C found one
  split of the two. Another split might suit the folds.
- **But the game's folds have only one shape.** Step 3a found that the fold's shape (cover depth, thickness, the
  underside's slope) decides how they sound. The detail ledger lists it as an unknown for his clip to decide. The
  game uses one mesh (r5 "cover08"), only scaled in size; six other shapes are built (`out/onemouth/r5_*.npz`) and
  unused.

## E. The hiss and the bursts (ɕ, p, t)

**The game's time-domain engine cannot make them at all.**
- It has no noise source in the mouth: its only noise is the breath at the folds.
- It has no closure, no pressure building behind it, and no release.
- So it cannot make a ɕ, a p or a t, at any setting.

Could the engine's own noise rule shape them? The calculator can put the engine's noise source (a pressure source in
series, through the engine's low-pass rule) anywhere in the tube (`hiss`). His third-octave bands are from Step 6.5,
0.8-15.5 kHz (12 bands; the 0.4 kHz band holds his voicing). Mouth 35's anatomy:

| Window | Bound | Template shape (place and corner free: 3 unknowns) | Widths and velum free too (12 unknowns) |
|---|---|---|---|
| ɕ | 27 | 415.5 | 65.5 |
| ɕ, first third | 27 | 308.2 | 40.9 |
| ɕ, middle third | 27 | 222.9 | 48.6 |
| ɕ, last third | 27 | 289.3 | 39.6 |
| p | 27 | 191.2 | **1.5** |
| t (1st) | 27 | 177.5 | 34.9 |
| t (2nd) | 27 | 213.6 | 30.0 |

- **The p's burst: yes.** The t's: nearly.
- **The ɕ: no, by 3-5 dB in a few bands,** even with as many unknowns as bands. The engine's source is too loud at
  0.8-1.6 kHz and too quiet at 2.5 kHz.
- This is a weak test (as many unknowns as values), so a pass means little, and the ɕ's fail means more.

## What this means

- **Climbing again now would waste time.** With the engine as it is, no mouth can pass the ee's, and later no mouth
  can make the ɕ, p or t.
- **What it would take** (each Da Boss's to decide, RULE ZERO). In the engine:
  1. hiss in the mouth, and a closure with its release;
  2. the folds' rest gap moving in time (drawing apart as the voice stops);
  3. the folds' shape free (the six shapes already built, or the shape's own numbers);
  4. the extra resonance the ee's need, once its cause is found: the 1D-against-3D test with side pockets that
     Step 3g left undone.

  In the game:
  5. each voice's start and fade made (the push and the stiffness moving), instead of starting already voicing;
  6. the mouth moving on curves in every region.
- **Then this audit again, before any climbing.** This time: the real folds, every sound on one anatomy. Every
  check of the method from now on should include his clip itself, not only fakes, since a fake cannot show what the
  engine cannot make.
- **Not covered here:**
  - the moving tube's blend of key shapes against a truly moving tube (untested);
  - the nose's 3D shape (no scan: Step 3d's risk);
  - his unsteadiness, which the rung checks matched on 1 of the 5 sounds (it is tied to the levels' misfit).
