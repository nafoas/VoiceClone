# The fine details: Da Boss's deeper critique (12-31)

Status: **settled 12-31: the method is the mold** (*"I think we've found our method"*); its plan is
`docs/MOLD_PLAN.md` (proposed, not started). The windpipe test (end of `docs/ONE_MOUTH_BUILD.md`) is pinned. The
"direction proposed" at the end of this file came first and is superseded by the mold.

## What Da Boss said

> "my problem, very consistently, and especially recently, has basically been 'what is there sounds like him but it
> still sounds tonal/low definition'. I am wondering if we are barking up the wrong tree. Capturing how he *sounds*
> is difficult, sure, but we have basically achieved his manner of speaking, his tones, etc, like 5 times now. What is
> consistently wrong is simply the fine details- the warmness, the hum, the airiness, the richness- what makes it
> sound like you are actually experiencing this little bun talking. And a lot of those aren't things that I think
> brute forcing can achieve, since we are just looking at tones and levels"

The same verdict, over the whole project, in his words:
- "a very mumbled, buzzy outline. Sounds like dial up internet"
- "He doesn't sound like an organic being"
- "It's not a squeak. It's just tones. Like, the unsteadiness and breathiness just sounds like an extra layer of
  artificial sounds on top of the existing layer"
- "the only Uncanny thing about it is how perfectly regular it is"
- "it is starting to sound like... higher definition? ... slowly becoming less of a tone and more of an actual
  textured bnuy mouth sound"
- "It sounds rough and tonally, but... The tones are getting richer, more bnuy"
- "the bun mouth we're making shouldn't just mimic the sounds as a macro, but also all the individual little
  delicate bnuy mouth movements that go into each sound"

Each time he got better, something had got finer (movement within a sound, the real folds, a finer grain). Each time,
the same thing was left: tonal, too regular, low definition.

## Why the method cannot reach it as it stands

The game scores the loudness of each harmonic, frame by frame: the tonal skeleton, the part Da Boss says is already
him. What he names lives where the score does not look:

| What he hears | Where it lives | The physics that makes it | Scored now? |
|---|---|---|---|
| **Airiness** | between the harmonics (his voice is high, so they sit far apart) | breath through the folds, shaped by the same tube | no |
| **Airiness that belongs to him** | the breath's rise and fall within each cycle | the breath noise pulses with the folds' opening; noise that does not pulse sounds like "an extra layer on top" (his own words), and the ear blends it into a voice far better when it does | no |
| **Warmth** | inside each cycle: how softly the folds close, how fast the mouth's ringing dies after each pulse | the closure, the walls' and nose's damping; harmonic levels barely pin it, since a ringing too long sounds tonal and whistly | barely |
| **Warmth, again** | the source's tilt (warm against bright) | the folds' pulse | **fitted away**: in every tube fit the source was a free smooth curve, its level and tilt free, so the fits set his warmth to whatever made the tube fit |
| **Richness, aliveness** | from cycle to cycle; the tiny movements | the folds' irregularity, his push and his mouth moving | loosely (the unsteadiness statistics; matched on 1 of 5 sounds) |
| **The hum** | the low end | the nose's murmur, the walls, the windpipe | levels only |
| **"Actually experiencing him"** | partly the room and mic he was recorded through | his clip was recorded in a room; our renders are dry | (the room is measured and subtracted from his numbers) |

A search finds only what it is scored on. So a search on tones and levels cannot find these, however long it runs.
But none of them is beyond physics or measurement: each has a cause in his voice box, and each can be measured in his
clip, band by band and cycle by cycle.

## His second point: we are flying blind (12-31)

> "it is beyond the physics or measurement we are doing. Every single little part of the 'nannarmunis... peet teet
> tee' is not just very very unique to the little bun saying it, it is also very specific to measure. The warmth,
> the richness, the fact that it is a very little and unique mouth saying it, the diction, the sibilants- the way he
> holds the parts in his mouth. We are flying blind and just reverse engineering it, but multiple ways of holding
> your mouth can produce one good sound- it doesn't change the actual mouth if it is bad. And we have tried to get
> around it by brute forcing, but it still runs into the issue of us brute forcing only to the level of detail we
> set, and actually *him* is always 5 steps away."

Our own results bear him out:
- **A good sound from the wrong mouth.** The plain tube's ee fits put his resonances in the right places through
  missing physics (a tube with no near field rings 4-8 % high, and the fits used that). On the right tube the same
  shapes fell apart: iː 14 3109 → 4657.
- **Many ways of holding the mouth.** The same ɕ window puts its hiss source 2.9 cm from the folds on one grain and
  8.5 cm on the other (of 11.3), both near passing. Every sound passes alone with a mouth of its own; on one
  anatomy 7 of 11 fail. The same fold shape scored 1100-1300 depending on the path the search took.
- **Him, always a step finer.** Each grain passed exposes a failure at the next: the ɕ passes Step 6.5's bands
  (22.4) and fails the fine ones (79-81); the ee's needed 16 finer widths, then still a dip and peak no tube has.

So reverse-engineering from his one clip pins only what is scored, at the grain it is scored. Everything finer stays
free, and the search fills it however it likes.

## His third point: the mold, a one and done (12-31)

> "Instead of brute forcing it... do a one and done. Just, directly extract the mouth shape from the little bun
> making it... imagine his voice box, from the clip, whatever it is shaped like. We build a box, fill it with a
> silica gel, place his voice box in, take it out, and what we get is exactly the shape of what made it. We don't
> build the mouth, we just build the box and the gel. As in, we build both something that can take a huge number of
> mouth shapes, with an insane amount of possible specificity and finer detail, and we make the 'gel', the thing that
> measures every single possible minute detail, and produces a long, detailed, exhaustive list of exactly what
> physics is doing what, what is needed, etc. Once that is done, the direct mouth is left in the mold. We can chip
> away all the stuff around it that isn't needed (all the unneeded parts or processes, anything residual that could
> bog down the engine and make it way slower), such that what we get out is just what we put in, a little bun mouth."

Da Boss, on my first reply (which read the mold literally and proposed a scan of a real rabbit's head): *"The mold
metaphor was just one used for convenience. The 'Gel' in this instance is just a very very intricate measuring
algorithm of some sort."*

So the idea is **measure first, exhaustively, then build**:
- **The gel:** an intricate measuring algorithm that pulls his clip apart into its physical layers, each measured on
  its own, with its own error bars, before any mouth is fitted: the folds' pulse, cycle by cycle (how it closes, its
  tilt); the breath, and how it rises and falls within each cycle; the ringing after each pulse and how fast it dies;
  the resonances and how they move; the nose's hum; the room and mic. Its output: the exhaustive list of what
  physics is doing what, and what is needed.
- **The box:** a model able to take any of it, at any detail.
- **Then chip away:** keep only what the list says is needed.

Discussion so far (not a plan; Da Boss is still shaping it):
- **Why it answers his critique:** it measures the fine details themselves, and it separates the folds' sound from
  the tube's, so the two can no longer trade (the warmth can no longer be fitted away by a free source curve).
- **Its limits, honestly:**
  - The tube's shape read from its resonances is still many-to-one. But that is the part he says is already right;
    the fine details live mostly in the source and the damping, which this kind of measurement pins far more
    tightly.
  - His voice makes some textbook measuring methods hard: it is high (harmonics far apart), his folds are open
    83-100 % of each cycle (little clean closed phase to read the ringing from), and the clip is short, through a
    room and a codec. So the gel must first be proven on fake recordings whose answer we know (as Step 7 did).
  - The search does not vanish; it shrinks to fitting each part to its own measurement.
- A scan of a real rabbit's head (not Prince) stays a side option for the anatomy.

Da Boss, on that: *"keep my metaphor in mind somewhat. We aren't just measuring and seeing, since that falls back to
what we were doing before. We are doing a one and done- it just directly molds his vocal cords."*

So the gel does not hand over a list to fit: **his clip goes in once, and the mouth comes out.** The closest real
method is a learned inverse (simulation-based inference):
- **The box:** a simulator of his voice box, tube and head that can take a huge range of shapes and settings, at
  fine detail.
- **Making the gel:** the box makes a huge number of sounds from random mouths, and a measuring algorithm learns from
  all of them which details of a sound reveal which details of a mouth. It learns from the whole sound, not from
  features we picked, so it is not held to the level of detail we set.
- **Pouring him in:** his clip goes in once, through his room, mic and codec, and out comes the mouth, his folds
  included. No search on his clip.
- **It says how sure it is:** if several mouths fit, it returns all of them and where they differ. That is the
  mold's true shape (what his clip holds); more clips of him would sharpen it.
- **Chipping away:** parts of the box the mold never needed are removed.
- The gel is a measuring tool only, like the gold rebuild; it is never in the output. His voice still comes only
  from the mouth's physics.

Its limits, honestly:
- The gel can only mold what the box can hold: missing physics in the box gives a wrong mold, so the box must be
  complete first.
- It needs a very large number of the box's sounds (tens of thousands at least). At 30 s to minutes each on this
  machine's 4 cores, that is days to weeks, or a faster box for the gel's training.
- It must be proven on fake buns first: a fake clip from a known mouth goes in, and the known mouth must come out.

## The direction proposed (not approved; awaiting Da Boss's additions)

1. **Stop refining the skeleton.** It already sounds like him.
2. **Turn his ear's complaint into numbers first.** His clip against our best render, side by side, on each fine
   detail above: the noise between the harmonics by band; how it pulses within each cycle; the ringing's decay after
   each pulse; the cycle-to-cycle variation; the low end.
3. **For each, the furthest off first:** does the engine have the physics that makes it? If not, build it; if so,
   find what sets it.
4. **The room, as a check only:** a render played through the room we measured, to learn how much of "being there"
   is the room. Never the product.
5. Then fix them physically, and listen.
