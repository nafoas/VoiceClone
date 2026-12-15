# Step 3a report: his folds, how much detail they need

WORKPLAN Step 3a, done 2026-12-15 17:40-21:30 UTC (with a 2.5 h stop when the machine restarted).
- Code:
  - `prince_voice/onemouth/glottal_flow.py` (the airflow law);
  - `prince_voice/onemouth/folds.py` (the simulator and rungs r1-r4);
  - `prince_voice/onemouth/folds3d.py` (r5);
  - `scripts/onemouth/step3a_*.py`.
- Numbers: `analysis/onemouth/step3a_*.json`. Picture: `analysis/onemouth/step3a_flow.png`.

**The question:** how much detail must his folds have, so that a simpler fold model loses nothing his clip can
detect?

## How it was done

- **One simulator for every rung:**
  - the same plain tubes at his size: windpipe 6 cm × 0.33 cm², mouth 9 cm × 0.5 cm²;
  - the tubes are run exactly, at the fine time step Step 2 asked for (176.4 kHz);
  - the same airflow law (below) and the same measures for every rung.
- **The rungs:**
  - r1: one mass per fold;
  - r2: two masses (Ishizaka & Flanagan);
  - r3: body and cover, three masses (Story & Titze);
  - r4: r3 plus a leak at the back, left-right difference, tissue irregularity, the jet's turbulent push on the
    folds, and the jet's noise;
  - r5, full detail: the folds as 3D tissue, computed by finite elements.
    - Body and cover, with the rabbit stiffness Chang et al. measured (body 60-90 kPa, cover 8-12 kPa).
    - Seven fold shapes.
    - The air pushes on it strip by strip along the fold.
- **His settings were searched widely, not tuned by hand:**
  - 1,500 random settings per rung (sizes 0.28-1.05 cm, pushes 0.2-3 kPa, every mass, spring, gap and loss);
  - then an optimizer, started from the closest ones;
  - then a robustness check: every setting nudged by about 1 %, 24 times.

## 1. The airflow law, from measurements (built first)

Da Boss's top rung for airflow is "its measured effects". The sound hears the air at the folds through a few effects:
- how much air goes through for a given push;
- where the jet leaves the wall;
- the pressure the air puts on the fold surface.

These come from the M5 glottis, a Plexiglas model glottis measured at gaps 0.05-3.2 mm (Fulcher, Scherer & Powell
2011; Li, Scherer et al. 2012).

| Law | Error against M5 flows, gaps 0.1-0.8 mm | gaps 0.05-0.075 mm |
|---|---|---|
| Textbook constants (van den Berg: entrance loss 1.375, friction over the whole slit) | 10 % rms | 34 % |
| **Fitted two-effect law** (kinetic loss × 1.42, friction × 0.68 of the slit depth) | **6 % rms** | 21 % |

- **The fitted law is used for every rung.** The remaining error at the smallest gaps is consistent with the
  physical model's own tolerances (at those gaps a small error in the gap changes the flow a lot).
- **Where the jet leaves the wall** is a setting within its measured range: where the gap has widened to 1.05-2.24
  times its narrowest.
- **His size is inside what was measured:**
  - Reynolds number 160-1,260 (M5: 6-8,100);
  - gap/depth 0.03-0.71 (M5: 0.02-1.07);
  - Strouhal number 0.0004-0.12. The flow is quasi-steady (below 0.1) everywhere except one extreme corner: highest
    pitch, thickest fold and least flow at once, flagged.
  - So the M5 effects carry over to his size by similarity, without extrapolation.

## 2. Can each rung make his fold properties?

**His properties:**
- his source shape (HIS_BUZZ): pitch 215-390 Hz, H1-H2 13-17 dB, a fall of 11-13 dB/octave, NAQ 0.19-0.21;
- his steadiness (Step 1, steady sounds): jitter 0.2-0.5 % and shimmer 0.2-0.7 dB;
- his purity: HNR 25-34 dB.

Jitter, shimmer and purity are read from the rung's radiated sound with Praat, the way his were.

| Rung | Each property alone | His whole source shape at once | Still a match when nudged 1 % |
|---|---|---|---|
| r1 one mass | all reachable | **yes** (fold 0.72 cm, push 2.3 kPa) | **100 %** |
| r2 two masses | all reachable | **yes** (fold 0.46 cm, 0.31 kPa) | 25 % |
| r3 body-cover | all reachable | yes, but only in an irregular (chaotic) regime | 12 % |
| r4 = r3 + irregularity | all reachable | nearly (closest: H1-H2 11.5, fall 13.1) | 0 % |

- **So no rung is ruled out by his source shape.** A single mass can make it robustly. Two and three masses make it
  only on a knife edge.
- **The free rabbit test** (at rabbit size and the in vivo pushes, 0.72-1.05 kPa) asks for all four rabbit numbers
  at once: pitch 419-728 Hz, flow 33-50 cm³/s, opening 7.6-9.8 % of the fold length (±20 %), and the folds open
  83-100 % of each cycle.
  - **r1-r4 all pass.**
    - Robust for r2 (96 % of nudges) and r4 (92 %); less so for r1 (42 %) and r3 (46 %).
    - The opening sits at the top of the band (11-12 %).
  - **r5 depends on the cover's depth:**
    - With a 0.5 mm cover and the measured stiffness, it rarely vibrates at all at those pushes, and never matches.
    - With a **0.8 mm cover** it passes at the measured stiffness: pitch in the band in 36 of 37 vibrating cases,
      all four together in 3. Chang et al. report a cover of about 1 mm, which agrees.
    - So the full-detail folds pass the rabbit test only with the cover depth the rabbit scans show.

## 3. The "straight up tones" test (the 11-30 failure, named in advance)

**Is the rung's pulse as irregular as his?**

- **r1, r2, r3, and r5 without the jet's turbulence, are deterministic.** In their steady state jitter is under
  0.1 % and shimmer near 0 dB.
  They make the straight tones, at every setting that matches his source shape. **They fail this test.**
- **r4 with a slow tissue wobble alone** (stiffness drifting at 2-40 Hz): its jitter can reach his, but shimmer stays
  at or below 0.03 dB against his 0.2-0.7. **Fails.**
- **r4 with a fast irregularity reaches his values.** Either source works:
  - the jet's turbulent push on the fold surface (about 1 % of the jet's dynamic pressure);
  - a fast wobble in how close the folds are held.

  With one of these: jitter 0.6 %, shimmer 0.2-0.35 dB, HNR 22-23 dB.
- **All of his properties at once** (shape, steadiness, purity): the closest r4 found is near the edges of every band,
  not inside them all.
  - Pitch 373 Hz, NAQ 0.22, HNR 27 dB: in or at the edge.
  - H1-H2 11.5 dB (his 13-17), shimmer 0.13 dB (his 0.2-0.7), jitter 0.6 % (his 0.2-0.5).
  - **Not yet shown possible.** That is an open item, not a failure. The optimizer had a noisy, 28-setting problem
    and 600 tries.
- **What this says about him:** his irregularity is fast (cycle to cycle) and rich in shimmer for its jitter. That is
  what a turbulent push on the folds gives, and what a slow tissue drift cannot give. So the irregularity in his
  folds belongs to the airflow's effects (the jet's turbulence), not to a slow wobble of the tissue.

- **r5 with the same turbulent push** (its strength set to the jet's dynamic pressure):
  - jitter 0.41 %, shimmer 0.31 dB: inside his ranges;
  - purity 23 dB (his 25-34; a slightly weaker push gives about 27);
  - its source shape unchanged. The irregularity rides on top of the vibration without reshaping it.

## 4. The difference from full detail (r5), in his error bars

**The test:**
- Two r5 voices at his pitch (about 300 Hz), from the cover depth that passed the rabbit test, on his tubes.
- Each lumped rung's settings were fitted to reproduce r5's sound: pitch, and every harmonic's level up to 8 kHz,
  weighted by his error bar at that frequency.
- Six starts per rung, taken from the wide search, of 500 tries each.
- Then the fitted rung was run unchanged at 0.7 and 1.4 times the push, beside r5 at the same pushes. A rung that is
  only tuned to one sound, and is not the same mechanism, shows up there.

| Rung | At the push it was fitted to | At pushes it was not fitted to | Harmonics beyond 1 error bar |
|---|---|---|---|
| r1 one mass | 2.0 error bars rms (worst 4.9) | 2.8-42 rms (worst 6-99) | 52-100 % |
| r2 two masses | 2.4 rms (worst 5.2) | 3.2-5.1 rms (worst 8-13); one push gives no voice | 64-96 % |
| r3 body-cover | **1.5 rms** (worst 2.6) | 2.4-4.0 rms (worst 6-12); one push gives no voice | 50-77 % |

**No lumped rung comes within 1 error bar of the full-detail folds, even at the push it was fitted to.** Away from
that push they drift by 2-42 error bars, and some stop vibrating. Pitch is matched to 0.1 %, so the gap is in the
tone.
- So the lumped models do not make the same sound by the same mechanism.
- More fitting could narrow the gap at the fitted push. It cannot remove the drift at the other pushes, and his
  phrase runs over many pushes and pitches.

## What this means: the ledger entry for the folds

**His folds need the top rung: r5.**
- **The folds:** 3D body-and-cover tissue, solved for its own vibration modes.
- **The airflow:** the M5-measured effects (losses, friction, where the jet leaves the wall), strip by strip along the
  fold.
- **The irregularity:** the jet's turbulent push on the fold surface.
- **The cost:**
  - about 1.5 s of computing per second of sound;
  - 30 s to mesh and solve each new fold shape.

  That is affordable for the calculator's full pass (Step 4) and the game. The fast pass needs no folds.

**Why:**
- every lower rung differs from it by 1.5-42 error bars (test 4);
- the deterministic rungs make straight tones (test 3);
- the fold's shape matters (the cover depth decided the rabbit test, 2).

**The fold's shape is one of the unknowns the clip decides.** That is cover depth, medial thickness, the underside's
slope and stiffness, inside the rabbit ranges and with his size free. It is not fixed here.

**Named limits:**
1. r5 is the best stand-in, not true full detail:
   - its tissue is linear (Chang et al. used finite strain, the next rung up, not yet built);
   - its shape is a simple section, not a scan;
   - its air is 1D per strip, with the measured effects (Da Boss's top rung for airflow).
2. A single r5 setting with all seven of his properties at once has not been shown yet. Shape and irregularity were
   each matched, but not by the same setting. That is the game's job (Step 8), not this audit's.
3. Where the turbulent push acts on the fold surface is spread over the jet's region. Its measured distribution was
   not available.
4. A rung earned its place on these tests: his source shape and steadiness (HIS_BUZZ, Step 1) and the rabbit numbers.
   The engine's own glottis models (two-mass, triangular) were not tested here. They are lumped rungs like r2, so the
   same result is expected; Step 5 checks the engine.

**For the squeak:** the straight-tones failure is real and has a named cause. Without fast irregularity every fold
model is a perfectly repeating pulse, at every setting that matches his source shape. The cure the physics points to
is the jet's turbulent push, not a slow wobble. It fits Da Boss's "not an organic being". The stopped model's folds were
an opening played back (r0), so they never felt the air at all. This is a cause by test, not yet heard. It goes to a listening A/B only with sealed predictions.
