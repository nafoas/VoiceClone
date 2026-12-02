# Baseline of 2026-12-02 (Da Boss: "This is the new baseline. Keep the old Checkpointed one in storage")
- His mouth: revamp_mouth.json (checkpoint 8's mouth + VocalTractLab's physics, the vowel search, the protected
  search's start, the revamp: the "r" unsealed, "ɐ˞" reshaped); his spaces: his_spaces.json (piriform fossae,
  rabbit sinuses). Render: VTL_MOUTH=1 with START_FROM=models/baseline_2026-12-02/revamp_mouth.json
  (scripts/build/anatomy_search.py render) -- his own buzz, voiced sounds.
- Listening: reference/archive/vtl_mouth3_revamp.wav. Total score 23.99 (loudness + pronunciation per sound).
- Stored, unchanged: checkpoint 8 = models/perc_state.json (= models/perc_state_overnight8.json), rendered by
  scripts/build/vtl_mouth_compare.py with VTL_MOUTH=0 (bit-identical to out/listen/ck8_render.npy).
