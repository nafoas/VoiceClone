# Night log, 2026-12-08 → 12-09 (continuous work while Da Boss sleeps)

Da Boss (night of 12-08): "Do whatever you want in the intervening hours. Make any judgment calls you want, commit all
this to the rules, do everything you wanted, and then keep going even when done ... I hope to hear a noticeable
improvement in the morning."

**Standing for tonight:**
- Nothing replaces his baseline until he has heard it. Everything new is built next to it and labelled.
- Every listening file has sealed predictions.
- This log says where I am, so work can resume after any pause: scheduled check-ins re-read it.

## Plan
1. DONE: the rules (BUILD_RULES §0), OPEN_PROBLEMS.md, this log.
2. Capacity tests (rule 1): can each structure make his held n, m and "a"? Bun (anatomy only, no bends) vs
   VocalTractLab's human mouth shrunk to his size.
3. "VTL Prince": VocalTractLab's articulation shrunk to his size, his vowels fitted inside its own anatomical ranges
   (no free bends), through his engine with his buzz, nose and head.
4. Bun rebuild under the new rules: bends removed or capped, m closed with the lips, a tongue tip that moves on its
   own over the vowel, tissue back at checkpoint 8's.
5. Morning: one short listening file with sealed predictions, plus a plain report.

## Log
- 06:25 UTC: rules written; register started. footing1.wav (the ladder) sent before bed; his verdict pending.
- 06:40 UTC: footing measurements (scripts/footing/measure.py, vowels.py).
  - The n murmur's brightness is probably not the L. VocalTractLab's own human n is brighter still (+17.8 dB over
    his at 0.7-1.7 kHz). Its shapes in our engine are similar (+12.2). With pressure-driven folds it is +24.
  - Our fitted shapes cause the vowel's too-sharp resonances: the "a"'s F3 width is 513-565 Hz with VocalTractLab's
    shapes against 157 with ours (his 824). Open problem 10.
  - With the lips doing the closing, the m's murmur is +1.2 dB over his instead of +7.8.
  - The 2.4-9.6 kHz rise at each n release is not engine noise: with the noise off, the levels are identical. It is
    the vowel's F2 starting at the n's locus (~2,900-3,360 Hz against his ~2,240). Open problem 17.
  - VTL Prince, step 1: VocalTractLab's vowels refitted to his at size K = 0.6, inside its own parameter ranges.
    Fitted "a" 1086/2117/3759 (his 1080/2118/3724); "u" 377/1328/4082; "i" 359/3365/4289. The score uses "6_low"
    for the ɐ˞; refitting that now.
- 06:50 UTC: diagnostics and capacity tests.
  - splice1.wav built (scripts/footing/splice.py): our murmurs and his swapped, with sealed predictions. It is
    diagnostic only and asks whether the L is in the murmur or in the vowel's edges.
  - VTL Prince v2: VocalTractLab's vowels refitted to his at his size (including its "6_low"). In context its vowels
    miss by 3.0 semitones (bun 2.19, unfitted VocalTractLab 3.95). The "u" and the "ar" are pulled up by the
    tongue tip getting ready for the n (VocalTractLab starts the tip ~90 ms before the closure).
  - Capacity, bun (frequency-domain model, anatomy only): it can make the "a" (better than the fitted shape) and the
    second n, but not the first or last n (+17-20 dB too bright). A longer, lossier nose lets it make his m with the
    lips. Open problem 24.
  - Capacity, engine (VTL Prince's mouth held at each nasal): every murmur has 16-23 dB too much 4-8 kHz, and it
    comes through the nose. Open problem 23. This is consistent across every version so far, so it is a
    candidate for the L: his murmurs are silent up there and the vowel switches the highs on at the release. Ours
    keep them on throughout. Now fitting a nose profile (rabbit turbinates: narrow, lossy passages) to his four
    murmurs.
