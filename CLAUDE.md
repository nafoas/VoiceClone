# Prince's voice (VoiceClone)

Building the voice of Prince ("Little Prince"), Da Boss's small round white
rabbit, from a physical model of his own little mouth and voice box.

**The purpose (never lose it).** The product is a mouth: his voice box, tube and head, which says things by moving.
- Calibrate it once. After that, every new line he never said comes straight out of the physics, as his own way of
  talking.
- Later, his 3D model (Da Boss's separate project) can be driven by the same movements.
- In Da Boss's words: *"a little bnuy mouth that actually sounds like that"*, not *"a fluke of editing"*; *"a mouth
  that sounds like he does, not an input/output machine."*
- **The gold rebuild is never the answer, and never to be offered as one:**
  - It is his clip's own sounds cut apart and stitched together by a vocoder: editing.
  - It can only say what is in the clip.
  - It has no mouth to move or show.
  - It exists only to judge the mouth.
- **His ear's standing verdict (Da Boss 12-31, "you should remember it"):** every version so far sounds good but
  too low resolution, "tonal", and too regular: an outline of him. It got better only when something got finer
  (movement within a sound, the real folds, finer grain). The game scores mostly each harmonic's level, frame by
  frame: the tonal skeleton. The texture he hears is barely scored: what lies between the harmonics, how each cycle
  differs from the last, the breath on each pulse, the tiny movements. A fix to the skeleton alone does not answer
  this. His deeper critique and the direction it points to: `docs/FINE_DETAIL.md`.

**The method now (Da Boss 12-31, "I think we've found our method"): the mold, a one and done.** Build a box that can
take any mouth, train a measuring algorithm (the gel) on its sounds, pour his clip in once, and the mouth comes out;
then chip away what is not needed until he renders as fast as before. The plan: `docs/MOLD_PLAN.md` (proposed; not
started until Da Boss approves). Why: `docs/FINE_DETAIL.md`. Why the pilot's box missed his ũ (texture first; the
chain's flaw, the source's missing physics; proposals awaiting his go): `docs/MOLD_DIAGNOSIS.md`. The windpipe test (end of `docs/ONE_MOUTH_BUILD.md`)
is pinned.

**Standing instruction (Da Boss 2027-01-01): after every context compression, before doing anything else, re-read
all the instructions and all the intents of the one and done method:** this file; `docs/BUILD_RULES.md`;
`docs/FINE_DETAIL.md`; `docs/MOLD_PLAN.md` ("The idea" and "The risks"); and in `docs/MOLD_PILOT2.md` the self-audit
("Self-audit against the method") and the latest go. The lessons of that audit, which must not be repeated:
- **No search scored on measures we chose.** Nudging a mouth toward a score is the old climb, whatever it is called
  (a "capacity test" too). The gel learns from the whole sound; his clip is poured in once.
- **Measures judge; they are not the gel's eyes.** The texture measures check what the gel learned and seal the
  listening tests. The gel sees the fine material itself, in its own channels, never squeezed into a few summary
  numbers first (the first pilot's gel squeezed out the fine detail that way).
- Anything that would leave the method goes to Da Boss first (rule zero), before it is started.

**Before that (the record; its engine, measurements, fakes and his chain are the mold's parts):** `docs/ROADMAP.md`,
"THE METHOD NOW" (Da Boss, 12-15 evening): find the one mouth that said his clip. Measure the clip at the finest grain, prove which mouth it fixes (identifiability, the tube math), solve
for that one mouth, then render and listen. The evolution and the Branched Bnuy are stopped (record only).
The full method is `docs/ONE_MOUTH_PLAN.md`; the order of work, step by step, is `docs/ONE_MOUTH_WORKPLAN.md`:
not started until Da Boss approves it. Rules on which mouths he can
have are suspended (Da Boss 12-15): the clip decides his mouth, size included.**

**Before changing anything about how he sounds, read `docs/BUILD_RULES.md`**
(acceptable vs unacceptable changes, the ledgers, the checklist), then:
- `VOICE_SPEC.md`: who he is and how he speaks (idiolect, principles)
- `docs/PRINCE_IDENTITY.md`: what makes him him (measured)
- `docs/PRINCE_PHYSICS.md`: which physical mechanism makes each property
- `docs/BUN_MOUTH.md`: his mouth model, anatomy and his one adaptation
- `reference/gold/`: the gold standard (the judge; never an ingredient)
- `reference/archive/README.md`: saved clips and Da Boss's verdicts

Environment: Python 3.12 venv in `.venv` (`uv`); VocalTractLab via
`vocaltractlab_cython` (CPU). `out/` is scratch and git-ignored.
