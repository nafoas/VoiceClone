# The mold: the method, step by step (Da Boss 12-31)

**Status: proposed. Nothing starts until Da Boss approves it.** The method was chosen on 12-31 (*"I think we've
found our method"*). Why we changed: `docs/FINE_DETAIL.md`.

Da Boss's terms: *"before we start we should think about specifically how to do this and how to optimize it so it
doesn't take weeks... ideally this engine, once it is done, has the chipping away step I talked about done at the end
such that it doesn't take any longer to make him make sounds than any of the prior methods."*

**Revised by the audit (12-31, `docs/MOLD_AUDIT.md`):** measured, the full box cost 152 s a sound (the plan
assumed 30-45), and Step 1's reader would have cost 8-21 s more per training sound. With the audit's fixes a full-box
sound is ~12 s; there is no separate fast box (level 2 is the real box coarsened); the gel reads every sound with its
own fast reader; one gel is trained per round for all stretches. Where this file and the audit disagree, the audit
wins. Budget: **about 1-1.5 days of machine time; the pilot on the ũ about 2-4 hours.**

## The idea

- **The box:** a model of his voice box, tube and head that can take a huge range of mouths, in fine detail.
- **The gel:** a measuring algorithm that learns, from a great many of the box's own sounds, which details of a
  sound give away which details of a mouth.
- **Pour him in, once:** his clip goes in; out comes his mouth, folds included, with how sure it is of each part.
- **Chip away:** remove every part of the box the mold did not need, until he renders as fast as before.

What is new against everything before:
- **No search scored on features we chose.** The gel learns from the whole sound, at whatever grain carries
  information, so it is not held to the level of detail we set.
- **His clip goes in once.**
- **It returns every mouth his clip allows, not one guess.** If one is left, that is him; if several, it says where
  they differ (the honest shape of the mold; more clips of him would sharpen it).
- **Trained on his own box.** The 11-19 inversion (`docs/INVERSION_FINDINGS.md`) used a tool trained on human
  speakers; it read him in human terms that would not convert. This gel learns bun physics from bun sounds.
- **It starts from everything and removes what is not needed,** instead of adding missing physics late.

## The box (what can be molded)

Every number free, over wide ranges (the clip decides, size included):
- **Shared anatomy:** size, length, walls, nose, nostrils, sinus, mic tilt; **his windpipe's length and width**
  (fixed today at 6.0 cm × 0.33 cm²); his folds' shape (B2's four numbers) and size.
- **Per sound:** the mouth's shape path (8 regions and the velum; 16 finer widths for the ee's); the folds' push,
  rest gap, damping and stiffness paths; the breath noise's strength and spectrum (it already pulses with the flow
  through the folds); the jet's turbulent push (his irregularity); the hiss source's place and kind for the ɕ, p, t.
- **His chain:** every box sound goes through his room, mic, codec and background (measured, Step 8a), so the gel
  hears the box as his clip was heard.

Built at two speeds, with the same tube and the same numbers:
- **The fast box:** the tube solved exactly in frequency (`calc.py`); a source made in time (a pulse with
  cycle-to-cycle variation and the pulsed breath), joined to the tube through the open glottis and the windpipe.
  About a second per sound (to be measured).
- **The full box:** the engine itself, the real folds in time against the smooth wide tube. About 1-3 minutes per
  sound (to be measured).

The fast box roughs out the tube and anatomy. The full box decides every final number, every fold number included:
the fast box's pulse is never his voice.

## The gel (the measuring algorithm)

- **Its input**, the same for his clip and every box sound, and dropping nothing Da Boss hears:
  - a fine spectrogram, keeping the space between the harmonics (the breath);
  - each cycle's waveform, aligned to the others (what happens inside each cycle, and how cycles differ);
  - the long-term spectrum (the hum, the tilt).
- **The network:** a learned summary of that input, feeding a posterior estimator (the open `sbi` toolkit on
  PyTorch, on the processors; no graphics card needed).
- **Its output:** every mouth consistent with the input, and how sure it is of each number.

## Making it fast (so it does not take weeks)

| | Speed-up | Why it loses nothing | Saving (estimate) |
|---|---|---|---|
| 1 | **Two speeds:** the rough cast in the fast box over the whole range; the fine cast in the full box only where the rough cast leaves him | the full box decides every final number | full-box sounds from ~100,000s to ~1,000s |
| 2 | **Rounds:** the fine cast in 2-3 rounds, each making sounds only where the last round says his mouth can be | the standard method (sequential posterior estimation); each round checked | 10-100× fewer sounds |
| 3 | **One sound at a time, one anatomy:** each sound's gel learns that sound's numbers given the anatomy; their answers are combined for the anatomy | his sounds are separate stretches with independent noise, so they are separate evidence about one anatomy | each gel has ~50 numbers, not ~700: far fewer sounds needed |
| 4 | **Reuse each tube:** each tube drawn is run with ~10 settings of the folds and breath | the tube's echoes (15 s to build on the wide tube) depend only on the tube | the tube's cost ÷10 |
| 5 | **Short sounds:** each box sound is one stretch (0.1-0.3 s), not the whole clip | the gels are per sound anyway | |
| 6 | **The speed audit's fast loop** (`docs/ONE_MOUTH_SPEED.md`, A-E) | already identical, checked | already in |
| 7 | **The final check made cheap:** the last round's held-back sounds are fakes with known mouths in his own region | they are full-box sounds like any other | the proof costs little extra |
| 8 | *Optional:* more processors (Da Boss's own computer making box sounds alongside) | the same box, more hands | up to ×2-3 |

**More, added 12-31 (Da Boss: "Could we make it even more efficient?"):**

| | Speed-up | Why it loses nothing | Saving (estimate) |
|---|---|---|---|
| 9 | **No pitch chasing:** each full-box sound is one run at whatever pitch its stiffness gives; the gel learns pitch → stiffness like any other number | the old game forced every frame onto his pitch (2-3.4 runs a frame, speed audit C); the mold does not need to | 2-3× per full-box sound |
| 10 | **The fast box in batches:** hundreds of mouths in one vectorized computation, written in PyTorch from the start | the same arithmetic as `calc.py`, checked against it to round-off | 5-20× on the fast box |
| 11 | **Warm starts from the nearest mouth already made:** the folds start from a similar mouth's vibration | they still settle fully before anything is kept | ~1.5-2× on settling |
| 12 | **A head start for the gel:** our existing measurements (Step 1's levels, Step 6's) as extra inputs beside the raw ones; one summary network shared by every sound | the raw channels stay in, so nothing is hidden from it | fewer box sounds needed (perhaps 2×); fewer training hours |
| 13 | **Overlapping the stages:** one sound's gel trains while the box makes the next sound's | the same work, in parallel | wall-clock time, not machine time |
| 14 | *Optional:* **a graphics card** (if Da Boss's computer has one): the fast box and the gel's training on it | the same arithmetic (10 makes it ready for one) | 10-100× on those two parts |
| 15 | *Optional, with 10:* **the fast box differentiable** (PyTorch gives it for free): the rough cast uses how each sound changes with each number | the same box | fewer fast-box sounds |

**Throwing out before checking, and broad to specific (Da Boss 12-31: "throws out redundant sounds and box
combinations that won't go anywhere, such that it never has to check them... or... start with a very very broad
and low definition sort of sounds, and then chipping away large chunks before getting more specific"):**

A mouth can only be known to go nowhere by some check, so each one gets the cheapest check that can rule it out,
and only what survives goes on to a dearer one. Four levels, each only inside what the last one left:

| Level | The box | What it makes | Cost a mouth | What it throws out |
|---|---|---|---|---|
| 0 | **Screening** (the fast box) | a few thousand sounds spread over the whole range | | the numbers that never move his sound beyond his error bars anywhere in the range (alone or together). They are fixed and reported as *not set by his clip*: the gel could never mold them anyway |
| 1 | **The skeleton** (the frequency-domain forecast, a smooth source) | still sounds, over the whole range | milliseconds | the large regions whose tubes put his resonances nowhere near |
| 2 | **The fast box** | still sounds, then moving | under a second | the regions whose source and breath go nowhere |
| 3 | **The full box**, in rounds | still sounds, then moving | ~30-45 s | each round narrows to where his mouth can be |

- **The rule for every level: a coarse level only throws out; it never decides.** Each level keeps the region
  holding nearly all the mold's weight (99.9 %), widened by that level's own error against the next level up,
  measured. There is no strict pass or fail at a coarse level (nothing passes the ee's yet, so a strict rule would
  throw out everything). The standard form of this is truncated sequential posterior estimation.
- **Proven on fake buns:** a fake's true mouth must never be thrown out at any level.
- **Still before moving:** each sound's steady shape is narrowed first; its movement (which doubles or triples its
  numbers) is added only inside what is left.
- **Spread, not random:** each level's mouths are drawn evenly over its region (quasi-random), so no two are spent
  on nearly the same place.
- **Silent mouths stop early:** a full-box run whose flow is plainly steady (D7: a swing of 5e-14) is stopped within
  a few milliseconds, instead of running to the end. Its silence is kept as an answer: the gel learns from it too.

What it saves: the rough cast becomes nearly free, and the fine cast's full-box sounds fall again (perhaps 2×).
**The floor is the fine cast itself** (his real folds, on the processors): about half a day to a day. Below that,
only more processors help.

**The last round of speed-ups (Da Boss 12-31: "Is there absolutely anything more we could do to not compromise
on quality but make it faster? With the brute forcing, we were doing very inefficient things just because we didn't
get smart."):**

| | Speed-up | Why it loses nothing | Saving (estimate) |
|---|---|---|---|
| 16 | **A pilot first:** the whole mold on one sound (the ũ, the best understood), fakes included, end to end, before anything is built for all 15 | the same method, smaller | catches a wrong design in a day instead of a week; the largest saving left is rework avoided |
| 17 | **The gel learns the fast box first, then only what the full box adds** (trained on fast-box sounds, then finished on full-box ones) | the finished gel is trained and checked on full-box sounds; the full box decides | several times fewer full-box sounds |
| 18 | **Reuse what one anatomy shares:** the nose, sinus, windpipe tree and the head's radiation are the same for every sound and setting of one anatomy; built once per anatomy, and several sounds drawn per anatomy | identical arithmetic, reused | a large part of each tube's cost |
| 19 | **The full box at half the step rate as its own level** (88.2 kHz) for the early rounds; the last round at 176.4 kHz | a level like any other: its error against the full rate is measured and widens its margin; it only throws out | ~2× on the early rounds |
| 20 | **The steady hiss without the folds:** the ɕ, p and t's steady hiss is noise through the tube, exact in the fast box; only their bursts and the voice's starts need time | the same physics (no folds are involved) | 4 of the 15 stretches mostly skip the full box |
| 21 | **Stop as soon as it is done:** no fixed number of rounds; they end when another would no longer narrow the mold beyond what the fakes show is noise | it only stops what would change nothing | a round, often |
| 22 | **The anatomy first from his richest sounds** (the long vowels hold most of his values); the short sounds then learn their own numbers inside the narrowed anatomy | the same evidence, in a better order | fewer sounds for the short ones |
| 23 | **Measure, then speed up:** step 0 profiles where the box's time really goes (as the speed audit did), and the speed-ups are aimed there | | |

After these, the floor is the real folds' run itself. Making that faster without losing detail would mean
rewriting the folds for a graphics card: possible, a big job, worth it only if Da Boss has one.

Considered and **not recommended** (each would lose detail or bias the mold):
- starting the mold from the old fits (it would pull toward mouths that failed);
- chipping away before the mold (it could remove what he needs before we know what that is);
- a statistical stand-in for the full box in the fine cast (it would smooth away the fine details he hears);
- fewer frequencies, or tube answers interpolated between frequencies, in the fine cast.

**The budget (estimates; step 0 measures them):**
- *Corrected 12-31:* the first budget's fine cast was 2.5-3.5 days by its own numbers (9,000-13,500 sounds at
  ~1.5 min on 4 processors), not 2; its total was 4-5 days, not 3-5.
- With 9-13: a full-box sound ~30-45 s (its tube's echoes shared over 10 settings, one run, warm-started); a
  fast-box sound well under a second in batches.
  - the rough cast: ~15 stretches × ~20,000 fast-box sounds: a few hours;
  - the fine cast: ~15 stretches × 2-3 rounds × ~200 full-box sounds: about 1 day;
  - training the gels: hours, overlapped with the box;
  - the proof on fake buns: mostly free (7); a few full-box fakes: hours.
- **All told about 1.5-2 days of machine time**, if step 0 bears this out. If it doesn't, the budget is redone
  before anything big runs.
- *With the four levels (12-31):* **about 1 day**, most of it the fine cast.
- *With 16-23 (12-31):* **about half a day to a day.** The building and checking (the fast box, the gel, the
  levels, the fakes) is now the larger part of the time, which is why the pilot (16) comes first. With a graphics card (14), the rough cast and training shrink further; the fine cast
  (the real folds, on the processors) stays about a day.

## Chipping away (no slower than before)

After the mold, every part and every level of detail of the box is tested, one at a time, largest saving first:
- the wide tube's modes (12 → fewer); the tube's slices (160 → fewer);
- the folds' modes and points (40 modes, 8 × 64 points); the step rate (176.4 → 88.2 kHz);
- the nose and sinus detail; the windpipe tree's depth; the side spaces; where the tube's echoes are cut off.

A part goes only if all three hold:
1. the molded mouth's sounds do not change beyond his error bars, on the gel's own rich measure;
2. the mold does not move (the molded numbers come out the same without it);
3. Da Boss cannot tell them apart in a blind A/B. His ear is final.

Then:
- **His mouth is fixed after the mold,** so his tube's echoes for his key shapes are built once and stored. This is
  the same physics, computed once. A new line then costs only the folds' run, and any new shapes.
- **Target:** a stretch renders no slower than the old engine did (7-14 s a stretch); measured, not assumed.
- **The finished engine is the chipped box exactly** (bit for bit with what was checked).

## Checks before trusting it

- **Proof on fake buns:** fakes made by the full box from known mouths, through his chain. The known mouth must come
  out inside the gel's stated uncertainty as often as it says (inside its 90 % region 9 times in 10).
- **Can the box hold him?** Before he is poured in: is his clip like the box's sounds, by the gel's own measure? If
  it lies outside all of them, the box is missing something, and the mold would be wrong. Then we find what first.
- **After:** the molded mouth's sound against his clip, on everything; then his ear.
- **Seals** before every test and listening file, as always.

## The risks, honestly

- **The gel can only mold what the box can hold.** The "can the box hold him?" check is there to catch this.
- **The gel may learn the big features first and the fine ones poorly,** since the big ones vary most. The input
  keeps the fine detail in its own channels, and the fakes show number by number what the gel can and cannot
  recover. What it cannot recover is reported, not guessed.
- **The estimates may be wrong.** Step 0 measures before anything big runs.
- **Some numbers may stay loose** even at the end (his clip may not hold them). The mold says so; it does not
  invent them.

## The order of work

0. **Measure the speeds** (the fast box, the full box, the tube's echoes) and set the budget. Hours.
1. **Build the box:** every number and its range; the windpipe free; the fast box. Check: the fast box against the
   full box on the same mouths, where they should agree.
2. **Build the gel:** its rich input; the networks; install `sbi` and PyTorch (the fast box is written in PyTorch
   too, 10).
3. **The pilot (16):** the whole mold on the ũ alone, fakes included, end to end. Then Da Boss hears it and decides
   whether to build it out for all 15 stretches.
3b. **Prove it on fake buns**, every level's throwing out included.
4. **Screening** (level 0), then **the rough cast** on his clip (levels 1-2).
5. **The fine cast** (level 3, 2-3 rounds).
6. **Listen** (Da Boss).
7. **Chip away,** and listen again, blind.

Unchanged rules: no post-processing; nothing from his clip in the output; the gel never in the output (it only
measures, as the gold rebuild only judges); each new part an option (off = the old engine, bit for bit); RULE ZERO.
