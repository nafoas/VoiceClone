# Every part VocalTractLab uses for N and M, and the bun's own (Method step 2)

ROADMAP "THE METHOD NOW", step 2 (Da Boss, 12-09): *"we find the rabbit equivalents of all of those same things ...
structure must not compromise function ... it always is from the starting point of a Bun ... a Bnuy whose mouth
happens to have X characteristic. Not a human doing an impression."*

Step 1 (`docs/VTL_DECONSTRUCTED.md`) took VocalTractLab (VTL) apart and measured what each part does for an N and an
M. This document takes each of those parts and asks: **what does a rabbit have that does the same job?**

**Status (12-09):** first full pass, on paper and from the literature. Nothing is built or adopted. Step 3 (rebuild,
capacity tests: held n and m before any fitting) decides whether each answer here really works; his ear decides the
rest.

## How to read it

Every part gets one of the method's three classes, plus a fourth flag for his *model*:

| Class | Meaning | What step 3 does |
|---|---|---|
| **A: has it as is** | a real rabbit has a part doing the same job in the same way | model it as it is |
| **B: has it at another size or shape** | a real rabbit does the job with a different part or shape | model the bun's own shape and test that it does the job |
| **C: lacks the function** | no rabbit part can do it | the smallest change from a bun, with its why, in the ledger (BUILD_RULES §2 rule 9); heard before adoption |
| **M: his model lacks it** | the bun has it, but `prince_voice/bunmouth.py` / `bun_vtl.py` leave it out or get it wrong | fix the model. Not a change to his biology |

Sizes. Prince's mouth model runs at `size 0.8` of the 2.9 kg reference rabbit (about 1.5 kg if built the same way).
Step 1 compared VTL's man at ×0.6 ("a man shrunk to his size"). Rabbit numbers below from larger rabbits are scaled
to 1.5 kg by length (cube root of the weight ratio), and the raw figures are always given too.

## 1. The table

| VTL part (its job in N and M, step 1) | The bun's equivalent | Class | His model now |
|---|---|---|---|
| **Tongue tip** (seals at the ridge behind the teeth; place barely matters while complete, §12f) | the thin, mobile front of his tongue, lifted onto the palate just behind the incisors (incisive papilla, first palatine ridges) | **A** | has it: `tip` seals (area 0) 0.9-1.0 cm behind the lips |
| **Tongue sides** (level = sealed N; lowered = L's side channel, §12b) | the front of a rabbit's mouth is a narrow channel (about 6 mm across at the diastema): the front of his tongue fills it, so lifting it seals against the palate and the toothless gum ridges (the "bars") on both sides | **B** (gums instead of teeth; a narrower, easier seal) | **M**: the model is one tube; it has no sides at all (it cannot leak at the sides, nor say how well they seal) |
| **Tongue lies on the roof** (contact over 0.5-0.9 cm) | the tongue presses on the hard palate in every swallow and chew; the rabbit palate carries transverse ridges (14-16 in one description), across the airflow (a gasket, not a channel) | **A** | has it (the area clamps at 0) |
| **Lips** (the M's seal) | **lagomorph lip folds meet behind the incisors and close the mouth cavity** (so they can gnaw with the mouth shut). The upper lip itself is cleft, so a lip-to-lip seal in front of the teeth is unlikely | **B** (the seal is the lip folds, a few mm behind where a human's lips meet) | **M**: the model's lips cannot close: their smallest opening is 0.005-0.012 cm² (built-in 0.2 mm gap) |
| **Velum** (must open; ~1 cm² in a man = ~0.36 at ×0.6; opens 30 ms before the seal) | the long soft palate. In a normal rabbit the larynx is locked behind it into the nose (an obligate nose-breather): the nose route is a rabbit's default. His one adaptation (a lower larynx) is what lets it close for his mouth sounds; for N and M it only has to open again | **A** (with his existing adaptation) | has it; largest opening 0.29 cm² at his size: **to test** whether that is enough |
| **Mouth behind the seal** (closed side branch: absorbs 0.5-2 kHz in a man; 28.7 cm³, ≈ 6.2 cm³ at ×0.6) | his long, narrow mouth from the soft palate to the seal, plus the cheek spaces beside the cheek teeth | **B** (narrower: about 1.0-1.3 cm³ in the model) | the cheek spaces exist in the model as an option (`buccal`), off; **to test** whether the narrow branch does the job for *his* n (his first n's valley at 0.8-1.8 kHz) |
| **Nose's internal shape** (the cliff after the 2nd harmonic, ~10 dB) | a rabbit's nose is a labyrinth: its turbinates are far more scrolled than a human's (more surface per volume). 4.5 kg rabbits: 5.85 cm³ of airway, 113 cm² of surface, 6.6 cm long; scaled to 1.5 kg: ≈ 1.9 cm³, 54 cm², 4.6 cm | **B** (more of the same job: more narrowings, far more surface) | **M**: the model's nose is a smooth tube of ≈ 0.66 cm³ with ≈ 6 cm² of wall: a third of the air and **a ninth of the surface** |
| **Sinuses** (the murmur's darkness: −28 dB in a man, −8..−12 at ×0.6 if removed) | rabbits have two: the maxillary sinus (0.68-0.87 cm³ in 3-3.5 kg rabbits) and the dorsal conchal sinus (0.23-0.31 cm³), each a blind cavity with one opening at its front; no frontal sinus. Scaled to 1.5 kg: ≈ 0.31-0.40 and 0.10-0.14 cm³ | **B** (smaller than a shrunk human's 12 cm³) | **M**: the model has VTL's human sinuses ×0.05 in size = 0.007 cm³: none |
| **Walls** (tissue mass, damping, stiffness: at his size they decide the cliff, H3 −14 vs −34 dB, §12c) | his own soft tissue: thin cheeks and throat, a large tongue base, the nose lined with glands and mucus | **B** (values unknown: no rabbit vocal-tract wall measurements found) | **M?** the baseline's walls were *fitted*: 1.3-2.7 × a human's mass, up to 4.8 × the stiffness. Not derived from a bun |
| **Folds** (keep buzzing while the nose vents; seal everything and they stop, §10b) | rabbit vocal folds: 4.1 ± 0.4 mm long (4-5 kg rabbits), lamina propria 0.6 mm; they buzz at 315-858 Hz from excised larynges, from 707 Pa of lung pressure | **A** (see §3: his pitch is at the low edge) | his recovered buzz (a flow, no feedback from the mouth); bun-sized self-vibrating folds already built (3.8 mm long), not adopted. **Da Boss decides** |
| **Timing** (a closing too slow never seals: an L; a slow release only glides, §12g) | a smaller tongue moves a shorter distance, so for the same muscle speed it seals sooner | **A** (being small helps) | **to test**: does his tip reach a *complete* seal in the time each of his n's gives it? |
| Nostrils (where the hum leaves) | slit nostrils that twitch (2-120 times a minute) and can be closed by skin flaps: a control VTL doesn't have | **A** (+ a control) | `nostril` setting (fitted ×1.85) |
| Piriform fossae (only above 2 kHz) | piriform recesses beside the larynx (the food channels round a rabbit's locked-in larynx) | **A** | option, off (it made the "ee"s worse) |
| Windpipe | ~6-7 mm across | **B** (size) | has it: 6 cm × 0.33 cm² |
| Neck skin radiation (small) | thin, furred neck | **A** | engine default |
| Radiation from the head (a piston in an infinite wall) | a small round head: lows wrap round it | **B** (size) | PINNED (OPEN_PROBLEMS #41: a filter after the engine) |
| Incisor rule (no seal within −5/+3 mm of the incisors, 0.15 cm²) | a human constant of VTL's 3D cutter; his tube bypasses it | n/a | n/a |
| (no VTL part) **Nasopalatine ducts** | two slit-like ducts from the mouth (beside the incisive papilla) to the nose | a bun part VTL lacks | not modelled; expected to be negligible (to check once) |
| (no VTL part) **Epiglottis locked behind the soft palate** | the rabbit's normal breathing position | his adaptation unlocks it | decided (BUN_MOUTH: his one adaptation) |

## 2. Part by part

### 2a. The tongue tip: A
- A rabbit's tongue is long and narrow (about 52 mm in a 2.9 kg rabbit), anchored by the hyoid, with a big hump at
  the back (the lingual torus) and a thin, mobile front. Like every mammal's tongue it has intrinsic muscles in three
  directions (longitudinal, transverse, vertical): the muscles that shape the tongue without moving the whole of it.
  So a front that lifts on its own is ordinary rabbit anatomy.
- Where it seals: on the palate just behind the incisors. That is the incisive papilla (a diamond-shaped bump) and
  the first transverse palatine ridges (Mahdy & Mohammed 2021). In VTL's man the seal is 2.07 cm behind the lips (×0.6: 1.24 cm). His model's
  tip seals 0.9-1.0 cm behind the lips. §12f: while the seal is complete, where it sits barely matters (≤ 2.4 dB).
- Speed: §12g found that an articulator too slow for the time it is given never seals, and VTL's own N then comes
  out as an L. A small tongue has less distance to cover.

### 2b. The tongue's sides: B, and his model can't show them (M)
- In VTL the N/L switch is the sides of the tongue at the tip: level, they seal against the side teeth and gums (an
  N); lowered, they leave a channel each side (the L: 14-18 dB more sound at 0.5-2 kHz).
- **A rabbit has no side teeth there.** The front of its mouth is the diastema, the long toothless gap between the
  incisors and the cheek teeth, and it is the narrowest part of the mouth (about 6 mm across, against 12 mm at the
  back). The front of the tongue lies in that narrow channel between the two gum ridges. When it rises, its sides
  meet the palate's edges and the gum ridges. A 6 mm seal is narrower and easier than a human's 3-4 cm one.
- **His model is one tube** (an area at each point along the mouth). It has no sides, so it can neither make a side
  channel nor say how completely the sides seal. Step 1 showed what that hides: a leak of 0.05 cm² in a man (about
  0.02 cm² at his size; across a 6 mm channel, a gap of 0.3 mm) is already 9-13 dB of the way to an L.
- Step 3: the rebuild needs the tongue's sides explicitly (or at least a side-leak term), with a seal that is
  complete across the whole width.

### 2c. The lips: B, and his model's can't close (M)
- **The M's seal, the bun way.** Lagomorphs (rabbits, hares, pikas) have folds of skin on the lips that can meet
  *behind* the incisors, so they can gnaw with the mouth cavity closed (Animal Diversity Web, Lagomorpha). The upper
  lip is cleft (the "harelip") and the gape is small (20-30°). So the bun's M is closed by the lip folds just behind
  the incisors, not lip-to-lip in front of them.
- Acoustically that is the same job as VTL's lips: the whole mouth behind the seal becomes the closed side branch.
  The branch is a few mm shorter, a small fraction of his ~4.5 cm mouth.
- **His model's lips never close.** `lips = 0` leaves a 0.2 mm gap built into the profile: the smallest area is
  0.005-0.012 cm². That is a leak of the size step 1 showed turns an N toward L. It probably explains why the old
  fitter sealed his M with the *tongue* (L_REVIEW finding 3): the lips couldn't.
- N and M in a bun seal only a few mm apart (tongue tip on the palate behind the incisors; lip folds behind the
  incisors). In VTL's man they are 2 cm apart, and §12b found M ≈ N below 1 kHz, apart by its dips (1200 and 1680 Hz)
  and the closed branch's length. In a bun the difference will come more from *what the rest of the mouth does*:
  for an N the tongue fills the front; for an M the tongue lies low and the branch is bigger. That is a test for
  step 3, not a claim.

### 2d. The soft palate: A (with his adaptation)
- A rabbit breathes only through its nose: the epiglottis sits locked behind the soft palate, and mouth breathing
  happens only in severe distress (Varga, *Textbook of Rabbit Medicine*, 2014). So **sending the voice through the
  nose is a rabbit's natural state**. His one adaptation (a slightly lower larynx, BUN_MOUTH.md) is what lets the
  soft palate *close* for his mouth sounds. For N and M it only has to open again.
- The opening: his model's soft palate opens at most 0.29 cm² (0.45 cm² × size²). VTL's man needs about 1 cm²
  (2 cm² changes nothing, §12b), about 0.36 cm² at ×0.6. Below that, nothing was tested. Step 3: sweep the opening
  on a held n and m, and see where the hum starts to choke (§10b: with the way out shut, the buzz stops).

### 2e. The mouth behind the seal: B
- In VTL's man the sealed mouth is 28.7 cm³ (≈ 6.2 cm³ at ×0.6) and acts as a closed side branch that absorbs
  0.5-2 kHz. Removing it adds 7-11 dB there (§12b, §12c).
- His mouth from the soft palate to the lips is 1.0-1.3 cm³ in the model: long (about 4.5 cm) and narrow. A closed
  branch's dips are set mainly by its length; how deep they are depends on its width. So his branch should make dips
  in roughly the right places, but shallower. Night 4 (12-08) already called this the bun mouth's structural limit:
  a tube 0.3-0.8 cm² wide everywhere.
- What a bun has here: loose, fleshy cheeks, and the cheek spaces between the cheek teeth and the cheeks. Those
  spaces open onto the mouth and would add to the branch. The model has them as an option (`buccal`, off).
- His own n's set the target, not VTL's man: his first n has a valley at 0.8-1.8 kHz and a peak near 2.3 kHz.
  Night 4 found a bun mechanism for that pattern: the long soft palate narrowing the way into the mouth behind it.
- **If the capacity test shows that the bun's own mouth and cheek spaces cannot make his n's valley, this is the one
  place a rule-9 change may be needed** (§4).

### 2f. The nose: B (more of the same job), and his model's is far too smooth (M)
- Step 1 found the nose's narrowings make the hum's cliff (about 10 dB at the 3rd harmonic): a nose made as a plain
  tube loses it.
- A rabbit's nose is far more complicated than a human's. Its maxilloturbinates are "considerably more complex" than
  a rat's, a monkey's or a human's, with more surface for each cm³ of air (Corley et al. 2009, MRI of three 4.5 kg
  rabbits): 5.85 cm³ of airway, 113 cm² of surface, 6.6 cm long. Scaled to 1.5 kg: ≈ 1.9 cm³, ≈ 54 cm², 4.6 cm.
  That is about 19 cm² of wall per cm³ of air: passages about 1 mm wide, everywhere.
- His model's nose is ten smooth sections, 0.30→0.12 cm² × size² (≈ 0.66 cm³ at his size, ≈ 6 cm² of wall).
  **A third of the air and a ninth of the surface.** Sound loses energy to the walls in proportion to their area,
  more so at higher frequencies, so the real labyrinth should darken the hum far more than his model's tube does.
  L_REVIEW's first finding (his n and m murmurs 11-21 dB too bright at 0.7-1.7 kHz in every version) fits that, but
  it is an idea to test, not a cause (BUILD_RULES §0).
- **Correction (step 3, 12-10):** the "ninth of the surface" counted the bare tube only. The baseline's lining factor
  (×9.5 of a round tube, fitted 12-04) already gives its nose ~75 cm² of effective surface, more than a rabbit's
  (54 cm²). What it lacks is volume (0.86 cm³ against 1.95). Built at the rabbit's volume and surface, the nose made
  every murmur 8-10 dB brighter in the engine (`docs/BUN_REBUILD.md` §2).
- Step 3: a nose with the rabbit's volume, length and surface. In a one-dimensional tube that means many narrow
  parallel passages (the engine's slit losses can carry the surface), not one smooth pipe.

### 2g. The sinuses: B (small), and his model has none (M)
- Rabbits have two paranasal sinuses, the maxillary sinus (also called the maxillary recess) and the conchal sinus;
  each is a blind cavity with one opening into the nose at its front. There is no frontal sinus (Varga 2014). Micro-CT
  of five 3-3.5 kg rabbits (Bakıcı et al. 2020): maxillary sinus 0.68-0.87 cm³, dorsal conchal sinus 0.23-0.31 cm³
  (two methods; the table does not say whether these are one side or both). Scaled to 1.5 kg: ≈ 0.31-0.40 and
  0.10-0.14 cm³.
- His model uses VTL's four human sinuses at ×0.05 of their size: 0.007 cm³ in all. In effect, none.
- Step 1 at ×0.6: removing a shrunk human's sinuses (12 cm³) cost 8-12 dB of the murmur's darkness. A bun's are
  much smaller, so they will do less, and at higher frequencies. They are his, though, so the rebuild includes them.

### 2h. The walls: B (values unknown), and his model's were fitted (M?)
- At his size the walls decide the hum's cliff: VTL's human tissue gives H3 −14 dB, rigid walls −34; his hum is
  −45..−52 (§12c).
- No measurement of a rabbit's vocal-tract wall tissue was found. What is known: the oropharynx is narrow and the
  tongue base large (Varga 2014); the nasal cavity is lined with mucus and glands (a lateral nasal gland fills the
  whole wall between the nasal cavity and the maxillary sinus).
- His baseline's tissue was *fitted* (`models/trial_fixN_mouth.json`): mass 1.3-2.7 × a human's per area, stiffness
  0.9-4.8 ×, tube losses cut to ×0.58. A small creature's thinner tissue would be lighter per area, not heavier.
  L_REVIEW suspected the cut losses of making the vowels' resonances too sharp.
- Step 3: start from tissue values derived for his size (and say how), sweep them as a capacity test on a held n,
  and don't fit them to scores. Whether any value inside a bun's tissue range gives his cliff is exactly the kind of
  question a capacity test answers.

### 2i. The folds: A, his pitch at the low edge, and a decision for Da Boss
- Rabbit vocal folds (excised larynges of 4-5 kg rabbits, Döllinger et al. 2018): 4.1 ± 0.43 mm long, lamina propria
  0.6 mm thick. They buzz at 315-858 Hz (494 Hz at onset), starting at 707 ± 346 Pa of lung pressure, with 42-180 ml/s
  of air. In living rabbits (muscle-stimulated), 672 ± 203 Hz.
- The project's bun-sized self-vibrating folds (ROADMAP Step 2, 11-23..25; `models/vtl_folds2_buzz2.json`) came out
  **3.8 mm long** and at **904 Pa**: rabbit-sized folds at rabbit pressure, vibrating in his tube at his pitch.
- His median pitch is 265 Hz, below the lowest pitch those excised larynges made (315 Hz, in rabbits about three
  times his weight). For him, that means folds at the slack end of a rabbit's range.
- Step 1 (§10b): self-vibrating folds feel the mouth. They change pitch and harmonics with the shape (an N's 2nd
  harmonic −20 dB vs −10 with VTL's kinematic folds), and they stop when the air has no way out. His recovered buzz
  is a flow pushed in from outside, so his mouth can't act back on it.
- **This is Da Boss's decision, not mine (RULE ZERO):** does he speak with folds of his own (rabbit-sized,
  self-vibrating, answering his mouth), or with his recovered buzz (his own recorded voice source)? Both are "his".
  The difference is whether his mouth can act back on his voice.

### 2j. Everything else
- **Nostrils (A, plus a control).** Lagomorphs have skin flaps that can close the nostrils (ADW); a healthy rabbit's
  nostrils twitch 2-120 times a minute unless at rest (Varga 2014). For a hum they are open and still.
- **Piriform recesses (A).** The channels beside a rabbit's locked-in larynx. In VTL they matter only above 2 kHz.
- **Windpipe (B).** About 6-7 mm across; his model uses 6 cm × 0.33 cm².
- **Head radiation (B).** A small round head: pinned (OPEN_PROBLEMS #41).
- **Nasopalatine ducts (a bun part VTL lacks).** In the rabbit, a slit-like duct opens beside the incisive papilla on
  each side (Mahdy & Mohammed 2021) and runs up to the nose. If his N's seal sits behind them, the little space in
  front of the seal also leads into the nose. They are very narrow, so probably negligible; one check in step 3.
- **Incisors.** VTL won't let a seal form within 5 mm behind the incisors (a human constant of its 3D cutter). His
  tube is built from his own profile and bypasses that cutter, so it does not apply. His seals are behind his
  incisors in any case.

## 3. Has the bun got every part? (the answer so far)

**On paper, yes: every job VTL does for an N and an M has a bun part that does it** (classes A and B). None needs
a new organ. Several bun parts look *better suited* to a hum than a human's:
- the nose is the rabbit's normal airway;
- the turbinate labyrinth has far more surface to darken the sound;
- the narrow front of the mouth makes the tongue's seal easier;
- a lagomorph closes its mouth cavity with lip folds by habit.

**What is missing is in his model, not in his biology** (class M), in order of what step 1 measured as decisive:
1. **Seals that close completely.** Lips (lip folds) that close to zero; tongue sides that seal across the whole
   width. A 0.02 cm² leak at his size is most of an L.
2. **The nose's surface and volume.** A rabbit's labyrinth, not a smooth tube (a ninth of the surface now).
3. **Walls with bun values**, not fitted ones. Decisive at his size.
4. **His sinuses.** Small, but his.
5. **The soft palate's opening and the closing speed**, each checked against what an N needs.

## 4. Rule-9 candidates: only if step 3 shows a gap

None is proposed yet. One is likely to be tested: **the mouth behind the seal.** If the bun's narrow mouth plus its
cheek spaces cannot make his n's valley, the smallest change from a bun would be **roomier cheeks**: a bun whose mouth
happens to be a little wider behind the diastema. It keeps the rabbit's own layout: the long soft palate, the
diastema, the narrow front. It is not a human mouth's width. It would go in the ledger with its why, be tried
labelled, and be heard before adoption (BUILD_RULES §2 rule 9; beyond ±15% it also needs his OK, §5).

## 5. Seeds for step 4 (the same flexibility)

Each VTL control that matters for N and M, and the bun part that must have the same freedom:

| VTL control | Its job | Bun part | Same freedom? (to check in step 3) |
|---|---|---|---|
| TTX, TTY (tip) | seal at the ridge | `tip` (tongue front to the palate behind the incisors) | seals completely; speed |
| TS3 (tip sides) | N/L switch | tongue sides in the diastema channel | **not in the model yet** |
| TBX, TBY (blade) | seal length | front of the tongue | seal length barely matters (§12f) |
| TCX, TCY (body) | mouth behind the seal | `body`, `front` (the torus) | branch size |
| LD, LP (lips) | M seal, rounding | lip folds behind the incisors; `lips`, `round` | **lips can't close in the model** |
| VO, VS (velum) | open the nose | soft palate (`velum`) | opening ≤ 0.29 cm²: enough? |
| JX, JA (jaw) | opening | jaw (gape only 20-30°) | yes |
| HX, HY (larynx) | throat length | `larynx` (his lower larynx) | yes (his adaptation) |
| (not in VTL) | nostrils | nostril flaps | an extra control |

His movements stay his own. This only checks that his mouth *can* reach every seal and opening VTL's can, as easily.

## 6. A correction found on the way

`docs/BUN_MOUTH.md` cited PMC7711434 for "rabbit soft palate and epiglottis". That paper is about skull shape and
dental reference lines in pet rabbits. It says nothing about the soft palate. The facts it was cited for (the
epiglottis locked behind the soft palate, obligate nose breathing) are supported by Varga 2014 (below). The citation
is corrected there.

## Sources
- Animal Diversity Web, Lagomorpha (lip folds meet behind the incisors; skin flaps close the nostrils; diastema):
  https://animaldiversity.org/accounts/Lagomorpha/
- Varga M. 2014, *Textbook of Rabbit Medicine*, ch. 11 (obligate nose breathing, epiglottis engaged with the soft
  palate; two paranasal sinuses, no frontal sinus; nostrils twitch 2-120/min; narrow oropharynx, large tongue base):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC7150336
- Corley RA et al. 2009, MRI and CFD of rabbit nasal airflows (5.85 cm³, 113 cm², 6.64 cm; 4.46 kg rabbits;
  complex maxilloturbinates): https://pmc.ncbi.nlm.nih.gov/articles/PMC2931321
- Bakıcı C et al. 2020, micro-CT volumes of the rabbit nasal cavity (maxillary and dorsal conchal sinuses;
  3-3.5 kg): https://journals.viamedica.pl/folia_morphologica/article/view/64319
- Döllinger M et al. 2018, ex vivo rabbit larynges (vocal folds 4.1 mm; 315-858 Hz; 707 Pa):
  https://pmc.ncbi.nlm.nih.gov/articles/PMC6037535
- In vivo evoked rabbit phonation (672 ± 203 Hz; one of https://pmc.ncbi.nlm.nih.gov/articles/PMC4684257 and
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4684265, from a search summary; not read in full)
- Mahdy & Mohammed 2021, rabbit hard palate (palatine ridges; diamond-shaped incisive papilla with the nasopalatine
  duct's slit-like opening beside it; the 14-16 ridge count is from another description, via a search summary):
  https://pubmed.ncbi.nlm.nih.gov/33931912/
- Rabbit dentition and gape: MSPCA-Angell, https://www.mspca.org/angell_services/dental-anatomy-and-disease-of-the-domestic-rabbit/ ;
  MSU, https://www.canr.msu.edu/uploads/219/38708/Domestic_Rabbit_Dentition_x_Dr_Jay_Hreiz_0001.pdf
- Already in BUN_MOUTH.md: tongue length (PMC12249223), narrow rostral oral cavity (agmv.ro), lingual torus (MediRabbit).
- His model's numbers: measured here from `prince_voice/bunmouth.py` (size 0.8), `scripts/build/bun_vtl.py`,
  `models/trial_fixN_mouth.json`.
