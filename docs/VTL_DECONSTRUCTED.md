# VocalTractLab's mouth, taken apart (Method step 1)

Da Boss (12-09): *"we take the VTL mouth, in its' entirety, then we entirely deconstruct it ... each individual part,
each surface, each cavity, each texture, every single aspect of it ... assume nothing ... even look into how the air
moves, how the buzz works."* (ROADMAP, "THE METHOD NOW".)

**Source read:** our build, `engine/VocalTractLabBackend/src/VocalTractLabBackend/` (VocalTractLab 2.x by Peter
Birkholz, GPL). Speaker (anatomy) file: `JD3.speaker` (an adult man). Every statement below cites the file and
function it comes from; "measured" marks what we ran ourselves rather than read.

**Status:** step 1 complete for N and M (12-09; folds, seal place and length, closing and release speed added the same evening). Sections 0 and 13 are the short version.

## 0. How a sound is made, end to end (the pipeline)
1. **Gestures** (§3b): "a n a" becomes gestures on 8 tiers (vowel, lips, tongue tip, tongue body, velum, glottal
   shape, pitch, lung pressure). Each consonant owns its articulator; the rest is blended.
2. **Movement** (§3b): each of the 19 controls glides to its target (5th-order, τ = 12 ms), sampled every 2.5 ms.
3. **3D shape** (§2): the controls place a fixed skull (palate, upper teeth, throat's back wall), a rotating jaw
   with its teeth, lips riding half on the jaw, a two-circle tongue with liftable sides, a morphing velum, a
   larynx on the hyoid, an epiglottis. Mirror-symmetric.
4. **Tube** (§4): the 3D shape is cut at right angles to its centre line; each cut's open area (one channel only)
   and perimeter; 40 sections, each the narrowest cut inside it, labelled with who formed it.
5. **Side parts** (§5): a fixed 11.4 cm nose from one human's measurements with four sinus bottles; piriform
   fossae; a 23 cm windpipe. The velum's opening is a number (2 cm² × VO) that sets the nose's entrance.
6. **Buzz** (§10): the geometric glottis: two fold edges swinging as skewed sines with a lag, amplitude from the
   pressure across them, plus a chink leak. (Our VTL Prince: his recovered buzz as airflow instead.)
7. **Air** (§6-8): every section is air mass + air springiness + friction + yielding wall; kinetic losses at
   narrowings; noise where jets hit obstacles; solved every sample (44.1 kHz).
8. **Out** (§9): lips + nostrils (pistons in an infinite wall) + the neck's skin.

## 1. The anatomy file: what the mouth is built from (`JD3.speaker`, `VocalTract::readAnatomyXml`)

**Coordinates** (all of `VocalTract.cpp`): x = forward (towards the lips), y = up, z = sideways; z = 0 is the
midline. Only the **left half** is built; every surface is mirrored to make the right half (the `*_TWOSIDE`
surfaces). So the mouth is exactly symmetric, always. Units cm, cm², degrees. The midline is what the tube is
cut along (section 4).

The anatomy file fixes everything that does **not** move while speaking. JD3 (an adult man) has:

| Part | Numbers in JD3 | What they mean |
|---|---|---|
| Hard palate | 9 "ribs" p0..p8 along the upper tooth row, from the back molars (x 0.2, 2.3 cm from midline) to the front incisors (x 4.7, on the midline); vault height 1.3 / 1.15 / 1.43 / **1.6** / 1.4 / 0.7 / 0.15 / 0 / 0 cm; side steepness 39.5-60.8° | the roof of the mouth: a dome 4.5 cm long and 4.6 cm wide at the back, highest (1.6 cm above the tooth line) 2.8 cm behind... i.e. at p3, falling to the teeth at the front (the alveolar ridge is where the height drops from 0.7 to 0 between p5 and p7) |
| Upper teeth | per rib: height 0.5 (molars) to 0.8 cm (incisors); thickness 1.05 cm (molars) to 0.65-0.85 cm (incisors) | a row of boxes standing on the tooth line, with 0.15 cm grooves between neighbours (`GROOVE_DEPTH`) |
| Jaw (mandible) | 9 ribs on the lower tooth row (x 0.2..4.55); floor depth 1.5 cm at the back, 0 at the incisors; pivot ("fulcrum") at (-6.5, 2.0), i.e. 6.5 cm behind the back teeth and 2 cm above the tooth line; rest position 1.2 cm below the upper teeth; tooth roots 0.8 cm | the lower jaw is a rigid body that rotates about a point near the ear (the jaw joint) and slides forward/back |
| Lower teeth | height 0.5-0.7 cm; thickness 1.05 (molars) to 0.9 cm (incisors) | as the upper |
| Lips | width 1.3 cm | lip half-width at rest (the mouth corner lies on a path from the premolars to 1 cm in front of the incisors) |
| Tongue | tip radius 0.2 cm; body radii 1.8 × 1.8 cm; root follows the hyoid automatically (TRX = 0.938·TCX − 5.11, TRY = 0.831·TCY − 3.03) | the tongue is built from two circles (a big body circle and a small tip circle) joined by a blade, and a root down to the hyoid (section 2) |
| Velum (soft palate) | three midline outlines: low, mid, high (5 points each); uvula 0.7 wide, 0.9 high, 0.7 deep; nasal port at most 2.0 cm² | the soft palate's shape is a blend of three stored outlines; it is not built from muscles |
| Pharynx | back wall pivot (-2.37, 1.21), tilted -98°; depth (side to side) 3.8 cm at the top, 3.4 cm lower; top of the back wall at y = -1.4 | the throat's back wall is a straight plate that rotates; its width sets the throat's cross-section |
| Larynx | two midline outlines, "narrow" and "wide" (8 points each: front wall, ventricle step, back wall), depth 1.0 cm; epiglottis 0.5 wide × 1.6 high × 1.4 deep, at 100° | the voice box's upper tube (the vestibule above the folds); the hyoid (HX/HY) moves it and blends narrow↔wide |
| Piriform fossae | length 2.5 cm, volume 1.5 cm³ | the two pockets beside the larynx; **not part of the 3D shape**: added later as one side tube (section 5) |
| Windpipe | 23 cm | subglottal tube (section 5) |
| Nose | 11.4 cm | the nasal cavity; **not part of the 3D shape**: a fixed tube of areas (section 5) |

**Surfaces that are only for drawing or helper geometry** (`initSurfaceGrids`): the radiation surface, the two "fill"
surfaces between the teeth rows (LEFT/RIGHT_COVER: the cheeks' inner side, flat), and the `*_ORIGINAL` copies
(rest-state templates that are moved each frame).
## 2. The 3D surfaces, one by one (`VocalTract::init*`, `calcSurfaces`, `calcLips`, `calcTongue`)

### 2a. Hard palate and upper teeth (`initJaws`): fixed
Each of the 9 ribs is a Bezier curve from the tooth line, rising at the rib's angle to the vault height, then
flat to the midline. The upper teeth are 25 ribs (3 per gap between palate ribs): each tooth is a box (inner edge
on the tooth line, outer edge `thickness` outwards along the arch normal, `height` down). Between teeth the
height dips 0.15 cm: real interdental grooves. **The palate and upper teeth never move**: they are the skull.

### 2b. Jaw and lower teeth (`initJaws`, then moved by JX/JA in `calcSurfaces`)
Same construction mirrored downwards: the mouth floor goes 1.5 cm below the lower tooth line at the back, 0 at
the incisors; the backmost ribs are slanted. The lower teeth are built at rest (`LOWER_TEETH_ORIGINAL`) and
moved every frame as one rigid body with the jaw.

### 2c. The lip-corner path (`initJaws`)
The corner of the mouth may only slide along a fixed path: along the outer face of the upper teeth from the
second premolar (rib 4) to the gap between the incisor and the canine (rib 6), then out to a point 1 cm in front
of the incisors (scaled to palate length: 1 cm for a 4.5 cm palate). Two versions: wide (corner farther out
sideways, z = −1.0 × palate depth/4.6) and narrow (z = −0.4 × ...). This is what lets the lips round or spread.

### 2d. Larynx and epiglottis (`initLarynx`)
The vestibule (the tube from the folds up to the epiglottis) is built from 5 ribs, each two quarter-ellipses
(back half, front half) from the midline outline outwards to the larynx depth (1.0 cm), the top ribs widening to
the pharynx depth (3.4 cm). Two complete versions exist, narrow and wide; the hyoid parameters blend them
(section 3). The epiglottis is a curved leaf (4 ribs × 5 points): 0.5 cm wide, 1.6 cm high, 1.4 cm deep, cupped.
### 2e. Velum (soft palate) and uvula (`initVelum`, `calcSurfaces`)
Three complete velum surfaces are stored (low, mid, high; 6 ribs each, from where the velum meets the throat's
back wall to the back edge of the hard palate). Every frame: `A = (1−s)·high + s·mid` with s = VS (velum
*shape*), then `A = (1−t)·A + t·low` with t = VO clipped to 0..1 (velum *opening*). So a lowered velum is a
**shape morph** that bulges into the mouth-pharynx tube; the back 1.2 cm of the hard palate is bent to meet it.
The uvula is a fixed half-ellipsoid (0.7 × 0.9 × 0.7 cm) stuck on the velum's edge. **The opening into the nose is
not computed from this shape**: it is simply `area = 2.0 cm² × VO` (zero for VO ≤ 0), placed at the centre-line
position of the velum's tip (`calcCrossSections`). The geometry only changes the *oral* side.

### 2f. Lips (`calcLips`, `getImportantLipPoints`)
The lips are carried by the jaw at **half** its rotation and half its forward slide (angle 0.5·JA, 0.5·JX): the
lower lip does not follow the jaw fully. The corner of the mouth moves along the lip-corner path (2c): LP
(protrusion) sets how far along; LD (lip distance) blends the narrow and the wide path. The midline lip edges are
placed at a closing height `yClose` halfway between the upper and lower gum edges, then ±LD/2 above and below.
**LD < 0 means the lips press together** (the overlap is capped at 0.05 cm each); the edges are clamped between
the upper and lower teeth. Protrusion also shortens the lips' front-to-back depth from 1.0 to 0.3 cm. A rule in
the cutting (section 4): when both lips are cut and touch at the midline, the whole cross-section is closed.
So in VTL **an M is one number**: LD below 0, with the lips riding on the jaw.

### 2g. Tongue (`calcTongue`, `calcTongueRibs`, `tongueSideParam*`): the part an N depends on
- **Midline outline** from four pieces: the root (a Bezier from the hyoid, its bend point TRX/TRY), the back (an
  arc of the body ellipse, centre TCX/TCY, radii 1.8 × 1.8 cm), the blade (a Bezier whose bend point is
  TBX/TBY), and the tip (an arc of a 0.2 cm circle, centre TTX/TTY). The tip is a separate circle that can be
  placed independently of the body: **the tip moves on its own.**
- **Root on autopilot**: with `automatic_calc=1`, TRX and TRY are set from the body position and the hyoid
  (TRX = 0.938·distance − 5.11; TRY = 0.831·TCX − 3.03). Not controlled independently in practice.
- **The tongue cannot pass through the palate**: every midline point that would go above the roof is moved back
  onto it, along a direction that depends on where it is (forward, down, or towards a centre point at (0, −1.5)).
  **A closure is the tongue lying on the roof**, flattened against it: contact, not overlap.
- **Sides**: the tongue is 37 ribs across (33 moving, 4 fixed under the tip); each rib has a left and right side
  height. Side heights at 5 points along the tongue: root 1.0 cm (fixed), TS1, TS2, TS3, and a copy of TS3 at the
  tip (never above 0). TS 0 → 0.3 raises the sides 0 → 1.0 cm; beyond 0.3 the height stays and only a "bracing
  force" grows. **Negative TS3 lowers the sides at the tip: only for laterals (L)**. The sides are smoothed
  (factor 0.5) and checked so neighbouring ribs never cross.
- **"Bracing" sets a minimum opening** (`tongueSideParamToMinArea_cm2`, applied in `calcCrossSections`):
  TS above 0.2 keeps the channel open at least 0 → 0.15 cm² (needed for fricatives: a hiss needs a slit that
  never fully closes); TS3 below −0.05 keeps a **side channel of up to 0.25 cm² at the tip region: the L**.
  TS2 governs the back region (no side channel allowed there), TS3 the tip region (from 2 cm behind the tip's
  front to the lower lip).
- A bulge 0.5 cm high at the tongue root ("as for our model speaker JD") is added to the shape.

**What separates N from L in VTL, read from the code:** the tip seals at the midline the same way for both. For
an N the sides stay up (TS3 ≥ −0.05), so after the seal nothing is open across the whole cut; for an L, TS3 < 0
lowers the sides and a side channel (≥ 0.25 cm² with bracing) carries the air past the seal. **An N needs a
tongue whose sides can seal against the teeth and gums while its tip seals the midline.**

### 2h. Epiglottis and the cheeks' inner side
The epiglottis is re-aimed every frame so that it never cuts into the tongue root (angle at least 100°, at most
45° beyond vertical). The "fill" surfaces between the tooth rows are flat side walls (the cheeks' inside).

## 3. The 19 controls: what each one moves

Measured (`scripts/takeapart/vtl_parts.py`, part A; JD3, each control swept to its minimum and maximum from the
neutral shape, others neutral). Positions are cm from the glottis along the 16.8 cm tube; "Δ" is the change in
log area at the three most changed sections (−10 ≈ closed). Neutral resonances: 495 / 1184 / 2562 / 3219 Hz.

| Control | Range | What it is | Where it acts | Biggest effect |
|---|---|---|---|---|
| HX hyoid forward/back | 0..1 (relative) | blends the narrow and wide larynx | 2.8-4.3 cm (larynx) | back: larynx tube narrows (Δ −0.8) |
| HY hyoid up/down | −6..−3.5 cm | raises/lowers the whole larynx | 2.3-5.3 cm | low: longer tract, F1 495→398; high: shorter, F1 592 |
| JX jaw forward | −0.5..0 cm | slides the jaw | lips/teeth (15.8-16.7) | small |
| JA jaw angle | −7..0° | opens the jaw (rotation about the joint) | front of the mouth (15.6-16.4) | open: F2 1389; closed: F1 388 |
| LP lip protrusion | −1..1 cm | rounds and pushes the lips out | lips (15-16.7) | protruded: F1/F2 down (420/1044) |
| LD lip distance | −2..4 cm | the gap between the lips | lips | **< 0: the lips seal (an M/B/P)**; Δ −10 |
| VS velum shape | 0..1 | blends the two closed velum outlines | 8.4-9.4 cm (velum) | narrows the oral pharynx under the velum |
| VO velum opening | −0.1..1 | lowers the velum; **nose port = 2 cm² × VO** | 8.9-9.9 cm | fully lowered (with a neutral tongue) it touches the tongue: the *oral* passage shuts |
| TCX/TCY tongue body | −3..4 / −3..1 cm | the 1.8 cm body circle's centre | 4.8-15 cm | the body can close anywhere from the pharynx to the hard palate |
| TTX/TTY tongue tip | 1.5..5.5 / −3..2.5 cm | the 0.2 cm tip circle's centre | 12.4-15.6 cm | **TTY high: closure at the alveolar ridge (an N/D/T)** |
| TBX/TBY tongue blade | −3..4 / −3..5 cm | the bend point of the blade between body and tip | 9.4-14 cm | raises/lowers the blade; can close the palate region |
| TRX/TRY tongue root | | the root's bend point | | **no effect**: set automatically from the body and hyoid |
| TS1, TS2 side elevation | 0..1 | raise the tongue's sides at the back/middle | 5.8-10.4 cm | mild (Δ −0.6); above 0.2: minimum opening for fricatives |
| TS3 side elevation (tip) | −1..1 | raise or **lower** the sides at the tip | 11.2-14.4 cm | negative: side channels (L, ≥ 0.25 cm²); positive: sides braced (s) |

There is **no control for**: the cheeks, the hard palate, the teeth, the nose, the sinuses, the walls' tissue, the
pharynx's back wall (fixed), anything sideways other than the tongue's side heights (the mouth is always
symmetric).
## 3b. How VTL moves: gestures and timing (`GesturalScore.cpp`)
- Speech is written as **gestures on 8 tiers**: vowel, lip, tongue tip, tongue body, velum, glottal shape, F0,
  lung pressure. Each gesture has a target, a duration and a time constant τ.
- **Who controls what** (`calcTractParamTargets`): the vowel gesture sets all 19 controls. When consonant gestures
  are active, every control becomes the average of their (vowel-dependent) shapes, but **each consonant has full
  control of its own articulator**: a lip consonant owns LP and LD; a tongue-tip consonant owns TTX, TTY and
  **TS3** (the tip's side height: the N/L switch); a tongue-body consonant owns TCX, TCY, TS2. The velum tier then
  overwrites VO alone.
- **Coarticulation**: each consonant is stored three times (next to a, i, u); the one used is blended by where the
  current vowel sits in a 2D vowel space (`getContextDependentConsonant`). So an N before "a" and before "i" differ
  in the tongue body, not in the tip.
- **Movement**: every control approaches its target through a **5th-order critically damped system** with time
  constant τ (default **12 ms**; lung pressure 5 ms; pitch 30 ms), continuous in position, speed, acceleration
  and the next two derivatives (`calcParamCurve`). Movements are smooth S-curves that never overshoot; a new target
  starts from wherever the last one left off. Each control also has a speed factor per direction (JD3: all 1.0).
  Curves are sampled every 2.5 ms (400 Hz) and handed to the airflow simulation, which interpolates in between.
- A 12 ms τ means a closure or release covers most of its distance in about 40-60 ms, but the last millimetre (the
  seal itself) is crossed quickly: area falls steeply near contact because the tongue lies against the roof.

## 4. From 3D shape to tube: the centre line, the cuts, the areas, who forms each section

(`calcCenterLine`, `getCrossProfiles`, `getCrossSection`, `calcCrossSections`, `crossSectionsToTubeSections`)
1. **The centre line** ("mu-line"): from the glottis to the lips, a smooth line midway between the upper and
   lower midline outlines, ending at a lip plane (the more posterior lip's front, after Lindblom 2007). 129
   points.
2. **Cuts**: at each centre-line point, a plane at right angles to the line slices all surfaces. Each slice gives
   an upper and a lower profile across the width: 96 samples over 5.5 cm (0.57 mm each). The tongue is cut
   separately and merged into the lower profile.
3. **The one-channel rule**: starting at the midline and going outwards, the profile counts only from the first
   place open by more than 1 mm, and only until it closes again (below 0.1 mm). "More than one closure within the
   profile are not allowed." So a closed midline with open sides counts the side opening (an L); a closed midline
   with closed sides is a full closure (N, D, T).
4. **Area** = the sum of the gap over the width (both halves mirrored); **perimeter** = the length of both
   profiles. Perimeter matters for the losses (section 7).
5. **Who forms it**: the articulator label of a cut is the surface under the middle 0.5 cm: lower teeth, else
   lower lip, else tongue, else "other". In front of the tongue tip, tongue cuts are relabelled "other" (the mouth
   floor). The labels decide where hiss is made (section 8).
6. **Minimum openings** (fixed in the code, whatever the shape): 0.15 cm² from 5 mm behind to 3 mm in front of
   the upper incisors ("the gaps between the teeth"; needed for f/v and "th"), plus the bracing minima of 2g.
   **No full closure is possible within 5 mm of the upper incisors.** An N's seal must lie farther back.
7. **40 tube sections**: 16 equal ones from the glottis to the velum's tip (the pharynx), 24 from there to the
   lips, longest at the back (mouth length/16) and shortest at the lips (mouth length/32). **Each section takes the
   smallest area of the cuts inside it**, and that cut's articulator: a seal anywhere inside a section closes it.
## 5. The tube system: mouth-pharynx, nose, sinuses, fossae, windpipe

(stock `Tube.cpp`; our build's additions are listed at the end of this section)

| Part | Sections | Shape | Where it joins | Notes |
|---|---|---|---|---|
| Windpipe (trachea) | 23 × 1 cm | first 4 cm², then 3 cm², ... | lungs → glottis | the lungs are a pressure source at its bottom |
| Glottis | 2 (lower, upper) | set every step by the vocal-fold model; 0.3 cm long each | trachea → pharynx | section 10 |
| Pharynx | 16 equal | from the 3D cut | glottis → velum tip | the piriform fossae join at pharynx section 3 |
| Mouth | 24, finer towards the lips | from the 3D cut | velum tip → lips | radiates at the lips |
| Nose | 19 × 0.6 cm = 11.4 cm | **fixed table** (Dang & Honda 1994, subject 1): 1.63, 2.07, 2.72, 3.59, **4.24**, 3.26, 3.04, 3.04, 2.72, 2.5, 2.39, 2.39, 1.85, **0.76**, 1.41, 1.74, 1.30, 1.74, **0.76** cm² | joins the junction at the velum tip; radiates at the nostrils | only its first 4 sections change: they run from the velum opening area to section 4's area along a square curve (`setVelumOpening`) |
| Paranasal sinuses | 4 Helmholtz resonators: volumes 11.3, 6.8, **33.0**, 6.2 cm³; necks 0.3/0.3/0.45/1.0 cm long, 0.185/0.185/0.145/0.11 cm² | a neck and a ball of air | nose sections 8, 9, 11, 12 | their walls: no mass, resistance 6500 (heavier damping than the tract) |
| Piriform fossae | 5 sections, 2.5-3 cm, 1.5-2 cm³ (both sides together), tapering to a closed end | a dead-end side tube | pharynx section 3 (just above the glottis) | can be switched off; a quarter-wave notch in the spectrum (~4-5 kHz in a man) |

So: **the nose is not built from anatomy at all**. It is one measured human's nasal area table, stretched to the
speaker's length, with four sinus "bottles" on the side. Only its entrance responds to the velum.
### 5b. What our engine build adds (marked `[bun]` in `engine/VocalTractLabBackend`; off unless set)
The 3D mouth code (`VocalTract.cpp`) is untouched. In `Tube.cpp`, `TdsModel.cpp`, `Synthesizer.cpp` we added:
side anatomy settable per speaker (windpipe, nose areas and length, sinus scale, fossae: VTL otherwise always
carries the human ones whatever the speaker file says); wall tissue settable per section; up to 4 side pockets
(neck + cavity) off any mouth section; the friction slit half-width settable (VTL: 0.6 cm, human); Sondhi &
Schroeter wall losses (friction and heat, ~√f); nostril damping; sound radiated by the yielding walls; an output
band limit; and **`addFlow`: the tube driven by a given airflow (his recovered buzz) instead of VTL's folds**.
12-10: **`addArea`: folds whose opening is given (his buzz as the opening) with the lungs pushing air through**,
optionally shrinking as pressure builds above them, as VTL's geometric folds do (`docs/HIS_BUZZ.md` §5).

## 6. How the air moves: the time-domain simulation (`TdsModel.cpp`)

(stock `TdsModel.cpp`; constants: air density 1.14e-3 g/cm³, sound speed 350 m/s, viscosity 1.86e-4, 44.1 kHz)

Every tube section is an electrical analogue, solved every sample (implicit, θ = 0.505; Cholesky solver):
- **Mass of the air** (inertance) L = ρ·(length/2)/area for each half of the section.
- **Springiness of the air** (compliance) C = volume/(ρc²).
- **Friction with the walls** (viscous resistance) R = 2μ·length·(a²+b²)/(π a³ b³), for an ellipse with
  half-axes a, b. **The ellipse's long half-axis is never below 0.6 cm** (`MIN_RADIUS_CM`, "corresponds to area
  1.1 cm²"): below that the cross-section is treated as a slit 1.2 cm wide, which makes friction climb steeply
  as a section closes, "roughly equivalent to that of a rectangular slit". **This is a human-sized constant**:
  in a mouth shrunk to 0.6 every section is narrower than 1.1 cm², so every section is treated as a 1.2 cm wide
  slit, wider than his whole mouth.
- **Kinetic losses** ("turbulence losses", on): where air goes from narrow to wide, all of its jet's pressure is
  lost; from wide to narrow, Bernoulli's law applies. Done only where a section feeds exactly one next section
  (not at branches).
- **Glottis entrance**: Bernoulli (k = 1) from the windpipe into the glottis and between the two glottis halves.
- **Junction inertance** at area changes (`getJunctionInductance`).
- **The junction at the velum** is a three-way branch: pharynx, mouth, nose.
- **Transvelar coupling** (off by default): sound passing *through* the closed soft palate's tissue into the
  nose, from filtered pressures under and above the velum.
- Every 2.5 ms (`vtlSynthesisAddTube`) a new tube is handed in and the shapes are interpolated sample by
  sample in between.
## 7. The walls: texture, losses, yielding

Every section's wall is a mass-spring-damper per unit area (stock): **mass 2.4 g/cm², resistance 5000, stiffness
100000** (cgs), the same everywhere (tract, nose, fossae); sinuses: mass 0, resistance 6500. The wall's area is
the side of a cylinder: `2√(πA) × length` (**a circle's perimeter, not the 3D geometry's perimeter**). The wall
moves with the pressure (`softWalls`, on), takes in and gives back air ("wall current"). Its effect: it raises
the lowest resonance when the tract is closed (the "closed-tract" resonance, ~180-200 Hz in a man: the hum of an
N or M is partly the walls ringing with the air's mass) and damps the low resonances. The glottis sections have
no soft walls. **No texture**: walls are smooth (friction comes only from the area and the slit rule above); the
teeth's grooves exist in the 3D shape but only act through the incisor minimum area (section 4).
## 8. Noise: where hiss is made

(`calcNoiseSources`, `calcNoiseSample`) Noise is never "added"; it is made where the air jets through a narrow
place, as a pair of dipole sources in the section downstream (at an obstacle), with strength
`gain × |v| × v² × √area` (velocity cubed: Stevens) and a low-pass "colour" set by where it is:

| Constriction | Gain | Colour (cutoff) | Notes |
|---|---|---|---|
| Glottis (aspiration, h) | 1e-6 × aspiration level (default −40 dB) | 10 kHz (flat) | always present just above the glottis |
| Tongue at the teeth (s, sh, t, d) | fricative 1e-6 / plosive 0.8e-6, blended by how high the tongue tip's sides are | 5000 Hz / 1500 Hz | **no noise at all if the tip's sides are lowered (a lateral, L)** |
| Tongue elsewhere (k, x) | 0.4e-6 | 800 Hz | a "wall source" |
| Lower lip (f, p, b) | f 2e-6 / p,b 0.5e-6, blended by how close the teeth are | 8000 / 500 Hz | |

Gain fades to 0 between 0.5 and 1.0 cm² (no noise in open vowels), and falls linearly below 0.15 cm² (no
noise while closing: an "implosion"). Up to 4 constrictions at once. **Every threshold is in human cm²**.
For an N or M: while sealed there is no flow, so no noise; at the release a short burst at 1500 Hz
(tongue) or 500 Hz (lips).
## 9. Sound leaving the body: radiation from lips and nostrils

At the last mouth section and the last nose section, the air meets a **piston-in-a-wall** load (a resistor
R = 128ρc/(9π²A) in parallel with a mass L = 8ρ/(3π√(πA)), A = the opening's area). The sound we hear is the
sum of: lip flow + nostril flow + **skin flow** (`radiationFromSkin`, on): the pressure just above the glottis
passed through a filter, "the outer larynx skin" vibrating (the "voice bar", what you hear through a closed
mouth). A sealed mouth radiates only through the nostrils and the neck skin. **The head is an infinite wall**
(the piston formula); nothing models a small head, cheeks, or fur.
## 10. The buzz: the vocal-fold models

VTL ships three; JD3 selects the **geometric glottis** (`GeometricGlottis.cpp`, after Titze's 1989
four-parameter model). The two others (two-mass model, after Ishizaka & Flanagan; triangular glottis) are
self-oscillating and unused by default.

**The geometric glottis is a moving shape, not a vibrating body.** Each frame:
- **Length** = rest length × √(F0 / rest F0) (stretching raises pitch); **thickness** = rest thickness × rest
  length / length. JD3: rest length 1.6 cm, thickness 0.45 cm, rest F0 120 Hz.
- **Two edges**, lower and upper, each moving as a skewed sine at F0; the upper lags the lower by PL = 1.22 rad
  (the fold opens from the bottom up and closes from the bottom up: the "convergent-divergent" wave). Pulse
  skewness PS warps the phase (slow opening, fast closing).
- **Amplitude** = 0.0011 × √(pressure across the folds) × (rest length / length) × RA: about 0.1 cm at 8000 dPa.
  **It feels the mouth**: the pressure above the folds (low-passed) is subtracted, so a closure that builds
  pressure in the mouth (a stop) weakens the buzz. A nasal leaves the nose open, so the buzz goes on.
- **Shape along the fold**: from the front (fixed, x = 0) to the back (the vocal process, rest opening XB/XT)
  each edge is `x(t) = rest·t + displacement·sin(πt)`: a bow. The area of each edge = the integral over the
  length, both folds, **plus a chink**: a permanent gap between the arytenoids (CA = 0.05 cm², CL = 0.4 cm long):
  the breathy leak.
- Extras: double pulsing (DP, every second pulse smaller), flutter (FL, slow pitch wobble from three sines:
  12.7, 7.1, 4.7 Hz), aspiration strength (AS, the noise at the glottis).
- **The two edge areas become the two glottis tube sections**; the airflow itself is computed by the airflow
  simulation, so the flow pulse is shaped by the throat and mouth (the air's mass skews it). The voice and the
  mouth act on each other only through pressure and flow.

**In VTL Prince we did not use any of this**: `vtlSynthesisAddTubeFlow` (our addition) injects his recovered
buzz as a flow into the glottis section instead.
### 10b. The two folds that really vibrate (`TwoMassModel.cpp`, `TriangularGlottis.cpp`; part F)

Both are **bodies with mass**, not moving drawings. Each fold is two masses stacked (lower and upper), each on a
spring to its rest place and a damper, joined to each other by a coupling spring:

| | Two-mass (Ishizaka & Flanagan) | Triangular (Birkholz) |
|---|---|---|
| Masses (lower / upper) | 0.125 / 0.025 g | 0.12 / 0.03 g |
| Thickness (lower / upper), length | 0.25 / 0.05 cm, 1.3 cm | 0.24 / 0.06 cm, 1.3 cm |
| Springs (lower / upper), coupling | 80000 / 8000, 25000 dyn/cm | the same |
| Spring stiffening (cubic term) | η 100 | 100 |
| Damping ratio (lower / upper) | 0.1 / 0.6; **+1 while touching** | the same |
| Contact springs while touching | 240000 / 24000 dyn/cm | the same |
| How pitch is set | Q = 1 + (F0 − 158)/100: masses ÷ Q, springs × Q, **coupling × Q²** | Q = 1 + (F0 − 129)/125.5: masses ÷ Q, springs × Q, **coupling constant** (so it can reach 600 Hz) |
| Glottis shape | two parallel slits | a **triangle**: the front end fixed, the back end at the rest gaps XB/XT; when partly touching, the fraction closed (α) sets the contact; inlet 0.05 cm / outlet 0.01 cm for the air's pressure recovery |
| Extras | a back gap (EAA), DF | a back gap at the arytenoids (AA), aspiration noise (AS) |

**How they vibrate:** the air pressure on each mass's face (× length × thickness) pushes the folds apart; which
pressure each face feels depends on which slit is the narrower (Bernoulli: the narrowest slit sets the flow). The
springs pull them back; the upper mass follows the lower with a lag, so the air pushes harder while opening than
while closing, and that difference feeds the vibration. When they touch, the contact springs and extra damping
are tissue squashing. **F0 is not imposed**: it sets the folds' tension and mass (Q), and the pitch comes out of
the physics, the air and the tube together.

**Measured** (our engine, JD3's tube, each model selected in a copy of JD3, its own "modal" setting, held 0.5 s;
the pitch is the one the sound actually has):

| Model | commanded | man: "a" | man: N | man: D (sealed, velum shut) | ×0.6 tube: "a" | ×0.6 tube: N |
|---|---|---|---|---|---|---|
| Geometric (kinematic) | 120 / 200 / 400 Hz | exact | exact | **silent** | exact | exact |
| Two-mass | 120 | 106 | 105 | **silent** | | |
| | 200 | 212 | 202 | silent | 196 | 199 |
| | 400 | 490 | **stops** (−116 dB) | silent | 464 | 519 |
| Triangular | 120 | 120 | 118 | **silent** | | |
| | 200 | 201 | 196 | silent | 187 | 193 |
| | 400 | 405 | 401 | silent | 362 | 394 |

What this shows:
1. **A sealed mouth with the velum shut stops every model** (−115 dB and below: silence, once the air behind the
   seal is at lung pressure). The buzz needs the air to leave somewhere; in an N the open nose is that outlet.
   This is one more job of the velum: it keeps the buzz alive.
2. **The vibrating folds feel the mouth.** The same folds give a different pitch and different harmonics in a
   different shape (two-mass at 200 Hz: "a" 212, N 202; 2nd harmonic in the N −20.4 dB, where the geometric
   glottis gives −10.0). This is the voice and the mouth acting on each other (source-tract interaction).
3. **The two-mass model can't follow pitch** (25% sharp at 400 Hz) and stops in a man's N at 400 Hz: not for
   him. **The triangular one follows** within 2% in a man, and within 3-10% in a ×0.6 tube at 200-400 Hz (his
   median pitch is 265 Hz).
4. **The project has already made these bun-sized** (ROADMAP Step 2, 11-23..25): the triangular glottis scaled
   for a bun (lengths × s, masses × s³, springs × s) vibrates in his tube (`models/vtl_folds2_buzz2.json`, J 4.31).
   It was not adopted; his recovered buzz was kept. Whether he speaks with folds of his own or his recovered
   buzz is Da Boss's decision; step 2 brings it to him.

## 11. VTL's own "make it small" feature (`AnatomyParams.cpp`)

VTL can turn its adult man into anyone from 1 year old upwards, male or female (`calcFromAge`, `setFor`). It is
**13 human measurements** (lip width, mandible height, lower/upper molar heights, palate height, palate depth,
hard-palate length, soft-palate length, pharynx length, larynx length, larynx width, vocal-fold length, the
mouth-pharynx angle), each a growth curve over age from imaging studies, and then a **non-uniform** reshaping of
the whole man to match: milk teeth replace molars (and molars are removed when the palate is too short), the
pharynx shrinks more than the mouth (children have short throats), the velum, tongue circles, epiglottis, uvula,
larynx and nasal port are scaled to the new parts, and the control ranges are rescaled.

**This is exactly "a person made small", in code**: a human of another age, the same body plan with a child's
proportions. Our VTL Prince was not even that: it was the adult man scaled evenly (×0.6), which keeps an adult's
proportions in a tiny size. Neither is a little creature.

**The translation key VTL already has** (`adaptArticulation`, `transformX`, `transformY`): to move a shape from
one anatomy to another it does not copy numbers; it re-expresses each position **relative to landmarks**:
- forward/back behind the hard palate scales with the **soft-palate** length; in front, with the **hard-palate**
  length (so a tongue position "halfway along the hard palate" stays halfway along it);
- up/down scales with the **pharynx length** at the back and with the **front height** (palate + molars +
  mandible) at the front, blended by how far forward the point is;
- angles (jaw), relative settings (hyoid X, lip protrusion, velum shape and opening) carry over unchanged; lip
  distance scales with height; tongue side heights with the palate's width.

This is the method's step 4 in miniature (positions keyed to anatomy, not to numbers). It only works between two
humans. For Prince the landmarks themselves will differ (a diastema, a long narrow palate, incisors that do
different work): step 2 must say what each landmark *is* in him.
## 12. What an N and an M actually use (knock-out tests, measured)

### 12a. VTL's own N and M shapes (part B)
VTL has **no N or M shape of its own**. In its gestural model an N is its alveolar closure (the same shape as D and
T: `tt-alveolar-closure`) plus a velum gesture; an M is its labial closure (`ll-labial-closure`, as B and P) plus a
velum gesture. One version per neighbouring vowel (a, i, u), blended during speech.

| Shape (JD3 man) | Seal | Where | Seal length | Mouth cavity behind the seal | In front | Tongue-tip sides |
|---|---|---|---|---|---|---|
| alveolar closure (a) | tongue tip, 0.0001 cm² | 2.07 cm behind the lips | 0.86 cm | 28.7 cm³ | 2.2 cm³ | 0 (level) |
| alveolar closure (i) | tongue | 1.49 cm | 0.56 cm | 11.3 cm³ | 1.2 cm³ | 0 |
| alveolar closure (u) | tongue | 2.61 cm | 0.66 cm | 14.9 cm³ | 2.3 cm³ | 0 |
| labial closure (a) | lower lip | 0.40 cm | 0.54 cm | 28.8 cm³ | 0 | +0.15 |
| alveolar **lateral** (a): its L | tongue, but **0.25 cm² open** | 2.11 cm | none | 24.4 cm³ | 2.5 cm³ | **−1.0** (sides down) |

So VTL's N and L put the tongue tip **in the same place**; the only difference is the sides: level (sealed against
the teeth and gums) for N, lowered 1 cm for L, leaving 0.25 cm² of side channel.

### 12b. Knock-outs on a held N and M (part C)
JD3 man, his own folds ("modal", 120 Hz), velum port 1 cm², 0.5 s held, measured after 0.2 s. H2-H4 are the
2nd-4th harmonics against the 1st (dB); bands are energy against the whole 50 Hz-8 kHz (dB).

| Held sound | Level | H2 | H3 | H4 | 0.5-1k | 1-2k | 2-4k | 4-8k | What it shows |
|---|---|---|---|---|---|---|---|---|---|
| **N stock** | −32.7 | +3.4 | −9.8 | −23.3 | −26.5 | **−40.0** | −20.5 | −51.4 | nasal resonances 240, 960, 1440, 2160, 2760 Hz; dips 600, 840, 1320, 1800, 2400 |
| N, velum shut (= held D) | −115 | | | | | | | | **silence**: with mouth and nose shut the air stops, so the folds stop |
| N, velum 2 cm² | −32.6 | +3.4 | −10.4 | −25.5 | −24.3 | −36.8 | −17.6 | −48.1 | a wider port barely matters above 1 cm² |
| N, walls rigid | **−26.7** | **+8.9** | **−19.6** | −18.7 | −27.8 | −34.6 | −25.9 | −57.3 | **the soft walls damp the hum's low resonance** (6 dB) |
| N, no skin radiation | −33.0 | +6.4 | −7.4 | −21.2 | −26.3 | −39.5 | −20.2 | −51.1 | the neck's skin adds a little low sound |
| N, no piriform fossae | −32.6 | +3.5 | −9.9 | −23.7 | −26.9 | −42.7 | −26.0 | −42.7 | only above 2 kHz (their notch near 4-5 kHz) |
| N, no kinetic losses | −30.7 | +4.5 | −8.9 | −21.1 | −27.3 | −41.0 | −21.3 | −52.1 | small |
| N, no noise | = stock | | | | | | | | a held nasal has no jet: no noise |
| **N, no paranasal sinuses** | −33.4 | +1.8 | **−2.9** | −20.7 | **−20.5** | **−11.5** | −19.5 | −49.7 | **the sinuses are what keep the murmur dark at 1-2 kHz (28 dB)** |
| **N, no oral side branch** | −33.2 | +3.3 | −7.3 | −24.6 | **−18.0** | **−29.0** | −19.8 | −45.1 | **the sealed mouth behind the tongue absorbs 0.5-2 kHz (9-11 dB)** |
| N, friction slit 0.2 cm | = stock | | | | | | | | the human slit constant does not matter for a held nasal |
| **M stock** | −33.1 | +3.0 | −9.3 | −22.3 | −26.4 | −37.3 | −17.6 | −43.4 | as the N below 1 kHz; dips at 1200, 1680 (its longer mouth branch) |
| M, walls rigid | −26.4 | +9.9 | −20.5 | −22.6 | | | | | as N |
| M, no sinuses | −34.1 | +0.5 | −1.7 | −19.6 | −19.1 | −26.0 | −16.7 | −42.1 | as N, 11 dB |
| M, no oral side branch | −33.8 | +2.3 | −6.4 | −24.3 | −16.3 | −28.3 | −15.0 | −41.4 | as N |
| **L, velum open** | −33.3 | +2.4 | −2.7 | −25.1 | **−12.3** | **−21.7** | −17.8 | −38.8 | sound also leaves through the mouth around the tongue |
| L, velum shut | −37.1 | −2.3 | −3.0 | −17.7 | −16.4 | −19.5 | −23.1 | −35.0 | an oral L: 600, 1080, 1440 Hz |
| a, velum shut | −30.9 | −3.2 | −4.1 | −7.9 | −3.0 | −6.8 | −18.6 | −38.8 | the vowel for comparison |

**What makes VTL's N an N and not an L, measured:**
1. **The sound leaves only through the nose.** Every bit of the oral path is shut, sides included. Any side channel
   (the L) puts 14 dB more into 0.5-1 kHz and 18 dB more into 1-2 kHz.
2. **The sealed mouth behind the seal is a side branch that absorbs** (0.5-2 kHz, 9-11 dB). Its length sets where
   its absorptions fall: an N's mouth branch is shorter than an M's, so their dips differ (N 1800, M 1200 Hz).
3. **The sinuses absorb the murmur's middle** (1-2 kHz by 28 dB in N, 11 dB in M). Without them, an N is bright.
4. **The soft walls damp the hum's low resonance** (6 dB), shaping how "hummy" it is.
5. The velum only needs to be open (about 1 cm² in a man); wider changes little.
6. The folds keep buzzing because the nose lets the air out; seal the nose too and everything stops.

### 12c. The nose's shape, and the same parts at Prince's size (part D)
Same held sounds; "x0.6" = the whole man shrunk evenly to Prince's scale (lengths ×0.6, areas ×0.36, side
anatomy too), pitch raised ×1/0.6 (200 Hz) so the harmonics fall on the same resonances.

| Held sound | H2 | H3 | H4 | 0.5-1k | 1-2k | 2-4k | 4-8k | What it shows |
|---|---|---|---|---|---|---|---|---|
| N stock | +3.4 | −9.8 | −23.4 | −26.6 | −40.9 | −21.3 | −48.3 | |
| N, nose a plain tube of the same volume | +4.1 | **−0.2** | **−12.2** | −24.4 | −39.8 | −17.2 | −44.4 | **the nose's internal narrowings make the cliff after the 2nd harmonic (10-11 dB)** |
| N, nose without its narrow nostril end | +4.9 | −7.1 | −19.4 | | | | | the nostril narrowing: 3 dB of it |
| M stock / plain-tube nose | +3.1 / +2.9 | −9.4 / **+0.4** | −22.4 / −12.1 | | | | | the same for M |
| **N ×0.6 stock** | +2.6 | −13.7 | −20.0 | −15.7 | −24.8 | −29.4 | −23.9 | |
| N ×0.6, walls rigid | +8.0 | **−34.4** | −11.4 | −17.8 | −25.6 | −29.8 | −28.3 | **at his size the human-tissue walls fill in the hum's cliff by 21 dB** |
| N ×0.6, no sinuses | +1.6 | −4.3 | −18.4 | −7.4 | −16.0 | −17.0 | −20.7 | sinuses still darken everything above the hum (8-12 dB) |
| N ×0.6, no oral side branch | +2.1 | −11.0 | −24.0 | −13.3 | −17.4 | −21.7 | −18.0 | the sealed mouth still absorbs (7 dB at 1-2k) |
| N ×0.6, no skin radiation | +2.2 | −14.6 | −20.9 | | | | | negligible |
| M ×0.6 stock / walls rigid | +1.5 / +7.5 | −14.1 / **−29.7** | −20.2 / −13.1 | | | | | as N |

**For Prince this is the most important table in the document.** His measured hum (PRINCE_IDENTITY.md): the 3rd
harmonic 32-52 dB below the 1st (deepest on n1/n3: 45-47). A shrunk human N gives 14. The things in VTL that set
that number are (1) **the walls' tissue** (human tissue at his size: −14; rigid: −34), (2) **the nose's internal
shape** (its narrowings: ~10 dB), (3) the sinuses. Not the mouth's shape. So the hum is made by the nose and the
walls; the N/L distinction is made by the mouth (12b).

### 12d. VTL's own timing for N, M, D, L (`scripts/takeapart/vtl_timing.py`; its planner, "a_a", 90 ms consonant)
| | Seal | Velum open (> 0.05 cm²) | Seal area after the release: 2.5 / 5 / 10 / 20 / 40 ms (cm²) |
|---|---|---|---|
| N | 0.352-0.442 s (90 ms) | **0.322-0.466 s: opens 30 ms before the seal, closes 25 ms after the release**, peak 0.95 cm² | 0.19 / 0.31 / 0.57 / 1.16 / 2.32 |
| M | 0.352-0.439 s (87 ms) | the same | 0.13 / 0.29 / 0.48 / 0.83 / 1.33 (lips open more slowly after the first 5 ms) |
| D | 0.352-0.422 s (70 ms) | shut | 0.04 / 0.19 / 0.44 / 1.03 / 2.21 |
| L | never sealed | shut | (side channel ≥ 0.25 cm² throughout) |

So in VTL the vowels on both sides of an N are nasalised for 25-30 ms; the seal itself opens about 0.2 cm² in
the first 2.5 ms (in a man; ×0.36 in Prince's size: ~0.07 cm²).

### 12e. Every human-sized constant in VTL (what would be wrong in a little creature unless replaced)
| Constant | Value | Where | Effect |
|---|---|---|---|
| Friction slit half-width | 0.6 cm | `TdsModel::prepareTimeStep` | below 1.1 cm² every section is a 1.2 cm wide slit (our build: settable) |
| Noise area thresholds | 0.15 / 0.5 / 1.0 cm² | `calcNoiseSources` | when hiss starts, fades, dies |
| Incisor minimum area | 0.15 cm² within −5/+3 mm of the incisors | `calcCrossSections` | no seal possible near the incisors |
| Bracing minimum areas | 0.15 cm² (fricative), 0.25 cm² (lateral) | `tongueSideParamToMinArea_cm2` | the L's side channel, the s's slit |
| Tongue side lift | 1.0 cm at TS = 0.3 | `tongueSideParamToElevation_cm` | how far the sides can rise or fall |
| Open/closed thresholds in the cut | 1 mm open, 0.1 mm closed | `getCrossProfiles` | what counts as a channel |
| Profile width | 5.5 cm, 96 samples | `VocalTract` | the widest mouth it can cut |
| Wall tissue | 2.4 g/cm², 5000, 100000 (cgs) | `Tube` | the hum's low resonance and damping (12c: decisive at his size) |
| Nose | Dang & Honda subject 1, 11.4 cm, 0.76-4.24 cm² | `Tube::initNasalCavity` | the hum's cliff (12c) |
| Sinuses | 11.3, 6.8, 33.0, 6.2 cm³ | same | the murmur's darkness (12b) |
| Windpipe | 23 cm, 2.5-4 cm² | `initSubglottalCavity` | subglottal resonances |
| Radiation | piston in an infinite wall | `calcMatrix` | how sound leaves the lips and nostrils (a big head) |
| Folds | 1.6 cm long, 0.45 cm thick, 120 Hz rest, 0.1 cm swing at 8000 dPa | speaker file, `GeometricGlottis` | the buzz |
| Lip geometry | 1 cm protrusion per 4.5 cm palate, lip depth 0.3-1.0 cm | `initJaws`, `getImportantLipPoints` | the M's seal |
| Movement time constant | 12 ms | `GesturalScore` | how fast everything moves |

### 12f. Where the seal sits and how long it is (part E; held N, stock man)
| Change from VTL's N | Narrowest (cm²) | Seal from the lips, long (cm) | Mouth behind (cm³) | 0.5-1 kHz | 1-2 kHz | First dips (Hz) |
|---|---|---|---|---|---|---|
| VTL's N | 0.0001 | 2.07, 0.86 | 28.7 | −26.5 | −40.0 | 600, 840, 1320 |
| tip 0.5 cm forward | 0.0001 | 1.77, 0.84 | 29.8 | −26.8 | −40.6 | the same |
| tip pressed 0.5 cm up | 0.0001 | 2.39, 0.89 | 27.7 | −26.1 | −39.5 | 600, 840, 1320 |
| blade raised 1 cm (longer seal) | 0.0001 | 2.45, 0.91 | 23.1 | −24.4 | −37.3 | 840, 1320, 1680 |
| body lowered 1 cm | 0.0001 | 2.05, 0.86 | 32.9 | −27.6 | −40.8 | 600, 840, 1320 |
| body raised 0.5 cm | 0.0001 | 2.10, 0.87 | 22.6 | −25.1 | −39.3 | 840, 1320, 1680 |
| **tip 0.5 cm back** | **0.054** | (not sealed) | 28.4 | **−17.6** | **−26.6** | 480, 1200, 1560 |
| **tip 1.0 cm back** | **0.88** | (not sealed) | 28.2 | −6.7 | −14.9 | 480, 840, 1200 |
| **tip's sides lowered** (TS3 −0.2) | **0.19** | (not sealed) | 30.4 | −16.6 | −25.4 | 480, 960, 1200 |
| tip's sides lowered (TS3 −0.5) | 0.25 | (not sealed) | 31.4 | −14.1 | −22.9 | 480, 960, 1200 |

**While the seal is complete, where it sits and how long it is barely matter** (≤ 2.4 dB in any band); they
move the dips a little, through the size of the mouth left behind (a smaller mouth behind: higher dips).
**A leak changes everything**: 0.05 cm² left open (tip 5 mm too far back) is already 9-13 dB toward an L, and
the side channel (sides lowered) is the L itself. In his size a 0.05 cm² leak would be ~0.02 cm². So an N is
"completely sealed or not", not "sealed here or there".

### 12g. How fast it closes and opens (`scripts/takeapart/vtl_release.py`; its planner, a-N-a / a-M-a)
**Where speed comes from in VTL** (`GesturalScore::calcTractParamTargets`): while a consonant gesture is on,
all 19 controls move with that consonant's time constant τ (the mean, if several); once it ends, with the
vowel's τ. So **the closing speed is the consonant's τ and the release speed is the next vowel's τ**. Both are
limited to 5-40 ms. A speaker file can make each control faster one way than the other (velocity factors;
JD3: all 1). The 5th-order movement reaches half-way in about 4.7 τ and 90% in about 8 τ (τ 12 ms: 56 and 96 ms).

**Closing too slowly never seals.** With the consonant's τ at 24 ms (its gesture is 130 ms long) the tongue tip
only gets to 0.22 cm²; at 40 ms, 0.93 cm². **VTL's N then comes out as an approximant, an L-like sound**, with the
velum open; the M likewise (0.34 / 1.16 cm²). At 6 ms it seals for 130 ms; at 12 ms (VTL's own), 90 ms.

**The release** (vowel's τ changed alone):
| Release τ | Seal area 5 / 10 / 20 / 40 ms after (cm²) | 1-2 kHz back to −10 / −3 dB of the vowel | Click (2-8 kHz at release, vs the vowel) |
|---|---|---|---|
| N, 6 ms | 0.53 / 1.11 / 2.28 / 2.18 | 4 / 9 ms | +4.2 dB |
| N, 12 ms (VTL's own) | 0.31 / 0.57 / 1.16 / 2.32 | 7 / 19 ms | +1.7 dB |
| N, 24 ms | 0.15 / 0.26 / 0.53 / 1.11 | 27 / 39 ms | none (−4.7) |
| M, 6 / 12 / 24 ms | 0.54 / 0.29 / 0.24 at 5 ms | 9 / 19 / 34 ms to −3 dB | +3.1 / +4.0 / none |
(40 ms: the vowel itself is not reached in the window; not reported.)

**The vowel comes back over about 1.6 τ**, and only a fast release (τ ≤ 12 ms) has a small click. A slower
release is a gliding, click-less join. For Prince, whose transitions are slow and gliding (PRINCE_IDENTITY
trait 6), this is the important part: **a slow release is fine and gives his glide; a slow closing is not, because
it never seals.** That is a test for step 3: does his tongue tip actually reach a complete seal in the time his
N gives it? (An idea to test, not a cause: BUILD_RULES §0.)

Everything in step 1's list has now been measured for N and M.

## 13. Summary table: every part, its job, its job in N and M

| Part | What it is in VTL | Its job in N and M (measured, §12) |
|---|---|---|
| **Tongue tip** (own 0.2 cm circle, TTX/TTY) | moves independently of the body | makes the N's seal at the alveolar ridge, 2 cm behind the lips in a man |
| **Tongue sides** (TS3 at the tip) | lift/lower 1 cm, "bracing" | **the N/L switch**: level = sealed (N), lowered = side channel (L, 14-18 dB more 0.5-2 kHz) |
| **Tongue lies on the roof** (clipping) | the tongue cannot pass the palate | a seal is contact over 0.5-0.9 cm, not a point |
| **Lips** (LD < 0, half on the jaw) | one number closes them | the M's seal |
| **Velum** (VO, VS) | shape morph + a port area number | must be open (~1 cm² in a man is enough); opens 30 ms before the seal, closes 25 ms after |
| **Mouth behind the seal** | whatever the tongue leaves | a closed side branch that absorbs 0.5-2 kHz; its length separates N (shorter) from M (longer) |
| **Nose's internal shape** | one human's table | the cliff after the 2nd harmonic (~10 dB) |
| **Sinuses** | 4 Helmholtz bottles, 57 cm³ | the murmur's darkness at 1-2 kHz (28 dB in a man, 9 dB at his size) |
| **Walls** (tissue mass, damping, stiffness) | one human value everywhere | damp the hum's low resonance; **at his size they decide the cliff (−14 vs −34 dB H3)** |
| Neck skin radiation | the voice through the throat | small |
| Piriform fossae | dead-end side tube by the larynx | only above 2 kHz |
| Kinetic losses, noise, friction slit | jet physics | nothing in a held nasal; the release's burst |
| **Folds** | kinematic edges, pressure-driven amplitude (default); or two self-vibrating models (§10b) | keep buzzing because the nose vents the air; seal the nose and every model stops; the triangular one follows pitch and has already been made bun-sized |
| **Seal place and length** (§12f) | where the tip and blade touch | barely matter while complete; a 0.05 cm² leak is 9-13 dB toward L |
| **Timing** (τ 12 ms, 5th order) | smooth S-curves; closing = consonant's τ, release = vowel's τ | a closing too slow never seals (an L); a slow release only glides (no click) |

**In one sentence:** VTL makes an N by sealing the tongue's tip *and sides* against the roof and teeth so nothing
leaves the mouth, opening the velum ~30 ms early, and letting the nose (its narrowings and sinuses) and the
yielding walls shape a dark hum, with the sealed mouth behind the tongue as an absorbing side branch; an L is the
same tip with the sides lowered. **What step 2 has to find in a rabbit** is each of those jobs: a tongue tip that
seals on its own, tongue sides that seal against his teeth and gums, a velum that opens, a sealed mouth branch,
his nose's narrowings and recesses, and walls of the right stiffness for his size.
