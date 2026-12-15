# Roadmap: Prince's voice, from here (re-ordered 2026-12-02)

The single ordered plan. **What counts now is "THE METHOD NOW" (12-15 evening) below, then "THE PLAN NOW"**; everything after them is the
record of how we got here (kept, not deleted). Work top to bottom; do not skip ahead. Each step ends with its
**done when** check and, where marked 🎧, a listening file for Da Boss before the next step starts.
Verdicts and findings so far: `docs/VERDICTS_2026-11-24_to_12-02.md`. Baseline: `models/baseline_2026-12-02`
(checkpoint 8 kept in storage: `models/perc_state.json`).
**The ground rules (section 0 under History) apply to every step, always** (rule zero; his ear is the judge; no
post-processing or per-utterance fitting; one bun; fix causes; log, archive, commit, report honestly).

---

## THE METHOD NOW (Da Boss, 2026-12-15 evening): find the one mouth that said it
**Why.** After the squeak (reference/archive/README.md: squeak_ab.wav), Da Boss stopped the evolution:
- *"We are just going in circles and have been since november ... We have bobbed around in a 'not quite him, sounds
  squeaky and tonal' area for a month."*
- *"I feel like we may be doing this backwards ... Instead of reconstructing the mouth from the clip, we reconstruct
  the clip from the mouth ... we objectively figure out a method to figure out the exact mouth that could have
  produced it. We study every piece of the spectrogram, every band, every warm hummy bnuy sound, everything he said
  and how he said it, in the finest grain, most objective way possible ... narrow down the number of possible mouths
  that could have said the clip, down to one ... There is a specific mouth that produced those sounds, only one
  configuration could have done it. It exists somewhere, and it can be found. But we need to figure out a starting
  point and a way to objectively and scientifically narrow it down."*
- *"His mouth is only a certain way, though, and we need to figure out an objective and scientific way to narrow it
  down to one."*

**What was wrong before** (my reading, 12-15):
- **Guess-and-check.** A mouth whose size and shape were fixed in advance was rendered through the slow full
  engine and scored on broad averages.
  - Every flaw in the engine or the score was baked in, and nothing said why a mouth was wrong.
  - The search exploited what the scores missed: the recogniser's hard D (12-14), the blur that left the squeak
    (12-15).
- **Circular source.** His buzz was recovered by dividing an *assumed* mouth out of the clip, then sent through a
  different mouth.
- **The foundation was never shown to sound organic.** The first engine check was "dial-up"; every version since
  (anatomy, branches, three source versions) has the squeak.
- **The first inversion (11-19, docs/INVERSION_FINDINGS.md) was not this.**
  - It read shapes with tools that ignore the walls' losses and the nose (Wakita's lossless tube, SPARC's human
    readings).
  - It never tested whether its answers were the only ones.
  - A fit was then allowed to override what it read.

**The principle: one mouth, proven, like a GPS fix.** No single satellite says where you are; enough of them, each
measuring something different, give exactly one position with a stated accuracy. Here each of his sounds is a
satellite: each one measures different parts of his mouth. That the clip fixes his mouth to one is *calculated*
before anything is fitted, not hoped for afterwards. The one honest limit:
- the clip pins down everything that changes the sound;
- what makes no difference to the sound, it cannot pin down. For example, below a few kHz a round and an oval
  cross-section of equal area sound the same.

Such things are listed as such. They do not affect his voice. For seeing him (Step 10), his 3D model decides them.

**The unknowns:**
- **His anatomy, shared by every sound:**
  - lengths: larynx and neck, throat, mouth, lips;
  - the walls' softness;
  - the nose's length, volume and nostrils;
  - the side spaces: sinus, cheeks, the cavity above his folds.
- **For each sound:**
  - the width at every point along the tube (its shape);
  - how far the soft palate is open;
  - where and how tightly the tube is closed;
  - his folds' pulse.
- **Between sounds:** when and how fast each movement happens.

**What measures what** (the survey plan; step 0 completes and checks it):

| Unknown | Measured by | In which sounds |
|---|---|---|
| The whole tube's length | the spacing of all its resonances (F1..F5 and up) | his vowels: ã ɐ˞ ũ iː, and "peet teet tee"'s ee |
| How the width changes along the tube | the full set of resonance pitches (they depend on the widths' ratios only) | every oral sound |
| The actual widths (absolute size) | how sharp each resonance is: narrow tubes lose more to their walls; the lips' radiation | every voiced sound |
| His mouth cavity behind a closure | the "hole" (anti-resonance) the closed mouth cuts into the nasal sound | m: closed at the lips; n: closed at the ridge |
| The lips-to-ridge distance | the difference between the m's and the n's holes | m vs n |
| His throat plus larynx | the whole length minus the mouth cavity | vowels and nasals together |
| The space in front of a constriction | the pitch the noise rings at | ɕ, the p and t bursts |
| His nose: length, volume, nostrils | the nasal resonances and holes | n, m, and the nasal vowels ã, ũ |
| How far the soft palate is open | the strength of the nasal holes and extra resonances | ã, ũ, and every join into and out of a nasal |
| The side spaces | the extra resonance-and-hole pairs they add (e.g. 11-19's close pairs, 1930/2270 Hz in ã and 3070/3550 Hz in ee) | wherever they appear |
| The walls' softness | the first resonance's sharpness; the hum through a closed mouth | every voiced sound; the closures |
| His folds' pulse | the harmonics' strengths, estimated together with the tube, never through an assumed mouth | every voiced sound |
| Movement timing | how the resonances travel through each join | every join |

**Steps** (each ends with its done-when check; nothing is fitted until step 1 is done):
0. **The survey plan** (`docs/ONE_MOUTH.md`). Every unknown, the feature or features of the clip that measure it,
   and the precision expected. Also whatever the clip cannot measure, and why.
1. **Prove it fixes one mouth** (identifiability).
   - The tube math: exact chain-matrix acoustics with the walls' losses, the nose and the side spaces (`capacity.py`'s
     core, extended to sharpness and holes). It is first checked against the engine on the same shapes, so that the
     physics we read with is the physics we render with.
   - With it, compute how much every measurement moves when each unknown moves, at many plausible mouths. From that
     and the clip's measurement noise (step 2), calculate which unknowns the measurements fix, and how precisely.
   - Where one is left loose, the calculation names it. Find another feature or sound that measures it, and repeat.
   - **Done when:** a table, unknown by unknown, of its value's precision (±). Every loose unknown is either
     pinned or proven to make no difference to the sound.
2. **Measure the clip**, all of it ("Nannarmunis ... peet teet tee"), at the finest grain the recording allows.
   - Every 5 ms: every resonance with its sharpness, every hole, his pitch and pulse.
   - Each with error bars from repeated estimates and from more than one method.
   - His pitch (214-390 Hz) spaces his harmonics widely, which hides the resonances between them; the methods must
     read across several cycles and say how sure they are.
   - What the recording cannot give is marked: the room, the microphone and the background noise (Da Boss 12-15:
     measured and taken out of the comparison's numbers only, never out of the clip), and above ~5 kHz.
3. **Solve for the one mouth.** One anatomy shared by all his sounds, each sound's shape and his folds' pulse,
   consistent with every measurement at once, with error bars.
   - No scoring search over broad averages.
   - The answer is the one step 1 proved the clip fixes. Nothing fitted afterwards may override it.
4. **Render it and listen** (🎧, sealed predictions first).
   - The mouth is proven from the clip. If it still squeaks in the engine, the fault is in the engine or in how his
     voice enters it, not in the mouth.
   - That is the clean test of the foundation that was never made.
5. **Then** his way of talking (Step 7), new things (Step 8) and seeing him say it (Step 10), all from that one
   mouth.

**Unchanged:**
- no post-processing; one anatomy, many movements;
- the gold rebuild is the judge, never the answer (CLAUDE.md);
- sealed predictions before any listening file;
- his ear is final.

**Open, Da Boss's call (RULE ZERO; asked 12-15):** what if the measurements say the mouth that made the clip is
bigger than a rabbit's? The evidence so far disagrees:
- his pitch is below what rabbit folds do (HIS_BUZZ §3);
- the 12-15 capacity test says today's 9.7 cm tube cannot reach his "oo" or "ee";
- the 11-19 reading said ~9 cm can account for him once side spaces are counted.

Until he answers, his size is measured and reported, never adopted.

**Stopped (12-15 15:42):** the evolution (generation 1112, 2.428) and the Branched Bnuy (branch 3). Both are saved
and resumable (models/evolve/), and the hourly keep-alive is disabled. The sections below are the record.

## THE METHOD BEFORE (Da Boss, 2026-12-15; stopped 12-15 15:42): his clip in every regard, 1:1
After evolve1_stage1_g268.wav (a hard D: the recogniser had been trusted as the target), Da Boss: *"it aims for the
clip in every regard. Not just some of them, all of them. I want you to figure out if there is any way to extract his
little Bnuy identity from the clip. The way the little guy physically says the words ... scrap this, and attempt the
algorithm again, except it is explicitly trying to make him sound like him and the way he says things in as many ways
as possible. The goal is an identical 1:1 correspondence in every single major objectively verifiable aspect - the
spectrogram, the bands, everything. We either get there, or we eventually hit a wall, and we figure out how we can get
further."*
- **The judge is his clip** (`scripts/evolve/identity.py`). Eight families, each measured the same way on his clip and
  on ours, with a tolerance for "the same":
  - the spectrogram;
  - octave bands per sound;
  - loudness every 10 ms;
  - his hum (harmonics H2-H8 re H1);
  - his purity (harmonic vs noise in 4 bands);
  - his mouth (F1-F3 at the start, middle and end of each vowel);
  - his joins (how fast the sound changes);
  - his s.

  No listener-models in the score. Checked first: his clip scores 0, 1 % nudges move the total by 0.08, and the hard
  D is caught.
- **The way he says it** (`scripts/evolve/evolve2.py`): each sound has a start shape and an end shape and glides
  between them, plus the movements between sounds (318 numbers). Fresh from the textbook gestures.
- **"Done":** every family within its tolerance and Da Boss hearing him.
- **"A wall":** stalled after two restarts. Then we report which families won't come in, and why.
- **Da Boss (12-15):** *"No post processing. We are creating a mouth that sounds like he does, not an input/output
  machine."*
- **The room, the mic, the noise** (Da Boss 12-15, later, "only once we get there"): measure the room's echo, the
  microphone and the background noise in his clip, and take them out of the comparison's numbers so they don't count
  against him. *"Don't change the actual clip itself or remove it from the clip."*
- **At a wall, check his expressiveness first** (Da Boss 12-15: *"are we sure that each sound only getting two shapes
  is a fine enough grain? If we hit a wall ... maybe we should see if we aren't letting him be as expressive as he
  should be"*):
  - Where does the leftover difference sit inside each sound? If it is in the middle of his longer sounds (ã 145 ms,
    first n 105 ms, iː 200 ms), a curve that a straight start-to-end glide can't follow, give that sound more shapes.
  - Are the movements between sounds too plain? They have one speed and a symmetric ease in and out. His may lead,
    lag or overshoot.
  - Does his voice (scrunch, fold tension, push) change faster inside a sound than two shapes allow?
  - Each as an A/B: more freedom for one sound or one join only, and see whether that part comes in.

## THE BRANCHED BNUY (Da Boss, 2026-12-15; stopped 12-15 15:42): anatomy branches beside the main mouth
Da Boss (after pausing evolution 2 at generation 284, its mouth family stuck near 7): *"if progress temporarily slows,
the algorithm automatically diagnoses what is wrong, if there are any continually repeating areas that are too far off
or not improving (as with what is happening here), and then attempts to "Branch" off. It isn't the main mouth (yet) and
the main mouth is still going, it's just that this Branched Bnuy attempts to see if an anatomical change in a certain
direction could help him achieve this, with no rules as to how far the anatomy can be changed. The only rule is the one
I previously wrote, that an improvement somewhere can't be at the expense of everything else, and, of course, that he
stays small (within reason, don't forcibly block out changes just to keep him small, just keep his smallness in mind.
Try to harmonize the change with the smallness)."*
- **His anatomy as knobs** (`scripts/evolve/anatomy.py`): 16 of them. With every knob at 0 the mouth is exactly
  today's (checked: the same samples). No knob has a limit of its own.
  - lengths: his neck (how low the larynx sits), throat, mouth, lips;
  - widths: throat, the back of the mouth, the front;
  - shape: the palate's arch, the tongue's hump (height and breadth);
  - his larynx: a vestibule above the folds, the laryngeal cavity;
  - his cheek space, his nose's length and volume, his tissue's thickness.
- **The driver** (`scripts/evolve/branch.py`), beside the main run (each on 2 of the 4 cores):
  1. *Watch:* the main run has slowed when its best improved by less than 1 % in 50 generations.
  2. *Diagnose:* a family is flagged when it is "too far off or not improving" (his words): more than twice his
     tolerance, or less than 3 % better than 100 generations ago while not yet his. The furthest-off stuck family is the aim, with its details written down (which vowel's which
     resonance, which sound's which band).
  3. *Direction:* for the mouth family, his **capacity** (`scripts/evolve/capacity.py`). For an anatomy, each
     vowel point's shape is re-fitted to his F1-F3 using the tube's own resonances; what is left is what that
     anatomy cannot do. Every knob is tried at -2, -1, +1, +2 steps, then the helpful ones (up to 6) are searched
     together, with his smallness. The anatomy found is the branch's direction.
     - Why not the first scan (12-15 01:48)? It moved one knob with his way of saying it held fixed. Nearly every
       change made the mouth family worse both ways, because his movements fit today's anatomy, so it measured
       that fit, not what a changed mouth could do. It is kept only for other families.
  4. *Branch:* its own search over those knobs (unbounded) and how he says it (all 318 numbers, from the main's
     best). The aim counts twice. Three stretches:
     - **re-learn:** he re-learns to say it in the changed mouth;
     - **refine:** finer steps;
     - **close:** aimed at the every-way test (step 6). The score is the plain total, plus every gap where the branch
       is behind the main mouth as it is when the stretch starts: families above his tolerance, and sounds more than
       3 dB from his. It aims 0.02 inside those numbers.

       Added 12-15 because branch 1 was far ahead in total (3.036 vs 3.168) but 0.04-0.16 dB behind in bands, hum and
       purity. Its own score, which counts the vowels twice, did not push on them.
     - **Learning from the main mouth** (Da Boss 12-15: *"allows the branch to learn from the main mouth if the main
       mouth does something better, but don't make it a rigid target. Just allow it to see what the main mouth does.
       Don't enforce it though"*). Each generation, 2 borrowed tries are rendered in the branch's own mouth beside its
       population. Each is the branch's best with one thing taken from the main mouth's best, where the main does
       better:
       - a sound's whole way of being said;
       - a sound's voice;
       - the voice everywhere;
       - the timing of the joins;
       - its whole way of saying it.

       A borrowed try is taken only if it beats the branch's best; the log says what was learned. They are not given
       to the search's own update, which would either shrink them away or be thrown off by them.
     - **His rule is recorded, not enforced** (Da Boss 12-15: *"let it do whatever. Write down specifically what
       rules it broke, but let it do whatever. Then we examine post hoc and see if the rules need to be changed"*).
       The rule is "an improvement somewhere can't be at the expense of everything else": no other family, and no
       sound, may lose more than half of what the aim gains.
     - **Each generation's log records:**
       - which families and sounds the best broke it with, and by how much;
       - how many of the tries broke it with each.
     - **History:** branch 1 first enforced the rule on every try and could not move. v2 enforced it only in a second
       stretch. Now it is never enforced.
     - **His smallness:** his outer sizes are measured (head length and width, how low the larynx sits in his neck,
       nose, cheeks). Growth costs a little: 0.05 per doubling, a tie-breaker, never a wall. It counts in the
       direction search and in both stretches.
  5. *Judge:* a branch succeeds if, when it stalls, it beats the main's best, no family and no sound ends worse than
     where it started, and the aim is better. **A success does not become the main mouth.** It is saved with a
     listening file (his clip, the main mouth, the branch) and an anatomy ledger in cm. Da Boss's ear and OK decide
     (BUILD_RULES §5). Then the next direction (up to 3 per aim), or the next stuck family.
  6. *Adopt* (Da Boss 12-15: *"If the branch itself is better in every way, then apply the change. You can still send
     it if you want, but this should ideally be an autonomous process so I don't need to be here for hours"*):
     - **The test:** the branch is compared with the main mouth as it is now. Its total must be better, and no family
       and no sound may be worse. A family within his tolerance, or a sound within 3 dB of his, counts as matching him
       either way (identity.py's "the same").
     - **If it passes, it becomes the main mouth on its own:**
       - the main run is stopped and its state archived (`out/evolve/<MAIN>_es_before_<branch>.pkl`);
       - the anatomy is written to `models/evolve/phrase1id_anatomy.json`, with its history;
       - the main run restarts from the branch's best in the new anatomy;
       - later branches build on it.
     - **His smallness** is always measured against him as he was built.
     - **Every branch still gets** its listening file and ledger, and adopted ones are sent to him.
- **Unattended:** `scripts/evolve/supervise.sh` restarts the branch driver, or the main run, if either dies; each
  resumes from its saved state. A main run that ended on its own (a wall) is left for the branches.
- **Later, if branches are not enough: reverse-engineer his anatomy from the clip** (Da Boss 12-15: *"devise a
  process which is able to directly reverse engineer the clip into anatomy ... figure out what exact anatomical
  tweaks produce what sounds, down to the finest grain possible, and then directly reverse engineer and work out
  exactly what anatomy he would need to produce the sound ... Let's not do that now, and see if this works, first,
  but this may be what is eventually needed"*). Not started; noted for when it is needed.
  - **The idea in our terms:**
    1. Map, finely, what each part of his anatomy does to each measurable part of his sound (a sensitivity map
       over every knob, at many shapes).
    2. Invert the map, using his clip's measurements, to the anatomy (and shapes) that would produce them.
  - **`capacity.py` is a small first piece of this.** It already inverts his vowels' resonances into mouth shapes,
    for a given anatomy.
  - **The catch to plan for:** an inversion from sound to anatomy is not unique (different tubes can share
    resonances). His smallness, a rabbit's anatomy and his other measurements have to choose among the answers,
    and each answer is still checked by rendering and by his ear.
- **His capacity in today's anatomy** (re-fitted shapes, 360 tries per point): 3.14 (mouth-family units). His
  vowels' middle ground is reachable. The two ends of his vowel space are not:
  - the ũ's F2 stays 27-60 % too high (his 1.0-1.5 kHz);
  - the iː's F2 stays 18-27 % too low (his 3.1-3.35 kHz).

  His F2 spans more than this tube can make. A lower larynx (neck x1.56) brings the capacity to 2.80, helping the ũ
  but hurting the iː.
- **First diagnosis (generation 297):** stuck are mouth 6.76, loudness 4.19, hum 3.56, spectrogram 2.88, purity 2.58.
  The aim is the mouth:
  - F3 is 21-69 % too high in ã, ɐ˞, ɹ and ũ;
  - F2 is 15-65 % too high in most of them;
  - the iː's F2 is 42-51 % too low (ours ~2.0 kHz, his ~3.3).

## THE METHOD BEFORE (Da Boss, 2026-12-14; revised 12-15): evolve how he says it, with his clip as the goal
After hummy1_phrase.wav ("What exactly am I listening to? It doesn't sound right at all."), Da Boss:
*"How about you abandon the previous month's stuff entirely. This is a new mouth where he says things a different way.
My idea? Go back to the algorithm concept. Make an algorithm that iterates him saying these vowels and consonants,
with the clip as the goal, and iterate it many many times until it reaches a point where it sounds the best,
generation at a time."*
- **The mouth:** his rebuilt bun mouth as it stands (12-09 to 12-13: his full rabbit nose with the scrunch, the
  sinuses, the bun seals, his buzz through his folds). Its anatomy is held as built.
- **How he says things starts over.** Every sound begins from a plain textbook gesture. Last month's fitted
  positions, held-sound scores and protected-search rules are not used.
- **The algorithm** (`scripts/evolve/evolve1.py`): an evolution strategy (CMA-ES), generation by generation. Each
  generation renders a population of variations of the whole phrase and judges each against his clip; the best move
  the next generation. When it stalls it restarts from the best with a bigger population, twice, then stops.
- **What evolves,** for every sound of the phrase:
  - all 11 mouth controls;
  - his nostril scrunch;
  - how hard his folds vibrate, how far apart they are held, how softly they close;
  - when each movement between sounds happens and how long it takes.
- **The goal:** his clip, judged by the overnight listener-models (`scripts/evolve/ear.py`: what a phoneme recogniser
  hears in each sound, speaker likeness, apparent age, loudness every 10 ms, warmth, timbre to 12.8 kHz, the
  spectrogram, naturalness).
- **Kept from the ground rules:** he is small; nothing is done to the sound after his mouth and head; his ear is the
  judge, and the numbers only guide the search. Listening files come at checkpoints.
- **Stages:** phrase 1 "Nannarmunis" with its s first, then phrase 2 "pititi".

## THE METHOD BEFORE (Da Boss, 2026-12-09; superseded 12-14): take VocalTractLab's mouth fully apart, then give the bun all it needs
Proposed by Da Boss; written here as he gave it (NIGHT_LOG 12-09 19:25, 19:26). Step 1 done 12-09
(`docs/VTL_DECONSTRUCTED.md`); step 2 first pass done 12-09 (`docs/BUN_EQUIVALENTS.md`: every part has a bun
equivalent; what is missing is in his model, not his biology; one decision for Da Boss: his folds).
12-10: his buzz analysed (`docs/HIS_BUZZ.md`: what is his, what the recovery added, and C1 "his buzz opening
his folds" built and tested as a mechanism). Da Boss 12-10: "Yes, all that sounds good": his voice source for
step 3 is his buzz opening his folds; its first A/B comes through his own rebuilt mouth. Step 3 started 12-10.
The target is unchanged: Hummy Bnuy, his N and M heard as N and M. "No more L."
Da Boss: *"we take the VTL mouth, in its' entirety, then we entirely deconstruct it. Like, I am talking to an
unreasonable degree. We figure out each individual part, each surface, each cavity, each texture, every single aspect
of it ... assume nothing, just fully break it down, even look into how the air moves, how the buzz works, etc. Then,
we write a full systematic breakdown of how that VTL mouth works ... and then we bring back the Bun Mouth, and ... make
sure he has all the necessary biology to actually be able to do the exact same things as the VTL mouth, except
crucially he is Bun ... we find the rabbit equivalents of all of those same things, and we reconstruct the Bun mouth
to be able to make actual N and M sounds ... structure must not compromise function. If we must make changes to Bun
Biology to make him be able to make N and M sounds, we do it- but it always is from the starting point of a Bun, so
it is a Bnuy still making it, just a Bnuy whose mouth happens to have X characteristic. Not a human doing an
impression. Then, we also figure out an objective, systematic way to directly translate VTL movements to Bun Mouth
Movements ... key each piece as being the same, so that whatever the VTL mouth does, he can make that sound in the
same way with the same physics, except it is a Bun mouth."*
1. **Deconstruct VocalTractLab completely** (its source is in `engine/VocalTractLabBackend`; read it, assume
   nothing, and test each part by switching it off): every surface, cavity, wall texture, the 3D-to-tube step, the
   airflow, the noise, the voice (folds). Each part: what it is, what it does to the sound, what it does for N and M.
   Deliverable: `docs/VTL_DECONSTRUCTED.md`.
2. **The rabbit equivalent of every part** (rabbit anatomy literature): has it as is / has it at another size or
   shape / lacks the function (then the smallest change from a bun, with its why, in the ledger).
3. **Rebuild the bun mouth** with every part N and M need; capacity tests (held n, m) before any fitting.
   *First pass 12-10 (`docs/BUN_REBUILD.md`):* seals, tongue sides, the rabbit nose with its duct, his buzz through
   his folds. His m and second n within reach; his last n with a slightly softer fold closing (his call); his first
   n's 1-2 kHz dip not yet: it is in the shape of his head, and no known part makes it. Waiting on Da Boss: the
   voice question and which new part to build (two nasal passages, the olfactory dead-end, nostril data).
   *Da Boss 12-10 14:07: "Yes to both- and I want the nose to incorporate all of that."* His folds close ~1 ms more
   softly in his last n and m; his nose gets the duct, left and right passages (unequal), unequal side recesses, the
   olfactory dead-end and nostrils from rabbit data.
   *Done 12-10 14:50 (`docs/BUN_REBUILD.md` §10):* his full nose is built (engine: a second passage). The joint
   held test with the softer m and last n gives:
   - m 2.9 dB, the closest yet;
   - second n 7.3 dB;
   - last n 8.0 dB;
   - first n 11.4 dB, still 19-21 dB too bright at 1-2 kHz.
   The first n's best pose asks for less nose; with §9 its valley points at his mouth's shape, which goes into
   step 4.
   *12-12 (Da Boss: "make everything go down ... fix his N's without compromising his M"; §11):* the 12-02 rules
   on his full nose. Every murmur went down (total 37.51 → 35.08 dB; m 3.65 → 3.49). It was almost all the
   passages 15 % narrower, the edge of ±15 %; going further is Da Boss's call.
   *12-13 (Da Boss: "instead of making his nose smaller, he can just scrunch his nose ... a full sinus rework"; §12):*
   his nose back to the data's size, each n's own scrunch (rest to nearly shut), the maxillary sinus as the
   rabbit's two chambers. Strict protected search: 33.61 → 31.91 dB (first n 11.80, second n 8.65, m 3.55, last n
   7.91). The scrunch does it (6.7 dB); the first n's 1-2 kHz excess is down to +11 dB. Next: a per-frame scrunch in
   the engine so it can be heard in the phrase.
4. **The translation key: the same flexibility, not post-processing.** Da Boss (12-09): *"I am not advocating for
   Post Processing, such that you just make his mouth move to the VTL mouth after the fact, I am just saying that he
   has the exact same flexibility as the VTL mouth, and can make N and M sounds just as easily."* So the key is a
   capability check: every VTL control that matters has a bun part with the same job and the same freedom (which
   surface seals where, what opens, how far, how fast), and a test that his mouth reaches every seal and opening VTL
   can, as easily. His movements are always his own; nothing is copied from VTL onto him after the fact.
Rule 0 still judges every step: a bun whose mouth happens to have X, never a human doing an impression.

## THE METHOD BEFORE (2026-12-08, after docs/L_REVIEW.md; superseded 12-09)
The target is unchanged: Hummy Bnuy, his N and M heard as N and M. The method changes, under the stagnation rules
(BUILD_RULES §0) and docs/OPEN_PROBLEMS.md:
1. A ladder from something that works (footing1.wav: VocalTractLab's own human synthesizer → his pitch → shrunk into
   his engine → our mouth). His ear finds the rung where the N breaks.
2. Capacity tests (held n, m, "a") for each candidate structure, before any fitting.
3. Rebuild from the rung that works, inside his anatomy, one change per rung, each heard.
Overnight work 12-08 (UTC): docs/NIGHT_LOG.md (its "Morning report" first). Best candidate by the numbers: VTL Prince
v19e (reference/archive/day1.wav; mean tone error 4.6 dB, current mouth 7.7; v18e's faults removed, NIGHT_LOG 19:25).
**Heard (12-09): a tradeoff.** Says *what* he said better, sounds less like *how*: "a human doing an impression".
That breaks BUILD_RULES §2 rule 0 (he IS small, a real little creature): VTL Prince is a teacher (what a mouth must
do for his N), not his voice. Nothing adopted.
**Pinned for later (Da Boss, 12-09):** the two filters in every VTL Prince render are to be made more natural:
the airflow dips standing in for the piriform fossae (OPEN_PROBLEMS #40) and the head filter applied after the
engine (#41).

## THE PLAN NOW (Da Boss, 2026-12-02)

### PRINCE'S PRIORITY #1: HUMMY BNUY (blocking: nothing else moves on until he hums)
Da Boss: *"he still can't hum. You need vibration to make an "m" or "n" sound, and clearly he just can't do that
yet, since it never sounds like an M or an N, always an L. Maybe a closemouthed, muffled L, but still just an L
... Even in these latest few, with the vibrations added, it hasn't really amounted to a hum, at least to my ear-
it just sounds a bit more turbulent, maybe, but that isn't a hum. We can't and won't move on until he is able to
hum."* Every fix comes from his mouth: no post-processing, no fitting after the fact.

**What a hum is (what has to be true in his mouth).** His voice keeps vibrating with his mouth closed; the
sound leaves through his nose (one strong, low "nasal murmur": the long nose with its lined scrolls swallows the
highs) and through his vibrating tissue (lips, cheeks, throat: heavy, soft tissue passes only the low part);
the closed mouth behind the closure takes out a band (where depends on where it is closed: that is what tells
"m" from "n"); and enough air escapes through the nose that the voice does not choke.

**Measured now (his clip vs the baseline; loudness as the ear hears it):**

| | his "n"/"m" | baseline "n"/"m" |
|---|---|---|
| the hum itself (< 500 Hz) | 45-64 % | 34-57 % |
| bright/hissy part (> 4 kHz) | 1-3 % | 6-14 % (2-7x his) |
| centre of the sound | 500-680 Hz | 610-885 Hz |

The voice does vibrate through every model "n"/"m" (his buzz plays); what is wrong is where that vibration ends
up: too little as the low hum, too much leaking out bright and thin. That is the "turbulent, muffled L".

**Steps**
- **H1. 🎧 The "before":** a held "mmm" and "nnn" (about a second, his buzz at a steady pitch, from the baseline
  mouth) next to his clip's "n"s and "m", so Da Boss's ear and the numbers start from the same place.
- **H2. Find where the bright part comes from**, one candidate at a time, measured (diagnostic renders, never his
  voice): (a) a leak through the closure (the engine's smallest area; his lips/tongue seal), (b) his nose too
  short/narrow or too little lined (a rabbit's nasal scrolls are a huge lined surface), (c) the nostrils, (d) the
  closed mouth's walls radiating their own ring (every wall section radiates in our build; real cheeks are thick
  and soft, they pass the low part only), (e) the soft palate's opening, (f) his buzz cycles used in the "n"s,
  (g) the engine itself (losses, the closed glottis).
- **H3. Look up the hum's physics and a rabbit's nose** (nasal murmur, tissue radiation, the nasal scrolls'
  surface and length, how rabbits vocalise with the mouth closed) so each fix is anatomy he has.
- **H4. Fix it in his mouth**, one cause at a time, each under the revamp's test (no sound more than 50 % worse
  than at the start, the total better) and each 🎧 held hum + phrase for Da Boss's ear.
  **Progress (2026-12-02):**
  - H1 done (`hum1_before.wav`; his verdict pending). Held "mmm": hum 50 %, bright 7.8 %, centre 672 Hz (his "m"
    64 %, 1.0 %, 498 Hz); held "nnn": 34 %, 10.9 %, 825 Hz (his "n"s 45-53 %, 1.9-3.4 %, 526-682 Hz).
  - H2 (a, c, d; `hum_paths.py`): no leak through the closure (mouth path -35 to -70 dB); the walls -11 to -17 dB;
    **the nostrils carry everything**, and the nose path's upper resonances ring too freely (m: 1.9 kHz and
    ~5.9 kHz, n: 1.9 kHz at -4 dB and 5.6 kHz). (b) his nose is too bright.
  - H3: a rabbit's nose (Xi et al. 2016, NZW rabbit): the breathing scrolls are a huge lined surface (~57 cm2
    both sides, lining x9.5 of a round tube: nose_loss 2.45), a lateral recess off each passage (~1 cm3, a slit
    ostium of 3-6 mm2; scaled to his nose 0.85 cm3, 0.04 cm2) and the olfactory labyrinth (a large dead end,
    volume not measured: 0.5 cm3 tried). Held hum with it: "mmm" 61 %, 0.0 %, 484 Hz; "nnn" 40 %, 1.4 %, 591 Hz.
  - **H2 (e), found in the phrase: his soft palate's timing.** Checkpoint 8's fitted movement opened his palate
    27 ms AFTER his lips shut for the "m": for ~40 ms of his "m" (0.53-0.57 s) mouth AND nose were shut and his
    voice was trapped (port 0.002 cm2; the closed-mouth, muffled sound). The last "n"'s opening and closing
    overlapped, so it never opened fully (0.11 of its 0.29 cm2). His clip shows the opposite: his murmur starts
    inside his "r", ~30 ms before the "m" (hum 48-55 %, bright < 2.5 % from 0.49 s). The recogniser's "m 0.87" on
    the baseline came from that trapped voice: with the palate open on time and the old nose, it hears "m 0.43,
    l 0.27" (Da Boss's "L"). Fix: one rule for every boundary into or out of a nasal (render_his `VELUM_RULE`):
    fully open by the time the mouth closes, closing no earlier than it opens (Bell-Berti 1980; Krakow 1993).
  - H4 trial, rabbit nose + palate rule (+ the "r" re-adapted): his "m" in the phrase now matches his clip frame
    by frame (hum 57-71 % vs his 58-67 %, bright 0.0-0.7 % vs 0.8-1.0 %, centre 384-498 Hz vs 457-531 Hz),
    the loudness total improves (15.4 -> 13.1), but the recogniser hears "r" and "m" less (total 24.0 -> 31.0):
    the "ũ" after the "m" is now as dark as the "m" (the vowel search had closed its mouth completely, which
    only sounded like "u" through the old bright nose), so the "m"'s release is lost.
  - **H4 trial 1** (🎧 `hum2_held.wav`, `hum2_phrase.wav`; verdict pending): the "ũ", "ɐ˞" and "r" re-adapted to
    the rabbit nose + palate rule, their own controls, each under the cap. Total 23.99 -> 22.87 (loudness 15.38 ->
    12.96, pronunciation 8.61 -> 9.91); "m" heard 0.96 (through his nose now), "r" 0.70, "n" 0.84-0.99; held "mmm"
    61 % / 0.0 % / 484 Hz (his 64 / 1.0 / 498), "nnn" 40 % / 1.4 % / 591 Hz. Open: "ɐ˞" 4.20 -> 5.71 (its own
    sound moved from "ɑ" toward "a"; within the cap, but more than half the m/n gain); the "nnn"'s 0.5-1.5 kHz
    (46 % vs his 28-36 %). Found on the way: the recogniser's verdict on the last "iː" follows phrase 1 (it
    listens across the clip), not the "iː"'s own sound.
    **Da Boss on trial 1:** "a low, indistinct warbling ... vibrations ... very consistent, homogenous, and basic
    ... like I'm hearing him through a window ... It doesn't sound bright, warm, and hummy ... an improvement, but
    only just ... Don't move on yet, let's keep working."
  - Found: (1) the held hum sat on one pitch (my test; he never does): now his own phrase-1 pitch movement.
    (2) "Through a window": his 1-4 kHz (clear, forward) is short and a 4-8 kHz sheen takes its place; the vowel
    searches moved his vowels' resonances away from his (ee 3rd resonance 4.5-4.8 kHz vs his 3.5-4.0; ã 1st 770 vs
    1100), pulled by the recogniser. Checkpoint 8's vowel shapes in the engine are close to his; our test refuses
    them only on the recogniser's say. 🎧 `hum3_held.wav`, `hum3_phrase.wav` (his | trial 1 | + ck8 vowels).
    Open everywhere: 2-4 kHz short (13-14 % vs his 17 %).
    **Da Boss on hum3:** "slightly better ... still indistinct ... m-colored, very nasally yet also very dark and
    deep ... like you're hearing him through a wall, or underwater ... deeper? Darker?"
  - Found (2026-12-03), "through a wall" = his top octave lost in the engine, three ways (same shape, flow
    driven, engine vs checkpoint 8's exact mouth, the one his buzz was recovered through):
    (1) **The piriform fossae counted twice.** His buzz (one voice for every sound) was recovered through
    checkpoint 8's mouth, which had no fossae: whatever his real fossae do is already inside it. The engine's
    fossae then take 13-16 dB more off 8-12 kHz from every voiced sound. Counted once (off in the engine): his
    8-12 kHz share 0.7 % -> 2.2-2.7 % (his 2.6 %); everything else unchanged (loudness score 12.35 -> 12.63).
    (2) **The engine's 12 kHz output cut** (VocalTractLab's, set for a human tube): his clip has his voice to
    16 kHz; ck8's mouth had no such cut. Our build now has a switch (`vtlSetOutputBandwidth`, default 12 kHz
    unchanged); at 20 kHz the engine matches the exact tube to ~16 kHz.
    (3) **His nasal sounds, the trial-1 rabbit sinuses** (sizes my choice): they take 10-25 dB off his m and n at
    3-7 kHz (held hum above 4 kHz 0.2 % vs his 1.0-3.4 %). At a quarter of that volume the held "nnn" lands in
    his n's ranges (42 % / 19 % / 3.6 %). In the phrase his own m is dark above 4 kHz, so the loudness score
    prefers the big ones there; Da Boss's ear decides.
    Also found: content ONLY above 12 kHz (which the recogniser cannot hear) moved its scores by up to 0.84 per
    sound (its input is level-normalised): pronunciation differences of that size are not real.
    🎧 `hum4_phrase.wav` (his | hum3's | + (1)(2) | + (1)(2)(3)), `hum4_held_A.wav` ((1)(2)), `hum4_held_B.wav`
    ((1)(2)(3)). Totals: hum3's 27.78; + (1)(2) 28.74; + (1)(2)(3) 25.83. Not adopted: Da Boss's call (rule zero:
    (1) takes out an accepted anatomy, because his buzz already carries it).
    **Da Boss on hum4:** "better ... definitely in the right direction, but we're still missing something ... it's
    clear, it's just not as tonally rich or bright ... way less like the little guy is actually there in the room."
  - Found (2026-12-04): his breath noise had a human's spectrum. Tone clarity (his tones above the breath between
    them, scripts/build/tone_clarity.py): his 2-4 / 4-6 / 6-9 / 9-13 kHz 24.8 / 21.6 / 12.6 / 6.4 dB; the model
    19.1 / 19.0 / 12.1 / 9.4 (gaps between his ringing upper tones filled, his airy top too clean). Trial: his
    breath as a hiss rising to 11 kHz, set once: 25.0 / 22.9 / 10.6 / 6.4. 🎧 `hum5_phrase.wav`, `hum5_held.wav`.
    Next suspects if still not rich: 2.2-2.9 kHz 6-7 dB short; 0.56-1.1 kHz 3-4 dB short; 1.8 kHz 5 dB over.
    **Da Boss on hum5:** "It's not perfect, but it's a little better." Asked whether the rest should come from the
    search when it starts again. My answer: yes for what is left (where his resonances sit and how strong), but only
    from what he heard and with a score that hears what he hears. **Da Boss: "Sounds great."** So: (a) hum5's third
    piece is the baseline of 2026-12-04 (models/baseline_2026-12-04/); (b) the score gains his resonances, his tone
    clarity and his top octave, and the recogniser becomes a check (its allowance = its measured arbitrariness).
    Done: (a) models/baseline_2026-12-04/ (bit-identical to hum5's third piece; checkpoint 8 unchanged); (b) scorecard 2
    (docs/BUILD_RULES.md; models/scorecard2.json): it agrees with 3 of his 4 verdicts (the old score: 2); the baseline
    scores 45.47 (checkpoint 8 44.00); worst sounds: ɹ 5.76, ɐ˞ 5.58 (its resonances 2.4x checkpoint 8's distance),
    n@0.73 5.51 (its tone clarity and top octave). The recogniser's allowances: 0.1-0.61 per sound.
    Still open: whether he now hears M and N in the hum (H5); the search comes when the roadmap reaches it.
    **Da Boss on H5 (hum5):** "Almost I do." Then his proposal: a **Consonant Hardness Scale**, "how distinct his
    consonants are", not just which sound he technically made ("Nannarmunis" still not distinct; no more "La La
    Lillies" or "a generic garbled tongue-up consonant"). Still Hummy Bnuy: these are hummy consonants failing, fixed
    before any new phrase or "peet teet tee".
  - **H5b (Da Boss: "Good, proceed", 2026-12-04): the Consonant Hardness Scale.** Every term in the score
    is measured in the middle of a sound; nothing sees the edges between sounds, where a consonant's hardness is.
    Per consonant, against his clip (scripts/listen/hardness.py): contrast (how far it drops below the
    vowels beside it, 0.8-7 kHz), snap (dB per 10 ms at the closure and release), its own colour (0.5-4 kHz shape:
    m vs n vs l), hum through (< 500 Hz carries on: a guard). Target: his hardness, not the most (two-sided).
    First reading, contrast his / baseline (dB): n@0.05 27 / 23, n@0.30 19 / 28, ɹ 24 / 11, m 17 / 1.4, n@0.73
    17 / -1.6; release snap m 17 / 5, n@0.73 14 / 7. "Nanna" is hard (the 2nd n harder than his); "-rmunis" is mush.
    Causes found: the "ũ" between the m and the last n has its lips shut (pose 0.001 cm2; in the phrase the mouth's
    narrowest median 0.001 cm2, nose port open 0.24-0.27), so "m-u-n" is one hum through his nose (ũ 11 dB too dark
    at 1-2 kHz; the "iː" after the last n 8-11 dB too dark at 0.5-1 and 2-13 kHz); the m and the last n leak 8-12 dB
    too much at 1-4 kHz (the band an l carries). Past verdicts cannot check the scale (checkpoint 8 reads about the
    same as the baseline: those verdicts heard everything at once); proposed: calibrate it once to Da Boss's ear (one
    piece in three versions differing only in hardness, ranked by him), then a term and a guard in scorecard 2.
    **Built** (scripts/listen/hardness.py, < 1 s per render). **The ranking piece as approved cannot be made:** the
    u's lips (shut 0.001 / half 0.004 / open 0.007 cm2, its whole range) move "-munis" by 0.4 dB of a 15-19 dB gap;
    the u's lips are not what makes it mush (my named cause was wrong). Found instead, each exit of his head heard
    alone in the real render (engine: vtlSetOutputPathWeights, diagnostics only; default renders unchanged):
    - in "m-u-n" nearly all sound leaves by his nose, the u's too (its mouth adds little): the palate rule keeps the
      nose open between two nasals, as real speakers do, so the u is a fourth nasal;
    - the u does not ring where his does. CORRECTED (2026-12-04, after Da Boss asked): his u is NOT a central "ʉ"
      (that was the early analysis's interpretation); analysis/IPA_TRANSCRIPTION.md and PRINCE_IDENTITY.md: a nearly
      closed, rounded, back, humming u ("he only opens a crack"), F1 384, F2 1317 Hz, very clean tone. Its middle
      (peak level per band re its strongest): his 600-1000 Hz -22, 1200-1400 -25 dB; the model's -34/-35 and -37 (12 dB
      short), with 1.6-2.3 kHz 5-15 dB too much (the nose's sound) and 3 kHz 20 dB short. No tried u (lips, palate,
      tongue forward, opened past its limits) brings 0.6-1.4 kHz: opened wide its second resonance goes to 2.3-2.6 kHz;
    - the m and n's nose sound has 8-13 dB too much at 1-2 kHz (and 4-7 kHz): they fill the band the u leaves empty;
    - his own n's differ by ~20 dB with their neighbours (mouth band re hum: n@0.30 -21, n@0.73 -42 dB); the model's
      n has one shape (-28 to -33 everywhere): n@0.30 150 % of his hardness, n@0.73 0 %.
    Tested and not the lever (m / last n contrast, of 16.7 / 17.4 dB): u lips +0.4/+0.2; u palate (0.24 -> 0.04 cm2)
    +0.1/0; u tongue forward +0.9/+0.4; u wide open past its limits +2.4/+2.3; the nasals' nose opening x0.25 +1.2/0;
    faster movements (HOLD; the fitted movements override it) 0; breath, engine noise, cross-modes 0. The n's tongue
    body from its neighbours (GEST=1; not adopted 2026-11-20 on the old engine: "still L, still K, more
    artificial") moves the n's most (n@0.30 150 -> 86 %, colour 12.9 -> 3.5 dB from his) but makes n@0.05 and
    n@0.73 worse (the first borrows from his resting mouth before the phrase, the last from the u): structural.
    Proposed to Da Boss: tune the scale on the fix steps themselves (each listening file carries the scale's
    prediction, written before he listens; two disagreements stop and fix the scale first), and the fixes in order:
    (a) his hummy u ringing at his resonances (384 / ~1300 Hz) through its crack of a mouth, (b) each n's tongue
    from its neighbours, (c) what is left of the nasals' 1.6-2.3 kHz.
    Da Boss: "none of this involves post processing, right?" None of the fixes does: each changes his mouth only
    (the u's shape, where his tongue sits in n and m, his nose), one shape / one rule for every phrase. Told him what
    every render already has since checkpoint 8: the loudness contour copied from his clip into the push of air
    through his folds (before the mouth, 25 ms smooth; docs/PLAN.md already plans to replace it with his own effort
    track), and two fixed output filters standing in for physics (his head; the fade above his mouth's first
    cross-wise resonance). Checked: with a steady push instead of the copied contour the hardness readings move 2-5
    dB (m 8 -> -5 %, n@0.73 -9 -> 14 %, n@0.05 86 -> 105 %, ɹ 47 -> 30 %): the hardness problem is in the mouth.
    **The fixes (Da Boss: "begin with all of the fixes", 2026-12-04).** Each judged by scorecard 2 per sound + the
    hardness scale for n, m, r (each term / checkpoint 8's mean over the consonants), under the rules: 1.5x cap vs the
    baseline, served sounds and total improve, recogniser allowances, hum-through guard (no consonant's hum-through
    more than 1.5 dB further from his). Tools: scripts/build/hum_fix.py (one sound's own controls, CMA-ES in the
    engine), scripts/build/hum_fix_scan.py (his nose's settings at a few values).
    - (a) **kept as a trial** (models/trial_fixA_mouth.json): the u's own 18 controls only, started from a fit of its
      shape to 384 / 1317 Hz (inside its limits: no limit had to be widened). Combined 62.90 -> 59.33, scorecard 2
      45.47 -> 42.68 (ũ +1.16, last n +1.63; nothing else moves), per-change rule met, recogniser within allowances.
      The u now rings near his second resonance (1.2-1.4 kHz -29 dB re its peak; his -25, baseline -37); 0.6-1 kHz
      still 11 dB short. Hardness (contrast / snap % of his): m 8/26 -> 22/29, last n -9/52 -> 4/73. A first step only.
      (A first in-engine try straight from the fast-model fit, before the search: m 39 %, but the recogniser heard
      the u as "m": refused.)
    - (b) **refused by the rules** (COART=1 in mouth_inverse.py: only the tongue part of the old GEST switch; m and
      n keep their own seal, jaw and palate, the rest of the tongue from the vowels beside them). On the baseline:
      total +2.47 worse, the recogniser hears the first n and the "ã" worse beyond allowance. On top of (a): m 35/53 %,
      Nanna's 2nd n 150 -> 86 % (colour 12.8 -> 3.5 dB from his), but Nanna's 1st n 86 -> 52 % and the last n
      4/73 -> -21/16 %. The scale and the rules disagree only on the m and Nanna's 2nd n: kept as piece 4 of
      hum6 to test the scale, not adopted.
    - (c) **traced; not in his nose.** Each exit heard alone on (a): the m's and n's sound leaves by the nostrils
      (mouth 30-65 dB under, walls 10-20 dB under), 12-17 dB too much at 0.6-2.3 kHz (last n), 5-12 dB (m). One nose
      thing at a time (diagnosis, some beyond his anatomy): sinuses off, nose length x0.85 / x1.15, lining x2 / x4
      (to 9.8x checkpoint 8's), turbinate surface x2, nostrils x0.5 / x3, all tube losses x2, the m/n nose opening
      x0.5 / x0.25: none moves those bands more than 2-5 dB. More loss in a nose that narrow makes it act as a
      resistance: quieter, not darker. Within his anatomy (lining to 4.0, nostrils, nose walls) the best is
      nostrils x1.2: +0.2 on the total, per-change rule not met; nose walls have no effect at all. Not adopted.
      So the brightness reaches the nose from behind it: the throat and the closed mouth behind the seal (the pocket
      that should carve a gap into an n), or his voice itself during the hum. Next: trace that (diagnosis only).
    hum6_phrase.wav (reference/archive/README.md): his | baseline | + (a) | + (a) + (b), the scale's predictions
    written and committed before Da Boss listens.
    **Da Boss on hum6:** "It sounds more like la la lillies than before ... If my ear keeps hearing it as worse, but
    the scale says it is better, then the scale is wrong, and you need to fix it such that it matches what my ear is
    hearing." Fix (a) not adopted. The scale was wrong: in piece 3 the u's ring runs into the last n as a short open,
    bright onset (an "l"); version 1 only looked at the middle of each sound and scored the fall after that burst as
    a hard snap, and the search, steered by it, found exactly that burst. Version 1 disagreed with 4 of his 5 verdicts
    on record about these consonants. **Scale version 2** (scripts/listen/hardness.py): per consonant, the
    recogniser's distance from how it hears his + 0.0188 x dB brighter than his at 0.5-2.5 kHz (re its own hum) over
    its whole stretch +-10 ms. **His verdicts are its ledger** (reference/archive/ear_verdicts.json, checked by
    scripts/listen/hardness_ear_check.py, exit 1 on any disagreement): agrees with all 5 over a x8 range of the
    weight; every new verdict goes in, and a disagreement stops everything until the scale is fixed. Asked Da Boss
    first (rule zero): the recogniser, until now only a check, becomes half of the scale for n, m, r.
    **Da Boss: "You have my ok."** Calibrated once (scripts/build/hardness_calibrate.py -> models/hardness2.json):
    the term / checkpoint 8's mean, and the no-more-L guard (no n, m or r brighter in the l band than the baseline
    by more than 0.3 dB, its wobble under inaudible changes); it refuses fix (a) and (a)+(b) as his ear did. The
    fixes redone under it (hum_fix.py): + n's own shape 50.41 -> 46.51, + m's own shape -> 44.41, + u's own shape
    -> 42.20; scale (sum over n, m, r) 0.592 -> 0.468 -> 0.435 -> 0.437. hum7_phrase.wav + hum7_held.wav, the
    scale's predictions sealed in reference/archive/README.md. The held mmm comes out darker and deeper than his.
    **Da Boss on hum7 (2026-12-07):** "it still sounds a bit... muffled? guttural? But it does sound a lot better,
    especially in the third one. The consonants still just aren't distinct enough. He really annunciates those
    things." Pieces 3-5 better than the baseline, as the scale predicted: 3 verdicts into the ledger; the scale
    agrees with all 8. ("The third one": piece 3 or the third model piece, asked. "Muffled": no term yet; a two-sided
    "too dark" term broke the ledger, so it waits for a verdict that shows it.)
  - **H5c (Da Boss, 2026-12-07): the "nan" loop.** "Can we try comparing just "nan" between the two? just the
    "nan", until he can finally make a convincing hummy N sound? once we get that, M will be easy." Each round: his
    "nan" (phrase 1, 0.035-0.385 s) against the model's, nothing else; his words go in the ledger; the next round
    changes only what he heard. Round 1 (reference/archive/nan1.wav): his | model (trial_fixN) | his | model.
    What the numbers say is different (held n, dB re its own 0.2-0.5 kHz hum): his first n has a deep hole at
    0.75-1.75 kHz (-47 to -64) and a ring at 2-2.5 kHz (-41 to -44); the model's n has a hump at 1.25 kHz (-40)
    and is dark at 1.75-2.25 kHz (-48 to -56). Tested and NOT the hump's cause: the n's own controls, the tongue
    tip's tiny leak, where the tongue seals (even at the lips), his windpipe (length, width), his nose walls, its
    lining and length, the port, the mouth walls, the tube losses; it leaves by the nostrils and the mouth alike.
    His nose recesses (sizes I chose, 2026-12-02) take the 2-2.5 kHz ring away: smaller ones bring it back, but
    are refused by his rules (the recogniser hears his vowels worse; 46.51 -> 48.92 at x0.25).
    **Da Boss on round 1:** "lower fidelity? less clear, less natural ... It's just uncanny valley. If you could
    find out why, I would really appreciate it." Measured (reference/archive/README.md, why1.wav): the model's n
    is a buzz (a full harmonic ladder to 5 kHz, 12-24 dB over his at 0.75-1.75 kHz) where his is a near-pure hum
    with one ring; its second n closes 15-20 ms late; its vowel carries 6 dB more breath hiss, switching with the
    n's. why1.wav (a splice test, never the voice) asks his ear whether the uncanny is in the n's or the "a".
    why1: the model's n's between his real vowels passed as his N; his real n's between the model's vowels sounded
    like the model's (checked sample by sample). His ear hears the N in the vowel's movement around it. Cause: in
    his model the tongue tip seals only with the whole tongue lifted, so each n hauls the tongue up and down
    (F2 3180 -> 1970 Hz in 35 ms after the first n; his 2310 -> 2170). Taking the n's tongue from its vowels
    (fix (b)) removes that, but its n's come out more L and the rules refuse it; part-way brings the swoop back.
    Round 2 (nan2.wav) puts the sealed fix-(b) n before his ear as a test of the scale (predictions sealed).
    **Da Boss on round 2:** the sealed fix-(b) n is better, "but it still just sounds uncanny valley. A little
    L-like, but also more distinct and hummy." The scale (v2) said the opposite: it is being fixed before it judges
    again. Found: the recogniser is not his ear on the first n (it hears the fix-(b) n as "l" 65 %, he "a little
    L"; checkpoint 8's as "n" 98 %, he "La"); what his ear weighs is how the vowel moves in the first 20 ms after
    each n lets go (a version-3 candidate term, scripts/listen/hardness.py move). With it the scale agrees with 8
    of his 9 verdicts over a wide range; with all 9 only on a knife-edge. The odd one out is
    checkpoint 8 vs the hum5 baseline, which I built from two answers two weeks apart, never side by side:
    ab_ck8.wav asks his ear directly (blind, predictions sealed in reference/archive/README.md). Nothing is
    dropped from the ledger without his word.
    **Da Boss on ab_ck8 (2026-12-08):** "They both just sound like La La Lillies. I can't decide which is worse,
    with them both in front of me. They're both just bad. I think we need to stop for a bit, since we keep applying
    band aids instead of actually addressing potential structural problems."
    **PAUSED here (2026-12-08).** Every version he has heard since November (version 1, checkpoint 8, rebuild 1,
    the hum5 baseline, hum6, the "nan" rounds) comes out "La La Lillies": the L is not in any one sound's shape,
    so no more per-sound fixes and no more scale terms. Next, when he says go: a review of the structure (how the
    mouth moves, the tract's losses, the buzz, the scale itself), written for his OK before anything is built.
    The scale still disagrees with nan2 (hardness_ear_check.py exits 1): it judges nothing until then.
    **The review: docs/L_REVIEW.md (2026-12-08).**
    - The L is structural and not one defect: the murmur is 11-21 dB too bright, the vowel's resonances are too
      sharp, and shapes no bun has make the edges slide.
    - Which property his ear hears as the L is not isolated. why1 points at the vowel and its edges.
    - Proposed, for his OK only: diagnostic splices first; then the mouth stripped back to anatomy; capacity tests
      for a held n and a held "a" before any fitting; no scale fitted to his verdicts.
    - Open questions for him: whether an anatomy-only mouth is acceptable, and whether to run the splices first.
      (His n is a normal N, Da Boss 12-08; the review's "unusual n" was withdrawn.)
- **H5. Done when** Da Boss hears a hum: his "m" and "n"s as M and N (not a muffled L), and a held "mmm" that
  sounds like a little bun humming. Supporting numbers: the hum's share, the bright share and the centre as his;
  the recogniser hearing "m"/"n" (a check, not the judge).

### PRIORITY #2: CONSONANTS (after he hums; review: docs/CONSONANT_REVIEW.md)
- **C1. Lungs and folds that can open, keeping his buzz** (Da Boss approved, 2026-12-02: *"as long as it still
  amounts to absolutely no post processing or retroactively fitting it. It has to come from his little mouth"*):
  lung pressure drives air through folds whose opening follows his own recorded buzz; held open for voiceless
  sounds. First check: his vowels unchanged by ear (A/B).
  12-10: built as an engine option (`vtlSynthesisAddTubeArea`, off unless used) and tested in the x0.6 test
  mouth (`docs/HIS_BUZZ.md` §5). Da Boss 12-10: the source for the step-3 rebuild; the A/B by ear still comes
  first, through his own mouth.
- **C2. The engine's burst and hiss noise** with real airflow, set once against his "tʰ" and soft "s".
- **C3. Consonant timing:** fast releases (a few ms), closure lengths and the unreleased final "t" from his clip.
- **C4. Tongue shapes:** a groove for "s"-type sounds, his soft-"s" narrowing, side channels as a control (for a real
  "l"), clean closures at lips / tip / back.
- **C5. Consonant scores from his clip** (burst centre and length, noise share, hiss level and centre, voice onset).
- 🎧 the phrase with his consonants made by his mouth.

### PRIORITY #3: THE SEARCH, VOWELS AND CONSONANTS TOGETHER
The protected search (Da Boss's rule; anatomy within +-15 %; loudness + pronunciation + consonant scores), from
the baseline; "ɐ˞"'s r-colouring (still missing) included. Sparse 🎧 milestones.

### LATER (unchanged)
His way of talking (Step 7), new material (Step 8), the room (Step 9).

---

## HISTORY (how we got here; kept for the record)

## 0. Ground rules (every step, always)
- **RULE ZERO:** if I deviate from Da Boss's idea, I say so plainly *before* doing it, and ask.
- **His ear is the final judge.** Numbers support it; they never overrule it. When a measure disagrees
  with his verdicts, the measure is wrong.
- **The goal:** "simply the way he talks". The mouth, folds and habits are calibrated **once** (who he is);
  after that every new line comes straight out of the physics. **No post-processing, no per-utterance
  editing or fitting, nothing from the clip in the output.**
- **His speech is a pattern, not a recording:** similar (not robotically identical) pronunciations,
  consistent and context-dependent pitch and diction (calm / excited / out of breath), built into how he
  speaks. The clip teaches the pattern; matching it is not the goal.
- **One bun:** one anatomy shared by every sound; biology roots his abilities but never blocks a sound he
  really makes; departures are logged with the ability they serve (`docs/BUILD_RULES.md` ledgers).
- **No narrow patches / Frankensteining:** fix causes, not symptoms; don't let one setting do another's job.
- **Every step:** read BUILD_RULES first; log changes in the ledgers; archive every listening file with
  Da Boss's verdict (`reference/archive/README.md`); commit and push; report honestly (what got worse too).
- **Never trust an optimizer's shortcut:** every search so far found one (recogniser pleased while the
  "r" was wrecked; "m" shut by the tongue; "ɹ" sealed; leaky breathy folds). The cure is complete
  measures (Step 4) and physical limits (Step 5), not hand-tweaks.

## Where we are (start of this roadmap)
- **Active version: checkpoint 8** (`models/perc_state.json` = `perc_state_overnight8.json`), still heard as
  "Lannlillies / Pekeke", muffled, computery (harsh volume steps), no warm bun hum.
- **Rejected:** the gesture fix (`perc_state_cons1.json`: "still L, still K, more artificial"); the airflow
  consonant rebuild (rolled back: "Pekeke" -> "Lelele", "La La Lillies" worse); the first VocalTractLab
  "ee" (`vtl_ee_step1.wav`: "breathier, but not in a nice, warm, hummy, *him* way": the fold fit found a
  leaky-folds shortcut because breathiness was not measured).
- **Da Boss's diagnosis (accepted):** structural. A rigid tube with air blown through it; the mouth does not
  move like a bun's; no vibration; no room.
- **Built and kept:** the VocalTractLab bridge (`scripts/build/vtl_tube.py`: its full engine driven by OUR
  40-section bun tube); `models/bun.speaker` (bun-sized nose 6.05 cm, larynx pockets, windpipe, folds);
  `scripts/build/vtl_calib.py` (once-only calibration search); `scripts/listen/cons_check.py` (consonant
  checks vs his clip); the full VocalTractLab engine source (GPL; can be rebuilt here: cmake + g++).
- **Known facts to carry forward:**
  - His consonants as measured (`PRINCE_IDENTITY.md` §3, `PRINCE_PHYSICS.md` §6-8): **p** soft, ~1% noise,
    mostly voiced (split upper lip leaks ~0.03-0.04 cm²); **final t** ("pee-t", "tee-t") never closes:
    vowel drops ~20 dB in ~20 ms, then a hum tail; **tʰ** tip seals fully, crisp burst ~40-45 ms, ~80%
    noise, centre ~4.2-4.5 kHz; **ɕ** made ~2 cm behind the lips (blade up, tip down), ~4 kHz, ~16-21 dB
    under the vowels, hum underneath, ends in a voiced puff; **n, m, r**: he hums straight through.
  - His "ɹ", "ɐ˞", "m" (and "n") share a ~2.5 kHz resonance (r-colour; partly through the nose); a high
    third resonance reads as "l".
  - His clip has a **room**: after each sound stops it lingers ~100 ms (high frequencies too; ~100-600
    dB/s); the model goes to digital silence 5-15x faster. Part of the "hum in his closures" is room.
  - Human-sized vocal folds choke his tiny mouth (human airflow through a 0.01 cm² gap): his folds must be
    bun-sized.
  - VocalTractLab library note: reloading the speaker file on every try leaks memory: load once per worker.

## Starting over (Da Boss, 2026-11-23: "fold the current checkpoints into this new roadmap and then start over")
Nothing from the old fits carries forward as a starting point: the new mouth starts from bun biology and
his measurements. The old versions become the **reference set** (what every measure in Step 4 is checked
against, and the baseline to beat), with Da Boss's verdicts (`reference/archive/README.md`):

| Version (archive file) | What it was | Da Boss |
|---|---|---|
| listen3 | first whole phrase with provisional consonants | "really bad": La La Lillies, Kekeke; babyish, tinny, monotone, buzz, no warmth |
| listen3b | consonants + resonances | "straight up worse": muted, tinny, buzz, no hum, quieter |
| **listen3c = version 1** (F14) | the same, repaired | uncanny, muffled, robotic, monotone, low fidelity; "a lot closer than how bad it's been" |
| ab / abc | movements read from the clip | mixed / "the first is still the best" (version 1) |
| step1_ee_lips | version 1 + relaxed lips | still babyish, muffled, volume steps, no hum, La La Lillies / Kekeke |
| overnight_1..8 | overnight perceptual tuning | (heard as a whole in morning_compare) |
| **morning_compare: checkpoint 8** | best so far | "Better": still muffled, harsh volume steps, Lannlillies / Pekeke, a pitch and inflection unlike him |
| cons1_compare | consonants by their own articulators | "still isn't fixed": still L and K; increasingly artificial |
| rebuild1_compare | consonants rebuilt on airflow | "worse": Pekeke -> Lelele, La La Lillies much worse (rolled back) |
| vtl_ee_step1 | VocalTractLab + bun mouth "ee" | "breathier, but not in a nice, warm, hummy, him way" |

Known order (best first): checkpoint 8 > version 1 > the rest; rebuild1 < cons1 < checkpoint 8.
Any measure that does not reproduce these verdicts is not trusted.

## Decided (Da Boss, 2026-11-23)
- **Size and head radius:** "whatever makes him sound better": both are search variables (Step 5), kept or
  changed by the grid and his ear, not fixed by me.
- **Milestones:** "yes, but not so often it loses the benefit of it being autonomous": a few candidates at
  the END of each search stage only (Step 6.4 stages); fully autonomous in between.

---

## Step 1. Our own build of the VocalTractLab engine
1.1 Build the backend from the shipped source (`vocaltractlab_cython` sdist, `VocalTractLabBackend-dev`)
    into our own shared library; keep our changes as patches in the repo (`engine/`), never edit the
    installed package.
1.2 Point the bridge (`vtl_tube.py`) at our library (switchable: installed vs ours).
1.3 **Done when:** our unmodified build gives sample-identical (or within rounding) output to the installed
    library for the same tube and folds, and runs at least as fast.
    **DONE (2026-11-23):** `engine/VocalTractLabBackend` (vendored, GPL), `bash engine/build.sh` (-O3, ~30 s) ->
    `engine/build/libVocalTractLabApi_bun.so`; `vtl_tube.py` talks to either library through the C API
    (`VTL_LIB=ours|installed`, default ours). Bun "ee", "ã", "n", "m" and a moving closure/release:
    identical or within 3e-13 of peak; speed equal (0.98-1.02 s vs 1.02-1.05 s for the test set).

## Course correction (2026-11-30, Da Boss): keep his mouth and his buzz, add VocalTractLab's physics TO it
Step 2's model folds replaced his buzz (rule 2b), which Da Boss never agreed to: every version since sounded
like "straight up tones" and checkpoint 8 stayed better. Superseded. Now: checkpoint 8's mouth, movements and
buzz unchanged, with VocalTractLab's time-domain physics added (docs/VTL_BUN.md "Course correction";
`scripts/build/vtl_mouth.py`). First listening: reference/archive/vtl_mouth1.wav (voiced sounds). Next, after
Da Boss's ear: the consonants made by the engine's airflow, then Steps 3-6 on this base (tissue, scoring
including the buzz cells, the search).

## The search's method (Da Boss, 2026-12-02): every sound protected, anatomy within limits
Agreed with Da Boss after the first vowel round:
1. **Scored on loudness and pronunciation, per sound.** Loudness = how loud each part of the spectrum is as the
   ear hears it (critical bands, the ear's sensitivity, compressed like loudness; bands under his recording's
   noise floor carry none), as a pattern vs his: how much of his loudness is misplaced. Pronunciation = how a
   phoneme recogniser hears the sound vs his clip. Each sound's score = the two, equally weighted (each scaled
   so checkpoint 8's average is 1).
2. **His anatomy may change, within +-15 % of where it is now** (size, larynx depth, head, larynx space, nose,
   the tube's shape bends: each bend at most +-15 % of width). Articulation (the vowels' shapes) and his tissue
   keep their earlier limits. His buzz is never touched.
3. **Da Boss's rule:** a change aimed at one sound is refused if ANY other sound loses more than 50 % of what the
   aimed sound gains. Added (agreed): the total must also improve; no sound may end worse than where this
   search started (a floor, against slow erosion); changes smaller than the measuring noise do not count (the
   noise measured per sound: twice its score's wobble under inaudible changes, mostly the phoneme recogniser,
   which hears in context and flips on tiny changes: up to 0.11 for "ũ").
4. **Each round aims at the worst sound** among the vowels (the sounds being fixed); all voiced sounds are
   protected. If the aimed sound cannot be improved for a while, the next worst is aimed at. An attempt aimed at
   a vowel moves that vowel's own shape and the shared anatomy and tissue; the other vowels' shapes stay.
5. **Refused attempts are not counted** (Da Boss): an attempt thrown out under the rule is replaced, so the
   budget is spent only on attempts that respect it. They still tell the search how far they broke the rule, so
   it learns to steer away (from an already tuned mouth, almost every blind step trips the rule somewhere: tested
   2026-12-02). Safety: a hard ceiling on total tries; the refusal rate is reported.
Implemented in `scripts/build/anatomy_search.py`.

## New baseline and the consonant review (2026-12-02)
Da Boss: the revamped mouth is the new baseline (models/baseline_2026-12-02; checkpoint 8 kept in storage);
"every consonant still sounds like L". Full review: docs/CONSONANT_REVIEW.md. Main finding: the model has no
air (his buzz enters as a prescribed flow: no lungs, no pressure, no folds that open), so every consonant that
needs air (bursts, hiss, aspiration) collapses into the one that needs none: the tongue tip going up with the
voice on, an "l". The voiced-only files since the engine switch did not make his voiceless consonants at all.
Proposed next: (1) lungs and folds that can open, keeping his buzz (the folds' opening follows his recorded
buzz); (2) the engine's noise sources with real airflow; (3) consonant gestures with their own timing; (4) tongue
shapes (groove, blade, side channels, clean closures); (5) consonant scores from his clip; then the search.

## His mouth's missing spaces (Da Boss, 2026-12-02): revamp, under the same rules, then restart the search
The protected search (anatomy_search.py run 1, stopped at round 80: total 39.4 -> 32.2, best mouth
models/anatomy_search_1_best_u.npy) showed the limit: "ɐ˞" lacks his r-colouring (his third resonance pulled
down to ~2-2.3 kHz; the model's sits at 3.7-4.4 kHz) and nothing the search may change makes it; "r" is heard as
"a/n/l" and "m" as "l" (his: "r" 0.81, "m" 0.98). Da Boss: "we thoroughly revamp his mouth space in order to
add every single space that the model doesn't currently have, that it would need to have to produce certain
sounds ... following these same rules, such that we don't let the addition of any of these spaces compromise
any other sound ... and we use the recognizer to check ourselves. Once we are happy with that, we restart this
algorithm test from the beginning."
Plan:
1. **Diagnose** every sound the model cannot make (recogniser + loudness pattern vs his): what is missing, where.
2. **Inventory** the spaces a small rabbit's mouth has (literature) vs the model's: which are missing, which
   sound each could serve (earlier tests of cheek pockets and piriform fossae were for the "ee" tones in the old
   engine only).
3. **Engine:** side spaces as real tubes branching off his main tube (position, length, opening, volume), in
   our build.
4. **Add them one at a time under the rule:** each space sized for the sound it serves; refused if any other
   sound loses more than 50 % of the gain, if any sound falls below where it started, or if the total gets
   worse (noise allowance as measured); the recogniser is the check. A space rabbits have is anatomy he has
   (logged); a space they lack would be an adaptation (logged with the sound it serves, Da Boss's OK).
   **Progress (2026-12-02):** (a) My floor ("no sound below where the search started") turned out stricter than
   Da Boss's rule (it forbade any loss at all); corrected to his rule applied cumulatively from the start.
   (b) Piriform fossae (rabbits have them; the engine's own pocket): accepted at 1.4 cm / 0.3 cm3 (his "ee"s
   +1.09, total +2.33), on a stable ridge of allowed sizes (models/his_spaces.json). (c) Sinuses, human-shaped
   (the engine's 4): refused at every size: they fix his nasal sounds' loudness but the recogniser then hears
   his "n"s as "m"; rabbit-shaped (maxillary + conchal) to try. (d) Engine: 4 side-pocket slots (neck +
   cavity) hung off his mouth, their necks opening per 2.5 ms (vtlSetPockets; empty slots: bit-identical).
   (e) The space under his tongue (opens as the tip lifts): allowed at 0.3 cm3 with a narrow neck (total
   +0.6-0.7, mostly the "r" and "m"), but "ɐ˞" barely moves: its resonance (~3.2 kHz) must be tuned to his
   r-colouring (~2.2 kHz). (f) Found: the model's "r" seals his mouth completely (tongue tip, 0.000 cm2 at
   section 36): a real "r" narrows but never closes; part of why it is heard as "a/n/l".
   Trial results: docs/spaces/.
   **Revamp, second pass (2026-12-02; Da Boss: "try to fix what went wrong, using both bun anatomy and a hybrid if
   need be, but ideally we get all of these without any sounds being 50 percent worse than they were when we
   started"):** test = served sounds and total better, no sound > 1.5 x its score at the start of the revamp
   (his per-change rule reported too). (1) The "r" no longer seals (rule: an r narrows, never closes; gap
   0.165 cm2, scripts/build/shape_fix.py): heard as "r" 0.86 (his 0.81; was "a/l"), and the "m" heard as "m"
   0.87 again (was "l"): the sealed r had made the m sound like l. (2) Rabbit-shaped sinuses (maxillary in 2
   compartments + conchal, small: 0.05+0.05+0.03 cm3) accepted (nasal sounds +0.45); human-shaped refused. (3)
   His cheek spaces (open side cavities by the cheek teeth) refused everywhere (ruin his "ee"s and "n"s). (4) The
   space under his tongue: not added (bun and hybrid sizes, tuned 1.8-2.6 kHz, alone and together with "ɐ˞"'s
   shape: no gain for "ɐ˞" within the cap). (5) "ɐ˞" reshaped with its own shape bends: 4.29 -> 4.20 (barely);
   its r-colouring is still missing: his third resonance merges with his second near 2 kHz (17 % of his
   loudness at 1.7-2.3 kHz; the model 6 %, its F3 near 4 kHz), and the recogniser judges "ɐ˞" on one 20 ms frame
   (his: a soft "ʌ/ɑ/ə" mix; the model: a clean "ɑ"). Total 39.39 -> 23.99 (checkpoint 8: 24.0); every sound
   within 50 % of its start (most far better). Mouth: models/revamp_mouth.json; spaces: models/his_spaces.json.
   Listening: reference/archive/vtl_mouth3_revamp.wav.
5. **Then restart the protected search from the beginning** (models/vowel_search.json, +-15 % anatomy) with
   the new spaces in his mouth.

## Step 2. Folds that really vibrate (the source of his hum)
2.1 Switch from the prescribed-opening glottis to a **self-oscillating** model (two-mass or triangular
    glottis, both in the engine): fold masses and springs set vibrating by his breath, interacting with his
    mouth.
2.2 Size them for a bun (length, thickness, mass, stiffness, rest gap; pitch by tension), within
    rabbit-plausible ranges; his documented closure: clean and relaxed, steady (jitter ~0.3-0.5%, small
    shimmer), little breath.
2.3 Calibrate once on his "ee"s and his nasal hums, judged on his tones AND on breathiness (HNR), hum
    strength (H1-H2; F1 near his pitch in closed sounds), steadiness (jitter/shimmer). No leaky shortcut.
2.4 🎧 his "ee" and a hum ("nnn") vs his clip. **Done when:** Da Boss hears a warm, hummy him, not breathy.
    **Progress (2026-11-23):** the triangular glottis (self-oscillating) scaled as a whole (lengths x s,
    masses x s^3, springs x s) vibrates in his tube at his pitch (`bun_folds.py`, `vtl_folds2.py`).
    Finding: his folds stop if the "ee" gap is narrower than ~0.03 cm^2 (the old fits used 0.01).
    His voice-quality targets measured (`scripts/listen/voice_quality.py`): "ee" HNR 27-31 dB, H1-H2
    12-32 dB, jitter 0.1-0.2 %; "n" HNR 25-36, H1-H2 16-18. Scored per sound, worst cell first.
    Best so far (`models/vtl_folds2_joint.json`): clean tone and hum inside his bands for most cells, but his
    "ee" harmonics ~13 dB off (too strong 0.5-2.5 kHz, too weak 2.5-5 kHz); fold settings at range edges.
    Suspect: VocalTractLab's human wall/loss values damp his tiny tube's high cluster -> measure the tube's
    response in our build vs the old mouth model; if so, bring Step 3.1 (tissue per region) forward.
    **Suspect checked (2026-11-24):** not the walls. The tube's own response (`vtl_probe.py`: a pulse above
    the folds, sound out of lips, nostrils, skin) is the same with walls rigid above 1 kHz; walls only damp
    his first resonance (~4.5 dB: his hum region). The real fault: driven with a tube, VocalTractLab's
    synthesizer always used HUMAN side parts, whatever the speaker file said: a 23 cm windpipe of
    2.5-4 cm^2, a human nose (0.8-4.2 cm^2, ~10x his) with 57 cm^3 of sinuses, a 3 cm / 2 cm^3 piriform
    fossa (~10x his) on his 9.8 cm throat, and the nose branching after section 16 of 40 wherever that
    fell. The fossa made an extra resonance at 2.34 kHz and a hole at 4-5.5 kHz. Fixed in our build
    (`Tube::copyStaticParts`, `vtlSetSideAnatomy`; default output unchanged, bit-identical) and set to his
    (`bun_vtl.py`: windpipe 6 cm x 0.33 cm^2, the bun model's nose behind a 0.3 cm velum port, no sinuses,
    no fossa, tube re-cut so the nose branches at his velum). Resonances now match the old bun mouth
    model (0.37/3.2/4.6/5.4 vs 0.38/3.2/4.69/5.56 kHz). Refit (`models/vtl_folds2_his.json`): J 8.36 ->
    6.60; pitch on target in every cell (was -8..-10 %); "ee" tones 12.7-13.9 -> 10.2-10.9 dB; the
    2.5-5 kHz deficit halved (-12..-16.5 -> -6..-7.5 dB); still too strong at 1-2.5 kHz (+5..+13 dB) and
    hum short on the 389 Hz "ee" (22.9 vs his 31.9 dB). Walls rigid makes it worse (one "ee" changes
    regime), so tissue needs bun values, not none: Step 3.1 next.
    **Step 3.1 brought forward (2026-11-24):** tissue per region (larynx, throat, soft palate, mouth, gums,
    lips, nose: mass, damping, stiffness) and the slit width used for air friction (human 0.6 cm) are now
    engine settings (`vtlSetWalls`, `vtlTdsSetSlitHalfWidth`; the synthesis reset used to put the mouth walls
    back to human: fixed) and search variables (`vtl_folds2.py TISSUE=1`). First fit J 3.41, but its folds
    were pressed shut and voiced only when the breath was switched on all at once (never with a natural
    rise): the fit now starts every sound from rest with his breath rising over 30 ms. Result
    (`models/vtl_folds2_onset2.json`): **J 3.90**; voices with any breath rise 0-100 ms; HNR and hum in his
    bands; "ee" harmonics ~8.3 dB off (were 10-14); pitch ~6 % under the command (a constant). Tissue found
    (x human): light throat, mouth and nose walls (mass x0.16-0.33), stiff larynx and gums (x7-11), damped
    larynx and lips (x2.7-3.8); slit 0.38 cm. 🎧 `reference/archive/vtl_step2_ee_n.wav`.
    **Pitch dial (measured 2026-11-25):** the engine turns the pitch command into fold tension with a straight
    line calibrated on HUMAN folds in a human throat (NF0 129 Hz, dF0 125.5 Hz), which we scale by a rule of
    thumb (size, stiffness/mass). His fitted folds then miss by -6..+3 % depending on pitch and sound ("ee" at
    350: -5.9 %, "n" at 350: -2.5 %; both on target near 400-450): partly the dial's calibration, partly real
    fold-mouth interaction (his "ee" pitch sits on his first resonance: the hum), which pulls hardest near it.
    And more breath LOWERS his pitch (350 cmd: 334 Hz at x0.8 breath, 324 at x1.25): the opposite of real
    voices. To do: (a) his dial measured from his folds and set once in every fit (NF0/dF0 derived, not
    searched), so the search stops bending fold mechanics to hit pitch; the interaction left as physics; and
    the listening-file constant goes; (b) Step 4 gets a cell "pitch rises with breath, as in his clip"
    (measure his f0-loudness relation); (c) Step 7 turns intended pitch into tension through his dial.
    **Done (2026-11-25):** (a) `pitch_dial.py` measures his dial (NF0 657, dF0 653 Hz per unit tension; the rule
    of thumb gave 644/627: nearly the same). The dial was not the cause: his "n" follows it within +-2.5 %
    over 230-350 Hz, but his "ee" sags exactly at his "ee" pitches (350: -5 %, 390: -7 %, 430: on target): his
    first "ee" resonance (~370 Hz, the one tuned to his pitch for the hum) pulls the folds down and they cannot
    climb past it. Physics, not calibration. His real "ee"s do reach 389/350 Hz, so in him the pull is weaker
    or his resonance sits differently: the pitch cells keep pushing the search toward that. (b) His clip shows
    NO pitch-loudness link (whole clip r = -0.09; within sounds 6 of 11 rise, median +0.04 semitone/dB): no
    cell added. (c) For Step 7, an option for Da Boss: he hears himself and corrects his pitch (a feedback
    loop inside him), instead of a fixed dial.
    Refit with the measured dial (`models/vtl_folds2_dial.json`): J 5.50 -> 5.17 in 300 rounds, worse than
    the rule-of-thumb dial's 4.31: not adopted. Active: `models/vtl_folds2_buzz2.json` (J 4.31).

## Step 3. A soft, vibrating, shaped mouth (engine physics, in our build)
3.1 **Tissue per region:** each region gets its own wall mass, damping and stiffness (the engine stores them
    per slice but uses one human value): lips, cheeks, gums, hard palate, soft palate, tongue, throat,
    larynx, nose. Rabbit-plausible ranges ("elasticity of his gums" is a real variable).
3.2 **Tissue radiates:** every vibrating region gives off sound (today only lips, nostrils and one throat
    patch do). With his mouth shut, much of a hum leaves through cheeks, throat and nose.
3.3 **Soft closures:** where lips or tongue press together, the flesh gives under air pressure (area
    depends on pressure): closures leak and puff like flesh, not valves. His split upper lip leaks.
3.4 **Side spaces** his mouth has: cheek pockets, the space under the tongue, the channels beside the tongue
    (the "l" mechanism, to be controlled, not avoided), the pockets beside the larynx, the nose's turbinate
    maze and sinuses (bun-sized).
3.5 Each mechanism: verify it does what physics says (a test sound), then 🎧 the hum, "n", "m" after 3.1-3.2
    and the closures after 3.3. **Done when:** each new part changes the sound the way physics predicts and
    Da Boss hears the hum/nasals move toward him.
3.6 Known remaining gap: a soft 3D tongue squashing against the roof cannot be expressed in a tube; list it,
    don't pretend. (For his ~1 cm wide mouth the tube itself is valid up to ~15 kHz.)

## Step 4. The measurable "him" (the scoring grid)
4.1 **Rows:** every sound instance in the clip on its own (n@0.05, ã, n@0.30, ɐ˞, ɹ, m, ũ, n@0.73, i, ɕ;
    p, iː, final-t tail, closure, tʰ release, iː, ..., tʰ, iː), every join between sounds, and the whole
    phrase.
4.2 **Columns (qualities):** his tones (spectral shape), resonances incl. the third (r-colour), hum (H1-H2,
    F1 vs pitch), breathiness (HNR), steadiness (jitter, shimmer), nasality, where a consonant is made
    (formant movement into/out of it, burst spectrum and centre, aspiration length, frication centre),
    voicing through it, loudness and its envelope. Whole phrase: flow, smoothness (no harsh volume steps,
    joins melt ~2.6 dB), warmth, timbre balance up to 12.8 kHz, size cues, and the **negative space**: not
    human/teen, not babyish, not robotic, not tinny, not muffled (BUILD_RULES §8 failure signatures).
4.3 **Tolerance bands from his own variation** (his three "ee"s, three "n"s...): inside the band = his.
4.4 **Room-aware comparison:** judge against his clip with its room accounted for (or a dry measure); his
    output stays dry until Step 9.
4.5 **Validate every measure against Da Boss's past verdicts** (archive: version 1/listen3c, the overnight
    checkpoints, morning compare, cons1, rebuild1, vtl_ee_step1...): a measure that ranks them differently
    from his ear is fixed or dropped. The phoneme recogniser and age/naturalness models are secondary at
    most (the recogniser disagreed with his ear on exactly these consonants).
4.6 **Done when:** Da Boss has reviewed the list of measures.

## Step 5. The variable inventory (everything that could differ in his mouth, folds and movement)
5.1 **Anatomy:** tube length and shape map, palate, teeth/incisor position, lips (incl. split-lip leak),
    tongue, larynx depth, nose (length, turbinates, port), head; each with a normal-bun value, a range and
    a cost for departing from normal.
5.2 **Tissue** per region (Step 3), **folds** (Step 2), **breath** (lung pressure).
5.3 **Articulation:** one shared target per sound; consonants made by their own articulator (m/p lips;
    n/t tip; ɕ blade; ɹ an open bunched r; final t a near-closure; tʰ tip seal + cords parting); open sounds
    may not touch; phrases start from his rest posture (lips shut, soft palate open, tongue up).
5.4 **Movement:** articulators with mass and muscle (target-approximation / task dynamics): speeds,
    stiffness, timing; transitions and coarticulation emerge instead of being interpolated.
5.5 **Limits:** biological ranges, design rules (no post-processing, one anatomy, no new biology without
    approval), what the engine can express vs listed gaps.
5.6 **Done when:** the inventory is written (with ranges and sources) and Da Boss has seen it.

## Step 6. The autonomous search (Da Boss's genetic-algorithm idea)
6.1 Evolutionary search (GA / CMA-ES) over the Step-5 variables, on our engine, judged by the Step-4 grid.
6.2 **Ranking that never trades one thing for another:** (1) how many grid cells are outside his bands,
    (2) the worst cell, (3) only then the average. **Ratchet:** a cell inside his band may not leave it.
6.3 **Conflicts are findings:** cells that cannot be satisfied together are reported as a missing mechanism
    (e.g. this week: purifying the first "n" via the nose erased the "r"), sent back to Step 3/5.
6.4 Staged: folds + vowels -> nasals -> r-sounds -> consonants -> whole phrase. Checkpoints saved to the repo;
    long runs in chunks (the container is reclaimed when idle).
6.5 **Guard against over-fitting** one 2.3 s clip: shared anatomy, biological priors, checks on sounds not
    used for tuning.
6.6 🎧 **Milestones (sparse):** only at the end of each stage in 6.4: a few of the best candidates; Da Boss
    picks; his picks steer the next stage. Autonomous in between.
6.7 **Done when:** every cell is inside his band (or its gap is explained) and Da Boss says it is him.

## Step 7. His way of talking (later, after the mouth and folds are right)
7.1 Pitch, loudness, timing and diction as HIS patterns, learned from the clip, not copied: his pitch levels
    (calm ~215 Hz, raised ~265, excited 330-390), plateaus with changes inside consonants, stress steps,
    final stops dissolving, breath and effort as loudness (old Step 5b), context (excited? out of breath?).
    What is still copied from his clip until then (Da Boss 2026-12-04: "so it's entirely from him"): his pitch
    track, each sound's start and end, the loudness contour (as the push of air through his folds) and the fitted
    movements between sounds. Not copied, kept: his recovered buzz (his own voice), and two fixed steps computed
    from his anatomy after the engine (his 3.9 cm head: lows wrap round it, highs beam forward; the fade above his
    mouth's first cross-wise resonance, 10-25 kHz, where a lengthwise-only tube stops being true).
7.2 Similar, not robotically identical: natural variation in how he says the same sound.
7.3 Text -> his idiolect (`VOICE_SPEC.md`) -> his movements -> sound. **Done when:** a new sentence he never
    said sounds like him without any per-utterance work.

## Step 8. New things in his voice
Words and phrases outside the clip; check them against the Step-4 grid's "him" qualities and Da Boss's ear.

## Step 10. Seeing him say it (later; Da Boss 12-15)
Da Boss is building a physical 3D model of Prince in a separate project. *"Whenever that's done, and whenever this is
done, maybe we can work on visualizing his mouth, and actually representing him saying it. But this comes first
obviously."*
- When both are ready: drive his model's mouth from the same movements that make his voice here (the evolved
  shapes per sound and the movements between them). Then what you see and what you hear come from one mouth.
- What exists now: `scripts/evolve/show_mouth.py` (his mouth's side view, the engine's tube and the spectrograms;
  still and slow film).

## Step 9. The room (later; Da Boss: "you could just make it so he constantly speaks in a room")
A fixed room as part of his world (his call whether and which); until then his output stays dry and the
room is only accounted for when comparing against his recording.

---

## Notes
- Size: his "ee" fit better at 0.75 than 0.80 in the old engine (tone error 4.5 vs 6.4 dB); head radius was
  3.9 cm in every fit vs 2.6 cm in the ledger. Both are now search variables (see Decided).
- Licence: the engine is GPL; fine for our use; if ever distributed, our engine changes are shared too.
