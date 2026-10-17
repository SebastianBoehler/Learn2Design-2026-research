# Outline v2 — one long film (~18–20 min), voiced

Agreed on Oct 14 after the style frames (`concepts/style_frames.py`, frames A–G). Tone: a Fireship-style
narrator, 3Blue1Brown explanation, Apple-level restraint, academic honesty. The audience is a curious
newcomer. One joke per chapter at most, and it always lands on the concept. Style references: **A** cold open,
**B** colour-linked equation, **C** expectation vs reality, **D** keynote reveal, **E** paper-mode figure,
**F** honest joke with footnote, **G** magnifier.

New in v2: why gravitational waves matter, what the challenge is, interference, both noise sources and their
trade-off, cavities, squeezed light, 10²⁰⁰, gradients for free, and the library as recipes.

## Act I — Why anyone should care

| # | Chapter | The one idea | Visual / beat | Joke beat |
|---|---|---|---|---|
| 0 | Cold open (30 s) | The whole challenge in one breath | **A**: 200 knobs · 4 hours · 0 hints | "it's mirrors all the way down" |
| 1 | A ripple in space | Gravitational waves stretch space; LIGO heard one in 2015 from black holes ~1.3 billion light-years away; the stretch is ~1/10,000 of a proton over 4 km | Chirp, breathing grid, a ruler that keeps zooming | "the most expensive ruler ever built" |
| 2 | The challenge | NeurIPS Learn2Design asks: can an algorithm invent an instrument? We submit the *inventor*, not a detector: 10 hidden layouts, 4 h each, monthly leaderboard | Ten layout tiles, clocks, leaderboard silhouette | "we don't ship a detector, we ship a detector-inventor" |

## Act II — How a detector works

| # | Chapter | The one idea | Visual / beat | Joke beat |
|---|---|---|---|---|
| 3 | Waves that cancel | Two light waves in step add up; out of step they cancel. A stretched arm shifts the step, and light leaks to the detector | 3B1B wave addition and phasors, then the interferometer from them | — |
| 4 | Light comes in grains | Photons arrive at random, like rain on a tin roof: **shot noise**. More power means relatively less jitter (√N) | Photon dots landing, a histogram tightening | tin-roof rain |
| 5 | Light also pushes | Photons kick the mirrors: **radiation-pressure noise**, which grows with power. The two noises cross, so there is a sweet spot; the challenge's power wall (3.5 MW in a mirror) lives here | Two curves trading off, the sum with its minimum | "physics' version of 'you can't have it all'" |
| 6 | Cavities | Near-perfect mirrors bounce light hundreds of times: the arm acts much longer. Resonance is like pushing a swing at the right moment, and the tuning knobs decide *when* | Light bouncing, amplitude building, the swing analogy | — |
| 7 | Squeezed light | Quantum noise as a circle. Squeeze it into an ellipse: quieter one way, louder the other. Deep designs squeeze their own light with mirrors that move with it (~17 dB, estimate) | **B/G**: circle → ellipse, colour-linked axes | — |

## Act III — The search problem

| # | Chapter | The one idea | Visual / beat | Joke beat |
|---|---|---|---|---|
| 8 | A design is a list of numbers | ~200 knobs on a hidden 3×3 grid; Voyager is a proposed human-expert LIGO upgrade and the yardstick | Knobs on parts, the case-6 values scrolling | — |
| 9 | One number | Divide by Voyager, take the log (an earthquake-scale analogy), average, add the penalty: the loss, lower is better | **B** equation, measured w1-c0-N → +0.438 | — |
| 10 | 10²⁰⁰ | Ten settings per knob gives 10²⁰⁰ designs, against ~10⁸⁰ atoms in the universe. We get ~140,000 guesses in 4 h (R3: 140,146) | Counter racing past the atoms; one guess as a grain of sand | "one guess per 10¹⁹⁵ designs" |
| 11 | A landscape with walls | Settings and scores form a landscape; we see it in measured 2-D slices; limits are walls | Measured slice and walls (ch 5–6 of v1, condensed) | — |
| 12 | Gradients for free | A blindfolded optimizer feels one slope per knob (nudge, compare); stacked, they form one arrow; random directions are ~1/√N useful; the simulator gives all slopes for ~one extra run. Step size, momentum, cliffs, plateaus, and a measured case where the slope broke (84 % NaN) | Spotlight nudge, contour arrow, alignment histograms, learning-rate panels, canyon zigzag vs momentum, walker and slope arrows; **C** cliffs; **G** plateau magnifier; NaN bars | **C** expectation vs reality; "which way is down?" |

## Act IV — What we tried and learned

| # | Chapter | The one idea | Visual / beat | Joke beat |
|---|---|---|---|---|
| 13 | Better walkers | Every walker needs a direction: calculate it, try-and-keep, or estimate it (RL). Every walker we tried polished the basin it started in | Terrain + measured ledger (v1 ch 8, condensed) | "polishing the wrong hill" |
| 14 | The gap | Plateau +0.447 vs deep −0.569. Squeezing (ch 7) could give 0.5 at most: a different basin, not polish | Measured waterfall, gap bracket | — |
| 15 | Recipes for a new kitchen | The library: proven deep designs are recipes. Cook one in a new kitchen layout (transplant), taste-test many (audition), keep what works (lock); rotate the kitchen for free (×4) | **D** "One more thing": the library; recipe-card glyphs; measured ladder +0.886 → −0.372 | "same dish, different counter" |
| 16 | The first hour | The race is decided early: lock in <30 min → −0.37, after 60 min → −0.24; progress after the lock slows to ~0.05 per doubling | Official race + C2 re-run; **F** speedrun with footnote; **E** Figure 3 | **F** "please don't @ us" |
| 17 | Designs that travel | Lean, deep designs (≤4 lasers) lock on every layout; top 25 donors → 57 % of locks; they are compact sealed cavities (now explained by ch 6–7) | 1,834 transplants; concentration curve; sealed-cavity glyph | — |

## Act V — Where we stand

| # | Chapter | The one idea | Visual / beat |
|---|---|---|---|
| 18 | Where we stand, what's next | Official R3 rank 17 → library build would place 3rd (local re-run, footnoted); physics leaves room (−0.75 … −0.95, estimate); next lever: deeper starts | Board of 67, physics band, **E** methods card (data, panels, sources) as the closing plate |

## Production notes

- **Voice:** compare TTS engines on three lines (cold open, the equation, a joke) before locking the script timing.
- **Numbers:** each new physics number needs a source line in `RESEARCH.md` before it goes on screen: LIGO 2015 distance and strain, the 3.5 MW limit, R3 evaluation count, the squeezing estimate.
- **Memes:** drawn in the film's own style only; no third-party images.
- **Length:** Act I ~3 min, II ~5 min, III ~4 min, IV ~5 min, V ~1.5 min.
