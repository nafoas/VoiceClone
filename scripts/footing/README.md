# scripts/footing: the footing ladder and the night of 2026-12-08 (UTC)

All are run from the repo root, in the `.venv`. Outputs go to `out/footing/` (scratch, git-ignored); listening files go to
`reference/archive/` (see its README for each file's pieces, numbers and sealed predictions).

## The ladder (footing1.wav) and diagnostics
- `vtl_human.py`: VocalTractLab's own human synthesizer saying phrase 1 on his timing (at its own pitch and at his),
  plus its tube shapes every 2.5 ms. With `SPEAKER=... TAG=...` it uses another speaker file.
- `render_footing.py`: phrase 1 through his engine (his buzz as airflow, his nose, his head).
  - `SHAPES=bun|vtl`: our mouth, or VocalTractLab's tubes shrunk by `K`.
  - `PHYS=fixN|neutral`: the search's tissue settings, or checkpoint 8's.
  - `NOSE=`: a fitted nose (+ soft palate); `LEAKS=t0:t1:cm2`: an n that doesn't fully seal; `WIDE=`: the bun's
    cross-sections xW.
- `render_folds.py`: the same with pressure-driven folds instead of his buzz.
- `ladder.py` → footing1.wav. `splice.py` → splice1.wav (murmurs swapped between his clip and ours; diagnostic only).
- Measures:
  - `measure.py`: murmur excess, vowel F1-F3;
  - `vowels.py`: his five vowels' F1-F3 + widths, mean error in semitones;
  - `edges.py`: murmur bands re the 1st tone, and the 2-8 kHz jump at each release;
  - `cues.py`: band time courses.

## Capacity tests (BUILD_RULES §0 rule 1)
- `capacity_bun.py [labels]`: the bun anatomy alone (no bends), frequency-domain model, best pose per held sound.
- `capacity_nose.py`: the same with one shared nose free.
- `engine_nose.py`: VTL Prince's mouth held at each nasal, in the real engine.
- `engine_nose2.py`: one nose (profile, length, lining, nostril, recesses) + the soft palate (`ISTH=1`), fitted in
  the engine to his four murmurs.
- `engine_bun.py [labels]`: the bun's poses fitted in the engine (`WIDE=`, `NOSE=`).
- `bun_anat.py`: the bun mouth with every bend removed (the frequency-domain poses).

## VTL Prince (a ladder rung, not his voice unless Da Boss says so)
1. `K=0.6 python scripts/footing/vtl_vowels.py`: VocalTractLab's vowels fitted to his at his size →
   `out/footing/prince_vtl.speaker` (a copy is in `models/candidates/`).
2. `SPEAKER=out/footing/prince_vtl.speaker TAG=_prince python scripts/footing/vtl_human.py`
3. `OUT=_prince3 python scripts/footing/vtl_prince.py`: the tongue tip later and faster, closures on his labels.
4. `TUBES=out/footing/p1_prince3_tubes.npz SHAPES=vtl PHYS=neutral OUT=prince_v3 BUNSIZE=0.8 python scripts/footing/render_footing.py`
5. Nose: `ONLY=2 NEXT=1 ISTH=1 BW=1.5,2,4,2 FROM=models/candidates/night_nose_fit1.json OUTJ=out/footing/nose_fit3_2.json BUNSIZE=0.8 python scripts/footing/engine_nose2.py`
   (the start, `night_nose_fit1.json`, came from a plain `engine_nose2.py` run; the result is in `models/candidates/night_nose_fit3.json`).
6. v4 = step 4 with `NOSE=models/candidates/night_nose_fit3.json OUT=prince_v4`.
7. `morning.py OUT.wav a.npy b.npy ...`: a listening file. `hum_vtl.py OUT.wav`: the held-hum test (Hummy Bnuy H1).

## Night of 12-08/09, later additions
- `tones_ctx.py a.npy ...`: each voiced sound's tones in context vs his targets (as mouth_inverse built them).
- `render_footing.py` options: `VELA="t0:t1:v,..."` (velum held at least v over his time: nasalised vowels),
  `LOSSQ=` (tube losses x, caps x0.5-x2), `FOSSA="cm:cm3"` (piriform fossa in the engine), `SRCNOTCH="Hz:Q:dB,..."`
  (a fixed dip on the voice's path only: open problem 28), `LEAKS="t0:t1:cm2"` (a tip that doesn't quite seal).
- `vtl_r.py`: a VocalTractLab shape fitted to his ɹ (added to the speaker as "r"); `vtl_blend.py`: blend the motor
  parameters toward a shape over a window (VocalTractLab's gesture model ignores unknown shapes).
- `vtl_tip.py`: only the tongue tip makes each n (body and jaw held at the next vowel). A probe; rejected.
- `vtl_prince.py` now takes `GES=` (the input score) and `TC=` down to 0.005 (VocalTractLab's minimum).
- `capacity_vtl_n.py`: can any VocalTractLab shape (inside its ranges, closure kept) make each of his nasals in the
  engine with the night's nose?
- VTL Prince v6 (morning4 piece 3): see reference/archive/README.md "morning4.wav" for the two commands.
- `nose_swap.py`: isolating A/B between two fitted noses (one part of nose B into nose A at a time).
- `capacity_vtl_n.py NOSEJ=...`: the capacity test with another nose; `vtl_tip.py NSEL=0`: tip-only for chosen n's.
- VTL Prince v8 (morning5 piece 3): see reference/archive/README.md "morning5.wav".
- `vtl_velum.py`: hold the velum open until each nasal's release (VocalTractLab's velic timing shut it 20-30 ms early).
- `vtl_prince.py VELEND=`: end the score's velic gestures at given times (VocalTractLab's response to it is uneven;
  `vtl_velum.py` is the reliable way).
- `capacity_vtl_n.py LABS=a,ar,u,i`: the capacity test for his vowels (no closure; velum held as the renders' VELA).
- `capacity_vtl_n.py FIX=TTX,TTY`: hold chosen parameters too; `VOWVEL=u=0.2`: another velum for a vowel; `LABS=r`.
- `vtl_blend.py W=0.5`: part way toward the shape. `hum_vtl.py` takes `TUBES=` and `SRCNOTCH=`.
- `rise.py a.npy ...`: release abruptness at each nasal (1-2 and 2-4 kHz rise from the murmur into the vowel, and the steepest 10-ms rise), his vs ours.
- `humshare.py a.npy ...`: the Hummy Bnuy numbers (ROADMAP H table) per murmur: loudness share under 500 Hz, over 4 kHz, and the loudness centre.
- `vtl_warp.py` (`WARP=` / `KNOTS=`): move a closure or release in time (and make it faster) without changing any
  shape. `vtl_blend.py PARAMS=LD,LP`: blend only some motor parameters (a vowel's lip rounding carried through the
  next consonant). `vtl_velum.py LEAD=0`: the velum fully open by each closure.
- `render_folds.py` takes `TUBES`, `NOSE`, `VELA` (VTL Prince with real folds).

### His voice's cycles (render_his.py / mouth_inverse.py options, night of 2026-12-08)
- `BANK_TRIM_MS=20`: leave out each recovered sound's cycles within 20 ms of either edge (`mouth_inverse.his_cycles_kept`;
  used by the render's bank and by the held fits' voice). `his_voice.py` recovered each sound with one stand-in mouth,
  so those edge cycles carry his mouth moving into or out of a nasal (10-15 dB dark at 1-2 kHz). Unset: all cycles.
- `BANK_LOCK=1`: each instant plays the pool's kept cycle recorded nearest that instant of his clip; in a gap (a nasal,
  a trimmed edge) the time is mirrored into the nearest clean stretch; jumps blend over `XF` cycles. Unset: each pool
  is played as a loop (forward, then back) from wherever it is.
- `BANK_SKIP=ɹ`: leave a recovered sound out by name.
- `BANK_LOG=file.npy` (render_footing.py): save (time, pool pitch, recorded time) for every cycle played.
- `transitions.py`: F1-F3 every 5 ms around each nasal's closure and release, his vs renders (rms per stretch).
- `nas_cma.py`: wide capacity search for a held nasal (LAB=n1/n2/m/n3): CMA-ES over all 17 of VocalTractLab's tract
  parameters inside their ranges (velum held), the closure kept (GAPMAX), cost = tones + bands as capacity_vtl_n.py;
  two seeds; OUTJ writes the best shape for vtl_blend.py (`PJSON=... KEY=n1`). v18's n's come from it.
- `BANK_FORCE="t0:t1:rec"` (render_his.py, with BANK_LOCK): over t0-t1 play the pool stretch recorded nearest clip time
  rec (v18b: `0.48:0.62:0.175`, the m voiced by the "ã"'s cycles); an optional 4th field tau0: t0 plays the cycle
  recorded at tau0 and on (v18e: `0.62:0.73:0.82:0.86`, the "ũ" from the "ee"'s middle); if this pitch's pool has no such stretch, any
  pool's (its cycles stretched to the period).
- `vtl_blend.py` now keeps the input's tubes exactly outside its window (a time-warped input such as v17 has
  interpolated tubes that its motor parameters don't regenerate).


**12-08 (day): faults found in the v18 series, and the checks that catch them**
- `capacity_vtl_n.py` (and so `nas_cma.py`): the closure is found by VocalTractLab's articulator labels (1 tongue,
  3 lower lip), not by section number. Before, a lip closure could slide into sections 24-38 and pass as the tongue
  tip's: every wide-search "last n" was really closed by the lips (an m), and one m was sealed by the tongue behind the
  lips (an n). The other articulator must now stay open (`OPENMIN`, 0.1 cm2).
- `vtl_blend.py KEEPSEAL` (default on): a frame the input has sealed by the tongue stays sealed in the blend (the tip
  pressed to the ridge, TTY raised, while the body moves). Halfway between two sealed shapes need not be sealed:
  v18-v19b's first n leaked twice inside its closure (0.052, 0.147 s), the new last n once (0.788 s): flaps.
- `seal_check.py`: each nasal's closure, frame by frame; reports any reopening between its first seal and its release.
- `stripes.py`: clicks, as 1.5-ms spikes > 10 dB in any of four bands (his clip has two, 12 dB).
- `vel_ease.py VELMOD=t0:t1`: the velum's closing eased on a raised cosine. VocalTractLab's score shut it into the
  "ee" in ~20 ms, two frames before the n's ringing had died: a click (+27 dB at 1.5-3 kHz, 0.823 s, v16-v19a).
- `render_his.py CYCLE_END=1`: the folds finish the cycle they are in when a voiced run ends (the last, partial cycle
  closes on a half-cosine instead of being cut: a click at 6-10 kHz at 1.035 s). Off by default (the baseline's render
  is unchanged).
- `render_footing.py FLOWAC=1` (diagnostic only: the airflow's steady part removed) and `DUMPFLOW=path` (save the
  airflow the engine is fed).
- `engine_nose.py FLOWSEG="dump.npy:t0"` (so every held test, `capacity_vtl_n.py` / `nas_cma.py`): voice the held
  sound with the phrase's own airflow from t0 (a `render_footing.py DUMPFLOW` file) instead of the pool's average
  tones. With `VOWVEL=u=0.2` the held "ũ" then shows the phrase's fault (H2 -1.4 re H1, his -9.3).
