# His buzz: what makes it his, where it comes from, and his buzz through his folds (2026-12-10)

Da Boss (12-10): *"His recovered buzz is him for a specific reason, and I don't know how well we could recreate
that. Could you break down what actually makes that little buzz his own, and realistically analyze what and where
it comes from and whether we could just use his buzz and vocal folds? Like, just his buzz going through them?"*

Short answer: **yes, his buzz can go through his folds.** It is ROADMAP C1, which Da Boss approved on 12-02 and
which had never been built. It now runs as an engine option. His buzz sets how far his folds open, cycle by cycle.
His lungs push air through that opening, and the physics works out the airflow. Everything that makes the buzz his
comes through unchanged. What is new: his mouth can now act back on the buzz, and a sealed mouth stops it.
Recreating his buzz from a fold model would copy his numbers, but it would not be him.

Scripts: `scripts/takeapart/his_buzz.py` (what his buzz is), `buzz_recovery_test.py` (what the recovery method
adds), `buzz_through_folds.py` (the proof of concept). Results: `out/takeapart/*.json`,
`analysis/physics/his_buzz.png`.

## 1. Where his buzz comes from
We have no microphone at his throat. His buzz was **recovered** from the clip (`scripts/build/his_voice.py`):
1. A model of his mouth's resonances is estimated for each short stretch.
2. That mouth is divided out.
3. What remains is integrated into airflow.
4. The airflow is cut into cycles at the folds' rest point.

The result: 12 sounds, each a run of his real cycles (8-68 cycles per sound). The render plays the 5 clean ones
(ã, ɐ˞, ɹ, and two iː). The n's borrow vowel cycles.

So what we call "his buzz" is part him and part what the recovery left in. The first job was to separate the two.

## 2. Each property: his, or the method's?
**How we told them apart.** We made a known pulse and sent it through mouths of known shape (open a, closed i and u,
an N). We recovered it with exactly his method and compared the result with the truth
(`buzz_recovery_test.py`). We used two pulses at 215, 265 and 390 Hz: a "normal" one and a "soft" one.

| Property | His numbers (clean sounds) | True vs recovered (test) | Verdict |
|---|---|---|---|
| **Melody**: when the pitch rises and falls | 214-331 Hz (iː up to 389) | measured from the clip by Praat, not by the recovery | **his, exact** |
| **Steadiness**: how each cycle differs from the last | jitter 0.9-2.0 %, shimmer 0.2-0.36 dB, consecutive cycles 99.7-100 % alike | cycle timing and size barely depend on the mouth model | **his** |
| **Loudness and breath**: the slow swell, cycle by cycle | in the cycles' sizes | same | **his** |
| **Softness of closure**: strong 1st tone, steep fall (the hummy part) | H1-H2 12.7 (ɐ˞) and 14.9 dB (ã); NAQ 0.22; tones fall 12.5-14 dB/oct | in an open vowel at his pitch: H1-H2 within 2 dB (8.1 → 6.2-6.4; 20.2 → 19.0-19.3); NAQ +0.01-0.04; slope 1-2 dB/oct steeper | **his**, to ~2-3 dB, read from his open vowels. True H1-H2 ≈ 13-17 dB, NAQ ≈ 0.19-0.21, fall ≈ 11-13 dB/oct |
| **How long the folds stay open per cycle (OQ), how lopsided the pulse is (SQ)** | OQ 0.82-0.86 in every sound | a true OQ of 0.5 comes back as 0.8; SQ comes back anywhere from 0.6 to 4.3 | **the method's.** This recording cannot tell us his real values |
| **Buzz in his n's and m** | H1-H2 7-49 dB, sounds disagree by 5-11 dB | an N's tones come back 9-18 dB wrong | **the method's** (the render already uses vowel buzz for n's) |
| **Buzz in a high, closed "ee"** (iː at 1.52 and 1.77 s) | H1-H2 −3 and 5 dB, disagree 16-18 dB | at 390 Hz, closed vowels lose ~11 dB of the 1st tone | **the method's** (left out of the render already) |
| **Above ~5 kHz** | | the recovery's mouth model has no detail there | not his |

There is one more subtle item: **his real mouth pushing back on his real folds**. A real throat's airflow carries a
little ripple from the mouth above it. Any of that in his buzz is authentic, but it belongs to the shapes he spoke
in. It is small: the closed phase's ripple is 2.5-2.8 % of his peak.

## 3. What each part of him is made of
- **Melody**: his brain, through the muscles that stretch his folds (a rabbit has the same cricothyroid as us).
  This is behaviour: it changes with what he says.
- **Steadiness**: the small irregularities of soft, living tissue, its muscle tone and his breath. About 1-2 %
  cycle to cycle, with cycles still nearly identical in shape. This is the "alive" quality of a little creature.
  The old model voices, with their chosen 0.2 % jitter, sounded like "just a tone" or "airy, jittery" when we
  tried to imitate it (BUILD_RULES §6).
- **Softness**: his folds themselves. They are small (a rabbit's are ~4 mm long, Döllinger 2018), light and soft.
  They are pressed together lightly and pushed gently, so they meet softly instead of slapping shut. That gives
  the strong first tone and the quick fall: the hum. It is body plus a little behaviour (how firmly he holds them
  together).
- **Where his pitch sits**: 214-390 Hz. That is **below** where excised rabbit folds like to vibrate (315-858 Hz;
  they start at ~494 Hz, 707 Pa) and below live rabbits (672 ± 203 Hz). It is part of who he is, and one reason a
  generic rabbit fold model would not sound like him.

## 4. Could we recreate it instead?
- **Melody**: yes, exactly. It is a list of numbers over time, and we already use his.
- **Steadiness**: only in statistics. A model can add random wobble of his size, but not *his* sequence of cycles.
  That sequence is what Da Boss hears as him.
- **Softness**: a formula pulse can be fitted to his H1-H2 and fall within a few dB. A self-vibrating fold model
  can be tuned to them as well. Both are fits to his numbers, not his folds. On 11-30, self-vibrating model folds
  replaced his buzz without his say, and he heard "straight up tones". The course correction brought his buzz back
  (rule 2b).

**Realistic verdict:** a recreation can match his numbers but not him. The parts of his buzz that can be trusted
are exactly the parts a recreation would lose: his own cycle-to-cycle life and his own melody. **Use his buzz.**

## 5. His buzz going through his folds (the proof of concept)
**Today:** his buzz is pushed into the throat as airflow (`synth_flow`). The mouth cannot act back on it. Even a
mouth sealed with the nose shut keeps playing it, which a real throat cannot do.

**C1, now built** (engine `[bun]` option `vtlSynthesisAddTubeArea`; off unless used):
- His buzz becomes how far his folds **open**.
- His lungs push air through, and the engine's air physics gives the airflow.
- The opening is found once, from his own airflow: the opening that lets exactly his flow through in the shape it
  is compared in. This is the recovery taken one step further back, from his airflow to his folds. Nothing is
  fitted to a target sound.
- Optionally the opening shrinks as pressure builds above the folds. VTL's own folds do the same:
  √(push left / full push), with the pressure smoothed at 25 Hz.

**Test:**
- Mouth: VocalTractLab's man ×0.6 (step 1's small mouth), so this tests the mechanism only, not his mouth.
- Buzz: his ã and ɐ˞ cycles at their own lengths (f0 216 Hz).
- Lungs: 900 Pa (where the bun folds sat; rabbits start at ~700 Pa).
- Peak flow: 20 cm³/s.

| Check | Pushed in (today) | Through his folds |
|---|---|---|
| Opening found from his flow (open a) | | his flow matched to 0.4 %; widest opening **1.36 mm²** (4 mm folds ~0.35 mm apart: rabbit-sized) |
| Same open "a": his tones 1-10 (to ~2 kHz) | reference | within 1 dB except tone 5 (−2.0) and tone 7 (+2.9) |
| Same open "a": tones 11-14 (2.4-3 kHz) | reference | **+3 to +5 dB.** This is in the airflow itself, not the windpipe |
| An N (nose open), same opening | his buzz unchanged | the N acts back on his buzz: tone 5 **+7.7 dB**, the rest within ~1 dB; same loudness |
| Sealed mouth, nose shut (0.3-0.5 s) | only **−6 dB** quieter than the open a (a throat can't do that) | **−13 dB** (fixed opening) / **−17 dB** (opening follows the push); the air keeps falling over the second |

Two notes on the sealed row.

Why it doesn't fall to silence:
- The engine never closes a place completely. It keeps 0.0001 cm² open at each closure, so a sealed mouth plus a
  shut nose leak ~0.8 cm³/s at full push.
- The mouth's walls yield, the way cheeks puff. A person keeps voicing for ~60-100 ms into a "b" for the same
  reason.

The cost: with the opening following the push, the same "a" is unchanged (rms difference 2.49 vs 2.50 dB), so
following costs nothing in open sounds.

**What is kept exactly:** his melody, his steadiness and his softness. All of it is carried in the opening, cycle
by cycle.

**What is new:**
- The mouth acts on the buzz (Titze's "level 1": the air responds to the mouth).
- A seal stops it.
- Later, consonants get physically right air (C1's purpose: open for voiceless sounds).

**What is not in it:** the folds' own movement responding to the mouth (Titze's "level 2"). Only self-vibrating
folds do that, and they replace his buzz (§4).

**Honest limits:**
1. Mechanism only. It ran in VTL's shrunk man mouth, not his, and nobody has heard it. Step 3 rebuilds his mouth.
   The opening should then be found in his own mouth, in the very shapes those cycles were spoken in.
2. Above ~2 kHz, the air through the folds is 3-5 dB stronger than his recovered flow. Part of that is the mouth
   acting back, which is real. Part is the opening finder's limit: a tighter finder made it worse (4 dB rms).
   His ear decides.
3. The air's size (20 cm³/s here, 5 in today's render) should come from a rabbit's lungs and fold size. It will be
   set in step 3, not tuned to a sound.
4. Default engine output is bit-identical with the option off (checked: held N plus a flow render, 26510 samples).

## 6. The options, and the recommendation
1. **Pushed in (today).** His buzz exactly. No interaction, and a sealed mouth still hums at −6 dB.
2. **His buzz opening his folds (C1).** His buzz exactly, as the source of every cycle. The mouth can act on it and
   seals stop it. Rabbit-sized opening at a rabbit's push. **Recommended.**
3. **Folds of their own (self-vibrating), tuned toward him.** Full interaction, but his buzz is gone: replaced by a
   fit to his numbers that naturally sits higher than his pitch (§3, §4).

**Decision for Da Boss** (RULE ZERO, rule 2b):
- Adopt option 2, "his buzz opening his folds", as his voice source for the step-3 rebuild?
- Do you want to hear it first (pushed vs through his folds, in the ×0.6 test mouth), or wait until it can play
  through his own rebuilt mouth?

## Sources
- Döllinger M. et al. 2018, rabbit excised larynx (fold length, onset pressure and frequency, flow).
- Alku P. et al. 2002, NAQ.
- Titze I. R. 2008, nonlinear source-filter interaction (levels 1 and 2).
- VocalTractLab source (Birkholz): `Synthesizer.cpp`, `TdsModel.cpp`, geometric glottis.
