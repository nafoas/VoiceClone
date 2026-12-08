# scripts/review: the measurements behind docs/L_REVIEW.md

Read-only analyses (2026-12-08). They change no model and no rule. Run each from the repo root with the venv active.
The fitting-model scripts (fd_miss, paths, glide, throat, shapes) need `BUNSIZE=0.8`, the size the renders use (the
code's default is 0.75).

| script | review section | what it prints |
|---|---|---|
| `excess.py` | 3, 5 | his n and m levels; every judged piece's excess over his at 0.7-1.7 kHz and 1.4 kHz; F2 after the first n |
| `vowel.py` | 5 | the "a" of "nan" in every judged piece: F1-F3, their widths, hiss |
| `buzz_swap.py` | 4 | renders phrase 1 with his buzz / his buzz smoothed / a Rosenberg pulse (`SRCMODE`, `OUT`); the pools' ripple; the excess |
| `fd_miss.py` | 4 | his n's and m's harmonics vs the frequency-domain fitting model's, for the current mouth and F14 |
| `paths.py` | 4 | where the n's sound leaves (nostrils, lips, walls) and what changes its brightness (nose length, losses, walls, side branch, throat) |
| `glide.py` | 6 | the first n into the "a" in the fitting model: throat, seal, resonances |
| `throat.py` | 6 | the widest throat the articulators can make vs each sound's throat after the fitted bends |
| `shapes.py` | 6 | each sound's pose, area function, and how far the bends move it from its articulatory area |

Examples:

```bash
python scripts/review/excess.py
BUNSIZE=0.8 python scripts/review/paths.py
OUT=out/review SRCMODE=rosen python scripts/review/buzz_swap.py
```
