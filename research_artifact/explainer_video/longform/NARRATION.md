# NARRATION — Learn2Design longform

Voice: Kokoro-82M `bm_george` (en-gb), speed 0.95. One voice throughout. Runtime 304.5 s (5:04.5).
45 cues, 650 words, 267.5 s of speech → **146 wpm while speaking** (128 wpm over the whole film). The `art.` column is the articulation rate (word onsets inside a phrase, pauses < 0.25 s excluded); it is naturally higher than the speaking rate.
Numbers are spoken naturally ("minus zero point three"); exact values are on screen. On-screen badge per cue shows MEASURED / RULE / SCHEMATIC / STANDARD / SIM / OFFICIAL.


## 01 — The challenge  (0.0–25.6 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| a1 | 2.60–8.10 | Somewhere in a hidden layout of lasers and mirrors, there are about two hundred knobs. | C01 C05 | CHALLENGE RULE · README / dfbench docs | 208 |
| a2 | 8.50–14.88 | Set them well, and a gravitational-wave detector gets quieter than the best human design. | C12 | SCHEMATIC · ILLUSTRATIVE | 162 |
| a3 | 15.33–21.26 | Our algorithm gets four hours on each of ten unseen layouts. Lower is better. | C03 C04 | CHALLENGE RULE · README / dfbench docs | 188 |
| a4 | 21.71–25.08 | We don't submit a detector. We submit the search. | C02 | CHALLENGE RULE · README / dfbench docs | 259 |

## 02 — One design, one number  (25.6–68.5 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| b1 | 27.88–35.64 | One setting of every knob goes in. Out comes a noise curve: how faint a ripple the detector can hear, at each pitch. | C06 | SCHEMATIC · ILLUSTRATIVE | 237 |
| b2 | 36.04–40.90 | The score samples fifty pitches, from twenty hertz to five kilohertz. | C10 C11 | CHALLENGE RULE · README / dfbench docs | 155 |
| b3 | 41.20–46.89 | At each, it divides our noise by Voyager's, the reference design, and takes the log. | C10 | MEASURED · r3diag @402217f3 | 240 |
| b4 | 47.19–50.91 | Zero means Voyager. Below zero means quieter. | C12 | MEASURED · r3diag @402217f3 | 190 |
| b5 | 51.31–56.13 | Average the fifty, add a penalty for excess light, and that's the loss. | C10 C14 | MEASURED · r3diag @402217f3 | 252 |
| b6 | 56.43–62.73 | This run ends at plus zero point four four: almost three times noisier than Voyager. | C16 C17 | MEASURED · r3diag @402217f3 | 143 |
| b7 | 63.13–68.04 | One design in, one number out. That's all an optimizer ever sees. | C20 | CHALLENGE RULE · README / dfbench docs | 213 |

## 03 — From numbers to a landscape  (68.5–104.0 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| c1 | 70.84–76.28 | So where do landscapes come from? There's no hidden map, and no learned latent space. | C23 | CHALLENGE RULE · README / dfbench docs | 209 |
| c2 | 76.68–83.23 | Take one real design, and walk from it in one direction: all lasers up or down together. | C41 | MEASURED · r3diag @402217f3 | 197 |
| c3 | 83.53–86.26 | Each dot is one full simulation. | C20 C41 | MEASURED · r3diag @402217f3 | 192 |
| c4 | 86.66–91.84 | Add a second direction, fill a grid, and stack the losses as height. Terrain. | C22 | SCHEMATIC SURFACE · built like a real slice | 217 |
| c5 | 92.14–96.27 | But only a slice: two directions, out of about two hundred. | C23 | SCHEMATIC SURFACE · built like a real slice | 214 |
| c6 | 96.67–103.49 | And costly: a sixty-four by sixty-four slice is four thousand simulations, for one picture. | C21 C22 | MEASURED · r3diag @402217f3 | 138 |

## 04 — Two hundred dimensions  (104.0–157.7 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| d1 | 106.29–114.99 | The knobs differ. Reflectivities, tunings, masses, lengths, lasers, squeezers: each on its own scale, inside its own fence. | C30 C31 | MEASURED · r3diag @402217f3 | 237 |
| d2 | 115.39–126.45 | Some directions are cliffs. Nudge every mirror's reflectivity by one part in a million, and the loss jumps from minus zero point three to plus four point five. | C27 SIM-FAM | MEASURED · local re-evaluation, case 6, 184 params | 166 |
| d3 | 126.75–135.35 | Others are flat: the same nudge to every mass changes nothing. Curvature here spans more than twenty orders of magnitude. | C27 SIM-FAM C33 C34 | MEASURED · Hessian probe, case 6 | 189 |
| d4 | 135.65–138.26 | No single step size fits both. | C44 | STANDARD OPTIMIZATION · NOT REPO-SPECIFIC | 163 |
| d5 | 138.71–146.10 | Then the fences. Optimizers squash each knob through a sigmoid, so a knob pressed against its bound freezes. | C26 C37 | CHALLENGE RULE · README / dfbench docs | 159 |
| d6 | 146.40–152.60 | And the power wall: three and a half megawatts per coated mirror. Our designs press right against it. | C13 C40 | MEASURED · r3diag @402217f3 | 200 |
| d7 | 152.90–157.16 | Ten percent more laser, and every retained design breaks it. | C41 | MEASURED · r3diag @402217f3 | 147 |

## 05 — The methods  (157.7–231.3 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| e1 | 159.96–164.70 | So how did we search? Here is every method we tested, on one map. | — | SCHEMATIC MAP · MEASURED SCORES | 238 |
| e2 | 165.10–169.33 | Random search scatters points with no memory: four point eight. | C50 | — | 179 |
| e3 | 169.63–173.92 | Plain Adam rolls downhill from one start: one point one. | C51 C52 | — | 183 |
| e4 | 174.32–181.85 | Then N, the public rank-four recipe: borrowed designs, a thousand screened starts, sixteen Adam chains. | C53 C08 | — | 167 |
| e5 | 182.16–188.55 | It finds the nearest valley fast, and stays there. Round two: zero point one seven nine. | C53 C88 | — | 181 |
| e6 | 189.00–195.80 | Polish it? Quasi-Newton gains thousandths. Newton steps with true curvature are rarely accepted. | C54 C55 | — | 189 |
| e7 | 196.10–203.23 | Slide along the power wall: nothing. Pin the squeezers at ten decibels: the optimizer decouples them. | C57 C61 | — | 202 |
| e8 | 203.68–210.85 | So shake it instead. Unfreeze the stuck knobs, and outcomes scatter. Case six loses its deep valley. | C59 | — | 197 |
| e9 | 211.15–216.68 | Force tunings into even steps, and the resonances die: plus three point seven. | C60 | — | 149 |
| e10 | 216.98–224.86 | Gradient-assisted evolution lost its gradients to invalid numbers. Restarts and structural moves: a wash. | C66 C64 C65 C67 | — | 130 |
| e11 | 225.31–230.81 | Every one of them moves the design locally. None changes the valley it's in. | C63 C89 | — | 208 |

## 06 — What we learned  (231.3–275.1 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| f2 | 233.61–244.46 | Pitch by pitch, a typical N design sits on a plateau: plus zero point four five in the mid band. Case six digs to minus zero point five seven. | C80 | MEASURED · r3diag @402217f3 | 168 |
| f3 | 244.86–251.92 | A factor of ten: twice the half-unit a perfect ten-decibel squeezer could give. Not polish: structure. | C80 C82 | MEASURED · r3diag @402217f3 | 236 |
| f4 | 252.22–259.00 | Plateau designs hit the power wall with a hundred watts of laser. The deep one uses six hundred. | C83 | MEASURED · repo campaigns (geometry, r3diag, starts) | 189 |
| f5 | 259.45–267.77 | The race is decided early. At fifteen minutes the winner is already below zero. N is at plus zero point five. | C84 | MEASURED · official leaderboard | 249 |
| f6 | 268.17–274.61 | Round two: rank ten of sixty. Round three, the same score: rank seventeen of sixty-seven. | C53 | MEASURED · official leaderboard | 268 |

## 07 — The bet  (275.1–304.5 s)

| cue | start–end (s) | text | claims | badge | art. wpm |
|---|---|---|---|---|---|
| g1 | 277.41–281.86 | So the bet is the start: which valley the first fifteen minutes enter. | C89 C91 | SCHEMATIC MAP · MEASURED SCORES | 232 |
| g2 | 282.16–287.11 | Our newest probe agrees: a wider pool of starts beats N's own choice. | C69 | MEASURED · repo campaigns (geometry, r3diag, starts) | 217 |
| g3 | 287.51–291.90 | The top three need a mean of about minus zero point two five. | C90 C92 | MEASURED · official leaderboard | 208 |
| g4 | 292.31–296.19 | Final deadline: October fifteenth, anywhere on Earth. | C09 | CHALLENGE RULE · README / dfbench docs | 138 |
| g5 | 296.64–300.88 | Two hundred knobs. Four hours. Find the deep valley first. | — | CHALLENGE RULE · README / dfbench docs | 220 |
