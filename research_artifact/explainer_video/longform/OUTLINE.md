# OUTLINE — Learn2Design longform (16:9, desktop)

Voice: Kokoro `bm_george` (British male, deeper), speed 0.95. Runtime is narration-driven: 304.5 s (5:04.5).
Every beat names its visual and its claim IDs from RESEARCH.md. Labels: MEASURED / RULE / SCHEMATIC / STANDARD.

Colour rule: SIGNAL orange appears only for values below Voyager (loss < 0) and for the deep valley / case 6. Walls, fences, gauges, brackets and highlights are PAPER or STONE.

Centerpiece: **Chapter 5, The methods** (the longest chapter). Every method we tested is placed on one schematic map with visible fences and the power wall. Each gets a **measured** ledger entry, and its path on the map is **schematic**.

Honest frame (repeated on screen in Ch3 and Ch5): the landscape is **a slice of a ~200-D parameter space, not a learned latent space**.


## Chapter 01 — The challenge  (0.0–25.6 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| a1 | 2.6–8.1 | Somewhere in a hidden layout of lasers and mirrors, there are about two hundred knobs. | UIFO 3×3 grid draws on (lasers, mirrors, beam splitters, one detector); ~200 tiny dial ticks scatter over components; counter "~200 knobs" [RULE C01] |
| a2 | 8.5–14.9 | Set them well, and a gravitational-wave detector gets quieter than the best human design. | a noise curve sinks; the part below the dashed Voyager line turns SIGNAL orange (orange = below Voyager only) [SCHEMATIC shape] |
| a3 | 15.3–21.3 | Our algorithm gets four hours on each of ten unseen layouts. Lower is better. | 10 layout tiles, each with a 4 h clock ring; "score = mean of 10 · lower is better" [RULE C03 C04] |
| a4 | 21.7–25.1 | We don't submit a detector. We submit the search. | headline: "We submit the search." [RULE C02] |

## Chapter 02 — One design, one number  (25.6–68.5 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| b1 | 27.9–35.6 | One setting of every knob goes in. Out comes a noise curve: how faint a ripple the detector can hear, at each pitch. | design (184 numbers as a strip of ticks) → Differometor box → noise curve S(f) and dashed Voyager S_V(f) [SCHEMATIC absolute shapes] |
| b2 | 36.0–40.9 | The score samples fifty pitches, from twenty hertz to five kilohertz. | 50 log-spaced sample dots snap onto the frequency axis 20 Hz – 5 kHz [RULE C10 C11] |
| b3 | 41.2–46.9 | At each, it divides our noise by Voyager's, the reference design, and takes the log. | stems drop from each dot; panel morphs into log10(S/S_V) per frequency — the measured w1-c0-N ratio curve [MEASURED C18] |
| b4 | 47.2–50.9 | Zero means Voyager. Below zero means quieter. | zero line labelled VOYAGER; region below zero tinted SIGNAL [RULE C12] |
| b5 | 51.3–56.1 | Average the fifty, add a penalty for excess light, and that's the loss. | 50 values collapse into the mean; formula typesets: loss = mean_f log10(S/S_V) + penalty [RULE C10 C14] |
| b6 | 56.4–62.7 | This run ends at plus zero point four four: almost three times noisier than Voyager. | count to +0.438; "≈ 2.8× noisier than Voyager" [MEASURED C16 C17] |
| b7 | 63.1–68.0 | One design in, one number out. That's all an optimizer ever sees. | design → simulator → one number; everything else fades [RULE C20] |

## Chapter 03 — From numbers to a landscape  (68.5–104.0 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| c1 | 70.8–76.3 | So where do landscapes come from? There's no hidden map, and no learned latent space. | headline: "No hidden map. No latent space." [repo stance C23] |
| c2 | 76.7–83.2 | Take one real design, and walk from it in one direction: all lasers up or down together. | measured laser-scale cut: x = all lasers ×0.25…×4, y = loss; 13 retained designs [MEASURED C41] |
| c3 | 83.5–86.3 | Each dot is one full simulation. | dots land one by one with a tick; counter "simulations: 117"; feasibility wall at ×1.0, hollow dots beyond [MEASURED C41] |
| c4 | 86.7–91.8 | Add a second direction, fill a grid, and stack the losses as height. Terrain. | perspective grid fills point by point; each point rises to its loss; ridge-lines connect into terrain [SCHEMATIC surface, built the way a real slice is built] |
| c5 | 92.1–96.3 | But only a slice: two directions, out of about two hundred. | camera pulls back: the slice is a sheet through a star of 184 axes, 2 highlighted [RULE C23 C31] |
| c6 | 96.7–103.5 | And costly: a sixty-four by sixty-four slice is four thousand simulations, for one picture. | cost meter: 64×64 = 4,096 sims · ≈6 min of 240 at ~11 sims/s (H100) [MEASURED C21, arithmetic C22] |

## Chapter 04 — Two hundred dimensions  (104.0–157.7 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| d1 | 106.3–115.0 | The knobs differ. Reflectivities, tunings, masses, lengths, lasers, squeezers: each on its own scale, inside its own fence. | 184 ticks grouped by family 50/50/50/16/7/7/4, each family with its bound range as a fence label [MEASURED C31, RULE C30] |
| d2 | 115.4–126.4 | Some directions are cliffs. Nudge every mirror's reflectivity by one part in a million, and the loss jumps from minus zero point three to plus four point five. | left: SIM family nudges, all reflectivities ×(1+1e-6) → −0.305 → +4.52; all tunings → +0.82. Right: measured 1-D cut, ONE mirror's tuning detuned by 1e-5° … 90° (log axis); feasible points as dots, over-power-limit points as × [MEASURED SIM-FAM, SIM-CUT] |
| d3 | 126.7–135.4 | Others are flat: the same nudge to every mass changes nothing. Curvature here spans more than twenty orders of magnitude. | masses/lengths/powers/squeezers: Δ < 10⁻⁶; eigen ruler 10⁻⁹ … 2.4×10¹³ [MEASURED SIM-FAM, C33 C34] |
| d4 | 135.7–138.3 | No single step size fits both. | narrow curved valley, a gradient path zig-zags across it [STANDARD C44] |
| d5 | 138.7–146.1 | Then the fences. Optimizers squash each knob through a sigmoid, so a knob pressed against its bound freezes. | sigmoid θ = ℓ+(u−ℓ)σ(z); a knob slides to |z|≈27.6, step ≈10⁻¹⁰ of range; lock icon [RULE C26, MEASURED-analysis C37] |
| d6 | 146.4–152.6 | And the power wall: three and a half megawatts per coated mirror. Our designs press right against it. | power wall: gauge 97–99.8 % of 3.5 MW [RULE C13, MEASURED C40] |
| d7 | 152.9–157.2 | Ten percent more laser, and every retained design breaks it. | laser-scale cut returns: ×1.1 column — 13/13 infeasible [MEASURED C41] |

## Chapter 05 — The methods  (157.7–231.3 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| e1 | 160.0–164.7 | So how did we search? Here is every method we tested, on one map. | THE MAP: schematic ridge-line terrain with fence posts at the bounds (labelled PARAMETER BOUND), a hatched power-wall curtain (labelled POWER WALL · 3.5 MW; infeasible side dashed), a wide plateau and a deep orange valley behind a ridge; ledger column on the right [SCHEMATIC map; ledger MEASURED] |
| e2 | 165.1–169.3 | Random search scatters points with no memory: four point eight. | random dots rain across the map (dots beyond the wall drawn as × = infeasible; none in the deep valley); ledger: Random 4.8 ± 0.03 [MEASURED organizer C50] |
| e3 | 169.6–173.9 | Plain Adam rolls downhill from one start: one point one. | one path rolls into the nearest dip; ledger: Adam 1.1 ± 0.3, our R1 entry 0.886 (rank 31/43) [MEASURED C51 C52] |
| e4 | 174.3–181.9 | Then N, the public rank-four recipe: borrowed designs, a thousand screened starts, sixteen Adam chains. | 16 donor starts drop onto the map; screen of 1,024 flashes; 16 chains descend [RULE/description C53] |
| e5 | 182.2–188.6 | It finds the nearest valley fast, and stays there. Round two: zero point one seven nine. | chains settle in the plateau; some hug fences with lock marks; ledger: N 0.179 (R2) · repeats ±0.02 [MEASURED C53 C88] |
| e6 | 189.0–195.8 | Polish it? Quasi-Newton gains thousandths. Newton steps with true curvature are rarely accepted. | micro-steps circle inside the plateau; ledger: L-BFGS-B −0.001…−0.005, Newton/linewidth gain 0.000–0.016 vs Adam control 0.03–0.08, ~1–1.6 % steps accepted [MEASURED C54 C55 C56] |
| e7 | 196.1–203.2 | Slide along the power wall: nothing. Pin the squeezers at ten decibels: the optimizer decouples them. | path slides along the curtain and stops; squeezer bracket “≤ 0.5” at the valley (PAPER, not orange); ledger: pwall 0.000, sqz10 ≥ −0.02 [MEASURED C57 C61] |
| e8 | 203.7–210.9 | So shake it instead. Unfreeze the stuck knobs, and outcomes scatter. Case six loses its deep valley. | fence-locked chains released, scatter; one leaves the orange valley; ledger: loose +0.064 vs N (4/8), case 6 −0.305 → +0.1 [MEASURED C59] |
| e9 | 211.2–216.7 | Force tunings into even steps, and the resonances die: plus three point seven. | fixed-length jumps bounce across ridges; ledger: triangle +3.7 @30 min [MEASURED C60] |
| e10 | 217.0–224.9 | Gradient-assisted evolution lost its gradients to invalid numbers. Restarts and structural moves: a wash. | population cloud, most points greyed ×; restart paths end in the same plateau; ledger: GADE 1.43–3.17, restarts −0.011, NLS 0 [MEASURED C64 C65 C66] |
| e11 | 225.3–230.8 | Every one of them moves the design locally. None changes the valley it's in. | all paths overlay; the deep valley stays untouched; caption "local moves, same valley" [MEASURED conclusion C63 C89] |

## Chapter 06 — What we learned  (231.3–275.1 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| f2 | 233.6–244.5 | Pitch by pitch, a typical N design sits on a plateau: plus zero point four five in the mid band. Case six digs to minus zero point five seven. | measured per-band curves: 11 plateau N curves vs the case-6 curve (orange below zero) [MEASURED C80 C81] |
| f3 | 244.9–251.9 | A factor of ten: twice the half-unit a perfect ten-decibel squeezer could give. Not polish: structure. | gap bracket 1.02 vs squeeze bracket 0.5 [MEASURED C80, RULE C42] |
| f4 | 252.2–259.0 | Plateau designs hit the power wall with a hundred watts of laser. The deep one uses six hundred. | two power bars: ~100 W vs ~620 W laser input, both reaching the 3.5 MW wall [MEASURED C83] |
| f5 | 259.5–267.8 | The race is decided early. At fifteen minutes the winner is already below zero. N is at plus zero point five. | race chart at 15/30/60 min: winner, rank 2, N [MEASURED C84] |
| f6 | 268.2–274.6 | Round two: rank ten of sixty. Round three, the same score: rank seventeen of sixty-seven. | round cards: R2 0.1786 · 10/60, R3 0.179 · 17/67 [MEASURED C53] (NOTE: user decides whether R3 stays) |

## Chapter 07 — The bet  (275.1–304.5 s)

| cue | t (s) | narration | picture |
|---|---|---|---|
| g1 | 277.4–281.9 | So the bet is the start: which valley the first fifteen minutes enter. | map returns; start region glows; "first 15 min" ring [repo conclusion C89 C91] |
| g2 | 282.2–287.1 | Our newest probe agrees: a wider pool of starts beats N's own choice. | horizontal start-probe bars (shorter is better): N's own 16 → 0.538, wider pool → 0.330 after 200 steps (N 4 h: 0.394) [MEASURED C69] |
| g3 | 287.5–291.9 | The top three need a mean of about minus zero point two five. | race chart target line −0.25; kill rule +0.2 at 60 min [C90 C92] |
| g4 | 292.3–296.2 | Final deadline: October fifteenth, anywhere on Earth. | date plate 15.10.2026 AoE [RULE C09] |
| g5 | 296.6–300.9 | Two hundred knobs. Four hours. Find the deep valley first. | end card [—] |

## Chapter cards

Cards are not generic: each one is an instrument plate. It has a large serif numeral, the title, and a thin-line motif that previews the chapter:
01 interferometer L · 02 a curve collapsing to one dot · 03 a dot grid · 04 an eigenvalue ruler 10⁻⁹…10¹³ · 05 seven diverging paths · 06 two band profiles · 07 a 15-minute arc.
Each card is 2.3 s, with a stinger.
