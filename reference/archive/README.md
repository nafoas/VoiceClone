# Archive: clips worth keeping

`out/` is scratch (git-ignored, and the cloud container is temporary). Clips
that record a decision or a verdict are copied here.

- `fresh_pinned/`: Fresh Sayings made with the gold technique (pinned).
  Verdicts: munis... nannar "perfect", nanni "good", mama_F the best mama
  ("still nanner"; later "strained/choking"), mama_A_none = "nana". The diag_*
  sets wait for picks.
- `mouth/`: first VocalTractLab-mouth tests. compare_mama_minny = old warp vs
  mouth "ah" (x2 lip methods); compare_ee_vs_ih = neenee / ninny / minny (old
  ee) / minny (mouth ɪ). Verdict: "alright, but fairly robotic, a little
  constrained, and without enough hum".
- `bunmouth/`: the bun mouth. rebuild_one_change_bun.wav = the gold clip rebuilt
  by a normal small bun's mouth with only a lower larynx (LSD 9.3).
  mouth_rebuild.mp4 and true_size.png show the earlier version with extras
  (cheeks, mobile larynx), since dropped for parsimony. poses.png is the first
  (2x-size) bun. Da Boss on the 2x rebuild: "I like it".
- `diagnostics/`: compare_v9 (gold v9 vs clip), v16 intents (rejected:
  "worse, robotic"), english_ref (the ordinary adult voice used as a negative).

The gold standard itself is in `reference/gold/`, the source clip in
`reference/source/`, his sentences (the audit, V8) in `reference/sentences/`.

- `build/`: the model-only build (his "ee"). Verdicts: step 1 "the least
  computery" of the run; 1b breathy/jittery/shrill; 1c very computery (just a
  tone); 1d stuttery/phlegmatic/"dying"; engine check "dial-up". **1e ladder:
  Da Boss picked step 3** (`ee_tone_approved.json`).

## squeak_ab.wav (2026-12-15 14:07: why he is squeaky; an isolating A/B, diagnosis only, nothing adopted)
Da Boss (after branches_now.wav): "It's all just squeaky ... it's like I'm hearing a squeaky door opening and the
phonemes are an audio illusion ... Could you help figure out why?"

**What the numbers show** (energy share per band, dB re the whole; the judged stretch):

| Band (kHz) | His clip | A: as evolved | B: crisp closure | D: crisp, buzz top cut |
|---|---|---|---|---|
| 0-0.4 (his pitch) | −0.8 | −0.6 | −0.9 | −0.9 |
| 0.4-0.8 | −10.4 | −9.6 | −8.5 | −8.4 |
| 0.8-1.5 | −13.7 | **−21.1** | −16.9 | −16.9 |
| 1.5-3 | −16.9 | **−26.1** | −17.0 | −17.0 |
| 3-5 | −22.7 | **−29.5** | −24.1 | −25.0 |
| 5-8 | −33.8 | −27.8 | **−21.5** | −30.5 |
| 8-16 | −35.4 | −35.1 | −28.3 | −43.0 |

- **A (the main mouth as evolved, generation ~1025):** 7-9 dB short of his everywhere from 0.8 to 5 kHz. That is
  where vowels and consonants live (his mouth's first three resonances), so what is left is mostly his pitch alone:
  nearly a pure tone sliding along his melody.
- **Why:** the evolution set "soft" (how blurred his folds' closing is) near its 1.5 ms maximum in 7 of 10 sounds.
  This smooths his buzz with a 1.5 ms window, a low-pass at roughly 0.6 kHz. It also holds his folds a little apart
  in the ã, m, iː (breathy).
- **B: identical articulation, only "soft" set to 0** (his buzz closes as crisply as recovered). The 0.8-5 kHz
  region comes back to within 0-3 dB of his. But above 5 kHz it is 12 dB too bright, and the n's are 15 dB off.
- **That is why the evolution blurred him.** With his buzz crisp, this mouth is far too bright on top. Blurring the
  closure was the only lever that darkened it, and the score rewarded it (A 2.43, B 3.69). The score cannot tell
  that it erased the vowels.
- **D: as B, with his buzz's top above 5 kHz removed before it enters his folds.** HIS_BUZZ §2 already marks that
  top as "not his": the recovery's mouth model has no detail there. His buzz's own flow kick has as much energy at
  8-16 kHz as at 1-5 kHz, which a real glottal pulse does not. In D, 5-8 kHz comes to within 3 dB of his, and the
  0.8-5 kHz region stays like his.
- **Per sound, dB off his spectrogram (A / D):**
  - closer in D: ã 10.2 / 6.7, ɐ˞ 7.3 / 5.7, m 3.8 / 5.9 (worse in D);
  - worse in D: the n's 3.5, 6.1, 4.2 / 11.0, 5.8, 10.7.
  - The articulation was evolved for the blurred source and is not re-fitted here, so B and D's totals (3.69,
    3.54) are not a fair verdict on them.
- **Where the cause stands:**
  - That the blurring makes the spectrum's hole is isolated (A vs B: only "soft" changed).
  - That the hole is the squeak Da Boss hears is for his ear.
  - That the buzz's top is what made the crisp version too bright is isolated in the numbers (B vs D: only the
    buzz above 5 kHz changed).

Pieces (each at his loudness; identical mouth and movements, only his folds' input differs):
1. His clip.
2. A: the main mouth as evolved.
3. B: his folds closing crisply ("soft" 0).
4. D: as B, with his buzz's top (above 5 kHz) removed.

Made by `scripts/evolve/squeak_ab.py` (renders and measures A, B, D; `WAV=...` writes this file).

**Sealed predictions (written 14:08 UTC, before you hear it):**
- **B and D are clearly less squeaky than A** (~70 %), and you can hear vowels in them (~55 %).
- **B is harsh, buzzy or hissy** (~65 %): 12 dB too bright on top.
- **D is the most voice-like of the three** (~50 %), but its n's sound wrong (~40 %).
- **None sounds like him yet** (~85 %): the movements were evolved for the blurred source, and none were re-fitted.

**Da Boss's verdict (12-15, ~15:41):** "Can we stop? I am gonna be honest, both versions you've used have included
the squeak. It just sounds off."
- **The main prediction was wrong.** B and D were not less squeaky.
  - The blur is real in the numbers (the 0.8-5 kHz hole), but it is not the squeak he hears.
  - The squeak is in A, B and D. It is also in every mouth the evolution and the branches made, whatever their
    anatomy. Whatever makes it sits beneath all of them; it is not yet found.
- "None sounds like him" was right.
- **Stopped at his request** (15:42 UTC): the main evolution (generation 1112, 2.428), branch 3 (refine,
  generation 37), the supervisor and the hourly keep-alive. All saved and resumable; nothing adopted.

## evolve2_g1000.wav (2026-12-15: evolution 2 at generation 1000; a progress look)
Da Boss (13:43 UTC): "May I hear how he sounds at this particular moment".

Pieces:
1. His clip, 0.03-1.14 s.
2. The main mouth's best after 1000 generations, at his loudness. This is his rebuilt anatomy, unchanged: no branch
   has been adopted (branch 1 lost to the main; branch 2 is in its last stretch, behind).

How it was made: as evolve2_g50.wav, 950 generations further on. The run restarted its search twice (generations
~534 and ~750).

**Measured before you listen** (each family in multiples of its "same as him" tolerance; 1 = matches him):

| Family | Generation 1000 | Generation 50 | Textbook start |
|---|---|---|---|
| spectrogram | 2.26 | 3.6 | 4.3 |
| bands | 3.71 | 6.0 | 8.4 |
| loudness | 2.89 | 4.6 | 4.9 |
| hum | 2.77 | 4.6 | 4.8 |
| purity | 2.47 | 2.6 | 2.9 |
| mouth | 4.47 | 7.8 | 6.5 |
| joins | 0.83 | 1.4 | 2.1 |
| his s | 0.10 | 1.6 | 35 |

2 of 8 are at his (the joins and the s); the total is 2.44 (generation 50: 3.94).
- **Per sound, dB off his spectrogram (generation 50 in brackets):** n 3.4 (11.4), ã 10.2 (12.4), n 6.1 (10.6),
  ɐ˞ 7.3 (11.0), ɹ 3.6 (10.2), m 3.8 (9.3), ũ 6.6 (10.0), n 4.1 (8.0), iː 8.8 (12.5), ɕ 7.7 (8.6).
- **Loudness vs his:** all within 1.1 dB except the iː (−2.9) and the s (−2.1).
- **Still out of reach** (capacity check, ROADMAP "THE BRANCHED BNUY"): the ends of his vowel space. The ũ's 2nd
  tone is too high, the iː's too low.

**Sealed predictions (written 13:44 UTC, before you hear it):**
- **A clear step from generation 50** (~70 %): less mumbled, the phrase's shape and its murmurs (n, m) easier to
  follow.
- **The vowels are the weak part** (~60 %): the "a" in "Nan-" and the "ee" sound wrong (10 and 9 dB off). The
  "ee" is duller than his, toward "ih".
- **Still buzzy or synthetic** (~60 %), less "dial-up" than generation 50.
- **The s is softer than his** (~50 %).
- **It does not sound like him yet** (~85 %).

**Da Boss's verdict (12-15, ~13:48):** "He sounds squeaky and very much unnatural and not like an actual organic
being is saying it."
- Predictions: "not him yet" right. "Synthetic" right, and stronger than predicted: not organic at all.
- **"Squeaky" was not predicted.** Its cause is not yet isolated: no cause is claimed without an A/B.
- He said nothing about the step from generation 50, the vowels or the s.

## branches_now.wav (2026-12-15 13:50: the Branched Bnuy's two branches beside the main mouth; Da Boss was curious)
Da Boss: "Can I hear what the Branched Bnuy sounds like? I know it wasn't adopted but I'm curious".

Pieces (each at his loudness):
1. His clip.
2. The main mouth now: generation ~1004, his rebuilt anatomy as built; essentially the generation-1000 piece.
3. Branch 1, finished (not adopted: behind the main).
   - Anatomy: mouth ×1.49 longer, lips ×1.40 longer, vestibule (lips to teeth) +3.4 mm, neck ×0.65,
     tongue ×0.66, front width ×1.12.
   - Airway 11.3 cm (as built 9.7); head 6.9 cm (4.6).
4. Branch 2 now (still running, last stretch; behind the main).
   - Anatomy: back of the mouth ×0.57 narrower, front ×0.86, vestibule −4.8 mm, larynx cavity ×0.94.
   - Widest point of the mouth 6.2 mm (as built 9.6); airway 9.5 cm.
   - No bigger anywhere (smallness 0).

**Measured before you listen** (1 = matches him):

| Family | Main | Branch 1 | Branch 2 |
|---|---|---|---|
| spectrogram | 2.26 | 2.27 | 2.23 |
| bands | 3.72 | 4.26 | 3.69 |
| loudness | 2.89 | 3.33 | 2.88 |
| hum | 2.77 | 3.20 | 2.82 |
| purity | 2.47 | 2.55 | 2.56 |
| mouth | 4.48 | 5.40 | 4.50 |
| joins | 0.82 | 1.10 | 0.97 |
| his s | 0.09 | 0.27 | 0.17 |
| **total** | **2.44** | **2.80** | **2.48** |

Made by `WAV=reference/archive/branches_now.wav python scripts/evolve/branches_now.py`: `branch.py`'s own render and `listening3`, with branch 2's best
taken from its saved state (`branch_2_close_es.pkl`).

**Sealed predictions (written 13:50 UTC, before you hear it):**
- **Branch 2 is hard to tell from the main** (~65 %): their numbers are nearly the same.
- **Branch 1 sounds lower or rounder, less squeaky, than the main** (~50 %): its airway is 17 % longer and its head
  48 % longer. It is also more mumbled, less clear (~55 %), its numbers worse.
- **All three are still unnatural, not organic** (~85 %).
- **The squeak is in all three** (~65 %).

**Da Boss's verdict (12-15, ~14:02):** "It's all just squeaky. He doesn't sound like an organic being. It's so bad
that I don't even hear vowels and consonants- it's like I'm hearing a squeaky door opening and the phonemes are an
audio illusion. I don't know what to say. Could you help figure out why?"
- Predictions: "unnatural" and "the squeak in all three" right.
- The branches' anatomy changes did not touch the squeak. So whatever makes it is shared by every mouth, not set by
  the knobs they turned (a hint, not yet a proven cause).
- He hears no vowels or consonants at all, though the numbers (2.4, joins at his) said the phrase's shape was there.
  The numbers missed what he hears: BUILD_RULES §0 (numbers are advisory) in action.

## evolve2_g50.wav (2026-12-15: evolution 2 at generation 50, aimed 1:1 at his clip in every regard; a progress look)

## evolve2_g50.wav (2026-12-15: evolution 2 at generation 50, aimed 1:1 at his clip in every regard; a progress look)
Da Boss: "send me one at gen 50 so I know what's going on, then I will lay off until it's done."

**Da Boss's verdict (12-15):** "It is a very mumbled, buzzy outline. Sounds like dial up internet. But theoretically
this will just change with time. I'll leave you to it. Work as long as you need and make time be no object."

Pieces:
1. His clip, 0.03-1.14 s.
2. Evolution 2's best after 50 generations (from generation 46), at his loudness.

How it was made (`scripts/evolve/evolve2.py`, `identity.py`; ROADMAP "THE METHOD NOW, revised"):
- His rebuilt bun mouth. Each sound has a start and an end shape, plus the movements between sounds.
- Fresh from textbook gestures.
- Judged only against his clip, in eight families. No listener-models.
- Nothing is done after his mouth and head.

**Measured before you listen** (each family in multiples of its "same as him" tolerance; 1 = matches him; the
textbook start in brackets):

| Family | Generation 50 | Textbook start |
|---|---|---|
| spectrogram | 3.6 | 4.3 |
| bands | 6.0 | 8.4 |
| loudness | 4.6 | 4.9 |
| hum | 4.6 | 4.8 |
| purity | 2.6 | 2.9 |
| mouth | 7.8 | 6.5 |
| joins | 1.4 | 2.1 |
| his s | 1.6 | 35 |

None is at his yet (0 of 8).
- **Per sound:** 8-12.5 dB off his spectrogram.
- **Loudness vs his:** the ã +4.5 dB, the ũ −5 dB, the last n −7 dB.

**Sealed predictions (written 00:31 UTC, before you hear it):**
- **Not words yet:** a mumbled, buzzy approximation of the phrase's rhythm (~70 %). It is 50 generations into
  what took ~270 last time.
- **Still too bright or hissy on top** (~65 %).
- **No hard D:** its joins are already close to his (1.4), so the sounds melt into each other. If anything, too
  mushy (~60 %).
- **The s at the end is a soft hiss,** close to his (~60 %).
- **It does not sound like him yet** (~90 %).

## evolve1_stage1_g268.wav (2026-12-14: the evolution's stage 1 done: his phonemes, "Nannarmunis" with its s)
Da Boss: "Keep working until he says the right phonemes at least ... let me hear it once it is entirely done."

**Da Boss's verdict (12-15):** "I don't know how to feel about this, or how to articulate what is still wrong with it.
I feel like you relied too much on the phoneme recognizer rather than his actual clip. Now he is just saying
"nadarmunis" with a very hard D. The phoneme recognizer is just wrong there. He says Nannarmunis. You are trusting
something blindly again, which was against the rules we set."

**Measured after the verdict, against his clip directly (no recogniser):**
- **His second n:** a steady hum through its whole label (0.30-0.375 s), as loud as the vowels around it. The hum
  below 500 Hz rises, and the top (2-8 kHz) stays dark until the vowel.
- **Ours:** a short dip (0.32-0.34 s: 4 dB quieter, the top 25-30 dB down, i.e. shut) and then an early, abrupt
  release at 0.35 s, 25 ms before his boundary, over 13 ms, into a vowel 7-8 dB louder than his.
- That is a stop: a hard D.

**The cause is mine.** From generation 140 the judge's heaviest term was the recogniser's reading of his clip,
"nadʌmuːnis". The recogniser hears his own second n as half "d", so the search was pushed toward a d. The rules
make the recogniser advisory only (BUILD_RULES §0). I also called it done on that number.

Pieces:
1. His clip, 0.03-1.14 s.
2. The evolution's best (generation 268 of run 2; unchanged through generation 300), at his loudness.

How it was made: as evolve1_g74.wav. From generation 140 on, the judge put his phonemes first (NIGHT_LOG 21:22).
Every sound came from a textbook gesture by evolution alone; nothing from last month. Nothing is done after his
mouth and head.

**Measured before you listen** (advisory):
- **The recogniser's reading:** "nadʌmuːnis", exactly its reading of his clip (0 phone errors since generation
  ~268, held to 300).
- **Whole-phrase word check:** 0.48 (his clip 0.42; textbook start 3.28).
- **Per sound, what the recogniser hears** (top two, his → ours):

  | Sound | His | Ours |
  |---|---|---|
  | n | n .97 | n .48 / a .32 |
  | ã | n .49 / a .43 | a .58 |
  | n | n .46 / d .33 | **d .77** |
  | ɐ˞ | ʌ .27 / d .26 | ʌ .47 |
  | ɹ | m .45 / n .21 | n .30 / m .25 |
  | m | m .96 | m .92 |
  | ũ | uː .47 | uː .67 |
  | n | n .96 | n .86 |
  | iː | n .60 / i .34 | n .45 / i .17 |
  | s | s .81 | s .87 |

  The recogniser hears his own second n as half "d"; ours leans much further to "d". The first n is weaker than
  his.
- **His voice's quality** (only guarded in this stage):
  - speaker likeness 0.68;
  - apparent age 24 (his 17.7);
  - brightness vs his: +10 dB at 4-8 kHz and +9 dB at 8-16 kHz (1-4 kHz matches);
  - naturalness 4.2 (his clip 3.7).

**Sealed predictions (written 23:06 UTC, before you hear it):**
- **You hear the phrase's sounds in order,** recognisably "nan-ar-munis"-shaped (~65 %).
- **The second n sounds like "d"** ("na-dar-") (~60 %).
- **The first n is weaker than his but heard as N, not L** (~50 %).
- **"-munis" is the best part** (~70 %): its m, oo, n, ee and s are each heard almost as in his clip.
- **The voice is still unlike him** (~85 %): brighter and hissier on top, older, not his hum. The next problem.
- **The s is a clear hiss** (~70 %).

## evolve1_g74.wav (2026-12-14: the evolution's first listening checkpoint, "Nannarmunis" with its s; ROADMAP "THE METHOD NOW", 12-14)
Da Boss: "Make an algorithm that iterates him saying these vowels and consonants, with the clip as the goal ...
generation at a time."

**Da Boss's verdict (12-14):** "It's alright. Just keep pushing. The problem here is that it sounds way too unlike him
in his actual vocal quality, we're back to that problem. But I figure we do one problem at a time. Keep working until
he says the right phonemes at least."

Pieces:
1. His clip, 0.03-1.14 s ("Nannarmunis" and its s).
2. The best of the evolution after 75 generations (from generation 74), at his loudness.

How it was made:
- His rebuilt bun mouth as built.
- Every sound started from a textbook gesture. 75 generations of 24 (CMA-ES, `scripts/evolve/evolve1.py`)
  evolved, for each of his 10 sounds:
  - the 11 mouth controls;
  - the nostril scrunch;
  - how hard, how breathy and how softly his folds vibrate;
  - the timing of every movement.
- Judged against his clip by `scripts/evolve/ear.py`.
- His pitch and each sound's place in time come from his clip. Nothing is done after his mouth and head.
- Run 2 (run 1 was stopped at generation 25: it lost his words; see NIGHT_LOG 20:03 and 20:29).

**Measured before you listen** (advisory):
- The recogniser hears "nanmuːmis" (his clip: "nadʌmuːnis"; hummy1: "maramanuna").
- Whole-phrase word check 1.43 (his clip 0.42; the textbook start 3.28; hummy1 3.66).
- Speaker likeness 0.74 (hummy1 0.55).
- Apparent age 28 (his 17.7 on the same reading).
- Brightness vs his: +7.9 dB at 4-8 kHz and +14.5 dB at 8-16 kHz (hummy1: +15 / +17); 1-4 kHz now 3-5 dB darker
  than his.
- Per sound, the recogniser hears these furthest from his: the "-r" and the last n (worst), the second n and
  the "ar".

**Sealed predictions (written 20:42 UTC, before you hear it):**
- **It sounds like an attempt at the word,** "nan-mu-mis"-like, clearly more word-like than hummy1 (~70 %).
- **The middle "-nar-" is smeared or missing** (~60 %): the "ar" and "r" are the sounds heard furthest from his.
- **The last n sounds like m** ("-mis", not "-nis") (~55 %).
- **The first n is heard as N, not L** (~50 %).
- **The final s is audible as a hiss** (~65 %).
- **It still has a thin or hissy top, less than hummy1** (~55 %).
- **It sounds older or bigger than him** (~45 %).
- **It does not yet sound like him** (~80 %): 75 generations in, the search is still moving fast.

## hummy1_phrase.wav (2026-12-14: Hummy Bnuy's first whole phrase in his rebuilt mouth; docs/BUN_REBUILD.md §13)
Da Boss: "I think you're gonna have to actually put these things together so I can see if Hummy Bnuy was a success."

**Da Boss's verdict (12-14):** "What exactly am I listening to? It doesn't sound right at all."

**Measured after the verdict** (advisory). All three of our pieces are far brighter than his clip:
- compared with his clip, overall: +6-7 dB at 1-2 and 2-4 kHz, +15 dB at 4-8 kHz, +17 dB at 8-16 kHz;
- earlier phrase files were at most +10 at 4-8 kHz (day1: +10; morning18: +4; hum7: +5-7).

The excess is in the vowels and the second n, at 4-8 kHz:
- ã +25, ɹ +24.5, ɐ˞ +16.5, second n +18;
- the "ee" has +22 dB at 1-2 kHz where his has a deep dip.

The vowels were fitted in this mouth in one quick pass, without first testing whether it can make them (BUILD_RULES
§0: capacity tests before fitting). The rebuild had only been tested on his four murmurs.

Pieces:
1. His clip, "Nannarmunis".
2. **Version A:** his nose at the data's size, with each n's own scrunch (first n ×0.24, last n ×0.12).
3. **Version B:** 12-12's smaller nose, with each n's own scrunch (×0.29 / ×0.12).
4. **Version A with his nostrils never scrunched** (the same body), to hear what the scrunch does.

How it was made:
- **The sounds:**
  - his four murmurs at the positions the searches found;
  - his five vowels fitted in this mouth for each nose (ã 10.3, ɐ˞ 7.3, ɹ 8.3-8.7, ũ 5.6-5.7, iː 16.0-16.7 dB).
- **The timing,** from his clip's labels:
  - into an n or m the mouth closes over 15 ms;
  - out of one it opens over 25 ms;
  - vowel to vowel it glides over 40 ms;
  - his nostrils scrunch and relax on the same timing.
- **The voice:**
  - his buzz, re-timed to his clip's pitch;
  - his m and last n closing ~1 ms more softly;
  - through his head;
  - each piece at his loudness.
- **Not built:** the "s" (as in every phrase file).
- Made by: `python scripts/rebuild/phrase4.py`, then `python scripts/footing/morning.py reference/archive/hummy1_phrase.wav out/rebuild/phrase4_A.npy out/rebuild/phrase4_B.npy out/rebuild/phrase4_A0.npy`.

**Measured before you listen** (advisory):
- The phoneme recogniser hears: his clip "nanʌmuni"; A "marmanuna"; B "mananudʌ"; A unscrunched "mamanuna".
- Its ɹ is heard as "l" in A, and its m as "n" in all three.
- The first n is heard as "m" in all three, even unscrunched.
- B's last n and "ee" are heard as "d".
- The scrunch makes the n's much quieter than his:
  - with the scrunch, the first n is −10 dB and the last n −17 dB;
  - unscrunched, they are −2 and −4 dB.

  The held-sound score compares each sound's tone shape, not its loudness next to the vowels, so the search could
  not see this.

**Sealed predictions (written 19:23 UTC, before you hear it):**
- **It sounds more mechanical than the VTL Prince renders** (~65 %): the transitions are simple glides, nothing
  tuned to his clip yet. It sounds like a small creature, not a human doing an impression (~55 %): the mouth is his
  bun mouth.
- **In A and B the first and last n are weak or swallowed** (~60 %): the first heard as "m" or "b", the last as a
  soft "d" or nearly missing. In piece 4 they are fuller but more "m"- or "L"-like (~50 %).
- **A and B sound nearly the same** (~70 %). If there is a difference, it is at the last n (B more "d"-like).
- **The ending "-nee" is too dull,** not bright enough (~60 %): his "ee" is the sound this mouth reaches least
  (16 dB).
- **At least one n heard clearly as N, not L, in A or B** (~40 %).

## scrunch1_murmurs.wav (2026-12-14: Hummy Bnuy's nose, both versions; docs/BUN_REBUILD.md §12)
Da Boss: "Could I hear how he would sound in both versions?" The rebuilt mouth makes his four held murmurs so far,
not the whole phrase (its vowels are not fitted in it yet), so these are his n, n, m, n each held 0.3 s at his pitch
with his buzz: steady hums, not words.

Pieces:
1. His clip, "Nannarmunis" (0.03-1.00 s), for reference.
2. **Version A:** his nose at the data's size; each n's own scrunch (first n ×0.25, second n at rest, last n ×0.12).
   Scores 11.80 / 8.65 / 3.55 / 7.91.
3. **Version B:** 12-12's smaller nose (passages −15 %, nostrils −11 %); each n's own scrunch (×0.29 / at rest /
   ×0.12). Scores 11.58 / 8.55 / 3.49 / 8.34.

Each murmur is at the loudness of his own murmur, through his head (the same head filter as every earlier render),
with 10 ms fades. Every render was checked to give exactly its saved score.

Made by: `python scripts/rebuild/listen4.py reference/archive/scrunch1_murmurs.wav`.

Anatomy audit:
- A: every nose size at the data's.
- B: passages −15 % (the edge of ±15 %).
- Both: the scrunch is his own nose's muscles (a movement, not an anatomy change), and the sinuses are inside the
  data.
- Not post-processing: nothing is done to any sound but loudness, fades and his head's filter.

**Sealed predictions (written 19:03 UTC, before you hear it):**
- **A and B sound nearly the same** (~65 % you hear little or no difference). If you hear one, it is in the last n
  (the 4th hum: A's a little darker and closer) or the first n.
- **Every hum is a nasal hum, N/M-like rather than L-like** (~70 %), because the mouth is sealed and the sound comes
  out of the nose. That says nothing yet about the phrase: his L-ness lives in the moves into and out of each sound,
  which held hums don't have.
- **The first n (the 1st hum of each version) has a thin, buzzy or hissy edge on top** that his doesn't (~50 %):
  it is 14 dB too bright at 4-8 kHz.
- **Something sounds synthetic or "through a window"** (~50 %): held steady hums with no movement.

## onevoice_P1_clip_vs_model.wav
Clip phrase, then model phrase. One physical puff voice (the same vocal cords for all
12 voiced sounds) through the one reverse-engineered mouth (mouth_inverse_P1, 10.7 dB
tone error), moving between sound positions. Loudness = breath pressure on the source,
no output processing. Consonants silent (phase C). Verdict: pending.

## listen2_his_voice_his_mouth.wav (PLAN step 3, Listen 2)
Clip phrase, then model phrase. His real voice (cycles recovered from the clip by
quasi-closed-phase inverse filtering), buzz by buzz through the one mouth refitted to
that voice (mouth_inverse_H2: 9.5 dB fit, m sealed). Consonants silent. Verdict: pending.

## listen2b_whole_phrase_fit.wav (step 3 tightening)
Clip phrase, then model. His real voice buzz by buzz; mouth positions, anatomy and the
movement between sounds fitted together on every 5 ms of the phrase (phrase_fit F1);
smooth breath contour, voicing eases in/out, tube validity per shape. Whole-phrase
likeness 7.28 dB (Listen 2: 8.62). Verdict: pending.

## listen2c_walls_radiate.wav (step 3 tightening)
Clip phrase, then model. Same as listen2b, plus two physical additions to the one mouth:
the nose's turbinate surface (fitted x10.9 viscous loss) and the yielding walls of his
mouth and throat radiating sound (output = lips + nostrils + walls). Refit on the whole
phrase (phrase_fit F4). Whole-phrase likeness 6.77 dB (listen2b 7.28, Listen 2 8.62);
tone error 8.1 dB. Verdict: pending.

## ladder_voice_cleanness.wav (step 3, a question for Da Boss)
Per phrase: the clip, then the model three times (mouth F4, no cord gap yet):
1. his recovered cycles as they are (listen2c);
2. each cycle averaged with its two neighbours (his clarity of upper tones measured
   2-5 kHz 16.7 dB / 5-9 kHz 4.7 dB; this gives 18.9 / 7.1; as-is gives 13.6 / 0.2);
3. averaged over five cycles (21.1 / 9.4, cleaner than him).
Whole-phrase 6.77 / 6.41 / 6.47 dB. Verdict: pending.

## listen2d_cord_gap_clean_cycles.wav (step 3 tightening)
Clip phrase, then model. Since listen2c: the vocal-cord gap loads the tube (fitted mean
opening 0.0018 cm2; removes the sharp 6 kHz ring heard as "tinny"), and his cycles are each
averaged with their two neighbours (Da Boss approved; recovery error removed, upper tones
as clean as his). Whole-phrase refit (F5). Whole-phrase likeness 6.04 dB (listen2c 6.77);
tone error 8.0 dB; "ee" 7.3 -> 6.0, "ã" 4.3 -> 3.4. Verdict: pending.

## listen2e_top_end.wav (step 3 tightening)
Clip phrase, then model. Since listen2d: the fit's judge now scores every band that stands
above the recording's hiss (the old -50 dB cut hid his 7-11 kHz "air"). Refit F6.
Average gap at 7.2 / 9 / 11.4 kHz: listen2d -18 / -14 / -9 dB, now +2 / -2 / +1.
Whole phrase, new judge 8.41 -> 7.42 dB; old judge 6.04 -> 6.65 (the low mids, 450-900 Hz,
came out 1-2 dB fuller); tone error 8.0 -> 7.8. Head radius 4.0 -> 3.46 cm. Verdict: pending.

## listen2f_size_losses_pooled_voice.wav (step 3 tightening)
Clip phrase, then model. Since listen2e: (1) tube losses grow as his small tubes narrow
(boundary-layer physics; no new setting); (2) the fit's judge weights each band by how far it
stands above the hiss (the flat judge had traded his hum for faint air); (3) buzzes rendered at
their exact instants with one continuous fold rhythm (jitter roughly halved where worst); (4) his
cycles pooled by pitch (three pools), blending over 4 cycles at pool changes, so no voice jumps at
sound joins. Refit F9. Whole phrase (audibility judge) 6.66 -> 6.19 dB; old judge 6.41 -> 5.96;
ee hum up 2-5 dB, ee F1 down 30-45 Hz. Verdict: pending.

## listen2g_anatomical_controls.wav (step 3 tightening)
Clip phrase, then model. Since listen2f: three anatomical controls per sound (throat width,
soft palate lowered into the passage, lip spread; BUILD_RULES ledger), the "i" of "munis" with
its own position, and each recovered cycle's slow level drift removed (his old loudness swells
no longer replayed). Refit F12. Whole phrase (audibility judge) 6.19 -> 5.87 dB; all bands
6.94 -> 6.60; old judge 5.96 -> 5.58. Verdict: pending.

## listen3_provisional_consonants.wav (PROVISIONAL: the whole phrase with consonants)
Da Boss: "provisionally reconstruct the whole thing with consonants ... maybe that's why I'm
hearing this." Clip phrase, then model. Mouth F13 (anatomical controls + per-sound shape terms +
measured-mouth guide). New, all from the same mouth (scripts/build/consonants.py):
- voiced closures: his voice hums on (as long as the clip shows pitch) while the tongue tip closes
  for "t" (the "n" position, nose shut), heard through the walls; tails match his (~-35 dB)
- soft s: turbulence at the tongue-front gap, shaped by the mouth in front of it
- t: a burst where the tip lets go, then breath from the cords through the opening mouth
- p: his weak p, breath through the lips opening wide
- noise spectrum from the jet (Strouhal frequency from the soft-voice lung pressure and gap width),
  plane-wave limit applied as for the voice
PROVISIONAL: each consonant's loudness over time is matched to the clip (relative to his vowels).
Brightness centre his/model: t 4.1-4.9/4.5-5 kHz; soft s 4.4-5.2/~7 kHz; p ~2/~4.5 kHz.
Voiced-sound whole-phrase likeness 5.56 dB. Verdict: Da Boss: "really bad"; "Nannarmunis" -> "La La Lillies", "Peet teet tee" -> "Kekeke"; babyish, higher, more tinny, monotone; static buzz; volume steps, choppy; no warmth, no hum.

## listen3b_consonants_resonances.wav (PROVISIONAL, with consonants)
After Da Boss on listen3 ("La La Lillies", "Kekeke", higher/tinny/monotone, static buzz, no warmth):
- fast tongue tip and lips (closures open/shut in ~15 ms; the slow 40-70 ms glides made n sound like l)
- "t" before "ee": hiss where the tongue blade lets go at the front palate, then breath (was breath
  shaped by the "ee" into one mid peak, heard as "k"); turbulence falls ~12 dB/octave above its jet
  frequency; t centre 5.3-6.2 kHz (his 4.7-4.9), soft s 4.8-5.9 (3.6-5.2), p 2.2-3.3 (~2)
- the fit now targets his resonances (F1/F2, read the same way from his measured mouth and the tube)
- the judge counts audible excess (a buzz where he is quiet) as well as shortfall
Refit F14. Pitch identical to his. Whole phrase (current judge) listen3 6.33 -> 6.12 dB.
NOT fixed: nasal buzz (his voice in hums has weak upper tones; the model's voice is recovered from
open vowels only), warmth of the first "ee" and "ã". Verdict: Da Boss: "straight up worse": muted, tinny, bad diction (La La Lillies, Kekeke), no hum, buzz and static, no warmth, no bnuyness, muffled, much quieter.

## listen3c_fixed_spike_same_loudness.wav (listen3b, repaired)
listen3b had a bug: the consonant loudness matching divided by a near-silent frame edge and made a
spike in the first "t" hiss ~30 dB above everything; the file scales each phrase by its peak, so
"peet teet tee" played ~30 dB too quiet. Fixed (smoothed energies, capped gain). Also, clip and model
are now played at the same loudness (rms over his voiced sounds) instead of the same peak (the
model's voice is a little peakier, so it always played 1-2 dB quieter than the clip). Same mouth
(F14) as listen3b. Verdict: Da Boss: "louder but not in a good way": uncanny, muffled, robotic, monotone, low fidelity. Later: "a lot closer compared to how bad it's been, but still about as bad". This is VERSION 1.

## ab_previous_vs_his_movements.wav (A/B for Da Boss)
Per phrase: the clip, then the previous mouth (listen3c, F14), then the mouth driven by his measured
movements (inversion tool, SPARC: jaw, tongue height, tongue forward, lips, rounding come from his
movements; the mouth's anatomy and conversions fitted around them; refit T2). Both with consonants.
Scores say the new one is worse (whole phrase 6.1 -> 7.9 dB; the "i" of "munis" nearly closes, the
middle "n" and "ũ" worse). Your ear decides. Verdict: Da Boss: "a mixed bag": the new movements slightly more computery and low fidelity, muffled, a bit of static; diction a bit better; still babyish.

## abc_previous_movements_combined.wav (A/B/C for Da Boss)
Per phrase: the clip, then (1) previous mouth (listen3c), (2) driven by his measured movements (T2),
(3) combined: his measured movements set each sound, each may fine-tune within +-0.15 (costed),
glides refitted (T3). All with consonants. Whole phrase: 6.1 / 7.7 / 6.4 dB. In (3) the "i" of
"munis" opens again (0.2 mm gap; 10.6 -> 7.1 dB). Verdict: Da Boss: "The first is still the best" (version 1); the new movements were tailored into the mouth instead of the mouth taking them; keep 1 and improve it holistically.

## step1_ee_lips.wav (version 1 + one change)
Per phrase: the clip, version 1 (listen3c mouth), version 1 with ONE change: the "ee"s and the "i" of
"munis" no longer round and spread their lips at once; the lips are relaxed as the inversion tool reads
him, and only those sounds' other controls refit with the whole-phrase judge (top end included).
Trade-off: tones up to ~5 kHz match better, but the top end (>7 kHz, his "air") is weaker; on the "ee"
frames the whole-phrase judge goes 6.0 -> 6.75 dB. Everything else untouched. Verdict: Da Boss: still babyish, still muffled, still volume steps, no warm bnuyish hum, still "la la lillies" / "kekeke".

## overnight_1_diction.wav (overnight tuning, checkpoint 1)
Per phrase: the clip, then the model tuned by ear-models (phoneme recogniser, apparent age, speaker
likeness; docs/OVERNIGHT_REPORT.md), starting from version 1. Heard per sound now vs version 1:
m: m 0.88 (was l 0.65); middle n: n 0.62; t: t 0.86 (was tʃ/k); p: p 0.61 (was k 0.76); soft s: s 0.80
(was sh 0.77); ɹ: l 0.30 / r 0.24 (was l 0.39 / r 0.13). Apparent age 8.4 (his 13; version 1 ~7-9).
Adds breath (pulsed aspiration at the folds) at his measured level. State: models/perc_state_overnight1.json.

## overnight_2_older.wav (overnight tuning, checkpoint 2)
Per phrase: the clip, then the model. Larynx at 3.0 cm (within his approved adaptation's existing range,
1.1-3.4 cm; was 2.3-2.4) with the vowels, nasals, r-sounds and consonants re-tuned for that length.
Apparent age 13.2 (his 13.1; version 1 ~7-9). Heard per sound: m 0.75, middle n 0.87, ɹ r 0.60, p 0.83,
soft s 0.90, t 0.78/0.73; open: the last t (heard r 0.32) and ɐ˞. State: models/perc_state_overnight2.json.

## overnight_3_size080.wav (overnight tuning, checkpoint 3: current best)
Per phrase: the clip, then the model. His mouth scaled to 0.80 of the reference rabbit (was 0.75; +6.7%,
within natural variation; still a small bun): his resonances had been several percent too high, which is
what made him sound younger (diagnostic: shifting his own clip up 11% makes the age model hear 4 years).
Larynx back at 2.4 cm (the deeper 3.0 cm larynx fixed age but rang at 7 kHz: tinny, less natural).
Mouth re-tuned at the new size. Apparent age 12.9 (his 13.1), naturalness MOS 4.12 (clip 3.23;
version 1 2.51), diction 0.060 (version 1 0.21). Heard: p 0.84, t 0.86/0.76, s 0.87, n 0.90-0.98,
m 0.47; still wrong: ɹ (r/l 0.28 each), last t. State: models/perc_state_overnight3.json.

## overnight_4_glides.wav (overnight tuning, checkpoint 4: current best)
Checkpoint 3 plus the glides into and out of ɹ and m retimed by ear-model (ɹ lasts 50 ms, so it is mostly
movement). Heard: m 0.85, ɹ r 0.44 / l 0.33, n 0.94-0.98, ũ u 0.67, p 0.87, s 0.89, t 0.86/0.76;
diction mismatch 0.041 (version 1: 0.21), naturalness 4.15, speaker likeness 0.74, apparent age 11.8.
State: models/perc_state_overnight4.json.

## overnight_5_smoother.wav (overnight tuning, checkpoint 5)
Checkpoint 4 with the tongue starting to close for each "t" 15 ms before the vowel's label ends (the
loudness steps you hear after each "ee"), consonants re-tuned around it. Loudness tracking vs his
2.95 -> 2.41 dB; diction 0.045, apparent age 12.7, naturalness 4.11, speaker likeness 0.71.
State: models/perc_state_overnight5.json. Compare with overnight_4_glides.wav by ear.

## overnight_6_best.wav (overnight tuning, checkpoint 6: CURRENT BEST)
Checkpoint 5 plus: his voice starts when his own pitch starts (during the release of his weak, voiced p),
consonants re-tuned. Diction mismatch 0.042 (version 1: 0.21); p heard as p 0.83 (version 1: k 0.76);
loudness steps vs his 2.12 dB (checkpoint 4: 2.95); naturalness 4.34 (version 1: 2.51); apparent age 13.0
(his 13.1); speaker likeness 0.75 (version 1: 0.62). State: models/perc_state_overnight6.json.

## overnight_7_r.wav (overnight tuning, checkpoint 7)
Checkpoint 6 with the r-sounds re-tuned with focus on ɹ: heard as r 0.60 / l 0.19 (version 1: l 0.39 /
r 0.13; checkpoint 6: r 0.44 / l 0.33). Diction mismatch 0.038 (best), apparent age 14.1 (his 13.1),
naturalness 4.21, speaker likeness 0.74. State: models/perc_state_overnight7.json. Compare with
overnight_6_best.wav by ear.

## overnight_8_best.wav (overnight tuning, checkpoint 8: CURRENT BEST)
Checkpoint 7 with the r-sounds tuned again (focus on ɐ˞ and ɹ). Recogniser transcribes "nanmunis | pititi"
(his clip: "nanʌmunis | pititi"; version 1: "nalalmuniʃ | kikki"). ɹ heard as r 0.60, m 0.71, p 0.83,
t 0.87-0.92, s 0.83. Diction mismatch 0.040, naturalness 4.32, apparent age 13.3 (his 13.1), speaker
likeness 0.73, loudness steps 2.1 dB, warmth = his. State: models/perc_state_overnight8.json.

## morning_compare.wav (for Da Boss, morning)
Per phrase: the clip, version 1 (listen3c: what you last judged), then checkpoint 8 (overnight_8_best).
Equal loudness. Recogniser: clip "nanʌmunis | pititi", version 1 "nalalmuniʃ | kikki", checkpoint 8
"nanmunis | pititi".
**Verdict:** Da Boss on checkpoint 8: "Better." Still muffled; still computery (harsh volume steps); "Lannlillies" for "Nannarmunis", "Pekeke" for "peet teet tee"; the age focus gave a pitch and inflection unlike him (he is a little bun, not a person of an age).

## cons1_compare.wav (2026-11-20: consonants made by their own articulators)
Per phrase: the clip, checkpoint 8 (what you last heard), then the new version. Equal loudness.
Da Boss asked why it always made "L" and "K" sounds. Found (docs/CONSONANT_FINDINGS.md): the "m" was shut
with the tongue and the "ɹ" with the tongue tip (the gestures of "n"/"l"); his r-colouring (a ~2.5 kHz third
resonance) was missing; a "t" pulled the whole tongue into the "n" shape and never released the tip; the
noises went through one fixed "ee" mouth and were turned up over his voiced vowel starts; the voice cut
dead inside closures. Now every consonant is made by its own articulator on the moving mouth. ɹ steady
error 9.4 -> 1.8 dB, its resonances 569/1643/2531 (his 565/1655/2561); t bursts 4.5/5.6 kHz (his 4.2/4.5;
was 7.5); consonant movements vs his 6.6 -> 6.1 dB; naturalness 4.23 (checkpoint 8 4.32). Still open: the
first "n". State: models/perc_state_cons1.json (render with GEST=1). Model alone: cons1_model.wav.
**Verdict:** Da Boss: "It still isn't fixed": still an L in "Nannarmunis"; "peet teet tee" less "Pekeke" but still a K; increasingly artificial: harsh volume steps, muffled, muted, low fidelity, a bit tinny, computery, no bnuy warmth or charm. "Scrap the consonants and redo them entirely."

## rebuild1_compare.wav (2026-11-20: consonants rebuilt from scratch — first pass, NOT better yet)
Per phrase: the clip, checkpoint 8, then the rebuild. Da Boss: "scrap the consonants and redo them entirely."
Every consonant is now a movement of his mouth or cords taken from his measured spec (soft voiced p through
his leaking split lip; final t that never closes; crisp t from the tip sealing and his cords parting; soft
S 2 cm back with a hum under it; hum straight through n, m, r), and every hiss, burst and pop comes from air
moving through his mouth (scripts/build/td_mouth.py) — no pasted noise, no consonant loudness copied. His
voice goes through his mouth as before. t bursts now land where his do (4.2/4.2 kHz vs his 4.2/4.5; before
7.5); soft S at his level. But by every measure it is not better overall yet: naturalness predictor 2.72
(checkpoint 8: 4.32), the p 7 dB too loud, the first n still "l". Sent so Da Boss's ear can say whether the
L and K are gone. Details: docs/CONSONANT_FINDINGS.md. State: models/perc_state_td.json + render_td.py.
**Da Boss's verdict: worse. "Pekeke" became "Lelele" and "La La Lillies" got a lot worse. Rolled back**
(checkpoint 8 is the active version again; the rebuild's code is in git history, commit "Rebuild the
consonants from scratch on airflow"). His diagnosis: structural — a rigid tube with air blown through it,
not a little bun mouth that moves; no vibration, no room. Measured afterwards: his clip lingers after each
sound (within 15-20 dB for ~100 ms, 4-8 kHz included; ~100-600 dB/s) where the model drops to digital
silence 5-15x faster: his recording has a room, the model is dry.


## vtl_ee_step1.wav (2026-11-21: VocalTractLab path, step 1 — his folds and his "ee")
Three times: his "ee" from the clip, checkpoint 8's, then VocalTractLab's physics with his bun mouth on top
and his vocal folds calibrated once (pitch follows his for this test only; breath rises and falls at the
ends; one playback gain per piece). Tone error vs his three "ee"s 5.20 dB (old engine ~4.5-5.9).
For Da Boss: does the third one sound like a little bun's "ee", and does it sound less rigid than the second?
**Da Boss's verdict:** "It's breathier? But not in a nice, warm, hummy, *him* way." (The fold fit found a
leaky-folds shortcut: breathiness was not measured.)



## vtl_step2_ee_n.wav (2026-11-24: ROADMAP Step 2 + 3.1 — folds that vibrate, his anatomy, his tissue)
Four times: his "n" (0.73 s) and his three "ee"s, each as his clip | checkpoint 8 | the engine. Then the engine
alone: an "ee" held 0.6 s at 350 Hz and an "nnn" held at 265 Hz (to hear the hum itself).
The engine: VocalTractLab (our build) with his bun mouth, his own windpipe/nose (no human side parts any more),
his tissue per region, and self-oscillating bun-sized vocal folds, all fitted ONCE on these four sounds
(models/vtl_folds2_onset2.json, J 3.90). Every sound starts from rest with his breath rising (30 ms) and fades
at the end; one playback gain per piece. Pitch: his contour (test only), the command scaled by one constant
(x1.062: his folds land ~6 % under the pitch asked for). The engine "n" starts from silence (his runs on from
the sound before), so its first fold contact is audible as a crisp start.
Measured (engine vs his): HNR 31-33 vs 27-36 dB; H1-H2 15/26/23/18 vs 16/32/18/12 dB; held: jitter
0.24-0.29 % (his 0.1-0.2), shimmer 0.22-0.24 dB (his 0.09-0.26); harmonics ~8.3 dB rms off (1-2.5 kHz
+5..+9 dB too strong, 2.5-5 kHz -7..-9 dB too weak).
For Da Boss: is the third piece of each a warm, hummy him (not breathy)? Better or worse than the second?
**Da Boss's verdict:** "Okay it sounds purely like a computer tone now. It isn't a hum, it is a tonal buzz that sounds
purely like a computer."

## vtl_step2b_buzzfix.wav (2026-11-25: the buzz scored)
Same layout as vtl_step2_ee_n.wav (his | checkpoint 8 | engine, x4, then a held "ee" and "nnn"). After the
verdict "a tonal buzz", three things the fit had never scored were measured and added for every sound
(scripts/listen/voice_cells.py): how far the strongest 1-2.5 kHz harmonics sit under the first (his 42-49 dB;
the buzzing file 31-34), the 2.5-5 kHz cluster, and how pure the harmonics are per band (his are partly airy
above 1 kHz; the buzzing file's were pure lines). Validated: checkpoint 8 scores 8.6, the buzzing file 17.5.
Refit (models/vtl_folds2_buzz.json, J 5.72 on all cells): mid harmonics now 38-45 dB under the first, purity
1-2.5 kHz 20-26 dB (his 13-29); a little more breath noise at the folds, stiffer thin walls, a narrow mouth
for air friction. Average "ee" tone error went up (8.3 -> 10-11 dB): the old average hid the buzz.
Pitch command x1.062 as before (folds land ~6 % low).
For Da Boss: less buzzy / less computer? Any closer to his hum?
**Da Boss's verdict:** (pending)

## vtl_step2c_buzz2.wav (2026-11-30: the buzz-aware fit, continued)
Same layout (his | checkpoint 8 | engine, x4, then a held "ee" and "nnn"). models/vtl_folds2_buzz2.json
(J 4.31 on all cells, incl. the buzz cells): "n" tones 2.7 dB, "ee" 8.8-9.2 dB; mid harmonics 38-46 dB under the
first (his 42-49), purity 1-2.5 kHz 17-26 dB (his 13-29); the engine "n" now rougher than his (HNR 20 vs 36).
Pitch command x1.049 (the fit's pitch cells; his "ee" pitch is pulled down by his first resonance).
Sent in place of vtl_step2b_buzzfix.wav (J 5.72), which had no verdict yet.
**Da Boss's verdict:** "The checkpoint sounds better than like, all of these. Take a step back- how are you making these
sounds? Respectfully, they just sound like straight up tones" (covers 2b and 2c).


## vtl_mouth1.wav (2026-11-30: checkpoint 8's mouth with VocalTractLab's physics added)
Per phrase: his clip | checkpoint 8 | checkpoint 8's mouth with the engine's physics added. Voiced sounds only in
both models (consonant noise off, the same for both); equal loudness over his voiced sounds; nothing else done.
The third: the same buzz (his), the same shapes and movements, the same head, walls and losses; his buzz flows as
air into VocalTractLab's tube, which moves with his mouth. Measured vs his clip: 8.3 dB (checkpoint 8: 7.1), the
difference mostly the "n"s' 5-9 kHz (the engine's nose brighter).
For Da Boss: does the third still sound like checkpoint 8, his buzz and all? Any better or worse?
**Da Boss's verdict:** "it's a lot better. I am not entirely happy with the humminess yet, it could be a tiny bit softer
and more bnuy, but I think this was part of the missing link we've been missing for a while. It's hard for something
to hum if it literally can't vibrate. And it does sound better, despite being a little bit more off." -> the search,
vowels first (ROADMAP Step 6 on this base).

## vtl_mouth2_vowels.wav (2026-12-02: the vowel search on the new base)
Per phrase: his clip | vtl_mouth1 (checkpoint 8's mouth + VocalTractLab physics) | after the vowel search
(models/vowel_search.json; scripts/build/vowel_search.py). Voiced sounds only, as before; his buzz untouched.
The search (250 rounds x 16, CMA-ES) varied the vowels' bun controls and the engine's physics (tissue per region,
losses, nostrils, airflow), scoring each vowel on its own (78 cells) plus the whole voiced phrase: J 13.8 -> 5.8.
"ee"s softer: mid harmonics under the first 38/38/42 -> 48.5/47/44 dB (his 49/42/45); first "ee" hum 17.7 ->
23.4 dB (his 31.8); "ɐ˞" mid 26 -> 17 (his 12.5); the "ee"s' 5-9 kHz now near his. Worse: "ã" and the "n" just
before "i" brighter at 5-9 kHz (the "n"s are not scored on their own yet). Found: heavier, less damped larynx,
throat and lip tissue; stiffer lips and mouth walls (lips near the x5 limit); a darker nose; airflow at its
minimum (1 cm3/s: his buzz already carries his airflow's effects).
For Da Boss: is the hum softer, more bnuy? Anything lost?
**Da Boss's verdict:** "It sounds a lot better, but I think we could still improve the vowels before we move on."


## vtl_mouth3_revamp.wav (2026-12-02: his mouth's spaces revamped, the "r" unsealed)
Per phrase: his clip | before the revamp (the round-1 vowel search, vtl_mouth2) | after the revamp. Voiced sounds
only, his own buzz. Changes: the "r" no longer seals his mouth (an r narrows, never closes), his throat pockets
(piriform fossae) and small rabbit sinuses added, "ɐ˞" and the "r" reshaped; every sound within 50 % of its score
at the start (Da Boss's test), most far better. The recogniser now hears his "r" as "r" (0.86; his 0.81; before:
"a/l") and his "m" as "m" (0.87; before: "l"). Total score 39.4 -> 24.0 (checkpoint 8: 24.0). Still missing:
"ɐ˞"'s r-colouring.
For Da Boss: do the "r" and the "m" sound right now? The "L" in "nannarmunis"?
**Da Boss's verdict:** "This is the new baseline. Keep the old Checkpointed one in storage, but this is decent. ... every
consonant still sounds like L. It sounds a bit less like \"la la lillies\" but it definitely still sounds like that. We need
to actually make him be able to make more complicated consonants than L" -> a full review of the sounds he cannot make.

## hum1_before.wav (2026-12-02: Prince's Priority #1, Hummy Bnuy, H1: the "before")
His clip's "n" (0.05), "n" (0.30), "m" (0.52), "n" (0.73), each alone; then the baseline mouth (models/baseline_2026-12-02)
humming a held "mmm" (220 Hz, his "m"'s pitch) and "nnn" (259 Hz), about a second each, his own buzz, his breath in
and out, nothing done to the sound (one playback gain per piece). scripts/build/hum_test.py.
Measured (share of loudness as the ear hears it): his m 64 % hum (< 500 Hz), 1.0 % bright (> 4 kHz), centre 498 Hz;
model mmm 50 %, 7.8 %, 672 Hz. His n's 45-53 %, 1.9-3.4 %, 526-682 Hz; model nnn 34 %, 10.9 %, 825 Hz.
For Da Boss: is this the muffled L you hear? (the starting point for the hum work)
**Da Boss's verdict:** (pending)

## hum2_held.wav + hum2_phrase.wav (2026-12-02: Hummy Bnuy, H4 trial 1: his nose as a rabbit's + his soft palate on time)
Two changes, both in his mouth (nothing done to the sound):
1. **His nose as a rabbit's** (Xi et al. 2016, scaled to his nose): the breathing scrolls' lined surface
   (nose_loss 2.45), a lateral recess off each passage (0.85 cm3, slit opening 0.04 cm2) and the olfactory
   labyrinth (a dead end, 0.5 cm3: not measured, my choice). models/his_spaces_rabbitnose.json.
2. **His soft palate on time** (render_his VELUM_RULE): it is fully open by the time his mouth closes for a nasal
   and does not start closing before it opens again. Checkpoint 8's timing opened it 27 ms AFTER his lips shut
   for the "m", trapping his voice for ~40 ms (mouth and nose both shut).
Then the three sounds the old bright nose had shaped around were re-adapted, their own controls only, each under
the 50 % cap: the "ũ" (its mouth had been closed completely), the "ɐ˞", the "r". models/trial_rabbitnose_ruar_mouth.json.

hum2_held.wav: his "n" (0.05), "n" (0.30), "m" (0.52), "n" (0.73), each alone; then the trial humming a held "mmm"
(220 Hz) and "nnn" (259 Hz), his own buzz (as hum1_before.wav, which is the baseline doing the same).
| | his | baseline (hum1) | trial |
|---|---|---|---|
| "mmm" hum < 500 Hz / bright > 4 kHz / centre | 64 % / 1.0 % / 498 Hz | 50 % / 7.8 % / 672 Hz | 61 % / 0.0 % / 484 Hz |
| "nnn" | 45-53 % / 1.9-3.4 % / 526-682 Hz | 34 % / 10.9 % / 825 Hz | 40 % / 1.4 % / 591 Hz |
(the "nnn" still has too much at 0.5-1.5 kHz: 46 % vs his 28-36 %)

hum2_phrase.wav: per phrase, his clip | baseline | trial. Voiced sounds only, his own buzz (his p, tʰ, ɕ and the
unreleased t's are missing in both, as in every file since the engine switch: consonant work, Priority #2).
In the phrase his "m" now matches his clip frame by frame (hum 57-71 % vs his 58-67 %, bright 0.0-0.7 % vs his
0.8-1.0 %). Scores (hum2_phrase_scores_*.json): total 23.99 -> 22.87, loudness 15.38 -> 12.96, pronunciation 8.61 ->
9.91. The recogniser hears "m" 0.96 (baseline 0.87, from the trapped voice), "r" 0.70 (0.86), "n" 0.84-0.99.
Worse: "ɐ˞" 4.20 -> 5.71 (+36 %; its own sound, heard "a/n" instead of "n/ɑ"; within the cap, but it loses more than
half the m/n gain), "iː@2.09" +0.20 (the recogniser listening across the clip: its own sound is unchanged).
For Da Boss: does he hum? Do the "m" and "n"s sound like M and N, not a muffled L? Is the "ɐ˞" (the "ar" of
"nannar") worse to your ear?
**Da Boss's verdict:** "It sounds like a low, indistinct warbling to me. I can hear some vibrations, but they are very
consistent, homogenous, and basic. I can also sort of make out the consonants, but barely. It sounds indistinct, like
I'm hearing him through a window or some other surface. It doesn't sound bright, warm, and hummy. It doesn't sound like
a warm, bnuy hum. It is an improvement, but only just. But that's still progress. Don't move on yet, let's keep working"

## hum3_held.wav + hum3_phrase.wav (2026-12-02: after "through a window": what I found, two things to hear)
What I measured after Da Boss's verdict on hum2 (share of loudness as the ear hears it, all voiced sounds):
| | 1-2 kHz | 2-4 kHz | 4-8 kHz | 8-12 kHz |
|---|---|---|---|---|
| his | 15.4 % | 17.3 % | 8.4 % | 2.6 % |
| trial 1 (hum2) | 12.7 % | 13.5 % | 13.8 % | 0.8 % |
| trial 1 + checkpoint 8's vowel shapes | 15.6 % | 13.7 % | 10.2 % | 0.7 % |
His middle (where a voice is clear and "forward") is weak and a thin sheen at 4-8 kHz takes its place: a voice
through glass. Cause found: the vowel searches moved the vowels away from his resonances (his "ee" keeps its 2nd and
3rd resonances together at 3.2-4.0 kHz; the searched "ee" puts its 3rd at 4.5-4.8 kHz; the "ã"'s 1st fell from his
1100 Hz to 770). With checkpoint 8's own vowel shapes the engine had them nearly right (ee 3rd at 3.7-3.9 kHz; ã's
loudness score 0.60 vs 1.14 now). The recogniser prefers the searched vowels, so our test refuses putting them back
(total 22.87 -> 27.78, all of it pronunciation; loudness better). Open in every version (checkpoint 8 too): 2-4 kHz
still short (13-14 % vs his 17 %).
hum3_held.wav: his n, n, m, n alone; then trial 1's held "mmm" and "nnn" moving with his own pitch from phrase 1
(hum2's held hum sat on one pitch: "consistent, homogenous, basic"; his pitch moves -31..+90 cents inside his m alone).
mmm 63 % hum / 0.0 % bright / 434 Hz; nnn 45 % / 0.8 % / 585 Hz (his m 64 / 1.0 / 498; his n's 45-53 / 1.9-3.4).
hum3_phrase.wav: per phrase, his clip | trial 1 (as hum2) | trial 1 with checkpoint 8's vowel shapes (ã, ee, i only;
m, n, r, ɐ˞, ũ as trial 1). Voiced sounds only.
For Da Boss: is the third piece clearer, brighter, less "through a window"? Does the held hum sound less basic?
**Da Boss's verdict:** "Okay, it is slightly better. But it still just sounds... indistinct. Like, it overwhelmingly still
just sounds like a slightly m-colored, very nasally yet also very dark and deep sound. ... In the clip, you're there with
the little guy. He sounds present. His hum is warm and rich and very bnuy, it isn't too wet or deep sounding, his
consonants are there, the little sibilants are very bun, and the little peet teet tee part; you can imagine the little
guy saying it, especially with the qualities, brightness, and distinct idiolect he says them in. For this one, the bones
are there, but it still sounds like you're hearing him through a wall, or underwater, or something. It sounds almost
deeper? Darker? It isn't so much about computeriness or tinniness than it is about that. It just doesn't sound as rich
and bnuy."

## hum4_phrase.wav + hum4_held_A.wav + hum4_held_B.wav (2026-12-03: after "through a wall": his top octave)
What I found after Da Boss's verdict on hum3 ("dark, deep, through a wall, underwater"): the engine takes away his
top octave, which his clip has and checkpoint 8's mouth (the one his buzz was recovered through) kept.
(1) The piriform fossae, counted twice: his buzz already carries them; the engine's took 13-16 dB more off 8-12 kHz
of every voiced sound. (2) The engine's 12 kHz output cut (VocalTractLab's, for a human): his voice reaches 16 kHz.
(3) For his "m"/"n": the rabbit sinuses of trial 1 (sizes my choice) took 10-25 dB off 3-7 kHz.
Share of loudness as the ear hears it, all voiced sounds:
| | 0-500 Hz | 0.5-1 kHz | 1-2 kHz | 2-4 kHz | 4-8 kHz | 8-12 kHz |
|---|---|---|---|---|---|---|
| his | 34.1 % | 22.1 % | 15.4 % | 17.3 % | 8.4 % | 2.6 % |
| hum3's third piece | 37.0 % | 23.0 % | 15.6 % | 13.7 % | 10.2 % | 0.7 % |
| + (1)(2) | 36.0 % | 21.8 % | 16.8 % | 13.8 % | 9.3 % | 2.2 % |
| + (1)(2)(3) | 34.1 % | 21.7 % | 18.2 % | 14.0 % | 10.2 % | 1.8 % |
hum4_phrase.wav: per phrase, his clip | hum3's third piece | + (1)(2) | + (1)(2)(3). Voiced sounds only. Totals
27.78 / 28.74 / 25.83 (pronunciation differences up to ~0.8 per sound are not real: content only above 12 kHz,
which the recogniser cannot hear, moved it that much).
hum4_held_A.wav: his n, n, m, n; then held "mmm", "nnn" with (1)(2): 63 % hum / 0.2 % above 4 kHz / 441 Hz; 46 % /
0.2 % / 574 Hz (his m 64 / 1.0 / 498; his n's 45-53 / 1.9-3.4 / 526-682). hum4_held_B.wav: the same with (1)(2)(3):
57 % / 3.2 % / 516 Hz; 42 % / 3.6 % / 684 Hz.
For Da Boss: is piece 3 or 4 less "through a wall", more present? Held hum A or B: which is more his warm bnuy hum?
**Da Boss's verdict:** "it sounds better, it's definitely in the right direction, but we're still missing something ...
'Richer' and 'More Bnuy' ... It sounds way less like the little guy is actually there in the room ... it isn't even
muffled, it's clear, it's just not as tonally rich or bright." (Asked: do rabbits have fossae; were they in the buzz?)

## hum5_phrase.wav + hum5_held.wav (2026-12-04: "clear, but not as tonally rich or bright")
Measured (scripts/build/tone_clarity.py): how far his tones stand above the breath between them, per region. His
upper tones ring clean (2-4 kHz 24.8 dB, 4-6 kHz 21.6) and his very top is mostly breath (9-13 kHz 6.4). The model's
breath noise (added because averaging his recovered cycles took his own breath out) had a human-sized spectrum
(falling above ~400 Hz): it filled the gaps between his 2-6 kHz tones (19.1 / 19.0 dB) and left his top too clean
(9.4). Changed for this trial: his breath as a hiss rising to 11 kHz (a tiny glottis's turbulence; BREATH_HP=11000,
BREATH=0.002), set once against his clip: 25.0 / 22.9 / 10.6 / 6.4 dB (his 24.8 / 21.6 / 12.6 / 6.4). The engine's own
turbulence noise plays no part (identical with it off).
hum5_phrase.wav: per phrase, his clip | hum4's fourth piece | + his breath as a rising hiss. Loudness score 12.92 ->
12.87; recogniser m 0.89, r 0.83 (its other moves are within its own arbitrariness).
hum5_held.wav: his n, n, m, n; then held "mmm", "nnn" (hum4's B + the same breath; the held test now carries the
breath the phrase has; hum2-4's held hums had none): 57 % / 3.8 % above 4 kHz / 524 Hz; 42 % / 3.9 % / 689 Hz.
Settings: VELUM_RULE=1 OUT_BW=20000 BREATH_HP=11000 BREATH=0.002 SPACES_FILE=models/his_spaces_rabbitnose_nofossa_sin25
.json START_FROM=models/trial_V1_ck8vowels_mouth.json (held: trial_rabbitnose_ruar_mouth.json).
Still different from his (1/3 octaves, all voiced sounds): 2.2-2.9 kHz 6-7 dB short, 0.56-1.1 kHz 3-4 dB short,
1.8 kHz 5 dB over; his 1-2 kHz tones carry more breath/irregularity than the model's (27.9 vs 34.8 dB).
**Da Boss's verdict:** "It's not perfect, but it's a little better." (Asked whether the rest should come from the
algorithmic search when it starts again.)
**Da Boss on H5 (do the m and n now sound like M and N?):** "Almost I do." Then his proposal: a "Consonant Hardness
Scale" that measures how distinct his consonants are, not only which sound he technically made ("Nannarmunis" still
not distinct; no more "La La Lillies" or "a generic garbled tongue-up consonant"); still part of Hummy Bnuy, before
any new phrase or "peet teet tee". -> docs/ROADMAP.md H5b.

## hum6_phrase.wav (2026-12-04: Hummy Bnuy H5b, the first hardness fixes; the scale's predictions sealed below)
Per phrase: his clip | piece 2: baseline 2026-12-04 (as hum5's third piece) | piece 3: + fix (a), his hummy u
ringing near his resonances (only the u's own mouth changed; models/trial_fixA_mouth.json) | piece 4: + fix (a) +
fix (b), each m and n taking its tongue body from the vowels beside it (COART=1). Voiced sounds only, as hum5.
Piece 4 is refused by the rules (the recogniser hears the first n and the "a" of "Nanna" worse than allowed); it is
here only to test the scale against Da Boss's ear. Fix (c) (his nose) changed nothing that passed: no piece for it.
Numbers: hum6_phrase_scores.json. Scorecard 2: 45.47 / 42.68 / 45.32.
**The scale's predictions, written before Da Boss listens** (contrast / snap, % of his; 100 = as hard as his):
| | Nanna 1st n | Nanna 2nd n | r | m ("-mu-") | n before "ee" |
|---|---|---|---|---|---|
| piece 2 | 86 / 117 | 150 / 135 | 47 / 91 | 8 / 26 | -9 / 52 |
| piece 3 | 86 / 117 | 150 / 135 | 47 / 91 | 22 / 29 | 4 / 73 |
| piece 4 | 52 / 76 | 86 / 93 | 48 / 91 | 35 / 53 | -21 / 16 |
In words: (1) Piece 3 vs 2: "Nanna" and the r the same; the m of "-munis" and the n before "ee" a little more
distinct, but both still far softer than his: "-munis" a little less mushy, not yet hard. (2) Piece 4 vs 3: the m
clearer still; Nanna's 2nd n closer to his (less bright and over-hard, more like his n); Nanna's 1st n softer; the n
before "ee" the mushiest of all four pieces. (3) Closest to his overall: Nanna -> piece 2 or 3 for the 1st n, piece 4
for the 2nd; "-munis" -> piece 3 (piece 4's m is better, its last n worse).
A disagreement: Da Boss hears the opposite of one of (1)-(3). Two disagreements: the scale is fixed before it goes
into scorecard 2.
**Da Boss's verdict:** "It sounds more like la la lillies than before. Can I be blunt? If my ear keeps hearing it as
worse, but the scale says it is better, then the scale is wrong, and you need to fix it such that it matches what my
ear is hearing." Read as: pieces 3 and 4 both more "L" than piece 2. The scale disagreed (prediction (1) said piece 3
a little less mushy). Fix (a) is not adopted (the trial file stays as a record).
What the scale got wrong: in piece 3 the u's new ring runs into the last n as a short open, bright onset (0.5-0.9 kHz
louder than the u itself for ~20 ms, where his n drops 20 dB): an "l". Version 1 looked only at the middle of each
sound and scored the fall after that burst as a hard "snap"; the fix search, steered by it, found exactly that burst.
Version 1 disagreed with 4 of the 5 verdicts of his on these consonants on record.
**Scale version 2** (scripts/listen/hardness.py): per consonant, how differently from his clip the recogniser hears
it + how much brighter than his it is in the band an "l" carries (0.5-2.5 kHz re its own hum) over its whole stretch
and 10 ms into the vowels beside it. His verdicts are now a ledger the scale must agree with
(reference/archive/ear_verdicts.json; scripts/listen/hardness_ear_check.py): it agrees with all 5, over a x8 range of
the weight between its two parts. Leaving each verdict out in turn, the other four predict it, except hum6 piece 3:
that verdict alone sets how much the brightness counts.

## hum7_phrase.wav + hum7_held.wav (2026-12-04: the hummy consonants fixed under scale version 2)
Da Boss's OK (2026-12-04): the recogniser becomes half of the scale for n, m, r; every fix may make no n, m or r more
"L" (brighter than the baseline in the band an "l" carries by more than 0.3 dB, its wobble under inaudible changes).
Each fix searched one sound's own mouth shape in the engine (scripts/build/hum_fix.py), under his rules:
- + n: the n's own shape (one shape for all three n's): jaw lower, tongue root forward, larynx higher. Scorecard 2
  (+ the scale) 50.41 -> 46.51; the first n and the n before "ee" +2.16 each, Nanna's 2nd n -0.71 (inside the
  per-change rule). models/trial_fixN_mouth.json
- + m: the m's own shape. 46.51 -> 44.41 (m +2.07). models/trial_fixNM_mouth.json
- + u: the u's own shape (from the hummy-u fit). 44.41 -> 42.20 (u +2.17; no consonant more L).
  models/trial_fixNMU_mouth.json
hum7_phrase.wav: per phrase, his clip | piece 2: baseline | piece 3: + n | piece 4: + n + m | piece 5: + n + m + u.
Voiced sounds only, as hum5/hum6. Numbers: hum7_phrase_scores.json.
hum7_held.wav: his n, n, m, n; then held "mmm", "nnn" with piece 5's shapes (the baseline's: hum5_held.wav, the same
numbers re-measured today). Held mmm 71 % hum / 0.6 % above 4 kHz / centre 386 Hz (baseline 57 / 3.8 / 524; his m
64 / 1.0 / 498): darker and deeper than his. Held nnn 43 % / 5.3 % / 697 Hz (baseline 42 / 3.9 / 689): about the same.
**The scale's predictions (version 2), written before Da Boss listens** (per consonant, lower = more like his;
checkpoint 8 around 0.12 each; hum6 piece 3, which he heard as more L, was +0.02 in total over the baseline):
| | Nanna 1st n | Nanna 2nd n | r | m ("-mu-") | n before "ee" | total |
|---|---|---|---|---|---|---|
| piece 2 | 0.105 | 0.111 | 0.097 | 0.068 | 0.211 | 0.592 |
| piece 3 | 0.098 | 0.039 | 0.093 | 0.047 | 0.190 | 0.468 |
| piece 4 | 0.098 | 0.039 | 0.095 | 0.018 | 0.186 | 0.435 |
| piece 5 | 0.098 | 0.039 | 0.094 | 0.014 | 0.192 | 0.437 |
In words: (1) piece 3 less L than piece 2: Nanna's 2nd n clearly more N (the biggest step), the m and the n before
"ee" a little; the 1st n about the same. (2) Piece 4 less L than piece 3: the m clearly more M. (3) Piece 5 the same
as piece 4 in its consonants (only the u changes). (4) Still not his: the n before "ee" stays the most L (9 dB too
bright), then Nanna's 1st n (5 dB): "-nis" will still have something of an L.
Caveat the scale does not see: scorecard 2 (loudness pattern, tone clarity) has Nanna's 2nd n 1.27 worse in pieces
3-5 than in piece 2. If Da Boss hears that n worse, the scale disagrees with him on it.
A disagreement: he hears the opposite of (1), (2) or (3).

**Da Boss on hum7 (2026-12-07):** "Hmm, it still sounds a bit... muffled? guttural? But it does sound a lot better,
especially in the third one. The consonants still just aren't distinct enough. He really annunciates those things."
Pieces 3-5 better than piece 2: the scale's prediction (1) held; ledger +3 verdicts, the scale agrees with all 8
(scripts/listen/hardness_ear_check.py; weight range 0.0064-0.054). "The third one" (piece 3 or the third model
piece): asked. "Muffled / guttural": the scale has no term for it yet (a two-sided "too dark" term broke the
ledger); it waits for a verdict that shows it.

## nan1.wav (2026-12-07: the "nan" loop, round 1)
Da Boss: "Can we try comparing just "nan" between the two? just the "nan", until he can finally make a convincing
hummy N sound? once we get that, M will be easy." His clip | the model | his clip | the model. Each piece is the
same stretch of phrase 1 (0.035-0.385 s: "n-a-n", ending just before the "-ar"), at equal loudness, with the same
10 ms fade at both cut edges; nothing else done to either. The model is trial_fixN (hum7 piece 3; pieces 4 and 5
have the same "nan"), rendered from his mouth through the engine as every phrase.
Scale v2 for the model's two n's: 0.098 (1st) and 0.039 (2nd), lower = more like his (checkpoint 8 about 0.12).
What the numbers say is different, held n (dB re its own 0.2-0.5 kHz hum):
| | 0.75k | 1k | 1.25k | 1.5k | 1.75k | 2k | 2.25k | 2.5k |
|---|---|---|---|---|---|---|---|---|
| his 1st n | -47 | -59 | -64 | -63 | -59 | -44 | -41 | -41 |
| the model's n | -35 | -48 | -40 | -50 | -56 | -52 | -48 | -43 |
His n has a deep hole where the model's has a hump (1.25 kHz) and a ring the model's lacks (2-2.5 kHz). The hump is
not moved by the n's own controls, the tip's tiny leak, where the tongue seals, his windpipe, his nose walls,
lining, length or port, the mouth walls or the tube losses (it leaves by the nostrils and the mouth alike). His nose
recesses (my sizes) take the ring away; smaller ones bring it back but are refused by his rules (vowels).

**Da Boss on nan1 (2026-12-07):** "It just sounds.... lower fidelity? less clear, less natural, I really don't know
what adjective to use since it doesn't really fall into a defined category. It's just uncanny valley. If you could
find out why, I would really appreciate it."

## why1.wav (2026-12-07: where in "nan" the uncanny lives; a TEST, not his voice)
What the measurements show (his "nan" vs the model's, trial_fixN; scratch analysis, spectrograms):
- **The n's.** His first n is nearly a pure hum: his fundamental and its octave, one soft ring at about 2.4 kHz,
  almost nothing else. The model's has a full ladder of harmonics up to about 5 kHz, 12-24 dB stronger than his at
  0.75-1.75 kHz: a buzz ("nnn" through a kazoo) instead of a hum. His second n is full and clear up to 4 kHz (his
  ring); the model's is hollow there.
- **Timing.** The model's second n closes 15-20 ms late (the tongue reaches the ridge at 0.32 s; his n starts at
  0.30 s): his "a" is 150 ms, the model's 165 ms; his second n 75 ms, the model's 55-60 ms.
- **The vowel.** 6 dB more hiss at 6-16 kHz than his (it is the breath noise: without it -37.9 dB, his -36.7), in
  bands at the mouth's high resonances, switching on and off with the n's. Its resonances are sharper than his
  (F2 bandwidth 89 vs 167 Hz, F3 157 vs 619 Hz, Praat).
- **Not different:** pitch (follows his within a few Hz), loudness of each part, how sharp each change is,
  how the high band pulses with each vocal-fold closure.
The test: his | the model | his n's around the model's "a" | the model's n's around his "a". Each part is cut at its
own boundaries (his release 0.153 s / closure 0.302 s; the model's 0.151 / 0.319), joined with a 4 ms cross-fade
(about one cycle), each borrowed part at the loudness of the part it replaces; each piece at equal loudness.
Spliced only to find which part his ear objects to; never in the voice (his voice comes from his mouth).
If piece 4 sounds like piece 2 and piece 3 like piece 1, the uncanny is in the n's; the other way, in the "a".

**Da Boss on why1 (2026-12-08):** "Okay, the fourth one actually sounds almost normal. His N is definitely the
problem, although I must say there is some weird throaty popping sound, even with just his A, at the very end, that
is a bit weird. But it is really mostly the N."
Open (asked): piece 4 is the model's n's around his real "a"; if it sounds almost normal, the model's n's are mostly
fine and the model's "a" carries most of the uncanny, which is the opposite of "mostly the N". How piece 3 (his real
n's around the model's "a") sounds settles it.
**The pop at the very end** (the model's second n letting go into "-ar", 0.374 s): the hum hiccups, one cycle 0.3 ms
short and the next 2 dB weaker; his release is smooth. Found by elimination (scratch renders, phrase 1, trial_fixN):
- the mouth held in the n through 0.40 s: the hiccup is gone. It is the release.
- NOT his buzz: the pitch track is smooth there (214-215 Hz); his breath held steady instead of copying his loudness:
  still there; his buzz pool from one stretch of his clip only (no stitches): still there.
- NOT how fast the tongue tip moves: tip and lips opening over 30 ms instead of 15: still there (the seal opens in
  the first few ms of the movement either way: from 0.0004 cm2 to 0.26 cm2 within about 6 ms).
- At the same moment the back of his tongue rises for the "-ar" (narrowest 0.26 cm2 at the back of the mouth):
  the "throaty" part.
(Side finding: the 215 Hz buzz pool is stitched from three stretches of his clip, with seams every ~130 ms where the
cycle shape jumps a little (match 0.94-0.96, peak 0.2 ms); smoothing them is allowed by his rules (46.51 -> 46.05) but
it is not the pop.)
**Correction (2026-12-08):** Da Boss: "I think you got the numbering mixed up. the fourth one, to my ear, is clearly
his N with the model's A. Either way, the N needs very serious work." Checked sample by sample: piece 3 is his real
n's around the model's "a", piece 4 the model's n's around his real "a" (each borrowed part matches its source at
correlation 1.000). So the piece his ear took for "his N" carried the model's n's, and the one with his real n's
sounded like the model's N: what his ear hears as the N lives largely in the vowel's movement into and out of it.

## nan2.wav (2026-12-08: the "nan" loop, round 2; a TEST of the scale: the candidate is refused by his rules)
Why the model's movement into and out of the n is wrong: in his mouth model the tongue tip reaches the ridge only
when the whole tongue body is lifted (tip reach 6 mm on the reference rabbit; body 0.84 for the n, -0.98 for the
"a"). So every n hauls the whole tongue up and back down: 10 ms after the first n the model's F2 is 3180 Hz and
falls to 1970 in 35 ms; his is 2310 and falls to 2170. The second n also closes 15-20 ms late.
Tried (scratch renders, each judged under his rules against the baseline 2026-12-04):
| the n's tongue body | F2 10 ms after n1 | 2nd n closes | rules |
|---|---|---|---|
| its own (now, trial_fixN) | 3180 | 0.320 s | allowed (46.51) |
| from its neighbours (COART=1, fix (b)) | 1990 | 0.294 s | refused: the tip no longer reaches the ridge (gap 0.016-0.04 cm2): 17 dB more L |
| from its neighbours + its own jaw 0.38 -> 0.20, tip 1.0 (seals) | 2010 | 0.318 s | refused (57.47): 4 dB more L, the recogniser hears n1 differently |
| half way (+ jaw 0.30, tip 1.0) | 2965 | 0.320 s | refused (49.34): vowels elsewhere heard worse |
| 0.3 of the way (+ jaw 0.35, tip 1.0) | 3190 | 0.318 s | refused (48.11): same |
(his: 2310 Hz, 0.302 s.) In his model, a smooth vowel and a dark n exclude each other; his real n has both.
nan2.wav: his | now (trial_fixN, as nan1) | his | the sealed n from its neighbours (models/trial_nan2_coart_mouth.json,
COART=1; full renders: nan2_render_now.wav, nan2_render_coart.wav). Cut, loudness and edges as nan1.
**The scale's predictions (version 2), sealed before Da Boss listens** (lower = more like his):
| | 1st n | 2nd n |
|---|---|---|
| now | 0.098 (heard 0.002, 5.1 dB brighter) | 0.039 (heard 0.021, 0.9 dB) |
| candidate | 0.543 (heard 0.364, 9.5 dB brighter) | 0.171 (heard 0.120, 2.7 dB) |
The scale says the candidate's n's are clearly less like his (more L). If Da Boss hears the candidate's N as more
like his, the scale disagrees with him: it does not hear the vowel's movement around the n, and it is fixed first.

**Da Boss on nan2 (2026-12-08):** "The fourth one is better but it still just sounds uncanny valley. A little L-like,
but also more distinct and hummy." The candidate's n's (piece 4) beat now's (piece 2): the opposite of the scale's
sealed prediction. Ledger +1 verdict (only the two n's of "nan", and only what the cut let him hear: span
0.045-0.375 s inside its 10 ms fades). Under his rule the scale is fixed before it judges anything again.

## ab_ck8.wav (2026-12-08: a side-by-side to settle the one verdict the fixed scale cannot agree with)
**Why the scale disagreed** (scratch analysis; numbers from scripts/listen/hardness_ear_check.py --grid):
- The recogniser is not his ear on the first n. It hears the candidate's first n as "l" (65 %, n 25 %) where he
  heard "a little L-like", and checkpoint 8's first n as "n" (98 %) where he heard "La" ("Lannlillies"). It gives
  the candidate's first n +0.36, which alone outweighs everything else in "nan".
- What changed for the better: how the vowel moves right after the n lets go. In the first 30 ms of the "a" after
  the first n (0.155-0.185 s), the second resonance (F2) of now's vowel falls 3360 -> 2080 Hz; his barely moves
  (2240 -> 2250); the candidate's holds (1910 -> 2090). This is why1's finding (his ear hears the N in the vowel's
  movement).
- The candidate's n's are also brighter than his in the "l" band (its murmur's 0.5-3 kHz sits 4.5 dB below its
  vowel; his 10.6 dB; now's 11.5): his "a little L-like".
**Version 3 candidate** (in the code, weight 0, not in use): per consonant, the vowel's F2 movement in its first 20 ms
after the release, relative to the same vowel's steady middle, the model's minus his (semitones; Praat Burg, ceiling
9 kHz, 20 ms window; the hummy u is not tracked, so the m counts 0). ear = JS + W_EAR x bright + V_MOVE x move.
- Agrees with all 9 verdicts only at W_EAR 0.009-0.018 with V_MOVE 0.099-0.120 (27 of 9,680 grid points), and with
  none if the stretch is 25 ms instead of 20, or the tracker's ceiling 9.5 kHz: a knife-edge, not adopted.
- Without one verdict, it agrees over a wide range (at W_EAR 0.0188: V_MOVE 0.106-0.56; also with a 15-30 ms
  stretch, a 25 ms window, an 8.5 kHz ceiling; not with an 8, 9.5 or 10 kHz ceiling or a 15 ms window: the F2
  tracker itself has to suit his small mouth). That verdict is **checkpoint 8 worse than the hum5 baseline**
  (2026-12-04), which I put in the ledger from two answers two weeks apart ("Lannlillies" on 2026-11-20 for
  checkpoint 8, "Almost I do" on 2026-12-04 for hum5): he never heard them side by side.
- Also tried, none agrees with all 9 at any recogniser weight (full, half, a quarter, a tenth): F2 movement on both
  sides of each n (into and out of it) or over 40 ms (these agree with the same 8); only too-high or only too-low
  F2, the shape of the spectrum 0.8-4 kHz in place of F2, the sharpness of each edge (these disagree with nan2
  whatever else is left out).
**The test.** ab_ck8.wav: his clip | piece 2 | his clip | piece 4, the whole of phrase 1 ("Nannarmunis"), each piece
cut from its archived listening file (morning_compare.wav piece 3; hum5_phrase.wav piece 3), each at his loudness
over the phrase (one gain per piece), 0.6 s apart; nothing else done. Asked blind: which of 2 and 4 has m and n's
more like his.
**Sealed predictions** (whole phrase, lower = more like his):
| | checkpoint 8 | hum5 baseline |
|---|---|---|
| version 2 (in use) | 1.089 | 0.538: the baseline clearly better |
| version 3 candidate, V_MOVE 0.24 (the middle without that verdict) | 3.32 | 3.98: checkpoint 8 better |
(the candidate flips at V_MOVE 0.11.) In the candidate, checkpoint 8 wins on its vowels' movement after its n's
(1.5 / 2.9 / 5.0 semitones from his, against the baseline's 5.6 / 1.9 / 6.9) and loses on its "-munis" (the
recogniser: m 0.27, last n 0.48 against 0.05 / 0.04).
- He hears checkpoint 8 as more like his: the old verdict is replaced by this one; version 3 goes in with V_MOVE the
  middle of what agrees with all, and the scale judges again.
- He hears the baseline as more like his: the old verdict stands, and the candidate is wrong as it is: something in
  checkpoint 8 that his ear hears as L (its "La") is seen neither by the recogniser nor by brightness; that is
  looked for next, before anything is judged.
Answer key (blind for him; written down here before he listens): piece 2 = checkpoint 8, piece 4 = hum5 baseline.
**Da Boss on ab_ck8 (2026-12-08):** "They both just sound like La La Lillies. I can't decide which is worse, with them
both in front of me. They're both just bad. I think we need to stop for a bit, since we keep applying band aids
instead of actually addressing potential structural problems."
Side by side, neither prediction held: he hears no difference, and both as L. Recorded in the ledger as a tie (the
old checkpoint 8 verdict carries a note; it stays until he decides). Work paused (docs/ROADMAP.md, H5c).

## footing1.wav (2026-12-08: rules suspended by Da Boss; where does the N break?)
Da Boss: "forget all rules. There is as of now a total rule suspension. Just figure out what WOULD make it sound
normal." So we start from something that makes N's (VocalTractLab's own human synthesizer) and move it toward him one
step at a time. Phrase 1 ("Nannarmunis") up to the end of the "ee", each piece at his loudness, nothing else done:
1. his clip
2. VocalTractLab's own full human synthesizer (its own 3D tongue and lips, its own nose, its own vocal folds), adult pitch
3. the same at his pitch
4. VocalTractLab's human tongue/lip/jaw movements shrunk to his size (x0.6), played through HIS engine: his buzz,
   his bun nose, his head (none of our fitted bun shapes)
5. our current mouth (nan2's "now")
Measured (scripts/footing/measure.py; first n's murmur at 0.7-1.7 kHz over his): 3: +17.8 dB, 4: +12.2, 5: +13.3.
The human synthesizer's n is BRIGHTER than ours. The vowel of 4 has his resonance widths roughly (F3 width 565 Hz;
his 824, ours 157); its m, made with the lips, is +1.2 dB (ours +7.8).
**My predictions, sealed before Da Boss listens:** 2 and 3: N. 4: N (thinner, less bun). 5: L, as always.
What each answer means:
- 4 N, 5 L: the L is in our mouth's shapes and movements. A real tongue tip on top of the vowel and real lips,
  shrunk to his size, make his N in his own engine with his own buzz: that is the footing to build from.
- 3 N, 4 L: the N is lost in what his engine adds when shrunk (size, his buzz, his nose, his head); those get swapped
  one at a time next.
- 2 N, 3 L: his high pitch alone breaks the N.
- 2 L: even the human synthesizer makes no N here; then the timing or the phoneme sequence is at fault.
Also tried (not in the file): VocalTractLab's self-oscillating bun folds driven by lung pressure instead of his buzz
(scripts/footing/render_folds.py). With our shapes the folds stop in the "a"; with the human shapes the first n gets
brighter (+24 dB), not darker. The fixed-airflow buzz is not why the murmur is bright.

## splice1.wav (2026-12-08, night: is it the murmur or the vowel's edges? Diagnostic only, BUILD_RULES §0 rules 3 and 5)
Only the nasal murmurs are swapped between his clip and our current mouth (nan2's "now"): his labels n .05-.155,
n .30-.375, m .52-.61, n .73-.79. Both clips are first set to his loudness, and every segment keeps its own level.
Crossfades are 6 ms. Phrase 1 up to the end of the "ee" (scripts/footing/splice.py). None of these is his voice;
they only ask where the L lives.
1. his clip
2. his clip with OUR murmurs
3. ours with HIS murmurs
4. ours with his murmurs plus his first 40 ms of the vowel after each release
5. his clip with our murmurs plus our first 40 ms after each release
**My predictions, sealed before Da Boss listens:** 2: L. 3: N. 4: N. 5: L. Low confidence (about 55 %): the measures say
our murmur is 11-21 dB too bright, but VocalTractLab's human n is brighter still.
What each answer means:
- 2 L and 3 N: the murmur is the L. Work goes on the murmur (the closed mouth behind the tongue, the nose, the lips).
- 2 N and 3 L: the murmur is fine; the L is in the vowel around it. Then 4 and 5 say whether it is the first 40 ms
  (the release) or the vowel itself.
- 2 and 3 both L: the L needs both, or the cut is too crude. Then 4/5 decide.
- 4 N but 3 L: the release (the first 40 ms of the vowel) carries the N.

## splice2.wav (2026-12-08 morning: splice1 again, with VTL Prince v12 in place of the current mouth; diagnostic only)
The same five pieces as splice1, with v12 (morning9 piece 4, out/footing/p12.npy) as "ours":
`OUTWAV=reference/archive/splice2.wav python scripts/footing/splice.py out/footing/p12.npy`.
1. his clip | 2. his clip with v12's murmurs | 3. v12 with his murmurs | 4. v12 with his murmurs + his 40 ms after
each release | 5. his clip with v12's murmurs + v12's 40 ms after each release.
Why: if v12 still sounds like "La La Lillies", this says whether the L is still in the murmurs (2 L) or now lives
in the vowels around them (2 N, 3 L). If you heard splice1, compare its piece 2 with this piece 2.
**Sealed predictions (~50 %):** 2: N, a slightly muffled first n. 3: N. 4: N. 5: N. If 2 is still L, the murmurs
are still the L, and the measures that call v12's murmurs close (+0..+7 dB vs his, current +13) are not hearing
what you hear.

## morning1.wav (2026-12-08 morning, after the night's work; candidates, none adopted)
Phrase 1 up to the end of the "ee", each piece at his loudness, nothing else done (scripts/footing/morning.py):
1. his clip
2. our current mouth (nan2's "now": the hum5 baseline + the n's own shape)
3. **VTL Prince v3**: VocalTractLab's human tongue, jaw and lips, shrunk to his size (x0.6). Its vowels are refitted to
   his inside VocalTractLab's own ranges (no free bends). Its tongue tip moves later and faster, with closures on his
   timing. It runs in his engine, with his buzz as airflow, his nose and his head. RULE ZERO: this is not a bun mouth,
   it's a shrunk human 3D mouth. It's a ladder rung (BUILD_RULES §0 rule 3), and it only becomes his voice if you
   say so.
4. **VTL Prince v4**: 3 with a rabbit nose and a long soft palate (one setting each, shared by every sound, fitted
   to his four nasal murmurs):
   - the nasal passage 7.1 cm (was 6.0), narrow in the middle (x0.56) and wider at the nostrils (x2);
   - the two side recesses 0.75 cm³ each (was 0.21) behind narrower openings (x0.57), the olfactory space 0.5 cm³;
   - the lining x0.62 and the nostrils x1.07 (inside the rule-2 limits);
   - the soft palate narrowing the way into the mouth behind it to x0.35 as the velum opens.
   The nose shape and the recesses go beyond ±15 %, which is your call (BUILD_RULES §5).
5. our current mouth (2) with only that nose (4's nose; the soft palate isn't applied to the bun mouth). This
   isolates the nose.

What the numbers say (scripts/footing/edges.py, vowels.py): each murmur's 4-8 kHz over his goes from +23-27 dB
(3) to +2-5 (4). The 2-8 kHz jump at each release (his: first n -16, second -7, m -21, last n -28) goes from
-13/-16/+6/+2 (3) to -29/-35/-10/-18 (4). The vowels in context miss his by 2.08 semitones in 4 (2: 2.19). In 5, the
nose makes our "ar" worse (3.14).
**My predictions, sealed before Da Boss listens** (rule 6; confidence low, about 40 %):
- 2: L, as always.
- 3: the first two n's are less L than 2. The "-munis" stays "-lis" (its m and last n keep their highs on into the
  vowel).
- 4: N for all three n's and the m: the most N of the file, the last "nis" most of all.
- 5: still L in the first two n's (their 1-2 kHz is still 16 dB over his); the last n a little less L than 2.
What each answer means:
- 4 N, 3 L: the nasal murmur's highs (the nose and the soft palate) are what made the L. They go into his own mouth
  next (BUILD_RULES §0 rules 3 and 9).
- 4 N, 5 L: the nose alone isn't enough; the mouth's shape matters too. With 3 N as well, VocalTractLab's shapes
  carry the N.
- 4 L: neither the murmur's highs nor the mouth's shape is the L. Back to splice1.wav, which asks where the L lives.
History check (rule 7), written after sealing and changing no prediction: 4's side recesses (0.75 cm³ each) and
olfactory space (0.5 cm³) are close to hum2's "trial 1" sizes (0.85 and 0.5 cm³). Those were cut to a quarter in
hum4 because they took 10-25 dB off his m and n at 3-7 kHz. hum2/hum3 were heard as "through a window" / "through a
wall" (mostly from the vowel shapes then, but the recesses were part of it). The fit now asks for them back,
together with a less lossy lining. So if 4's nasals sound darker or "behind a wall", that's where it comes from.

## morning1_held.wav (2026-12-08 morning: Hummy Bnuy H1 test for VTL Prince v4)
His clip's "n" (0.05), "n" (0.30), "m" (0.52), "n" (0.73), each alone; then VTL Prince v4 (morning1's piece 4: rabbit
nose + soft palate) humming a held "mmm" and "nnn", about a second each. It uses his own buzz, moving with his
phrase-1 pitch, with his breath in and out (hum_test.py's held()), and the mouth held in its m / first-n shape.
scripts/footing/hum_vtl.py. Share of loudness as the ear hears it:
| | hum < 500 Hz | 0.5-1.5 kHz | 1.5-4 kHz | bright > 4 kHz | centre |
|---|---|---|---|---|---|
| his m | 64 % | 27 % | 8 % | 1.0 % | 498 Hz |
| his n's | 45-53 % | 28-36 % | 9-23 % | 1.9-3.4 % | 526-682 Hz |
| VTL Prince v3 mmm / nnn (no new nose) | 52 / 44 % | 19 / 30 % | 15 / 10 % | 13.1 / 15.7 % | 679 / 748 Hz |
| **VTL Prince v4 mmm / nnn** | **60 / 49 %** | **29 / 37 %** | **7 / 9 %** | **3.7 / 5.4 %** | **511 / 597 Hz** |
| hum5_held (the baseline's own held hum, 12-04) | 57 / 42 % | | | 3.8 / 3.9 % | 524 / 689 Hz |
**My prediction, sealed:** v4's held hum sounds like a hum, closer to his "m" than hum5's. The nnn is a little
too bright.

## morning2.wav (2026-12-08 morning: the bun mouth widened, a bun-based candidate; none adopted)
Pieces (each RMS-matched, 0.6 s gaps): 1. his clip | 2. **the bun mouth widened x3, no bends, rabbit nose + soft
palate** (bun_w3) | 3. VTL Prince v4 (morning1's piece 4, again for comparison).

How piece 2 was made: the bun anatomy (BV.frame from M.area_of) with every free bend removed, every cross-section x3
(open problem 26: the bun tube is ~3x narrower than a mouth his size needs), morning1's rabbit nose (night_nose_fit3)
and soft-palate narrowing (x0.35), each sound's 9 controls fitted in the engine to his held tones and bands
(scripts/footing/engine_bun.py; fit errors ã 5.5, ɐ˞ 5.4, ɹ 6.2, ũ 9.4, i 11.0, n 11.6, m 3.7 dB). Mouth:
models/candidates/night_bun_w3_mouth.json.

Anatomy audit (rule 2; §5 grey zone):

| change | vs checkpoint 8 / anatomy | within caps? |
|---|---|---|
| free bends | removed (x0 of the fitted ones) | yes: no bends at all |
| every cross-section | x3 | **no: beyond ±15 %, needs Da Boss's OK** |
| nose shape, length 1.52, recesses | fitted (night_nose_fit3) | **no: beyond ±15 %, needs his OK** |
| soft palate narrowing in front of the velum | x0.35 when open | **new mechanism, needs his OK** |
| tissue, losses | checkpoint 8 (PHYS neutral) | yes |

Numbers (advisory, rule 6). Murmur bands re the 1st tone, minus his (0.5-1 / 1-2 / 2-4 / 4-8 kHz) and the 2-8 kHz
jump at the release (his n1 -16, n2 -7, m -21, n3 -28):

| | n1 | n2 | m | n3 |
|---|---|---|---|---|
| bun_w3 | +7 +14 -11 +9, jump -27 | -9 -9 -25 +10, jump -24 | **+1 +6 +1 +4, jump -26** | -0 +8 +1 +6, jump -15 |
| VTL Prince v4 | +2 +12 -4 +2, jump -29 | -14 -14 -16 +5, jump -35 | -7 +10 +4 +3, jump -10 | -2 +6 -1 +4, jump -18 |

Vowel resonances: bun_w3 2.40 st mean error (v4 2.08, the best so far). Loudness share at
4-8 kHz: his 5.3 %, bun_w3 10.0 %, v4 9.9 %.

**Sealed predictions (written before Da Boss listens; ~35 % confidence):**
- Piece 2: the **m** in "-munis" is the most M-like of any version so far (its murmur is the closest to his we've
  made, and its release jump is about his). The first n still leans L (1-2 kHz +14, 4-8 kHz +9). The last n
  ("-nis") still L-ish (its jump is half of his). Overall "Nannar-mulis" or "Lannar-munis", not "La La Lillies".
- Piece 2 vs piece 3: piece 2 sounds more like one small animal's mouth (no human tongue), a little duller in the
  vowels; piece 3 has the better first n.
- If piece 2's m is still heard as L: the murmur bands are not what makes the L (open problem 9/23 weakened), and the
  next suspect is timing (the transitions), not the spectrum.

## morning3.wav (2026-12-08 morning: the night's best line, VTL Prince v5; candidates, none adopted)
Pieces (each RMS-matched, 0.6 s gaps): 1. his clip | 2. **our current mouth** (bun_fixN, the baseline he has heard:
"La La Lillies") | 3. **VTL Prince v5** | 4. **v5 + his second n not fully sealed** (a 0.08 cm² gap).

v5 = VTL Prince v4 (morning1 piece 4: VocalTractLab's tongue, jaw and lips shrunk to his size, his vowels fitted in
its ranges, his timing, the rabbit nose and soft palate) plus two things found tonight:
- **his nasal vowels**: his ã and hummy u are nasalised (PRINCE_IDENTITY); VocalTractLab's vowels shut the velum.
  v5 holds it a little open (ã and ɐ˞ 0.15, ũ 0.4 of VocalTractLab's range). Tone error ã 5.0 -> 4.4, ũ 6.3 -> 5.9.
- **his 5.5-7.5 kHz notch** (open problem 28): every voiced sound of his has one, 20-25 dB deep (not his fricative,
  bursts or silence, so not the recording). Ours never had it. v5 puts a fixed dip on the voice's path only (6.5 kHz,
  -22 dB; 12.8 kHz, -12 dB), standing in for lossy piriform fossae beside his larynx (the engine's single fossa gets
  only part of the way: 13.5 -> 11.2 dB). Not post-processing: the mouth's own noise doesn't go through it.
  Loudness share by band, phrase 1 (0-0.5 / 0.5-1 / 1-2 / 2-4 / 4-8 / 8-12 kHz): his 33.0 25.4 19.1 14.9 5.3 2.3;
  current 31.7 24.4 20.2 12.6 8.0 3.0; v4 30.4 25.1 18.1 12.9 9.9 3.6; **v5 33.8 26.8 19.4 13.3 4.8 1.8**, the
  first time our balance matches his.

Piece 4: his second n is bright (open problem 27). With a 0.08 cm² gap under the tongue tip it matches his below
4 kHz (tone error 13.4 -> 6.0 dB; bands +3 -3 -6 dB of his), but the gap opens a resonance near 4.4 kHz that his
doesn't have.

Anatomy audit (rule 2, §5): VocalTractLab's human mouth shrunk x0.6 (RULE ZERO: not a bun mouth; Da Boss decides);
the rabbit nose and soft palate (beyond ±15 %, need his OK); velum during vowels 0.15-0.4 (within the velum's range);
the voice-path dip (a new element standing in for fossae; needs his OK); the gap (a tongue that doesn't quite seal: a
timing/gesture choice, within the tongue's range). Tissue and losses: checkpoint 8 (x1).

Advisory numbers: tone error in context (tones_ctx.py), mean over 9 sounds: current 7.7, v4 8.0, v5 7.8, v5 + gap
7.0 dB. The recogniser hears v5's last n as m (0.61; v4 0.49) and every version's other n's as n, including the
current mouth's, which he hears as L, so it isn't a judge here.

**Sealed predictions (before Da Boss listens; ~35 %):**
- Piece 2: "La La Lillies", as before (a known anchor).
- Piece 3: softer and less hissy on top than piece 2 and than v4, nearer his colour. The first n and the m a little
  more N/M than piece 2. The last "-nis" may lean "-mis". Not yet a clean "Nannarmunis".
- Piece 4: as piece 3, but "Nan-nar" closer to his: a lighter second n (risk: heard as "Nanyar" or "Nalar").
- If pieces 3 and 4 still sound "La La Lillies" like piece 2: neither the murmur colour nor the top end is the L;
  the next suspects are the timing and the movement into and out of each n (open problems 12, 17, 18).

## morning4.wav (2026-12-08 morning: the headline file, VTL Prince v6; candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth (the baseline: "La La Lillies") | 3. **VTL
Prince v6**.

v6 = v5 (morning3 piece 3) with the tongue tip moving faster (time constant 5 ms, VocalTractLab's fastest; was 8)
and the voice-path dip a little narrower (Q 3; it was dulling his "ee"'s third resonance). Made by:
`GES=models/candidates/p1_prince_r.ges SPEAKER=models/candidates/prince_vtl_r.speaker OUT=_prince_tc5 TC=0.005 python scripts/footing/vtl_prince.py`, then
`TUBES=out/footing/p1_prince_tc5_tubes.npz SHAPES=vtl PHYS=neutral BUNSIZE=0.8 NOSE=models/candidates/night_nose_fit3.json SRCNOTCH=6500:3:-22,12800:3:-12 VELA=0.155:0.30:0.15,0.375:0.47:0.15,0.61:0.73:0.4 OUT=p6c python scripts/footing/render_footing.py`.

Why the faster tip: with VocalTractLab's slower tip, the end of the "u" before the last n had ~20-30 ms with the
tip almost at the ridge and the mouth still open (an l, by definition), and the phoneme recogniser heard an "l" there
in v4 and v5 (0.41-0.92). With the faster tip it hears none anywhere: **"nanamuːnii"** (his clip: "nanʌmuni"; the
current mouth: "nanarmumnini"). The recogniser is advisory only (it hears the current mouth's n's as n, and he
doesn't), but it is the first version with no "l" in it at all.

Left out on purpose (both measured better, both heard as "l" by the recogniser):
- a fitted ɹ (VocalTractLab shape fitted to his ɹ's resonances, scripts/footing/vtl_r.py + vtl_blend.py): its tone
  error 12.9 -> 6.8 dB, but it's a lip approximant and was heard as "l" (0.94-0.97);
- the unsealed second n: with the faster tip, heard as "l" (0.49).

Numbers (advisory): tone error in context 7.9 dB mean (current 7.7; v4 8.0); band balance 34.0 26.0 18.7 13.5 5.6
2.2 % (his 33.0 25.4 19.1 14.9 5.3 2.3; current 31.7 24.4 20.2 12.6 8.0 3.0). Still off: the first n and the m are
+10-12 dB over his at 1-2 kHz; the second n is 14-19 dB too dark; F2 after the first n starts at 3.2 kHz (his 2.24).

Anatomy audit: as morning3 (VocalTractLab's mouth shrunk x0.6, RULE ZERO; rabbit nose and soft palate and the
voice-path dip beyond ±15 %/new, need his OK; velum and tip timing within range).

**Sealed predictions (~35 %):**
- Piece 2: "La La Lillies" (anchor).
- Piece 3: "Nannar-munis" closer than anything before: the "-munis" heard as "-munis" or "-mu-nis" (the u is his u,
  not "i"; no l before the last n). The first n may still lean L. If it's still "La La Lillies", the L is in
  something none of the numbers see: tell me where it is worst and I'll splice that spot alone.

## morning5.wav (2026-12-08 morning: VTL Prince v8 vs v6; candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. **VTL Prince v6** (morning4 piece 3) | 3. **VTL Prince v8**.

v8 = v6 with two changes (nothing else differs; an A/B of the nose):
1. the rabbit nose and soft palate re-fitted to **his first n alone** (`models/candidates/night_nose_n1.json`;
   the v6 nose was fitted to all four murmurs at once and couldn't make the first n). The capacity test had shown
   that no VocalTractLab mouth shape makes his first n with the v6 nose (7.1 dB, 1-2 kHz +10.5 whatever moves), so
   the conflict was in the nose. An isolating swap (scripts/footing/nose_swap.py) shows it's the combination: no
   single part (passage profile, length, lining, nostril, recesses, soft palate) does it alone.
2. the m's mouth shape re-fitted to that nose (`capacity_vtl_n.py`, whole VocalTractLab mouth inside its ranges:
   held m 7.4 -> 3.2 dB), blended over his m. The last n needed nothing (4.2 dB either way).

Made by (after v6's first command, morning4):
`TUBES=out/footing/p1_prince_tc5_tubes.npz PJSON=models/candidates/capacity_vtl_m_noseB.json KEY=m WIN=0.53:0.60 RAMP=0.02 SPEAKER=models/candidates/prince_vtl_r.speaker OUT=out/footing/p1_prince_v8m_tubes.npz python scripts/footing/vtl_blend.py`, then
`TUBES=out/footing/p1_prince_v8m_tubes.npz SHAPES=vtl PHYS=neutral BUNSIZE=0.8 NOSE=models/candidates/night_nose_n1.json SRCNOTCH=6500:3:-22,12800:3:-12 VELA=0.155:0.30:0.15,0.375:0.47:0.15,0.61:0.73:0.4 OUT=p8m python scripts/footing/render_footing.py`.

Numbers (advisory; v6 -> v8): tone error in context, first n 6.8 -> 4.6 dB, "ã" 4.2 -> 3.4, m 5.4 -> 4.0, last n
4.6 -> 4.1, "ũ" 6.1 -> 7.7, second n 14.2 -> 15.0; mean 7.9 -> 7.6. The first n's 1-2 kHz over his: +12 -> +7 dB;
murmur excess over his (measure.py) first n +8.2 -> +4.0, m +5.3 -> +3.7, last n +7.8 -> +1.9, second n -11.5 ->
-16.3 (darker still; his is bright). F2 just after the first n's release 3.22 -> 2.84 kHz (his 2.24). Band balance
unchanged (4-8 kHz 5.7 %, his 5.3). Recogniser: "nanamuːnii" for v6; v8 "nadamuːnii" (its second n heard as "d"),
no "l" in either.

Anatomy audit (v8's nose; checkpoint 8 = x1, caps x0.5-x2): passage length 1.91 cm (x1.47), lining x0.71,
nostril x0.70, passage profile x0.58-x2.26 per section, **lateral recesses' volume x3.66 (over the cap)**, their
neck x0.84, olfactory recess x1.79, **soft palate narrowing x0.19 in front of the velum (new)**. v6's nose was
x1.17 long, recesses x3.54, olfactory x4.00, palate x0.35. Both noses need his OK (§5, rule 2); the mouth is
VocalTractLab's shrunk x0.6 (RULE ZERO, as morning3-4).

**Sealed predictions (~30 %):**
- Piece 3 vs piece 2: the first n heard more as an n and less as an L (the "Na-" of "Nannar"); the m alike or a
  touch rounder. The second n may sound like a "d" ("Nadar-munis"): it is darker still and the recogniser hears a d.
- If the first n is no better by ear, the L isn't in the murmur's colour at 1-2 kHz (the one thing v8 moves), and
  the next suspect is the release (F2 still starts ~600 Hz above his).

## morning6.wav (2026-12-08 morning: **the new headline file**, VTL Prince v9; candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth (the baseline: "La La Lillies") | 3. VTL
Prince v6 (morning4's headline) | 4. **VTL Prince v9**.

v9 = v8 (morning5 piece 3) + his second n's own mouth shape. With v8's nose (fitted to his first n), the capacity
test finds a sealed VocalTractLab mouth that makes his held second n: 13.8 -> 6.8 dB, bands within +0.4/+2.5/-3.6/
-6.4 dB of his (with v6's nose no shape got under 9.8, even unsealed). The shape: the jaw a little more open (-14 %
of its range), the tongue body back (-27 %) with its blade up (+25 %) and its sides raised (+40 %): the tongue
already on its way to the r-coloured "ar" that follows, the tip still sealed at the ridge. So **all four of his
nasals are now reachable by one physical model** (held: first n 4.4, second n 6.8, m 3.2, last n 4.2 dB), the first
time in any version. Blended over his second n (closes 0.302, opens 0.382; his 0.30-0.375).

Made by (after morning5's two commands):
`TUBES=out/footing/p1_prince_v8m_tubes.npz PJSON=models/candidates/capacity_vtl_n2_noseB.json KEY=n2 WIN=0.31:0.365 RAMP=0.02 SPEAKER=models/candidates/prince_vtl_r.speaker OUT=out/footing/p1_prince_v9_tubes.npz python scripts/footing/vtl_blend.py`, then
`TUBES=out/footing/p1_prince_v9_tubes.npz SHAPES=vtl PHYS=neutral BUNSIZE=0.8 NOSE=models/candidates/night_nose_n1.json SRCNOTCH=6500:3:-22,12800:3:-12 VELA=0.155:0.30:0.15,0.375:0.47:0.15,0.61:0.73:0.4 OUT=p9 python scripts/footing/render_footing.py`.

Numbers (advisory). Tone error in context, current / v6 / v9: first n 8.6 / 6.8 / **4.6**, "ã" 4.7 / 4.2 / 3.4,
second n 13.3 / 14.2 / **7.9**, "ar" 9.7 / 8.0 / 8.1, ɹ 6.2 / 12.9 / 12.2, m 5.3 / 5.4 / 4.0, "ũ" 6.5 / 6.1 / 7.7,
last n 8.3 / 4.6 / 4.1, "ee" 6.9 / 9.2 / 9.2; **mean 7.7 / 7.9 / 6.8** (the best of any version). Murmur excess over
his (measure.py), v6 -> v9: first n +8.2 -> +4.0, second n -11.5 -> +0.8, m +5.3 -> +3.7, last n +7.8 -> +1.9. The
second n's bands re its 1st tone minus his: -14/-14/-19/+1 -> -1/+0/-8/-10. F2 after the first n's release 3.22 ->
2.77 kHz (his 2.24). Band balance 34.0 26.0 19.2 13.4 5.4 2.0 % (his 33.0 25.4 19.1 14.9 5.3 2.3). Recogniser:
"nanamuːnii", every n heard as n, no "l" anywhere (advisory: it hears the current mouth's n's as n too).
Still worse than the current mouth: the ɹ (VocalTractLab has no shape for it; the fitted one was heard as "l") and
the "ee" (9.2 vs 6.9).

Anatomy audit: the mouth is VocalTractLab's human mouth shrunk x0.6 (RULE ZERO: not your bun mouth), every shape
inside VocalTractLab's own ranges, tongue tip sealed in every n and the lips in the m. The nose as morning5 (recesses
x3.66 over the x2 cap; the soft palate's narrowing x0.19 is new): both need your OK. Voice-path dip as morning3.

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "Nannar-" closer to his: both n's more like n's; the second one no longer swallowed (v6's
  was 14 dB too dark; v9's is his brightness). "-munis" as in v6.
- If piece 4 still says "La La Lillies", the L is not in any murmur's spectrum (all four now match his within a
  few dB held, 4-8 dB in context) but in the transitions: the next suspects are F2 at the first n's release (still
  ~500 Hz above his for ~40 ms) and the timing of the tip's release.

## morning7.wav (2026-12-08 morning: VTL Prince v10; candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v9 (morning6 piece 4) |
4. **VTL Prince v10**.

v10 = v9 with three changes:
1. **The velum closes at each release, not before it.** VocalTractLab's own velic timing (a human's phoneme rules)
   shut the velum 20-30 ms before the tongue tip or lips let go, so every n ended with nose and mouth both shut (its
   2-4 kHz fell to -71 dB over the last 30 ms; his stays at -43..-49 to the release). `vtl_velum.py HOLD=-0.015`:
   held at the murmur's widest until 15 ms before the release, then closing over 25 ms (half shut at the release).
   Holding it fully open through the release made the recogniser hear the first two n's as "m" (the nasal resonance
   hides the n's falling F2), so this is the middle setting; it hears "n" for both.
2. **His "ar" and "ee" mouths fitted** with the night's nose (`capacity_vtl_n.py LABS=ar,i`, whole VocalTractLab mouth
   inside its ranges): held "ee" 8.7 -> 2.2 dB, "ar" 7.1 -> 6.0. The "ee": lips forward (+44 % of their range),
   jaw a bit more open, tongue blade up; the "ar": the hyoid (larynx) higher, tongue body down and back. The "a" fit
   was tried and left out (better held, worse in context: 3.4 -> 5.6), and the "ũ" fit didn't move.

Made by: `TUBES=out/footing/p1_prince_v9_tubes.npz OUT=out/footing/p1_v9h0.015.npz HOLD=-0.015 python scripts/footing/vtl_velum.py`, then
`SPEAKER=models/candidates/prince_vtl_r.speaker RAMP=0.02 LDMIN=0 TUBES=out/footing/p1_v9h0.015.npz PJSON=models/candidates/capacity_vtl_ar.json KEY=ar WIN=0.40:0.45 OUT=out/footing/p1_v10h0.015.a.npz python scripts/footing/vtl_blend.py`,
`SPEAKER=models/candidates/prince_vtl_r.speaker RAMP=0.02 LDMIN=0 TUBES=out/footing/p1_v10h0.015.a.npz PJSON=models/candidates/capacity_vtl_i.json KEY=i WIN=0.82:0.95 OUT=out/footing/p1_prince_v10_tubes.npz python scripts/footing/vtl_blend.py`, then
the v9 render (morning6) with `TUBES=out/footing/p1_prince_v10_tubes.npz OUT=p10`.

Numbers (advisory). Tone error in context, current / v9 / v10: first n 8.6 / 4.6 / 4.6, "ã" 4.7 / 3.4 / 3.4, second
n 13.3 / 7.9 / 8.8, "ar" 9.7 / 8.1 / **6.8**, ɹ 6.2 / 12.2 / 12.2, m 5.3 / 4.0 / 4.0, "ũ" 6.5 / 7.7 / 7.7, last n
8.3 / 4.1 / 4.1, "ee" 6.9 / 9.2 / **2.9**; **mean 7.7 / 6.8 / 6.1**. Release jumps (2-8 kHz, murmur - vowel; his -16,
-7, -21, -28): v9 -38, -17, -2, -16; v10 -25, -22, -2, -26. Vowel resonances (vowels.py, mean |F1-F3| error):
current 2.19 st, v9 3.16, v10 2.82 (the "ũ"'s F2 reads 2.46 kHz vs his 1.32; that measure is unreliable for nasal
vowels). Band balance 33.4 25.8 20.1 13.6 5.7 1.4 % (his 33.0 25.4 19.1 14.9 5.3 2.3). Recogniser: "nanamuːnii"
(his "nanʌmuni"), no "l".

Anatomy audit: as morning6 (VocalTractLab's mouth shrunk x0.6, every shape inside its ranges; the nose's recesses
x3.66 over the cap and the soft palate's narrowing x0.19 need your OK). The velum's timing is VocalTractLab's
opening, moved in time only.

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "ee" at the end clearer and closer to his (it was v9's worst vowel); the first n's release
  a touch crisper. The rest alike.
- If the n's still read as L in both, it isn't the end of the murmur either (v10 changes it, v9 doesn't).

## morning7_held.wav (2026-12-08 morning: Hummy Bnuy H1 test for VTL Prince v10)
As morning1_held.wav: his clip's "n" (0.05), "n" (0.30), "m" (0.52), "n" (0.73), each alone; then VTL Prince v10
(morning7's piece 4: the first-n nose, the fitted m, the voice-path dip) humming a held "mmm" and "nnn", about a second
each, on his own buzz with his breath in and out, the mouth held in v10's m and first-n shapes. Made by
`TUBES=out/footing/p1_v11u.npz NOSE=models/candidates/night_nose_n1.json SRCNOTCH=6500:3:-22,12800:3:-12 BUNSIZE=0.8 python scripts/footing/hum_vtl.py reference/archive/morning7_held.wav`
(v10's tubes plus a later "ũ" fit that doesn't touch the held shapes). Share of loudness as the ear hears it:
| | hum < 500 Hz | 0.5-1.5 kHz | 1.5-4 kHz | bright > 4 kHz | centre | H1-H2 |
|---|---|---|---|---|---|---|
| his m | 64 % | 27 % | 8 % | 1.0 % | 498 Hz | 3.4 dB |
| his first n / last n | 53 / 52 % | 28 / 36 % | 16 / 9 % | 3.2 / 3.4 % | 551 / 526 Hz | 16.6 / 15.7 dB |
| VTL Prince v4 mmm / nnn (morning1_held) | 60 / 49 % | 29 / 37 % | 7 / 9 % | 3.7 / 5.4 % | 511 / 597 Hz | |
| **VTL Prince v10 mmm / nnn** | **62 / 52 %** | **28 / 31 %** | **9 / 15 %** | **0.9 / 1.7 %** | **476 / 542 Hz** | 12.9 / 20.9 dB |
Every band within 3 points of his; the one thing off is H1-H2 in the mmm (12.9 dB vs his 3.4: his m's 2nd tone is
much stronger than ours).

**Sealed prediction (~45 %):** the held mmm sounds like his m, a soft round hum; the nnn like his first n. If they
sound right held but the phrase still says "La La", the L is in the moves between sounds, not in the sounds.

## morning8.wav (2026-12-08 morning: **the headline file**, the night's best, VTL Prince v11; candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth (the baseline: "La La Lillies") | 3. **VTL
Prince v11**.

v11 = v10 (morning7 piece 4) + his "ũ" mouth fitted with the night's nose (`capacity_vtl_n.py LABS=u LAM=0.1
STARTS=4`: held 5.9 -> 4.9 dB; the tongue tip a little forward and up, the body back: `models/candidates/capacity_vtl_u.json`),
blended over 0.615-0.72 s. So, from the current mouth to v11, in one place:
- the mouth: VocalTractLab's human tongue, jaw and lips shrunk x0.6, every shape inside its own ranges; his vowels
  fitted to his (night 3); each of his four nasals and his "ar", "ũ", "ee" with its own fitted shape (nights 7-9); the
  tongue tip fast (5 ms) and the velum closing at each release, not 20-30 ms before;
- the nose: a rabbit nose with recesses and a long soft palate narrowing the way into the mouth, fitted to his first n;
- the voice: his own buzz, with a fixed 6.5 kHz / 12.8 kHz dip on its path (his 5.5-7.5 kHz notch).
Made by: `SPEAKER=models/candidates/prince_vtl_r.speaker LDMIN=0 RAMP=0.02 TUBES=out/footing/p1_prince_v10_tubes.npz PJSON=models/candidates/capacity_vtl_u.json KEY=u WIN=0.635:0.70 OUT=out/footing/p1_v11u.npz python scripts/footing/vtl_blend.py`,
then the v9 render (morning6) with `TUBES=out/footing/p1_v11u.npz OUT=p11`.

Numbers (advisory), current -> v11:
- tone error in context (mean of 9 voiced sounds): 7.7 -> **6.0 dB** (first n 8.6 -> 4.6, second n 13.3 -> 8.8,
  m 5.3 -> 4.0, last n 8.3 -> 4.1, "ee" 6.9 -> 2.9; worse: ɹ 6.2 -> 12.2, "ũ" 6.5 -> 6.7);
- murmur excess over his at 0.7-1.7 kHz: first n +13.3 -> +3.9, second n -9.4 -> +1.1, m +7.8 -> +3.6, last n
  +13.1 -> +1.9 dB;
- the jump at each release (2-8 kHz, murmur - vowel; his -16 / -7 / -21 / -28): current -27 / -28 / -12 / **-2**,
  v11 -25 / -22 / -5 / -26. The current mouth's last n has no jump at all into the "ee" (the murmur runs straight on
  into the vowel, as an l does); v11's matches his;
- band balance 33.5 25.6 19.9 13.8 5.9 1.3 % (his 33.0 25.4 19.1 14.9 5.3 2.3; current 31.7 24.4 20.2 12.6 8.0 3.0);
- recogniser: current "nanarmumnini", v11 "nanamuːnii" (his "nanʌmuni"); no "l" in either (it can't hear your L).

Anatomy audit: the mouth is not your bun mouth (RULE ZERO: a shrunk human 3D mouth, ~3x wider than the bun anatomy's
tube; open problem 26); the nose's recesses (x3.66) are over the x2 cap and the soft palate's narrowing (x0.19) and
the voice-path dip are new: all need your OK before anything is adopted.

**Sealed predictions (~35 %):**
- Piece 3 heard as "Nannar-munis", or at least with n's that are n's and not L's: "Na-nar-mu-nis" rather than
  "La-La-Li-llies". The "-munis" most of all (the "u" is his "u", the last n has his jump into the "ee").
- Most likely to still lean L: the first n (phrase-initial, its release F2 ~350 Hz above his for 30 ms) and the
  "ar" (a smooth glide here; his has an l-like dip we left out on purpose, open problem 30).

## morning9.wav (2026-12-08 morning: **the headline file**, v11 vs v12; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v11 (morning8 piece 3) |
4. **VTL Prince v12**.

Found at 09:24: every held test tonight (the nose fits and the capacity tests) left out two things the phrase render
does: his head (render_footing.py's head filter lifts 2-4 kHz 3-5 dB relative to a 220 Hz first tone) and the
voice-path dip. So the held fits aimed a few dB dark in the mid-highs, and they never looked above 4 kHz for the
vowels at all: the fitted "ee" in v10/v11 lost 12 dB of its top octave in the phrase (8-12 kHz -54.6 dB re its
lows; his -37.6, v9 -42.6), the "ar" 8 and the "ũ" 6. That is the "through a wall" you heard on 12-03.
The held tests now take `HEAD=1` (the same head and dip as the render) and `BANDS5=1` (his 8-12 kHz too). Re-fitted:
- the "ee": held 7.5 -> 6.5 dB with its top octave kept; in the phrase 4-8 / 8-12 kHz -26.6 / -37.7 dB (his -23.0 /
  -37.6; v11 -29.1 / -54.6);
- the "ar": 6.8 -> 5.2 held; in the phrase -26.5 / -34.8 (his -28.6 / -34.8; v11 -34.7 / -41.0);
- the "ũ": no shape does better without losing its top octave, so v12 keeps VocalTractLab's own (as v9);
- the first-n nose: re-fitted with the head, 4.8 -> 4.6 dB only, with a lining (x0.11) outside the caps: kept as is.

v12 = v9 + the velum closing at each release (as v10) + these "ar" and "ee". Made by:
`SPEAKER=models/candidates/prince_vtl_r.speaker LDMIN=0 RAMP=0.02 TUBES=out/footing/p1_v9h0.015.npz PJSON=models/candidates/capacity_vtl_ar_head.json KEY=ar WIN=0.40:0.45 OUT=out/footing/p1_v12_1.npz python scripts/footing/vtl_blend.py`,
`... TUBES=out/footing/p1_v12_1.npz PJSON=models/candidates/capacity_vtl_i_head.json KEY=i WIN=0.82:0.95 OUT=out/footing/p1_prince_v12_tubes.npz ...`, then
the v9 render (morning6) with `TUBES=out/footing/p1_prince_v12_tubes.npz OUT=p12`.

Numbers (advisory), current / v11 / v12: mean tone error 7.7 / 6.0 / 6.6 dB (v12's "ee" 7.0 vs v11's 2.9: v11
matched the tones below 4 kHz by giving up the top); band balance 8-12 kHz 3.0 / 1.3 / **2.0 %** (his 2.3), 4-8 kHz
8.0 / 5.9 / 6.3 % (his 5.3), 2-4 kHz 12.6 / 13.8 / 12.3 % (his 14.9). Recogniser v12 "nanamuːnii", no "l".

Anatomy audit: as morning8.

**Sealed predictions (~40 %):**
- Piece 4 vs piece 3: the "-nis" ending brighter and clearer, closer to his "ee"; v11's "ee" a little muffled,
  as if further away. The "Nannar-" alike in both.
- If you prefer v11's "ee", the tones below 4 kHz matter more to your ear than the top octave there, and I'll weigh
  them that way.

## morning10.wav (2026-12-08 morning: v12 vs v13, the "-mu-" only; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v12 (morning9 piece 4) |
4. **VTL Prince v13**.

v13 = v12 with the m and the "ũ" re-fitted in held tests that now include his head (`HEAD=1`); everything else is
v12's. The "ũ" was 6-12 dB too dark at 2-8 kHz (his "ũ" is as bright up there as his "ã") and its velum the renders'
0.4; re-fitted with the velum half as open (0.2) and his top octave counted. So piece 3 vs piece 4 is an A/B of the
"-mu-" alone (m and ũ together). Made by:
`HEAD=1 BANDS5=1 SRCNOTCH=6500:3:-22,12800:3:-12 BW=1.5,2,4,2,2 LAM=0.1 VOWVEL=u=0.2 NOSEJ=models/candidates/night_nose_n1.json TUBES=out/footing/p1_prince_v12_tubes.npz LABS=u OUTJ=out/footing/cap_u_head_v0.2.json BUNSIZE=0.8 python scripts/footing/capacity_vtl_n.py`
(saved as models/candidates/capacity_vtl_u_head_v02.json) and the same with `LABS=m BW=1.5,2,4,2`, no `BANDS5`,
`VOWVEL`, `LAM` (saved as models/candidates/capacity_vtl_m_head.json); then
`SPEAKER=models/candidates/prince_vtl_r.speaker LDMIN=0 RAMP=0.02 TUBES=out/footing/p1_prince_v12_tubes.npz PJSON=models/candidates/capacity_vtl_u_head_v02.json KEY=u WIN=0.635:0.70 OUT=out/footing/p1_v13u2.npz python scripts/footing/vtl_blend.py`,
`SPEAKER=models/candidates/prince_vtl_r.speaker RAMP=0.02 TUBES=out/footing/p1_v13u2.npz PJSON=models/candidates/capacity_vtl_m_head.json KEY=m WIN=0.53:0.60 OUT=out/footing/p1_prince_v13_tubes.npz python scripts/footing/vtl_blend.py`,
then the v9 render (morning6) with `VELA=0.155:0.30:0.15,0.375:0.47:0.15,0.61:0.73:0.2 TUBES=out/footing/p1_prince_v13_tubes.npz OUT=p13`.

Numbers (advisory), current / v12 / v13: mean tone error 7.7 / 6.6 / **6.4** dB (m 4.0 -> 3.4, "ũ" 7.7 -> 7.0); m
bands re his (0.5-1/1-2/2-4/4-8 kHz) v12 -1/+5/+7/-3, v13 -3/+3/+4/-1; the m's release jump (2-8 kHz) current -2 /
v12 -2 / v13 -8 dB (his -21); release rise at 1-2 kHz (rise.py) v13 +10 (his +10), 2-4 kHz still +0 (his +14).
Recogniser v13 "nanamuːnii", no "l". Band balance as v12.

Anatomy audit: as morning8 (the nose, soft palate and voice-path dip unchanged; the m and "ũ" are VocalTractLab
shapes inside its own ranges; the "ũ"'s velum narrower than v12's).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "mu" clearer, the m a little more like a closed hum and the "u" opening out of it rather
  than smearing on from it. The "Nannar-" and "-nis" identical (they are).
- Still not his "u": ours stays a little duller (2-4 kHz 3-6 dB under his).

## morning10_held.wav (2026-12-08 morning: Hummy Bnuy H1 test for VTL Prince v13b)
As morning7_held.wav, with v13b's m (re-fitted with his head counted) and first n. Made by
`TUBES=out/footing/p1_prince_v13b_tubes.npz NOSE=models/candidates/night_nose_n1.json SRCNOTCH=6500:3:-22,12800:3:-12 BUNSIZE=0.8 python scripts/footing/hum_vtl.py reference/archive/morning10_held.wav`
(v13b = morning10's v13 with the second n's lips open: open problem 32; the second n isn't in this file).
| | hum < 500 Hz | 0.5-1.5 kHz | 1.5-4 kHz | bright > 4 kHz | centre | H1-H2 |
|---|---|---|---|---|---|---|
| his m | 64 % | 27 % | 8 % | 1.0 % | 498 Hz | 3.4 dB |
| his first n / last n | 53 / 52 % | 28 / 36 % | 16 / 9 % | 3.2 / 3.4 % | 551 / 526 Hz | 16.6 / 15.7 dB |
| VTL Prince v10 mmm / nnn (morning7_held) | 62 / 52 % | 28 / 31 % | 9 / 15 % | 0.9 / 1.7 % | 476 / 542 Hz | 12.9 / 20.9 dB |
| **VTL Prince v13b mmm / nnn** | **65 / 52 %** | **27 / 31 %** | **7 / 15 %** | **1.0 / 1.7 %** | **447 / 542 Hz** | 15.4 / 20.9 dB |
The mmm's loudness bands are now his to within a point; its 2nd tone is weaker still (H1-H2 15.4 dB, his 3.4), and
its centre lower (447 vs 498 Hz). The nnn is v10's (same first n).

**Sealed prediction (~40 %):** the mmm a soft closed hum, a little purer and hollower than his m (his has a
strong 2nd tone, which makes his rounder and buzzier).

## morning11.wav (2026-12-08 morning: v13 vs v14; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v13b (morning10's v13 with
the second n's lips open; measures the same) | 4. **VTL Prince v14**.

v14 = v13b with the soft palate's narrowing behind the velum at x0.35 instead of nose B's x0.19 (fit3's value; held
tests with the head counted want it for the first and second n), and the m's mouth re-fitted for it. Nothing else
changes; the nose's other values are nose B's. Made by:
models/candidates/night_nose_n1_isth035.json (nose B with `isthmus` 0.35), then
`HEAD=1 SRCNOTCH=6500:3:-22,12800:3:-12 BW=1.5,2,4,2 STARTS=2 NOSEJ=models/candidates/night_nose_n1_isth035.json TUBES=out/footing/p1_prince_v13b_tubes.npz LABS=m OUTJ=out/footing/cap_m_head_i035.json BUNSIZE=0.8 python scripts/footing/capacity_vtl_n.py`
(saved as models/candidates/capacity_vtl_m_head_i035.json),
`SPEAKER=models/candidates/prince_vtl_r.speaker RAMP=0.02 TUBES=out/footing/p1_prince_v13b_tubes.npz PJSON=models/candidates/capacity_vtl_m_head_i035.json KEY=m WIN=0.53:0.60 OUT=out/footing/p1_prince_v14_tubes.npz python scripts/footing/vtl_blend.py`,
then the v13 render with `NOSE=models/candidates/night_nose_n1_isth035.json TUBES=out/footing/p1_prince_v14_tubes.npz OUT=p14`.
(v13b's tubes: morning10's v13 tubes with `PJSON=models/candidates/capacity_vtl_n2_lipsopen.json KEY=n2 WIN=0.31:0.365 LDMIN=0`.)

Numbers (advisory), current / v13 / v14: mean tone error 7.7 / 6.4 / **6.2** dB (first n 4.6 -> 3.9, second n 8.8 ->
7.5, "ũ" 7.0 -> 6.8, ɹ 12.2 -> 12.6, m 3.4 -> 3.4); murmur bands re his at 1-2 / 2-4 kHz: first n +7/-8 -> +3/-4,
second n +0/-10 -> +0/-6; release jumps (2-8 kHz) -28 / -18 / -8 / -24 (his -16 / -7 / -21 / -28); vowel resonances
2.73 semitones off (v12 2.93); band balance 2-4 kHz 13.0 % (v13 12.3, his 14.9). Recogniser "nanamuːnii", no "l".

Anatomy audit: as morning8, except the soft palate narrows the way into the mouth to x0.35 at most (nose B: x0.19;
fit3, v4-v6: x0.35). It is a new element (open problem 25), not in the caps table; it moves toward no narrowing.

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the first "Nan-" a little clearer and less muffled, the second n a little brighter; the rest
  alike. A small step, not a different sound.
- If you hear no difference, the 3-4 dB changes in the murmurs' 1-4 kHz are under what your ear uses for N vs L.

## morning11_held.wav (2026-12-08 morning: Hummy Bnuy H1 test for VTL Prince v14)
As morning10_held.wav, with v14's nose (soft palate x0.35) and m. Made by
`TUBES=out/footing/p1_prince_v14_tubes.npz NOSE=models/candidates/night_nose_n1_isth035.json SRCNOTCH=6500:3:-22,12800:3:-12 BUNSIZE=0.8 python scripts/footing/hum_vtl.py reference/archive/morning11_held.wav`.
| | hum < 500 Hz | 0.5-1.5 kHz | 1.5-4 kHz | bright > 4 kHz | centre | H1-H2 |
|---|---|---|---|---|---|---|
| his m | 64 % | 27 % | 8 % | 1.0 % | 498 Hz | 3.4 dB |
| his first n / last n | 53 / 52 % | 28 / 36 % | 16 / 9 % | 3.2 / 3.4 % | 551 / 526 Hz | 16.6 / 15.7 dB |
| VTL Prince v13b mmm / nnn (morning10_held) | 65 / 52 % | 27 / 31 % | 7 / 15 % | 1.0 / 1.7 % | 447 / 542 Hz | 15.4 / 20.9 dB |
| **VTL Prince v14 mmm / nnn** | **66 / 53 %** | **26 / 33 %** | **7 / 12 %** | **1.0 / 2.0 %** | **438 / 531 Hz** | 14.2 / 21.1 dB |
**Sealed prediction (~40 %):** as morning10_held; the nnn a touch rounder. Both still a little purer than his.

## morning12.wav (2026-12-08 morning: v14 vs v15, timing only; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v14 (morning11 piece 4) |
4. **VTL Prince v15**.

v15 = v14 with no new shapes, only timing, each change matched to an instant measured in his clip:
- **His m starts 35 ms before its label.** His "ɹ" (labelled 0.47-0.52 s) is acoustically m from ~0.488 s (every
  band already at his m murmur's levels), so his m murmur is ~120 ms long. Ours stayed an open vowel until 0.518 s
  (a 90 ms m). v15's lips close at 0.488 s.
- **The last n**: closes at 0.727 s and releases at 0.813 s (his 0.730-0.735 and 0.810; v14 0.737 and 0.803), and
  its release is faster (steepest 2-4 kHz rise 25 dB in 10 ms, his 28, v14 14).
- **The lips keep the "ũ"'s rounding through the last n** until its release. v14 opened them before the tongue tip
  closed, a brief open vowel between "u" and "n" (0.5-1 kHz 15 dB over his at 0.72-0.73 s); most of it is gone.
- **The velum is fully open by each closure.** VocalTractLab's velum was still opening 30-50 ms into the second n,
  m and last n.
Made by (scripts/footing/vtl_warp.py and the new options of vtl_blend.py and vtl_velum.py):
`TUBES=out/footing/p1_prince_v14_tubes.npz OUT=out/footing/p1_v14w2.npz KNOTS=0.74:0.74,0.788:0.803,0.815:0.813,0.90:0.90 python scripts/footing/vtl_warp.py`,
`TUBES=out/footing/p1_v14w2.npz OUT=out/footing/p1_v14w3.npz KNOTS=0.69:0.69,0.737:0.727,0.79:0.79 python scripts/footing/vtl_warp.py`,
`SPEAKER=models/candidates/prince_vtl_r.speaker LDMIN=0 RAMP=0.015 PARAMS=LD,LP TUBES=out/footing/p1_v14w3.npz PJSON=models/candidates/capacity_vtl_u_head_v02.json KEY=u WIN=0.70:0.80 OUT=out/footing/p1_v14w3L.npz python scripts/footing/vtl_blend.py`,
`TUBES=out/footing/p1_v14w3L.npz OUT=out/footing/p1_v15a.npz KNOTS=0.44:0.44,0.518:0.488,0.60:0.60 python scripts/footing/vtl_warp.py`,
`TUBES=out/footing/p1_v15a.npz OUT=out/footing/p1_prince_v15_tubes.npz HOLD=-0.015 LEAD=0.0 python scripts/footing/vtl_velum.py`,
then the v14 render with `TUBES=out/footing/p1_prince_v15_tubes.npz OUT=p15`.

Numbers (advisory), current / v14 / v15: mean tone error 7.7 / 6.2 / **6.0** dB (the "ɹ" 12.6 -> 10.5; everything
else the same); the last n's bright share (> 4 kHz) 13.9 / 5.2 / 1.7 % (his 3.4); release instants (steepest 1-2 kHz rise) +3 / +5 / +5 / +5 ms
from his (current -3 / 0 / -12 / -17), though the m has no clear 2-4 kHz rise into the dark "ũ"; recogniser "nanamuːni" (his "nanʌmuni"; v14 "nanamuːnii"), no "l". Band balance 2-4 kHz
12.0 % (his 14.9; v14 13.0).

Anatomy audit: as morning11 (no shape changes; timing only).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: "-armu-" shorter in the vowel and longer in the hum (the m comes in earlier, as his does); the
  "-ni" ending cleaner, with no little "uh" between the "u" and the "n". The first "Nannar" identical.
- If the "-ar-" now sounds clipped or swallowed, his "r" needs more than 15 ms of its own and the m came too early.

## morning13.wav (2026-12-08 morning: v15 vs v16, his voice's cycles only; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v15 (morning12 piece 4) |
4. **VTL Prince v16**.

v16 = v15's mouth exactly (no shape or timing changes); only WHICH of his recovered voice cycles play when:
- **His voice's edge cycles are left out** (`BANK_TRIM_MS=20`). `his_voice.py` recovered each of his sounds with one
  stand-in mouth over the whole sound, so each sound's first and last ~20 ms, where his mouth is still leaving or
  entering a nasal, carry that difference: those cycles are 10-15 dB darker at 1-2 kHz than the sound's middle ones
  (every sound shows it). His 37 ms "ɹ" is all edge (and mostly his m), so it drops out.
- **His voice locked to the clip's clock** (`BANK_LOCK=1`). Before, each pitch pool was played as a loop (forward,
  then back), so which of his cycles landed on a sound was an accident of order: v15's m started on the first,
  darkest cycles of his "ar" (its first 30 ms 15-20 dB dark at 1-2 kHz with the mouth already still). Now each
  instant plays his cycle recorded nearest that instant ("ã" plays its own cycles in step); in a nasal or trimmed
  edge the time is mirrored back into the nearest clean stretch, so the cycles still vary as his do; jumps blend
  over 4 cycles.
Made by: the v15 render with `BANK_TRIM_MS=20 BANK_LOCK=1` (`TUBES=out/footing/p1_prince_v15_tubes.npz OUT=p16`,
`NOSE=models/candidates/night_nose_n1_isth035.json`, the rest as v14), then
`python scripts/footing/morning.py reference/archive/morning13.wav out/footing/bun_fixN.npy out/footing/p15.npy out/footing/p16.npy`.

Numbers (advisory), current / v15 / v16: mean tone error 7.7 / 6.0 / **5.8** dB (second n 7.5 -> 6.9, "ar" 7.2 ->
4.9, "ee" 7.0 -> 6.3; m 3.4 -> 5.5, "ɹ" 10.5 -> 10.8); vowel resonances 2.78 -> **2.30** semitones off his (the "ũ"'s
F2 1892 -> 1307 Hz, his 1319; "ar"'s F1 665 -> 764, his 826); band balance 2-4 kHz 12.0 -> 13.0 % (his 14.9); the
m now has a 2-4 kHz release rise (+11 dB, his +14; v15 +0); the last n darker (bright share 1.7 -> 0.7 %, his 3.4);
recogniser "nanamuːni", no "l".

Anatomy audit: as morning12 (no shape changes). The voice is still his recovered buzz (cycles left out, none made).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "u" in "-mu-" rounder and darker, more "oo" than "o"; "-ar" a little more open; the whole
  phrase a shade brighter and clearer at the top, nearer his; the m's hum steady from its start.
- The n's and the m: **still heard as L** (~75 %). This changes his voice under every sound, not the nasals' cue.
- Risk: the last n duller (darker than v15); a slight roughness where the voice jumps between stretches of his
  clip (in the second n, at the m).

## morning13_nose.wav (2026-12-08 morning: the nose's length, open problem 36; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. **v16** (nose B': 1.9 cm long) | 3. **v16n** = v16 with nose B'
at the baseline nose's own length, 1.3 cm (`models/candidates/night_nose_n1_isth035_len13.json`; nothing else
changed). Made by the v16 render with `NOSE=models/candidates/night_nose_n1_isth035_len13.json OUT=p16n`, then
`python scripts/footing/morning.py reference/archive/morning13_nose.wav out/footing/p16.npy out/footing/p16n.npy`.

Why: every nasal's 2nd tone is weak in v16 (held m H2 -10 dB re the 1st, his -3; the n's 4-5 dB weak). Held, one
thing at a time, only the nose's length moves it; at the baseline length all four have his 2nd tone, but the first
n's 1-2 kHz comes back 10+ dB too strong (with any of his voice pools: it's the first n's mouth and nose, not the
voice). Nose B's length was fitted to the first n alone.

Numbers (advisory), v16 / v16n: mean tone error 5.8 / 5.9 (m 5.5 -> 3.9, last n 4.1 -> 3.8, "ɹ" 10.8 -> 9.3; first n
4.5 -> 6.2, second n 6.9 -> 8.2, "ã" 3.3 -> 4.2, "ũ" 5.6 -> 6.5); murmurs' hum share / bright share / centre: m 68 /
1.1 / 647 -> **64 / 1.9 / 759** (his 64 / 1.0 / 733), last n 57 / 0.7 / 567 -> 51 / 2.2 / 698 (his 49 / 3.4 / 919),
first n 56 / 1.5 / 725 -> 54 / 0.8 / 719 (his 55 / 3.1 / 944); first n's 1-2 kHz re its 1st tone +6 -> +14 dB over his.

Anatomy audit: the nose's length back to the baseline's (1.3 cm); nose B's (1.9, x1.46) was the departure.

**Sealed predictions (~35 %):**
- Piece 3 vs 2: the m and the last n hummier and rounder (more "mmm" than "bmm"); the first n brighter and thinner,
  closer to an l to your ear than piece 2's.
- Overall you prefer piece 3 for the hum, piece 2 for the first "Na-" (~50/50 which matters more).

## morning14.wav (2026-12-08 morning: v16 vs v17, the movements into and out of the n's; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v16 (morning13 piece 4) |
4. **VTL Prince v17**.

Why: in splice1 your ear placed the N in the vowel's movement into and out of it. New `scripts/footing/transitions.py`
tracks F1-F3 every 5 ms around each closure and release, his vs ours. v17 = v16 with three timing-only changes (no
new shapes), each set to his measured tracks:
- **The first n lets go faster.** His F1 jumps 303 -> 695 Hz in the first 10 ms after the release with F2 flat
  (~2250-2300); v16's tip opened over 25 ms (F1 494 at +10 ms, F2 ~2550 for 25 ms, F3 ~600 Hz high). Now the tip
  opens in ~12 ms: F1 842 at +15 ms (his 870), F2 2390-2490 settling sooner, F3 3740-3990 (his 3640-4100).
- **The mouth starts closing for the second n when his does.** His F1 glides down from 0.275 s over ~25 ms; v16's
  held until 0.285 and snapped shut in 7 ms. Now F1 crosses 800 Hz at 0.290 s (his 0.291), and the 4-8 kHz fades into
  the closure as his does (-65 / -72 dB at 0.300 / 0.305 s, his -71 / -77; v16 -55 / -57).
- **Into the last n, the tongue's front rises when his does** (F2 1395 / 1574 / 1778 Hz at 0.710 / 0.715 / 0.720 s,
  his 1554 / 1626 / 1666; v16 1638 / 2002 / 2229, ~10 ms early). The closure stays at 0.727 s.
Made by: `KNOTS=0.150:0.150,0.157:0.157,0.185:0.169,0.26:0.26` on v15's tubes, then
`KNOTS=0.265:0.265,0.2918:0.2845,0.2993:0.2993,0.32:0.32`, then `KNOTS=0.69:0.69,0.705:0.712,0.727:0.7262,0.75:0.75`
(`scripts/footing/vtl_warp.py`; -> out/footing/p1_prince_v17_tubes.npz), rendered as v16 (`BANK_TRIM_MS=20 BANK_LOCK=1`,
`OUT=p17`), then `python scripts/footing/morning.py reference/archive/morning14.wav out/footing/bun_fixN.npy out/footing/p16.npy out/footing/p17.npy`.

Numbers (advisory), v16 / v17: F1 / F2 / F3 rms vs his after the first n's release 124 / 211 / 410 -> **87 / 133 /
303** Hz, into the second n 198 / 18 / 263 -> **143** / 20 / 286, into the last n F2 375 -> **253**; first n's
steepest release rise (1-2 kHz in 10 ms) 18 -> 23 dB (his 22); tone error 5.8 / 5.8 (no sound's held colour moved);
recogniser "nanamuːni", no "l".
Tried and left out: lips opening wider just after the m (his F1 jumps to ~780 Hz there; wider lips raise F2, not F1)
and the velum held open there (no change). His track there may be the tracker losing his weak "ũ" F2.

Anatomy audit: as morning13 (timing only).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: "Na-" opens more crisply (less of a glide out of the first n); "-nnar" closes more softly
  into the second n; "-nis" a touch smoother into the last n. Small differences; you may hear none.
- The n's: still L to your ear (~70 %), but if any one n moves toward N it's the first.

## morning15.wav (2026-12-08 morning: v17 vs v18, three n's re-fitted by a wide search; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v17 (morning14 piece 4) |
4. **VTL Prince v18**.

Why: the n's mouths were fitted by a local search (least squares from VocalTractLab's own n). A wide search (CMA-ES over
all 17 of VocalTractLab's tongue, jaw and lip parameters, inside its ranges, the closure kept, held in our engine with
his voice, nose B' and his head; two seeds each; `nas_cma.py`) finds better murmur colours for the first, second and
last n. v18 = v17 with those three shapes blended in over each murmur (timing, velum and every vowel untouched). The m's
re-fit was tried too and left out: held better, but in the phrase worse (m 5.5 -> 6.0 dB, its start 10.8 -> 11.3).
The same searches with the baseline nose's length (1.3 cm) answer open problem 36's capacity question: held best cost
(tones dB) with nose B' / short nose: first n 6.1 (4.2) / 8.3 (4.6); second n 12.0 (7.1) / 16.7 (9.0); m 5.0 (3.9) /
4.5 (3.3, its 2nd tone -6.6 dB, his -3.1, nose B' -11.3); last n 4.9 (3.2) / 5.0 (3.7). Nose B' wins for the three
n's, the short nose for the m only.
Made by: `SPEAKER=models/candidates/prince_vtl_r.speaker python scripts/footing/vtl_blend.py` three times on v17's tubes:
`PJSON=models/candidates/capacity_vtl_n1_cma_noseBp.json KEY=n1 WIN=0.06:0.14 RAMP=0.015`, then
`PJSON=models/candidates/capacity_vtl_n3_cma_noseBp.json KEY=n3 WIN=0.742:0.78 RAMP=0.012`, then
`PJSON=models/candidates/capacity_vtl_n2_cma_noseBp.json KEY=n2 WIN=0.312:0.365 RAMP=0.012`
(-> out/footing/p1_prince_v18_tubes.npz; vtl_blend.py now keeps the input's tubes outside each window), rendered as
v17 (`BANK_TRIM_MS=20 BANK_LOCK=1`, nose B', `OUT=p18`), then
`python scripts/footing/morning.py reference/archive/morning15.wav out/footing/bun_fixN.npy out/footing/p17.npy out/footing/p18.npy`.

Numbers (advisory), v17 -> v18: tone error first n 4.5 -> **3.9**, second n 6.9 -> **6.1**, last n 4.1 -> **3.4**,
everything else unchanged, mean 5.8 -> **5.6** dB; murmur hum share / bright / centre: first n 56 / 1.5 / 725 -> 57 / 1.2
/ 706 Hz (his 55 / 3.1 / 944), second n 45 / 0.0 / 901 -> 47 / 0.0 / 901 (his 40 / 2.3 / 1157), last n 57 / 1.5 / 596 ->
55 / 1.4 / 684 (his 49 / 3.4 / 919); transitions unchanged except into the second n F3 286 -> 238 Hz rms and out of it
F1 50 -> 56; vowels 2.30 st (unchanged); recogniser "nanamuːni", no "l".

Anatomy audit: no change (VocalTractLab shapes inside its own ranges; nose B' as v16/v17).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: very small. If anything, the last n ("-nis") a little clearer and less muffled, the second n
  ("-nnar") a little less boomy. ~60 % you hear no difference.
- The n's: still L to your ear (~70 %).

## morning16.wav (2026-12-08 morning: v18 vs v18b, which of his voice cycles voice the m; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v18 (morning15 piece 4) |
4. **VTL Prince v18b**.

Why: his m has no voice of its own in the bank (its recovery isn't clean), so it borrows his recorded cycles at its
pitch. Since v16 (`BANK_LOCK`) that has been the stretch recorded nearest in time: his "ar"'s. Only 9 of the "ar"'s
cycles survive the edge trim, and they are darker than his "ã"'s 20 (2nd / 3rd / 5th tone 2.8 / 3.5 / 7.6 dB weaker),
so they are the ones most likely to still carry recovery error. Held still, our m matched him better than it does in
the phrase; this was the difference. v18b = v18 with the m (0.48-0.62 s) voiced by his "ã"'s cycles (new probe
`BANK_FORCE` in render_his.py). Mouth, nose and timing identical. The same choice for the second n or the "ũ" makes
nothing better (second n 6.1 -> 6.7 / 7.0; "ũ" unchanged), so only the m has it.
Made by: as v18 (`TUBES=out/footing/p1_prince_v18_tubes.npz`), plus `BANK_FORCE=0.48:0.62:0.175`, then
`python scripts/footing/morning.py reference/archive/morning16.wav out/footing/bun_fixN.npy out/footing/p18.npy out/footing/p18b.npy`.

Numbers (advisory), v18 -> v18b: tone error m 5.5 -> **4.1**, the m's start (his "ɹ" label) 10.8 -> **7.7**, all else
unchanged, mean 5.6 -> **5.1** dB; the m's hum share / bright / centre 68 / 1.1 / 646 Hz -> **60 / 0.5 / 742** (his
64 / 1.0 / 733); the m's release rise 1-2 kHz +23 -> +15 dB (his +10), 2-4 kHz +11 -> +2 (his +14: the murmur is now
brighter there, so less rise); its 2nd tone still weak (-11 dB re the 1st, his -3); recogniser "nanamuːni", no "l".

Anatomy audit: no change (a voice-bank choice: which of his own recorded cycles play during the m).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "m" in "-mu-" a little more open and present, less muffled; the "-rmu-" join smoother.
  ~50 % you hear it.
- The m: still not quite his to your ear (its hum's 2nd tone is still weak), and the n's still L (~70 %).

## morning17.wav (2026-12-08 morning: v18b vs v18c, the "ee" and the r's voice; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v18b (morning16 piece 4) |
4. **VTL Prince v18c**.

Why: two more of the same kinds of step as v18 and v18b.
- **The "ee"**: the wide search (`nas_cma.py LAB=i`, now able to do vowels) finds an "ee" shape closer to his held
  (tones 6.1 -> 4.7 dB: tongue tip higher, jaw a little more closed, lips a little more spread and protruded).
  Blended in over 0.83-0.95 s.
- **The r's voice**: v18b switched to his "ã"'s cycles at the m (0.48 s). Switching earlier, at the end of the "ar"
  (0.44 s), keeps the "ar"'s own cycles for the "ar" itself (voicing all of the "ar" with the "ã"'s makes it 4.9 ->
  7.1 dB worse) and voices the r and the m with the "ã"'s. Tried 0.44 and 0.455 (same within 0.1 dB).
Made by: `SPEAKER=models/candidates/prince_vtl_r.speaker RAMP=0.02 LDMIN=0 TUBES=out/footing/p1_prince_v18_tubes.npz
PJSON=models/candidates/capacity_vtl_i_cma_v18.json KEY=i WIN=0.83:0.95 OUT=out/footing/p1_prince_v18c_tubes.npz python
scripts/footing/vtl_blend.py`, rendered as v18b but `BANK_FORCE=0.44:0.62:0.175`, then
`python scripts/footing/morning.py reference/archive/morning17.wav out/footing/bun_fixN.npy out/footing/p18b.npy out/footing/p18c.npy`.

Numbers (advisory), v18b -> v18c: tone error "ee" 6.3 -> **5.0**, his "ɹ" (the r into the m) 7.7 -> **5.5**, "ar" 4.9
-> 4.8, the rest unchanged, mean 5.1 -> **4.7** dB; the "ee" F1 / F2 413 / 3664 -> 332 / 3591 Hz (his 362 / 3342); out
of the last n into the "ee" F1 / F2 rms 68 / 397 -> 56 / 314 Hz; vowel mean 2.30 -> 2.42 st, all of it the "ɹ" window,
which is his m murmur where a formant tracker means little (F3 3092 -> 2840); recogniser "nanamuːni", no "l".

Anatomy audit: no change (a VocalTractLab shape inside its ranges; a voice-bank choice among his own cycles).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: the "-nis" ending ("ee") a little less shrill, closer to his; the "-rmu-" a little smoother.
  ~50 % you hear it.
- The n's: still L (~70 %).


## morning18.wav (2026-12-08 morning: v18c vs v18e, the "ã" and the "ũ"'s voice; candidates, not adopted)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. our current mouth | 3. VTL Prince v18c (morning17 piece 4) |
4. **VTL Prince v18e**.

Why: two more steps of v18's kinds.
- **The "ã"** (v18d): the wide search's "ã" shape (held 4.3 -> 3.8 dB), blended in over 0.19-0.25 s.
- **The "ũ"'s voice** (v18e): the "ũ" has no recovered voice of its own and borrows his "ee"'s cycles (same pitch).
  The clock lock (v16) mirrored its long gap into the far end of the "ee" stretch, so it played the phrase's last
  cycles (recorded 0.90-0.96 s, where a voice tails off). Now it plays the "ee"'s middle (from 0.86 s on). Held
  tests always used the pool's average and put the "ũ"'s 2-4 kHz near his; in the phrase it was ~7 dB dark.
  `BANK_FORCE=0.62:0.73:0.82:0.86` (new optional 4th field: the recorded time t0 maps to). Tried from 0.83 too (5.2).
Made by: `SPEAKER=models/candidates/prince_vtl_r.speaker LDMIN=0 RAMP=0.015 TUBES=out/footing/p1_prince_v18c_tubes.npz
PJSON=models/candidates/capacity_vtl_a_cma_v18.json KEY=a WIN=0.19:0.25 OUT=out/footing/p1_prince_v18d_tubes.npz python
scripts/footing/vtl_blend.py`, rendered as v18c but `TUBES=out/footing/p1_prince_v18d_tubes.npz
BANK_FORCE=0.44:0.62:0.175,0.62:0.73:0.82:0.86` (-> out/footing/p18e.npy), then
`python scripts/footing/morning.py reference/archive/morning18.wav out/footing/bun_fixN.npy out/footing/p18c.npy out/footing/p18e.npy`.

Numbers (advisory), v18c -> v18e: tone error "ã" 3.5 -> **2.8**, "ũ" 5.5 -> **5.1**, the rest unchanged, mean 4.7 -> **4.5**
dB; the "ũ"'s 4-8 kHz now his (-56..-63 dB, his -53..-61; v18c -60..-74); the m's release jump (2-8 kHz, murmur -
vowel) -8 -> **-16** dB (his -21; it had shrunk because the "ũ" after it was too dark); first n's release F1 / F2 / F3
rms 87 / 133 / 306 -> 79 / 126 / 295 Hz; into the last n F2 / F3 rms 278 / 664 -> 233 / 576; recogniser "nanamuːni",
no "l". Still wrong in the "ũ": F1 483 Hz (his 372), 0.5-1 kHz 7-12 dB too strong (open problem 38).

Anatomy audit: no change (a VocalTractLab shape inside its ranges; which of his own cycles play).

**Sealed predictions (~35 %):**
- Piece 4 vs piece 3: "-mu-" a little clearer, the m a little more separate from the "u" (a firmer release); "Na-"
  a touch more open. ~50 % you hear it.
- The n's: still L to your ear (~65 %); if one moves toward N, the m.


## morning18_nose.wav (2026-12-08 morning: the nose's length with v18e; your call, open problem 36)
Pieces (RMS-matched, 0.6 s gaps): 1. his clip | 2. **v18e** (nose B', 1.9 cm) | 3. v18e with the nose 1.6 cm |
4. v18e with the nose 1.3 cm (the baseline nose's own length). Everything else identical (v18e's mouths were fitted
with the 1.9 cm nose, which favours piece 2 a little).
Why: the m's weak hum (its 2nd tone ~8 dB under his; 0.5-1 kHz 4-9 dB short through the whole m) and the last n's
dull colour are the nose's length; no mouth shape, throat, velum or voice fixes them. A shorter nose fixes both and
costs the first two n's (their 1-2 kHz comes up). morning13_nose asked this with v16; this is the same question with
the newest version.
Made by: rendered as v18e with `NOSE=models/candidates/night_nose_n1_isth035_len16.json` / `..._len13.json`, then
`python scripts/footing/morning.py reference/archive/morning18_nose.wav out/footing/p18e.npy out/footing/p18e_len16.npy out/footing/p18e_len13.npy`
(piece 1 is his clip, added by morning.py).

Numbers (advisory), 1.9 / 1.6 / 1.3 cm: mean tone error **4.5** / 4.7 / 5.1 dB; first n 3.9 / 4.5 / 5.2, second n 6.1 /
6.6 / 7.4, m 4.1 / **3.9** / 4.8, the r into the m 5.5 / **5.1** / 5.3, last n 3.4 / **3.3** / 4.1; the m's hum share /
centre 60 % / 742 Hz, 58 / 773, 55 / 822 (his 64 / 733); last n's bright share / centre 1.4 % / 687 Hz, 2.2 / 739,
2.8 / 830 (his 3.4 / 919); bands re the 1st tone at 1-2 kHz (minus his) first n +3 / +8 / +11, m +5 / +9 / +13;
recogniser: 1.9 cm "nanamuːni"; 1.6 and 1.3 cm "nanarmuːni" (it hears his "r" before the m), no "l" in any.

Anatomy audit: 1.9 cm is x1.46 the baseline nose (beyond +-15 %, needs your OK, §5); 1.6 cm x1.23 (also beyond);
1.3 cm is the baseline's own.

**Sealed predictions (~35 %):**
- Piece 4 (1.3 cm): the m and the last n hum more (fuller, more "mmm"), the first "Na-" more nasal/buzzy. Piece 3 in
  between. Piece 2 the cleanest first n.
- Which is most him: piece 3 (~40 %), piece 2 (~35 %), piece 4 (~25 %).

## splice3.wav (2026-12-08 morning: splice1/splice2 again, with VTL Prince v18d; diagnostic only)
The same five pieces as splice1, with v18d (v18c + the wide-search "ã"; out/footing/p18d.npy: mean tone error 4.6 dB)
as "ours": `OUTWAV=reference/archive/splice3.wav python scripts/footing/splice.py out/footing/p18d.npy`.
1. his clip | 2. his clip with v18d's murmurs | 3. v18d with his murmurs | 4. v18d with his murmurs + his 40 ms after
each release | 5. his clip with v18d's murmurs + v18d's 40 ms after each release.
Why: since splice2 (v12) the murmurs moved a lot (re-shaped n's, his cycles in step, the m's voice) and the movements
into and out of them were retimed to his. If v18d still says L, this says where: in the murmurs (2 L), or in the
vowels around them (2 N and 3 L), or in the 40 ms after each release (4 N, 5 L).
**Sealed predictions (~45 %):** 2: N (the murmurs are now within a few dB of his everywhere but the second n's 2nd
tone). 3: closer to N than v18d alone. 4: N. 5: N, maybe a softer first n. If 2 is L, the murmurs still carry it and
the tone/band measures are missing what your ear hears in them: the next thing to find.

## day1.wav (2026-12-08 day: VTL Prince v19e against the current mouth; a candidate, not adopted)
Pieces (RMS-matched, 0.6 s gaps; every piece cut at 0.03-1.00 s, so his final "s" is not in his piece either):
1. his clip | 2. our current mouth (baseline, trial_fixN) | 3. **VTL Prince v19e**.

Why: v18e (morning18, unheard) carried faults no per-sound number showed, found today by looking at the whole
phrase's spectrogram (NIGHT_LOG 19:25, open problem 39): its last n was closed by the lips (an m), with a pop where
the lips opened before the tongue let go; the first n leaked twice inside its closure (a double release on "Na");
the velum clicked shut into the "ee"; the voice's last cycle was cut (a click). v19e removes all of them, and its m
is now closed by the lips alone (the corrected wide search).
Made by: `SPEAKER=models/candidates/prince_vtl_r.speaker python
scripts/footing/vtl_blend.py` on v17's tubes with `PJSON=models/candidates/capacity_vtl_n1_cma_noseBp.json KEY=n1
WIN=0.06:0.14 RAMP=0.015`, then `capacity_vtl_n3_cma_noseBp_tip.json KEY=n3 WIN=0.742:0.78 RAMP=0.012`, then
`capacity_vtl_n2_cma_noseBp.json KEY=n2 WIN=0.312:0.365 RAMP=0.012 PARAMS=HX,HY,JX,JA,TCX,TCY,TTX,TTY,TBX,TBY,TRX,TRY,TS1,TS2,TS3`,
then `capacity_vtl_i_cma_v18.json KEY=i WIN=0.83:0.95 RAMP=0.02 LDMIN=0`, then `capacity_vtl_a_cma_v18.json KEY=a
WIN=0.19:0.25 RAMP=0.015 LDMIN=0` (KEEPSEAL on throughout), `vel_ease.py VELMOD=0.800:0.845`, then
`capacity_vtl_m_cma_noseBp_lips.json KEY=m WIN=0.515:0.60 RAMP=0.012` (-> out/footing/p1_prince_v19e_tubes.npz);
rendered `SHAPES=vtl PHYS=neutral BUNSIZE=0.8 SRCNOTCH=6500:3:-22,12800:3:-12 VELA=0.155:0.30:0.15,0.375:0.47:0.15,0.61:0.73:0.2
NOSE=models/candidates/night_nose_n1_isth035.json BANK_TRIM_MS=20 BANK_LOCK=1 BANK_FORCE=0.44:0.62:0.175,0.62:0.73:0.82:0.86
CYCLE_END=1` (-> out/footing/p19e.npy), then `python scripts/footing/morning.py reference/archive/day1.wav
out/footing/bun_fixN.npy out/footing/p19e.npy`.

Numbers (advisory), current mouth -> v19e: tone error n 8.6 -> 3.9, ã 4.7 -> 2.8, n 13.3 -> 6.3, ar 9.7 -> 4.8, r 6.2
-> 5.5, m 5.3 -> 3.7, ũ 6.5 -> 5.1, n 8.3 -> 4.0, ee 6.9 -> 4.8, mean **7.7 -> 4.6** dB; the review's "l" band
(0.7-1.7 kHz over his, re each murmur's hum, L_REVIEW section 3) +13 / -9 / +8 / +13 -> **+2 / +2 / +1 / +1** dB; the
"a"'s 3rd resonance width 157 -> 756 Hz (his 820); F2 at the first n's release off his 606 -> 129 Hz rms; release
jumps (2-8 kHz, murmur - vowel) n -27 / -28 / m -12 / n -2 -> -23 / -14 / -18 / -32 (his -16 / -7 / -21 / -28);
clicks (stripes.py) none above his clip's size outside a closure or release; every closure continuous
(seal_check.py); recogniser "nanamuːni" (his "nanʌmunis"; the "s" is cut from every piece here).
Still wrong: the second n (6.3 dB: his is bright above 3 kHz, ours 9 dB dark at 4-8 kHz, its 2nd tone too strong);
the "ũ"'s 2nd tone 10 dB too strong (open problem 38: set by the nose/throat, no tongue shape fixes it, now confirmed
with the phrase's own voice); the m's hum 2nd tone (open problem 36: the nose's length).

Anatomy audit: VTL Prince is VocalTractLab's human 3D mouth shrunk x0.6 (not your bun mouth: your call); its shapes
inside VocalTractLab's ranges; nose B' (1.9 cm, x1.46 the baseline's: beyond +-15 %, needs your OK, §5); the
velum's closing into the "ee" eased (timing only); the tongue tip held to the ridge through blends (articulation).
Not post-processing, but you should know: the 6.5/12.8 kHz dips are a filter on the airflow before the mouth,
standing in for the piriform fossae (not built as tubes); his head's baffle filter is on every render (the baseline
too).

**Sealed predictions (written 19:34, before you hear it):**
- Piece 3 vs piece 2: a clear step toward piece 1 (~70 %): the n's and the m darker and hummier, "-nee" with a clean
  start, the vowels steadier.
- At least one n or the m heard as N/M rather than L (~45 %): most likely the last n ("-nis") or the m; least likely
  the second n ("-nar").
- Something in piece 3 sounds synthetic/"through a window" (the nose's recesses) (~40 %).

**Da Boss's verdict (12-09): a tradeoff.** "This is good, but also more impersonal ... it is a better impression of
HOW he said it, but due to us using a template human mouth, it sounds more like a human doing an impression of a
small child/animal voice ... it sounds more like what he said, but it sounds less like the way he said it."
Predictions: a clear step toward his clip, partly right (the words); "something synthetic" (40 %) right, but as a
human quality, not the nose's window. Nothing adopted.

## day1_nose.wav (2026-12-08 day: the nose's length, with v19e; your call, open problem 36)
Pieces: 1. his clip | 2. v19e (nose B', 1.9 cm) | 3. v19e with the nose 1.6 cm (everything else identical; the
mouths were fitted with 1.9 cm). Numbers 1.9 / 1.6 cm: mean 4.6 / 4.7 dB; n 3.9 / 4.5, n 6.3 / 6.9, m 3.7 / **3.2**, r
5.5 / 5.1, last n 4.0 / 4.2. Corrected capacity sums (best mouth per nasal) 29.1 / 32.7. Made by: as v19e with
`NOSE=models/candidates/night_nose_n1_isth035_len16.json` (-> out/footing/p19e_len16.npy), then
`python scripts/footing/morning.py reference/archive/day1_nose.wav out/footing/p19e.npy out/footing/p19e_len16.npy`.
Anatomy audit: 1.6 cm is x1.23 the baseline's (beyond +-15 %).
**Sealed predictions:** piece 3's m hums more, its "Na-" a little more nasal; which is more him: piece 2 (~50 %).

## day1_fixes.wav (2026-12-08 day: last night's best v18e against v19e; diagnostic)
Pieces: 1. his clip | 2. v18e (morning18) | 3. v19e. The difference is the faults above: listen at "Na" (the double
release), "-nee" (the pop and the click after it) and the very end. Made by: `python scripts/footing/morning.py
reference/archive/day1_fixes.wav out/footing/p18e.npy out/footing/p19e.npy`.
**Sealed predictions:** piece 3 cleaner at "-nee" (~60 % you hear a difference there); elsewhere alike (~70 %).

## onemouth1.wav (2026-12-22 evening: the one-mouth game's first sounds, while round 1 plays on the test fake; diagnostic, nothing adopted)
Pieces (0.6 s of silence between):
1. his clip, whole;
2. his ũ in its word (his clip 0.56-0.78 s);
3. **the test mouth** round 1 is being played on (not him: the template's bun-sized anatomy with drawn walls, nose and
   microphone tilt, a ũ shape near the template's, test folds 1.2x larger and pushed 1.3x harder), saying the ũ as
   one breath with his real folds (the 64-point r5 folds), steady. Its pitch follows his ũ's seven frames (255.6 to
   267.9 Hz), held for 0.35 s before the first and after the last;
4. the same mouth with unsteadiness: the jet's turbulent push at 0.3 of its dynamic pressure (to 0.5 kHz) and breath
   noise at -30 dB;
5. the game's first survivor on the fake (candidate 12: a 9.8 cm tube, its own folds and shape; misfit 126 against
   the bound 147), steady. Its folds keep going at their push but do not start by themselves there, so its breath
   starts 30 % firmer, easing back over about 40 ms.
Each of 3-5 at his ũ's loudness (one gain each); the whole file one gain to fit. Nothing else is done to any sound:
the breath rises over 20 ms and falls over 40 ms in the lungs, the folds start and stop by themselves, the tube
(windpipe and airway tree, nose, head, the microphone's tilt) makes the sound. Nothing from his clip is in 3-5.
Made by: `python scripts/onemouth/step8_listen1.py`.

**Sealed predictions (written 21:59 UTC, before you hear it):**
- None of 3-5 sounds like him (~80 %): they are the test mouth and a mouth fitted to it, not to his clip.
- Piece 3 is heard as an "oo"/hum-like vowel (~70 %), and as straight and machine-like, a held tone (~70 %).
- Piece 3 has the squeak (~55 %): the squeak's cause on record is folds without fast irregularity (straight tones).
- Piece 4 against 3: a difference heard at all (~45 %); if heard, a little rougher or breathier, a little more alive.
- Piece 5 against 3: alike (~70 %); they fit the same ũ within its error bars.
- The pitch's rise at about 0.35 s into 3-5 is heard as a step (~50 %).

**Da Boss's verdict (12-22): "All of those predictions are true."** So: none of 3-5 sounds like him; piece 3 is an
"oo"/hum, straight and machine-like, and has the squeak; a difference between 3 and 4 is heard; 3 and 5 alike; the
pitch's rise heard as a step. (The step is the render's own: his ũ's seven frames held flat before and after.) Not
yet asked: whether piece 4, the unsteady one, still has the squeak. Nothing adopted.
**Da Boss on piece 4 (12-22): "It's not a squeak. It's just tones. Like, the unsteadiness and breathiness just
sounds like an extra layer of artificial sounds on top of the existing layer."**
Checked after (no listening): the test mouth's folds do close every cycle (the flow reaches 0), but the flow pulse is
wide and rounded (its mean 63 % of its peak), close to a pure tone. With the push added the flow's shape is the
same (83.8 against 83.6 at the peak): the push rides on top of the cycle rather than changing it. No cause claimed.

## onemouth2.wav (2026-12-22 evening: what makes the mouth "just tones"? an isolating test; diagnostic, nothing adopted)
Three pieces, each as long as his ũ (0.12 s), 0.5 s of silence between; the three played twice:
1. his ũ as it is (his clip 0.61-0.73 s);
2. **his ũ made perfectly regular:** one of his own cycles (0.6701-0.6738 s, from one closing to the next by Step 1's
   marks, 179 samples) repeated 32 times, so nothing changes from cycle to cycle. Its pitch is that cycle's, 268 Hz,
   flat (his ũ rises 256 → 268 Hz). His background inside that cycle repeats with it;
3. the test mouth's ũ (piece 3 of onemouth1: his real folds, steady), along his ũ's own timing and pitch.
Each cut at the zero crossing nearest its ends, at his ũ's loudness (one gain each). His clip is used here only as a
test, never in the mouth. Made by: `python scripts/onemouth/step8_listen2.py`.
What it isolates: 1 against 2 differ only in whether the cycles vary (and 2's flat pitch); 2 against 3 differ in the
shape of each cycle (the folds' puff and the tube), both perfectly regular or nearly.

**Sealed predictions (written 22:11 UTC, before you hear it):**
- A difference between 1 and 2 heard at all (~65 %); 0.12 s is short.
- Piece 2 heard as "tones", more like 3 than like 1 (~45 %). If so, the regularity is the main part of "just tones",
  and the cure must be in how each cycle differs, not in noise added on top.
- Piece 3 still sounds less like him than piece 2 does (~75 %): beyond regularity, each of its cycles is shaped
  unlike his (the test mouth is not fitted to him, and its folds' puff is wide and rounded).
- At least one of these comparisons "too short to tell" (~35 %).

**Da Boss's verdict (12-22): "The second is so, so much better and more organic sounding. Not completely but better
enough that I can confidently say that the only Uncanny thing about it is how perfectly regular it is- the other one
is very bad and tonally."** Predictions: a difference between 1 and 2 heard, right (the regularity is uncanny);
piece 2 heard as "tones", wrong: it is organic, so the regularity is NOT the main part of "just tones"; piece 3 less
like him than 2, right; "too short to tell", wrong. So "just tones" is in the shape of each cycle (the folds' puff and
the tube), not in its cycle-to-cycle variation; the variation is a second, smaller thing (the uncanny regularity).
Measured after (no listening; `out/onemouth/onemouth2_cycles.npz`): on the yardstick the test mouth is far from his ũ,
misfit 5886 against the bound 147: its 0-1 kHz 5.7 dB weak, 1-2 kHz **15.8 dB too strong**, 2-4 kHz 10.3 dB too
strong, 4-8 kHz 5.0 dB (his bars there: 0.7 / 1.9 / 4.0 / 4.1 dB). By harmonic, from the 6th (1.6 kHz) to the 10th the
test mouth is 21-29 dB too strong: his ũ has almost nothing above 2 kHz (-33 dB of its energy), the test mouth -15 dB.
One cycle's peak over its RMS: his 1.77, the test mouth's 2.77. The test mouth was never fitted to his clip; a mouth
that survives his ũ must be within the bars there. No cause claimed: onemouth3 tests it.

## onemouth3.wav (2026-12-22 evening: is "just tones" in each cycle's levels or in its timing? isolating; diagnostic)
Four pieces, each one cycle repeated 32 times (0.12 s, 268 Hz, all equally regular), 0.5 s of silence between; the
four played twice:
- A. his cycle (onemouth2's piece 2);
- B. his cycle's harmonic levels with the test mouth's timing within the cycle (its harmonics' phases);
- C. the test mouth's harmonic levels with his cycle's timing;
- D. the test mouth's cycle (where it says the same instant of his ũ, 0.67 s; 180 samples against his 179).
Each cycle's exact Fourier series (89 harmonics, to 24 kHz), harmonic k swapped as a whole: its level from one, its
phase from the other. Each at his ũ's loudness. Diagnostic signals only: none of it is the mouth; his clip only as a
test. Made by: `python scripts/onemouth/step8_listen3.py` (after step8_listen2.py). Peak over RMS: A 1.77, B 1.86,
C 2.34, D 2.78.
What it isolates: A against B and C against D differ only in timing; A against C and B against D only in levels. The
yardstick (and so the game) measures the levels, not the timing.

**Sealed predictions (written 22:15 UTC, before you hear it):**
- B heard as organic, like A (~70 %), and C heard as tonal, like D (~70 %): the levels carry "just tones", which the
  game measures, and a mouth that survives his ũ cannot have them.
- C a little less tonal than D, or B a little less organic than A: a small timing part heard (~40 %).
- B heard as tonal (the timing the main part, which the game does not measure) (~20 %).

**Da Boss's verdict (12-22): "B still sounds way better. It's not perfect but it actually sounds like an organic
being could have made it, unlike the pure tones of C and D."** Predictions: B organic like A, right; C tonal like D,
right; a small timing part heard, not clearly (B "not perfect", as A was "not completely": the regularity); B tonal,
wrong. So **"just tones" is carried by each cycle's harmonic levels** (the test mouth's 1-4 kHz, 10-16 dB too
strong), not by the timing within the cycle. The yardstick, and so the game, measures exactly those levels; a mouth
that survives his ũ must be within his bars there (1.9 dB at 1-2 kHz, 4.0 at 2-4 kHz). What is left uncanny in B is
the perfect regularity (onemouth2).

**Da Boss's verdict (12-22): "A is the best. B still sounds way better than C and D. It's not perfect but it actually
sounds like an organic being could have made it, unlike the pure tones of C and D."** Predictions: B organic and C
tonal, right; a small timing part heard (A better than B), right; B tonal, wrong. So: **the cycle's levels carry
"just tones"** (what the yardstick and the game measure); the timing within each cycle is a smaller part (A over B,
not measured by the game); the regularity a further part (onemouth2). Nothing adopted.

## onemouth4.wav (2026-12-23 night: the best mouth so far on his clip's ũ, round 1 wave 1 at 40 of 256; diagnostic, nothing adopted)
Round 1 plays his ũ only (0.61-0.73 s of his clip); the rest of the clip comes in rounds 2-8. The best so far is
candidate 18 (an 8.87 cm tube, its own folds and ũ shape; misfit 402 against the bound 147: **eliminated, not a
survivor**; no mouth has survived his clip yet). Its folds continue as they settled in the game's search (this render's
misfit 401.9, the game's 402.0), steady: no unsteadiness fitted (that is done for survivors only). Its main miss: his
4th harmonic (~1.07 kHz), which it makes ~5 dB too strong (most of the misfit at 1-2 kHz).
Pieces (0.6 s of silence between): 1. his ũ in its word (0.56-0.78 s); 2. his ũ (0.61-0.73 s); 3. candidate 18's ũ
along his ũ's own timing and pitch, as long as piece 2; 4. = 2; 5. = 3; 6. candidate 18's ũ as one breath (from rest,
its pitch along his ũ's frames, held 0.35 s before and after). Each of 3, 5, 6 at his ũ's loudness (one gain each);
nothing else done to any sound; nothing from his clip in 3, 5, 6. Measured: energy above 2 kHz, his ũ -34.5 dB,
candidate 18 -31.2 dB (onemouth1-3's test mouth -14.7 dB). Made by: `python scripts/onemouth/step8_listen4.py 18`.

**Sealed predictions (written 23:14 UTC, before you hear it):**
- Piece 3 much closer to his ũ (piece 2) than onemouth1-3's test mouth was (~75 %): its levels are fitted to his
  clip (misfit 402, the test mouth's 5886), dark like his.
- Piece 3 still heard as not quite him, a little brighter or "hummier" around 1 kHz (~55 %).
- Piece 6 (longer) heard as steady and machine-like, "tones" (~65 %): it has no unsteadiness, and the remaining part
  of "just tones" (the timing within each cycle) is not measured by the game.
- An "oo"-like vowel in 3 and 6 (~80 %).

**Da Boss's verdict (12-23): "Honestly? it is starting to sound like... higher definition? Like, it's still tones, but
the tones are higher definition compared to before, like it's slowly becoming less of a tone and more of an actual
textured bnuy mouth sound."** Predictions: much closer than the test mouth, right; still not quite him, right (the
1 kHz part not named); the longer breath still "tones", right; "oo"-like, not said. Nothing adopted: candidate 18 is
eliminated (402 against 147).

## onemouth5.wav (2026-12-25 morning: the ABX on the climb's first ũ pass, mouth 35; WORKPLAN 8.3; nothing adopted)
Mouth 35 of round 1 (a 10.17 cm tube; its own folds, shape and four movements across the ũ, refined).
- **How it passed:** the check code passed it at 113.2 against the bound of 147.3, and Da Boss counted that ("Count
  it"). Its steady misfit is 164.5, over the line. The pass came from its unsteadiness's own spread raising 74 bars.
- **Its unsteadiness**, as its checks chose it, is push turbulence at 1.0 of the jet's pressure, to 0.5 kHz:
  - jitter 1.79 % (his 0.23 %), shimmer 0.79 dB (his 0.15).
  - This render is seed 5, the first of its level renders.

**Pieces** (0.6 s of silence between, 1.2 s between sections):
1. A, his clip.
2. B, his clip with mouth 35's ũ in place of his:
   - his 0.61-0.73 s is replaced, cut at the upward zero crossings nearest both ends;
   - the mouth's ũ is 116.4 ms against his 117.9 ms;
   - the ũ is as the mouth made it, with no room, no background and one gain to his ũ's loudness.
3. X1 to X6, each A or B (the key is below).
4. His ũ in its word (0.56-0.78 s), then the same with mouth 35's ũ in place.
5. His ũ alone; mouth 35's ũ alone, with its unsteadiness; mouth 35's ũ alone, steady.
6. The timing within a cycle (8.3, as in onemouth3):
   - his cycle at the middle of his ũ, repeated 32 times;
   - his cycle's harmonic levels with mouth 35's timing within the cycle (its steady cycle at the same instant), 32
     times.

Nothing else is done to any sound. His clip is used only as the test.

**Measured before the file was made:**
- Energy above 2 kHz: his ũ −33.9 dB; mouth 35 −32.6 dB with its unsteadiness, −31.4 dB steady. (Candidate 18 in
  onemouth4 was −31.2 dB.)
- The cycle timing against his:
  - after the best shift, the correlation with his own cycle is 0.984 (onemouth3's test mouth: 0.969);
  - peak over RMS is 1.75 (his 1.77; the test mouth 1.86).

Made by:
- `python scripts/onemouth/step8_listen5.py measure`
- then `python scripts/onemouth/step8_listen5.py make`

**Sealed predictions (written 05:52 UTC, before the file is made):**
- He picks X right in at least 5 of the 6 (~70 %): its steady misfit is over the line, and its unsteadiness is 8× his
  jitter.
- Mouth 35's ũ is heard as rougher than his: gravelly, hoarse or buzzy (~60 %).
- Its tone colour is heard as closer to his than onemouth4's candidate 18 (~65 %): the misfit is 164.5 against 402,
  and it is about as dark.
- The joins are heard: a click, or the room's background stopping for the 0.12 s (~50 %).
- Its steady ũ alone is still heard as "tones", but higher definition than onemouth4 (~55 %).
- The two timing pieces are heard as alike (~65 %).
- No squeak (~75 %).
- Overall, it does not turn out well: he hears B's ũ as not him (~65 %). By Da Boss's rule, a match is then required,
  and mouth 35 is re-judged by it.

Answer key (blind for him; written here before he listens): X1 = B, X2 = B, X3 = A, X4 = A, X5 = B, X6 = A.

### onemouth5_part5.wav (Da Boss 12-25, "may I hear 5 again?")
onemouth5's section 5, cut from that file sample for sample at the same scale, then played twice (1.2 s apart):
his ũ alone; mouth 35's ũ alone, with its unsteadiness; mouth 35's ũ alone, steady. Nothing new, so it has no new
predictions (onemouth5's still hold). Made by `python scripts/onemouth/step8_listen5.py part5`.

**Da Boss's verdict (12-25): "It sounds rough and tonally, but it is leaps and bounds better than all the previous
iterations of this project. The tones are getting richer, more bnuy, and are slowly forming into a shape that is
reminiscent of a little bun."**

The predictions against it:
- Picks X right in 5 of 6: not answered (no picks given).
- Rougher than his: **right** ("rough"). This is the unsteadiness its checks chose, 8× his jitter.
- Tone colour closer than onemouth4's candidate 18: **right**, and more than predicted: "leaps and bounds better than
  all the previous iterations".
- The joins heard: not said.
- The steady ũ still "tones", but higher definition: **right** in substance ("tonally", "the tones are getting richer").
- The timing pieces alike: not said.
- No squeak: not said (no squeak named).
- Overall not him: **right** in part. Rough and tonal, but "reminiscent of a little bun".

Nothing adopted. The climb waits for his go.


## mold_pilot_u.wav (2027-01-01): the mold's pilot on his ũ

The mold (docs/MOLD_PLAN.md, docs/MOLD_AUDIT.md), poured once on his ũ; the record is docs/MOLD_PILOT.md. In order,
0.6 s apart: his ũ (his clip 0.56-0.78 s); A, the nearest mouth the mold's rounds made; B, the mold's first pour;
C, its pour with the 8-12 kHz band measured too; D, D7 (the old method's best ũ mouth). Each is the box alone, at
the engine's full settings, as one breath (its first shape held 0.35 s before, its last 0.2 s after). Nothing of
his clip is in them, and there is no processing (only each piece's level, set to his ũ's). A sings at 350 Hz (his
268); B at 281, C at 293, D at 267. Made by `MOLD_HIGH=1 python scripts/onemouth/mold_listen.py final`. Kept: the
first pour alone (`mold_pilot_u_v1.wav`) and the second (`mold_pilot_u_v2.wav`), each with two more of the gel's
mouths and D7.

The predictions (sealed in docs/MOLD_PILOT.md before it was made):
- A at 2.1-3.0 bars, the nearest of the four: held (2.53, by 0.02 over B).
- D's 8-12 kHz the brightest by over 15 dB: held (by 23 dB).
- At least one of A, B, C more like him than D (60 %), and none of them no longer tonal (80 %): for Da Boss's ear.

**Da Boss's verdict: not yet heard.**

## mold2_fake_buns.wav (2027-01-01, the second pilot's practice sounds)

What the gel practices on: his ũ first (from his clip, for reference), then three of round 1's held-back fake buns.
Each is a random mouth from the whole box, rendered by the physics and heard through his recording chain (room,
mic, background, codec), exactly as the gel hears it. Each piece is his ũ's length (0.12 s), set to the same
loudness, with half a second between. The three were not chosen: the first readable sound of the first three
held-back batches. Fake 1 voices at 259 Hz (his 268), fake 2 at 189 Hz, fake 3 at 296 Hz. They are not attempts at
him; they show the box's range. After training, the gel is asked for their mouths, which are known.

**Da Boss's verdict: not asked for (an illustration).**

## mold2_nearest_so_far.wav (2027-01-01, 22:48 UTC, during round 1)

Da Boss: *"may I hear the closest one so far."* His ũ first (his clip 0.56-0.78 s), then the nearest of round 1's
first 2,196 readable practice sounds. Nothing was searched or fitted: the sounds are random mouths from the whole
box; this only ranks the ones already made on the judging yardstick. The yardstick is his texture measures in the full
bars and his tonal measures, both hearings averaged.
- It is 2.0 bars off in texture and 2.5 in tone. The median practice sound is 12 bars off.
- It sings at about 350 Hz (his 268).
- It is rendered at level 3 as one breath, like the first pilot's listening files: nothing of his clip in it, no
  processing (only its level set to his ũ's).
- It is not the mold's answer. The gel has not been trained yet, and his ũ has not been poured in.
Made by `scripts/onemouth/mold2_nearest.py`.

**Da Boss's verdict: not yet heard.**

## mold2_fakebun_answers.wav (2027-01-02, 02:13 UTC, the proof heard)

Da Boss: *"I meant, the closest one to the fake bun."* For each of the three fake buns in `mold2_fake_buns.wav`:
- the fake;
- the new gel's answer (gv1, the new eyes);
- the old kind's answer (go1).

About the pieces:
- An answer is the gel's most likely mouth given the fake's sound, rendered the same way as the fake (level 2, the
  same seeds, through his chain).
- The fold shape is not in the gels, so the answers carry D7's; the fakes have their own.
- Each piece is set to the same loudness, with half a second between.

**The sealed predictions (docs/MOLD_PILOT2.md, 01:07):**
1. gv1 nearer its fake than go1 in texture for 2 of 3: failed. Nearer on fake 3 (6 against 16 bars), farther on
   fake 1 (53 against 9), fake 2's texture unreadable.
2. gv1's pitch within 5 % for 2 of 3: failed. Fake 3 within 0.3 %, fake 1 off by 7 %, fake 2 by 27 %.
3. gv1's spectrum within 3 dB RMS for 2 of 3: failed. 9-11 dB off; go1's 9-16.
4. For Da Boss's ear: is gv1 closer to its fake than go1?

**Da Boss's verdict: not yet heard.**
