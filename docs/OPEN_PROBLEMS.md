# Open problems register (BUILD_RULES §0 rule 7)

Every diagnosed fault, with the date it was found. A fault stays OPEN until a fix that Da Boss has heard closes it.
Check this before building on any model or baseline. The "current mouth" is models/trial_fixN_mouth.json (nan2's
"now"; the hum5 baseline 2026-12-04 plus the n's own shape).

| # | found | problem | evidence | status |
|---|---|---|---|---|
| 1 | 11-20 | **The m is sealed by the tongue** at ~80 % of the tube, with the lips shut too. It has no closed-mouth side cavity, so it is a second tongue-sealed nasal. | CONSONANT_FINDINGS.md; L_REVIEW §6 | OPEN: still in the current mouth |
| 2 | 11-20 | **One n shape for his three different n's.** His second n is ~22 dB brighter than his first at 0.7-1.7 kHz. | CONSONANT_FINDINGS.md; L_REVIEW §3 | OPEN |
| 3 | 11-20 | ɹ sealed by the tongue tip | CONSONANT_FINDINGS.md | fixed in the model 12-02 (an r narrows to ≥ 0.03 cm² and never seals); not separately confirmed by ear |
| 4 | 11-20 | "peet teet tee" heard as "Pekeke": K, not T | README cons1 / rebuild1 | OPEN (after Hummy Bnuy) |
| 5 | 11-20 | **The model is dry.** His recording lingers ~100 ms (a room); the model drops to silence 5-15× faster. | README rebuild1 | OPEN (later) |
| 6 | 12-04 | 6 dB more hiss (6-16 kHz) than his in the vowels: breath noise through the mouth's high resonances | L_REVIEW §5 | OPEN |
| 7 | 12-07 | "muffled? guttural?" (hum7) | his verdict | OPEN |
| 8 | 12-08 | **Every n and m is heard as L** ("La La Lillies") in every version since November | ledger; L_REVIEW §1 | OPEN: the target |
| 9 | 12-08 | **The n murmur is 11-21 dB too bright** at 0.7-1.7 kHz. Not his buzz, not our shapes (VocalTractLab's human shapes in his engine: same). The fitting model misses his n by 21 dB. Possibly NOT what makes the L: VocalTractLab's own human n is brighter still. | L_REVIEW §3-4; footing1 | OPEN: candidate only |
| 10 | 12-08 | **The vowel's resonances are too sharp**: the "a"'s F3 is 2-5× narrower than his (every version), its F2 2.5× since hum5. Caused by our shapes: VocalTractLab's shapes with the same tissue give 513-565 Hz (his 824). | L_REVIEW §5; footing measure.py | OPEN |
| 11 | 12-08 | **The "a"'s F2 is ~165 Hz under his** in every version since checkpoint 8 | L_REVIEW §5 | OPEN |
| 12 | 12-08 | **F2 swoop at the first n's release** since the hum5 baseline (3,360 → 2,080 Hz in 30 ms; his: 10 Hz). Cause: the throat bulb deflating and the jaw swinging. | L_REVIEW §5-6 | OPEN |
| 13 | 12-08 | **The tongue tip reaches only 6 mm × size**, so it can't seal the ridge with the jaw open. Every n hauls the jaw and tongue; a smooth vowel and a sealed n exclude each other. | README nan2; L_REVIEW §6 | OPEN (needs an anatomy decision, rule 9) |
| 14 | 12-08 | **Shapes no bun has**: throats up to 7× the anatomy (n 3.22 cm², ɹ 2.03, i 1.86, m 1.67, ũ 1.48, iː 1.09); bends ×0.06-×10.8 | L_REVIEW §6; scripts/review/throat.py | OPEN: capped from now on (rule 2) |
| 15 | 12-08 | Both "ee"s have fully rounded lips (round 0.99, 1.00) | L_REVIEW §6 | OPEN |
| 16 | 12-08 | Tissue and loss settings far from checkpoint 8's (lips stiffness ×4.8, nose ×4.4, losses ×0.58) | L_REVIEW §6 | OPEN: capped (rule 2) |
| 17 | 12-08 | **The vowel's F2 starts high at each n release**: about 2,900 Hz with VocalTractLab's shapes and 3,360 with ours, against his ~2,240. That is the n's locus, and it passes through 2.4-4.8 kHz as F2 falls. These were first logged as "bursts"; with the engine's turbulence noise off, nothing changes (identical to 0.1 dB), so they are not noise. | NIGHT_LOG 12-08 | OPEN |
| 18 | 12-08 | The second n closes 15-20 ms late (0.32 s vs his 0.30) | README why1 | OPEN |
| 19 | 12-08 | A "throaty pop" at the second n's release into "-ar" | README why1 | OPEN |
| 20 | 12-08 | **His buzz**: recovered by inverse filtering at 215-330 Hz (unreliable there), with ripples up to 16 dB; the 215 Hz pool has seams every ~130 ms. It is a fixed airflow that can't respond to the mouth closing. | L_REVIEW §4, §8; README why1 | OPEN |
| 21 | 12-08 | VocalTractLab's self-oscillating bun folds stop vibrating in the "a" of our shapes; with VocalTractLab's shapes they voice, but the n is brighter (+24 dB) | footing (render_folds.py) | OPEN |
| 22 | 12-08 | The hardness scale disagrees with nan2 (hardness_ear_check.py exits 1) | README ab_ck8 | RETIRED as a judge (rule 6) |
| 23 | 12-08 | **Every nasal murmur carries 16-23 dB too much 2-8 kHz** (re its 1st tone; ours ~-36 dB at 4-8 kHz, his -52 to -59, about his recording's noise floor). It is in every version and with VocalTractLab's shapes too. It comes through the nose: with the velum shut the highs drop to -70 to -84. A uniformly lossier nose lining can't fix it alone: x30 gets the 4-8 kHz right but makes 0.5-2 kHz 10-15 dB too dark. Candidate for the L: the murmur's highs run on into the vowel's, so there is no jump at the release. | NIGHT_LOG 12-08; scripts/footing/engine_nose.py | CANDIDATE FIX in morning1 piece 4 (rabbit nose + soft palate: 4-8 kHz excess +23-27 -> +2-5 dB in context); unheard |
| 24 | 12-08 | **The bun anatomy alone (no bends) can't make his first and last n**: they stay 17-20 dB too bright at 0.7-1.7 kHz in the frequency-domain model, even with the lips shut. It can make his "a" (3.1 dB, better than the fitted shape's 4.5) and his second n (4.8). With a longer, lossier nose it can also make his m with the lips (4.8 dB). | scripts/footing/capacity_bun.py, capacity_nose.py | OPEN |
| 25 | 12-09 | **His murmurs' shape needs a narrow way into the mouth behind the velum** (a rabbit's long soft palate on the tongue). His first n has a valley at 0.8-1.8 kHz and a peak at ~2.3 kHz; his last n is dark at 2-4 kHz. Narrowing the 4 sections in front of the velum (fitted: x0.35 in step with the velum's opening) brings out his peak. Still missing: the first n and the m are 10-12 dB over his at 1-2 kHz in context. | NIGHT_LOG 12-09; engine_nose2.py | CANDIDATE in morning1 piece 4; unheard |
| 26 | 12-09 | **The bun anatomy's tube is ~3x too narrow to make his n** (0.3-0.8 cm² at its widest, 2.5-3.5 cm³; VocalTractLab's mouth at his size 1.9-2.7 cm², 7-11 cm³). The old fitter's huge throats (problem 14) were it reaching for this width. With the rabbit nose, widening helps the m (17.8 -> 2.8-3.7 dB) more than the n (11.6-13.3, its tongue pinned at its limits). | NIGHT_LOG 12-09; engine_bun.py WIDE= | OPEN: proposal for Da Boss (rule 9); the x3 bun is morning2's piece 2 (its m: bands within +1..+6 dB of his), unheard |
| 27 | 12-09 | **His second n is bright** (a strong ~2.15 kHz peak; 2-8 kHz only 7 dB under the vowel). Every model's second n is 14-28 dB too dark below 4 kHz. Maybe his tongue tip doesn't fully seal there (a quick n between vowels). Not tried. | NIGHT_LOG 12-09 | OPEN |
