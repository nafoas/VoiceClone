# Method step 3: the bun mouth rebuilt, and its capacity test (from 2026-12-10)

ROADMAP "THE METHOD NOW", step 3: *rebuild the bun mouth with every part N and M need; capacity tests (held n, m)
before any fitting.* Voice source: his buzz opening his folds (Da Boss 12-10; `docs/HIS_BUZZ.md`).

**Status (12-10, first pass):**
- **Built:** a labelled candidate; the baseline is untouched.
- **Capacity test, held n and m:** not yet. No bun part we know of, alone or in the tests so far, makes his first
  and last n's darkness.
- **Nothing heard yet;** nothing adopted.

Code: `scripts/rebuild/bun3.py` (the mouth), `capacity3.py` (the ladder), `capacity3b.py` (best pose + exits),
`structure3.py` (one part at a time), `capacity3c.py` (all parts and poses together). Results: `out/rebuild/`.

## 1. What was built (`bun3.py`)
Starting point: his bun anatomy as the baseline has it:
- `bunmouth.py` at size 0.8;
- his one adaptation (neck 32 mm);
- his laryngeal cavity.

It has **no bends**: every shape comes from his articulators. Then each part `docs/BUN_EQUIVALENTS.md` found missing
from his *model*, each switchable (PARTS):

| Part | Rebuild | Baseline |
|---|---|---|
| **seal** | Lips close to nothing (the built-in 0.2 mm gap removed). The bun's M seal: **lip folds meeting behind the incisors** (new control `folds`). **Tongue sides** (new control `sides`: level = sealed across the 6 mm diastema; lowered = two side channels, 0.037 cm²). Re-cut to the engine's 40 sections keeping every seal | lips sealed by a patch when nearly shut; the re-cut averages areas (a nearly complete seal can leak) |
| **nose** | a rabbit's airway scaled to his 1.48 kg (Corley 2009): 4.6 cm, 1.95 cm³, 54 cm² (lining ×5.2 of its round tube) | 6.05 cm, 0.86 cm³, ~75 cm² (lining ×9.5, fitted) |
| **sinuses** | the baseline's (two lateral recesses, the olfactory labyrinth) + the dorsal conchal sinus (0.12 cm³, Bakıcı 2020) | three |
| **walls** | derived, not fitted: a human wall with the tissue ×0.3 as thick (his head ~0.3 × a human's): mass ×0.3, stiffness and resistance ÷0.3; tube losses at the physics value | checkpoint 8's × fitted multipliers (mass ×1-2.7, stiffness ×0.7-4.8), losses ×0.58 |

**His buzz opening his folds, in his own mouth.** The opening is found once, in his "a" shape:
- His airflow is matched to 0.2 %.
- The widest opening is 0.65 mm² at 900 Pa (the man-sized test mouth needed 1.36 mm²).
- For other pitches, each of his cycles is re-timed. That is a change to the source only (rule 2b).

**Engine additions** (`[bun]`, off unless used; default output checked bit-identical after each):
- the folds-opening mode now honours the diagnostic exit weights;
- `vtlTdsSetNoseChannel`: the nose as a labyrinth of fine channels, for its air friction;
- `synth_area` takes per-frame walls.

Engine limit found: two side pockets at once fail (its matrix solver). A *pair* of cheek spaces is therefore one
pocket with twice the volume and opening; acoustically the same for a symmetric pair.

## 2. The capacity ladder (`capacity3.py`)
**Setup.**
- Held 0.3 s.
- **n by hand:** tip sealed behind the incisors, sides level, soft palate fully open, jaw 0.2, lips 0.5, the rest
  neutral. Played at each of his n's pitches.
- **m by hand:** lip folds and lips shut, tip down, soft palate open, jaw 0.2.
- **Compared with his murmurs:** tones relative to the 1st (150 Hz-4 kHz, rms dB), and bands relative to the 1st
  tone's band.

**His murmurs, bands (dB re the 1st tone):**

| Band | n@0.05 | n@0.30 | m@0.52 | n@0.73 |
|---|---|---|---|---|
| 0.5-1 kHz | −17 | −17 | −28 | −16 |
| 1-2 kHz | **−53** | −26 | −35 | **−43** |
| 2-4 kHz | −34 | −21 | −48 | −51 |
| 4-8 kHz | −56 | −53 | −58 | −59 |

Tones rms (dB) for n@0.05 / n@0.30 / m / n@0.73:

| Rung | rms (dB) |
|---|---|
| R0 the baseline's parts, no bends | 13.5 / 7.7 / 8.9 / 12.4 |
| R1 + complete seals | 14.5 / 7.6 / 10.3 / 13.9 |
| R2 + rabbit nose | 23.0 / 9.5 / 18.4 / 23.3 |
| R3 + rabbit sinuses | 23.1 / 9.6 / 18.5 / 23.5 |
| R4 + bun walls (the full rebuild) | 21.8 / 8.6 / 17.2 / 22.1 |
| full rebuild, nose back to the baseline's | **13.6 / 7.0 / 8.7 / 13.0** |
| full rebuild, seal back | 20.4 / 7.0 / 15.6 / 20.4 |
| full rebuild, sinuses back | 21.7 / 8.5 / 17.0 / 21.9 |
| full rebuild, walls back | 23.1 / 9.6 / 18.5 / 23.5 |

- **The rabbit-sized nose makes every murmur 8-10 dB worse** (brighter). Its airway is wider, so the same lining
  damps less of it and it is a weaker low-pass. The baseline's narrower nose (fitted) is closer to his.
- The other parts move things by ≤ 2 dB. Bun walls are 1-2 dB better than the fitted ones. The "seal" switch moves
  1-2 dB, from where the m seals and how the tube is re-cut.
- **Tongue sides work as a control:** lowered (0.037 cm² side channels), the n gains +12 / +5 dB at 0.5-1 / 1-2 kHz
  with the baseline's nose: toward an L, as VocalTractLab's TS3.

## 3. The best each murmur can do inside his anatomy (`capacity3b.py`)
Articulators free, the closure kept.

| Config | n@0.05 | n@0.30 | m | n@0.73 |
|---|---|---|---|---|
| baseline nose: rms dB | 12.0 | 5.7 | 6.3 | 10.8 |
| baseline nose: bands minus his | +5 / **+24** / +5 / +12 | −5 / +1 / −6 / +5 | +2 / +4 / +14 / +12 | +4 / **+15** / +21 / +18 |
| rabbit nose: rms dB | 19.5 | 7.0 | 13.9 | 19.4 |

- The second n (his bright one) is within reach.
- The first and last n and the m are not: their 1-2 kHz darkness is 15-24 dB short.
- Noise off: no change. By exit, the murmur's brightness is the nostrils' own sound. The walls' sound mostly adds
  to the 1st tone (without it the n is brighter).

## 4. Which bun part can darken it? One at a time (`structure3.py` + checks)
Full rebuild, hand-set n and m, rms dB (n@0.05 / n@0.73 / m); as built 21.8 / 22.1 / 17.2.

| Part (bun-plausible range) | Best |
|---|---|
| soft palate opening ×0.1-0.7 | 20.3 / 20.2 / 15.5 |
| lateral recesses: ostium 0.04 → 0.0025 cm², volume 0.21-0.35 cm³ | 20.4 / 20.4 / 15.5 |
| cheek spaces (pair) 0.2-1.0 cm³, opening 0.02-0.3 cm² | no gain (−3 dB at 1-2 kHz at most) |
| **nostrils narrowed** ×0.5 / ×0.25 (slit nostrils) | 18.3 / 18.4 / 13.7 and **14.6 / 14.4 / 9.5** |
| wall tissue ×0.15-1 | ±1 (a human's wall is worst) |
| the labyrinth's fine channels (half-gap 0.36 → 0.05 mm) | none at its real size (0.36 mm); 15.7 / 15.3 / 10.3 at 0.05 mm |
| soft palate narrowing the way into the mouth (×0.5-0.02) | **worse** (22.9-25.9) |
| a glottal gap that never shuts (0.2-1 mm²; the recovery cannot see one) | 17.3 / 17.7 / 12.7 (baseline nose: 11.7 / 11.5 / 5.7) |

## 5. What his murmur needs, read from his own buzz
His first n's tones, minus his buzz's own tones, give the filter his body put on the buzz, radiation included.
Relative to the 1st tone (277 Hz):

| Hz | 554 | 831 | 1108 | 1385 | 1662 | 1939 | 2216 |
|---|---|---|---|---|---|---|---|
| his (dB) | −3.6 | −16 | −22 | −16 | −19 | −7 | +5 |
| ours, baseline nose | +1 | +0 | +2 | (1500) +7 | | | (2200) +14 |

- **The 2.2 kHz peak:** ours is at 2.15 kHz, so the nose's main resonance is right.
- **What we lack:** his **deep, broad valley from ~0.8 to 1.7 kHz** (−16 to −22 dB) and his stronger low end.
- A valley that deep and broad needs strong antiresonances in that range. In this engine, none of the bun's known
  side spaces makes them: the closed mouth's dip sits at 2.9 kHz, and the sinuses' dips are narrow and weak.

## 6. Where this leaves step 3 (for Da Boss; updated 12-10 03:05 after §7-9)
- The rebuilt mouth seals completely, has the tongue sides, plays his buzz through his folds, and its rabbit nose now
  has the duct above his soft palate (§8). Those parts are ready.
- **His m:** within reach (3.8-4.7 dB) with the bun's own lip seal, several ways (§7, §9).
- **His second n:** within reach (5.6-6.0 dB) as built.
- **His last n:** within reach (6.7 dB) if his folds close slightly more softly there (~1 ms). That changes his buzz:
  your call.
- **His first n: not yet.** Its 1-2 kHz is 17-24 dB too bright with every known part, together or alone (§7), with
  the nose that made it in VocalTractLab's mouth (§9), and with a softer voice (§9). It is a dip with a peak after it,
  so it is in the shape of his head. About 8 dB of it is the mouth's shape as a whole (not one feature), up to 5 the
  walls; two unequal side recesses give about 7.
- Candidates not yet tried:
  - **two nasal passages** (left and right, as every mammal has; unequal sides cut extra dips). The engine has one
    combined nose; this needs an engine addition.
  - the **olfactory labyrinth** as a large dead-end with a narrow way in (it would cut a dip of its own).
  - rabbit **nostril size** from data.

## 7. All parts and poses together (`capacity3c.py`)
Every shared part free inside its range (nostril end ×0.2-1, a glottal gap that never shuts 0-1 mm², the lateral
recesses' openings and volumes, a cheek space, the wall thickness ratio λ 0.15-1), with each murmur's articulators
free inside his anatomy (closure kept). One body for all four murmurs. The search alternates the shared body and the
poses, three rounds, keeping the best point seen.
- A gradient search stopped after 6 steps on the engine's non-smooth score. scipy's bounded Powell can end *worse*
  than it started (pose stage 14530 from 8947). Both were fixed before the results below: no gradients, best point
  kept. The engine itself is deterministic (the same input scored twice gives the same number).

Tones rms (dB), from the best poses with the parts as built (§3) to the joint best:

| Nose | first n | second n | m | last n | shared body found |
|---|---|---|---|---|---|
| baseline (6.35 cm, 0.92 cm³) | 12.0 → **8.2** | 5.7 → 9.8 | 6.3 → **3.8** | 10.8 → **8.0** | nostril ×0.31, gap 0.32 mm², walls λ 1.0, no cheek space |
| rabbit (4.9 cm, 2.1 cm³) | 19.5 → **9.0** | 7.0 → 9.0 | 13.9 → **4.1** | 19.4 → **8.2** | nostril ×0.21, gap 1.0 mm², walls λ 1.0, cheek space 0.54 cm³ |

Bands vs his (0.5-1 / 1-2 / 2-4 / 4-8 kHz, dB), joint best:
- baseline nose: first n +5 / **+20** / −3 / +4; second n −6 / −7 / −10 / 0; m +3 / −1 / +5 / +5; last n +3 / +11 / +11 / +7.
- rabbit nose: first n +7 / **+19** / 0 / +13; second n −3 / −4 / −10 / +6; m +5 / +2 / +6 / +15; last n +5 / +12 / +6 / +16.

What it says (numbers advisory; nothing heard):
- **His m is within reach** (3.8-4.1 dB, bands within ~5 dB below 4 kHz) with the bun's own lip seal.
- **His first n is not.** Its 1-2 kHz stays 19-20 dB too bright with every known part at any setting in its range,
  with either nose. The last n is 11-12 dB too bright there.
- One body for all four costs the second n (5.7-7.0 → 9.0-9.8): what darkens the first n brightens nothing back
  for the second.
- Every shared part that helped went **to the edge of its range**: nostrils ×0.2-0.3 (beyond the ×0.5 limit for
  nose multipliers, BUILD_RULES §0 rule 2), walls at the human ratio (λ 1.0, not his size's 0.3), the glottal gap at
  its 1 mm² ceiling (rabbit nose). These are capacity probes, not fits: nothing here goes into his model.
- The rabbit nose, with the parts pushed, gets where the baseline nose does. Its 8-10 dB deficit as built (§2) is
  not the last word. But see §8: the rabbit nose as built was missing a part.

## 8. The rabbit nose was missing its duct (`nasopharynx3.py`)
- Corley 2009 measured the nasal cavity only; the nasopharynx was excluded. The rebuild's rabbit nose (4.9 cm) was
  attached straight at the port beside the larynx, so the duct that runs above his long soft palate (17-37 mm on the
  reference rabbit: 1.6 cm at his size) was missing. The baseline's 58 mm nose counts both. This is a correction to
  the build, not a new part: `bun3.py` nose option `rabbit_np` (6.2 cm, 2.26 cm³; the duct 0.19 cm², the start of
  the bun model's nose profile).
- Each line: each murmur's best articulators, shared body as built. Labelled tests: the labyrinth k times longer at
  the same volume. Acoustically that is the same as sound k times slower in its narrow channels. The engine's
  plane-wave nose has no such slowing, and real narrow channels do slow sound: this asks whether it would matter.

| Nose | length, volume | tones rms (dB) first n / second n / m / last n | 1-2 kHz vs his (dB) | total score |
|---|---|---|---|---|
| rabbit, as built (no duct) | 4.9 cm, 2.12 cm³ | 19.5 / 7.1 / 13.8 / 19.4 | +33 / +8 / +14 / +25 | 43717 |
| baseline | 6.35 cm, 0.92 cm³ | 12.0 / 6.0 / 6.3 / 10.8 | +24 / +2 / +4 / +14 | 13741 |
| **rabbit + duct** | 6.2 cm, 2.26 cm³ | 16.0 / 7.2 / 8.9 / 14.5 | +30 / +6 / +10 / +20 | 27487 |
| rabbit + duct, sound ×1.25 slower (test) | 7.35 cm | 14.4 / 6.8 / 8.4 / 13.0 | +28 / +5 / +10 / +20 | 21940 |
| rabbit + duct, ×1.5 slower (test) | 8.5 cm | 12.3 / 7.0 / 6.6 / 10.7 | +27 / +5 / +7 / +17 | 17209 |
| rabbit + duct, ×1.75 slower (test) | 9.65 cm | 11.4 / 6.0 / 6.5 / 9.6 | +25 / +4 / +4 / +16 | 15643 |
| rabbit + duct, ×2 slower (test) | 10.8 cm | 11.2 / 4.9 / 7.2 / 11.1 | +23 / +2 / +1 / +14 | 14616 |

- The duct takes the rabbit nose's score from 43717 to 27487; its m from 13.8 to 8.9 dB. §2's "the rabbit nose is
  8-10 dB worse" was mostly the missing duct.
- Slower sound in the labyrinth brings the rabbit nose level with the baseline nose (×1.5-2). It does **not** make
  his first n's 1-2 kHz valley (+23 at best).

## 9. Isolating swaps: is the first n's valley in the nose, the mouth or the voice?
Numbers advisory; nothing heard. 1-2 kHz excess over his first n in brackets.
- **The nose that made his first n in VocalTractLab's mouth** (12-08, `models/candidates/night_nose_n1.json`:
  9.15 cm, a narrowing mid-passage, 0.78 cm³ recesses, the way into the mouth narrowed ×0.19 as the soft palate
  opens; 4.4 dB there, [+1]) **put into the bun mouth** (`noseswap3.py`, best poses): first n 9.9 dB [+22]. With
  the narrowing ×0.35 or none: the same. Its recesses and narrowing on the baseline nose: 9.4 [+21]. It does give the
  m (4.2-4.7 dB). **The nose alone does not carry his first n's valley.**
- **The reverse: VocalTractLab's first-n mouth in the rebuilt setup** (`mouthswap3.py`, his buzz through his folds,
  walls for his size): 6.8 dB [+14] with that nose; [+15] without its narrowing; 10.0 [+18] with the baseline nose.
  So about 8 dB of the gap is the mouth. With the baseline's fitted walls instead of his size's: 5.7 [+9], so the
  walls are about 5 dB. The rest (to the night's [+1]) is in the setups' other differences, not traced.
- **Inside VocalTractLab's mouth, no one feature carries those 8 dB:** the space behind the tongue tip shrunk from
  5.75 cm³ to the bun's 0.98 cm³: [+14.5 → +16.1]; the nose opening narrowed from 0.35 to the bun's 0.058 cm²:
  [+13.4]; the throat to the bun's volume: [+11.7]. It is spread over the whole shape.
- **The voice** (`voice3.py`, a labelled probe, NOT adopted: it changes his buzz). His folds closing more softly
  (his opening smoothed by 0.5-2.5 ms, the best per murmur, with the best pose):

| | softened | tones rms (dB) | bands vs his (0.5-1 / 1-2 / 2-4 / 4-8 kHz) | same pose, his buzz as is |
|---|---|---|---|---|
| first n (277 Hz) | 0.8 ms | 9.1 | +5 / **+20** / −6 / 0 | 13.5 |
| second n (215 Hz) | 0.5 ms | 5.6 | −5 / −1 / −4 / +1 | 6.0 |
| m (220 Hz) | 1.15 ms | 4.2 | +2 / −4 / +2 / +2 | 8.3 |
| last n (265 Hz) | 1.0 ms | 6.7 | +2 / +8 / −1 / +2 | 11.5 |

  - **His m and last n come within reach** with a slightly softer closing (~1 ms). His second n wants his buzz
    nearly as is.
  - **His first n does not.** A softer voice darkens everything above 1 kHz evenly (a slope). His first n is dark
    at 1-2 kHz and comes back up at 2-4 kHz (a dip, with a peak at 2.2 kHz after it). Pushed to 1.5 ms the voice
    fixes its 1-2 kHz (+6) but leaves 2-4 and 4-8 kHz 29-36 dB too dark. **A dip with a peak after it is cut by
    the shape of his head; his first n's valley is in his head, not his voice.**
  - A glottal gap that never shuts (0.5-2 mm²) does almost nothing for either n.
- **Two unequal side recesses** (quick probe, the parts that exist; real left and right sides differ), tuned to cut
  at two places inside his valley (0.45 cm³ each; openings 0.0012-0.0058 cm², partly below the range used so far):
  first n 12.0 → 8.6-8.9 dB [+24 → +17]; last n 10.8 → 8.8. They help; alone they are not enough (their dips are
  narrow).

## Sources
- Corley RA et al. 2009, rabbit nasal airway (4.46 kg: 5.85 cm³, 113 cm², 6.64 cm, nasopharynx excluded; no
  cross-section profile or nostril size given): https://pmc.ncbi.nlm.nih.gov/articles/PMC2931321
- Bakıcı C et al. 2020 (sinuses), Xi et al. 2016 (recesses; via `models/his_spaces.json`): see BUN_EQUIVALENTS.md.
