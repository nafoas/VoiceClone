# The one mouth: full-detail data and tools (Step 0 of ONE_MOUTH_WORKPLAN)

What we have, what we cannot get, and what stands in for it. Checked 2026-12-15 from 16:54 UTC. Downloaded files
live in `out/onemouth/data/` (git-ignored, treated as untrusted data: read as numbers only, never run).

## Starting point (0.1)

- Commit at the start of the work: `434391c52506be0829d5cda45da1db38bd76de2c`.
- The stopped model ("before", for comparison only): `models/evolve/phrase1id_es.pkl` and `phrase1id_best.json`
  (gen 1112, total 2.428), branches 1-3 in `models/evolve/branch_*`.

## Tools (0.2): installed and checked on textbook cases

`scripts/onemouth/tools_check.py` → `analysis/onemouth/tools_check.json`.

| Tool | Textbook check | Result |
|---|---|---|
| scikit-fem 12.0.2 (finite elements) | resonances of a rigid 3 × 2 × 1 cm box against the exact formula | worst error 0.011 % |
| gmsh 4.15.2 + meshio 5.3.5 (meshes) | a closed rigid cylinder, 4 cm × 0.5 cm radius: lengthwise resonances n·c/2L, first sideways resonance 1.8412·c/(2πa) | 0.001 % and 0.34 % |

(gmsh needed system libraries: libglu1-mesa, libxcursor1, libxinerama1, libxft2.)

## Full-detail data (0.3)

| Source | What it gives | Access | Status |
|---|---|---|---|
| **Dresden Vocal Tract Dataset** (Birkholz et al. 2020) | 22 sounds × 2 speakers: MRI, finite-element meshes, 3D-printable models, calculated and measured volume-velocity transfer functions (0-10 kHz, 0.96 Hz steps), flow / pressure / SPL for six flow powers | `https://vocaltractlab.de/dvtd.zip`, 1.13 GB, downloaded and verified | **Have it.** Hosted on figshare (collection 10.6084/m9.figshare.c.4869732) and mirrored at vocaltractlab.de; the article is CC BY 4.0, the dataset's own licence was not stated on the part of the page read. We use it only to check our own solver and do not redistribute it. Measured transfer functions: by reciprocity (loudspeaker at the mouth, microphones at the glottis and at the plugged mouth), 100 Hz-10 kHz; the printed models' walls are hard PLA, 4 mm thick, so the measured curves have rigid walls. |
| DVTD's own finite-element setup (from its `misc/` scripts, read as data) | Helmholtz equation, linear elements; c = 345 m/s, ρ = 1.18 kg/m³; glottis: unit inward particle velocity; lips: the impedance of a radiating sphere-like opening of the lip radius ("wedge": z = ρc·(ka)²/(1+(ka)²) + iρc·ka/(1+(ka)²)); walls: real impedance 500·ρc (from Fleischer et al. 2018); output: volume velocity at the lips over volume velocity at the glottis | in the zip | **Have it.** Everything needed to reproduce their answers (Step 3g). |
| Rabbit nasal airway, 3D (Corley et al. 2009, PMC2931321) | 3 adult female New Zealand White rabbits, 4.3-4.8 kg. Nasal airway (without nasopharynx): volume 5.85 ± 0.24 cm³, surface 113 ± 5 cm², length 6.64 ± 0.21 cm | No mesh download or "on request" statement found (not fully confirmed) | **Numbers only.** Stand-in for the nose's top rung: these totals in the labyrinth rung. |
| Rabbit airway micro-CT (Oberoi et al. 2020, Front. Vet. Sci.) | 3D-printed airway model from scans of two ~3.5 kg rabbits | "inquiries to the corresponding author" | **Not downloadable.** |
| MorphoSource rabbit scans | skull / head CT | not yet checked (usually needs an account) | **Open.** If it needs an account, Da Boss decides. |
| **Ex vivo rabbit larynges** (Döllinger et al. 2018, PMC6037535) | 11 New Zealand White larynges (female, 4-5 kg), 414 runs. Onset: flow 61 ± 11 ml/s, subglottal pressure 707 ± 346 Pa, F0 494 ± 112 Hz. All runs: flow 42-180 ml/s, pressure 123-3287 Pa, F0 315-858 Hz, SPL 54-92 dB. Fold length 4.1 ± 0.4 mm (from the summary, to verify). Open quotient 0.83-1, closing quotient 0.32-0.41. Supply tube 6 mm diameter. | open access | **Have the numbers** (some from a summary, marked to verify). The "free rabbit test" in Step 3a. |
| 3D rabbit fold model (Chang et al., PMC5101034) | Larynx ≈ 1 × 1 × 1 cm; cover ≈ 1 mm thick; body / cover stiffness 60-90 / 8-12 kPa; density 1000 kg/m³, Poisson 0.3. Subglottal pressure 0.72-1.05 kPa, flow 33-50 cm³/s. F0 545-611 Hz simulated vs 419-728 Hz measured in vivo. Airflow: 1D Bernoulli, separation at the narrowest point (moving it changed amplitude 3 %, F0 1 %) | open access | **Have the numbers.** Top-rung fold geometry and stiffness (Step 3a). |
| In vivo evoked rabbit phonation (Ge et al. 2009, PMC4684265) | 10 NZW rabbits, 3-5 kg; flow 143 cm³/s → 71-85 dB SPL (15 cm) | open access | **Have the numbers.** |
| M5 glottis pressures (Scherer, Fulcher, Li) | pressure along the fold surface for many gaps, angles and pressures; separation points | papers (PMC3078031, PMC3292608) | To read in Step 3a. |
| Fricative noise sources (Shadle 1985/1990; Pont et al. 2019) | measured / simulated source spectra and places | papers | To read in Step 3e. |

**A first fact worth noting (not yet a finding):** the real rabbit larynges, with no mouth attached and stretched
by weights, sounded at 315-858 Hz. Prince speaks at 215-394 Hz. His pitch is at or below the bottom of their range.
What that says about his folds (longer, slacker, heavier, or the mouth pulling the pitch down) is for Step 3a.
