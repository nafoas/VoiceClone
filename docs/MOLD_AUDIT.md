# The audit before the mold (Da Boss 12-31)

Da Boss: *"the fact that I keep asking you to find ways to speed it up, and you keep finding genuine glaring
inefficiencies that were easy to fix and implement into the plan, makes me wonder if, before the mold plan, you should
just do a full audit of your tools, methods, and the plan, one more time- a comprehensive one, and try to find more
ways to both be faster, and more efficiently use resources"*

**The lesson first.** Every earlier speed-up was reasoned on paper. This audit measured. The measurements show the
plan's budget rested on a guess that was wrong by 4×, and missed one cost entirely.

How it was measured: his ũ (D7's tube for it, the joint fit's anatomy, the smooth wide tube), one processor, nothing
else running. `scripts/onemouth/mold_audit.py`; the numbers and cProfile's breakdowns in
`analysis/onemouth/mold_audit_times.json`.

## The machine

- 4 processors (Xeon 2.3 GHz, with AVX-512 vector units), 16 GB of memory, no graphics card.
- PyTorch 2.15 and numba are already installed; `sbi` is not (a small install). ffmpeg 6.1 for the codec.
- The container restarts when the session goes idle, which kills detached runs.

## Where the time goes (measured)

| Piece | Time | Where it goes |
|---|---|---|
| **The full engine's whole path for one moving sound** (the ũ, 0.22 s of sound), as the rung checks and A ran it | **152 s** | below |
| ... each frame settled on his pitch (the "survivor") | 61 s | the tube's echoes for 7 frame shapes 42 s; the folds 14 s (23 runs) |
| ... the moving render | 83 s | the echoes at 9 key shapes 53 s; **the radiated sound 26.5 s**; the folds' run itself **3.7 s** |
| ... Step 1's reading of it | 8 s | |
| The tube's echoes, one shape | 5.6 s (88.2 kHz), 5.2 s (176.4 kHz) | 5,600 frequencies; ~60 % in about a million 12 × 12 solves |
| The tube's exact answer at his 15 harmonics / on 2,400 frequencies | 0.04 s / 2.0 s | the same solves |
| The folds: 0.2 s warm / 0.8 s cold, at 88.2 kHz | 0.28 s / 1.15 s | |
| The folds: 0.2 s at 176.4 kHz | 0.71 s | |
| One frame with pitch chasing (5 runs) | 3.0 s | |
| Step 1's reading of a 2 s sound | 21.5 s | 95 % in a Nelder-Mead per frame around a least-squares solve (16,000 solves) |
| The codec (AAC) round trip | 0.25 s | mostly starting ffmpeg twice |

**So 80 % of the full engine's time is the tube's frequency solve, done three times over, and the slow physics
(the folds) is 2 %.**

## Findings

| | Finding (measured) | The fix | Same answers? | Saving |
|---|---|---|---|---|
| 1 | **The plan's budget was 4× too low** for the full box: it assumed 30-45 s a sound; the whole path measures 152 s | the budget redone from measurements (below) | | |
| 2 | **The tube is solved again for the radiated sound** (3,000 frequencies, 2.9 s per key shape), after the echoes' solve already had it (5,600 frequencies) and threw it away | the radiated sound from the echoes' own solve | the same tube on a finer grid: within the old interpolation's error, and more accurate | 26.5 s a sound |
| 3 | **The mold needs no survivor.** Settling each frame on his pitch was the old game's way of judging | each sound rendered once, with a short lead-in to settle | nothing in the mold uses the survivor | 61 s a sound |
| 4 | **Step 1's reader would cost 8-21 s per training sound,** more than the physics. The plan's "head start" (#12) would have put it in the loop | the gel's own input is FFT-based (milliseconds), applied in exactly the same way to his clip and every box sound; Step 1's reader only for the final checks | the gel only needs one reader used the same way everywhere | 8-21 s a sound |
| 5 | **The codec costs 0.25 s a sound,** nearly all of it starting ffmpeg | many sounds per ffmpeg call, each separated by silence | to check: a batched sound against its own call, within the codec's own spread | ~20× |
| 6 | **The echoes' grid is built for 186 ms of ringing; the longest echo (the windpipe's) rings 39 ms** | half the grid: 2× faster | **not lossless:** the folds' harmonics move ≤ 0.10 dB (rms 0.04) against his bars of ~2.9 dB here (a quarter grid: ≤ 0.17 dB) | 2×, as a coarse level's setting only |
| 7 | **The small solves are near the hardware's limit**: PyTorch's are 1.2-2× faster | PyTorch's solver where it helps | same to 3 × 10⁻¹³ | 1.4× on the tube |
| 8 | **A separate fast box is not needed.** With 2-5 fixed, the real box at coarse settings (half step rate, half grid, fewer key shapes) costs ~4 s a sound | level 2 is the real box, coarsened; its error is measured like any level's | every level is his own physics | one simulator to build and check instead of two; drops the plan's #10 and #15 |
| 9 | **The skeleton level on still sounds** (one frame each) | the skeleton at one frame | | 0.04 s a mouth |
| 10 | **Training 15 gels a round would cost ~15 h a round** (about 1 h each), on the same processors as the box | one gel for every stretch per round, sharing its reading of sounds | | ~10× on training |
| 11 | **The plan's #13 (overlap the stages) saves little here:** training and box sounds compete for the same 4 processors | dropped, except for the pool's idle tail | | (a correction) |
| 12 | **One anatomy, many sounds: a gel that estimates mouths directly does not combine across sounds cleanly** | the anatomy from all stretches together (each training example is one anatomy making all its stretches, its shared parts built once), then each sound's own numbers given the anatomy. Settled in the pilot | (a method finding) | |
| 13 | **Each processor should keep one anatomy's tubes** | group the work by anatomy, so each worker's caches hit | identical | the plan's #18, made real |
| 14 | **The breath noise's path through the tube is another full solve per key shape** (as the radiated sound was) | share it with the echoes' solve, or count it (~2 s per key shape) | identical if shared | up to ~2 s a sound |
| 15 | **A warm start is 4× faster than one from rest** (0.28 s against 1.15 s), but the folds can vibrate in more than one way (D7's path dependence) | the lead-in starts from rest, unless the pilot shows warm and cold land in the same vibration | from rest is how he starts | 4× on the lead-in, if the pilot allows |
| 16 | **Memory:** 2.3 GB peak per worker (the wide tube) | 4 workers fit in 16 GB | | |
| 17 | **Disk:** 100,000 sounds kept as sound would be ~10 GB | keep the gel's inputs (~30 KB a sound), not the sounds | | |
| 18 | **Restarts:** a restart loses a detached run | every batch saved as it finishes; the driver skips what is done | identical | no lost work |

**The costs above are measured; the fixes are not built yet.** Each fix's "same answers" is checked when it is
built, before anything uses it.

## The budget, from measurements

| Level | A sound costs | How many | Machine time (4 processors) |
|---|---|---|---|
| 0, screening | 0.04-4 s | ~25,000 skeleton + ~3,500 coarse | ~1-2 h |
| 1, the skeleton (still) | 0.04 s | 15 stretches × 20,000 | ~1 h |
| 2, the real box coarsened | ~4 s | 15 × ~3,000 | ~12 h |
| 3, the real box | ~12 s | 15 × 2-3 rounds × ~200 | ~5-8 h |
| Training (one gel a round) | | ~5-8 rounds | ~5-8 h |
| The proof on fakes | | mostly free; a few full fakes | ~2 h |

**All told about 1-1.5 days of machine time**, measured rather than guessed. That is a little more than my last
estimate (half a day to a day), because that estimate was built on the wrong per-sound cost. **The pilot on the ũ
alone is about 2-4 hours.**

A full-box sound goes from 152 s to ~12 s (13×): no survivor (−61), the radiated sound reused (−26.5), the tube's
echoes shared over ~10 settings and solved 1.4× faster, the reader out of the loop (−8), the codec batched.

## What is left, honestly

- At the real box's ~12 s, the folds' run (3.7 s), the lead-in (~3 s at 176.4 kHz) and the tube (~5 s, shared) are
  about even. Nothing big is left without losing detail.
- Reusing one tube for ~10 settings costs some variety of shapes in the training. The pilot sets the best ratio.
- Not measured yet: how much of a tube's solve is the nose (the part one anatomy shares). The pilot measures it.
