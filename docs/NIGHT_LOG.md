# Night log, 2026-12-08 (times UTC; continuous work while Da Boss sleeps)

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
- 07:00 UTC:
  - VTL Prince v3 (scripts/footing/vtl_prince.py): the tongue tip starts later and moves faster (its time constant
    is 8 ms, against VocalTractLab's 12), with closures still on his labels (0.06/0.30/0.73, releases
    0.157/0.377/0.796). His "u" now lands on his: F2 1326 against his 1319 (it was 2058). Vowels in context miss by
    2.39 semitones on average (bun now 2.19).
  - How much the 2-8 kHz rises at each release (re the vowel 60 ms later): his first n -15 dB, second -8, last -30.
    Ours (now): -27, -27, -1. VTL Prince v3: -12, -18, +2. So our LAST n has no high-frequency jump at all: its
    murmur is as bright as the "ee" up there. Our first two n's have a bigger jump than his. The high-frequency
    murmur story only covers the last n ("-nis" heard as "-lis"). Candidate only (rule 5).
  - The bun's anatomy alone (capacity_bun.py on all his vowels) beats the current fitted shapes in the
    frequency-domain model for the "a", "ar", "r" and "u" (e.g. "r" 2.0 dB against 9.5). The "ee"s want rounded lips
    again (open problem 15). Built as bun_anat_mouth.json, but its poses don't carry over into the engine (vowels miss
    by 2.93 semitones there; the n's are brighter, +21 dB). So I'm refitting the poses in the engine itself
    (engine_bun.py, held sounds, ~0.3 s per try).
- 07:15 UTC:
  - **Bun rebuild: a structural failure, reported rather than fitted around (rules 1, 9).** With no bends, the bun's
    9 articulators fitted in the engine itself (engine_bun.py) can't make his n (19.6 dB off) or his m (17.8). In
    context its murmurs are 29-35 dB too bright at 4-8 kHz and its vowels miss by 2.95 semitones. Why: the bun
    anatomy's tube is 0.3-0.8 cm² wide everywhere (2.5-3.5 cm³ in all). VocalTractLab's human mouth shrunk to his
    size is 1.9-2.7 cm² at its widest (7-11 cm³) and makes his vowels and n's far better. The old fitter's 3.2 cm²
    throats (open problem 14) were it reaching for that width. Proposal for Da Boss (rule 9): his mouth's
    cross-sections at human proportions for his size, logged as a departure for the ability it serves. Not adopted.
  - VocalTractLab's own full synthesizer at his pitch has the brightest murmurs of all (2-8 kHz 18-40 dB over his)
    and no 2-8 kHz jump at its releases. If Da Boss heard footing1's piece 3 as N, the murmur highs are not the L.
  - **A mechanism for his murmurs: his long soft palate.** His first n has a valley at 0.8-1.8 kHz and a peak at
    ~2.3 kHz; his last n is dark at 2-4 kHz. That is the textbook pattern of the closed mouth behind the tongue acting
    as a side chamber. For the first n's valley to sit that low, the way into the mouth behind the velum must be
    narrow, like a rabbit's soft palate dropping onto the tongue (the bun model's "soft palate" control). On VTL
    Prince's held n's, narrowing the 4 sections in front of the velum to x0.3 brings out his ~2.2 kHz peak (first n
    7.6 -> 6.8 dB, second 13.2 -> 10.2, m 8.4 -> 7.2). In context the first n's 2-4 kHz goes from 13 dB under his to
    2 over, and the second n's from 25 under to 12 under. Now fitting it jointly with the nose (one setting, in step
    with the velum's opening), 3 starts in parallel.
- 07:20 UTC: **morning1.wav built** (reference/archive/README.md has the pieces and sealed predictions).
  - VTL Prince v4 = v3 + the fitted rabbit nose and soft palate (out/footing/nose_fit3_2.json, copied to
    models/candidates/night_nose_fit3.json).
  - Each murmur's 4-8 kHz excess drops from +23-27 dB to +2-5. The last n's jump into the "ee" is -18 dB (his -28,
    v3 +2), the m's -10 (his -21, v3 +6). Vowels 2.08 semitones, the best so far.
  - Joint fit (3 starts in parallel): start 0 fits better (held n's 5.8/9.3/5.4/4.4 dB) but its lining x0.12 and
    nostril x0.10 break the rule-2 limits. I used start 2 (6.7/12.2/4.8/4.1), whose lining x0.62 and nostril x1.07
    are inside them.
  - Still open: the first n and the m are 10-12 dB over his at 1-2 kHz, and the second n is 14-16 dB too dark below
    4 kHz. His second n is bright, with a strong ~2.15 kHz peak.

- 07:25 UTC:
  - morning1_held.wav: VTL Prince v4's held hum is the closest to his so far. mmm 60 % hum / 3.7 % bright / centre
    511 Hz (his m 64 / 1.0 / 498); nnn 49 / 5.4 / 597 (his n's 45-53 / 1.9-3.4 / 526-682). v3 without the nose was
    13-16 % bright.
  - Overall balance (share of loudness, phrase-1 voiced sounds), 4-8 kHz: his 5.3 %, current 8.0 %, v3 13.9 %,
    v4 9.9 %. VTL Prince's vowels are brighter up there than his (open problem 6).
  - The bun with the rabbit nose and soft palate (engine_bun.py): the m becomes possible (17.8 -> 5.6 dB at its own
    width, 2.8 at x2, 3.7 at x3). The n stays out of reach (13.3 / 11.9 / 11.6 dB); its tongue sits at its limits.
    The full x3 bun is fitting now.
  - His second n behaves like a tip that doesn't fully seal: a 0.04 cm² gap brings the held n from 12.2 to 5.6 dB. In
    context its 0.5-4 kHz comes right, but 4-8 kHz goes +20-25 dB over his (the gap lets the mouth's highs out), the
    very thing suspected of the L. Kept as a probe (prince_v5_*), not in the listening files. Open problem 27.
- **07:30** The widened bun (x3 cross-sections, no bends, rabbit nose + soft palate, every sound fitted in the
  engine) rendered in context as bun_w3. Its m is the closest murmur to his we've made (bands +1 +6 +1 +4 dB, release
  jump -26 vs his -21); its first n is the worst (1-2 kHz +14, 4-8 kHz +9); the last n's jump is half of his. Vowels
  2.40 st (v4 2.08). 4-8 kHz share 10.0 % (his 5.3). Put in **morning2.wav** next to v4, predictions sealed.
- **07:38** Smaller probes on VTL Prince v4 (numbers advisory; none heard):
  - New tool `scripts/footing/tones_ctx.py`: each voiced sound's tones in context vs his targets. Mean error: current
    7.7 dB, current + nose 8.1, v4 8.0, bun_w3 8.1. Weak spots: everyone's second n (12-13), v4's ɹ (13.8), bun_w3's
    ũ (13.6).
  - **His ã and hummy u are nasalised** (PRINCE_IDENTITY), but VocalTractLab's vowels shut the velum. Holding it a
    little open (render_footing `VELA=`; ã and ɐ˞ 0.15, ũ 0.4) brings ã 5.0 -> 4.2, ũ 6.3 -> 5.4, ɐ˞ 8.9 -> 8.2 dB;
    the murmurs don't change. Kept as prince_vn4 (v4 + nasalised vowels).
  - Tube losses x1.5 / x2 (inside the cap): the 4-8 kHz brightness drops only 1 dB. Not the cause.
  - Soft palate sealing the mouth off (a rabbit at rest; held, fitted nose): his m a little closer (4.8 -> 3.4 dB),
    the first n worse (6.7 -> 12-13). Not pursued.
  - The phoneme recogniser hears every n of our CURRENT mouth as n (0.93-0.98), and Da Boss hears L. It can't see
    what he hears; not used to judge the L (rule 6).
- **07:41 Finding: every voiced sound of his has a deep notch at 5.5-7.5 kHz** (20-25 dB under its neighbours; a
  second one near 12-13 kHz in his ã). His fricative, his t bursts and the silence don't have it, so it isn't the
  recording: it's on the voice's path. None of our renders has it: our vowels are 14-22 dB too strong there. That is
  most of our "4-8 kHz share" excess (ours 10 %, his 5.3 %) and probably the extra hiss of open problem 6. His
  recovered buzz is flat up there (its tones were recovered only to ~5 kHz; above that its brightness comes from the
  sharp corner where the flow is cut at zero), so the "his fossae are already in his buzz" note (models/his_spaces.json)
  holds only below ~5 kHz. Candidates: the piriform fossae beside his larynx (rabbits have them: their food channels),
  or his folds' real closing shape. First fossa probes (VocalTractLab's human fossa shrunk x0.6: 1.8 cm, 0.43 cm³) put
  a notch near 6.5 kHz but narrower than his; a size scan is running. Open problem 28.
- **07:46** The fossa size scan (12 sizes): one fossa takes the vowels' 3.5-9.5 kHz error only from 13.5 to 11.2
  dB (2.0 cm, 0.43 cm³); his notch is broader and deeper than one engine fossa makes. A fixed dip on the voice's
  path (6.5 kHz -22 dB, 12.8 kHz -12 dB; render_footing `SRCNOTCH=`, standing in for lossy fossae) brings it to 8.4,
  and the whole phrase's band balance to his (4-8 kHz 4.8 % vs his 5.3; v4 9.9). With the old nose, the murmurs'
  4-8 kHz excess stays (+17-22): the rabbit nose fit wasn't compensating for the voice; both are needed.
  - His second n with a gap under the tongue tip, on the notched voice: 0.08 cm² brings it 13.4 -> 6.0 dB (bands
    within 3-6 dB below 4 kHz). Remaining: a 4.4 kHz resonance through the gap that his doesn't have (not noise:
    identical with the engine's noise off).
  - **morning3.wav**: his | current | VTL Prince v5 (v4 + nasalised vowels + the notch) | v5 + the gap. Predictions
    sealed in reference/archive/README.md.
- **08:00** More probes on VTL Prince (numbers advisory, none heard):
  - **His ɹ**: VocalTractLab has no shape for it; fitted one to his ɹ's resonances (vtl_r.py) and blended it in
    (vtl_blend.py; its gesture model ignores unknown shapes). Tone error 12.0 -> 6.8 dB, vowel resonances 1.79 st
    (best yet), but the recogniser hears it as "l" (0.94-0.97). Kept out of the main line.
  - **The first n's 1-2 kHz excess** isn't the tongue body behind the tip (20 positions: never under +10.6 dB), the
    velum's opening, or the throat's length (rabbit larynx up in the nasopharynx). His first n is 9 dB darker there
    than his own last n, ours are alike. Lead: our voice is pooled by pitch, so his first n gets mid-phrase cycles,
    not his softer phrase-onset ones.
  - **Tip-only n** (tongue body and jaw held at the next vowel; open problems 12, 17): F2 after the first n goes from
    falling 3.2 -> 2.2 kHz to rising 1.84 -> 2.14 (his flat 2.24), but the murmur gets +37 dB at 1-2 kHz (a big mouth
    cavity behind the tip rings). VocalTractLab's raised body keeps the murmur dark; his tongue must drop fast at the
    release. Rejected.
  - **The recogniser hears an "l" in VTL Prince just before the last n** (v4 0.92, v5 0.43): the tip approaches
    slowly with the mouth open. A faster tip (time constant 5 ms) removes it: v6 is heard "nanamuːnii", no l at all
    (his "nanʌmuni"). The unsealed second n becomes "l" (0.49) with the faster tip, so it's out too.
  - **morning4.wav**: his | current | **v6** (the headline file).
- **08:12** Capacity test with VocalTractLab's whole mouth free (17 parameters, inside its ranges, closure kept;
  `scripts/footing/capacity_vtl_n.py`, held murmur in the engine with the night's nose). Best error, start -> best:
  - m: 4.7 -> **3.0 dB** (bands within 1 dB of his): the tongue body and jaw higher, a smaller space behind the lips.
    In context (blended over his m, `vtl_blend.py PJSON=`): 5.4 -> 4.0 dB, no "l" heard. Candidate v7.
  - last n: 3.9 -> 3.7 dB (already close).
  - **first n: 7.4 -> 7.1, nothing moved**; its 1-2 kHz stays +10.5 dB. No VocalTractLab mouth fixes it with this
    nose: the cause is the nose or the voice, not the mouth's shape.
  - **second n: 14.4 -> 11.3**, still 9-14 dB too dark below 4 kHz with the mouth sealed: consistent with his
    second n not fully sealing (open problem 27).
  - Next: a nose fitted to the first n alone (running), to see whether one nose can't serve all four murmurs.
- **08:20** One nose can't serve all four murmurs: the night's nose re-fitted to **his first n alone** gets it
  (held 7.4 -> 4.4 dB, its 1-2 kHz +11 -> +1). An isolating swap (`nose_swap.py`: v6's nose with one part of the
  new one at a time) shows no single part does it; it's the passage profile, its length and the soft palate together.
  With the new nose, the m's mouth re-fitted (whole VocalTractLab mouth, capacity_vtl_n.py `NOSEJ=`): 7.4 -> 3.2
  dB; the last n stays 4.2. So one nose plus each sound's own mouth reaches his first n, m and last n (4.4, 3.2,
  4.2 held). The second n doesn't (with v6's nose, sealed or not: 9.8 at best with a 0.15 cm² gap, still 14 dB dark at
  2-4 kHz; with the new nose: 6.8 sealed, see 08:27).
  - Re-tried the tongue-tip-only first n with the new nose (its soft palate might have shut off the cavity behind
    the tip): no. F2 after the release becomes his (half the body held: 2.23 kHz flat, his 2.24), but the murmur gets
    +13 to +22 dB, and a narrower soft palate makes it worse (the cavity behind the tip rings through it).
  - **v8** = v6 + the first-n nose + the m re-shaped for it. In context: first n 6.8 -> 4.6 dB (1-2 kHz +12 -> +7),
    m 5.4 -> 4.0, last n 4.6 -> 4.1, second n 14.2 -> 15.0; F2 after the first n 3.22 -> 2.84 kHz. Recogniser
    "nadamuːnii": the darker second n is heard as a d.
  - **morning5.wav**: his | v6 | v8 (an A/B of the nose). Predictions sealed in reference/archive/README.md.
- **08:27** **All four of his nasals reachable by one model.** With the first-n nose, a sealed VocalTractLab mouth
  makes his second n too (capacity: 13.8 -> 6.8 dB; with v6's nose nothing got under 9.8, even unsealed): the
  tongue body back with its blade and sides up (already heading for the r-coloured "ar"), the jaw a bit more open,
  the tip sealed. A nose alone with the mouth sealed off (soft palate x0.001) doesn't make it (13.3): it's the mouth.
  Held: first n 4.4, second n 6.8, m 3.2, last n 4.2 dB.
  - **v9** = v8 + that second-n shape. In context: second n 15.0 -> 7.9 dB (bands -15/-20/-26 -> -1/+0/-8 re his),
    mean tone error 7.6 -> **6.8** (current 7.7, v6 7.9): the best of any version. Recogniser "nanamuːnii", every n
    an n, no l. Tip-only second n (body at the next vowel) tried first: 13.8 -> 11.3 held, much less.
  - **morning6.wav**: his | current | v6 | **v9**, the new headline. Predictions sealed.
- **08:32** **Every n of ours ended in a stop.** VocalTractLab's velic gestures (its human phoneme-to-gesture
  timing) shut the velum 20-30 ms before the tongue tip or lips let go: first n shut at 0.14, released 0.157;
  second n 0.36 / 0.382; the m and the last n half shut at the release. So our n's ended with nose and mouth both
  closed (the 2-4 kHz falls to -71 dB over the n's last 30 ms; his stays at -43..-49 right to the release).
  VTL Prince moved the tongue tip to his labels last night but never the velum. `vtl_velum.py` holds the velum's
  motor parameters at the murmur's widest until each release, then back over 25 ms. On v9 ("v9v"): first n's release
  jump -38 -> -25 dB (his -16), its last 30 ms 2-4 kHz -71 -> -55..-62; tone error unchanged except the second n 7.9
  -> 8.8 (its fitted shape assumed the old velum; re-fitting). Kept as a candidate; not yet in a listening file.
  - Vowels: `capacity_vtl_n.py` now fits vowels too (a, ar, u, i: no closure, the velum held as the renders'
    VELA); running for all four with the new nose.
- **08:41** Vowels fitted with the new nose (`capacity_vtl_n.py LABS=a,ar,u,i`): "ee" 8.7 -> **2.2 dB** held (lips
  forward, jaw a bit more open, blade up), "ar" 7.1 -> 6.0 (larynx up, tongue body down and back), "a" 5.9 -> 4.7
  held but worse in context (3.4 -> 5.6, left out), "ũ" no move.
  - Velum timing: held fully open through each release, the recogniser hears the first two n's as **"m"** (the
    nasal resonance hides the n's falling F2 at the release; F2 then rises from ~1.8 kHz, the m's pattern). Closing
    15 ms before the release (half shut at it) keeps "n" and still fixes the n's end (first n's release jump -38 ->
    -25 dB, his -16). The second n re-fitted for it: no better shape (7.8 -> 7.5 held, nothing moved).
  - **v10** = v9 + that velum timing + the fitted "ar" and "ee": mean tone error in context **6.1 dB** (v9 6.8,
    current 7.7), "ee" 9.2 -> 2.9, "ar" 8.1 -> 6.8, second n 7.9 -> 8.8. Recogniser "nanamuːnii", no l.
  - **morning7.wav**: his | current | v9 | v10. Predictions sealed.
- **08:59** His ɹ: the capacity test finds a shape that matches it held (13.5 -> 5.6 dB; in context 12.2 -> 5.6,
  better than the current mouth's 6.2), but the recogniser hears every such shape as **"l"** (0.83-0.93), even with
  the tongue tip held where it was, and even 30 % of the way there (0.61). His "ɹ" resonances (408/1817/4448 Hz, the
  third high) are an l's pattern, not an r's (an r's third resonance is low); in his clip it is short enough to
  melt into the vowel (the recogniser hears "nanʌmuni", no consonant there). Left as v10's smooth transition.
  - The "ũ" fitted with a looser pull (LAM 0.1, 4 starts): 5.9 -> 4.9 held, 7.7 -> 6.7 in context, no l; the m's
    release jump -2 -> -5 (his -21); vowel resonances 2.82 -> 2.36 st. v11 = v10 + this "ũ" (not in a file yet).
  - No clicks in any version (>4 kHz bursts: none; his clip one).
  - **morning7_held.wav**: the Hummy Bnuy H1 test for v10: held mmm 62/28/9/0.9 % (his m 64/27/8/1.0), nnn
    52/31/15/1.7 % (his first n 53/28/16/3.2). Every band within 3 points of his.
- **09:05** Joint nose re-fit (all four murmurs, with v11's fitted mouths, from the first-n nose): held 4.4 / 6.5 /
  3.7 / 3.7 dB vs 4.4 / 6.8 / 3.2 / 4.2: no real gain, and its lining (x0.14) and nostril (x4.4) go outside the caps.
  Rejected; the first-n nose stays. (Open problem 31, the m's weak 2nd tone: not fixed by it, 3.7 dB.)
  - The capacity test can now also ask an n to release into his F2 (`RELF2=`: VocalTractLab's own transfer function
    of the shape with the tip and velum at the vowel's; it reads 2647 Hz for v11's first n, the audio 2603-2639).
    Weight 3: 2647 -> 2512 Hz at no murmur cost (4.8 -> 4.7 dB; the jaw a bit more open). Trying harder.
- **09:13** First n asked to release into his F2 (`RELF2=2270`): held, weight 10 gets 2647 -> 2324 Hz for 5.3 dB
  (jaw higher, tongue body back, blade up); in context the release moves 5-8 ms late and the murmur gets brighter
  (+3.9 -> +7-8), F2 at 0.165 unchanged (2621). Rejected: the release F2 is in the dynamics, not the n's shape.
  - **morning8.wav**: his | current | **v11** (v10 + the fitted "ũ"): the night's best in one file, the new
    headline. Current -> v11: mean tone error 7.7 -> 6.0 dB, murmur excess +13/-9/+8/+13 -> +4/+1/+4/+2, the last
    n's release jump -2 -> -26 dB (his -28: the current mouth's last n runs straight into the "ee", as an l does).
- **09:22** Open problem 31 (the m's weak 2nd tone): it isn't his buzz. In context v11's 2nd tone is too strong in
  some sounds and too weak in others at the same pitch. An m fitted with the 2nd tone weighted (`TW=1,4,4`) raises
  it (held -9.8 -> -5.5 dB; held mmm H1-H2 12.9 -> 9.2, his 3.4), but the m in context gets worse (4.0 -> 4.9): not
  adopted (fitting around, rule 9). Logged.
- **09:24** **The held tests had no head.** Every held test tonight (nose fits, capacity tests) skipped the head
  filter and the voice-path dip that the phrase render applies. The head lifts 2-4 kHz 3-5 dB relative to a 220 Hz
  first tone, so the fits aimed a few dB dark in the mid-highs (that's part of why the m and first n came out +5..+7
  at 1-4 kHz in the phrase but ~+1 held). And the vowel fits never looked above 4 kHz: v11's "ee" lost 12 dB of its
  top octave (8-12 kHz -54.6 dB re its lows; his -37.6), the "ar" 8, the "ũ" 6: Da Boss's "through a wall" of 12-03.
  Now `HEAD=1` (engine_nose.py: the same head and dip as the render) and `BANDS5=1` (+ 8-12 kHz).
  - Re-fitted with them: "ee" and "ar" keep his top octave (in the phrase: "ee" -26.6 / -37.7 dB at 4-8 / 8-12 kHz,
    his -23.0 / -37.6; "ar" -26.5 / -34.8, his -28.6 / -34.8). The "ũ" can't do better without losing its top: v12
    keeps VocalTractLab's. The first-n nose re-fitted: 4.8 -> 4.6 only, lining x0.11 (outside the cap): kept as is.
  - **v12** = v9 + the velum closing at each release + these "ar" and "ee": mean tone error 6.6 dB (v11 6.0,
    current 7.7), 8-12 kHz share 2.0 % (his 2.3, v11 1.3). **morning9.wav**: his | current | v11 | v12.
- **09:33** The nasals re-checked with the head (`HEAD=1`, nose B, v12's tubes):
  - The held first n now agrees with the phrase (1-2 kHz +6.6, 2-4 kHz -8.6 dB vs his; in the phrase +7 / -8),
    so the held test is now a fair stand-in. Its mouth is being fitted with the head.
  - Second n: 7.2 -> 7.1 dB, nothing moves. Its mouth is already the best a sealed VocalTractLab shape can do.
  - m: 3.7 -> 3.7 dB (2-4 kHz +4.9 -> +1.8 but its weak 2nd tone weaker still, -9.6 -> -12.5): no gain, not used.
  - New measure `rise.py` (release abruptness: an n's spectrum jumps at the release, an l's glides). His 1-2 / 2-4 kHz
    rise: n1 +41/+17, n2 +18/+14, m +10/+14, n3 +0/+26. v12: +35/+27, +15/+29, +13/**-3**, +6/+30 (current
    mouth +23/+30, +23/+35, +3/+9, +4/+7). v12's one big miss is the m: no 2-4 kHz rise into the "ũ".
  - That is the "ũ": in the phrase it is 6-12 dB too dark at 2-8 kHz and 6-8 dB too strong at 0.5-1 kHz (his "ũ" is
    as bright at 4-8 kHz as his "ã"). Re-fitted with the head, top octave and the velum half as open (0.2 instead
    of the renders' 0.4): held 4-8 kHz -9.9 -> -3.4 dB, in the phrase tone error 7.7 -> 7.0, 4-8 kHz +5 dB, the m's
    release jump -2 -> -6 dB (his -21). Still 6 dB dark at 4-8 kHz and its 2nd tone 9-10 dB too strong (held
    -1.8 vs his -9.3): probing whether any shape can make that.
- **09:40** Results:
  - First n's mouth fitted with the head: worse (tones 4.8 -> 5.5, 1-2 kHz +6.6 -> +8.4; it drops the jaw). Its
    1-2 kHz excess is not the mouth's shape. Held tone by tone, ours has one narrow dip at 1.4 kHz where his has a
    wide valley from 0.8 to 2 kHz (his 3rd tone 11 dB under ours, his 1.9 kHz 12 dB under), and a deep dip at
    3-3.9 kHz that he lacks. Left as is (open problem 24).
  - "ũ" with its 2nd tone weighted (`TW=1,4,2`, a probe: can any shape make it?): held 5.7 -> 5.3 dB, 2nd tone
    -1.8 -> -4.8 (his -9.3), 4-8 kHz -9.9 -> -1.5. In the phrase 7.4 (the plain re-fit 7.0) and its 1-2 kHz 10 dB
    too dark. Not used: the plain re-fit is better in the phrase.
  - The m re-fitted with the head, in the phrase: 4.0 -> **3.4** dB, bands -1/+5/+7/-3 -> -3/+3/+4/-1 vs his, the
    release jump -2 -> -8 (his -21), the 1-2 kHz rise +10 (his +10). Held it looked like no gain (3.7 -> 3.7):
    the phrase is the judge of a fit, not the held number.
  - **v13 (candidate)** = v12 + the "ũ" re-fitted with the head and the velum at 0.2 + the m re-fitted with the
    head: mean tone error 6.4 dB (v12 6.6, current 7.7); recogniser "nanamuːnii", no "l"; band balance as v12.
    Commands in reference/archive/README.md when it goes into a file.
  - Second n held tone by tone: ours has its 2nd and 4th tones 8 and 14 dB too strong and his broad 1.9-2.6 kHz
    peak only narrowly (2.4-2.6 kHz 10-12 dB weak). Sealed fits don't move; a fit from random starts with a gap
    allowed is running.
- **09:41** **morning10.wav** (his | current | v12 | v13: the "-mu-" A/B) and **splice2.wav** (splice1's murmur swaps
  with v12: is the L still in the murmurs?) made, predictions sealed, sent.
- **09:50** **VTL Prince's second n had the lips shut as well as the tongue** since v9 (open problem 32): its fitted
  mouth closed them. With the tongue sealed it makes no difference to the murmur (held 7.2 dB with them shut or
  open), so the fit never cared. Opened (the fitted shape with VocalTractLab's own lip opening for that n,
  models/candidates/capacity_vtl_n2_lipsopen.json, blended over v13 with `LDMIN=0`): **v13b**, identical numbers
  (6.4 dB; only the release's steepest 2-4 kHz rise 39 -> 33 dB/10 ms, his 15). Kept: a real n, same sound.
  Not re-sent (morning10's v13 measures the same).
  - Re-fitting the second n from VocalTractLab's own n with the lips held open: VocalTractLab's sealed n there is
    13.0 dB off (every band 13-18 dB dark); the fit opens a 0.057 cm² leak (5.7 dB, but 4-8 kHz +15). Not used.
    Fits allowing only a small leak (0.01, 0.025 cm²) from v13b are running.
    Result: no move (7.0 dB, sealed). A 0.09 cm² leak gets the tones (5.6) but +11 dB at 4-8 kHz: a nasal
    approximant, i.e. an l-like sound. Rejected. The second n stays v13b's.
- **09:52** **The Hummy Bnuy numbers** (ROADMAP's H table; new `humshare.py`: loudness share under 500 Hz / over
  4 kHz / loudness centre, per murmur in the phrase):

  | | first n | second n | m | last n |
  |---|---|---|---|---|
  | his | 55 % / 3.1 % / 944 Hz | 40 / 2.3 / 1157 | 64 / 1.0 / 733 | 49 / 3.4 / 919 |
  | current mouth | 49 / 4.8 / 1029 | 51 / 10.5 / 1409 | 53 / 4.8 / 930 | 38 / 13.9 / 1595 |
  | v13b | 61 / 0.6 / 632 | 49 / 0.0 / 795 | 63 / 0.9 / 713 | 54 / 4.8 / 849 |

  The current mouth's murmurs leak 2-6x his bright part (the roadmap's "turbulent, muffled L"); v13b's are at or
  under his everywhere but the last n (4.8 vs 3.4 %), and its m is his (63 vs 64 % hum, centre 713 vs 733 Hz). The
  first two n's are now a little darker than his (centres 632/795 vs 944/1157 Hz; his bright part may be partly his
  recording's noise floor, which sits there). Also: each murmur's level re the vowel after it (0.5-4 kHz) his -12 /
  -15 / -23 / -7 dB, v13b -14 / -11 / -27 / -7, current -12 / -24 / -16 / +1 (the current last n is as bright as
  the "ee" after it, as an l is).
- **09:54** morning10_held.wav (Hummy Bnuy H1 for v13b): the held mmm's loudness bands are his to a point (65 / 27 /
  7 / 1.0 %, his 64 / 27 / 8 / 1.0), but its 2nd tone weaker still (H1-H2 15.4 dB, his 3.4).
  - Is the m's weak 2nd tone the soft palate's narrowing (the closed mouth behind it a resonator)? No: held m's 2nd
    tone -12.4..-13.2 dB at every narrowing from x0.19 to x1. Hypothesis dropped.
  - But with the head counted, the n's want the soft palate less narrow: x0.35 (fit3's value) instead of nose B's
    x0.19 gives held first n 4.8 -> 4.0 dB (1-2 kHz +6.7 -> +3.0, 2-4 kHz -8.6 -> -4.0), second n 7.2 -> 6.9 (2-4 kHz
    -7.1 -> -1.1); the last n the same; the m worse (3.7 -> 5.7: its mouth was fitted at x0.19). In the phrase (v13b's
    mouths, nose B with x0.35, models/candidates/night_nose_n1_isth035.json): first n 4.6 -> **3.9**, second n 8.8
    -> **7.5**, "ũ" 7.0 -> 6.8, m 3.4 -> 4.9, ɹ 12.2 -> 12.6; first n bands +7/-8 -> +3/-4 at 1-2/2-4 kHz. The m's
    mouth is being re-fitted for it, and m fits with its 2nd tone weighted (head counted) are running.
- **09:59** Results and **v14**:
  - m fitted with its 2nd tone weighted and the head counted (`TW=1,3,2` / `1,4,4`, soft palate x0.19): 2nd tone
    -12.4 -> -8.6 / -6.1 dB (his -3.1) but tones 3.7 -> 4.3 / 4.4 and the tongue moves a lot (TBX -1.3, TBY +0.8 /
    +2.2). Not used (rule 9: fitting around a model that can't make it plainly).
  - m re-fitted for the x0.35 soft palate: held 5.7 -> 3.9 dB (bands within 1.4 dB of his). Second n re-fitted
    for it: 6.9, nothing moves.
  - **v14** = v13b + soft palate x0.35 (models/candidates/night_nose_n1_isth035.json) + that m. In the phrase: mean
    tone error **6.2** dB (v13 6.4, current 7.7): first n 3.9, second n 7.5, m 3.4, "ũ" 6.8; first n bands +3/-4 at
    1-2/2-4 kHz (v13 +7/-8); vowel resonances 2.73 semitones off (v12 2.93); recogniser "nanamuːnii", no "l".
    Held (morning11_held): mmm 66 / 26 / 7 / 1.0 %, centre 438 Hz, H1-H2 14.2 dB (his 64 / 27 / 8 / 1.0, 498 Hz, 3.4).
  - **morning11.wav** (his | current | v13b | v14) and **morning11_held.wav**: made, predictions sealed, sent.
- **10:06** Probes on v14 (none adopted):
  - "ũ" re-fitted for the x0.35 soft palate: in the phrase 6.8 -> 7.7. "ar": no move. Kept v14's.
  - **Real folds** (render_folds.py, now with `TUBES`, `NOSE`, `VELA`): v14's mouth with the calibrated self-
    oscillating folds voices all through the phrase, but it is 10-20 dB too bright everywhere (vowels 2-4 kHz -20
    vs his -33; first n 1-2 kHz -53 vs his -73): the folds' source falls off far less steeply than his buzz. A
    diagnostic, as on 12-08.
  - **The first n's first 20-30 ms are wrong in the phrase** but its held shape at those instants is right: at
    0.06-0.08 s ours has 1-2 kHz 14 dB over his and his ~2.3 kHz peak 20 dB under (from 0.09 s on it matches).
    Not the shape (held at 0.055-0.11 s: identical), not the damping (tube losses x2: same onset). Part of it is
    his recovered voice's cycle-to-cycle variation (each cycle averaged with 15 neighbours instead of 3: the
    onset's 1-2 kHz excess 4-5 dB less; you approved 3, so not changed). Open.
  - **Tube losses x2** (the cap): vowel resonances 2.73 -> 2.36 semitones off his (the "ũ"'s F2 1892 -> 1394 Hz, his
    1319), mean tone error the same (6.2), second n worse (7.5 -> 8.2). A candidate for open problem 10 (our
    resonances too sharp); not adopted on its own.
- **10:14** **Timing, matched to his clip** (new `rise.py`-style instants: the steepest 10-ms band change near
  each label):
  - Release instants (1-2 / 2-4 kHz): his n1 .158/.160, n2 .378/.383, m .607/.605, n3 .812/.810; v14 n3 .800/.802
    (10 ms early, and slow: the tip opened over 25 ms). Closures: his n2 .293, m **.485**, n3 .730; v14 n3 .742,
    m .520.
  - **His m starts 35 ms before its label**: his "ɹ" (0.47-0.52) is m from ~0.488 s (every band at his m murmur's
    levels), so his m murmur is ~120 ms; ours was a vowel until 0.518 (a 90 ms m). That's most of the "ɹ" error.
  - Between the "ũ" and the last n, v14's lips opened before the tip closed: a brief open vowel (0.5-1 kHz 15 dB
    over his at 0.72-0.73 s), like an "uh" in "mu-ni".
  - VocalTractLab's velum is still opening 30-50 ms into the second n, m and last n (his murmurs are steady from
    the closure).
  - **v15** = v14 with: the last n closing 10 ms earlier and releasing 10 ms later and faster (new
    `vtl_warp.py`), the "ũ"'s lips held through it (`vtl_blend.py PARAMS=LD,LP`), the m closing at 0.488 s, the
    velum open by each closure (`vtl_velum.py LEAD=0`). No shape changes. Mean tone error **6.0** (ɹ 12.6 -> 10.5),
    last n's bright share 5.2 -> 1.7 % (his 3.4), every release within 5 ms of his at 1-2 kHz (the m has no clear 2-4 kHz rise: dark ũ), recogniser "nanamuːni" (his
    "nanʌmuni"). Left: the m's first 30 ms are 15-20 dB dark at 1-2 kHz with the velum and mouth already in place
    (probably the "ɹ"'s voice pool, still used there); our closures into the second and last n are abrupt where his
    darken over ~20 ms.
  - **morning12.wav** (his | current | v14 | v15): made, predictions sealed.
- **10:24** **The m's dark start is his recovered voice, not the mouth.** From 0.505 to 0.60 s v15's mouth and
  velum don't move at all, yet its 1-2 kHz rises 15 dB. The render plays the 215 Hz pool's cycles forward then
  back, so the m's first 30 ms get the first cycles of his "ar" (1-2 kHz 39-47 dB under the 1st tone) and its end
  gets mid-"ã" ones (28-30 dB under). (The "ɹ" and m share that pool, so it was never "the ɹ's pool".)
  - Why those cycles are dark: `his_voice.py` recovered each sound with ONE stand-in mouth over the whole sound,
    so in each sound's first and last ~20 ms, where his mouth is still leaving or entering a nasal, the difference
    is left in the cycle. Every sound shows it (ã's first 5 cycles -39..-36 vs its middle -28; "ar"'s first 5
    -47..-39 vs -35). His 37 ms "ɹ" is all edge (and mostly his m).
  - New option `BANK_TRIM_MS` (`mouth_inverse.his_cycles_kept`, used by the render's bank and the held fits'
    voice): cycles within that many ms of either edge of a recovered sound are left out; a sound with nothing
    left is dropped. Unset = as before.
  - v15 with 15 / 20 / 25 ms: the m's first 30 ms at 1-2 kHz -66..-72 -> -56..-60 dB (his -52..-54), and steady
    through the murmur as his is; "ar" H2 -10 -> -3 (his -5); mean tone error 6.0 -> 5.4 / 5.6 / 5.8 ("ar" 7.2 ->
    6.4, "ɹ" 10.5 -> 6.5, "ũ" 6.8 -> 4.8) but the first n 3.9 -> 4.6 and the m 3.4 -> 5.4 (its H2 -9 -> -14, his
    -3). With the voice right, the m's weak H2 shows as the m's mouth (fitted on the old voice average). Second
    n's 2-4 kHz release rise +25 -> +15 (his +14); last n darker (centre 606 -> 531 Hz, his 919).
  - Caveat: dropping cycles changes which cycles land on every sound (the pool is played as a loop), so per-sound
    differences are partly that lottery.
  - Running: the m, first n and last n re-fitted (held, with his head) on the trimmed voice.
- **10:37** **His voice locked to the clip's clock; v16.**
  - Re-fits on the trimmed voice: the m 3.9 -> 3.6 dB with nothing moved, its H2 still -11.6 (his -3.1); last n
    4.2 -> 4.2. No VocalTractLab mouth gives the m his H2.
  - **What sets the nasals' H2** (held, one thing at a time): only the nose's length. At x0.7 of nose B's (= the
    baseline's own 1.3 cm; nose B is 1.9) every nasal's H2 matches his (m -5.0 vs -3.1, first n -16.9 vs -16.6,
    last n -17.4 vs -15.8), but the 1-2 kHz excess of the first n and the m comes back (+4 -> +13 dB). Velum,
    soft palate, lining, nostril: under 1 dB. So nose B's length bought the first n's dark 1-2 kHz with every
    murmur's H2. A decision for Da Boss (open problem 36).
  - The noise sources play no part in the 2-8 kHz sweep into the last n (identical with them off): it is the mouth's
    resonance as the tip comes up behind rounded lips.
  - New option `BANK_LOCK=1` (render_his.py): each instant plays his kept cycle recorded nearest it; in a gap the time
    is mirrored into the nearest clean stretch (cycles keep varying); jumps blend over 4 cycles. A first try that only
    started each sound at its moment (then played on) ran out of "ã" and into "ar" mid-vowel; dropped. Checked with a
    new debug log (`BANK_LOG=file.npy`: which recorded cycle plays when).
  - **v16** = v15's mouth + `BANK_TRIM_MS=20 BANK_LOCK=1`: mean tone error 5.8 (second n 7.5 -> 6.9, "ar" 7.2 ->
    4.9, "ee" 7.0 -> 6.3; m 3.4 -> 5.5); vowel resonances 2.78 -> **2.30** st ("ũ" F2 1892 -> 1307 Hz, his 1319);
    2-4 kHz share 12.0 -> 13.0 % (his 14.9); the m gets a 2-4 kHz release rise (+11, his +14, v15 +0); last n darker
    (bright 1.7 -> 0.7 %, his 3.4). The m's first 20 ms are still ~5 dB darker than the rest of it (the shape held
    at any instant from 0.505 s gives identical tones, pitch 214-221 Hz: something dynamic in the render; open).
  - **morning13.wav** (his | current | v15 | v16): made, predictions sealed.
- **10:39** **The nose's length, for your ear** (open problem 36). v16n = v16 with nose B' at the baseline nose's
  own length (1.3 cm; nose B is 1.9): m 5.5 -> 3.9 dB and its hum share / centre 64 % / 759 Hz (his 64 / 733), last
  n 4.1 -> 3.8, but the first n 4.5 -> 6.2 (1-2 kHz +6 -> +14 over his) and the second n 6.9 -> 8.2. Held, the first
  n's 1-2 kHz excess is the same with any of his three voice pools (+10..+17): its mouth and nose, not its voice.
  **morning13_nose.wav** (his | v16 | v16n): made, predictions sealed.
- **10:46** **The movements into and out of the n's** (splice1: your ear puts the N there). New
  `transitions.py` (F1-F3 every 5 ms around each closure and release, his vs ours):
  - First n's release: his F1 303 -> 695 Hz in 10 ms with F2 flat ~2290; ours opened over 25 ms (F1 494 at +10 ms,
    F2 ~2550 and F3 ~600 Hz high for 25 ms): a glide, the way an l opens. Tip opening compressed to ~12 ms (timing).
  - Into the second n: his F1 glides down from 0.275 s; ours snapped shut in 7 ms from a wide mouth. Closing
    stretched (same closure instant): F1 crosses 800 Hz at 0.290 s (his 0.291); 4-8 kHz now fades like his.
  - Into the last n: our F2 rose ~10 ms ahead of his; retimed (closure kept at 0.727 s). Our 2-8 kHz still sweeps
    up just before the seal where his fade (open problem 35, left).
  - After the second n, his "ar" has an r-coloured F3 (~3.2 kHz), ours ~4.1-4.7 kHz (the "ar" shape; not timing).
  - After the m, his F1 jumps to ~780 Hz within 10 ms; ours stays ~470. Wider lips (raises F2 instead) and the
    velum held open (no change) don't do it; may be the tracker losing his weak "ũ" F2. Left.
  - **v17** = v16 + the three retimings: transition errors F1/F2/F3 124/211/410 -> 87/133/303 Hz (first n),
    F1 198 -> 143 (second n), F2 375 -> 253 (last n); held colours unchanged (5.8 dB); no "l" heard.
    **morning14.wav** (his | current | v16 | v17): made, predictions sealed.
- **10:54** **His "ar" is r-coloured** (F3 3206 Hz; ours 4594). Capacity (rule 1, VocalTractLab's own transfer
  function, his size): yes, a bunched tongue with rounded lips and a lowered jaw gives F1/F2/F3 781/2010/3329
  (0.7 st off his). In the engine (nose, open velum for his nasal "ar") that shape's F1 falls to 589 (his 826)
  and the "ar"'s tones go 4.9 -> 6.1 dB; three-quarters of the way: F3 3920, tones 5.0, but F1 -60..-100 Hz and
  F2 no longer falls. Held fits with a new F3 term (`capacity_vtl_n.py F3T=3206`, `PJSTART=`) stay in their start
  basins (from v17: F3 4172; from the r shape: F3 3499, tones 5.7). Not a candidate yet: open problem 37.
- **11:02** Two capacity searches back, one timing probe:
  - His "ar" (CMA over VocalTractLab's whole range, held in the engine, F1 826 / F3 3206 Hz targets): from v17,
    tones 5.4 dB with F1/F2/F3 780/2019/3833; from the r shape, 5.5 dB with 800/1984/3685. No shape found that
    gives his F1 and his r-coloured F3 together inside the nose-coupled "ar". Open problem 37 stays open; the "ar"'s
    tones (4.9 in context) don't need it.
  - The velum already open 18 ms before each closure (`vtl_velum.py LEAD=0.018`): the vowels before the second and
    last n go 5-15 dB too dark at 0.5-4 kHz (his aren't nasalised that early); held colours unchanged (5.8).
    Rejected.
  - The m, measured every 5 ms: his lips close at ~0.488 s (so his "r" label, 0.47-0.52, is mostly m murmur; the
    "r"'s 10.8 dB is the m's start). Through the whole m ours is 8 dB too dark at 0.5-1 kHz (-42..-45 against
    -34..-37) and 10-15 dB too dark at 1-4 kHz over its first 40 ms. With the baseline nose's length (v16n) the
    0.5-1 kHz gap halves (-38).
  - First n with the baseline nose's length (CMA, two seeds): held 7.2 -> 4.4 dB, 1-2 kHz +13 -> +5. With nose B'
    the same search: 4.2 -> 3.8 dB, 1-2 kHz -0.3. So the short nose costs the first n ~0.6 dB at best. Now running
    the m (and then the second and last n) with both noses: which nose gives all four murmurs more (open problem 36).
- **11:16** **v18: three n's re-shaped by a wide search; the nose's length tested fairly.**
  - `nas_cma.py` (now in scripts/footing): CMA-ES over all 17 of VocalTractLab's tract parameters for each held
    nasal, both noses, two seeds. Best cost (tones dB), nose B' / baseline length: first n 6.1 (4.2) / 8.3 (4.6),
    second n 12.0 (7.1) / 16.7 (9.0), m 5.0 (3.9) / 4.5 (3.3; H2 -11.3 / -6.6, his -3.1), last n 4.9 (3.2) /
    5.0 (3.7). Nose B' is closer for the three n's, the short nose for the m (open problem 36, his call).
  - The first n's velum opening x0.25-x3 with the short nose: no help (x1 and above identical).
  - The second n's too-strong 2nd tone (+3.6 dB over H1, his -5.5) is set by its throat, not its mouth: the closed-
    off mouth's areas x0.5-x2 or its walls rigid/soft move H2 < 0.4 dB; the pharynx widened x4 gives -0.6, the m's
    throat -5.2, but H3 and 1-2 kHz then go 10-20 dB dark. Open problem 38.
  - The early m kept in the r's mouth shape for 30 ms: 1-2 kHz at the m's start closer (-60 vs his -56, v17 -69) but
    0.5-1 kHz darker; "r" 10.8 -> 11.3. Left out.
  - Found that `vtl_blend.py` regenerated every frame's tubes from the motor parameters, which undid part of v17's
    time warps (interpolated tubes, up to 0.45 cm² apart near the releases). Fixed: frames outside the window keep
    the input's tubes.
  - **v18** = v17 + the wide-search shapes for the first, last and second n (`vtl_blend.py`, windows inside each
    murmur): tone error first n 4.5 -> **3.9**, second n 6.9 -> **6.1**, last n 4.1 -> **3.4**, mean 5.8 -> **5.6**;
    last n's centre 596 -> 684 Hz (his 919); transitions, vowels (2.30 st) and the recogniser unchanged (no "l").
    The m's wide-search shape: held better, in the phrase worse (5.5 -> 6.0): left out.
    **morning15.wav** (his | current | v17 | v18): made, predictions sealed.
- **11:20** **The m's voice** (v18b). His m has no voice of its own in the bank, so since v16 it has borrowed the
  "ar"'s cycles (nearest in time). Only 9 of those survive the edge trim, and they are darker than the "ã"'s 20 (2nd /
  3rd / 5th tone -2.8 / -3.5 / -7.6 dB): likely still recovery error. New probe `BANK_FORCE=t0:t1:rec` (render_his.py,
  with BANK_LOCK): play the stretch recorded nearest clip time rec over t0-t1. The m voiced by the "ã"'s cycles: m
  5.5 -> **4.1** dB, its start 10.8 -> **7.7**, mean 5.6 -> **5.1**; hum share / centre 68 % / 646 Hz -> **60 / 742** (his
  64 / 733). The same for the second n: worse (6.1 -> 6.7 / 7.0); for the "ũ": no change. **v18b** = v18 + the m's
  voice from the "ã". **morning16.wav** (his | current | v18 | v18b): made, predictions sealed.
- **11:23** The nose's length again, in the phrase, with v18b's mouths (fitted for nose B'): mean tone error 1.9 cm
  (B') **5.1** / 1.6 cm 5.2 / 1.3 cm 5.6 dB. Shorter helps the m (4.1 -> 3.9 at 1.6) and the last n's colour (centre
  684 -> 741 -> 836 Hz, his 919; bright 1.4 -> 2.3 -> 2.9 %, his 3.4) but costs the first two n's (3.9 -> 4.5 -> 5.2;
  6.1 -> 6.6 -> 7.4). Nose B' stays (open problem 36 unchanged). Now: the wide search on the "ee" (F2 3664 Hz in
  context, his 3342; held 6.1 dB) and the "ũ" (2nd tone 9 dB too strong; held 5.6 dB).
- **11:28** **v18c**: the "ee" and the r's voice.
  - The "ũ"'s too-strong 2nd tone (held +0.3 dB re H1, his -9.3): the wide search can't fix it (5.6 -> 5.5 dB). With
    the velum shut its 2nd tone is his (-10.2) but its upper bands go 8-12 dB dark; any opening (x0.25 of the
    render's) brings H2 back to -1.5. So our nose coupling makes a strong pole near 500 Hz in the "ũ" as in the
    second n (open problem 38).
  - The "ee" (wide search, `nas_cma.py` now does vowels): held 6.1 -> 4.7 dB; in the phrase 6.3 -> **5.0**, F1 / F2
    413 / 3664 -> 332 / 3591 (his 362 / 3342); into it from the last n F1 / F2 rms 68 / 397 -> 56 / 314 Hz.
  - The voice: all of the "ar" voiced by the "ã"'s cycles makes the "ar" worse (4.9 -> 7.1) and the r better
    (7.7 -> 5.5); switching at the "ar"'s end (0.44 s) gets both (4.8, 5.5).
  - **v18c** = v18 + the "ee" + the "ã"'s cycles from 0.44 s: mean tone error **4.7** dB (n 3.9, ã 3.5, n 6.1, ar
    4.8, r 5.5, m 4.1, ũ 5.5, n 3.4, ee 5.0). **morning17.wav** (his | current | v18b | v18c): made, predictions sealed.
- **11:29** The "ũ"'s 2nd tone (held probe, `u_probe.py` in scratch; open problem 38): its F1 is high (491 Hz, his 372)
  so H2 sits on it. The larynx tube or pharynx x2 (H2 +0.3 -> -6.4 / -6.8 re H1, his -9.3), the velar constriction
  x0.5 (-5.1) or the velum shut (-10.2) all lower F1, and all take 1-2 kHz 7-12 dB too dark: with his F1 our upper
  formants are too weak (source or bandwidths). Left open. Running: the wide search on the "ã" and "ar" (v18c).
  This is plan step H2(f) too ("his buzz cycles used in the n's"): the m's borrowed cycles were the biggest single
  m error tonight (v18b).
- **11:34** The held hum and the 2nd tone (plan H1/H2), and **v18d**.
  - Held mmm / nnn from v18c (`hum_vtl.py`, the m on the "ã"'s cycles): hum / mid / upper / bright 66 / 26 / 7 / 0.9 %
    (his m 64 / 27 / 8 / 1.0), centre 446 Hz (his 498); H1-H2 14.3 dB (his 3.4). nnn H1-H2 24.1 (his 15.7-16.6).
  - Where the held m's lowest resonance is (impulse through the held m): 312 Hz with nose B' (354 with the short nose),
    a dip at 678 (822). His 2nd tone (440 Hz) wants it higher.
  - A smaller closed mouth (a rabbit's tongue fills his) barely moves it: the mouth behind the lips x0.15 -> H2 -10.1
    -> -7.4. Rejected. The throat does: narrowed x0.35 (sections 4-15) H2 -2.6 (his -3.1) but 1-4 kHz +7..+13 dB
    too bright. The second n wants the opposite (its VocalTractLab throat is 0.11-0.6 cm², the m's 0.9-2.0): our two
    murmurs' throats differ far more than his seem to. Open problem 38 updated; an anatomy question for later.
  - Wide search on the "ã" (held 4.3 -> 3.8) and "ar" (5.6 -> 5.3). In the phrase the "ã" 3.5 -> **2.8** (F1 / F3
    1224 / 3482 -> 1194 / 3585, his 1080 / 3724; first n's release F1 / F2 / F3 rms 87 / 133 / 306 -> 79 / 126 / 295;
    into the second n F3 237 -> 219); the "ar" 4.8 -> 5.8 (left out).
  - **v18d** = v18c + that "ã": mean tone error **4.6** dB. No listening file yet (one small step); the next file
    will carry it.
- **11:38** Tried and left out:
  - The second n with the m's tongue-root/hyoid settings (and the m with the second n's): each gets closer to his 2nd
    tone (n -> -4.1 dB re H1, his -5.5; m -> -4.9, his -3.1) and each gets worse overall (7.1 -> 8.0; 3.9 -> 7.1).
  - `BANK_FORCE` can now reach another pitch's pool (its cycles stretched to the period). The "ũ" voiced by the
    "ar"'s cycles measures better (5.5 -> 4.9), by the "ã"'s worse (6.2), by the late "ee"'s worse (8.0). Not adopted:
    a voice from another pitch would be hiding the "ũ"'s too-high F1 (open problem 38), fitting around the model
    (rule 9). The m's choice (v18b) stays: same pitch pool, and the "ar"'s 9 kept cycles are the suspect ones.
  - The "ũ"'s velum opening 0.05 / 0.1 / 0.3 (VTL units; v18 0.2): 5.8 / 5.7 / 5.6 dB, v18's 0.2 stays (5.5).
  - After the m's release his 0.5-1 kHz is 7-13 dB weaker than ours and his 2-4 kHz 7-10 dB stronger: the same
    high-F1 "ũ". (His formant track there jumps to ~780 Hz, and his weak F2 is lost by the tracker; the band levels
    are the more reliable comparison.)
- **11:39** splice3.wav made (v18d's murmurs swapped with his; diagnostic, predictions sealed). `edges.py` on v18d:
  every murmur's bands re its 1st tone within +-5 dB of his (the second n's 4-8 kHz -8); release jumps (2-8 kHz,
  murmur - vowel) first n -23 (his -16), second n -15 (-7), m **-8** (-21; v17 -17), last n -31 (-28). The m's jump
  shrank with v18b's brighter murmur, but its bands are his to +-5 dB: the "ũ" after it is 7-10 dB too dark at
  2-8 kHz, so there is too little to jump to. The "ũ" is the next thing: running the wide search with its 0.5-1 kHz
  excess and 4-8 kHz deficit weighted harder (`BW=4,2,4,4`, two step sizes).
- **11:44** The "ũ", capacity (rule 1): with its 0.5-1 kHz excess and 4-8 kHz deficit weighted x2 (`BW=4,2,4,4`, two
  step sizes, two seeds each), the best held "ũ" is 5.4-5.7 dB with bands re H1 [+4..+6, -5..-12, -2..-3, -3..-6]
  (0.5-1 / 1-2 / 2-4 / 4-8 kHz minus his): lowering the 0.5-1 kHz excess always costs 1-2 kHz. Less lip rounding
  (a rabbit can't round like a human): worse every way (5.6 -> 6.4-14.5). VocalTractLab's mouth with our nose can't
  make his "ũ" (open problem 38). Held, its 2-4 kHz is near his (-2.7); only in the phrase is it ~7 dB dark, so
  something in context differs (not yet found). Running: the second n with the m's throat held (and the m with
  the second n's), the rest re-searched: does one shared throat serve both?
- **11:48** **v18e** and the shared throat.
  - One throat for the second n and the m (each re-searched with the other's tongue root and hyoid fixed): second n
    6.6 dB held (its own 7.1) but H2 still +0.8 re H1 (his -5.5) and 2-8 kHz 4-10 dB dark; m 4.4 (own 3.9), H2 -9.8.
    Neither 2nd tone is reachable by any VocalTractLab shape with our nose (open problem 38 closed as a capacity
    result: a model question, for Da Boss).
  - Why the "ũ" is darker in the phrase than held: the held tests voice it with the pool's average; in the phrase
    the clock lock mirrored its long gap into the far end of the "ee" stretch, the phrase's last cycles (recorded
    0.90-0.96 s, where his voice tails off). `BANK_FORCE` takes an optional 4th field (the recorded time t0 maps to).
    Voiced from the "ee"'s middle (0.86 s on): "ũ" 5.5 -> **5.1**, its 4-8 kHz now his, the m's release jump -8 ->
    **-16** dB (his -21), into the last n F2 / F3 rms 278 / 664 -> 233 / 576 Hz.
  - **v18e** = v18d + that: mean tone error **4.5** dB. **morning18.wav** (his | current | v18c | v18e): made,
    predictions sealed.
- **11:51** The first n voiced from the "ee"'s middle (as the "ũ" in v18e): no gain (3.9 / 4.3), left as v18e.
  The m's 0.5-1 kHz is still 4-9 dB short through the whole m (its 2nd tone): the nose's length again. With v18e:
  1.9 / 1.6 / 1.3 cm, mean 4.5 / 4.7 / 5.1 dB; m 4.1 / 3.9 / 4.8; last n 3.4 / 3.3 / 4.1; first n 3.9 / 4.5 / 5.2; the
  recogniser hears his "r" before the m with the shorter noses ("nanarmuːni"). **morning18_nose.wav** (his | 1.9 |
  1.6 | 1.3 cm): made, predictions sealed. Your call (open problem 36).
- **19:04** (the session sat idle from ~11:56; resumed now.) The nose's length, fair test at 1.6 cm too (the best
  mouth per nasal, `nas_cma.py`, two seeds): held capacity sums 1.9 / 1.6 / 1.3 cm = **28.1 / 31.0 / 34.5** (first n
  6.1 / 8.1 / 8.3, second n 12.0 / 13.0 / 16.7, m 5.0 / **4.1** / 4.5, last n 4.9 / 5.9 / 5.0). 1.6 cm wins only the m.
  Nose B' (1.9 cm) stays the numbers' choice; the call is yours (morning18_nose.wav, open problem 36).
- **19:25** **Day: v18e had faults no number showed; v19e removes them.** Found by looking (a spectrogram of the
  whole phrase, his | current | v19a) and then measured:
  - **The last n was an m.** The wide search found the "tip" closure by section number; when the lips close, their
    sections slide into that range, so a lip closure passed. Every wide-search last n (all three noses) was closed by
    the lips with the tongue 0.10 cm2 open, and the nose-B' m was sealed by the tongue behind the lips (an n).
    `capacity_vtl_n.py` now uses VocalTractLab's articulator labels, and the other articulator must stay open. Re-run:
    last n with a real tongue seal, cost 5.64 (tones 4.3 dB; the m-like one 4.91); a real m 5.37. The nose-length
    sums, corrected: 1.9 / 1.6 / 1.3 cm = **29.1 / 32.7 / 38.1** (same verdict: B' overall, 1.6 cm only the m).
  - **A pop before "-nee"** (v18-v18e): those lips opened 13 ms before the tongue let go; the air behind them burst
    (2-8 kHz +25 dB at 0.788 s). Gone with a tongue-sealed last n.
  - **Flaps inside the first n** (v18-v19b): blending between two sealed tongue shapes passes through unsealed ones;
    the first n leaked at 0.052 and 0.147 s (8 ms before its real release: a double release on "Na"), the new last n
    at 0.788 s. `vtl_blend.py` keeps a seal the input has (the tip pressed up while the body moves); `seal_check.py`
    reports any reopening. All four closures now continuous.
  - **A click into the "ee"** (since v16): the velum slammed shut 20 ms after the last n's release (+27 dB at 1.5-3
    kHz, 0.823 s). Not the closing speed alone (eased on the same timing: still 19.5 dB): the nose was still ringing.
    Closed over 45 ms (`vel_ease.py`): gone; "ee" 5.0 -> 4.8 dB.
  - **A click at the voice's end** (1.035 s, also the current mouth): the last cycle of his buzz was cut mid-cycle.
    `CYCLE_END=1`: the folds finish the cycle. Gone. (`stripes.py` counts clicks: v19e has none above his clip's size
    outside a closure or release.)
  - The second n's lips (also shut by its wide-search shape) now follow the score (its tongue seals: no change to
    its murmur). A real-lip m (the corrected search) blended from 0.515 s: m 4.1 -> **3.7** dB, its 1-2 kHz excess
    +5 -> -2 dB, release jump -16 -> -18 (his -21); from 0.50 it cost his "r" (5.5 -> 6.3), from 0.515 nothing.
  - **v19e**: tones n 3.9, ã 2.8, n 6.3, ar 4.8, r 5.5, m **3.7**, ũ 5.1, n 4.0 (real tongue now; v18e's 3.4 was the
    m-like one), ee **4.8**; mean 4.6. Vowel resonances off his 1.89 st (v18e 2.32). The review's L-band measure
    (0.7-1.7 kHz over his, re each murmur's hum): +2 / +2 / +1 / +1 dB (current mouth +13 / -9 / +8 / +13).
    Recogniser: his "nanʌmunis", v19e "nanamuːni": everything but the final "s" (his ɕ; no render has one).
- **19:35** Tried and left out: the "ũ" re-searched as the phrase voices it (velum 0.2, not 0.4; the phrase's own
  airflow via `FLOWSEG`, not the pool's average): held it shows the phrase's fault (H2 -1.4 re H1, his -9.3), and the
  best shape reaches 6.1 dB with H2 still -2.7 (open problem 38 holds with the phrase's voice). The second n voiced
  by the "ã"'s cycles alone (it switches to the darker "ar" cycles at 0.335 s): 6.3 -> 6.8-7.0 dB, left as is. Looked
  at v19e's first half by eye: the releases are in his range (rise.py), the murmurs' lines above 3 kHz at his level
  but with no noise between harmonics (60-70 dB under the 1st tone). **day1.wav** (his | current | v19e),
  **day1_nose.wav** (v19e at 1.9 / 1.6 cm), **day1_fixes.wav** (v18e | v19e): made, predictions sealed. Stopping
  point: what is left needs your ear (the nose's length, the hum's 2nd tone, VTL Prince itself).
- **12-09 19:09** Da Boss pinned the two filters to come back to and make more natural: the airflow dips (the
  piriform fossae's stand-in, OPEN_PROBLEMS #40) and the head filter after the engine (#41). His take on the other
  questions (VTL Prince vs the bun, the nose's length, adopting v19e) is next.
- **12-09 19:13** **Da Boss on day1.wav: a tradeoff.** v19e says *what* he said better, but sounds "more impersonal",
  "a human doing an impression of a small child/animal voice": less like the *way* he said it. Measured against
  PRINCE_IDENTITY's hum: his first and last n hum deep (3rd tone 47 / 45 dB under the 1st: his "F1 on the pitch"
  hum); v19e 32 / 33 (the current mouth 34 / 30); his m's 2nd tone -3, v19e -12. VocalTractLab's mouth is a human's
  in proportion, shrunk evenly: the gestures that make the words clear, a person's resonance pattern. Nothing adopted.
- **12-09 19:17** **Da Boss's principle, now written down (BUILD_RULES §2 rule 0, VOICE_SPEC principle 0 and
  "Must never sound like"):** "he explicitly isn't an anthropomorphic rabbit creature who simply sounds small. He
  just... IS small ... an actual little creature speaking, not someone doing a small child voice." His words from
  11-13 ("if it *actually* tried to produce sounds") and 11-20 ("non human, yet still natural") added beside it.
  Consequence: v19e's "human doing an impression" is that rule broken, not a tradeoff to tune; a shrunk human mouth
  is a person's resonance made small. VTL Prince stays as a teacher (what a mouth must do for his N: real seals, an
  independent tip, timing), not a candidate for his voice.
- **12-09 19:19** Da Boss: "that's exactly why the clip is hard to replicate. It is literally just who he is. He
  isn't anything else but himself. It isn't a human doing an impression. It's why this is so important." Added to
  rule 0.
- **12-09 19:25** **Da Boss's new method** (ROADMAP "THE METHOD NOW", his words in full): take VocalTractLab's
  mouth apart completely (every surface, cavity, texture, the airflow, the buzz), write it up, give the bun mouth
  the rabbit equivalent of every part it needs to make real N and M, then key VTL's movements to the bun's so the
  same gestures drive his mouth in the same physics. New rule (BUILD_RULES §2 rule 9): structure must not
  compromise function; any change starts from a bun. Restatement sent; starting on his go.
- **12-09 19:26** Da Boss on step 4: the key is not post-processing (his mouth moved onto VTL's after the fact); it
  means he has "the exact same flexibility as the VTL mouth, and can make N and M sounds just as easily." ROADMAP
  step 4 rewritten as a capability check. Starting step 1 (taking VocalTractLab apart).
- **12-09 19:38** **Method step 1 done for N and M: docs/VTL_DECONSTRUCTED.md.** Read from the source (the 3D mouth
  code is stock; our build only adds `[bun]` options) and measured (`scripts/takeapart/vtl_parts.py`,
  `vtl_timing.py`). Findings: VTL has no N shape (its N = its D closure + velum); N vs L is one control, the tongue
  tip's side height (level = sealed, lowered = 0.25 cm² side channel); the murmur's 1-2 kHz darkness comes from the
  sinuses (28 dB) and the sealed mouth branch (9-11 dB); the hum's cliff after the 2nd harmonic from the nose's
  narrowings (~10 dB) and, at Prince's size, from the walls (human tissue H3 −14, rigid −34; his −45..−52); the
  velum opens 30 ms before the seal and closes 25 ms after. A table of every human-sized constant (§12e).

### 2026-12-09 20:35 UTC: step 1's remaining parts measured (folds, seal place and length, speed)
- **Folds** (§10b): VTL's two self-vibrating models read from source (two masses per fold on springs; the air
  pushes them apart, the lag between the masses feeds the vibration; pitch comes out of the physics). Measured:
  a sealed mouth with the velum shut silences every model (the nose is the buzz's outlet in an N); the vibrating
  folds change pitch and harmonics with the mouth's shape; the two-mass model can't follow pitch (25% sharp at
  400 Hz, stops in a man's N); the triangular one follows within 2% (man) and 3-10% (×0.6 tube). The project's
  bun-sized triangular folds (ROADMAP Step 2) already vibrate in his tube; whether to use them is Da Boss's call.
- **Seal place and length** (§12f): while complete they barely matter (≤ 2.4 dB); a 0.05 cm² leak is 9-13 dB
  toward an L. An N is "sealed or not".
- **Speed** (§12g): in VTL the closing speed is the consonant's τ, the release the next vowel's τ (5-40 ms). A
  closing τ of 24 ms never seals in a 130 ms N: VTL's own N turns into an L-like approximant. A slow release only
  glides (the vowel back over ~1.6 τ; click only at τ ≤ 12 ms). An idea for step 3's capacity test (not a cause):
  does his tongue tip reach a complete seal in the time his N gives it?
- Next: step 2 (rabbit equivalents).

### 2026-12-09 20:42 UTC: Method step 2, first pass (`docs/BUN_EQUIVALENTS.md`)
- Every part VTL uses for N and M has a bun equivalent (class A or B); none needs a new organ. Bun-native seals:
  the tongue front in the narrow diastema channel (6 mm), and lagomorph lip folds that meet *behind* the incisors
  (ADW). A rabbit's nose route is its default (obligate nose-breather; his lower larynx lets him close it).
- What is missing is in his model (class M): (1) **its lips cannot close** (smallest area 0.005-0.012 cm²: a 0.2 mm
  gap built into the profile; step 1: a 0.02 cm² leak at his size is most of an L; probably why the old fitter sealed
  his m with the tongue); no tongue sides; (2) its nose is a smooth tube with a third of a real bun's air and a ninth
  of its surface (rabbit turbinates: 4.5 kg, 5.85 cm³, 113 cm², Corley 2009); (3) walls fitted heavier and stiffer
  than a human's; (4) no sinuses (a rabbit has two, ~0.4-0.5 cm³ at his size); (5) soft palate opening ≤ 0.29 cm²
  and closing speed untested.
- Rabbit vocal folds 4.1 mm (excised, 315-858 Hz, 707 Pa); the project's bun folds are 3.8 mm at 904 Pa. His 265 Hz
  is below the excised range. Folds of his own vs his recovered buzz: Da Boss's decision.
- One rule-9 candidate, only if step 3 shows the need: roomier cheeks (the mouth behind the seal).
- Corrected a wrong citation in BUN_MOUTH.md (PMC7711434 is a skull-shape paper).

### 2026-12-10 01:36 UTC: his buzz, what makes it his, and his buzz through his folds (`docs/HIS_BUZZ.md`)
- Da Boss asked what makes his recovered buzz his own, where it comes from, and whether his buzz could simply go
  through his folds. A known pulse sent through known mouths and recovered with his exact method
  (`buzz_recovery_test.py`) separates him from the method:
  - **his:** melody, steadiness (jitter 0.9-2 %, cycles 99.7-100 % alike), breath, and the softness of his closure
    (in open vowels the method is within ~2 dB: true H1-H2 ≈ 13-17 dB, NAQ ≈ 0.2);
  - **the method's:** his OQ (~0.8 whatever the truth), the pulse's skew, the n's buzz, the high closed "ee", and
    anything above ~5 kHz.
  - His pitch (214-390 Hz) sits below excised rabbit folds' range (onset ~494 Hz), another reason a fold model is
    not him.
- **C1 built as an engine option** (`vtlSynthesisAddTubeArea`, `[bun]`, off unless used; default output checked
  bit-identical): his buzz sets the folds' opening and the lungs push. Tested in the x0.6 test mouth:
  - his flow is reproduced (0.4 %) with a 1.36 mm² peak opening at 900 Pa;
  - the same "a" is within 1 dB to ~2 kHz and +3-5 dB at 2.4-3 kHz;
  - an N acts back on his buzz (5th tone +7.7 dB);
  - a sealed mouth falls 13-17 dB, against 6 dB for today's pushed buzz.
  - Not heard and not adopted: the decision is Da Boss's.
- **12-10 02:01** **Da Boss: "Yes, all that sounds good."** His voice source for the step-3 rebuild is his buzz
  opening his folds (C1, `docs/HIS_BUZZ.md` option 2). No listening in the test mouth: the first A/B (his vowels
  unchanged by ear, C1's first check) comes through his own rebuilt mouth. Starting Method step 3.

### 2026-12-10 02:29 UTC: Method step 3, first pass: the rebuilt mouth and its capacity test (`docs/BUN_REBUILD.md`)
- **Built** `scripts/rebuild/bun3.py` (a labelled candidate): his anatomy with no bends, plus
  - complete seals: lips with no built-in gap; the bun's M seal (lip folds behind the incisors); tongue sides as a
    control; a re-cut that keeps seals;
  - a rabbit-sized nose (Corley 2009) and the dorsal conchal sinus;
  - walls derived for his size, not fitted;
  - his buzz opening his folds, found in his own "a" (0.65 mm² at 900 Pa).
- **Capacity (held n and m, before any fitting): not yet.**
  - With the hand-set n and m, the full rebuild is 17-22 dB rms off his first n, last n and m.
  - With the baseline's narrower nose: 9-14 dB.
  - The rabbit-sized nose is 8-10 dB worse (brighter). The other parts move ≤ 2 dB.
  - Best pose inside his anatomy (baseline nose): 12 / 5.7 / 6.3 / 10.8 dB. The first and last n stay 15-24 dB
    too bright at 1-2 kHz.
- **One part at a time:** soft palate, sinus openings, cheek spaces, walls, the labyrinth's channels and a glottal
  gap each give ≤ 2-4 dB. Narrowing the way into the mouth is worse. Narrowing the nostrils is the biggest lever
  (×0.25: −7 dB).
- **Read from his own buzz:** his first n's filter has a deep, broad valley at 0.8-1.7 kHz (−16..−22 dB) and a peak
  at 2.2 kHz. Ours has the peak (2.15 kHz) but no valley.
- **Tongue sides lowered** move the n toward an L (+12 dB at 0.5-1 kHz), as VocalTractLab's TS3 does.
- **Engine:** the nose-labyrinth friction option; addArea honours the exit weights. Default output bit-identical.
- Running: every part and pose free together (`capacity3c.py`).

### 2026-12-10 03:05 UTC: Method step 3: every part together, the rabbit nose's missing duct, isolating swaps (`docs/BUN_REBUILD.md` §6-9)
- **Every known part and pose free together** (`capacity3c.py`; the first, gradient-based search stalled and the
  bounded Powell could end worse than it started; both fixed, the engine checked deterministic): his m 3.8-4.1 dB,
  last n 8.0-8.2, first n 8.2-9.0 with its 1-2 kHz still +19-20. Every helpful part went to the edge of its range
  (nostrils ×0.2-0.3, walls at the human ratio).
- **The rabbit nose was missing its duct:** Corley measured the nasal cavity only, so the 1.6 cm duct above his
  soft palate was left out. With it (`rabbit_np`) the rabbit nose's score falls 43717 → 27487 (m 13.8 → 8.9 dB).
  Sound ×1.5-2 slower in its labyrinth (a test) brings it level with the baseline nose; neither makes his first n.
- **Isolating swaps:**
  - The nose that made his first n in VocalTractLab's mouth does not make it in the bun mouth (9.9 dB, 1-2 kHz
    +22).
  - VocalTractLab's mouth in the rebuilt setup: +14 with that nose; the fitted walls instead of his size's: +9.
  - No one feature of that mouth carries it (space behind the tip, nose opening, throat: ≤ 3 dB each).
- **His voice, a labelled probe (not adopted):** folds closing ~1 ms more softly bring his m (4.2 dB) and last n
  (6.7) within reach, but not his first n: a voice makes a slope, his first n has a dip with a peak after it. **His
  first n's valley is in the shape of his head.**
- **Two unequal side recesses** (real sides differ): first n 12.0 → 8.6 dB, 1-2 kHz +24 → +17. Helps; not enough.
- Next: Da Boss's call on the voice (his last n) and which new part to build for the first n (two nasal passages,
  the olfactory dead-end, nostril data).

- **12-10 14:07** **Da Boss: "Yes to both- and I want the nose to incorporate all of that."**
  - **His voice:** his folds close about 1 ms more softly in his last n and m (`voice3.py`: m 1.15 ms, last n 1.0).
    His buzz is otherwise unchanged; his first and second n and his vowels keep it as is.
  - **His nose gets every part** (`docs/BUN_REBUILD.md` §6):
    - the duct above his soft palate;
    - left and right passages, unequal (an engine addition);
    - unequal side recesses;
    - the olfactory labyrinth as a large dead-end with a narrow way in;
    - nostrils sized from rabbit data.
  - Then the held capacity test of all four murmurs.

### 2026-12-10 14:50 UTC: Step 3b: his full nose and the held capacity test (`docs/BUN_REBUILD.md` §10, §6)
Numbers advisory; nothing heard; nothing adopted (the baseline is untouched).
- **Built:**
  - Engine ([bun], off unless used; default output and the bun setup bit-identical): a second nasal passage with
    its own nostril, side spaces on either passage, per-space loss and surface factors, a wiring check.
  - `bun3.py` nose `rabbit_full`: the duct; two passages of 4.6 cm, 0.78 cm³ each (Corley); nostrils 0.037 cm² a
    side (Xi 2019); per side a recess, the olfactory dead-end (0.163 cm³ behind a thin channel, lining ×4.4) and the
    conchal sinus.
  - `capacity3d.py`: the joint search, with his m and last n closing ~1 ms more softly.
- **Results, tones rms (dB):**

| | first n | second n | m | last n |
|---|---|---|---|---|
| Full nose with the softer closing | 11.4 | 7.3 | **2.9** | 8.0 |
| His buzz as is (fair A/B, all re-fitted) | 10.1 | 9.1 | 5.0 | 8.7 |
| Earlier best (§7) | 8.2-9.0 | 9.0-9.8 | 3.8-4.1 | 8.0-8.2 |

- **His m:** the closest yet; every band within 5 dB of his.
- **The softer closing earns its place:** m 5.0 → 2.9, last n 8.7 → 8.0. It also lets the shared body drop the
  never-shutting glottal gap the search otherwise reaches for.
- **Parts, each taken out alone:**
  - recesses matter most;
  - the conchal sinus darkens 4-8 kHz by 3-10 dB;
  - the olfactory dead-end darkens the first n's 1-2 kHz by 3 dB;
  - unequal sides: no effect either way (≤0.3 dB), so his nose stays unequal as asked.
- **His first n is still 19-21 dB too bright at 1-2 kHz.** Its best pose wants less nose (soft palate at the
  least-open a nasal allows). With §9, the valley points at his mouth's shape: step 4's question.

### 2026-12-12 14:28 UTC: Everything down under Da Boss's rule (`docs/BUN_REBUILD.md` §11)
- **Da Boss (12-12):** "take this data and attempt to make everything go down, but use the same rules we used a
  while ago that says you must fix his N's without compromising his M".
- **Done** (`protect3.py`): the 12-02 protected search's rules, from §10's best point.
  - Aim at the worst n; all four protected.
  - Refused if any other sound loses more than half the gain, if any ends worse than at the start, or if the
    total gets worse.
  - Moved: the aimed sound's articulators and the shared nose (open parts; measured sizes within ±15 %; side-space
    sites). The sides kept unequal.
- **Result** (scores, dB; numbers advisory, nothing heard):
  - first n 15.26 → 13.88;
  - second n 8.74 → 8.55;
  - m 3.65 → 3.49;
  - last n 9.86 → 9.16.
  Every sound went down, and the m's own articulators never moved. Its tones alone are 0.16 dB less close, its
  bands closer.
- **What did it:** the nose's sizes; above all, passages 15 % narrower (the edge of ±15 %). His first n is still
  +19 dB at 1-2 kHz.
- **Da Boss's call:** go past −15 % on the passages' width (a capacity probe under the same rules), or not.

### 2026-12-13 05:22 UTC: Hummy Bnuy's nose: the scrunch and the full sinus rework (`docs/BUN_REBUILD.md` §12)
- **Da Boss (12-13):** "what if instead of making his nose smaller, he can just scrunch his nose? ... You should do a
  full sinus rework so Hummy Bnuy can really be born"; then "let him scrunch as much as needed to make an N".
- **New container, nothing lost.** Environment, engine, targets and opening rebuilt; §11's candidate reproduces its
  scores exactly. The missing packages and models were re-downloaded (`requirements.txt`, `scripts/fetch_models.py`),
  and a personal "VoiceClone" environment now rebuilds all of it in a fresh container.
- **Built:**
  - engine (bit-identical when unused): 8 pocket slots, chambers behind chambers;
  - his nose back to the data's size;
  - each n's own scrunch, from rest to nearly shut;
  - the maxillary sinus as the rabbit's two joined chambers;
  - sinus volumes inside the data.
- **Result** (strict protected search, scores in dB, numbers advisory, nothing heard). Start = full-size nose with
  the scrunch:
  - first n 12.48 → 11.80;
  - second n 8.75 → 8.65;
  - m 3.58 → 3.55;
  - last n 8.79 → 7.91.

  Against §11's smaller nose (13.88 / 8.55 / 3.49 / 9.16): the first and last n are much closer; the m and second n
  are 0.06 and 0.10 dB further, from the nose going back to full size.
- **What did it:** the scrunch (6.7 dB; first n ×0.25, last n ×0.12, second n at rest). The two-chamber maxillary
  sinus: nothing either way. The first n's 1-2 kHz excess +21 → +11 dB; its worst band is now 4-8 kHz (+14).
- **Not counted:** a first run with the rule's allowance as measured (5× 12-12's) let the m drift to 3.74.
- **Da Boss's calls:** which nose (full size + scrunch, or §11's smaller + scrunch: 31.95, nothing compromised);
  hear the held murmurs now, or wait for the per-frame scrunch in the phrase.

### 2026-12-14 19:25 UTC: Hummy Bnuy's first whole phrase (`docs/BUN_REBUILD.md` §13)
- **Da Boss (12-14):** "put these things together so I can see if Hummy Bnuy was a success".
- **Listening file:** `reference/archive/hummy1_phrase.wav` (his clip | A | B | A unscrunched). The sealed
  predictions were written first.
- **Built:**
  - per-frame nostrils in the engine (`vtlSetNoseAreas`; the nose glides per sample, bit-identical when unused);
  - his vowels fitted in the rebuilt mouth;
  - the phrase on his clip's timing.

  The nostrils stepping per frame clicked; that is fixed.
- **Found:**
  - the scrunch leaves the first and last n 10-18 dB too quiet in the phrase, because the held-sound score can't
    see loudness;
  - the recogniser hears B's last n as "d".

  Proposed fix (rule 9): add murmur-vs-vowel loudness to the measure, then redo the scrunch search. It waits on
  his verdict.

### 2026-12-14 19:35 UTC: Da Boss on hummy1_phrase.wav
- **Verdict:** "What exactly am I listening to? It doesn't sound right at all."
- **Measured after it:** every version is 15-17 dB too bright above 4 kHz (the ã and ɹ +25 dB at 4-8 kHz). The "ee"
  is +22 dB at 1-2 kHz. This is the brightest phrase file yet (earlier files at most +10).
- **What went wrong:** the vowels were fitted without a capacity test first.

### 2026-12-14 19:49 UTC: the new method: evolve how he says it (ROADMAP "THE METHOD NOW", 12-14)
- **Da Boss:** "abandon the previous month's stuff entirely. This is a new mouth where he says things a different
  way ... Make an algorithm that iterates him saying these vowels and consonants, with the clip as the goal ...
  generation at a time."
- **Built:**
  - `scripts/evolve/ear.py`: the overnight listener-models (recogniser per sound, speaker, age, loudness, warmth,
    timbre to 12.8 kHz, spectrogram, naturalness), aimed at one phrase;
  - `scripts/evolve/evolve1.py`: CMA-ES over 168 numbers for "Nannarmunis" with its s (every sound's 11 controls,
    scrunch and fold settings, plus the timing of every movement), from textbook gestures.
- **Speed:** a phrase renders and is judged in ~1 s; a generation of 24 takes ~25 s.
- **Scores** (lower is better): the textbook start 28.15; hummy1's versions 23.6-26.6 on the same judge (for
  reference only, not a start).
- **Running:** started 19:49 UTC (out/evolve/phrase1_*).

### 2026-12-14 20:03 UTC: evolution run 1 stopped at generation 25; the judge fixed; run 2 started
- **Run 1:** the score went 28.2 → 18.6 while the recogniser's reading went from "unajmadni" to just "a".
- **Why:** the apparent-age model moves ±5.5 years for 1 % nudges to the mouth (all the score's noise), so the
  search was selecting lucky age readings.
- **Fixed:**
  - age is reported, not scored;
  - a whole-phrase word check is added (how unlikely the recogniser finds his clip's own reading "nadʌmuːnis" in
    ours: his clip 0.42, the textbook start 3.28, run 1's "best" 4.02), weighted so his words lead;
  - naturalness weight 1.5 → 1.0.
- **Run 2** (fresh from the textbook start): by generation 10 the word check is 3.28 → 2.58 and per-sound diction
  0.377 → 0.281.

### 2026-12-14 20:29 UTC: run 2, apparent age back in the score (rule 0)
- **What happened:** with age unscored, run 2's best drifted to an adult voice by the age model. Across 5 windows
  it read 52-63 years, steady to ±1.2 for small nudges (his clip 16-19; the textbook start ~31). By generation 50
  the recogniser heard "naramumis" (word check 1.68).
- **Changed:** age is now the mean over 3 windows, free within ±5 years of his and 0.15 per year beyond. Run 2
  resumed from generation 52 with the best re-judged (20.4; age 37.8 on the new reading).

### 2026-12-14 21:22 UTC: Da Boss on evolve1_g74.wav; stage 1 is his phonemes
- **Verdict:** "It's alright. Just keep pushing. The problem here is that it sounds way too unlike him in his actual
  vocal quality, we're back to that problem. But I figure we do one problem at a time. Keep working until he says
  the right phonemes at least."
- **Changed:** the judge now puts his phonemes first:
  - per-sound diction 14 → 20, worst 6 → 8, whole-phrase word check 3 → 8;
  - his voice's quality only guards (speaker 2 → 1, timbre 0.5 → 0.25, warmth 0.3 → 0.15, naturalness 1 → 0.5);
  - age as before.
- **Checkpoints now also count phone errors:** the edit distance between what the recogniser hears in ours and in
  his clip ("nadʌmuːnis").
- **Done when:** that count reaches 0.
- **Run 2** resumed at generation 140 (best 15.48 on the old judge; "namuːnas" at 125).

### 2026-12-14 23:06 UTC: evolution stage 1 done: his phonemes (evolve1_stage1_g268.wav)
- **The recogniser hears "nadʌmuːnis",** exactly its reading of his clip, from generation ~268 of run 2. It held to
  generation 300.
- **Word check:** 0.48 (his 0.42).
- **Caveats:** his own second n is heard as half "d", and ours leans further to "d" (.77). Our first n is n .48 (his
  .97).
- **Voice quality, the next problem:** speaker 0.68, age 24 (his 17.7), +10 dB at 4-8 kHz.
- **The run continues** in the background until Da Boss's verdict.

### 2026-12-15 00:08 UTC: Da Boss on evolve1_stage1_g268.wav: "nadarmunis" with a very hard D
- **Verdict:** "I feel like you relied too much on the phoneme recognizer rather than his actual clip. Now he is just
  saying "nadarmunis" with a very hard D. The phoneme recognizer is just wrong there. He says Nannarmunis. You are
  trusting something blindly again, which was against the rules we set."
- **He is right.** Stage 1's heaviest term was the recogniser's reading of his clip, which has a "d" for his second
  n. Against his clip directly, our second n is a short shut dip and an abrupt early release (a stop), where his is
  a 75 ms steady hum.
- **Also:** the worker restart stopped run 2 at generation 308 (state saved).

### 2026-12-15 00:16 UTC: evolution 2: his clip in every regard (ROADMAP "THE METHOD NOW, revised")
- **Built:** `identity.py`, eight families measured directly against his clip, each with a tolerance:
  spectrogram, bands, loudness, hum, purity, mouth resonances and glides, joins, his s.
- **Checked before use:**
  - his clip scores 0;
  - 1 % nudges move the total by 0.08 (the s's peak and the join speed were smoothed for this);
  - the hard-D version is caught (its second n 11 dB off his spectrogram, joins too abrupt).
- **Built:** `evolve2.py`, each sound with a start and an end shape (his glides), 318 numbers, population 32, fresh
  from the textbook gestures.
- **Started** 00:16 UTC (out/evolve/phrase1id_*).

### 2026-12-15 00:22 UTC: Da Boss on evolution 2's caveats
- "No post processing. We are creating a mouth that sounds like he does, not an input/output machine."
- **Room, mic and noise:** measure and isolate them, and subtract them from the comparison's numbers (never from
  the clip), "only once we get there".

### 2026-12-15 00:41 UTC: Da Boss on evolve2_g50.wav
- **Verdict:** "a very mumbled, buzzy outline. Sounds like dial up internet." As predicted.
- **Brief:** "I'll leave you to it. Work as long as you need and make time be no object."
- **Plan:** run until it is done or at a wall. At a wall:
  - first his expressiveness (ROADMAP);
  - then the room, mic and noise, taken out of the comparison's numbers only;
  - then whatever the mouth lacks.

### 2026-12-15 01:37 UTC: Da Boss pauses evolution 2: the Branched Bnuy
- **Paused** at generation 284 (best 3.210, its state saved). The mouth family has stayed near 7 since generation 1.
- **His idea, "Branched Bnuy":** when progress slows, diagnose what keeps being too far off, and branch off to see if
  an anatomical change in some direction helps, while the main mouth keeps going. No limit on how far the anatomy
  changes. His rule: no improvement at the expense of everything else. And he stays small, harmonised rather than
  forced (ROADMAP "THE BRANCHED BNUY").

### 2026-12-15 01:48 UTC: the Branched Bnuy built and started
- **The main run resumed** (01:40) on 2 cores: about 31 s per generation, up from 17 s.
- **Built:**
  - `anatomy.py`: 16 anatomy knobs. At 0 the tube is identical over 200 random shapes, the difference exactly 0.
  - `branch.py`: watch, diagnose, scan, branch and judge.
- **Checked:** the branch's start scores 3.196575, the same as the main's best, and the render is the same sample for
  sample.
- **First diagnosis (main at generation 297):** the aim is the mouth (6.76). Our F3 is too high in the four back
  vowels and the r, F2 mostly too high, and the iː's F2 too low.
- **Started** 01:48 UTC (out/evolve/branch_run.log).

### 2026-12-15 01:58 UTC: the Branched Bnuy redesigned (v2) and restarted
- **Branch 1 could not move.** It refused all 24 tries in each of its first 4 generations. His rule was applied to
  every try from the start, where nothing has gained yet, so no loss was allowed. Its articulation steps (0.03) were
  also 4x the main run's converged step (0.007). Stopped; its record is in out/evolve/branch_trial0/.
- **The first scan said little.** Moving one knob with his way of saying it held fixed made the mouth family worse
  both ways for nearly every knob. His movements fit today's anatomy; only a longer mouth helped (-0.11).
- **His capacity** (`capacity.py`): re-fit each vowel point's shape to his F1-F3 using the tube's own resonances, and
  see what is left. Today's anatomy: 3.14.
  - The ends of his vowel space can't be reached: the ũ's F2 stays 27-60 % too high and the iː's 18-27 % too low.
  - The tube's own F2 and F3 barely change between our current vowels (F2 2.1-2.5 kHz, F3 3.9-4.0 kHz).
  - The rendered sound's Burg F3 (4.3-5.7 kHz) does not match the tube's F3, so part of the mouth family's number is
    the spectrum or the tracker, not the shape.
- **v2 (RULE ZERO, said here for Da Boss):**
  - the direction comes from his capacity: every knob at +-1 and +-2 steps, then the helpful ones together, with
    his smallness;
  - a branch first re-learns to speak in the changed mouth without his rule (a changed mouth first speaks worse
    everywhere), then protects with his rule on every try;
  - his rule decides what a branch brings back: it must beat the main, no family or sound may end worse than the
    start, and the aim must be better;
  - articulation steps 0.02 when re-learning, 0.01 when protecting.
- **Restarted** 01:58 UTC; the main run keeps going on its 2 cores.

### 2026-12-15 02:08 UTC: Da Boss: adopt a branch on its own when it is better in every way
- "If the branch itself is better in every way, then apply the change. You can still send it if you want, but this
  should ideally be an autonomous process so I don't need to be here for hours."
- **Built** (ROADMAP "THE BRANCHED BNUY" step 6):
  - the every-way test against the main mouth as it is now: total better, no family and no sound worse; a family
    within his tolerance, or a sound within 3 dB of his, counts as matching him either way;
  - on a pass, the main run is stopped, its state archived, the anatomy written to
    models/evolve/phrase1id_anatomy.json, and the main run restarted from the branch's best in the new anatomy
    (evolve2 now builds its workers on the adopted anatomy; without that file the mouth is exactly as built).
- **Checked on a copy of the main run's state:**
  - the test refuses a worse mouth and refuses a tie;
  - adoption writes the anatomy, the state and the log mark;
  - the main run resumed on the adopted anatomy and ran a generation that scored in step with it.
- **Branch 1** (aim: his mouth). Each part alone, at its best step, brings his vowel capacity from 3.32 to:

  | Change | Capacity |
  |---|---|
  | longer mouth (x1.25) | 2.82 |
  | lower larynx (x1.56) | 2.94 |
  | longer lips | 3.01 |
  | a vestibule above his folds | 3.08 |
  | a fuller tongue | 3.11 |
  | a wider front | 3.17 |

  They are now being searched together. The new code takes over once that search ends.

### 2026-12-15 02:23 UTC: Da Boss: record the rules a branch breaks, enforce none
- "Like I said, let it do whatever. Write down specifically what rules it broke, but let it do whatever. Then we
  examine post hoc and see if the rules need to be changed."
- **Done:**
  - the protect stretch is now "refine" (finer steps, no rule);
  - every generation logs which families and sounds the best broke his rule with, by how much, and how many tries
    broke it with each;
  - each branch's result carries the same record.
- **Adoption is unchanged:** only a branch better in every way than the main mouth becomes the main mouth.
- **Branch 1, re-learning:**
  - generation 10: total 3.289, mouth 6.36 (the main mouth: 3.197, 6.76);
  - generation 18: total 3.250 (its anatomy: mouth x1.36, neck x0.80, lips x1.13, a 2 mm vestibule, tongue x0.89).
  - The rule is broken by the joins (+0.32), the second n (+0.9 dB), the r (+0.4 dB) and the m (+1.4 dB).

### 2026-12-15 05:25 UTC: a worker restart stopped both runs; resumed; an hourly keep-alive
- **The restart** (about 03:30) stopped the main run (generation 465, 3.179), branch 1 (re-learning, generation 163,
  3.036) and the supervisor. About two hours of compute were lost. Every saved state was intact; both resumed
  exactly there at 05:25.
- **An hourly scheduled check-in for this session** (from 06:27 UTC) restarts the supervisor if needed, reports
  progress and adoptions, and saves the state to models/evolve/. It survives container restarts, which the
  supervisor alone does not.
- **Branch 1 so far** (re-learning; the main mouth 3.179, its mouth family 6.72):
  - total 3.036; mouth family 5.71; his rule broken by none;
  - anatomy: mouth x1.48, lips x1.30, neck x0.66 (a higher larynx), tongue x0.54, front x1.19, a 3.5 mm vestibule
    above his folds;
  - smallness 0.46 doublings (mostly his head's length).

### 2026-12-15 05:57 UTC: branch 1 ahead of the main mouth but not in every way; a "close the gaps" stretch
- **Branch 1** finished re-learning at 3.036, then its refine stretch stalled.
- **Against the main mouth** (generation 504, 3.168), lower is closer to him in every row:

  | Family | Main mouth | Branch 1 |
  |---|---|---|
  | spectrogram | 2.85 | 2.62 |
  | loudness | 4.14 | 3.95 |
  | mouth | 6.63 | 5.71 |
  | joins | 0.90 | 0.89 |
  | bands | 4.870 | 4.889 (0.04 dB behind) |
  | hum | 3.533 | 3.587 (0.16 dB behind) |
  | purity | 2.602 | 2.655 (0.16 dB behind) |

  Not yet "better in every way".
- **Added a third stretch, "close"** (RULE ZERO: a search choice, said here; the adoption test is unchanged and
  still the only gate). Its score is the plain total plus every gap behind the main mouth as it is now, aiming
  0.02 inside.
- **The branch was restarted on it** at refine generation 52 (resumed from its saved state).

### 2026-12-15 06:30 UTC: Da Boss: the branch may learn from the main mouth, not as a target
- "Add in a feature that allows the branch to learn from the main mouth if the main mouth does something better, but
  don't make it a rigid target. Just allow it to see what the main mouth does. Don't enforce it though."
- **Built** (ROADMAP step 4):
  - every 10 generations the branch looks at the main mouth's best and lists what it does better;
  - each generation 2 borrowed tries from that list are rendered in the branch's own mouth beside its population;
  - one is taken only if it beats the branch's best, and the log says what was learned.
- **Checked:**
  - a borrowed try changes exactly the genes it names and keeps the branch's anatomy;
  - fed straight into the search as a candidate, it is either shrunk back to the search's centre (vanishes) or, if
    forced, throws off the search's step size; so borrowed tries are evaluated beside the search instead;
  - a two-generation test ran.
- **Branch 1's close stretch, generation 62:** total 3.108; behind the main mouth only in hum (0.03) and purity
  (0.005). Restarted on the new code from its saved state.

### 2026-12-15 07:30 UTC: the main mouth broke out of its stall; branch 1 learns from the main, which is now ahead
- **Branch 1 learned from the main mouth** (06:45-07:10): how it says the last n, and its voice in the ɐ˞ (twice) and
  the last n. By close generation 150 it was at 2.892 and ahead of the main (3.168) everywhere.
- **The main run's own planned stall restart** (generation 536: population 64, wider steps) broke out of its rut,
  in his original anatomy. By generation 583 it was at 2.825.

  | Family | Main mouth | Branch 1 |
  |---|---|---|
  | spectrogram | 2.57 | **2.51** |
  | bands | **4.25** | 4.68 |
  | loudness | **3.41** | 3.43 |
  | hum | **3.10** | 3.32 |
  | purity | 2.72 | **2.54** |
  | mouth | **5.11** | 5.49 |
  | joins | 1.22 | **0.94** |
  | hiss | 0.24 | 0.10 |

  Lower is closer to him; bold marks the better of the two.
- **The lesson:** the mouth family's stall (6.6-7.8 for 500 generations) was partly the search stuck in a rut, not
  only his anatomy. The capacity analysis (the tube's own resonances can't reach the ends of his vowel space) still
  stands. But the rendered vowels the identity measures came 1.5 closer with no change to his anatomy.
- **Changed:** the close stretch's gaps now follow the main mouth as it moves on (looked at again every 10
  generations), so a branch chases what the main mouth is now, not what it was.

### 2026-12-15 08:31 UTC: branch 1 done: not adopted (the main mouth moved ahead)
- **Branch 1** (aim: his mouth family; 538 generations: re-learn 178, refine 60, close 300):
  - **anatomy:** mouth x1.49, lips x1.40, tongue x0.66, neck x0.65 (a higher larynx), a 3.4 mm vestibule above his
    folds, front x1.12. His airway grows 9.68 -> 11.29 cm and his head 4.64 -> 6.89 cm (smallness 0.46 doublings);
  - **against its start** (the main at generation 312): mouth family 6.76 -> 5.40, total 3.197 -> 2.795. His rule
    was broken nowhere (no other family or sound lost more than half the 1.36 gained). The joins (+0.23) and his s
    (+0.23, still within his tolerance) ended slightly worse than the start;
  - **against the main mouth now** (generation ~640, 2.696): behind in bands (4.26 vs 4.06), loudness (3.33 vs
    3.24), hum (3.20 vs 2.88), mouth (5.40 vs 4.95), and four sounds (first n, ɐ˞, r, m: 0.2-1.4 dB). Not better in
    every way: not adopted;
  - **saved:** models/evolve/branch_1_best.json, models/evolve/branch_1/, and the listening file
    out/evolve/branch_1_his_main_branch.wav (his clip, the main mouth, branch 1). Not sent: not adopted.
- **Changed:** a branch direction counts as tried only if it started from a main mouth like today's (within 3 %).
  Once the main moves on, the same direction from it is a new experiment.
- **Next:** the driver waits for the main run to slow again (it is improving: 2.788 at generation 600, 2.696 at 635).

### 2026-12-15 13:43-14:20 UTC: Da Boss listens: "squeaky ... not like an organic being"; why (squeak_ab)
- **evolve2_g1000.wav** (the main mouth at generation 1000, total 2.44, 2 of 8 families at his): "He sounds
  squeaky and very much unnatural and not like an actual organic being is saying it."
- **branches_now.wav** (his clip, the main, branch 1, branch 2): "It's all just squeaky ... it's like I'm hearing a
  squeaky door opening and the phonemes are an audio illusion ... Could you help figure out why?"
- **Why** (`scripts/evolve/squeak_ab.py`, reference/archive/squeak_ab.wav/.png; diagnosis only):
  - The evolution set "soft" (the blur of his folds' closing) near its 1.5 ms maximum in 7 of 10 sounds.
  - That leaves 0.8-5 kHz, where his vowels' and consonants' resonances are, 7-9 dB short of his: nearly a pure
    tone on his melody.
  - Isolated: with only "soft" set to 0 (B), the region returns to within 0-3 dB of his. But the top (5-8 kHz) is
    then 12 dB too bright and the n's are 15 dB off.
  - So the score rewarded the blur (2.43 vs 3.69): it was the only lever that darkened the top. The score cannot
    see that it erased the vowels.
  - The too-bright top comes mostly from his recovered buzz above 5 kHz, which HIS_BUZZ §2 marks "not his". With
    that removed as well (D), 5-8 kHz is within 3 dB of his and the vowel region stays.
- **Waiting for his ear on squeak_ab.wav.** The fix would change his source and the score: his call (RULE ZERO). Both
  runs keep going unchanged until then.

### 2026-12-15 14:38 UTC: branch 2 done: not adopted (level with the main, behind in hum and purity)
- **Branch 2** (aim: his mouth family; 495 generations: re-learn 161, refine 156, close 178).
- **Anatomy:** the back of the mouth x0.59 narrower, its front x0.87, the space behind his lips 6.0 mm shallower,
  the larynx cavity x0.93, mouth length x0.99.
  - Widest point of the mouth 9.6 -> 6.3 mm; airway 9.68 -> 9.55 cm.
  - No bigger anywhere (smallness 0).
- **Against its start:** mouth family 4.48 -> 4.39. His rule was broken nowhere. Hum, purity and joins are
  0.005-0.04 worse than the start.
- **Against the main mouth now** (generation ~1055, 2.430): total 2.433. It is ahead in the spectrogram, bands,
  loudness and mouth, but behind in hum (2.82 vs 2.77) and purity (2.54 vs 2.46). Not better in every way: not
  adopted.
- **Saved:** models/evolve/branch_2_best.json and models/evolve/branch_2/. Its listening file
  (out/evolve/branch_2_his_main_branch.wav) was not sent; Da Boss heard it as piece 4 of branches_now.wav (all
  squeaky).
- **The main run slowed at generation 1055** (2.430). Branch 3 is starting on the mouth aim with knobs branch 2 did
  not use. Like both earlier branches, it is judged by the score that rewarded the squeak.

### 2026-12-15 15:42 UTC: stopped at Da Boss's request: the squeak is in every version
- **Da Boss on squeak_ab.wav:** "Can we stop? I am gonna be honest, both versions you've used have included the
  squeak. It just sounds off."
- **My diagnosis was wrong about the squeak.** The blur of his folds' closing makes a real hole at 0.8-5 kHz in the
  numbers. But with the blur gone (B, D), the squeak stays. Its cause is not found: it is shared by every mouth this
  method made (the main, both branches, all three source versions).
- **Stopped:**
  - the supervisor;
  - the main evolution: generation 1112, best 2.428;
  - branch 3: refine, generation 37, total 2.510; anatomy lips, neck, pharynx, cheek, tongue width;
  - the hourly keep-alive (disabled, not deleted).
- **Saved and resumable:** models/evolve/ (phrase1id_es.pkl, phrase1id_best.json, branch_1-3).
  - To restart: `nohup setsid bash scripts/evolve/supervise.sh >> out/evolve/supervise.log 2>&1 < /dev/null &`.
  - Nothing was adopted: his anatomy is as built.

### 2026-12-15 15:57 UTC: Da Boss: the method was backwards; find the one mouth that said it
- **Da Boss:**
  - *"We are just going in circles and have been since november. Either we give up and accept we have been
    incorporating serious methodological flaws, or we just stop entirely."*
  - Asked why he doesn't want the gold rebuild, which I had wrongly offered as an option. It is editing, can only
    say what is in the clip, and has no mouth. CLAUDE.md now states the purpose at the top so this is not lost
    again.
- **His idea:** reconstruct the mouth from the clip, and narrow it *"down to one"* objectively and scientifically.
  It is now ROADMAP "THE METHOD NOW":
  1. the survey plan (what measures what);
  2. prove the clip fixes one mouth (identifiability, with the exact tube math checked against the engine);
  3. measure the clip finely, with error bars;
  4. solve for the one mouth;
  5. render and listen. If the proven mouth still squeaks, the engine or how his voice enters it is at fault.
- **Open (his call):** if the measurements say the mouth that made the clip is bigger than a rabbit's, does the clip
  win?

### 2026-12-15 16:02 UTC: the full plan written (docs/ONE_MOUTH_PLAN.md); rules on his mouth suspended
- **Da Boss:**
  - *"We should fully flesh out the plan before we start ... figure out exactly how we plan to objectively convert a
    sound to an anatomical configuration."*
  - *"Abandon all the rules determining what mouths he can and can't have. I prefer him sounding like the clip at
    this stage."* (BUILD_RULES: suspended.)
- **The plan:**
  - a calculator from any mouth to the recording;
  - the recording's raw facts with error bars;
  - a proof on fake recordings of known mouths that the procedure finds the one true mouth blind;
  - only then his clip; then render and listen.
  - The calculator is checked against the engine first, which may find the squeak.
- **Three questions to him** (§9): one anatomy for every sound; his pulse solved together with his mouth; the
  definition of "one".
- Nothing started.

### 2026-12-15 16:05 UTC: Da Boss's elimination game becomes the solve (ONE_MOUTH_PLAN §6)
- **Da Boss:** drop one sound (the U), find which of thousands of mouths can make it so the clip sounds the same,
  then drop the A's and keep only the mouths that can make both, and so on: *"an elimination game"*.
- **Built in as the solve:**
  - Candidates are anatomies, each finding its own best shape for each sound.
  - The objective test of "sounds the same" uses the recording's error bars with a 3-sigma margin.
  - Survivors spawn nearby candidates in waves (history matching).
  - An elimination ledger; an ABX listening check after the first round.
  - The first round doubles as the first test of the foundation (the squeak).
  - The order is ũ, iː, ã, ɐ˞ ɹ, m n, ɕ p t, the joins, the whole clip; replayed in another order as a check.
- Nothing started.

### 2026-12-15 16:07 UTC: the noise, room and mic come out of the numbers only; the plan approved but for two questions
- **Da Boss:** *"subtract it from your calculations of how close it is ... don't actually subtract it from the
  physical clip that is played."*
- Written into ONE_MOUTH_PLAN 3.4 and 6.3:
  - the noise, room and microphone are taken out of his numbers;
  - the clip stays as recorded, and nothing is added to a mouth's sound.
- **Measured:** his sounds are 43-47 dB above the background (ɕ 30 dB). In the ũ above 1.5 kHz they are only
  10-21 dB above it.
- **"The rest sounds good."** He is thinking over his voice (solved with his mouth?) and what counts as "one".
  Nothing started.

### 2026-12-15 16:11 UTC: Da Boss answers: his folds are part of the mouth; "one" means one
- **His folds:** *"we treat the folds recovery as being part of his little mouth recovery ... reconstructing the
  number of possible folds that could do it."*
  - His folds (size, weight, stiffness, rest gap) are part of every candidate.
  - In each sound, what his folds do is part of its shape.
  - The recovered buzz is retired as the source.
  - Flagged: model folds once sounded like "straight up tones" (11-30). In the game, folds that cannot make his
    pulse are eliminated like any mouth.
- **"One":** *"when we are down to one, that's it ... if that's not possible, we figure out some other way ...
  let's wait until we get to that bridge."*
- **The plan is complete** (ONE_MOUTH_PLAN). Not started until he says go.

### 2026-12-15 16:16 UTC: the detail audit planned (ONE_MOUTH_PLAN 3b, step B0)
- **Da Boss:** *"objectively figuring out the level of detail needed to actually reproduce his buzz and folds ...
  What actually contributes to the way the little guy sounds? ... where is that stored, and what areas of him
  currently might we need to make higher definition"*.
- **Written:**
  - the map of where his sound is stored (folds, windpipe, tube, walls, nose, head, hiss, habits, and the
    engine's own resolution), with what the stopped model had of each;
  - my ranking of the weak spots, as hypotheses: folds (none at all), walls and the engine's resolution at his
    size (resonance sharpness: perhaps the squeak), the nose's interior (turbinates), windpipe, hiss, head;
  - the test: a part's detail goes up a ladder, and a rung is kept only if it changes the sound by more than his
    clip can detect, or the rung below cannot make one of his measured properties.
- **Order:** step B0 (the audit and its detail ledger) is reported before the calculator (B) is built. Not
  started.

### 2026-12-15 16:19 UTC: the top rung of every ladder is full detail (ONE_MOUTH_PLAN 3b.3a)
- **Da Boss:** the ladder should end at *"professional medical 3D model of an actual scanned mouth cavity ...
  full detail"*.
- **Written:** full detail is the reference every rung is compared with. A rung is enough when it differs from
  full detail by less than his clip can detect.
- **Sources found:**
  - the Dresden Vocal Tract Dataset (3D MRI tracts with published finite-element results), to prove our 3D
    solver first;
  - rabbit nasal micro-CT and MRI airway models (turbinates);
  - rabbit larynx 3D fold models and tissue stiffness;
  - for his head, Da Boss's own 3D Prince model when it exists.
- **Limits, said now:** full 3D airflow (fold airflow, turbulent hiss) is a supercomputer job, not feasible on
  4 cores; those top rungs are the best we can run, and the limit is reported.
- The scans are test bodies for the audit, not his anatomy: the game decides that. Not started.

**16:23 UTC: Da Boss: airflow's top rung = its measured effects.** "instead of actually simulating the airflow we
simulate just the effects ... And that's the top rung." Added ONE_MOUTH_PLAN 3b.3c. The sound only hears a few of
the airflow's effects (pressure on the fold surfaces, where the jet separates, entry/exit losses, the jet's noise:
strength, spectrum, place; the windpipe's feedback). Sources found: 11 excised rabbit larynges, 414 conditions
(Döllinger 2018); the M5/M6 glottis pressure measurements (Scherer, Fulcher, Li); simVoice 3D simulations; Shadle's
mechanical fricative models; Pont 2019 /s/ simulations. Caveat written in: measured effects equal the real thing only
where conditions match; other sizes carry over through scaling laws (Reynolds, Strouhal); outside every measured
range it is an extrapolation, flagged in the ledger. Folds and hiss rows of 3b.3a now point here. Nothing started.

**16:52 UTC: the order of work, step by step (docs/ONE_MOUTH_WORKPLAN.md).** Da Boss: "make a plan of which parts
you plan to do in order ... fully fleshed out ... before we start." Steps 0-9: 0 get ready (tools, data access,
starting point); 1 his clip's error bars (the yardstick); 2 can the engine resolve his size (STOP at once if it never
settles); 3 the detail audit part by part (folds, walls, windpipe, nose, hiss, head, 3D tube; ends in the detail
ledger, STOP); 4 the calculator (two speeds: a fast pass that only eliminates when no pulse at all could make the
sound, and a full pass with the folds; my proposal, needs his OK); 5 calculator vs engine (STOP, may be the squeak);
6 all measurements; 7 proof on fake recordings (STOP); 8 the elimination game (LISTEN + STOP after the ũ round);
9 render and listen. Yardstick defined: audit rung enough below 1 error bar from full detail; game eliminates beyond
3. Pointers added to ROADMAP, ONE_MOUTH_PLAN §8 and CLAUDE.md. Nothing started.

**16:54-17:23 UTC: One mouth Steps 0 and 1 (Da Boss: "go ahead and start ... work until ...").**
- Step 0: scikit-fem, gmsh, meshio installed; textbook checks pass (box 0.011 %, cylinder 0.001 % / 0.34 %). DVTD
  downloaded (1.13 GB) and verified; its FE setup read (c 345, rho 1.18, wedge lip impedance, wall 500 rho c).
  Rabbit larynx numbers gathered (Döllinger 2018: F0 315-858 Hz, PTP 707 Pa, fold ~4.1 mm). docs/ONE_MOUTH_DATA.md.
- Step 1: the measuring tool passed its fake-recording test only after two fixes it forced (10 dB floor rule;
  jitter by waveform matching, not SEDREAMS). 96.0 % of readings within 2 error bars. His clip: jitter 0.2-0.5 % in
  every steady sound (the plan's "0.9-2 %" was too high); vowels hold harmonics to 4.5-8 kHz, nasals and fades
  little above 2 kHz. Report: docs/ONE_MOUTH_STEP1.md.

**17:23-17:35 UTC: One mouth Step 2: can the engine resolve his size? Yes, at 4 times finer time steps.**
- Seven versions of the engine, which differ only in grain (time step 44.1 / 88.2 / 176.4 / 352.8 kHz; 40 or 80
  slices). The grain is now a [bun] build option; the normal build renders bit-identically (checked).
- The engine as used pulls every resonance flat, more the higher it is: 0.7 % at 2 kHz, 2.8 % at 4.2 kHz, 5.5 % at
  6 kHz, 7 % at 7 kHz. This matches the textbook trapezoid-rule warp exactly. It puts 25-43 % of frequencies beyond
  1 of his error bars.
- At 176.4 kHz: 0.9-1.9 dB from the reference, 0 % beyond. 40 slices are enough. Side pockets must be placed to the
  millimetre (half a slice moves the sound 3-4 dB).
- Resonance widths are not sharpened by the coarse step, so by this test it is not the squeak.
- Cost: 3.1 times slower. All one-mouth engine work now uses the 176.4 kHz build; whether to change the default
  is left to Step 5's A/B. Report: docs/ONE_MOUTH_STEP2.md. A REPORT point; continuing to Step 3a (his folds).

**17:40-21:30 UTC: One mouth Step 3a: his folds need the top rung (3D tissue).** (The machine restarted at
18:32; work resumed at 21:02, after Da Boss's "sorry, continue".)
- Airflow's measured effects built first: a two-effect law fitted to the M5 glottis flows (6 % rms at 0.1-0.8 mm
  gaps; textbook constants 10 %, 34 % at the smallest gaps). His size is inside M5's Reynolds, gap/depth and
  (but one corner) Strouhal ranges.
- One simulator, the same tubes (exact, 176.4 kHz), the same law for every rung. r1 one mass, r2 two masses, r3
  body-cover, r4 + irregularity, r5 3D finite-element tissue with Chang et al.'s measured rabbit stiffness.
  9,000-run search, optimizer, 1 % robustness check.
- His source shape (pitch, H1-H2, fall, NAQ): every lumped rung can make it (r1 robustly, r2/r3 on a knife edge).
  Free rabbit test: r1-r4 pass; r5 passes at measured stiffness only with a 0.8 mm cover (Chang: ~1 mm).
- Straight-tones test: every deterministic rung makes straight tones. His irregularity needs a fast cause: the jet's
  turbulent push on the folds gives his jitter and shimmer (r4 and r5); a slow tissue wobble cannot (shimmer
  <= 0.03 dB).
- Against full detail: fitted to r5's sound, the best lumped rung is 1.5 error bars rms away (worst harmonic 2.6), and
  2.4-42 at other pushes. **Ledger: folds = r5 + the turbulent push; the fold's shape is an unknown the clip decides.**
  Report: docs/ONE_MOUTH_STEP3A.md. Continuing to 3b (walls).

**21:30-22:20 UTC: One mouth Step 3b-3f, in progress (walls, head, hiss done; windpipe, nose, 3D tube running).**
Report: docs/ONE_MOUTH_STEP3_PARTS.md.
- Walls (3b), the stopped model's ũ, iː, ã, m at 176.4 kHz:
  - rigid walls are 5-19 error bars off, and even reasonable soft walls differ by 2-7 bars, so the wall values are
    unknowns for the clip.
  - Fitted against 4 draws of separate values per region: one value everywhere fits the vowels but not the hum (2-7
    bars); tube + nose gets closer; **throat, mouth and nose each with its own value fits every sound within 0.43
    bars in 3 of 4 draws**.
  - The one miss left lies below his lowest harmonic (100-186 Hz), where the clip has no reading. Giving the soft
    palate its own value moves the miss into the hum's anti-resonance at 1.9 kHz, where his m is at the background.
  - Measured human walls (Ishizaka et al. 1975) behave as one mass-spring-loss, which is what each engine region is:
    the stand-in for the layered top rung (no rabbit wall data).
- Head (3f): the infinite wall is 2-3 bars off above 2 kHz. A sphere his head's size is needed: size known to ±30 %
  is enough; the microphone's angle is an unknown (60-90° moves it 1.3-2.1 bars; flagged: it tilts like the folds'
  fall, an identifiability question for Step 5). Near field: within 0.43 bars at 10 cm. The 3D head solver
  (bempp-cl) matches the textbook sphere within 0.017 dB; the rabbit-shaped stand-in head is next.
- Hiss (3e): the engine's fixed human noise corners (5, 1.5, 0.5 kHz) are 3-14 bars off the size-scaled rule in the
  clip's own ɕ, t, p bands at any size he could be: the hiss rule must scale with him (a [bun] option, Step 4).
  Measured-effects sources (Shadle, Pont 2019) not available as numbers: the free-corner low-pass is the stand-in.
- The fold simulators got a per-slice windpipe loss (for the airway tree); old runs bit-identical (checked).

**22:20-23:15 UTC: One mouth Step 3 done: the detail ledger (docs/ONE_MOUTH_DETAIL.md).** A STOP point, treated
as a REPORT point per Da Boss; going on to Step 4.
- Windpipe (3c): each step (none, tube, airway tree, soft tree) moves his harmonics 6-22 bars and his folds' own
  pulse (H1-H2 5-9 dB). A plain tube with all its values free stays 1.3-6.1 bars from the tree. Rung: the tree.
- Nose (3d): each step (septum, labyrinth, sinuses) moves n, m, ũ 4-8 bars (ã under 1.8). A first run wrongly
  dropped his cheek pocket in the simpler rungs (shared pocket slots); caught by ã's mouth resonances moving, and
  rerun. No simpler nose with its own values free comes within 1.9-6 bars. Rung: the full measured nose. Risk: the
  3D nose rung untested.
- Head (3f): a rabbit-shaped 3D head (snout, ears) is within 1.25 bars of the sphere (0.57 with the angle free).
  Rung: the sphere, angle unknown.
- 3D tube (3g): our 3D solver reproduces the Dresden dataset's published answers (0.45-0.6 dB rms, resonances within
  0-30 Hz); a modal solve made it fast (5 min a tract). The plain 1D tube matches F1-F3 within 0-3 % but misses the
  side branches' resonances (2.6 kHz up at human size; 3.3-5 kHz at his). Rung: 1D slices with side branches. Gap:
  1D+branches against 3D not yet tested.
- The ledger: every part matters beyond his error bars except that three wall values and a sphere head are enough.
  Unknowns left for the clip: fold shape and stiffness, wall values, airway size and loss, nose and sinus sizes,
  hiss corner, microphone angle, side-branch sizes, his size. Identifiability flags for Step 5: microphone angle vs
  the folds' fall; windpipe vs folds; walls vs nose losses.

**12-15 23:15 to 12-16 01:25 UTC: One mouth Step 4: the calculator, built to the ledger.** A REPORT point (brief):
docs/ONE_MOUTH_STEP4.md. Going on to Step 5.
- `prince_voice/onemouth/calc.py`: the exact sound of any tube built from the ledger's parts, voiced or hissed:
  - exact lossy slices, walls and their sound, side spaces anywhere;
  - two nostrils, the airway tree, the sphere head;
  - an "engine" mode copying VocalTractLab's network, for Step 5.
- 11 textbook tests pass. Each exact case to 0.01 % or better; the engine's network converges to the exact answer
  as 1/N².
- Halving: **160 slices** (0.6 mm). The engine's 40 steps are up to 4.6 bars off a smooth tube (2nd n, ɕ), so the
  engine needs a finer build to play a smooth mouth.
- Speed: 8 ms a sound, about 80,000 mouths an hour on 4 cores.
- The full pass (`hybrid.py`, Sondhi & Schroeter's hybrid): r5 folds in time, tubes as the calculator's exact
  echoes. On the fold simulator's own tubes: 0.03 bars (r5), 0.06 (r1), 0.09 (r2); r3's 1.9 is r3's own
  unsteadiness (×1.0001 on the push moves it 3.2).
- His ũ's whole anatomy vs plain tubes under the same r5: 12.7 bars apart; the pulse closes twice as abruptly. The
  anatomy shapes the folds' pulse.
- The airway tree's walls move its first resonance up to +170 Hz: a new unknown in the ledger.
- **Needs Da Boss's OK (RULE ZERO):** the WORKPLAN's fast pass ("any pulse at all") can eliminate nothing, since
  any tube's sound can be divided out. Proposed: any pulse real folds (r5, all settings, plus a margin) could make.
  Not used until he answers.
- A first look at Step 5: the calculator in engine mode against the engine is within 0.01 dB on plain tubes. On his
  sounds it is 0.2-0.6 bars rms, with an unexplained ~1 dB tilt at 100-250 Hz.

**12-16 01:25 to 02:05 UTC: One mouth Step 5: the calculator against the engine.** A REPORT point:
docs/ONE_MOUTH_STEP5.md. Going on to Step 6.
- **The ~1 dB low tilt found:** a VocalTractLab rule stiffens every wall narrower than 1 cm² by 1/area. A sinus's
  "area" is its neck's, so each sinus's whole cavity wall was 68-100× stiffer than stated. With that rule and the
  engine's time stepping, the calculator matches the engine's whole ũ within 0.06 bars.
- **300 random tubes:** the calculator in engine form against the engine, median worst 0.03 bars. All 271 with walls
  or losses pass every test.
  - The 11 failures are all rigid with every loss off.
  - With a 4 s record, 5 pass.
  - In the other 6, the lossless settings differ by a hair of damping on 3-45 Hz-wide resonances. A real mouth's are
    50-300 Hz wide.
- **The engine as used was 3.1-4.8 bars off his smooth mouth's physics** on his 10 sounds:
  - 40 steps: up to 4.3 bars;
  - sinus walls: up to 4.8;
  - network: up to 1.8;
  - time step: up to 1.1.
- **Fixed in the engine ([bun]; the normal build bit-identical by SHA-256):**
  - an option for the side spaces' walls to keep their own stiffness;
  - a 160-section build. Two bugs blocked it:
    - the solver's fixed capacity;
    - side-space codes colliding with sections ≥ 100, which put the cheek in the nose.
  - With these, 9 of 10 sounds are within 0.5-1.2 bars. The 2nd n's deep 5.6 kHz notch is 4.8 bars off: the nose's
    19 sections. Step 6 checks whether his clip can see it.
  - The fixed engine runs at 9× real time.
- **Needs Da Boss's OK (RULE ZERO):** rendering him with the fixed engine. Not used for his renders until he answers.
- Not claimed as the squeak's cause: no listening A/B isolates it.

**12-16 02:05 to 06:25 UTC: One mouth Step 6: all the measurements of his clip.** A REPORT point:
docs/ONE_MOUTH_STEP6.md. Going on to Step 7.
- **The recording chain:** his clip came through a lossy codec.
  - a brick-wall low-pass at 15.5 kHz that also cuts the room's background;
  - 6 ms just before the 2nd t's release zeroed below the room's own floor;
  - a low cut near 50-80 Hz;
  - the background varies −6 to +8 dB across the quiet stretches.
  - Put through AAC settings that bracket it, a fake's readings move 0.15-0.3 dB typically, and 4-18 % by more than
    their error bar.
- **The room:** no sound in the clip ends abruptly, so the endings give only a bound: at least ~11-15 dB below.
  - A new test (each harmonic relative to the first, by how far the pitch glide slides it) detects rooms in fake
    recordings: 10 dB below plainly, 15 dB marginally.
  - His clip has the fingerprint, but also extra frame-to-frame spread that no room explains (breath noise, codec,
    movement).
  - Measured: at least ~15 dB below, not more exactly. At 15-20 dB below it would ripple each harmonic 0.6-1.1 dB,
    2-3 error bars at low frequencies. Step 7's fakes must include it.
- **Starts and stops:**
  - his voice starts in 8-12 ms, 4-22 % sharp; his fades end with H1−H2 up 2-13 dB;
  - voice onset times 25 / 46 / 55 ms;
  - the ɕ rises in 9 ms and falls in 26 ms.
- **Joins:** releases take 9-19 ms; closing into a nasal and the glide take 30-42 ms. m→ũ overshoots.
- **Hiss and bursts** in third-octaves to 15.5 kHz with error bars. p peaks at 1.6-2.5 kHz, the t's at 3.2-6.4 kHz,
  the ɕ at 3.2-5 kHz.
- **Step 5's question:** the 2nd n's 5.6 kHz notch is invisible to the clip (all at the background), so the engine's
  19-section nose does not matter there.
- Lost: one hour. The first room run stalled (4 workers each with multithreaded maths on 4 cores). It was rerun with
  one thread per worker: 1 minute per fake.

**12-16 06:25 to 11:26 UTC: One mouth Step 7: the proof on fake recordings.** A STOP point, reported:
docs/ONE_MOUTH_STEP7.md.
- **Near the answer** (Fisher information, 112 unknowns, his 2153 harmonics):
  - his clip pins the size to 0.17 % (0.33 % with the tube's length free as well);
  - the vowels' widths to 0.6-6 dB; the m's inside not at all (its lips are shut).
  - The main confound is each sound's pulse against its widths.
- **A fake made by the engine** (his own closure times, LF pulses), measured by Step 1's pipeline and read back:
  - away from the joins, the error bars are honest and the 3-bar margin keeps the true mouth;
  - frames within 20 ms of a join misfit 33× (two shapes in one window). His consonants are pinned only through
    their joins, so the game must make the joins.
  - The fake's error bars came out half of his: he varies more than a steady mouth.
- **Through a room or a codec** (time domain), the true mouth has 3-11 % of its values beyond 3 bars: the margin
  would throw it out. The size still comes back within 0.4 %. This backs the error-bar widening; still Da Boss's
  call.
- **Confounds on purpose:**
  - the microphone's colouring and the pulse's shape can hide and move the size ~0.5 %;
  - walls, nose and sinuses come back cleanly;
  - a tube longer than its size says is read as a bigger mouth: the game needs the tube's length as its own
    unknown.
- **Every size, 4-20 cm:** one dip, at the true size; every other size is worse by far more than a reading could
  miss.
- **The grain:** held-back cycles choose it correctly on fakes. With fine detail, half the cycles admit
  look-alikes (size 1-2 % off) that the other half exposes, and a fit that only walks downhill can stall at them.
- **200 blind starting mouths** (size 4-20 cm, the tube's length, every width, wall, nose and pulse random; 113
  unknowns):
  - **no look-alike:** no start ended at a mouth of another size or length that fits as well. Every end within
    +500 has the true size within 2 % and the length within 3 %; the best really different mouth is +737 worse.
  - **But a downhill fit rarely finds the true mouth:** 1 of 200 did, and only starts within ~10 % of the true
    size got near. The game's spread of candidates and its rounds are needed; one fit is not enough.
- Lost:
  - about 20 minutes to a bug (the shapes' order differed between worker processes, so the error bars were matched
    to the wrong unknowns). Fixed; the affected run was redone.
  - about 1¼ hours to a memory leak (a cache of the head's sound grew without bound; 8 starts crawled at 2-4 GB
    each). Fixed by bounding the cache; those 8 starts were rerun.
  - a few minutes to the summary's writer crashing half-way (numbers of the wrong type); the file was repaired
    with all 200 starts intact, and the writer now writes the file whole.

**12-16 11:29 to 13:25 UTC: Step 7.5b, the real folds in place of the LF pulse** (docs/ONE_MOUTH_STEP7.md,
section 7.5b). Within Step 7 (the workplan's fakes are "each with folds"); no new rule, nothing adopted.
- **A fake made by the ledger's folds** (r5 on the known mouth's whole anatomy, tuned to his pitch at each of 131
  frames), read with Step 7's LF model:
  - the folds' flow carries ±5-14 dB ripples at the tube's resonances (the tube pushing back); the nearest LF
    pulse is 3.7-6.5 dB rms off;
  - the true mouth with its best LF pulses: 14.7× his noise, 33 % of values beyond 3 error bars;
  - fitted with LF: size +3.5 % (21 error bars), widths moved a median 5.7 dB.
  - **So the game must move each candidate's own folds against its own tube.** My fast-pass proposal (a pulse
    family measured apart from the mouth) is withdrawn as written.
- **These folds never settle on the template's ɹ and ɐ˞** (jitter 0.7-0.8 %, 3-5 dB from one 3-cycle frame to the
  next, with no noise at all); on ũ, iː, n, m they are steadier than he is.
- **A harmonic-balance flow solver** (one steady period at once, the tube as its impedances): it reproduces the
  full pass's flow to 0.03-0.26 error bars rms.
- **But the folds' motion depends on the tube.** With frozen openings, ũ and m are within 0.5 bars, iː and an n
  within ~1.9, and an n near the folds' threshold misses by 26. No shortcut that freezes the folds is safe
  everywhere.
- **Near the answer with the folds** (the Fisher information through the full pass itself, 93 unknowns, 120
  frames): the numbers look far tighter than with LF (size 0.06 % against 0.27 %). **But the derivatives fail a
  half-step check:** clean on the iː, noise on the ã and the folds' rest gap, nonlinear on the ũ, m and damping.
  **Not claimed as bounds.** With real folds his sound responds roughly to the mouth in places, so uniqueness with
  the folds must be shown by blind recovery (the game's way), not by slopes.
- **Warm starts:** a candidate's folds started from a neighbour's settled state match a cold run to 0.003 error
  bars after 0.2 s. The full pass then costs 0.5-0.8 s per frame, about 5× less.

**12-16 13:27 to 14:25 UTC: Step 7.2, a first piece: the game's inner search with the real folds, on the ũ**
(docs/ONE_MOUTH_STEP7.md, 7.2). On a folds-made fake of the known mouth's ũ; nothing touches his clip, nothing is
eliminated.
- The inner search moves the ũ's widths, velum and the folds' push, rest gap and damping (each frame's stiffness
  gives his pitch to 0.02 %); every try is the full pass, warm-started.
- **The widths are found downhill** (from 1.7 dB off: 0.94 per value, as good as the truth).
- **The folds' settings are not:** from settings 20 % off, the search bends the widths up to 5 dB to compensate
  and stalls at 6-7 per value (17-23 % of values beyond 3 bars). A game using it would throw out the true mouth.
  So the inner search must spread its tries over the folds' settings.
- A mouth 8 % too big reaches 2.0 per value on the ũ alone: one sound does not pin the size; the later rounds
  must.
- **Cost:** 4-10 minutes per sound per fold setting, so the game as written would take weeks here. Options
  (smaller game; emulators, as history matching normally uses; a faster full pass) are Da Boss's call.
- Lost: one run of the search, to two flaws of my own (rejected tries overwrote the folds' warm state; pitch
  tuned only to 0.1 %). Fixed and rerun; the first run is kept (`step7_inner_search_first.json`).

**12-16 14:27 to 15:22 UTC: could an emulator stand in for the full pass? And the elimination rule's exact form**
(docs/ONE_MOUTH_STEP7.md, 7.2). Evidence for Da Boss's calls; nothing judged with it.
- A Gaussian-process emulator of the ũ's levels over the 12 inner-search unknowns, trained on 300 full-pass runs
  (40 minutes): it misses the full pass by 1.5 error bars rms (median 0.5) and states 1.0-1.1.
  - It ruled out **none** of the 19 mouths that fit, and two thirds of the misfits, in a first wave.
  - Its stated uncertainty is too small in the tails (2.1 % beyond 3 against 0.3 %).
- **The elimination rule needs an exact form.** "Every value within 3 error bars" would throw out the true mouth
  by chance 38 % of the time on the ũ alone, and 99.7 % over the whole clip. The summed misfit within its 3-sigma
  bound keeps it 99.7 % at any size, but needs every systematic error (room, codec) counted into the error bars.
  Da Boss's call; my recommendation is the summed form with the widening.

**12-16 15:24 to 16:34 UTC: Step 7.3's rest (wall regions, side spaces, shapes per sound) and a faster full pass**
(docs/ONE_MOUTH_STEP7.md, 7.3 and 7.2).
- **The grain, on fakes with and without each detail, judged by held-back cycles:**
  - one shape per sound: letting a sound's shape move within it is refused even when the mouth really moves (half
    his frames cannot pin the motion);
  - a side space the template lacks is found by its dip (2543 Hz against 2542) but not by its place;
  - wall regions are not seen at this size;
  - **a held-back difference must be large to mean anything:** on 5 noise draws, an unneeded finer grain moved it
    by −27 to +40. I propose keeping a finer grain only when it wins by about 80 (Da Boss's call).
- **A faster full pass:** on 26 frames, halving the step rate is 2.7× faster at 0.1-0.9 error bars rms (3.7 at
  worst). Every other saving (44.1 kHz, cutting the tube's echoes lower, fewer fold modes) is several bars off or
  silences the folds. One frame each had made 44.1 kHz look close; 26 showed that was luck. So a faster full pass
  gives a few times, not the hundreds the game needs.
- Lost time: the first grain launch was stopped (a mislabelled number); its workers kept running for a few minutes
  until stopped by PID. The wider full-pass check crashed in its summary once (a frame with one harmonic) and was
  rerun; it now saves before summarising.
- Started 16:34: Step 7.2's blind recovery, played as the elimination game in the proof's own LF-pulse world, on
  three fake mouths (bun-sized, 1.6× and 0.55×).

**12-16 16:34 to 17:10 UTC, and 12-21 19:19: the game as written, played on a fake (LF world)**
(docs/ONE_MOUTH_STEP7.md, 7.2). The run stopped when the session's credits ran out (12-16 ~17:10), after the
first fake; resumed 12-21.
- Bun-sized fake: 1000 spread-out starting mouths. 3 made the ũ; refilled near them, 134 were alive (sizes
  0.99-1.14×). **None made the four iː's** (best 1870 against 1403), though the true mouth passes every round.
- Why: the iː's pin the size to ~1 %, the length to ~2 %, the nostrils to ~±15 % and several more numbers at once.
  A random mouth hits all of them about once in a million. With fixed anatomies, the game needs millions of
  candidates per round.
- Ways out (Da Boss's call): new candidates made by moving survivors downhill in their anatomy; emulators; a
  lenient early margin. The first was tested next (below).

**12-21 19:23 to 21:03 UTC: the game with new candidates moved downhill (option (a), a test, not adopted)**
(docs/ONE_MOUTH_STEP7.md, 7.2).
- After each round, the 12 best candidates (survivors or near-misses) are moved downhill in their anatomy and every
  played round's sounds, and join as new candidates. 500 starting mouths, three fakes, the summed 3-sigma rule.
- **The game now finds the mouth on all three:** the true mouth survives every round, and 82-91 survivors are left
  after the whole clip, close around it: −1.0 to +1.5 % in size (bun-sized), −1.6 to +1.2 % (1.6×), −13 to +9 %
  (0.55×). The truth is inside every survivor range but one (the 1.6× fake's sinuses, at the edge).
- The best survivor, fitted with everything free: size −0.10 % (bar 0.26 %), 0.00 % (0.15 %), +3.4 % (1.9 %). 23 of
  its 24 anatomy numbers are within 2 stated bars; 12 of 24 within 1 (16 expected), so the bars are a little
  optimistic, most on the small mouth.
- A small mouth is pinned far less well: its resonances sit where his harmonics are few.
- 22-48 minutes per fake on 4 cores, in the LF world. With the real folds this game would still take weeks.

**12-22 02:52 UTC: Da Boss: "Build the game".** The recommended way, as written into docs/ONE_MOUTH_WORKPLAN.md,
Step 8. Building it now: the widened error bars first, then the candidates' own sounds with the real folds, then
round 1 (the ũ) on a folds-made fake before his clip.

**12-22 02:52-05:30 UTC: building the game.**
- **Error bars widened** by the room's and codec's share (approved): measured per sound and band on Step 7.6's fake.
  The true mouth stays within the 3-sigma bound in every round through every chain tested. On his clip the lowest
  harmonics' bars widen most (0.27 to 0.95 dB). `docs/ONE_MOUTH_GAME.md` section 1.
- **Each candidate makes its own ũ with his real folds** (`step8_folds.py`): built and tried on a folds-made fake
  before his clip. **It fails: both versions would throw out the true mouth** (190 and 252 against a bound of 147;
  the true mouth scores 76).
- **Why:** the model's folds are perfectly steady, and above 2 kHz their sound has a deep dip that slides one
  harmonic per 2 % change of any fold setting. So his sound pins the fold settings to about 2 %, among false dips.
  Below 4 kHz the search works (59-66 against the truth's 52, bound 107), but the low harmonics barely depend on
  the folds.
- **Two findings about the fold model:**
  - its grid along the folds (16 points) is too coarse; 64 points settle. The coarse grid makes the same sounds
    with other settings (0.3 per value), so verdicts on the mouth stand, but the fold settings it reports are not
    his;
  - the ledger's turbulent push on the folds has been off in every full pass. On, at the jet's full pressure, it
    halves the fold settings' grip on the upper harmonics and gives his jitter, though not his shimmer.
- Nothing has been run on his clip. `docs/ONE_MOUTH_GAME.md` section 2.

**12-22 05:27-07:25 UTC: "Approve both" carried out.**
- **The 64-point folds are built and used.** With them the narrow hole is gone: the folds' sound changes smoothly with
  their settings (the 16-point grid's flow separation jumped between grid points).
- **His unsteadiness is measured** per sound (jitter, shimmer, frame-to-frame by band), and the model is read through
  his background and Step 1's own pipeline. The jet's turbulent push reaches his jitter, shimmer and 2-8 kHz
  unsteadiness together for some mouths and folds, not all: it depends on the mouth. Near his levels it barely moves
  the averaged harmonics. The engine's breath noise (aspiration) is added.
- **The inner search works now** on the 64-point fake: the true anatomy 71 (the truth itself 76, bound 147), every
  slope from the full pass. About 19 minutes per candidate per core.
- **But the ũ alone keeps sizes ×0.90 to ×1.25** when the folds are free: other folds with a bent tube make the same
  ũ. The later rounds (the same folds and anatomy for every sound) have to do the narrowing.
- `docs/ONE_MOUTH_GAME.md` sections 3-4. Nothing has been run on his clip.

**12-22 19:41-22:20 UTC: round 1's first wave on the fake; three listening tests (`reference/archive/README.md`).**
- **Wave 1 on the fake** (256 starting mouths over every size, proportion, nose and side spaces), about 28 minutes per
  candidate on 4 cores, ~29 h in all. At 20 of 256: three survive, tubes 8.9 / 9.8 / 11.1 cm (the truth 9.7).
- **onemouth1** (Da Boss asked to hear the mouth): the test mouth's ũ with his real folds, steady and unsteady, and
  the first survivor. Every sealed prediction right: none like him, "oo"-like, straight and machine-like. Da Boss: the
  push and breath sound "like an extra layer of artificial sounds on top", "just tones".
- **onemouth2:** his own cycle repeated is "so, so much better and more organic"; "the only uncanny thing about it is
  how perfectly regular it is". So "just tones" is in each cycle's shape, not in its variation.
- **Measured:** the test mouth (never fitted to his clip) is 16 dB too strong at 1-2 kHz and 10 dB at 2-4 kHz against
  his ũ (misfit 5886, bound 147); his ũ has almost nothing above 2 kHz.
- **onemouth3** (each cycle's levels and timing swapped, all equally regular): his levels with the mouth's timing
  sound organic, the mouth's levels with his timing "pure tones". **The levels carry it**, and they are what the game
  measures: a mouth that survives his ũ must be within his bars there (1.9 dB at 1-2 kHz). Smaller parts: the timing
  within each cycle (his own still best; the game does not measure it) and the regularity (the per-survivor
  unsteadiness).

**12-22 22:20 to 12-23 19:35 UTC: round 1 on the fake, done (`docs/ONE_MOUTH_LEDGER.md`).**
- **The wave (256 mouths over every size 4-20 cm):** 19 survive, 7.5-16.1 cm; every mouth under 6 cm or over 17 cm is
  out. The session's worker restarted once (02:05); nothing was lost, the wave resumed at 02:09.
- **New candidates near the 12 best:** 11 survive, misfits 69-102 (the truth itself 76), sizes 7.9-14.4 cm. The best,
  9.71 cm, is the closest to the truth's 9.7. On the ũ alone the size stays open (x0.81 to x1.49): the later rounds
  narrow it, as planned.
- **The unsteadiness fitted per survivor** (on the best): a known unsteadiness rendered from the truth's mouth is
  matched within its spread on all six measures (jitter, shimmer, frame unsteadiness by band); the levels then
  rechecked with each bar raised to the survivor's own spread: 74.4 against the bound 147, it survives.
- A fix: the search's settled folds are now saved, so a refinement continues from the same vibration (one refinement
  here started from rest into another vibration; its verdict was not used).
- Next, as decided: his clip's wave (about 21 h), then its survivors the same way, then the ABX, then STOP.

## Morning report (draft; updated as the night goes on)

### 12-15 night: the one mouth (newest; start here)

**Where it stands:** Steps 0-7 of docs/ONE_MOUTH_WORKPLAN.md are done, on your "go ahead and start", and Step 7
went on with his real folds in place of the textbook pulse (7.5b) and a first test of the game's inner search
(7.2). The game itself waits on your calls below. Nothing to listen to yet: listening comes at Step 8, which needs the game (and your call on its fast pass).
1. **Step 1, his clip's yardstick:** every harmonic of every 3 cycles has an error bar (0.3 dB at 250 Hz, about 3 dB
   at 3-5 kHz).
2. **Step 2:** the engine needs a 4× finer time step for a mouth his size (it was bending his resonances by up to
   7 %).
3. **Step 3, the detail audit:**
   - **The folds** need real 3D tissue plus the air's turbulent push on them. Every simpler fold model makes
     "straight up tones" at every setting: the squeak's likely cause, by test, not yet heard.
   - **Below the folds:** a branching airway tree.
   - **The nose:** both passages, its folded lining and the sinuses.
   - **Around his mouth:** his head (a sphere is enough).
   - **In his mouth:** its side pockets.
   - **The walls:** three values are enough (throat, mouth, nose).
   - **The hiss** must scale with his size.
   - The ledger with all its evidence: docs/ONE_MOUTH_DETAIL.md.
4. **Step 4, the calculator** (docs/ONE_MOUTH_STEP4.md): built to the ledger and tested.
   - It gives any mouth's exact sound in 8 ms: about 80,000 mouths an hour.
   - The folds (r5) are coupled to it for the full pass.
   - It found that a smooth mouth needs 160 slices, where the engine has 40 steps.
5. **Step 5, the calculator against the engine** (docs/ONE_MOUTH_STEP5.md):
   - They agree: 271 of 271 random tubes with walls or losses pass.
   - But the engine as used was 3-5 error bars off his smooth mouth's physics: its 40 steps, and a rule that made
     his sinus walls 68-100× too stiff.
   - Both are fixed in the engine (a 160-section build and a new option). He is within about 1 error bar on 9 of
     his 10 sounds.
6. **Step 6, his clip measured** (docs/ONE_MOUTH_STEP6.md):
   - It came through a lossy codec (a 15.5 kHz wall).
   - Any room is at least ~15 dB below his voice; its exact strength can't be measured from this clip.
   - How each sound starts, stops and joins the next, and the hiss and bursts, are all measured.
   - The fake recordings for Step 7 must carry the codec, a room and his background, as his clip does.
7. **Step 7, the proof on fake recordings** (docs/ONE_MOUTH_STEP7.md):
   - On fakes, his clip's numbers give back the mouth that made them, size included (one dip over 4-20 cm).
   - **No look-alike mouth:** 200 blind starting mouths found none of another size or length that fits as well.
   - **But one downhill fit is not enough to find it** (1 of 200 did): the game's many candidates and rounds are
     needed.
8. **Step 7.5b, his real folds in place of the textbook pulse** (docs/ONE_MOUTH_STEP7.md, 7.5b):
   - **The folds' pulse carries his tube's own ripples,** which no textbook (LF) pulse can make. Judged with LF
     pulses, a folds-made fake gives the wrong mouth (3.5 % off in size). So the game must move each candidate's
     own folds against its own tube, as the workplan already says.
   - **Freezing the folds' motion is not safe** (an n near the folds' threshold misses by 26 error bars), even
     though a new solver for the flow alone is exact.
   - These folds never settle on the template's ɹ and ɐ˞: a candidate's sound can be a spread, not one value.
   - With the folds, his sound responds roughly to the mouth in places, so slope-based bounds fail (tried; not
     claimed). Uniqueness with the folds must be shown by blind recovery, the game's own way.
   - The full pass can start each candidate's folds from a neighbour's settled state: ~5× cheaper, the same
     answer to 0.003 error bars.
9. **Step 7.2, a first piece: the game's inner search with the real folds, on the ũ:**
   - it finds a candidate's ũ widths downhill, but not its folds' settings: from folds' settings 20 % off it
     settles on a false match and **would throw out the true mouth**. It must spread its tries over the folds'
     settings;
   - one sound alone does not pin the size (a mouth 8 % too big nearly passes the ũ), as the plan expects;
   - **at 4-10 minutes per sound per fold setting, the game as written would take weeks on this machine.**
   - An emulator (history matching's usual stand-in), trained on 300 full-pass runs, was safe in a first test:
     it ruled out no mouth that fits.
   - **The elimination rule's exact form matters:** read as "every value within 3 error bars", it would throw out
     the true mouth over the whole clip 99.7 % of the time.
   - **Two things the game must do:** make each join (the consonants are pinned only there), and carry the tube's
     length as its own unknown.
10. **Step 7.3's rest and a faster full pass (12-16 afternoon):**
   - the grain the clip supports on fakes: one shape per sound, the walls in one region, a missing side space found
     by its dip but not its place. A finer grain should win on held-back cycles by about 80 before it is kept
     (chance alone moved it by up to 40);
   - the full pass can be made 2.7× faster at under 1 error bar rms (half the step rate); nothing cheaper is safe.
     So option (c) for the game's size gives a few times, not hundreds.
11. **The game as written, played on a fake (LF world):** it ended with **no survivor** after the four iː's,
   though the true mouth passes every round. Candidates with fixed anatomies are far too sparse once a round has
   many values (about one in a million lands close in every number). New candidates must be made another way.
   **With new candidates moved downhill in their anatomy (a test), it found the mouth on all three fakes:** the
   survivors closed to within about ±1.5 % of the true size (±10 % for a small mouth), and the stated error bars
   held in 23 of 24 cases. This is in the proof's LF world; with the real folds it would still take weeks.
   - **A room or codec like his would make the margin throw out the true mouth** (3-11 % of values beyond 3 bars).
   - The microphone's colouring and the pulse's shape are the confounds to watch. The size is robust to both.

**Decided 12-24 ("Replay with all four"):** margin about 5 for the ũ's grain; round 1 on his clip replayed with the
push, lips, tongue and soft palate free to move across the ũ for every candidate (WORKPLAN Step 8). Each candidate:
its still fit, the whole search with movement free, and a fit continuing from the still one; the better of the two
by the judge. About 3.5-4 days on 4 cores (time no object, Da Boss 12-23).

**12-24, movement within a sound, built and tested** (ledger, "Movement within a sound"): on fakes it finds a his-size
movement (the soft palate, −0.102 of −0.1) from the game's own starts and keeps nothing where nothing moves; on his
clip's two trustworthy mouths of the paused round, the push rises across the ũ (55-74 better on the held-back
cycles), then the tongue and lips (35) or the soft palate (0). Pending Da Boss: the margin for the ũ alone (about 5;
the 80 was for the whole clip and cannot be met here) and which movements the replay of round 1 gets.

**Decided 12-24 ("Build the movement"):** each sound may move within itself (the air push, and the mouth along a real
mouth's own movements), tested on a test recording first, kept on his clip only where the held-back cycles show it;
round 1 on his clip replayed with it. His clip's wave paused at 58 of 256 (the machine restarted at 01:04 UTC and
stopped it; every finished candidate saved).

**Da Boss 12-24, on his ũ changing partway through (not yet a decision):** "there are a lot of reasons this could be
happening. He could just be pushing more air out in that last half, or maybe his little mouth did move a bit in the
middle- I think that, ideally, the bun mouth we're making shouldn't just mimic the sounds as a macro, but also all the
individual little delicate bnuy mouth movements that go into each sound."

**Decided 12-23 (Da Boss: "let time be no object for bnuy"), after the estimate of weeks to a month or more for Steps 8-9:** no step is cut short or simplified to save time.

**Decided 12-22 ("Keep the plan"), after onemouth1-3:** the plan stays as it is (the fake, then his clip, then the ABX, then STOP); whether the timing within each cycle matters is checked at the ABX, on the best survivor of his clip; adding it to the game's measure would come back to Da Boss.

**Decided 12-22 ("Approve both", second time):** his unsteadiness is fitted per survivor (push strength, push range, breath noise to his jitter, shimmer and unsteadiness; levels rechecked with each bar raised to its own spread where larger); round 1 runs in waves, the first of 256 starting mouths, then new candidates near the survivors.

**Your calls (12-22, 07:25):**
1. **His unsteadiness per survivor, not before the game.** It cannot be set once for everyone: how irregular the folds
   sound depends on each candidate's mouth and folds. Near his levels it barely moves the averaged harmonics, so the
   search runs on steady folds, and each survivor gets its own push strength, push range and breath noise fitted to
   his jitter, shimmer and unsteadiness. Its levels are then rechecked with each bar raised to its own spread where
   that is larger. (Raised, not added: his bars already hold his own unsteadiness, and adding would count it twice.)
   Recommend yes.
2. **Round 1 in waves.** The ũ alone narrows little, and each candidate costs about 19 minutes on one core: 1000
   starting mouths would take about 80 hours. Recommend a first wave of 256 spread over every size, proportion, nose
   and side spaces (about 20 hours), then new candidates near the survivors (as approved). Fake first, then his clip,
   then the listening test and STOP.

**Decided 12-22 ("Approve both"):** the folds' grid becomes 64 points along the folds; option (a): finish his folds' unsteadiness first (jitter, shimmer, frame-to-frame spread matched to his), then compare his frames with each candidate's average, its own spread counted in the bars.

**Your calls (12-22, 05:30), before round 1 can be played honestly:**
1. **The folds' grid: 64 points along the folds instead of the ledger's 16.** 64 is settled (it differs from 128 by
   1.3 over 46 values); runs take 2.5× as long. Recommend yes.
2. **How the game handles the folds' fine structure above 4 kHz.** Options:
   - (a) **finish the ledger's folds first:** set their irregularity (the turbulent push, or whatever Step 3a's
     open item needs) so the model's jitter, shimmer and frame-to-frame spread match his; then compare his frames
     with each candidate's average, its own spread added to his bars (Step 7's item 9). Expected: the narrow hole
     widens and the search can find it. A few hours of work. It also bears on the squeak.
   - (b) keep the folds steady and search harder: the ũ below 4 kHz for everyone, then a fine sweep of the fold
     settings for the survivors. Many hours of computing; untested.
   - (c) a library of the folds' sound over thousands of settings, computed once; each candidate looks up its
     nearest and polishes. About 10 hours up front; untested.
   - Recommend (a): it follows the ledger (Step 3a found his irregularity is the jet's turbulence), it brings the
     model closer to him, and it tackles the search at the root. Adding a candidate's own spread to the bars
     changes the yardstick, so it is yours to decide.

**Decided 12-22 ("Build the game"):** new candidates moved downhill; the summed 3-sigma rule; the error bars widened by the room's and codec's share; his real folds with warm starts at 88.2 kHz; an emulator only with its uncertainty added, survivors rechecked by the full pass; the grain margin of about 80. Written into docs/ONE_MOUTH_WORKPLAN.md, Step 8. Still open below: the fixed engine for his renders.

**Your calls, when you're back:**
- Steps 3, 4, 5 and 6 were report points. I treated them as reports, as you asked, and kept going.
- **Widening the error bars by the room's and codec's share (now backed by Step 7):** through a room or codec like
  his, the true mouth has 3-11 % of its values beyond 3 bars, so the margin would throw it out. I propose widening
  each error bar by the chain's measured share. That changes the yardstick, so it waits for your yes.
- **The fast pass (Step 4 report, section 6), revised:** "any pulse at all" can rule out no mouth, and my
  proposal "any pulse real folds could make" is withdrawn: Step 7.5b showed that the folds' pulse depends on the
  mouth they push against. The options:
  - (a) no fast pass: every candidate gets the full pass, about 0.5-0.8 s per frame with warm starts;
  - (b) a fast pass that solves the folds' motion and the flow together (harmonic balance; the flow half is
    built and exact), checked against the full pass on fakes, its measured error added to its margin.

  Nothing is used until you say which.
- **The game's size (new, Step 7.2's first piece):** with the folds in it, the game as written would take weeks
  here. The options:
  - (a) a smaller game: fewer candidates, placed where earlier rounds leave room;
  - (b) emulators, as history matching normally uses: a statistical stand-in for the full pass, trained on a
    few hundred runs, its own uncertainty added to the margin, every survivor rechecked by the full pass;
  - (c) a faster full pass (harmonic balance of the folds and flow together).

  An emulator passed a first safety test on the ũ (no fitting mouth ruled out). A faster full pass was measured:
  2.7× at best (half the step rate, under 1 error bar rms), so (c) alone cannot carry the game. The game that found
  the mouth on three fakes took about 1300 sound fits each: with the real folds, roughly 1-3 days on this machine at
  one fold setting per fit, weeks if each fit must try several. Which, if any?
- **How the game makes new candidates (new):** the game as written (new candidates by small random moves near the
  survivors) ended with none on a fake whose true mouth passes. The options: (a) move survivors and near-misses
  downhill in their anatomy against every round played; (b) emulators; (c) a lenient early margin. (a) was tested
  on three fakes and found the mouth on all three (LF world). I recommend (a), with (b) for the cost. Which?
- **The grain's margin (new):** a finer grain (more width regions, wall regions, side spaces) is kept only if it
  predicts held-back cycles better by more than chance. Chance moved it by up to 40 on these fakes; I propose a
  margin of about 80. Which margin?
- **The elimination rule's exact form (new):** "more than 3 error bars off" read as "any one value" would throw out
  the true mouth over the whole clip 99.7 % of the time. I recommend the summed misfit within its 3-sigma bound
  (99.7 % safe at any size), with the room and codec counted into the error bars (the widening above). Which
  form?
- The fixed engine (Step 5 report): 160 sections, and the sinus and pocket walls at their stated stiffness. Not used
  for his renders until you say yes.

### Earlier (12-08 and before)

**Your last verdict on the target:** every n and m is still heard as L ("La La Lillies"), in every version since
November. Your verdict on footing1.wav (the ladder) is pending. Nothing has been heard since, so nothing has moved
by your ear yet (rule 8). His baseline (models/trial_fixN_mouth.json) is untouched; everything new is a labelled
candidate.

**In one line:** VTL Prince (VocalTractLab's mouth shrunk to his size, his buzz, his nose) went from the current
mouth's 7.7 dB mean tone error to **4.5 dB** (v18e), with every n a sealed tongue-tip closure on his timing and no "l"
heard by the recogniser. Whether your ear still hears L is the one thing that matters now.

**Start here (day, 12-08): day1.wav** (his | current mouth | **VTL Prince v19e**): v18e with the faults found today
removed (the last n was an m with a pop, a double release in the first n, two clicks). Then day1_nose.wav (the
nose's length, your call) and day1_fixes.wav (v18e | v19e). The files below are the night's steps, superseded.

**Start here (night; about 5 minutes; every file's predictions are sealed in reference/archive/README.md):**
1. **morning18.wav**: his | current | v18c | **v18e**: the best so far. Does any n or the m say N/M now?
2. **morning18_nose.wav**: his | v18e with the nose at 1.9 cm (now) | 1.6 cm | 1.3 cm (the baseline's own). The m's
   hum and the last n's colour want the shorter nose, the first two n's the longer. Which is most him? (problem 36)
3. **splice3.wav** (diagnostic): 1 his clip | 2 his clip with v18d's murmurs | 3 v18d with his murmurs | 4-5 the same
   plus 40 ms after each release. Piece 2, N or L? That says whether the L is still in our murmurs.

**The night's steps, newest first** (each file's piece 3 is the one before's piece 4):
- **morning17.wav**: v18b | **v18c** (a closer "ee"; the r voiced like the m). 4.7 dB.
- **morning16.wav**: v18 | **v18b** (the m voiced by his "ã"'s cycles, not the darker, fewer "ar" ones). 5.1 dB.
- **morning15.wav**: v17 | **v18** (three n's re-shaped by a wide search). 5.6 dB.
- **morning14.wav**: v16 | **v17** (the movements into and out of the n's retimed to his). 5.8 dB.
- **morning13.wav**: v15 | **v16** (his recorded voice cycles: spoiled edges out, the rest in step with his clip). 5.8 dB.
- **morning12.wav** (v15: every closure on his timing), **morning11.wav** (v14), **morning9.wav** (v11 vs v12: which
  "ee"; v12 keeps his top octave), then morning10, 8, 7, 6, 5, 4 (v13 back to v6).

**Older or diagnostic:** morning13_nose (the nose question with v16), splice2 (as splice3 with v12),
morning11_held (Hummy Bnuy H1: a held mmm/nnn from v14; v18c's held numbers are in the log at 11:34), morning1-3,
splice1, footing1 (the ladder; your verdict on it is still pending).

**What I did:**
- Wrote the 9 stagnation rules (BUILD_RULES §0), the open-problems register (now 31 entries) and this log.
- Capacity tests: the bun mouth with no bends can't make his n. Its tube is ~3x narrower than a mouth his size needs
  (0.3-0.8 cm² vs 1.9-2.7); widened x3 it can make his m (morning2) but still not his n.
- Built "VTL Prince": VocalTractLab's human 3D tongue, jaw and lips shrunk to his size, its vowels fitted to his
  inside its own ranges, his timing, his buzz, in his engine. Then, step by step (v3 -> v6):
  - a rabbit nose and long soft palate, fitted to his four murmurs (every murmur we'd made had 16-23 dB too much
    4-8 kHz through the nose);
  - his nasal vowels (his ã and hummy u are nasalised; VocalTractLab shuts the velum);
  - his 5.5-7.5 kHz notch: every voiced sound of his has one and none of ours did; with it, our band balance matches
    his for the first time (4-8 kHz 5.6 % vs his 5.3; the current mouth 8.0);
  - a faster tongue tip: VocalTractLab's slow tip made a brief l before the last n (the recogniser heard it); v6 has
    none anywhere ("nanamuːnii"; his "nanʌmuni").
- Tried and left out (logged): a fitted ɹ and an unsealed second n (both measured closer, but both heard as "l" by
  the recogniser); a tongue-only n (fixes F2 at the release, ruins the murmur); a wider velum, a shorter throat,
  20 tongue positions for the first n (none fixes its 1-2 kHz).

- Found that one nose can't make all four of his murmurs: a nose fitted to his first n alone makes it (and the m,
  with its mouth re-shaped; the last n too), which v6's couldn't. That's v8 (morning5). With that nose, a sealed
  mouth shape makes his second n too (the tongue already heading for the "ar"): **all four of his nasals matched by
  one model for the first time**. That's v9 (morning6): mean tone error 6.8 dB (current 7.7), every n heard as n.
- Found that every n of ours ended in a stop: VocalTractLab shut the velum 20-30 ms before each release (moved to
  close at the release in v10), and fitted his "ee" and "ar" mouths with the new nose: v10 (morning7), 6.1 dB.
- Found that tonight's held tests had no head (the render's head filter lifts 2-4 kHz 3-5 dB) and the vowel fits
  never looked above 4 kHz, so v10/v11's "ee" lost 12 dB of its top octave. Re-fitted with both: v12 (morning9).
- Re-fitted the m and the "ũ" with the head (the "ũ" was 6-12 dB too dark at 2-8 kHz, with the velum half as open):
  v13 (morning10), 6.4 dB; the m's release now has his 1-2 kHz rise.
- New measure, `rise.py`: how abruptly each n/m releases (an n's spectrum jumps, an l's glides). v12/v13 are close
  to his at the n's; the current mouth's m and last n barely jump.
- Fitted his "ũ" too: v11 (morning8), 6.0 dB. The current mouth's last n runs straight into the "ee" with no jump
  at the release (-2 dB; his -28), as an l does; v11's has his jump (-26).
- Left out on purpose: his "ɹ" matched (its resonances are an l's; every matching shape is heard as "l"); a joint
  nose re-fit (no gain, outside the caps); the first n shaped to release into his F2 (worse in context).
- Timing matched to his clip (v15, morning12): his m starts 35 ms before its label (his "ɹ" is mostly m); every
  closure, release and velum movement put on his measured instants.
- **Found that the voice we play was spoiled at the edges** (v16, morning13): his recovered buzz carries his mouth
  moving into or out of each nasal in every sound's first and last ~20 ms, and the pools were played as a loop, so
  those cycles landed anywhere (v15's m started on them: 15-20 dB dark). v16 leaves them out and plays his cycles in
  step with his clip. Vowel resonances closest yet (the "ũ"'s F2 1307 Hz, his 1319).
- **Found what weakens every murmur's hum (2nd tone)**: nose B's length (x1.46 the baseline's). The baseline length
  gives all four his 2nd tone and brings the first n's 1-2 kHz excess back: morning13_nose, your call.
- **Retimed the movements into and out of the n's** to his formant tracks (v17, morning14): our first n let go over
  25 ms where his does in ~10 (F1 jumps, F2 flat): a glide is how an l opens. The second n now closes as gently as
  his. New `transitions.py`.
- Found his "ar" is r-coloured (F3 ~3.2 kHz, ours ~4.5); VocalTractLab can shape it but our engine's nose drags its
  F1 down; a wide search finds no shape with his F1 and his F3 together; still open (37).
- **Re-shaped three n's with a wide search** (v18, morning15): every one of VocalTractLab's 17 tongue/jaw/lip
  parameters searched at once inside its ranges (the old fits only moved locally). First n 4.5 -> 3.9 dB, second
  6.9 -> 6.1, last 4.1 -> 3.4; nothing else moved. The m's re-shape was better held, worse in the phrase: left out.
- **A closer "ã", and the "ũ" voiced from the middle of his "ee"** (v18d/e, morning18): mean 4.5 dB; the m's release
  jump back to -16 dB (his -21).
- **A closer "ee" and the r voiced like the m** (v18c, morning17): mean 4.7 dB; the "ee" 6.3 -> 5.0.
- **Voiced the m with his "ã"'s cycles** (v18b, morning16): the m has no recovered voice of its own and was
  borrowing the "ar"'s, which are darker and fewer. m 5.5 -> 4.1 dB, mean 5.1, the m's colour on his.
- **Tested the nose's length fairly** (open problem 36): the best mouth each nose allows, for every nasal. Nose B'
  (1.9 cm) wins for all three n's; the baseline length (1.3 cm) only for the m (its 2nd tone -6.6 dB, his -3.1,
  nose B' -11.3). The second n can't be fixed by any tongue shape with either nose: its throat sets its too-strong
  2nd tone (widening the throat behind it fixes the 2nd tone and darkens everything else). Open problem 38.

**Where v15 / v16 / v17 / v18 stand, by the numbers (advisory; your ear decides):** (v18b = v18 with the m voiced by
the "ã"'s cycles: mean **5.1 dB**, m **4.1**, the m's start 10.8 -> 7.7, m hum share / centre 60 % / 742 Hz, his 64 / 733.
v18c = v18b + a closer "ee" + the r voiced like the m: mean **4.7 dB**, "ee" 5.0, r 5.5.
v18e = v18c + a closer "ã" + the "ũ" voiced from the "ee"'s middle: mean **4.5 dB** (n 3.9, ã 2.8, n 6.1, ar 4.8, r 5.5,
m 4.1, ũ 5.1, n 3.4, ee 5.0))

| | current mouth | v15 | v16 | v17 | v18 | his |
|---|---|---|---|---|---|---|
| mean tone error in the phrase | 7.7 dB | 6.0 dB | 5.8 dB | 5.8 dB | **5.6 dB** | 0 |
| tone error, n / n / m / n | | | 4.5 / 6.9 / 5.5 / 4.1 | 4.5 / 6.9 / 5.5 / 4.1 | **3.9 / 6.1** / 5.5 / **3.4** | 0 |
| vowel resonances off his (F1-F3) | | 2.78 st | 2.30 st | 2.30 st | 2.30 st | 0 |
| first n's release, F1 / F2 / F3 off his (rms over 65 ms) | 97 / 606 / 351 Hz | 102 / 221 / 347 | 124 / 211 / 410 | **87 / 133 / 303** | 87 / 133 / 306 | 0 |
| murmurs' hum share < 500 Hz (n, n, m, n) | 49 / 51 / 53 / 38 % | 60 / 48 / 63 / 56 % | 56 / 45 / 68 / 57 % | 56 / 45 / 68 / 57 % | 57 / 47 / 68 / 55 % | 55 / 40 / 64 / 49 % |
| murmurs' bright share > 4 kHz | 4.8 / 10.5 / 4.8 / 13.9 % | 0.7 / 0.0 / 0.7 / 1.7 % | 1.5 / 0.0 / 1.1 / 0.7 % | 1.5 / 0.0 / 1.1 / 1.5 % | 1.2 / 0.0 / 1.1 / 1.4 % | 3.1 / 2.3 / 1.0 / 3.4 % |
| last n's centre | | | | 596 Hz | 684 Hz | 919 Hz |
| release instants vs his at 1-2 kHz (n, n, m, n) | -3 / 0 / -12 / -17 ms | +3 / +5 / +5 / +5 ms | as v15 | first n faster | as v17 | 0 |
| murmur re the vowel after it, 0.5-4 kHz | -12 / -24 / -16 / +1 dB | -14 / -11 / -27 / -7 dB (v13b) | | | | -12 / -15 / -23 / -7 dB |
| release rise 1-2 / 2-4 kHz, last n (steepest 2-4 kHz in 10 ms) | +4 / +7 dB (10) | +11 / +30 dB (25) | +16 / +31 dB (21) | +16 / +31 dB (21) | | +0 / +26 dB (28) |
| held mmm: hum / bright / H1-H2 | (morning1_held) | 66 % / 1.0 % / 14.2 dB (v14) | | | | 64 % / 1.0 % / 3.4 dB |

**Found in the night's last stretch:** the voice we play is his recovered buzz, and each recovered sound's first and
last ~20 ms carry his mouth moving into or out of a nasal (10-15 dB dark at 1-2 kHz). Played as a loop, those cycles
landed wherever the loop happened to be (v15's m started on them). v16 leaves them out and plays his cycles in step
with his clip. And: every nasal's 2nd tone is weak because nose B is 1.46x the baseline nose's length; the baseline
length gives all of them his 2nd tone but brings back the first n's 1-2 kHz excess (your call: open problem 36).

**Still wrong in v15 (v16 differences in brackets):** the second n (7.5 dB; his is bright with a strong ~2.15 kHz peak, ours can't be without
leaking into an l-like approximant); the "ɹ" 10.5 dB off (his is mostly the m already: open problem 30); F2 after the first
n's release starts ~370 Hz high and settles in ~50 ms (his flat); the m's and the held mmm's 2nd tone weak (H1-H2
14 dB, his 3.4: open problem 31); the "ũ" still 4-6 dB dull at 2-4 kHz with too strong a 2nd tone (problem 33); the
first n's first 20-30 ms lack his ~2.3 kHz peak; the m's first 30 ms are dark (v16: 15-20 dB -> ~5 dB); our closures
into the second and last n are abrupt where his darken over ~20 ms; (v16) the last n darker than v15.

**Decisions that are yours (RULE ZERO, rule 9, §5):**
- VTL Prince isn't a bun mouth; it's a shrunk human 3D mouth (a departure from your bun mouth). If it gets closer to
  his N, do we build on it, or bring its proportions into his bun mouth (its tube ~3x wider)?
- The nose's length: nose B (1.9 cm, x1.46 the baseline's 1.3) darkens the first n at 1-2 kHz but weakens every
  murmur's 2nd tone (the hum's 2nd harmonic); the baseline length gives his 2nd tone back and the 1-2 kHz excess with
  it. With the best mouth for each, nose B' is closer for the three n's and the short nose for the m. Which matters
  more to your ear? (open problem 36; morning13_nose)
- The voice-bank change in v16 (his cycles in step with his clip, the spoiled edges left out): adopt or not. And
  v18b/c/e's: for sounds with no recovered voice of their own, which of his cycles stand in (the m and r: the "ã"'s
  rather than the nearest-in-time "ar"'s; the "ũ": the middle of the "ee" rather than its phrase-final end).
- The rabbit nose (beyond ±15 %), the soft palate's narrowing, and the 5.5-7.5 kHz dip on the voice's path (a new
  element, standing in for the piriform fossae beside his larynx): adopt or not. The nose's recesses are close to
  hum2's, which you heard as "through a window".

**12-24 19:05 UTC.** The replay (started 18:18) runs. Built the moving ũ's renderer for after the round
(`step8_moving_render.py`): exact against the game's frames for any shape held (0.05 over 104 values), 6.0 for the
movement in time. Its check found that the game reads each frame re its own first harmonic, so how loud each frame
is never counts: his ũ gets 2.8 dB louder, and the push movement's loudness goes unchecked (mouth 0's push fits make it
4 dB louder; mouth 35's push with the tongue makes it 1.3 dB quieter). Numbers in the ledger. Brought to Da Boss:
keep each frame's loudness (one overall level for the ũ), redo the movement test on a fake made that way, then
restart the replay. The replay keeps running until he answers.

**12-24 20:02 UTC. Paused (Da Boss: "pause everything for a moment, I have an idea that could maybe speed this
up").** The machine had restarted on its own just before (up 1 min at 20:01), which stopped the replay: 0 of 256
candidates finished in its 1 h 40 min (none written; the first were due at about 60-81 min, slowed by the renderer and
loudness checks sharing the 4 CPUs). Nothing is running. Nothing was lost: all work was committed.

**12-24 20:12 UTC. Two decisions by Da Boss, written into the workplan (Step 8).**
- **"yes": each frame's loudness counts.** The flow is read in dB of itself, not re each frame's first harmonic,
  with one overall level per sound. The movement test is redone on fakes remade the same way.
- **The climb** (his idea, his words in the workplan). Instead of playing all 256 mouths in each round before the
  next round starts, the most promising mouth climbs: when it passes a rung, it and its slight variations go on to
  the next sound. When nothing passes a rung, the climb falls back a rung, and down to the ũ if needed. If it is
  trapped (passes up and falls back twice at the same rung), it is audited, and goes back to the ũ if no cause is
  found. Round 1 is played best first. The other mouths are played behind the leader on spare processors, and at
  the top every other mouth is played up the rungs until it fails (the uniqueness check, which he agreed to).
- Nothing is running. Da Boss is not done: he has more to add before work restarts.

**12-24 20:30 UTC. One mouth at a time, and the speed audit (Da Boss).** *"We just do one mouth at a time ... focus
everything on one mouth at a time, no matter what stage it is in"*: written into the workplan (all four processors
on the one mouth; nothing played behind it). Then *"Do a full code audit and bring back any bottlenecks, redundancies,
or anything that could be costing time. I don't want reduced detail"*: measured and written up in
`docs/ONE_MOUTH_SPEED.md`.
- A still candidate took 21 min: 116 evaluations of its sound, about 2.1 fold runs per frame for each.
- The folds' inner loop, laid out for the vector units, is 1.78× faster and identical to the last bit
  (`fold_loop_fast.py`).
- Other savings found: all four processors on the one mouth; fewer pitch corrections (3.4 runs per frame when
  judging); faster tube kernels; leaner measuring; a kernel cache; repeated judge runs; saving progress against
  restarts.
- All together, about 8× per mouth (my estimate). Nothing is built into the game yet; it is brought to Da Boss.

**12-24 21:42 UTC. The speed-ups built and checked (Da Boss: "I will give you the ok on that right now as long as
it amounts to no reduced quality").** Commit eda88e0. `scripts/onemouth/step8_speed_check.py` ran the same five
computations on mouth 18 with the old code and the new:
- **Four processors give the same numbers as one, to the last bit** (all five cases).
- **B, E, F, G: identical to the old code** (with the compiled tube products off).
- **D, the compiled tube products:** the kernels agree to 1.6e-16. The folds themselves turn out to be sensitive to
  the last bit: nudging the tube's kernels by 1e-15 moves the judge-rate levels by up to 0.026 dB (rms 0.005 dB) and
  the misfit by up to 0.16 of 402 (`analysis/onemouth/step8_roundoff_floor.json`). The compiled products sit inside
  that floor (0.016 dB). So "the same to round-off" means within this floor, not 0.001 dB as I had written.
- **One thing found on the way:** a moving frame's kernels were kept under its shape rounded to 12 digits, so the
  answer depended on when the kept kernels were cleared (0.013 dB on one slope). Now kept under the exact shape.
- **Timings, old code on one processor → all speed-ups on four:** a judge-rate flow 30.8 s → 8.3 s; two downhill
  steps of a still sound 208 s → 37 s; one downhill step of a moving sound 175 s → 26 s.
- Through a search, a last-bit difference grows the way any tiny difference does: after two downhill steps the
  misfit was 355.0 against 355.2. Whether whole searches still end at the same misfit is what the fake check tests.
- **Running now:** `scripts/onemouth/step8_speed_fake.py`. Six of round 1's fake mouths (109, 51, 189, 179, 18, 243)
  are searched again three ways and compared with round 1's records:
  - every exact speed-up;
  - plus the pitch guide (C);
  - plus the slope reuse (Broyden).

**12-24 22:16 UTC. The fake check: a bug found and fixed, and the search's own spread.**
- **A bug, fixed (commit 44b451d):** the new engine keeps each fold size's fast layout with the folds. A rescaled copy
  of the base folds (size exactly 1) could carry the base size's layout, which simulates the folds at the wrong size.
  It showed on mouth 109, which got stuck at its start (961 against round 1's 96), after its second start had used
  the ledger's size 1. The first five-case check had used one size only. Now fixed and checked against the old engine,
  including cold starts at three sizes.
- **The old arithmetic replays round 1 to the last bit:** mouth 109 at 96.0762802453247 and mouth 51 at
  106.45938441737782, both identical to round 1. It took 184 s and 135 s, against 802 s and 970 s. So the pool, the
  faster loop, the leaner measuring, the kernel cache and the reuse at the polish (A, B, E, F, G) change nothing.
- **The last-bit changes alone (the compiled tube products) move some searches' ends by chance:** mouth 109 +0.6,
  51 +0.3, 18 −6.2, 179 +6.4, 189 +50 (its search ended at 228 instead of 160), 243 +153 (far above the line).
  So the end of a search depends partly on chance, as in the first round itself. Next: a last-bit nudge with the
  old arithmetic, to measure that spread, and then the pitch guide and the slope reuse, judged against it.

**12-24 23:39 UTC. The fake check done; the loudness measure on; the movement test on the loud fakes running.**
- **The pitch guide (C): kept.** On all six fake mouths it ends inside the range of the three no-change draws, and
  it needs 1.2-1.5 runs of the folds per frame instead of 1.4-2.2.
- **The slope reuse: dropped (Da Boss's rule).** It ended better than every no-change draw on four mouths, but on
  mouth 18 it ended at 160.6: worse than every no-change draw (139-146) and over the line (147.3).
- **The search's own chance (not from the speed-ups):** a last-bit nudge alone moves a search's end by about 0.5 on
  the best mouths, about 5 near the line, and 25-75 on hard ones. Mouth 179 survives in round 1 (140.5) and falls
  over the line with the nudge (151.2). Brought to Da Boss.
- **Measured total:** a still mouth's search took 1.5-5 min (six in 18 min), against round 1's 13-35 min (118 min),
  so about **6.5× per mouth**. Round 1 ran four mouths side by side, so the machine as a whole does about **1.6×** more
  mouths per hour. One moving downhill step: 175 s → 26 s.
- **The loudness measure is on** (checked against `step8_loudness.py`). His 58 still fits were re-judged loud and
  ranked; the leader is mouth 18 (411.6). See the ledger.
- **Running:** `scripts/onemouth/step8_move_test.py` make, joint, forward on the fakes remade with loudness kept, one
  search at a time on all four processors (log `out/onemouth/step8_move_loud.log`). The first test took 18 CPU-hours;
  this one should take about 3 hours.

**12-25 02:50 UTC. The movement test with loudness kept, the new tools' fake tests, and the climb started.**
- **The movement test on the loud fakes** (68 searches, 2 h 50 min, one at a time on all four processors):
  - nothing is invented on the still fakes;
  - on movefake2 the push is now found along with the soft palate (+0.27 and −0.100; true +0.2 and −0.1);
  - on movefake the one-at-a-time choice picks a stand-in, the tongue. The true set fits its own frames far better,
    but predicts the frames between 4 worse.
  - With all four free (as the climb plays) the true movement is found on both. Brought to Da Boss; nothing changed.
- **The moving refine** (fake test) goes downhill to the noise floor. The size comes back to 2.6 %; the walls, nose
  and sinuses do not, since the ũ alone cannot pin them.
- **The leader's checks** (fake test) recover the true unsteadiness and pass the true mouth (89.8 against 147.3).
- **Round 2's fake** is made: the loud fake's mouth saying the four iː's, with the truth at 870 against the bound 1392.
- **The climb's round 1 on his clip began at 02:47:** the leader, mouth 18 (8.87 cm; still 411.6 with loudness kept),
  with the four movements, (a) then (b), then its refine, unsteadiness and levels recheck
  (`out/onemouth/step8_climb_r1_chain.sh`).

**12-25 03:18 UTC. Round 1's leader, mouth 18: out (224.1 against 147.3).**
- The whole search with the four movements reached 258.8, against 411.6 still.
- The fit from its still result got lost (745.2).
- The refine reached 227.7, with the tube's length and the sinuses at the ends of the search's ranges.
- Its checks gave 224.1.
- The loop goes on to mouth 35 (rank 2), one mouth at a time, until a mouth passes.

**12-25 04:43 UTC. The ranges widened (Da Boss: "Widen the ranges"); the climb restarted after a machine restart.**
- **The machine restarted while the session was idle:**
  - the container is reclaimed when nobody is active, and its running processes go with it;
  - mouth 35's moving play, started at 03:17, was lost (nothing of it had been saved yet);
  - everything already saved was kept.
  - From now on the climb is watched while it runs, so the session stays active.
- **The refine's anatomy ranges are now twice as wide in log** (WORKPLAN, 12-25). Mouth 18's first refine is kept on
  record as `..._narrow`. It is refined again from where it stopped (225.5): 213.8 after three steps, still going.
- The loop then checks 18 again and goes on to mouth 35.

**12-25 05:25 UTC. Mouth 18 again, with the wide ranges: out. Mouth 35: the nearest yet, its refine continued.**
- **Mouth 18 with the wide ranges:**
  - refine 215.8 (was 227.7);
  - its length (0.76×), its walls' mass (0.10×) and its sinuses (5.8×) are past Step 7.2's ranges, but none at the new ends;
  - its checks gave 227.6 against 147.3: out.
  - One of its shape's widths sits at the end of its range. That end is where the tube's one-dimensional sound stops
    holding within his band, so it was not widened (WORKPLAN).
- **Mouth 35 (10.3 cm):**
  - (a) 269.5; (b), from its still fit, 251.0, which won;
  - refine 166.2 after 24 steps (in `..._refine_35_short.json`), still going down at its last step, with the push at the
    bottom of its range and the tongue's movement at its end.
- I stopped the loop, which was running 35's checks, and widened those ranges too (WORKPLAN).
  - The refine may now take up to 60 steps.
  - 35's refine resumed from where it stopped: 164.5 by its fifth step.

**12-25 05:48 UTC. Mouth 35: the check code passed it (113.2), but the pass is not counted; brought to Da Boss.**
- Its refine converged at 164.5, with nothing at a range's end.
- **What the checks did:**
  - they chose the unsteadiness grid's roughest setting, at 8× his jitter and 5× his shimmer;
  - its own spread raised 74 of the 104 bars, and the misfit fell from 164.5 to 113.2.
- The plan says the unsteadiness is set to match his. The code never checked a match.
- A finer grid (33 more settings) found no setting within the line for his 6 values: the best is 90.9 against 16.4.
- **The loop has stopped.** No sealed predictions and no ABX until Da Boss decides.

**12-25 22:20 UTC. The ABX on mouth 35 (onemouth5.wav): "rough and tonally, but leaps and bounds better than all the
previous iterations".** Da Boss's words are in the archive README, with the predictions scored. The climb waits for
his go.

**12-26 04:58 UTC. Mouth 35 climbs (Da Boss: "Climb with mouth 35").**
- **Rung 2 (the four iː's):**
  - It may now take 40 steps per new sound and 60 for the joint refine, so it ends where it stops going down.
  - It is being tried on the fake's true mouth first.
- **The checks now work on any sound of his clip** (`step8_rung_checks.py`).
  - Each sound gets its own unsteadiness, fitted to his same stretch.
  - His four iː's:

    | iː | jitter | shimmer |
    |---|---|---|
    | 8 | 0.20 % | 0.19 dB |
    | 11 | 0.24 % | 0.22 dB |
    | 14 | 0.25 % | 0.21 dB |
    | 17 | 0.22 % | 0.18 dB |

- **A gated driver** (`step8_climb2_driver.py`) runs the rest one stage at a time:
  1. the fake's rung 2 must pass;
  2. the new checks must give the leader checks' numbers on mouth 35's ũ;
  3. the fake's true mouth must pass its checks;
  4. then mouth 35's rung 2 on his clip;
  5. then its checks.

**12-26 09:43 UTC. Rung 2: the fake passes; mouth 35 is far off on his iː's so far.**
- **The fake's true mouth passes rung 2:** 72.3 and 835.5, then 78.1 and 952.1 after its checks.
- **The new checks** gave the leader checks' numbers on mouth 35's ũ.
- **Fixed on the way:**
  - the checks had read the iː's at the ũ's place in the clip;
  - each new sound is now fitted from every start that sings, with space-filling starts when all are silent, as
    round 1 does.
- **Mouth 35's iː's, each found with its anatomy held (bounds in brackets):**

  | iː | misfit | bound |
  |---|---|---|
  | 8 | 2516.6 | 416 |
  | 11 | 817.2 | 223 |
  | 14 | 3397.7 | 381 |

  - iː 11 sang only from a space-filling start.
- **Still to come:** iː 17, then the joint refine (the anatomy free), then the checks.

**12-26 10:59 UTC. Mouth 35 is out at rung 2: 158.1 against 147.3 on the ũ, 7670.4 against 1391.5 on the four iː's.**
- **Its folds** (damping 3× the ledger's, from the ũ alone) only vibrate at the iː's pitches when pushed 4-5.6×.
- **Its iː shapes** reach the widths' limit.
- **Its ũ check flipped from pass to fail** (113.2 → 158.1) when another unsteadiness setting won the noisy choice.
- **The climb is stopped for Da Boss:** mouth 35's variations, or round 1's next mouth (40).

**12-26 17:10 UTC. Mouth 35's 32 variations started** (Da Boss: "Try its variations"; the ledger has how they are found).
- Variation 0 (the sinus volume, +½) is playing.
- **17:30: two fixes; variation 0 restarted under them.**
  - **The bug:** the variation's play read the rung's key as text; it is a number. Variation 0 crashed after its ũ
    refit.
  - **The refit's limit:** variation 1's ũ refit was cut off at 40 steps while still going down (2402.7 to 343.3,
    the last steps 355 to 346 to 343). That was a lost search, not a verdict, so the ũ refit now runs to its end
    (two small steps running).
  - **Its start:** the lower of the parent's ũ fit as it is and as it follows the change (variation 0: 333.6 as it
    is, 926.8 followed).
  - **Variation 0's first try** (followed start, 166.7 at the search rate, checked 165.5 against 147.3, out) is set
    aside in out/; it is redone under the one rule.
- **18:08: variations 0 and 1 out at rung 1** (checked 167.5 and 455.9 against 147.3).
  - Variation 2 is the same mouth as 0, 3 as 1, and 7 as 5: each pair stops at the same end of the sinus's or the
    nostrils' range.
  - A variation that is the same mouth as an earlier one now takes that one's result.
  - Variation 2 was played anyway before this was seen, and came out identical to the last digit.
- **19:36: variations 4-12 out at rung 1** (checked 221.0, 305.6, 221.5, 305.6 (7 = 5), 183.7, 206.8, silent, 174.5).
  - **Every variation is far over what the curvature foretold** (2.5 to 34 points). Each direction runs a long way:
    the sinus volume changes up to 39×. Over that distance the ũ's misfit does not grow as the curvature at mouth 35
    says.
  - **Da Boss's rule, which I had missed for the variations:** a mouth is out only after its fit from its parent and
    its fit from the game's own starts both fail.
  - **Now each variation's ũ is also fitted from the game's starts:** round 1's template ũ and the ledger's push and
    rest gap, space-filling if silent. The better fit is kept and checked.
  - **Variations 0-12 are being redone for their game's fit.** Their fits from the parent are kept.

**12-26 20:53 UTC. Variation 13 passes rung 1, on a rough unsteadiness.**
- **The variation:** direction 4, −½. The mic tilt is −1.86, the walls' mass −0.58, the fold size +0.13.
- **Its ũ:** 193.3 steady; 134.2 checked against 147.3.
- **The unsteadiness that won:** (1.0, 0.5 kHz, −22 dB), 36.8 over his 6 values against the line's 16.4. It raises
  68 bars; with his own bars the unsteady render misfits at 301.0.
- **Not matched, as mouth 35's counted pass was not.** Da Boss's 12-25 rule ("if it doesn't turn out well, then
  require a match") would void it, but "Try its variations" (12-26) did not say whether the variations need the
  match.
- **So it plays on:**
  - It is on rung 2 now.
  - A variation that fails stays out under either rule.
  - If it, or another variation that passes the same way, passes rung 2, Da Boss decides whether it counts before
    anything is built on it.

**12-27 00:51 UTC. Variation 13 is out at rung 2: 9287.5 checked against 1391.5.**
- **Its iː's** were found at 2166.1, 845.5, 2696.1 and 5768.4: 11726.0 before the joint refine.
- **The joint refine** went down this time, to 10838.8 at 176.4 kHz.
- **The checks:**

| Stretch | Checked | Bound |
|---|---|---|
| iː 8 | 2180.4 | 416.0 |
| iː 11 | 411.3 | 223.0 |
| iː 14 | 2211.3 | 381.3 |
| iː 17 | 4484.5 | 516.9 |

- **Its ũ re-check passed again** (113.8 against 147.3), on the same unmatched rough unsteadiness (40.6 over 6).
- **On to variation 14.**

**12-27 03:44 UTC. Variations 14-20 out at rung 1; variation 21 passes rung 1.**
- **Out:** checked 207.6, 237.0, 298.3, 170.1, 172.7, 451.2 and 180.4 against 147.3. (The worker restarted at 02:18;
  the loop was resumed at variation 18's check.)
- **Variation 21** (direction 6, −½: the fold size +0.11, the damping +0.13, the nose +0.38, the mic tilt +0.37):
  164.5 steady, 110.7 checked.
  - It rests on an unmatched rough unsteadiness (1.0, 0.5 kHz, −30 dB), 32.6 over 6, with 80 bars raised; with his
    own bars, 310.9.
  - It plays rung 2.

**12-27 07:42 UTC. Variation 21 is out at rung 2: 9398.9 checked against 1391.5.**
- **Its iː's:** found at 2509.2, 903.0, 3723.4 and 4724.5; 11914.2 before the joint refine, 10002.4 after.
- **Checked:** iː 8 2249.7, iː 11 536.7, iː 14 3256.0, iː 17 3356.5.
- **Its ũ, checked again here, fails:** 168.6 against 147.3, where it was 110.7 at rung 1. A gentler
  unsteadiness won the noisy choice this time, as with mouth 35.
- **On to variation 22.**

**12-27 11:12 UTC. Mouth 35's 32 variations are done: none passes rung 2.**
- **Rung 1:** 30 out (the nearest 150.3 against 147.3). 13 and 21 passed, both on an unmatched rough unsteadiness.
- **Rung 2:** 13 out at 9287.5 and 21 at 9398.9, against 1391.5.
- **The curvature's rises** (2.5 to 34) were far below those found (0 to 425).
- **The climb falls back to round 1's next mouth (40).** It is stopped for Da Boss (the match rule, the variations'
  edge).

**12-27 20:31 UTC. The rung-2 audit is done: the cause of the ee's failure is not the mouth.**
- Three changes would be needed (each Da Boss's to decide):
  - the frames at voice onsets after stops and in the fades (the measurement);
  - the straight-line movement (the method);
  - the missing side branches (the physics).
- The ledger has the numbers.

**12-27 23:42 UTC. The engine audit is done (`docs/ONE_MOUTH_ENGINE_AUDIT.md`): as built, the engine cannot make his whole clip.**
- Missing from the engine:
  - hiss and stops;
  - the folds drawing apart as the voice stops;
  - more than one fold shape;
  - an extra resonance the ee's need (its cause is open).
- Not asked of it by the game:
  - voice starts and fades;
  - curved movement.
- The climb waits for Da Boss's decision.
