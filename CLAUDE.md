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

**The current plan is `docs/ROADMAP.md`, "THE METHOD NOW" (Da Boss, 12-15 evening): find the one mouth that said
his clip. Measure the clip at the finest grain, prove which mouth it fixes (identifiability, the tube math), solve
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
