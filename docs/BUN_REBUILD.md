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

## 6. Where this leaves step 3 (for Da Boss; updated 12-10 14:49 after §10; see §11 for 12-12, §12 for 12-13)
- The rebuilt mouth seals completely, has the tongue sides, plays his buzz through his folds (his m and last n
  closing ~1 ms more softly, Da Boss 12-10 14:07), and has **his full nose** (§10):
  - the duct above his soft palate;
  - two passages, each to its own nostril sized from rabbit data;
  - per side, a recess, the olfactory dead-end and the conchal sinus.
  Those parts are ready.
- **His m:** 2.9 dB, every band within 5 dB of his (§10). The closest yet.
- **His second n:** 7.3 dB with one body for all four (5.6-6.0 with its own best body, §3/§9).
- **His last n:** 8.0 dB; still 13 dB too bright at 1-2 kHz.
- **His first n: not yet.** Its 1-2 kHz is 19-21 dB too bright with every nose part. The olfactory dead-end is the
  only part that works in that band, and only by 3 dB. Its best pose asks for *less* nose (soft palate at the
  least-open a nasal allows) and a different mouth. With §9 (about 8 dB of the gap is the mouth's shape as a whole,
  up to 5 the walls), the first n's valley points at his mouth: what the space behind his tongue tip can do. That
  is step 4's question (the same flexibility as VocalTractLab's mouth).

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

## 10. His full nose (`bun3.py` nose `rabbit_full`, `capacity3d.py`; Da Boss 12-10 14:07)
*"Yes to both- and I want the nose to incorporate all of that."* Numbers advisory; nothing heard; nothing adopted.

**What was built.**
- **Engine ([bun], off unless used).** The default VocalTractLab output and the bun setup were checked bit-identical
  to before. The additions:
  - a second nasal passage: 15 sections to its own nostril, branching off any nose section;
  - sinuses and side pockets can hang on either passage;
  - per side space, a neck-friction factor and a wall-surface factor;
  - a wiring check: no section may feed more than two branches (the cause of the earlier two-pocket crash).
- **His nose,** fixed from the data, scaled from Corley's 4.46 kg rabbits to his 1.49 kg (lengths ×0.69, areas
  ×0.48, volumes ×0.33):
  - **duct** above his soft palate: 1.6 cm, 0.19 cm² (§8);
  - **two passages,** left and right, from the end of the duct to their nostrils: each 4.6 cm, 0.78 cm³. That is
    Corley's flow-through compartments: dorsal and ventral respiratory, anterior olfactory, ventral posterior. Their
    lining is 19.5 cm² a side (×2.66 a round tube's);
  - **nostrils** from Xi 2019's inlet: 0.037 cm² a side (×0.30 of the as-built rabbit nose's end, as the searches
    had asked). The last 0.6 cm of each side narrows into it;
  - **olfactory dead-end** a side (Corley's posterior olfactory, 1.1% of the airflow): 0.163 cm³, folded lining
    6.4 cm² (×4.4 a sphere's). It opens off the back third of the passage through a thin channel (Xi 2019);
  - **lateral recess and dorsal conchal sinus** a side (Bakıcı 2020; one opening at the front).
- **Searched** (what the data leave open; bounded): the nasal cycle (one side ×0.5-1), each side's recess (opening,
  volume), the dead-end's channel, the conchal sinus's volume. As in §7: a glottal gap that never shuts, a cheek
  space, wall thickness. Each murmur's articulators were free inside his anatomy, closure kept.
- **His voice** as Da Boss said: his folds close about 1 ms more softly in his m (1.15 ms) and last n (1.0 ms).
  The fair A/B below ran his buzz as is in all four, with everything re-fitted.

**Results, tones rms (dB), joint best (one body for all four):**

| | first n | second n | m | last n | score |
|---|---|---|---|---|---|
| baseline nose (§7) | 8.2 | 9.8 | 3.8 | 8.0 | |
| rabbit nose, one passage, no duct (§7) | 9.0 | 9.0 | 4.1 | 8.2 | |
| **full nose, his m and last n closing ~1 ms more softly** | 11.4 | **7.3** | **2.9** | 8.0 | 7998 |
| full nose, his buzz as is everywhere (fair A/B: all re-fitted) | 10.1 | 9.1 | 5.0 | 8.7 | 9757 |

Bands vs his (0.5-1 / 1-2 / 2-4 / 4-8 kHz, dB), full nose with the softer closing:

| Murmur | 0.5-1 kHz | 1-2 kHz | 2-4 kHz | 4-8 kHz |
|---|---|---|---|---|
| first n | +10 | **+21** | −1 | +6 |
| second n | 0 | +4 | −7 | +11 |
| m | +5 | +1 | +2 | −3 |
| last n | +7 | +13 | −1 | −4 |

**What it says:**
- **His m is the closest any search has made it:** 2.9 dB, every band within 5 dB of his. Without the softer
  closing (fair A/B) it is 5.0 dB, 12 dB too bright at 4-8 kHz.
- **The softer closing earns its place** in the m and last n (5.0 → 2.9, 8.7 → 8.0). It also frees the shared body.
  With his buzz as is, the search needed a glottal gap that never shuts (1 mm², its ceiling) in all four murmurs,
  which costs the second n (7.3 → 9.1). With the softer closing the gap went to zero.
- **His first n is still not reached:** 1-2 kHz +19 to +21 dB in both runs. Its best pose pushes the soft palate to
  the least-open a nasal allows (0.2), and the tongue body and lip rounding to their limits. It asks for less nose
  and a different mouth, not more nose parts.
- **Each part taken out alone,** at the best point, re-fit not repeated:
  - **lateral recesses:** the biggest. Every murmur gets worse (first n 11.4 → 14.2, second n 7.3 → 9.2, m 2.9 →
    3.6), and 2-8 kHz brightens by 5-14 dB. The search sets them at 0.44-0.45 cm³, the top of their range: 11% over
    Bakıcı's top scaled value if that is one side;
  - **olfactory dead-end:** darkens the first n's 1-2 kHz by 3 dB (11.4 → 12.4 without it). It is the one part
    that works in the first n's valley, but it is small;
  - **dorsal conchal sinus:** darkens 4-8 kHz by 3-10 dB in every murmur. The search sets it at the top of its
    data (0.135 cm³ a side);
  - **two unequal sides, unequal recesses:** nothing either way. The search made the two sides equal (×0.99) and
    the recesses nearly equal (fully equal without the softer closing). Put back to unequal at the best point (same
    poses), one side ×0.75 or ×0.5 costs ≤0.3 dB on any murmur (score 7977 → 8061 / 8091). **So his nose can stay
    unequal as Da Boss asked, at no measurable cost.** In held murmurs the asymmetry neither helps nor hurts.
- **Parts at the edge of their range:** recesses, conchal sinus, cheek space (0.6 cm³). Wall thickness came to
  ×0.39-0.42 of a human's, near the 0.3 derived for his size. In §7 the nostrils and walls were pushed past his
  anatomy; here, with the nostrils from data, nothing had to be.

## 11. Everything down, under Da Boss's rule (`protect3.py`; Da Boss 12-12)
*"take this data and attempt to make everything go down, but use the same rules we used a while ago that says you
must fix his N's without compromising his M"*. Numbers advisory; nothing heard; nothing adopted (labelled candidate
`models/candidates/full_nose_protected.json`).

**The rules** (ROADMAP "The search's method", 12-02; `scripts/build/anatomy_search.py`'s code):
- each round aims at the worst n; his m is aimed at only when every n is stuck; all four are protected;
- an attempt is refused if any other sound loses more than 50 % of the aimed sound's gain, if any sound ends worse
  than where the search started, or if it gains on the aimed sound while the total gets worse;
- changes within the measuring noise don't count (twice each sound's wobble under inaudible changes: 0.02-0.06 dB);
- refused attempts are not counted; a sound with 15 rounds and no allowed gain is stuck; it stops when all are.

**The setup:**
- Start: §10's best point, his sides kept unequal (×0.9, the nearest unequal setting; Da Boss 12-10).
- Each sound's score: the capacity residual (his tones and his bands ×2), rms, dB.
- What moved: the aimed sound's articulators, and the shared nose:
  - its open parts (one side ×0.5-0.9);
  - its measured sizes within ±15 % (Da Boss's natural variation, 12-02);
  - where its side spaces open.
- Kept at §10's values, since they would change his vowels, which this test can't hear: the cheek space, the walls,
  the glottal gap, and his voice as Da Boss set it.

**Result:** 293 rounds, 13 changes accepted. 264 tries were counted and 4175 refused, as in 12-02: almost every
step trips the rule somewhere. Another 249 tries could not be built or ran unstable. Every sound ended stuck.

| | score start → end (dB) | tones rms (dB) | bands vs his (0.5-1 / 1-2 / 2-4 / 4-8 kHz) |
|---|---|---|---|
| first n | 15.26 → **13.88** | 11.4 → 10.2 | +10 / **+21** / −1 / +6 → +9 / **+19** / −1 / +9 |
| second n | 8.74 → **8.55** | 7.3 → 6.7 | 0 / +4 / −7 / +11 → −1 / +2 / −8 / +12 |
| m | 3.65 → **3.49** | 2.9 → 3.0 | +5 / +1 / +2 / −3 → +4 / −1 / +1 / −3 |
| last n | 9.86 → **9.16** | 8.0 → 7.7 | +7 / +13 / −1 / −3 → +6 / +12 / −2 / −2 |
| total | 37.51 → **35.08** | | |

- **Every sound went down,** and his m was not compromised by the rule's measure (3.65 → 3.49). Its tones alone are
  0.16 dB less close; its bands are closer (all within 4 dB of his). His m's own articulators never moved: only the
  shared nose touched it.
- **What did it** (from the end point, one group put back to its start at a time):
  - **The nose's sizes carried all of it:** with them back the total is 37.71, worse than the start.
  - **Above all, narrower passages.** Their flow-through volume went to −15 %, the edge of the allowance. Put back
    alone, it costs 1.64 dB of the 2.43 gained (first n 13.88 → 14.95).
  - Then a longer duct (+7 %, 0.24 dB), a bigger olfactory dead-end (+13 %, 0.25 dB), smaller nostrils (−11 %,
    0.11 dB). Other sizes: ≈ 0.
  - Where the side spaces open, and the poses: ≈ 0 each (0.06, 0.08). The open parts trade: they help the m and
    last n and cost the first n (net 0.32).
- **His first n is still far:** 1-2 kHz +19 dB. The gain came along the same line as §10: less nose for the first
  n. It came from the passages getting narrower, and they stopped at the edge of his ±15 %.
- **For Da Boss (rule 9, §5):** the passages want to be narrower than the scaled rabbit data allow within ±15 %.
  Going further is an anatomy change beyond ±15 %, so it is your call. It would be tested as a capacity probe
  first, under the same rules.

## 12. Hummy Bnuy's nose: the scrunch and the full sinus rework (`protect4.py`; Da Boss 12-13)
*"what if instead of making his nose smaller, he can just scrunch his nose? That's what you actually do while making
an N sound, after all. You should do a full sinus rework so Hummy Bnuy can really be born"*, then *"let him scrunch as
much as needed to make an N"*. Numbers advisory; nothing heard; nothing adopted (labelled candidate
`models/candidates/hummy_nose_scrunch_strict.json`).

**Nothing was lost in the move to a new container.** The environment, engine, his targets and the opening of his folds
were rebuilt; §11's candidate then gives back exactly its saved scores, to the last digit.

**What was built.**
- **Engine ([bun], off unless used; the default output and the bun setup checked bit-identical before and after):**
  - 8 side-pocket slots (was 4), room for his sinus chambers;
  - a chamber can hang behind another side space; its neck is the opening between the two, and the front space's
    own opening is not counted twice. Checked: through a wide join the two sound like one sinus of both volumes
    (0.12 dB); through a shut join like the front chamber alone (0.01 dB).
- **His nose back to the data's size** (every size factor ×1: Corley's rabbits scaled to his 1.49 kg, Xi's nostrils).
- **The scrunch:** his nose's own muscles narrow each nostril, and the vestibule (the last 0.6 cm of each side)
  follows it. Each n has its own, from rest (×1) down to nearly shut (×0.005, about 0.0002 cm²): no artificial
  limit. His m and his vowels stay at rest. In these held tests it is static. To hear it in the phrase, the engine
  needs a per-frame control (next).
- **The sinus rework, from the anatomy:**
  - **maxillary sinus,** each side: two chambers, dorsal and ventral, either side of the tear duct's canal and
    joined, as the rabbit has it. Its one oval opening is at the base of the dorsal chamber, behind the
    ethmoturbinates (Özkadif & Eken; Ozcan 2011: interconnected front and back parts). Its volume is inside the data
    (Bakıcı 2020 scaled: 0.31-0.40 cm³ a side; searched 0.30-0.41). Its opening is in the back third of the passage.
    The split and the join are searched (0.3-0.7; 0.001-0.2 cm²), since the data don't give them;
  - **dorsal conchal sinus** inside its data (Bakıcı: 0.105-0.14 cm³ a side; searched 0.104-0.14);
  - **olfactory dead-end** as built (Corley 2009). No frontal sinus (only young rabbits have one), no sphenoid or
    ethmoid sinus (Özkadif & Eken). The cheek space kept.
- **Honest notes:**
  - I found no study showing people scrunch their nose for an N; the nose-muscle recordings I found are about
    breathing.
  - Rabbits do move their nostrils all the time (2-120 twitches a minute), with muscles for it.
  - I found no measurement of how far a rabbit can narrow its nostril, or of the maxillary opening's size. Both are
    searched.

**The ladder** (scores, dB; each step added alone, his articulators held at §11's end):

| | first n | second n | m | last n | total |
|---|---|---|---|---|---|
| §11's end (passages −15 %, nostrils −11 %) | 13.88 | 8.55 | 3.49 | 9.16 | 35.08 |
| his nose back to the data's size | 15.65 | 8.74 | 3.56 | 9.75 | 37.71 |
| + sinus volumes inside the data | 15.64 | 8.73 | 3.58 | 9.75 | 37.71 |
| + maxillary sinus as two chambers (half and half, wide join) | 15.66 | 8.83 | 3.58 | 9.79 | 37.87 |
| **+ each n's own scrunch** (×0.24 / ×0.65 / ×0.10) | **12.48** | 8.75 | 3.58 | **8.79** | **33.61** |
| (compare) §11's smaller nose + each n's own scrunch | 11.58 | 8.55 | 3.49 | 8.34 | 31.95 |

**The protected search** (Da Boss's 12-02 rules, as §11, from the ladder's end; the size factors stay at the data's):
- **First run, the allowance as measured: not counted.** "Changes within measuring noise don't count" came out 5×
  12-12's (first n 0.61, m 0.16 dB). Two settings §11 left on sharp spots cause it:
  - the first n's tongue body at its limit, with its jaw on a steep slope;
  - the m's tongue body on a sharp minimum.
  Inside that allowance his m drifted 3.58 → 3.74 and the first n 12.48 → 12.70 (total 31.87). That compromises his
  m. It is kept for the record only (`hummy_nose_scrunch.json`).
- **Strict run:** each sound's allowance capped at 12-12's (the m's 0.03 dB). Rounds were accepted 18 times; 265
  tries were counted and 6702 refused. It stopped at the ceiling on tries (7200) rather than stuck, so it could go
  further.

| | score start → end (dB) | tones rms | bands vs his (0.5-1 / 1-2 / 2-4 / 4-8 kHz) | scrunch (nostril) |
|---|---|---|---|---|
| first n | 12.48 → **11.80** | 9.3 → 8.8 | +8 / +12 / −1 / +14 → +7 / **+11** / −1 / +14 | ×0.245 (0.009 cm²) |
| second n | 8.75 → **8.65** | 7.1 → 6.8 | −1 / +3 / −7 / +12 → 0 / +3 / −8 / +11 | ×1.0 (at rest) |
| m | 3.58 → **3.55** | 2.9 → 2.9 | +5 / +1 / +2 / −1 → +5 / +1 / +2 / −1 | at rest |
| last n | 8.79 → **7.91** | 7.5 → 7.4 | +3 / +8 / +8 / +4 → +3 / +9 / +3 / 0 | ×0.123 (0.005 cm²) |
| total | 33.61 → **31.91** | | | rest: 0.037 cm² a side |

**What did it** (strict run's end, each part back out alone, nothing re-fitted):
- **The scrunch: 6.7 dB** (38.61 without it). The first n goes 11.80 → 15.74 at rest and the last n 7.91 → 10.66.
  The second n doesn't use it.
- His articulators: 1.8 dB (33.67 at their start).
- The other open nose parts: 0.2 dB.
- **The two-chamber maxillary sinus: nothing.** One chamber of the same volume is slightly better (31.77, ≤0.05 dB a
  sound). The search opened the join to its widest (0.19 cm²), so the two act as one. The rabbit's anatomy is in, and
  in held murmurs it neither helps nor hurts.

**Against §11's smaller nose** (35.08):
- The first n 13.88 → 11.80 and the last n 9.16 → 7.91.
- The second n is 0.10 dB further (8.65). The m is 0.06 dB further (3.55): its tones are closer (3.03 → 2.89) and
  its 0.5-1 kHz 1 dB further. Both costs come from the nose going back to full size (ladder, row 2), before any
  search.
- The smaller nose with the scrunch, articulators held and no search, gives 31.95. That is as good in total, and it
  leaves the m and second n exactly as in §11.

**His first n:**
- Its 1-2 kHz excess is down from +21 dB (at rest) to +11 dB, the first real dent.
- Its worst band is now 4-8 kHz (+14): narrowing the nostril brightens the top (6.6 dB of that band comes with the
  scrunch).

**For Da Boss:**
- Which nose: the data's size + scrunch (your idea; the m 0.06 dB further), or §11's smaller nose + scrunch (nothing
  compromised, as good in total).
- Hearing it: the four held murmurs as a listening pair now (sealed predictions first), or wait for the per-frame
  scrunch in the phrase.

## 13. Hummy Bnuy's first whole phrase (`phrase4.py`; Da Boss 12-14)
Da Boss: "I think you're gonna have to actually put these things together so I can see if Hummy Bnuy was a success."
Listening file: `reference/archive/hummy1_phrase.wav` (his clip | A | B | A unscrunched; sealed predictions in the
archive README).

**Built:**
- **His nostrils move during the phrase.** New engine call `vtlSetNoseAreas` sets the nose's areas for each frame,
  without rebuilding the model. The nose's areas now glide from sample to sample between frames, as the mouth's do.
  It changes only sections whose area moves, so when nothing moves the output is bit-identical (checked).
  - Without the glide, the nostrils stepping every 2.5 ms clicked at the last n's release (jumps of 0.58 of peak).
    With it, 0.28 (his clip: 0.20).
- **His five vowels fitted in this mouth** (held, same score as the murmurs; the mouth kept open). In dB, old pose →
  fitted, for A / B:

  | Vowel | A | B |
  |---|---|---|
  | ã | 12.9 → 10.3 | 13.0 → 10.3 |
  | ɐ˞ | 9.1 → 7.3 | 9.0 → 7.3 |
  | ɹ | 17.2 → 8.3 | 17.1 → 8.7 |
  | ũ | 61.6 (shut) → 5.7 | 61.6 → 5.6 |
  | iː | 68.0 (shut) → 16.0 | 68.0 → 16.7 |

- **Timing from his clip's labels:**
  - into a nasal, the mouth closes over 15 ms;
  - out of one, it opens over 25 ms;
  - vowel to vowel, it glides over 40 ms (raised cosine);
  - the scrunch glides on the same timing, in log.
- **A** = §12's strict candidate (data-size nose, two chambers). **B** = §11's smaller nose with §12's scrunch
  (first n ×0.29, second n at rest, last n ×0.12).

**Da Boss's verdict (12-14):** "What exactly am I listening to? It doesn't sound right at all." Measured after it: all three
versions are 15-17 dB too bright above 4 kHz (the ã and ɹ +25 dB at 4-8 kHz; the "ee" +22 dB at 1-2 kHz, where his
has a dip). That is brighter than any earlier phrase file (at most +10). The vowels were fitted without a capacity
test first (BUILD_RULES §0); the rebuild had only been tested on his murmurs.

**Found (numbers advisory, nothing heard):** the held-sound score is blind to loudness, and the scrunch costs
loudness. In the phrase, compared with his clip:
- the scrunched n's are much too quiet: first n −10 dB, last n −17/−18 dB;
- unscrunched, the same n's are −2 and −4 dB;
- every vowel is within ±5 dB.

The phoneme recogniser hears B's quiet last n as "d", and the first n as "m" in all three versions, even unscrunched.
Rule 9 says fix the measure: add each murmur's loudness relative to the vowel beside it, then redo the scrunch
search. Not done yet: it waits on Da Boss's ear.

## Sources
- Corley RA et al. 2009, rabbit nasal airway (4.46 kg: 5.85 cm³, 113 cm², 6.64 cm, nasopharynx excluded; no
  cross-section profile or nostril size given): https://pmc.ncbi.nlm.nih.gov/articles/PMC2931321
- Bakıcı C et al. 2020 (sinuses), Xi et al. 2016 (recesses; via `models/his_spaces.json`): see BUN_EQUIVALENTS.md.
- Corley 2009 Table 2 (compartments: volume, surface, share of airflow); Xi et al. 2019, rabbit nasal airflow (inlet
  velocity at given flows -> nostril area; the olfactory region reached through a thin channel; left and right
  passages separate): https://pmc.ncbi.nlm.nih.gov/articles/PMC6940773
- His sinus rework (§12):
  - [Özkadif & Eken, dissection and multidetector CT of New Zealand rabbit sinuses](https://eurasianjvetsci.org/pdf.php3?id=458)
    (one maxillary sinus a side, two compartments, one ostium at the back of the ethmoturbinates; no frontal sinus
    in adults, no sphenoid or ethmoid sinus);
  - [Ozcan et al. 2011, rabbit sinus CT](https://pmc.ncbi.nlm.nih.gov/articles/PMC3109963) (interconnected front and
    back parts);
  - [Bakıcı et al. 2020, micro-CT volumes](https://journals.viamedica.pl/folia_morphologica/article/view/FM.a2019.0073)
    (maxillary sinus 678-868 mm³, dorsal conchal sinus 229-310 mm³, at 3.0-3.5 kg).
- His scrunch (§12):
  - [rabbit nose twitch rate](https://pmc.ncbi.nlm.nih.gov/articles/PMC7150336);
  - [rat nostril muscles](https://pmc.ncbi.nlm.nih.gov/articles/PMC4929008);
  - [human nasal muscle recordings (breathing)](https://pubmed.ncbi.nlm.nih.gov/1568988/).
