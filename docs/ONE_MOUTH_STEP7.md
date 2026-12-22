# Step 7 report: the proof on fake recordings

WORKPLAN Step 7, 2026-12-16 06:25-11:26 UTC. A STOP in the workplan; reported here as Da Boss asked, and the work
goes on to what does not need his call.

**Code:**
- `prince_voice/onemouth/identify.py`: a mouth as numbers, its harmonics at his pitches, the Fisher information;
- `scripts/onemouth/step7_identify.py`: near the answer (7.4);
- `step7_confounds.py`: the confounds on purpose (7.5);
- `step7_engine_fake.py`: a fake made by the engine and measured by Step 1's own pipeline (7.1, 7.6);
- `step7_profile.py`: every size of mouth (7.4, far from the answer);
- `step7_multistart.py`: very different starting mouths (7.4, far from the answer);
- `step7_grain.py`: the finest grain by held-back cycles (7.3);
- added after the report: `step7_grain2.py` (wall regions, side spaces, shapes per sound: 7.3);
  `step7_folds_fake.py`, `step7_folds_fisher.py`, `step7_fixed_opening.py`, `step7_harmonic_balance.py`,
  `step7_warm_start.py` (the real folds: 7.5b); `step7_inner_search.py`, `step7_emulator.py`, `step7_fast_full.py`,
  `step7_game_lf.py` (the game: 7.2).

**Numbers:** `analysis/onemouth/step7_identify.json`, `step7_identify_joins_out_20ms.json`, `step7_confounds.json`,
`step7_engine_fake.json`, `step7_profile.json`, `step7_multistart.json`, `step7_grain.json`, and those named in each
section added after the report.

## What was tested, and on what

**The known mouth** (the "truth" of every fake): the stopped model, Steps 2-5's template of his anatomy (tube
9.7 cm, nose, sinuses, pockets, soft walls, his head). Each of his voiced stretches gets an LF pulse (Fant's Rd) and
a level fitted to his clip, so the fake is loud where he is loud and bright where he is bright.

**What the fit may change** (112 unknowns, the same for every test):
- shared by all his sounds: the size (every length ×s, area ×s², volume ×s³, the head ×s), the walls' mass and
  loss, the nose's width, the nostrils' width, the sinuses' volume, the microphone's tilt (dB per octave);
- per sound (9 shapes; the four iː's share one): the width in 8 smooth regions from the folds to the lips, and the
  velum;
- per stretch (12): the pulse's Rd and its level.

**What the fit sees:** his own harmonics, frame by frame (every third frame, so no two share a cycle), up to 8 kHz,
each with Step 1's error bar: 2153 values over his 12 voiced stretches.

**The pulse is LF in the proof only.** The plan says "an LF pulse" for the fakes (5.1). This does not decide the
game's pulse family, which waits on Da Boss's call on the fast pass.

## 7.4 Near the answer: how well his clip pins each number

(Fisher information and Cramér-Rao bounds: the best error bar any fit could get, if the model is right.)

| Shared unknown | Mouth at ×1 (9.7 cm) | ×1.5 (child's size) | ×2 (adult's size) |
|---|---|---|---|
| Size | 0.17 % | 0.10 % | 0.08 % |
| Walls' mass | 12 % | 6 % | 5 % |
| Walls' loss | 14 % | 8 % | 6 % |
| Nose width | 6.5 % | 3 % | 2 % |
| Nostril width | 6 % | 3 % | 3.5 % |
| Sinus volume | 2 % | 1.7 % | 2 % |
| Microphone tilt | 0.11 dB/octave | 0.06 | 0.05 |

**Each sound's widths** (median over its 8 regions):
- at ×1: iː 0.6 dB, ũ 1.2, ã 2.5, the n's 3.6-9.7, ɐ˞ 6, ɹ 14;
- the m's inside is not pinned at all (hundreds of dB). The lips are shut, so only its lip region (0.8 dB) and its
  nose show. That is physics, not a fault: no recording of an m can show the closed mouth behind the lips.
- At ×1.5 and ×2, everything is pinned better (medians 1.4 and 1.0 dB), because a bigger tube puts more
  resonances among his harmonics.

**Each pulse's Rd:** 0.01-0.07.

**The weakest directions** (what the clip cannot separate):
1. the m's inside;
2. then ɹ's and ɐ˞'s front-and-lips combinations;
3. then the n's mouths behind the closure.

**Named confounds** (correlations; ±1 = cannot be told apart, 0 = independent):

| Confound | ×1 | ×1.5 | ×2 |
|---|---|---|---|
| Size vs any sound's widths | −0.33 (iː) at most | −0.49 (iː) | −0.34 (iː) |
| Walls' softness vs size | 0.00 | +0.40 | +0.18 |
| Nose vs side spaces | −0.01 | +0.11 | −0.24 |
| Nostrils vs nose | −0.89 | −0.58 | −0.76 |
| Microphone vs size | −0.65 | −0.46 | −0.34 |
| **Pulse (Rd) vs its sound's widths** | **up to −0.81** | **up to −0.87** | **up to −0.83** |

**The main confound is the pulse versus the tube.** A sound's Rd and its widths trade against each other. Each is
still pinned, because the same mouth says other sounds with other pulses.

**Caveats:** these are local, straight-line bounds. They assume the model is right, the error bars are right, and
there is no room or codec. The rest of Step 7 tests exactly those assumptions.

## 7.1 and 7.6: a fake made by the engine, measured by Step 1's own pipeline

**The fake:**
- the known mouth in Step 2's 176.4 kHz engine, each sound set up exactly as Step 5 checked it;
- driven by an LF flow, one pulse per period of **his own** glottal closure times (his timing, pitch and jitter),
  with 0.25 dB of shimmer;
- his voiced stretches only, each joined to the next with a 20 ms crossfade;
- scaled to his level, with background noise of his pause's spectrum and level.

Step 1's pipeline then measured it exactly as it measured his clip: marks, frames, harmonics, error bars.

**Read back at the true mouth** (the calculator in the engine's own form, which Step 5 showed matches the engine):

| Frames used | Values | Misfit per value (1 = honest) | Beyond 3 error bars (0.27 % by chance) |
|---|---|---|---|
| all | 2816 | **12.7** | **9.8 %** |
| more than 40 ms from a join | 964 | 1.0 | |
| 20-40 ms from a join | 837 | 1.7 | |
| within 20 ms of a join | 1015 | **33** | |
| all but those within 20 ms of a join | 2178 | **0.63** | **0.23 %** |

- **The joins are the whole problem.** A frame's 3-cycle window that straddles a join hears two shapes at once,
  and a model with one steady shape per sound cannot make that.
- The three later iː's have no join, only their own start and end. They read back at 0.6-1.0 per value with every
  frame.
- **Away from the joins, the error bars are honest** (a little generous: 0.63 per value), and **the 3-error-bar
  margin keeps the true mouth** (0.23 % of values beyond 3 bars, as chance predicts).

**The mouth fitted from the truth, joins left out:**
- size +0.04 % (half its error bar);
- every shared unknown within 1 error bar, except the walls' mass (2.9);
- 1 of 72 widths beyond 3 bars (chance: 0.2).
- **The engine-made, pipeline-measured fake gives back the mouth that made it.**

With the joins left in, the size still came back (+0.08 %, 1.1 bars). The microphone tilt (8 bars), walls (4.6) and
nose (4.5) were pulled off, and 32 of 72 widths were beyond 3 bars.

**What this means for his clip:**
- **Frames at the joins must either be left out or the joins must be modelled.**
- Left out (20 ms each side): his clip keeps 1750 of 2153 values. The vowels stay pinned (at ×1: iː 0.7 dB, ã 3.4,
  ũ 2.5, ɐ˞ 7.3). **The short consonants lose almost everything** (the n's 27-108 dB, ɹ 258 dB): their
  information is in their joins.
- So the game must make each sound's joins, the mouth moving from one shape to the next, as the plan's rounds
  already say ("the joins into the m before and the n after").
- His joins take 9-42 ms (Step 6), longer than the fake's 20 ms. They will matter more.

**A limit of this fake: its error bars came out half of his** (median 0.5-1.5 dB against his 1.5-2.9 dB).
- His cycles vary more than a perfectly steady mouth with his jitter does: his mouth moves within a sound, he
  breathes through the folds, and the codec is there.
- So this fake is cleaner than he is. It tests the chain, not his variability.

**7.6: the same fake through a room and a codec** (in the time domain, as his clip may have come; frames at joins
left out; the codec is ffmpeg's AAC on two channels, the bracket Step 6 found for his):

| Chain | The true mouth: misfit per value | Values beyond 3 bars (0.27 % by chance) | Worst band | Size read back | Largest shifts |
|---|---|---|---|---|---|
| none | 0.63 | 0.23 % | | +0.04 % | walls 2.9 bars; 1 width |
| AAC 96 kbit/s | 1.75 | 3.1 % | 4-8 kHz (2.6) | +0.17 % | walls 2.5; 5 widths |
| AAC 64 kbit/s | 1.91 | 3.8 % | 4-8 kHz (3.3) | −0.04 % | walls' loss 2.3; 10 widths |
| room 20 dB below | 1.85 | 4.9 % | 0-1 kHz (5.4) | +0.13 % | walls 6.2, nose 4.7; 15 widths |
| room 15 dB below | 3.64 | 9.0 % | 0-1 kHz (11) | +0.39 % (3.6 bars) | nose 5.3; 13 widths |
| room 15 + AAC 64 | 3.83 | 10.8 % | 0-1 kHz (7.9) | +0.06 % | walls' loss 7.9; 28 widths |

- **With a room or a codec, the 3-error-bar margin would throw out the true mouth.** 3-11 % of its values fall
  beyond 3 bars, where chance allows 0.27 %.
- The room hits the low harmonics: their error bars are the smallest, and a room's echo makes each one rise and
  fall as his pitch glides. The codec hits 4-8 kHz.
- In the time domain the room costs more than 7.5's steady estimate (which assumed each harmonic steady).
- **The size still comes back** (within 0.4 %) in every case. The walls, nose and fine widths do not.
- On his clip, whose error bars are about twice this fake's, the same effects are about half as many bars.
- **So the margin must allow for the chain.** Widening each error bar by the chain's share (about 1.3-2× on this
  fake) would keep the true mouth. That changes the yardstick, so **it is Da Boss's call** (flagged in Step 6, now
  backed by this test).

## 7.5 The confounds, tested on purpose

Each fake changes ONE thing; the mouth is then fitted from the truth with the same noise draw:
- "Shows" = how much worse the best fit is than with nothing changed. The misfit itself varies by about ±66 from
  one noise draw to the next, so a rise under ~200 (3 times that) could not be noticed in a real reading.
- Shifts are in each unknown's own error bars.

| Changed | Shows | Size read | Mistaken for |
|---|---|---|---|
| Nothing | 0 | −0.23 % (1.4 bars) | nothing: 1 of 72 widths beyond 3 bars (chance) |
| Walls 2× heavier | 0 | +0.05 % | recovered: the walls' mass moves 9.1 bars (its true change) |
| Sinuses 2× bigger | +1 | +0.19 % | recovered (34 bars) |
| Nose 1.5× wider | −1 | +0.12 % | recovered (7.9 bars) |
| Microphone low cut (80 Hz) | 0 | 0 | nothing |
| **Microphone: a 3 dB bump at 3 kHz** | **+61 (invisible)** | **−0.64 % (5 bars)** | microphone tilt (7 bars), 5 widths |
| Room 20 dB below (T60 0.3 s) | +532 | +0.11 % | little: everything within 1.7 bars, 2 widths |
| Room 15 dB below | +1654 | +0.26 % | nose (2.6 bars), 3 widths |
| **Pulse: sharper closure (Ra ×0.5)** | **+102 (invisible)** | **−0.51 % (4.5 bars)** | **microphone tilt (16 bars)**, walls' loss (3.7) |
| Pulse: softer closure (Ra ×2) | +620 | +0.39 % | microphone (8), nostrils (8), nose (6), sinuses (5), 12 widths |
| Pulse: more symmetric (Rk ×1.3) | +1226 | +0.09 % | nostrils (16), walls (8), nose (7), microphone (6.5), 20 widths |
| Pulse: slower opening (Rg ×0.85) | +5333 | −0.72 % | microphone (11), nostrils (7), 10 widths |
| Tube 10 % longer, same widths | +1026 | **+4.2 %** | size (24 bars), microphone (16), 15 widths |
| Tube 10 % shorter, same widths | +1308 | **−4.9 %** | size (32 bars), walls (20), microphone (18), 18 widths |

**What it says:**
1. **Inside the family, every change comes back** (walls, sinuses, nose) with the size untouched. Wall softness vs
   size and nose vs side spaces are not confounds here.
2. **A room 15-20 dB below shows itself** (as misfit the mouth cannot explain) and barely moves the mouth. So the
   room is not a dangerous confound. But at his clip's possible room level (Step 6: at least ~15 dB below), **the
   true mouth's misfit grows by 25-80 %**. The margin must allow for it, or the true mouth may be thrown out.
   (This is the error-bar widening flagged in Step 6, still awaiting Da Boss's call.)
3. **The microphone is a real confound.** A gentle 3 dB colouring at 3 kHz is invisible, and the mouth is read
   0.6 % small. The microphone's smooth tilt soaks up anything spectral that is smooth.
4. **The pulse's shape is a real confound.** A pulse off Fant's line is usually visible, but a sharper closure is
   not. Every pulse change moves the microphone tilt (6-16 bars) and the nostrils. **The size stays within 0.4-0.7 %
   in every case**: the size is robust; the microphone, nostrils and fine widths are not.
5. **Tube length versus overall size: the family is missing an unknown.** A tube 10 % longer with the same widths,
   nose and head is visible (+1026), and is read as a mouth 4 % bigger. **The game needs the tube's length as its
   own unknown**, apart from the overall size (which also scales the nose, sinuses and head).
   - Checked near the answer with the length added (`step7_identify_free_length.json`): his clip still separates
     them.
     - At ×1: length to 0.6 %, size to 0.33 % (was 0.17 % without the length). Their correlation is −0.86:
       strong, but not 1.
     - At ×2: length 0.15 %, size 0.12 %.
   - Every other bound is unchanged.

## 7.5b Real folds in place of the LF pulse (added after the report; `step7_folds_fake.json`)

Everything above used Fant's LF pulse, in the fakes and in the fits. The workplan's fakes (7.1) are "each with
folds". So this test makes the fake with the ledger's own folds and reads it with Step 7's LF model.

**The fake:**
- the known mouth (the template, size ×1), every sound with its windpipe and airway tree;
- the ledger's folds (r5, cover08, Step 3c's settings), coupled to each sound's whole anatomy by the full pass
  (Step 4.2);
- **at every frame the fit sees, the folds tuned to that frame's own pitch** (stiffness; on two n's the folds
  were silent at Step 3c's push, so the push was raised until they sang: ×1.3-1.7). Every one of the 131 frames
  sang, within 0.3 % of his pitch;
- the folds' flow, harmonic by harmonic, through the same mouth to the microphone, at his frames and harmonics,
  his level, and noise from his error bars (`step7_folds_pulses_frames.json`).

**1. The folds' pulse is not an LF pulse** (`step7_folds_pulses.json`):
- The folds' own flow carries ripples of ±5-14 dB, at the tube's resonances. This is his tube pushing back on
  the folds (source-tract interaction, Step 4.2's "the anatomy reshapes the folds' own pulse").
- The nearest LF pulse misses each stretch's folds pulse by **3.7-6.5 dB rms** (harmonics below 5 kHz). His
  error bars are 0.7-2.2 dB.
- A textbook fix (the LF pulse times the tube's loading of a glottal resistance and inertance, fitted per
  stretch) closes only part of it: 2.6-5.4 dB rms.

**2. Read with LF pulses, the folds-made fake gives the wrong mouth:**

| | per value (1 = his noise) | beyond 3 error bars |
|---|---|---|
| the true mouth, each stretch's best LF pulse | **14.7** | 33 % |
| the whole mouth fitted (LF) from the truth | 5.4 | 16 % |
| for comparison: the true mouth, the folds' own pulse | 1.0 | 0.3 % |

The fitted mouth:
- **size +3.5 %** (21 error bars off);
- widths moved by a median of 5.7 dB; 22 of the 72 width unknowns beyond 3 error bars;
- the tube's first region, just above the folds, narrowed in 8 of 9 sounds (−4 to −15 dB): the fit bends the
  tube to fake the folds' ripple;
- the walls' loss −12.6 error bars, the sinuses −7.9.

**3. On some sounds these folds never settle into a repeating cycle.** Run 1.25 s with no noise at all:

| Sound | jitter | change from one 3-cycle frame to the next | his own jitter (Step 1) |
|---|---|---|---|
| ɹ | 0.74 % | 3.0-5.0 dB (3× his error bars) | 0.3-0.4 % |
| ɐ˞ | 0.81 % | 2.8-5.3 dB (2×) | 0.3 % |
| ã | 0.25 % | 0.2-1.6 dB (0.5×) | 0.5 % |
| ũ, iː, n, m | < 0.01 % | < 0.1 dB | 0.2-0.8 % |

- On the ɹ and ɐ˞ the coupled folds and tube are irregular by themselves: deterministic, not noise. This is the
  template's mouth at Step 3c's settings, not a claim about his.
- On ũ, iː, n and m the folds are far steadier than he is. These runs leave out the air's turbulent push on the
  folds (the ledger's rung has it), which would add jitter.

**What it says:**
1. **Step 7's proof holds for an LF source.** With his real folds, a judge that uses LF pulses would throw out the
   true mouth, and its best fit would be a wrong mouth 3.5 % off in size.
2. **The game must make each candidate's pulse with that candidate's own folds on its own tube** (the full pass),
   as the workplan already says ("each with folds"). No fixed family of pulse shapes can stand in, because the
   ripple belongs to the tube.
3. **This corrects my fast-pass proposal** (Step 4 report, section 6). "Any pulse real folds could make" was to
   be measured as a pulse shape, apart from the mouth. But the folds' pulse depends on the mouth they push
   against. A fast pass that ignores this would either throw out the true mouth or, to keep it, allow almost
   any ripple and eliminate nothing. A revised proposal is in "What Step 7 asks of the game", item 7. It is still
   Da Boss's call.
4. **A candidate's sound can be a spread, not one value.** Where its folds are irregular (or have turbulence),
   the game must compare his frames with the spread of the candidate's frames, its own variation added to his
   error bars.

**5. Can a fast pass keep the folds' physics?** (`step7_fixed_opening.json`, `step7_harmonic_balance.json`)

The tube changes the folds' pulse in two ways:
- **the flow:** the same opening passes a different flow, because the tube's pressures above and below it
  change the push across it;
- **the folds' motion:** those pressures push on the tissue, so the folds open differently.

If the second were small, the folds' openings could be computed once per fold setting, and each candidate would
need only the flow through them against its own tube. Two tools were built and checked for this:
- the full pass with the folds' opening recorded sample by sample, and the flow re-solved through a recorded
  opening against another tube (`step7_fixed_opening.py`);
- **a harmonic-balance solver** (`step7_harmonic_balance.py`). It finds one steady period of the flow through a
  given opening at once, by Newton's method:
  - the tube enters as the calculator's impedances at the harmonics, windowed exactly as the full pass's
    reflection kernels;
  - every strip uses the full pass's own flow law.

**The solver is exact.** With a tube's own opening it gives that full pass's flow to **0.03-0.26 error bars rms**
(worst 0.04-0.86), in 0.1-5 s per frame (not yet tuned for speed).

**But the folds' motion does depend on the tube** (tube B = tube A changed, the folds at his pitch; in his error
bars, rms and worst):

| Sound, change | The tube changes the pulse by | Fixed opening (A's on B) misses by |
|---|---|---|
| ũ, widths ±2.6 dB | 0.45 / 1.2 | 0.15 / 0.34 |
| ũ, size ×1.05 | 0.92 / 1.6 | 0.15 / 0.40 |
| m, widths | 1.61 / 4.4 | 0.21 / 0.48 |
| iː, widths | 1.19 / 3.3 | 0.45 / 1.87 |
| ũ's folds on the iː's tube | 1.39 / 3.1 | 0.70 / 1.34 |
| n (0), widths | 0.68 / 1.6 | 0.61 / 1.35 |
| n (2), widths | 26 / 88 | 26 / 88 |

- On the ũ and m a fixed opening carries most of the tube's effect. On the iː and the first n it carries little.
- On the second n, whose folds needed 1.7× the push to sing at all, the changed tube changes how the folds move
  altogether. **Near the threshold of singing, the folds answer the tube strongly.**
- In the time domain, a fixed opening saves only half the cost: the tube's echoes cost as much as the tissue.

**So no shortcut that freezes the folds' motion is safe everywhere.** The game must move each candidate's folds
against its own tube (the full pass, ~1-4 s per frame), or a fast pass must also solve the folds' motion, for
example by harmonic balance of the whole folds and flow. That is not built yet.

**6. Near the answer, with the folds: tried, and not a bound** (`step7_folds_fisher.json`,
`step7_folds_fisher_stepcheck.json`).
- **The test:** the Fisher information taken through the full pass itself.
  - Every derivative is a pair of full-pass runs per frame (0.8 s each, read over the last 0.3 s), 7 sounds,
    120 frames, 93 unknowns.
  - The ɐ˞ and ɹ are left out: their folds never settle.
  - The unknowns include the folds' push per stretch, their rest gap and damping. Each frame's stiffness is
    whatever makes his pitch there.
- **Its numbers look far tighter than with LF pulses** on the same frames: size 0.06 % (LF: 0.27 %), length
  0.08 % (0.48 %), the inside of the m pinned to 2-12 dB (LF: not at all). That would be because the folds' pulse
  also carries the tube's input impedance, a second view of the mouth.
- **But the derivatives fail a step check.** Eight columns were recomputed at half the step:

| Column | Step against half step | What it means |
|---|---|---|
| iː width (region 4) | agree to 5 %, correlation 0.999 | clean |
| size, on the ũ | correlation 0.75; one frame's pitch jumps | mixed |
| ũ width, m width, damping | correlated 0.94-0.998, but halving the step halves or quarters them | nonlinear at these steps |
| ã width, the folds' rest gap | correlation 0.1-0.5, signs change frame to frame | noise |

  Noise and nonlinearity both inflate a Fisher information. **So these bounds are not claimed.**
- **What it does show:** with real folds, his sound responds to the mouth roughly in places. Near the folds'
  thresholds and where they do not settle, a small change of mouth can change the folds' behaviour. A method that
  needs smooth slopes (Fisher bounds, a downhill fit) cannot be trusted there. The game's elimination by margins
  needs no slopes. The proof of uniqueness with the folds has to be done the game's way: blind recovery on folds-made
  fakes (7.2).

**7. The full pass can be cheaper** (`step7_warm_start.json`). In the game, a candidate's folds can start from a
neighbour's settled state instead of from rest.
- Run 0.2 s from a neighbour's state (a width ±0.9 dB, the size 2 %, even the ũ's folds moved onto the iː's tube),
  they match a cold 0.8 s run to **0.001-0.003 error bars rms** (worst 0.008), the pitch to 0.003 %. That
  includes the n near the folds' threshold.
- Cost: 0.5-0.8 s per frame against 2-4.5 s cold: about 5× cheaper.
- 0.12 s was enough on 5 of 7 sounds (the m and that n need 0.2 s).

## 7.4 Far from the answer: every size of mouth (`step7_profile.json`, `step7_profile.png`)

**The test:**
- The fake: the known mouth (tube 9.7 cm) at his pitches and harmonics, with noise from his error bars.
- The size is fixed at each of 25 values spanning the game's tube lengths, 4 to 20 cm.
- Everything else is fitted: every width of every sound, the velum, walls, nose, nostrils, sinuses, the
  microphone, each stretch's pulse and level.
- Two starts at each size:
  - the true mouth's shapes at that size ("scaled");
  - the best fit at the neighbouring size, walking outwards from 9.7 cm ("path").
- The best misfit at each size is the profile (Raue et al. 2009).

![the profile](../analysis/onemouth/step7_profile.png)

**Results:**
- **One dip, at the true size** (misfit 2077).
- The nearest sizes: 9.26 cm (4.5 % small) is +227 worse, and 9.93 cm (2.4 % big) is +368. Both are just beyond
  what a reading could notice (+200).
- **Every other size, from 4 to 20 cm, is worse by 1350 or more.** No second dip: no look-alike mouth of another
  size.

**Limits:**
- Each size had two starts, each capped at 150 steps, so each point is the best found, not proven best. A size
  could do somewhat better with more searching. This is why the many-starts test below also runs.
- The profile's own random starts (2 per size) were dropped after the scaled and path starts finished. The
  many-starts test does the same job with more starts.
- The bump at 17.4 cm is a start that stalled, not a feature.

**What it says:** at this fake's noise, the clip fixes the size to within about ±3-4 % even by the loose test
("could a reading notice?").
- By the usual statistical test (95 %: misfit +3.8), the dip is much narrower: Step 7.4's near-answer bound,
  0.17 %.
- The dip is lopsided: smaller sizes cost less than bigger ones.

## 7.4 Far from the answer: very different starting mouths (`step7_multistart.json`)

**The test:**
- The same fake as the profile (the known mouth, tube 9.7 cm, noise from his error bars), and the tube's length free
  as its own unknown.
- 113 unknowns, all fitted together.
- 200 starts, none of which knows the answer:
  - size anywhere from 4 to 20 cm (the game's spread);
  - length 20 % shorter to 25 % longer than the size says;
  - random widths for every sound, random walls, nose, nostrils, sinuses, velum and microphone;
  - a random pulse for every stretch.
- Each start walks downhill, at most 120 steps (`scipy` least squares, trust region).
- Each end is sorted by its misfit against the true mouth's (2075):
  - **true mouth:** inside the joint 95 % region (+139 for 113 unknowns);
  - **near miss:** within +200 (what a reading could notice), same size and length within 3 error bars;
  - **look-alike:** within +200 but a different size or length;
  - **worse:** +200 or more.

**Results:**

| End | Starts | Which |
|---|---|---|
| true mouth | 1 | seed 6: +18, size −0.42 %, length −0.50 % |
| near miss | 1 | seed 24: +192, size −0.15 %, length −1.10 % |
| look-alike | **0** | |
| worse | 198 | the next best +207 to +444, all within 2 % of the true size and 3 % of the length |

- **No start ended at a different mouth that fits as well.** Every end within +500 has the true size to within
  2 % and the true length to within 3 %.
- **The best end at a really different mouth is +737 worse:** seed 71, the whole head 19 % smaller and the mouth's
  tube 27 % longer for that size, so about the same tube length (+3 %) with narrower widths, a smaller nose and
  smaller sinuses. The clip tells it apart easily.
- Every other end 5 % or more off in size or length is worse still.

**Where the starts ended, by starting size** (size relative to the true mouth):

| Start size | Starts | Ended within +200 | Ended with the size within 1 % | Median misfit at the end |
|---|---|---|---|---|
| ×0.4-0.7 | 33 | 0 | 0 | +3451 |
| ×0.7-0.9 | 25 | 0 | 0 | +1839 |
| **×0.9-1.1** | 24 | **2** | **9** | +1523 |
| ×1.1-1.4 | 33 | 0 | 0 | +3232 |
| ×1.4-2.1 | 85 | 0 | 0 | +5224 |

- **Only starts within about 10 % of the true size reached it.** No start farther out ended within 1 % of the
  size.
- Even from near the right size, most starts stalled: 22 of the 24 ended more than +200 worse, and 17 more than
  +700 (up to +7000), held there by their random widths, walls or velum.
- 116 of the 200 starts stopped at a low point of their own (a local minimum); 84 used up their 120 steps while
  still moving.

**What it says:**
1. **No look-alike mouth was found.** Two different searches agree:
   - the profile, which fitted every size from 4 to 20 cm;
   - these 200 blind starts.

   Neither found a mouth of another size or length that fits his kind of clip as well as the true one.
2. **But a fit that only walks downhill from one start does not find the true mouth.** The misfit landscape has
   many low points. A start must already be close in size (within ~10 %) and then also lucky in its widths.
   - This is the same thing 7.3 found with fine detail.
   - **The game's many spread-out candidates, and its rounds, are what get there,** not one fit.
3. **Limits:**
   - 120 steps each, so some ends were still moving.
   - One fake, at one size, with the calculator (not the engine).
   - A look-alike could hide where no start landed. The profile covers the size; the widths are covered only by
     these starts.

## 7.3 The finest grain (`step7_grain.json`)

**The test:**
- Two known mouths:
  - **"detailed":** each sound's width moved by random bumps on 16 regions, 25 % rms (detail the template lacks);
  - **"plain":** the template itself.
- His frames are split into two sets that share no cycle: every 6th frame from the first (1112 values, for
  fitting) and every 6th from the fourth (1041 values, held back).
- The mouth is fitted with 4 to 24 width regions per sound, starting from the template; everything else is free.
- Each fit then predicts the held-back cycles. **The grain kept is the one that predicts them best.**

**Misfit on the held-back cycles** (the true mouth's own is 1033 on both; lower is better):

| Regions per sound | Detailed mouth: held back | Size read | Plain mouth: held back | Size read |
|---|---|---|---|---|
| 4 | 1982 | +1.6 % | **1111** | +0.15 % |
| 6 | 1445 | +0.4 % | 1152 | 0.0 % |
| 8 | 1419 | +0.2 % | 1226 | +0.2 % |
| 12 | **1372** | +1.1 % | 1269 | −1.0 % |
| 16 | 1421 | +2.3 % | 1287 | −0.9 % |
| 24 | 1425 | +1.9 % | 1345 | −1.0 % |

**What it says:**
1. **The held-back cycles choose the grain the right way:**
   - For the plain mouth, the coarsest grain wins: finer grain only fits noise. On the fitted half the misfit falls
     (949 → 902) while the held-back misfit rises (1111 → 1345). **The test refuses detail that isn't there.**
   - For the detailed mouth, 12 regions wins: close to its true 16.
2. **But on the detailed mouth no fit found the true mouth.**
   - Each fit settled at a mouth that matches the fitted half nearly as well as the truth (1043-1081 against
     1033: too close for a reading to notice), but predicts the held-back half far worse (1372-1982 against 1033).
     Its size is 0.2-2.3 % off.
   - With fine detail and half the cycles, **there are look-alike mouths, and the held-back cycles expose
     them.** That is why the plan referees with held-back cycles.
   - These fits started from the template, 25 % away in width. Like the starts far from the answer (7.4), a fit
     that only walks downhill from one start gets stuck. The game's many spread-out candidates are needed.
3. **Too fine a grain lets the noise move the size.** On the plain mouth with 12 or more regions, the fit started
   at the true mouth drifted to a size 1 % off by fitting noise.
   - So the size is pinned to a few tenths of a percent only at the right grain. Too fine (or a look-alike) costs
     1-2 %.
   - The grain must be chosen by held-back cycles before the size is read.

### The rest of the grain: wall regions, side spaces, shapes per sound (added after the report; `step7_grain2.json`)

The same test, one kind of detail at a time, the widths at 8 regions per sound and everything else free. For each
kind, a "detailed" known mouth that has the detail and a "plain" one (the template) that does not. The true mouth's
own held-back misfit is 1033 throughout; lower is better.
- **Wall regions:** the walls' mass and loss in 1, 2, 4 or 8 smooth regions along the tube. The detailed mouth has 4,
  each about ×2 from the next (worth 296 in misfit on the fitted half).
- **Side spaces:** 0, 1 or 2 extra necks-into-cavities on the tube, each with its place, neck and volume unknown.
  The detailed mouth has one a quarter of the way up, with a dip at 2542 Hz (worth 1095). Each new side space was
  tried from 10 starts; the start that fits the fitted half best is the one kept (the held-back half never chooses).
- **Shapes per sound:** 1, 2 or 3 key shapes per sound, the widths moving between them across the sound. In the
  detailed mouth each sound's end shape differs from its start by 0.2 in log width per region (worth 418).

**Fitted half / held back / size read:**

| Grain | Detailed mouth | Plain mouth |
|---|---|---|
| walls in 1 region (the game now) | 955 / 1269 / +0.60 % | 931 / 1218 / +0.47 % |
| walls in 2 regions | 946 / 1219 / +0.31 % | 930 / 1211 / +0.44 % |
| walls in 4 regions | 925 / 1233 / −0.03 % | 922 / 1191 / +0.19 % |
| walls in 8 regions | 921 / 1212 / −0.14 % | 913 / **1393** / −0.10 % |
| no extra side space | 994 / 1283 / +0.47 % | 931 / 1218 / +0.47 % |
| 1 extra side space | 922 / **1188** / +0.75 % | 919 / 1179 / +0.41 % |
| 2 extra side spaces | 914 / 1222 / +0.80 % | 907 / 1257 / +0.38 % |
| 1 shape per sound (the game now) | 994 / **1291** / +0.39 % | 931 / **1218** / +0.47 % |
| 2 shapes per sound | 847 / 1572 / +0.34 % | 844 / 1518 / +0.42 % |
| 3 shapes per sound | 771 / 2507 / +0.23 % | 771 / 2493 / +0.33 % |

**What it says:**
1. **One shape per sound.** The held-back cycles refuse a sound's shape moving within it, even on the mouth whose
   sounds really move: with half his frames the motion is not pinned. Two key shapes per sound add 81 unknowns; they
   take 147 off the fitted half and add 281 to the held-back half. So a candidate keeps one shape per sound, and its
   motion lives at the joins (item 1 of "What Step 7 asks of the game").
2. **A side space the template lacks is found by its dip, not by its place.**
   - The kept fit found the detailed mouth's side space at 2543 Hz (true 2542), with about the right neck and volume,
     but 16 % of the way up the tube (true 25 %). Another start put it at 73 % with nearly the same dip, and fitted a
     little worse (954 against 922).
   - The held-back cycles choose it over none (1188 against 1283), and refuse a second (1222).
   - But on the plain mouth they also preferred a spurious one: a 2.1 kHz "side space" at the lips, 1179 against
     1218.
3. **Wall regions are not seen at this size.** The held-back misfits for 1-8 regions lie within 1191-1269 on both
   mouths, in no order that follows the truth. The one clear verdict is against 8 regions on the plain mouth
   (1393).
4. **The size reads +0.1 to +0.8 % in every fit here** (the true mouth's error bar on this half of his frames is
   about 0.4 %). No grain choice moved it by more than about 0.5 %.

**How big a held-back difference means anything?**
- These fits are finished. Rerun with tolerances a million times tighter, they stop at the same misfits: 931 /
  1218, 955 / 1269 and 919 / 1179. Walls in 4 regions on the plain mouth move only from 922 / 1191 to 917 / 1188.
- Yet the plain mouth, fitted from the truth itself, predicts its held-back cycles 185 worse than the truth does.
  Fitting noise with 112 unknowns costs more than 112 here.
- A few unneeded unknowns can take back 30-40 of that (1218 → 1179-1191) by chance.
- **On 4 more noise draws** (`chance` in the same file), 4 wall regions against 1 on the plain mouth moved the
  held-back misfit by −27 (the first draw), +40, −19, +4 and +5. The truth's own held-back misfit varies from
  980 to 1096 between draws, and the fits' excess over it from 109 to 306.
- **So a finer grain should be kept only when it beats the coarser by more than about 80** (three times that
  spread; Da Boss's call, as with the elimination rule). By that margin:
  - widths: the detailed mouth's finer grain is kept (500 or more better than 4 regions), the plain mouth's refused
    (as in the table above);
  - one shape per sound (two lose by 280 or more);
  - the side space on the detailed mouth is kept (95 better than none), the spurious one on the plain mouth refused
    (39);
  - the walls stay in one region.
- **The test's power is limited.** A real detail worth 296 on the fitted half (the walls) was not seen, and the
  detailed mouth's moving shapes (worth 418) were refused. The held-back test protects against detail the clip
  cannot pin, so it can also miss detail that is really there, as cross-validation always can.

## 7.2 Blind recovery and the game

**Not run yet: it needs the game.** The workplan's 7.2 plays the whole elimination game on each fake with the
answer hidden, and the game does not exist yet. Its fast pass waits on Da Boss's call (Step 4 report, section 6).

**What stands in for it here:**
- the size profile: every size from 4 to 20 cm, the answer not used beyond the starting shapes;
- the many starting mouths, none of which knows the answer.

Together they ask the same question as blind recovery: does a mouth other than the true one fit as well?

**A first piece of it, with the real folds: the game's inner search on the ũ** (`step7_inner_search.py`;
`step7_inner_search.json`, `step7_inner_search_basin.json`; added after the report).

The plan (6.1) gives each candidate "a quick inner search" for its best shape of each sound, its own folds
vibrating in it. Since 7.5b, that search must move the folds against every shape it tries.

**The fake:** the known mouth's ũ (11 frames, 177 values), the folds settled and tuned to his pitch at each frame,
his noise. Re-evaluated by the search's own machinery, the truth scores 1.00 per value.

**The search:**
- it moves the ũ's 8 width regions, the velum, and the folds' push, rest gap and damping; each frame's stiffness is
  whatever gives his pitch (to 0.02 %);
- every try is the full pass at every frame, the folds started from the last accepted try's settled state;
- downhill (least squares), slopes from coarse steps.

| Candidate, start | per value at the start | at the end | beyond 3 bars | time |
|---|---|---|---|---|
| true anatomy, widths 0.9 dB off | 1.49 | **1.18** | 0.6 % | 4 min |
| true anatomy, widths 1.7 dB off | 2.05 | **0.94** | 0 % | 10 min |
| true anatomy, folds' settings off (push ×1.2, rest gap +0.002 cm, damping ×1.2) | 11.0 | **6.91** | 23 % | 8 min |
| true anatomy, both off (widths 2.6 dB) | 10.1 | **5.96** | 17 % | 7 min |
| wrong anatomy, size ×1.08, from the truth's ũ | 3.0 | 1.96 | 2.8 % | 10 min |

**What it says:**
1. **The widths are found downhill** from at least 1.7 dB off.
2. **The folds' settings are not.** From folds' settings that were off, the search bent the widths by up to 5 dB to
   compensate and never moved the push back (it stayed ×1.2). This is the pulse-versus-tube confound again, now with
   real folds: a false dip where the folds and the tube make up for each other. A game using this search would
   **throw out the true mouth.**
   - So the inner search must spread its tries over the folds' settings (push, rest gap, damping) and fit the
     widths downhill inside each. That multiplies its cost by the number of fold settings tried.
3. **One sound does not pin the size.** A mouth 8 % too big reached 1.96 per value with 2.8 % of its values beyond
   3 bars. On the ũ alone it might well survive. The later rounds (every sound sharing one anatomy and one set of
   folds) must remove it. That is the plan's design, and the reason for its rounds.
4. **Cost:** 4-10 minutes per search of one sound on 4 cores, 1200-3400 full-pass runs. Multiplied by a spread of
   fold settings and by thousands of candidates, the game as written would take weeks on this machine.
   - Emulators are the usual remedy in history matching (Vernon et al. 2010): a statistical stand-in for the
     simulator, trained on a few hundred runs, with its own uncertainty added to the margin.
   - Adding one would change how the game judges, so it is **Da Boss's call** ("What Step 7 asks of the game",
     item 10).

**Could an emulator stand in for the full pass?** (`step7_emulator.py`, `step7_emulator.json`; evidence for Da
Boss's call, nothing judged with it.)
- **The test, on the ũ of the same fake:**
  - the 12 unknowns of a candidate's ũ (widths ±3 dB, velum ×0.5-1.5, push ×0.8-1.25, rest gap 0.012-0.020 cm,
    damping 0.045-0.08);
  - the full pass at 300 spread-out points (40 minutes);
  - a Gaussian-process emulator on the levels' 25 main patterns;
  - judged on 60 held-back random points and 20 near the truth.

| | 60 random mouths | 20 near the truth |
|---|---|---|
| misses the full pass by (rms / median) | 1.5 / 0.53 error bars | 1.4 / 0.53 |
| its own stated uncertainty (median) | 1.1 | 1.0 |
| values beyond 3 of its stated uncertainty (honest: 0.3 %) | 2.1 % | 0.5 % |
| mouths that fit (under 2 per value) | 0 | 19 |
| fitting mouths it would rule out | — | **0** |
| misfitting mouths it rules out (first wave) | 39 of 60 | 0 of 1 |

- **Safe here, and useful:** it never ruled out a mouth that fits, and it removed two thirds of the misfits from
  300 runs. That is how history matching works in waves: each wave's survivors get a new emulator, trained where
  they are.
- **Its limits:**
  - its misses are larger than ideal, and its stated uncertainty is too small in the tails (2.1 % beyond 3 against
    0.3 %);
  - 25 patterns keep only 93 % of the levels' variation, and up to 42 % of a pattern is treated as noise (the
    roughness of 7.5b);
  - it was safe here with history matching's "third-largest value" rule (below) and its own uncertainty added.
    Every survivor would still be rechecked by the full pass.

**Could the full pass itself be made faster?** (`step7_fast_full.py`, `step7_fast_full.json`; evidence for the
game's-size option (c), nothing used.)
- **Where its time goes:** the folds' mechanics take about 70 %, the tube's echoes (the reflection kernels) about
  30 %. The folds' 40 modes lie at 140-610 Hz at his stiffness, and the game reads only up to 8 kHz, so two numerical
  savings are open.
- **The test:** each saving on 26 frames (the first, middle and last of every steady stretch: the ũ, the four iː's,
  the m and the three n's), the stiffness retuned to each frame's pitch as the game does, its harmonics compared
  with the full pass's in his error bars. The full pass's own spread (the same run read 0.3 s earlier) is 0.03 bars
  at most.

| Saving | Time per frame (warm) | Misfit, median / largest rms | Largest single value | Frames with a value beyond 1 bar |
|---|---|---|---|---|
| the full pass (176.4 kHz, 40 modes) | 0.45 s | — | — | — |
| steps at 88.2 kHz | 0.17 s (2.7× faster) | 0.13 / 0.89 | 3.7 | 6 of 26 |
| steps at 44.1 kHz (kernels cut at 12-18 kHz) | 0.06 s (7×) | 0.98 / 4.3 | 13 | 21 of 26 |
| 88.2 kHz with the kernels cut at 12-18 kHz | — | 2.5 / 20 | 56 (3 frames silent) | 23 of 26 |
| 44.1 kHz with the kernels cut at 15-21 kHz | — | 1.4 / 7.6 | 28 | 25 of 26 |
| the lowest 20 of the 40 modes (one frame each of 5 sounds) | 0.36 s | 1.9-3.7 per sound | up to 7.4 | the m and second n silent |
| the lowest 10 modes | 0.29 s | 1.3-4.1 per sound | up to 8.2 | the ũ silent |

(Times measured with the machine busy; the ratios hold.)
- **Only the halved step rate is close:** 2.7× faster, 0.1-0.5 error bars rms on most frames, but up to 0.9 rms
  and 3.7 on one value (the ũ's last frame; 2.2 on the last n's first). Every other saving is several error bars off or
  silences the folds. The folds need all 40 modes, and the tube's echoes up to 20-30 kHz.
- One frame each first suggested that 44.1 kHz was close (0.2-0.9 rms): the 26 frames showed that was luck. The
  wider check was needed.
- The ã is left out: these folds do not quite settle on the template's ã, and its harmonics wander by 4.5 bars rms
  between two readings of the same run. Its spread is its own, not any saving's.
- **So a faster full pass gives a few times at most, not the hundreds the game needs** ("What Step 7 asks of the
  game", item 10): harmonic balance would have to beat a warm-started 0.17-0.45 s frame, which it is unlikely to
  do by much. The real savings are in how many runs the game needs (a smaller game, or emulators).

**The elimination rule needs an exact form** (this applies to the game with or without an emulator). "More than 3
error bars off" can be read three ways for a candidate with many values. The chance that **the true mouth** survives
by noise alone:

| Rule | the ũ alone (177 values) | the whole clip (2153 values) |
|---|---|---|
| every value within 3 error bars | 62 % | **0.3 %** |
| the third-largest within 3 (a common history-matching form) | 98.7 % | 7 % |
| the summed misfit (χ²) within its 3-sigma bound | 99.7 % | 99.7 % |

- Read literally ("every value"), the rule would almost surely throw out the true mouth over the whole clip.
- The summed form is safe at any size, and strict: 1.32 per value on the ũ, 1.09 over the whole clip. With it, the
  8 %-too-big mouth above (1.96 per value on the ũ) would be ruled out in round 1.
- But it is sensitive to every systematic error. Through a room or codec like his, the true mouth's misfit was
  1.75-3.8 per value (7.6). So the summed form needs those errors counted into the error bars: history matching's
  "model discrepancy", which is the error-bar widening flagged in Step 6.
- **Which form, and the widening, are Da Boss's call** ("What Step 7 asks of the game", item 11).

**The game as written, played on a fake** (`step7_game_lf.py`, `step7_game_lf.json`; in the proof's own LF-pulse
world, the calculator's 40 sections, the summed 3-sigma rule; nothing about his clip).
- **The fake:** the bun-sized template with its walls, nose, nostrils, sinuses, microphone and every sound's widths
  moved at random. The true mouth passes every round by its own numbers (ũ 162 against a bound of 233, iː 1358 /
  1403, ã 258 / 334, ɐ˞ ɹ 205 / 245, m n 270 / 341).
- **The game:** 1000 starting mouths spread evenly (Sobol) over every size (tube 4-20 cm), length, wall, nose,
  nostril, sinus and microphone setting. Each makes each round's sound its own best way (widths, velum, pulse and
  level fitted). After each round, new candidates are made near the survivors by small random moves, and each must
  pass every round already played.
- **Round 1 (the ũ):** 3 of the 1000 passed, all within 1-14 % of the true size. The refill made 212 more, and 134
  were alive, sized 0.99-1.14×.
- **Round 2 (the four iː's): none passed.** The best misfit was 1870 against a bound of 1403. **The game ended with
  no survivor, though the true mouth passes every round.**
- **Why** (the true mouth with one number moved, its iː refitted):
  - the iː's 1253 values pin the size to about 1 %, the tube's length to about 2 %, the nostrils to about ±15 %,
    and the nose, sinuses and microphone tilt to ±30 % or ±0.9 dB per octave, all at once;
  - a mouth placed at random lands in all of those together about once in a million tries;
  - the ũ narrows the size, but not the rest. Of the 134 ũ survivors, none was close in every number at once.
- **So, with each candidate's anatomy fixed, the game cannot find the mouth unless it has millions of candidates per
  round.** The rounds with many values (the four iː's, the whole clip) are where it fails. This is not something
  missing from the physics: the true mouth passes. It is the game's sampling.
- **The ways out, for Da Boss's call:**
  - (a) new candidates made by moving survivors (and the best near-misses) downhill in their anatomy against every
    round played, instead of by random moves. This is a version of "new candidates near the survivors", and 7.4's
    many starts showed a downhill fit finds the true mouth from within about 10 % of its size, which round 1
    delivers;
  - (b) emulators of each round's misfit, cheap enough to try millions of anatomies (history matching's own answer);
  - (c) a lenient margin in the early waves, narrowed later (also history matching's way).

**Option (a) tested: new candidates moved downhill** (`fakes_refine` in `step7_game_lf.json`; a test, not adopted).
After each round, the 12 candidates that did best in it (survivors or near-misses) are moved downhill in their 8
anatomy numbers and every played round's sounds together (40 steps), and join the game as new candidates. Then the
usual refill near the survivors. 500 starting mouths, the same rule, three fakes.

| Round: passed as they were / moved and passed / alive (their sizes) | bun ×1 | ×1.6, tube 10 % long | ×0.55, tube 10 % short |
|---|---|---|---|
| the ũ | 2 / 11 / 39 (0.98-1.84×) | 2 / 7 / 42 (1.44-1.71×) | 80 / 12 / 92 (0.42-1.30×) |
| the four iː's | 0 / 9 / 54 (0.990-1.020×) | 0 / 12 / 66 (1.563-1.619×) | 0 / 4 / 24 (0.47-0.65×) |
| the ã | 54 / 12 / 66 | 66 / 12 / 78 | 23 / 12 / 69 (0.47-0.61×) |
| the ɐ˞ and ɹ | 66 / 12 / 78 | 76 / 12 / 88 | 69 / 12 / 81 |
| the m and n's | 73 / 12 / 85 | 79 / 12 / 91 (1.575-1.619×) | 74 / 12 / 86 (0.48-0.60×) |
| **the whole clip: survivors** | 82 of 85 | 91 of 91 | 86 of 86 |
| their size against the truth | −1.0 to +1.5 % | −1.6 to +1.2 % | −13 to +9 % |
| the truth inside every survivor range | yes | all but the sinuses (0.648, the range 0.650-0.790) | yes |
| the best survivor, all free: size off (stated bar) | −0.10 % (0.26 %) | 0.00 % (0.15 %) | +3.4 % (1.9 %) |
| its 8 anatomy numbers off, in stated bars | 0.2-1.9 | 0.0-1.3 | 0.2-2.2 |
| minutes (4 cores, the LF pulse) | 27 | 22 | 48 |

**What it says:**
1. **Moved downhill, the game finds the mouth on all three fakes.** The true mouth survives every round, the
   survivors close in on it, and no confident wrong mouth comes out: the workplan's 7.2 tests pass in this world.
   - The as-they-were candidates never pass the four iː's. Every survivor after them came from a downhill move or its
     neighbours.
   - The ũ alone lets very different sizes through (up to 1.84× on the bun, 0.42-1.30× on the small mouth). The iː's
     end that.
2. **The survivors are not one mouth but a small cloud around it,** as wide as the clip can tell apart: ±1-1.5 % in
   size for a bun-sized or bigger mouth.
3. **A small mouth is pinned far less well:** at 0.55× (a 4.8 cm tube), the survivors span −13 to +9 % in size, and
   the best one reads +3.4 % against a stated bar of 1.9 %. Its resonances sit high, where his harmonics are few and
   their error bars large. His own template is bun-sized (9.7 cm); if the clip says he is much smaller, his size
   will be known less well.
4. **The stated error bars are about honest:** 23 of the 24 numbers fall within 2 stated bars (96 %; the 95 % test
   passes, narrowly). But only 12 of 24 fall within 1, where 16 are expected. The small mouth's bars are the most
   optimistic (2 of 8 within 1).
5. **This is the proof's world, not the real game.** With the LF pulse, a candidate's sound costs milliseconds; with
   the real folds it costs about a second per frame (7.5b), so this game would take weeks (item 10). Option (a)
   decides how candidates are made, not what each costs.
6. **Its size, in numbers:** each fake took about 1300 sound fits (1100-1300 by candidates, 180 inside downhill
   moves). With the real folds at the ũ's 4-10 minutes per sound fit (7.2's inner search, one fold setting), that is
   about 1-3 days on this machine's 4 cores. If each fit must try 5-10 fold settings (as the inner search found),
   and the iː's frames (7 times the ũ's values) cost more, it becomes weeks. A rough estimate, not a measurement.


**Still to come when the game exists:**
- blind recovery on several fakes (bun-sized, child- and adult-sized, odd shapes), each made twice, by the
  calculator and by the engine;
- the 95 % check that the stated error bars are honest;
- the margin check through the whole game, with the room and codec.

## What Step 7 asks of the game (Step 8)

**Da Boss decided items 7, 10 and 11 and the error-bar widening on 12-22 ("Build the game"): see docs/ONE_MOUTH_WORKPLAN.md, Step 8.**

1. **Make the joins.** Each candidate must move from one shape to the next through each join, as the plan's rounds
   say. Otherwise the frames within ~20 ms of a join (more for his slower joins, 30-42 ms) must be left out, and then
   his n's, ɹ and m are not pinned.
2. **The tube's length as its own unknown**, apart from the overall size.
3. **The microphone and the pulse's shape are the confounds to watch.** The size is robust to both (≤ 0.7 %). The
   microphone's tilt, the nostrils and the fine widths are not: their stated error bars must include these shifts,
   or they will look surer than they are.
4. **The margin must allow for the room** if his clip has one 15-20 dB below (the true mouth's misfit +25-80 %).
   This is the error-bar widening flagged in Step 6. It is Da Boss's call.
5. **The search needs the whole game, not one fit.**
   - A downhill fit reaches the true mouth only from within about 10 % of its size, and then not always: in the
     many-starts test, 1 of 200 starts.
   - So the game must keep many candidates spread over every size, and its rounds must narrow them. One fit cannot.
   - Its candidates should differ in length as well as size (item 2).
   - **But candidates with fixed anatomies cannot find the mouth either** (7.2, the game played on a fake): after
     the four iː's none was left, though the true mouth passes. New candidates must be made by moving survivors
     downhill in their anatomy, or by emulators. Da Boss's call.
   - **Moved downhill, the game found the mouth on all three fakes** (bun-sized, 1.6× and 0.55×): the truth
     survived every round, the survivors closed to within ±1-1.5 % of its size (±10 % for the small mouth), and
     the best survivor's numbers fell within 2 stated bars in 23 of 24 cases.
6. **The grain is chosen by held-back cycles,** before the size is read (7.3).
   - Start at 4 regions per sound and go finer only while the held-back misfit falls by more than its chance
     spread (about 80 over half his frames; the margin is Da Boss's call).
   - Too fine lets the noise move the size by about 1 %.
   - On these fakes: one shape per sound (the motion lives at the joins); the walls in one region; a side space the
     template lacks is kept only if it clears the margin, and then only its dip is trusted, not its place.
7. **The folds must be in the game, moving against each candidate's own tube** (7.5b).
   - An LF pulse cannot stand in: read that way, a folds-made fake gives a mouth 3.5 % off in size.
   - Freezing the folds' openings is not safe either: near their threshold the folds answer the tube strongly.
   - **My fast-pass proposal (Step 4 report, section 6) is withdrawn as written:** a pulse family measured apart
     from the mouth cannot judge mouths.
   - **The options now, for Da Boss's call:**
     - (a) no fast pass: the full pass for every candidate (~0.5-0.8 s per frame, each candidate's folds started
       from a neighbour's settled state; 7.5b item 7);
     - (b) a fast pass that solves the folds' motion and the flow together, by harmonic balance (the flow half
       is built and exact). It would be checked against the full pass on fakes, and its measured error added to
       its margin before it eliminates anything.
8. **The proof of uniqueness with the folds must be blind recovery on folds-made fakes (7.2),** played the game's
   way. With real folds his sound responds roughly to the mouth in places, so slope-based bounds cannot be trusted
   (7.5b item 6).
9. **A candidate's sound can be a spread.** Where its folds do not settle (as these folds on the template's ɹ and
   ɐ˞), its own frame-to-frame variation must be added to his error bars.
10. **The inner search must spread its tries over the folds' settings** (7.2, the inner search): a downhill search
    finds the widths but not the folds' push, rest gap and damping, and from wrong ones it throws out the true
    mouth. With the full pass that costs 4-10 minutes per sound per fold setting tried, so the game as written
    would take weeks on this machine. **The options, for Da Boss's call:**
    - (a) a smaller game: fewer candidates, chosen where the rounds already played leave room;
    - (b) emulators, as history matching normally uses: a statistical stand-in for the full pass, trained on a few
      hundred runs, its own uncertainty added to the margin, every survivor rechecked by the full pass;
    - (c) a faster full pass (harmonic balance of the folds and the flow together, item 7 (b)).

    An emulator trained on 300 full-pass runs of the ũ was safe in a first test: it ruled out no fitting mouth, and
    it removed two thirds of the misfits (7.2, the emulator).
11. **The elimination rule needs an exact form** (7.2): "every value within 3 error bars" would throw out the true
    mouth over his whole clip 99.7 % of the time. My recommendation is the summed misfit within its 3-sigma bound,
    with every known systematic error (room, codec, the engine's form) counted into the error bars. Da Boss's
    call.
