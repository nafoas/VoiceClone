# Step 8b checks: why the first inner search with the real folds failed

Run from the repository root with the venv; each writes its log to `out/onemouth/diagN_*.log` (as launched, one process
per argument). Results are collected in `analysis/onemouth/step8_folds_checks.json` and written up in
`docs/ONE_MOUTH_GAME.md`, section 2.

- `diag1.py truefolds_template|truefolds_trueshape|axes`: the shape search with the true folds; the misfit along
  each fold setting at the true shape (big steps).
- `diag3.py <axis> fixed|refit`: the same in 1 % steps, the shape held or refitted.
- `diag4.py <axis>`: which harmonics (bands) carry the change, and how much the folds' flow moves.
- `diag6.py`: the folds' flow at harmonics 12-30 as the fold size changes (the dip), at 88.2 and 176.4 kHz.
- `diag7.py <axis>`: pulse measures (spectral slope, H1-H2, NAQ) along each fold setting.
- `diag9.py ledger|strips16|grid2x|mesh_h02`: the same folds with finer strips, flow grid, mesh (same settings).
- `diag10.py strips16|grid2x|grid4x|strips32`: can a finer fold model make the ledger model's sound with other
  settings?
- `diag11.py`: does the folds' flow grid settle (16, 32, 64, 128 points)? Cost per run.
