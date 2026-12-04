# Baseline of 2026-12-04 (Da Boss: "Sounds great" to starting from what he heard in hum5)
What Da Boss heard as hum5_phrase.wav's third piece ("It's not perfect, but it's a little better"):
- His mouth: revamp_mouth.json (= models/trial_V1_ck8vowels_mouth.json): the 2026-12-02 baseline + trial 1 (the "ũ",
  "ɐ˞" and "r" re-adapted to the rabbit nose: nose lining x2.45) + checkpoint 8's own vowel shapes for "ã", "iː", "i"
  (closer to his resonances; the searched ones were pulled away by the recogniser).
- His spaces: his_spaces.json: piriform fossae counted once (none in the engine: his buzz already carries them),
  rabbit sinuses at a quarter of trial 1's volume.
- His soft palate on time (render_his VELUM_RULE, now on by default for his voice).
- The engine's output to 20 kHz (vtl_mouth OUT_BW, default 20000; VocalTractLab's own was 12 kHz).
- His breath as a hiss rising to 11 kHz (render_his BREATH=0.002, BREATH_HP=11000, the defaults for his voice),
  set once against his clip's tone clarity (scripts/build/tone_clarity.py).
Render: VTL_MOUTH=1 with no other settings (scripts/build/anatomy_search.py render); bit-identical to hum5's third
piece. Checkpoint 8 (VTL_MOUTH=0, models/perc_state.json) unchanged: bit-identical to out/listen/ck8_render.npy.
Stored, unchanged: models/baseline_2026-12-02/.
