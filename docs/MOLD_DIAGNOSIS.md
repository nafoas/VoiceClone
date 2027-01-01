# Why the box does not make his ũ (started 2027-01-01 03:52 UTC)

Da Boss, after the pilot: *"Do that [find out why the box is too bright above 8 kHz], but also figure out why it
isn't producing the right U in general. Maybe the box isn't big or precise enough or it isn't in the right areas?
Also please please please don't fall into the same mistake as the earlier attempts where texture is unmeasured and
it's just tones being measured."*

## The mistake, named

The pilot's 33 measures were mostly the tonal skeleton: 14 envelope points, pitch, the change of 4 bands. Texture
had 12 of them: the breath between harmonics at 6 frequencies (read off the long-term spectrum, smeared by the pitch's
movement), the cycle-to-cycle level unsteadiness in 4 bands, jitter, shimmer. Nothing measured:
- whether the breath rises and falls with each cycle (FINE_DETAIL: noise that does not pulse sounds like "an extra
  layer on top");
- how fast the mouth's ringing dies within each cycle (warmth);
- the folds' own tilt (warmth, again);
- the tiny, slow movements within the sound;
- the breath between harmonics band by band, cycle by cycle, up to 12 kHz.

So the mold, like the game, could not see most of what his ear hears. **Texture comes first here: every question
below is asked on the texture measures as well as the tonal ones, and the texture results are reported first.**

## The texture measures (the gel's new part; `scripts/onemouth/mold_texture.py`)

On the sound as heard through his chain (the same for him and for the box), cycle by cycle. The pitch is tracked
every 2 ms; the sound is cut into its cycles by the pitch's phase, in 6 bands (0.2-1, 1-2, 2-4, 4-6, 6-8, 8-12 kHz).
In each band, each cycle's periodic part is the mean of its 4 neighbours (2 each side), and what is left is the
aperiodic part (breath, roughness, the cycle's own irregularity). From these:

| | Measure | What it is in his ear's words |
|---|---|---|
| T1 | aperiodic over periodic, each band (dB) | the airiness between the harmonics, band by band |
| T2 | the aperiodic part's share in its loudest quarter of the cycle, 3 bands (1-4, 4-8, 8-12 kHz) | the breath rising and falling with each pulse (0.25: flat, a steady hiss on top; higher: pulsed, part of the voice) |
| T3 | the periodic part's decay after its peak within the cycle (dB per ms) and its peak over its mean (dB), 4 bands to 8 kHz | the warmth: how sharply each pulse strikes and how fast the mouth's ringing dies |
| T4 | H1-H2 (dB); the slope of the harmonics 1-24 (dB per octave) | the folds' tilt: warm against bright |
| T5 | jitter, shimmer; each band's cycle-to-cycle level change (dB) | the roughness from cycle to cycle |
| T6 | the pitch's, the level's and the bands' slow movement within the ũ, with its straight trend removed (cents, dB) | the tiny movements |

Before any of them is used:
1. **Proven on fakes whose answer is known:** synthetic voices (pulses through resonators) with known breath level,
   pulsed or steady breath, known ringing, jitter and wobble, alone and through his chain.
2. **Their noise measured:** a box mouth heard through his chain 8 times (the bars, as for the tonal measures).
3. **Their physics checked:** on D7, turning the breath up, the fold gap, the rough push, each measure must move the
   way its physics says.

## The questions

1. **Is he outside what the box makes?** For every measure, texture first, his value against the box's sounds
   (fresh sounds with their audio kept: the whole box, and the region the mold kept). A measure on which he lies
   beyond almost all of the box's sounds is one the box cannot reach: the box is missing something there.
2. **What do the box's nearest mouths all miss?** The nearest ~40 mouths at level 3, heard 4 times each, on every
   measure: a miss they all share, in the same direction, is the box's limit, not the search's.
3. **Is the box big enough?** Whether the near mouths crowd at the edge of any number's range.
4. **Is it in the right area?** The pilot held the anatomy (size, length, walls, nose, nostrils, sinus, mic tilt)
   at B7's fit, which was fitted only up to 8 kHz and only on the tonal skeleton. Each, moved on the near mouths:
   does a shared miss shrink?
5. **The high band:** each mouth's sound split exactly into the folds' source and the tube's passing of it (voice),
   the breath's source and its path (breath): which part makes the excess above 8 kHz, against what physics
   expects.

Each test is sealed before it runs. Nothing here changes how he sounds: a change to the box or the engine is
proposed to Da Boss with the evidence, and made only with his go.

## Results so far

### The texture measures on fakes (`analysis/onemouth/mold_texture_fakes.json`)

Synthetic voices (pulses through 5 resonators, breath added) whose answer is known, dry and through his chain. The
first version failed on four measures; each was fixed and re-proven (the failures are kept here):
- **Jitter** read 40 % of the truth: the cycles were cut by a smoothed pitch track, so a cycle could hold the end of
  one pulse and the start of the next. Fix: each pulse's moment is found by matching the mean cycle (a template) to
  the sound near it, and every cycle is cut at its own pulse. Now: set 1 % reads 0.87, set 2 % reads 1.67, none
  reads 0.23 (about 0.8 of the truth, linear).
- **Shimmer**, once cut at the pulses, mixed each pulse's ringing into the next. Fix: each strike's size is its
  projection on the mean cycle. Now: set 0.5 dB reads 0.66, 1 dB reads 1.30, none 0.17 (about 1.3, linear).
- **The movements within the ũ** read nothing: a curved trend was removed, and the ũ is only 0.12 s, so a 6 Hz
  wobble is less than one swing and was removed with it. Fix: only a straight glide is removed. Now: a 30-cent wobble
  reads 12.7 cents, 10 reads 4.2, none 0.9.
- **The ringing's decay** (a fitted slope in dB per ms) was biased and saturated, and then looked at the wrong moment
  (the strike was found on a tapered template). Fix: the strike over what is left of the ringing in the cycle's last
  quarter, found on the untapered mean cycle. Now it rises with the resonance's width (1-2 kHz: 7.0, 9.8, 9.9 dB for
  75, 150, 300 Hz wide) but saturates near 10 dB there, because the neighbouring resonance leaks into the band.
- **The breath between the harmonics** reads within about 1 dB of the truth while the voice dominates a band (the
  truth up to about +3 dB), and reads high beyond that (truth +7 reads +12), still rising steadily.
- **The breath's pulse:** a steady hiss reads 0.31-0.34; breath that rises and falls with each cycle reads 0.50-0.68.

### His chain sets a floor on what can be read (a finding in itself)

With the fake shaped to his ũ's own spectrum, so that his chain meets it at his band levels, a fake with almost no
breath reads, through the chain:

| band | truth (dB) | read dry | read through his chain |
|---|---|---|---|
| 2-4 kHz | −15.8 | −14.8 | −1.5 |
| 4-6 kHz | −12.7 | −11.9 | −4.9 |
| 6-8 kHz | −7.6 | −6.8 | +18.6 |
| 8-12 kHz | −4.5 | −3.6 | +15.8 |

Split by part: the room changes nothing; his background is loud at 6-8 kHz (his ũ is only 2.5 dB above it there;
+18.7 dB at 2-4 kHz, +11.5 dB at 8-12 kHz); the codec (AAC, 64 kb/s) adds the rest, since it hides its own noise
between the harmonics, exactly where breath lives. So:
- **Below 6 kHz** the breath between harmonics is still readable through his chain (the reading rises steadily
  with the truth above about −10 dB).
- **At 6-12 kHz** it is not: the reading sits on the chain's floor. There only the band's level (the tonal measures'
  high band) and the breath's pulse can be compared.
- **The breath's pulse survives the chain** at 1-8 kHz (pulsed 0.46 against steady 0.35 at 1-4 kHz, 0.43 against
  0.32 at 4-8 kHz); at 8-12 kHz a fake's pulse was lost in the chain.

### His ũ's texture (`analysis/onemouth/mold_texture_his.json`)

- **His breath pulses with every cycle**, at 4-8 kHz (0.41) and at 8-12 kHz (0.44), against 0.30-0.32 for a steady
  hiss or anything the chain adds. That breath is his: neither the room, his background nor the codec makes it.
- **His pitch moves within the ũ**: 22 cents beyond a straight glide (a fake with none reads 0.9).
- **His source is very soft**: his first harmonic is 10.3 dB above his second (folds that barely close), the
  harmonics falling 16.5 dB per octave.
- **His low bands have no strike**: below 2 kHz the mean cycle's envelope is as high late in the cycle as at the
  strike (−1.5, −2.3 dB); the strike shows from 2 kHz up (4.0, 2.8 dB; crest 7.1, 6.1 dB).
- Jitter 0.26 %, shimmer 0.12 dB: very regular from cycle to cycle.

## Seal: the texture measures on the box (written 2027-01-01 04:04 UTC, before running)

D7 at level 3, on his chain. `mold_diag.py bars`: 4 seeds × 4 hearings. `mold_diag.py physics`: one number moved
at a time, 2 seeds × 2 hearings, against D7 the same way. Predictions:
1. **The chain's spread** on the breath between harmonics below 6 kHz is under 2 dB; on the breath's pulse under
   0.05; on jitter under 0.15 %.
2. **The breath 10 dB louder** (asp_db +10): the breath between harmonics rises by 3 dB or more at 2-6 kHz, and the
   breath's pulse at 4-8 kHz rises (the box's breath source follows the flow, so it pulses).
3. **The turbulent push ×10** (lg_turb +1): jitter, shimmer and the movements within the ũ all rise.
4. **The folds' rest gap +0.02:** H1-H2 rises by 2 dB or more; the harmonics' slope gets steeper.
5. **D7 against him, texture:** D7's breath between harmonics at 2-6 kHz is at least 5 dB below his (the "tonal"
   verdict), and D7's breath pulse at 4-8 kHz is under his 0.41.

### The seal's outcomes (D7), and what D7 is made of

`analysis/onemouth/mold_diag_bars.json`, `mold_diag_physics.json`.
1. The chain's spread: the breath's pulse 0.02-0.03 (**held**); the breath between harmonics below 6 kHz 1.3-7.2 dB
   (**failed**: over 2 dB from 2 kHz up); jitter 0.34 % (**failed**).
2-4. The physics moves: **not readable as sealed.** Louder breath raised the 1-2 kHz reading (+16.8 dB) but lowered
   the 2-6 kHz ones; the folds' damping ×2.7 lost the pitch (jitter +66 %); the push ×1.5 broke the render. The cause,
   found below: D7 sits where its breath swamps its voice above 2 kHz, where the breath reading is capped and the
   cycle marks are noisy, so moving the breath there moves nothing readable.
5. D7's breath between harmonics at 2-6 kHz at least 5 dB below his: **failed, the other way** (D7 +15 to +21 dB, he
   +5 to +11). D7's breath pulse at 4-8 kHz under his 0.41: held (0.38).

**D7 split into its two physical parts** (the engine gives them apart: the voice, the folds' flow through the tube;
the breath, the noise the flow makes at the folds). A first look filtered only the 0.12 s span, and the filters'
start-up at its edges made the breath look 15-20 dB louder and bursty; filtered whole and then cut, the breath
source is even, cycle after cycle, and the measure matches the parts (breath over voice −7.2, +15.8, +30.2 dB at
1-2, 2-4, 4-6 kHz with the breath 10 dB down; the measure on the sum reads −7.5, +16.2, +30). So the measure is
right, and what it says is:
- **D7's voice above 1 kHz is about 50 dB below its voice at 0.2-1 kHz.** Its folds never close (the opening swings
  between 0.0023 and 0.016), so the flow is nearly a pure wave, with almost no upper harmonics.
- Above 2 kHz nearly everything D7 has is breath.

### A new measure: the voice's own spectrum (vo_)

The periodic part's level in each band against 0.2-1 kHz: the voice's spectrum with the breath taken out. Proven
through his chain on the shaped fakes: within 0.5 dB of the voice alone at 1-6 kHz with almost no breath, within
0.5-3 dB with breath at −10 and −20 dB; at 6-12 kHz it sits a few dB off (the chain's floor).

| against each one's own 0.2-1 kHz voice (dB) | his voice | D7's voice | his breath | D7's breath |
|---|---|---|---|---|
| 1-2 kHz | −26 | −49 | −37 | −45 |
| 2-4 kHz | −47 | −59 to −62 | −42 | −36 |
| 4-6 kHz | −49 | −58 | −38 | −19 |

(The breath is the voice plus the breath-between-harmonics reading; his at 2-4 kHz is near the chain's floor.)

**D7's voice above 1 kHz is 10-23 dB too weak, and its breath at 2-6 kHz 5-18 dB too strong.** The total in each
band (all the tonal measures saw) comes out near his; what fills it does not: hiss in place of harmonics. This fits
Da Boss's ear: "tonal" (a smooth hum) with "an extra layer of artificial sounds on top".

## Seal: is he outside what the box makes? (written 2027-01-01 04:14 UTC, before running)

`mold_diag.py sounds`: stored round files rendered again with their own seeds and heard through their own chains (the
reader's numbers checked against the stored ones), texture read on every hearing: r1 (the whole box, v1) every 5th
file, r3 (the region the mold kept) every 5th, f1 (level 3) every 5th. Predictions:
1. **The voice's own spectrum at 1-2 kHz** (his −26 dB): under 10 % of r3's sounds reach −31 dB or more.
2. **The voice's spectrum with his source:** no sound lies within 5 dB of his vo_1-2k and within 3 dB of his H1-H2
   (10.3) at once.
3. **The movements within the ũ** (his 22 cents): under 10 % of sounds reach 15 cents.
4. **The breath's pulse at 8-12 kHz** (his 0.44): under 10 % of sounds read 0.40 or more.
5. **Jitter** (his 0.26 %): more than half the sounds are rougher than 0.5 %.
6. The stored reader's numbers are reproduced exactly (the same sounds).

### The high band's cause (`analysis/onemouth/mold_diag_high.json`; `scripts/onemouth/mold_diag_high.py`)

D7 with its breath turned down step by step, and off (asp_db at the box's floor, −55), bands against 1-4 kHz
through his chain (his: 4-8 −11.2, 8-10 −28.8, 10-12 −27.8 dB):

| D7's breath | 4-8 kHz | 8-10 kHz | 10-12 kHz | breath over voice, 8-10 kHz |
|---|---|---|---|---|
| as it is (asp_db −18) | +16.3 | +11.7 | +10.8 | +36.4 |
| −10 dB | +13.9 | +9.4 | +8.2 | +26.4 |
| −20 dB | +6.9 | +2.7 | +1.5 | +16.4 |
| −30 dB | −2.3 | −6.5 | −7.5 | +6.4 |
| off (the floor) | −6.7 | −11.3 | −12.5 | −0.6 |

With the breath off, D7 still reads 16-17 dB too bright against 1-4 kHz. But that is D7's weak 1-4 kHz voice, not
its highs: against 0.2-1 kHz, where both voices are strong, the picture turns over:

| dB against 0.2-1 kHz | 1-2k | 2-4k | 4-6k | 6-8k | 8-10k | 10-12k |
|---|---|---|---|---|---|---|
| him, through his chain | −24.5 | −39.7 | −35.7 | −61.1 | −53.2 | −52.2 |
| D7's voice alone, his chain | −48.0 | −55.1 | −57.8 | −66.3 | −59.1 | −63.8 |
| D7 with its breath, his chain | −42.1 | −36.3 | −19.5 | −48.7 | −23.3 | −24.7 |

- **D7's voice is too dark everywhere above 1 kHz** (by 6-24 dB), not too bright.
- **The 8-12 kHz excess is D7's breath**: about 30 dB too loud there, and 16 dB too loud at 4-6 kHz.
- **At 1-2 kHz D7's breath is too soft** (−45 against his −37, from the voice-spectrum table).

So no single breath level fixes it: **the breath's spectral shape is wrong.** His breath is about flat from 1 to 6 kHz
and falls by 15 dB or more above 8 kHz. The box's breath is a flat source (white noise, low-passed at 10 kHz ÷ size,
second order) through a path that rises with frequency (D7's: +24 dB at 4-6 kHz and +23 dB at 8-12 kHz against
1-2 kHz, the tube's resonances and the mouth's radiation), so it rises 26 dB from 1-2 to 4-6 kHz and stays high.
Real turbulent noise falls off above a peak frequency set by the jet's speed and width; the box's breath source has
no such fall-off. That is missing physics in the box, not a wrong setting. (To be checked on the box's population:
does any sound have his breath shape?)

Also: his 6-8 kHz band is a deep dip (−61 dB); his background is within 3 dB of his ũ there. D7's voice dips there
too (the tube has a zero there; the nose or a side space).

### Is he outside what the box makes? First answers, r3 (the region the mold kept; `mold_diag_near.json`)

The stored round files rendered again with their own seeds and chains reproduce the stored reader's numbers exactly
(the largest difference 0.0): they are the very sounds the mold learned from (seal 6 **held**). 1,100 of r3's
sounds, each heard 3 times; bars are each measure's hearing-to-hearing spread among the 188 sounds within 5 bars
(tonal) of him.

- **His voice's own spectrum is inside the box:** near sounds range from −37 to −15 dB at 1-2 kHz (his −26), −53
  to −40 at 2-4 kHz (his −47). D7 was a poor mouth for it, not proof the box cannot.
- **The same misses in every near group** (7 sounds within 3 bars, 62 within 4, 188 within 5), and in the 12 sounds
  nearest him by texture, all on one side:

| measure | median gap, 12 texture-nearest (bars) | share beyond 2 bars, same side | what it means |
|---|---|---|---|
| H1-H2 | +8.0 | 100 % | their source is nearly a pure wave (the first harmonic 19 dB over the second, his 10) |
| breath's pulse 8-12 kHz | −6.7 | 92 % | his breath rises and falls with each cycle up high; theirs barely does |
| breath's pulse 4-8 kHz | −3.8 | 83 % | the same, lower |
| strike at 0.2-1 kHz | +5.6 | 83 % | each of their pulses kicks at low frequencies; his does not |
| crest at 1-2 kHz | +4.2 | 75 % | the same kick at 1-2 kHz |
| harmonics' slope | +3.9 | 75 % | their harmonics fall less steeply than his |

  Every one of these lives in the **source** (the folds' flow and the breath), none in the tube. The box's near
  mouths make a nearly pure-wave flow with a sharp kick at each closure, and breath that hardly pulses up high. His
  flow is softer but less pure-wave, with no kick; his breath pulses with every cycle.
- **He is steadier from cycle to cycle** than nearly every near sound in some bands (the level at 0.2-1 kHz and at
  6-8 kHz: 0-2 % of them as steady), though each single measure is matched by some sound.
- **No sound matches him on texture all at once:** the nearest is 3.2 bars away (the root mean square of the gaps
  over the readable texture measures); the sound nearest him on the tonal measures (2.18 bars) is 3.3 away on texture.

### Is the box big enough? First look (r3)

The 30 sounds nearest him by texture, against r3's own draws (share in the outer tenth of each number's range):
the lips' width at its widest 37 % (draws 15 %); one fold-shape number (the cover's depth, ln_hc) at its top 27 %
(12 %); the folds' size at its smallest 23 % (8 %); the breath level at its lowest 23 % (15 %). A hint that the box
is too small toward smaller folds, a deeper fold cover and wider lips; 30 sounds are too few to be sure.

## Seal: the held anatomy moved (written 2027-01-01 04:36 UTC, before running)

`mold_diag.py anat 8`: the 8 mouths nearest him by texture, each of the 8 held anatomy numbers (size, length, walls'
mass and loss, nose, nostrils, sinus, mic tilt) moved down and up (0.3, 0.1, 1, 1, 1, 1, 1, 3), level 2, heard twice.
Predictions:
1. **No move shrinks the source misses** (H1-H2, the breath's pulse at 8-12 kHz, the low strike) by more than 1 bar
   (median over the mouths): they belong to the folds and the breath, not the anatomy.
2. **The mic tilt made steeper (−3 dB per octave)** brings the tonal distance down (median) by at least 0.2 bars
   (the high band).
3. **At least one move** changes the tonal distance by 0.3 bars or more (median) either way: the anatomy is not
   irrelevant to the skeleton.

## Seal: the folds' size along his pitch (written 2027-01-01 04:39 UTC, before running)

Among the 188 near sounds, a straight-line fit (weak: it explains 24-35 %) ties his softer, less pure-wave source
and his pulsing breath to bigger, softer folds (the folds' size up, their stiffness down), yet the mouths nearest
him crowd toward the smallest folds. The likely reason is his pitch: small folds make it easily. So: is there a
limit in the box's folds, at his pitch?

`mold_diag.py sweep 4`: the 4 mouths nearest him by texture, the folds' size stepped from below the box's floor to
large (ln_size −2.3, −1.9, −1.3, −0.7, −0.1, 0.5, 1.1; the box holds −1.9 to 1.39), the stiffness re-solved at
each size for his pitch (266 Hz; outside the box's stiffness range if need be: a diagnosis only, the box is not
changed), level 2, heard twice. Predictions:
1. **Bigger folds at his pitch bring H1-H2 toward his** (the median gap over the 4 mouths falls by 2 bars or more
   from the smallest size to the largest that holds his pitch).
2. **But the tonal distance rises** with size for at least 3 of the 4 mouths (the skeleton prefers the small folds).
3. **The low strike and the breath's pulse do not reach him at any size** (no size brings the median gap of both
   within 2 bars).

## Seal: the chain's level (written 2027-01-01 05:02 UTC, before running the A/B)

Found while checking the breath's pulse: the gel's chain (`mold_gel.chain`, through `step6_measure._codec_roundtrip`)
scales the whole codec call so its loudest sample sits at half scale and writes it as 16-bit. A call holds up to 12
sounds; one with a big onset (a sound's peak is up to 650 times its ũ's loudness) puts every ũ in that call at
−45 to −62 dB below full scale (six round files looked at), where his clip's ũ sits at −20. His 8-12 kHz texture is
about 50 dB under his ũ: in the box's sounds it then sits at or under the 16-bit rounding noise. On a pulsed fake,
a 16-bit write and read alone (no codec) took its breath's pulse at 8-12 kHz from 0.65 to 0.33; a float write kept
0.65. A chain option is added (his level: each ũ at his clip's own level, float into and out of the codec, then
rounded to his file's 16-bit grid; the old chain stays the default, bit-identical). Predictions:
1. **On the pulsed fake** (the one used above), through the chain at his level the pulse reads at least 0.50 at
   8-12 kHz and at least 0.45 at 4-8 kHz (dry with his background: 0.66 and 0.53); through the old chain, 0.35 or
   less at 8-12 kHz.
2. **The mouths nearest him, heard again at his level:** the breath's pulse at 8-12 kHz, a shared miss for 92 % of
   the 12 nearest, is a shared miss (same side, beyond 2 bars) for under half of them.
3. **The low-frequency source misses stay** (H1-H2, the low strike, the 1-2 kHz crest, the slope): each one's median
   gap over the same mouths moves by less than 1.5 bars. They lie far above the rounding noise.
4. **The texture distance of the nearest mouth falls** below 3.0 bars (it was 3.23).

### Outcome of prediction 1 (the fake), 05:04 UTC

**Failed.** The pulsed fake (6 seeds) at 8-12 kHz: dry 0.68; the old chain 0.31; the chain at his level 0.31. The
16-bit level is not what flattens it in the chain (the other readings barely moved either: ap 2-4 kHz +12.4 old,
+8.2 at his level, +6.7 dry). Something else in the chain floors the pulse at 8-12 kHz.

## Seal: the chain's codec band (written 2027-01-01 05:04 UTC, before running)

The chain's AAC at 64 kb/s on two channels cuts at 12.0 kHz (white noise falls 20 dB there); his clip's codec cut at
15.5 kHz. The chain hears 8-12 kHz at its codec's very edge, where his codec had room. Earlier parts alone (dry 0.69,
room 0.68, background 0.66) do not floor the pulse. Predictions, the same pulsed fake at his level:
1. **The codec is what floors it:** with no codec, the pulse at 8-12 kHz reads at least 0.55.
2. **His clip's band is enough:** the same codec asked to keep 15.5 kHz (64 kb/s, cutoff 15.5 kHz) reads at least
   0.45 at 8-12 kHz.

### Outcome (the codec band), 05:05 UTC

The pulsed fake at his level, pulse at 8-12 kHz (dry 0.68): no codec 0.65; 64 kb/s (the chain) 0.31; 64 kb/s
keeping 15.5 kHz 0.33; 96 kb/s keeping 15.5 kHz 0.53; 128 kb/s 0.62. The steady fake reads 0.30-0.32 in every case.
1. **Held:** the codec is what floors it (0.65 without it).
2. **Failed:** his band alone is not enough. It is the bits: at 64 kb/s the encoder keeps too little of 8-12 kHz to
   hold anything that changes within a cycle (the encoder's shortest window is 2.7 ms, most of his 3.75 ms cycle).

**What it means.** Through the chain, every sound reads about 0.31 at 8-12 kHz, whatever its breath does; his clip
reads 0.44. So no box sound could ever have matched him there: the 92 % shared miss on the breath's pulse at
8-12 kHz was the chain's, not the box's. His own clip rules the chain's codec out: his codec kept what ours does not.
Step 6 had found his codec between ffmpeg's 64 kb/s (cut at 12.5 kHz, harsher than his) and 96 kb/s (cut at 18 kHz,
gentler), and the pilot's chain took the harsher end.

## Seal: his codec, from his clip (written 2027-01-01 05:05 UTC, before running)

ffmpeg's AAC on two channels cuts white noise (20 dB down) at 12.0 kHz at 64 kb/s, 13.6 at 72, 15.0 at 80, 15.8 at
88 and 96. His clip's edge is 15.5 kHz. A fake shaped like his ũ, with his background, at his level, put through
each bitrate and measured as his clip is (where his loud frames' content ends; the share of empty cells, 40 dB or
more under their band's median, at 8-15 kHz in his ũ's frames), predicts:
1. **His clip's edge lies between the 80 and 88 kb/s fakes' edges** (and well above 64 kb/s's).
2. **His share of empty cells at 8-12 kHz is nearer the 80-96 kb/s fakes' than the 64 kb/s fake's.**

### Outcome (his codec, from his clip), 05:07 UTC

1. **Held, with the edge measure redone** (the sealed one, 20 dB under the 12-14 kHz level, found no edge in his
   clip at all, because his own 12-14 kHz level is uneven; redone as each setting's level against 10 kHz in 500 Hz
   steps): his ũ falls from −6 dB at 14.5 kHz to −22 at 15 and −27 at 15.75; ffmpeg at 80 kb/s falls at 15.25 kHz,
   at 88 kb/s at 16, at 64 kb/s already at 13.
2. **Not telling:** the empty cells do not tell the bitrates apart (as sealed: his 0.1 %, every bitrate 6-8 %; with
   each frame's own median instead: every setting and his near 0.1-0.3 % at 8-12 kHz).

So the chain's codec should be ffmpeg's AAC at about 84 kb/s on two channels (his wall), not 64. At 84 kb/s and his
level the pulsed fake keeps its pulse (0.50 at 8-12 kHz, 0.53 at 4-8 kHz; dry 0.68 and 0.54) and the steady one
stays at 0.31: the measure reads again. His own 0.44 lies between.

## Seal: the box's sounds through the corrected chain (written 2027-01-01 05:07 UTC, before running)

r1, r3 and f1 heard again, the same sounds and seeds, through the chain at his level and 84 kb/s (`MOLD_CHAIN=his
MOLD_BITRATE=84k`); the tonal distance from this chain's own reader numbers; the texture-nearest among the sounds
under 5 bars tonally. Also, as sealed at 05:02, the level alone (64 kb/s) on the files holding the 12 nearest.
Predictions (the corrected chain):
1. **The breath's pulse at 8-12 kHz** is a shared miss (same side, beyond 2 bars) for under half of the 12
   texture-nearest (it was 92 %).
2. **The low-frequency source misses stay:** H1-H2, the low strike (decay 0.2-1 kHz), the 1-2 kHz crest and the
   slope each remain a shared miss for at least 8 of the 12 nearest (they were 12, 10, 9 and 9).
3. **The texture-nearest sound comes closer:** under 3.0 bars (it was 3.23).
4. **The tonal-nearest sound moves away** by 0.1 bars or more (it was 2.18): the old codec's cut at 12 kHz hid part
   of the box's too-bright high band.

### Outcome of the size sweep as first run (sealed 04:39), 05:10 UTC

**Not testable as run.** The stiffness search held his pitch (within 100 cents) at only 8 of its 28 steps: it read
the pitch from the texture measure's cycle marks, which land at three to four times the true rate on a sound that is
not cleanly voiced (errors of 2,000-2,500 cents), and the secant then walked the wrong way. Where it did hold his
pitch, H1-H2 jumped by up to 14 bars between neighbouring sizes of one mouth (m1189: −0.8 at ln_size −2.3, −1.7 at
−1.9, +12.8 at −1.3, +0.6 at −0.7), so H1-H2 follows something more abrupt than size, most likely whether the folds
close at all. The search is rewritten (the pitch by autocorrelation on the ũ, corrected for the window; a grid over
the stiffness from −4 to 4, then the secant between the two points that bracket his pitch; checked on D7: 265.1 Hz
against the marks' 265.2, and on test tones within 0.1 Hz) and the sweep runs again after the chain's re-hearing,
through the corrected chain, against the same sealed predictions.

### Outcome of the level alone (sealed 05:02, predictions 2-4), 05:14 UTC

The 12 texture-nearest sounds (the old chain's), heard again at his level through the same 64 kb/s codec (gaps in
the old bars; median over the 12; shared miss = same side beyond 2 bars):

| Measure | Old chain | His level, 64 kb/s | His value |
|---|---|---|---|
| Breath's pulse 8-12 kHz | −6.7 (100 %) | −5.2 (92 %) | 0.44 (box 0.30 → 0.33) |
| Breath's pulse 4-8 kHz | −3.6 (67 %) | −3.0 (58 %) | 0.41 |
| H1-H2 | +6.5 (92 %) | +6.6 (92 %) | 10.3 dB (box 17.5) |
| Low strike (decay 0.2-1 kHz) | +5.4 (83 %) | +5.7 (83 %) | −1.45 dB (box +0.2 to +0.4) |
| Crest 1-2 kHz | +4.2 (83 %) | +4.1 (75 %) | 0.05 (box 4.6) |
| Slope | +3.5 (75 %) | +3.2 (67 %) | −16.5 dB/oct (box −14.3) |
| Breath 2-4 kHz (ap) | −2.1 (58 %) | −4.0 (75 %) | +5.2 dB (box +1.8 → −1.0) |
| Breath 4-6 kHz (ap) | +0.8 (33 %) | −0.1 (8 %) | +11.0 dB (box 14.8 → 10.5) |

2. **Failed:** the pulse at 8-12 kHz is still a shared miss for 92 % (as the fake foretold: the codec, not the level).
3. **Held:** the four low-frequency source misses moved by 0.1-0.4 bars.
4. **Failed:** the nearest sound's texture distance rose, 3.23 to 3.44.

And one the seal did not foresee: the old chain's rounding noise had been counted as the box's breath. At his level
the box's breath between the harmonics at 2-4 kHz is 6 dB under his (it read 3 dB under), and at 4-6 kHz it matches
him (it read 4 dB over).

## Seal: is the engine fine enough for texture? (written 2027-01-01 05:14 UTC, before running)

The 4 sounds nearest him by texture (the old chain's list), each rendered at level 2 (88.2 kHz) and level 3
(176.4 kHz) with the same numbers and seed, each heard 3 times through the corrected chain. Predictions:
1. **Every texture measure's median change** (level 3 against level 2, over the 4) is under 1 bar: the engine's step
   rate does not limit the texture.
2. **The tonal distance** changes by under 0.3 bars (median).

### Outcome (is the engine fine enough for texture?), 05:22 UTC

`analysis/onemouth/mold_diag_levels.json`. Level 3 against level 2, the 4 sounds (texture distance, corrected chain):
m1128 3.77 → 3.75, m1174 3.55 → 3.53, m1189 3.57 → 5.50, m934 4.39 → 4.20.
1. **Failed.** Four texture measures moved by a bar or more (median): the breath's pulse at 8-12 kHz −1.75 (level
   3 is further from him), the strike's crest at 0.2-1 kHz −1.30, the cycle-to-cycle unsteadiness at 4-6 kHz +1.18
   and at 6-8 kHz −1.04. One of the four (m1189) changed its whole manner: its slow pitch wobble moved by 20 bars.
2. **Held.** The tonal distance did not move (median change 0.0005 bars).

So the engine's step rate is fine enough for the skeleton but not for the texture: at level 2 the texture carries an
error of one to two bars that the tonal measures never showed (the pilot's level check was made on tonal measures).
Anything trained on level 2 with texture in view must count that error, or use level 3.

**The sweep again (05:23 UTC, before running):** the same 4 mouths (the old chain's texture-nearest, as sealed),
the fixed pitch search, heard through the corrected chain; judged against the 04:39 predictions unchanged, a size
counting as holding his pitch within 100 cents.
