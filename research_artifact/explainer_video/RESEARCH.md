# RESEARCH — Learn2Design longform explainer

Gate 1 of the longform studio. Every claim the film makes has an ID (C##), a quoted
source line, and a label:

- **MEASURED**: a number from a retained run, an official leaderboard, or a local re-evaluation of the
  real problem function.
- **RULE**: a fact from the challenge rules or the dfbench documentation.
- **SCHEMATIC**: a drawn shape that explains an idea. It is not data.
- **STANDARD**: general optimization knowledge. It is not specific to this repo and is labelled as such on screen.

Repo sources were read remotely through the GitHub connector (`SebastianBoehler/Learn2Design-2026-research`,
branch `main`, read-only, nothing cloned). Local sources live in `/workspace/artifacts/`. "Tip `402217f3`" refers
to the r3diag retention used for the measured per-band curves.

Abbreviations for sources:

| Key | Source |
|---|---|
| README | repo `README.md` |
| OVW | repo `docs/dfbench_overview.md` |
| FAQ | repo `docs/dfbench/FAQ.md` |
| GEO | repo `technical_report/sections/problem_geometry.tex` |
| HAND | repo `docs/research/2026-10-07-handoff-geometry.md` |
| REV | repo `docs/research/2026-10-06-strategic-review.md` |
| FIND | repo `docs/research/2026-10-07-geometry-findings.md` |
| STARTS | repo `docs/research/2026-10-07-basin-starts.md` |
| STATUS | repo `STATUS.md` (copy: `research/STATUS.md.txt`) |
| EVOL | repo `docs/research/current-experiment-evolution.md` |
| GADE | repo `docs/research/review-20261003/gradient-de-diagnosis-20261006.md` |
| MEAS | repo `docs/explainer/concept-lab/MEASURED.md` |
| L3D | repo `technical_report/scripts/plot_loss_landscape_3d.py` |
| DEEP | local `learn2design-basin-deep-dive.md` + `learn2design-basin-deep-summary.json` |
| BAND | local `learn2design-band-basin-explain.md` |
| FEED | local `learn2design-feedback-2026-10-07.md` |
| PRIMER | local `gw-primer-20261007/gravitational-wave-detector-primer.md` |
| R3D | local `r3diag-cache/*.json` (retained 4 h / 30 min A100 replays, tip `402217f3`) |
| SIM | this folder, `sim/` — local CPU re-evaluation of the public problem function (see §9) |

---

## 1. The challenge (Chapter 1)

| ID | Claim in film | Label | Source quote |
|---|---|---|---|
| C01 | ~200 continuous parameters | RULE | README: "the task is to optimize roughly **200 continuous parameters**, such as laser powers, mirror reflectivities, grid distances" |
| C02 | You submit the algorithm, not a design | RULE | README: "Participants submit the algorithm itself, not only a final design." |
| C03 | 4 hours per topology, wall clock | RULE | README: "Time budget per topology: exactly 4 hours of wall-clock time after `objective.start_logging()`." |
| C04 | Score = mean over 10 hidden topologies, lower is better | RULE | README: "The arithmetic mean over the 10 recorded losses is your score. Lower is better." |
| C05 | The layout (topology) is fixed and hidden; only continuous knobs move | RULE | OVW: "You do not get to change the topology during optimization. You only optimize the continuous parameters attached to it" |
| C06 | Simulator: Differometor, differentiable, JAX | RULE | README: "the differentiable, JAX-based simulator **Differometor** … supports gradients and Hessians through automatic differentiation" |
| C07 | 3×3 grid, 21-character topology string | RULE | OVW: "For `size=3` … 9 interior + 12 boundary = 21 characters." |
| C08 | ~30,000 designs corpus | RULE | README: "a compact HDF5 dataset with 29,650 pure-broadband optimized setups" |
| C09 | Final deadline 15 Oct 2026 AoE | RULE | README timeline: "15.10.2026, AoE \| Final submission deadline" |

## 2. One design → one number (Chapter 2)

| ID | Claim | Label | Source quote |
|---|---|---|---|
| C10 | loss = mean over 50 log-spaced frequencies of log10(S/S_Voyager), plus a power penalty | RULE | REV: "Loss is `mean_f log10(S(f)/S_Voyager(f))` over 50 log-spaced frequencies plus a squashed power penalty" |
| C11 | Frequencies span 20 Hz – 5 kHz | RULE | BAND: "mean of log10(S(f)/S_Voyager(f)) over 50 log-spaced frequencies from 20 Hz to 5 kHz (plus a power penalty)" |
| C12 | 0 = Voyager level, negative = better than reference | RULE | FAQ: "Roughly, `0` means reference-level sensitivity, negative values mean better-than-reference sensitivity" |
| C13 | Feasibility limits: hard 3.5 MW, soft 2 kW, detector 10 mW | RULE | REV: "feasibility requires hard ≤3.5 MW, soft ≤2 kW and detector ≤10 mW" |
| C14 | Default penalty is squashed: max(v/t−1,0)/(1+max(v/t−1,0)) | RULE | OVW table: "`squashed_relu_penalty` (default) \| `max(v/t - 1, 0) / (1 + max(v/t - 1, 0))`" |
| C15 | Only feasible designs count | RULE | OVW: "For scoring, only the minimum loss among feasible setups in each run counts." |
| C16 | Example plateau run w1-c0-N ends at loss **0.4378** | MEASURED | R3D `w1-c0-N.json`: `best_feasible_loss = 0.43780350659741757` |
| C17 | +0.45 ≈ 2.8× noisier than Voyager | MEASURED/arith | BAND: "+0.45 → sensitivity ~2.8× worse than Voyager" (10^0.447 = 2.80) |
| C18 | The film draws a real per-frequency curve (50 points) | MEASURED | R3D `diagnostics.log10_ratio_by_frequency` (50 values) |
| C19 | Absolute S(f) and S_Voyager(f) shapes on screen are SCHEMATIC; the ratio is MEASURED | SCHEMATIC | Same honesty rule as the short film: retention stores only the ratio, not absolute curves |

## 3. From numbers to a landscape (Chapter 3)

| ID | Claim | Label | Source quote |
|---|---|---|---|
| C20 | Each point on a landscape = one simulator call | RULE | OVW: "`objective.value(params)` \| Forward pass → scalar loss." |
| C21 | One eval ≈ 500 ms on A100; batch of 8 ≈ 840 ms on H100 (~11 points/s) | MEASURED | OVW: "On an A100 a single evaluation takes roughly 500 ms"; REV: "≈840 ms per batch of 8, ≈11 points/s at best" |
| C22 | A 64×64 slice = 4,096 sims ≈ 6 min at 11 pts/s (≈2.6 % of the 4 h budget) | arithmetic on C21 | 4096 / 11 ≈ 372 s |
| C23 | There is **no learned latent space**. A landscape picture is a 2-D slice or projection of the ~200-D parameter space. | RULE + repo stance | GEO: "Our earlier architecture cases have 194 and 183 parameters; a two-axis picture cannot represent their full geometry." GEO: "We infer no convexity or physical basin boundaries from a projected picture." HAND (idea 7, *future*): "Design-space world model (after October 15): latent manifold of the corpus designs" — a latent model is only a post-deadline idea |
| C24 | The repo's own 3-D landscape figure is a schematic toy | SCHEMATIC | L3D: `"SCHEMATIC — EXP-052 tests orange and green, not purple"`; FEED: "`loss_landscape_3d_interactive.html` is an 'analytic toy'" |
| C25 | The only measured projection: PCA of 12 saved 192-D vectors keeps 49.04 % + 28.04 % of variance, 22.92 % discarded | MEASURED | MEAS: "The first two axes retain 49.04% and 28.04% of the saved-point variance; 22.92% is discarded." |
| C26 | Optimizers run in sigmoid ("unbounded") coordinates: θ = ℓ + (u−ℓ)·σ(z) | RULE | GEO: "In bounded coordinates θ=ℓ+(u−ℓ)⊙σ(z), the sigmoid Jacobian also changes conditioning and attenuates gradients near boundaries." |
| C27 | The cliff / flat nudges (Ch4 d2, d3) and the one-mirror tuning cut (Ch4 d2, right panel) are real local evaluations of the reproduced case-6 design (184 parameters). The 2-D terrains are NOT evaluated; they are schematic | MEASURED (SIM) for the nudges and the cut; SCHEMATIC for the terrains | §9, §9b (`sim/fam.jsonl`, `sim/cuts.jsonl`) |

## 4. Dimensions, bounds and walls (Chapter 4)

| ID | Claim | Label | Source quote |
|---|---|---|---|
| C30 | Parameter families and bounds | RULE | OVW bounds table: reflectivity [0,1]; tuning [−360,360]; mass [0.01,200]; length [0.1,4000]; power [0,200]; db [0,10]; angle [−360,360] |
| C31 | Count per family for the case-6 topology: reflectivity 50, tuning 50, mass 50, length 16, squeeze dB 7, squeeze angle 7, laser power 4 = 184 | MEASURED | R3D `w6-c5-N.json diagnostics.by_property.*.n`; reproduced in SIM `fam.log`: `Counter({'reflectivity': 50, 'tuning': 50, 'mass': 50, 'length': 16, 'db': 7, 'angle': 7, 'power': 4})` |
| C32 | Parameter count varies by topology: 174–207 | RULE/MEASURED | REV: "Parameters (174–207)" |
| C33 | Hessian at the case-6 endpoint: eigenvalues from −6.7e6 to 2.4e13; 108-dim tangent space; 2 negative directions | MEASURED | FIND table: "\| 6 \| −0.305 \| 108 \| 2 \| −6.7e6 … 2.4e13 \|" |
| C34 | About half the directions are flat to 1e-9 | MEASURED | FIND: "the landscape is so stiff (largest eigenvalues 1e7–1e13; about half the directions flat to 1e-9)" |
| C35 | Stiffest: reflectivities and tunings (high-finesse resonances); mass, squeeze level and angle are flat | MEASURED | FIND: "Stiffest coordinates are reflectivities and tunings … mass, squeezer level and angle are flat (dead)." |
| C36 | Near resonance the meaningful tuning step is the cavity linewidth, ~1e-3–1e-1° | MEASURED (repo analysis) | HAND: "near resonance the meaningful step is the cavity linewidth (~1e-3–1e-1°), far from it tens of degrees." |
| C37 | Sigmoid saturation freezes coordinates: a donor value at a bound gets \|z\|≈27.6, Adam's step ~1e-10 of the range | MEASURED (code analysis) | REV: "any donor coordinate at a bound gets \|z\|≈27.6, where Adam's step is ~1e-10 of the range: frozen for the whole run." |
| C38 | In the corpus's 200 best designs, 50–74 % of parameters sit at bounds | MEASURED | REV: "In the corpus's 200 best designs 50–74% of parameters sit at bounds." |
| C39 | Case-6 endpoint: fraction of each family at a bound, e.g. tunings 24 % lower + 34 % upper | MEASURED | R3D `by_property.tuning: at_lower 0.24, at_upper 0.34` |
| C40 | Power wall: N designs at 97–99.8 % of the 3.5 MW hard limit | MEASURED | REV: "Every N design sits at the 3.5 MW hard cavity-power limit (97–99.8%)" |
| C41 | Laser-scale cut: scaling all lasers ×0.25→×0.9 lowers loss on every retained design; ×1.1 is infeasible on all 13 | MEASURED | R3D `diagnostics.power_scale` (e.g. w1-c0-N: 0.25→0.672, 0.9→0.453, 1.1→0.828 `feasible: False`) |
| C42 | Squeezing ceiling: 10 dB → at most log10(√10) ≈ 0.5 | RULE + arithmetic | PRIMER: "On the log10 scale that's **log10(√10) ≈ 0.5 at most**"; OVW: `db` bounds `[0, 10]` |
| C43 | High-D intuition: random slices mostly see flat or wall directions; narrow valleys are invisible unless a slice is aligned with them | STANDARD | general optimization knowledge, illustrated with SIM slices |
| C44 | Gradient methods stall when curvature spans many orders of magnitude (ill-conditioning) | STANDARD + MEASURED | STANDARD condition-number argument; MEASURED via C33 and C55 |

## 5. Methods on the landscape (Chapter 5, centerpiece)

Reference point: **N** = the public rank-4 ParallelAdam recipe that every submission since 10 Sept was built on.
HAND: "N is the public rank-4 ParallelAdam (donor transplants from Differometor-30k, 1024-point screen, 16 Adam chains in sigmoid/logit coordinates); every submission since September 10 has been a variant of it."

| ID | Method | How it moves (film) | Result | Label | Source quote |
|---|---|---|---|---|---|
| C50 | Random search (organizer baseline) | scattered points, no memory | 4.8 ± 0.03 | MEASURED (organizer) | README baselines: "7. `RandomSearch` … 4.8 ± 0.03" |
| C51 | Plain Adam (organizer baseline) | one chain down the gradient | 1.1 ± 0.3; CMA-ES 4.1 ± 0.1; L-BFGS 2.9 ± 0.2 | MEASURED (organizer) | README: "1. `AdamGD` … 1.1 ± 0.3"; "6. `PyCMACMAES` … 4.1 ± 0.1"; "5. `LBFGSGD` … 2.9 ± 0.2" |
| C52 | Our Round 1 entry (Adam + archive resets, SUB-48) | Adam with resets | 0.885837, rank 31/43 | MEASURED (official) | EVOL: "SUB-48: Archive20 archive60 … evaluated-organizer-email-0.885837-rank-31-of-43" |
| C53 | N (ParallelAdam: donors + screen + 16 chains) | many chains from transplanted donor designs | R2 **0.178576, rank 10/60**; R3 0.179 (rank 17/67)* | MEASURED (official) | README: "Submission **213** scored **0.178576, rank 10/60** in Round 2." HAND: "Round 3: our N scored +0.179 (rank 17/67)." |
| C54 | L-BFGS-B polish from N's endpoint | precise local steps | gains 0.001–0.005 (Adam 0.000) | MEASURED | REV: "L-BFGS-B polish gained 0.001–0.005 on all four cases (Adam 0.000)." |
| C55 | HVP Newton-CG (curvature-scaled) | curvature-sized steps | 60-min phase-2 gains 0.000–0.016 vs Adam control 0.03–0.08; accepts ~1–1.6 % of steps | MEASURED | FIND §5: "no arm beats the control on its own phase-2 gain (control 0.03–0.08; geometry arms 0.000–0.016)"; "Newton and linewidth accept only ~1–1.6 % of steps" |
| C56 | Linewidth-aware steps | per-coordinate step radius from curvature | same as C55 (closed) | MEASURED | FIND §5 table (`linewidth` column) |
| C57 | Power-wall projection (`pwall`) | slide along the 3.5 MW wall | stalls (case 3 gain 0.000); case-6 lasers ×1.014 → −0.305→−0.303 | MEASURED | FIND: "`pwall` pinned to the limit stalls (case 3: gain 0.000)"; "pushing case 6's lasers to the limit (×1.014, ratio 0.995) gains nothing (−0.305 → −0.303)" |
| C58 | Exact Hessian | full curvature | ≈90 s per call ≈ 350 gradients — too expensive | MEASURED | HAND: "full Hessian ≈ 90 s (≈350 gradients)" |
| C59 | `loose` (unfreeze saturated coordinates) | lets frozen knobs move | +0.064 vs N (4/8 wins), scatter up to 0.24; case 6 loses its basin (−0.305 → ~+0.1) | MEASURED | REV table: "loose − N \| +0.064 \| 4/8"; HAND: "the variants scatter up to 0.24 and lose N's donor basin on case 6 (−0.305 → +0.1)" |
| C60 | `triangle` map (constant-slope tuning) | ~36° per step | +3.7 at 30 min (destroys resonances) | MEASURED | REV: "`triangle` fails because tunings then move ~36° per step"; table "+3.726" |
| C61 | Squeezing pinned at 10 dB (`sqz10`) | adds squeezed light | changes nothing beyond −0.02; angle oracle: zero angle sensitivity | MEASURED | REV: "`sqz10` … changed nothing beyond −0.02"; "every squeezer … has zero angle sensitivity" |
| C62 | `sqzloose` (squeeze + unfreeze) | — | +0.052 vs N (3/8) | MEASURED | REV: "sqzloose − N \| +0.052 \| 3/8" |
| C63 | One-move global scans (G1) | every single coordinate over its full range | best single move ≤ 0.0096 on all 8 cases | MEASURED | STATUS: "no single-coordinate global move or squeezer reroute gains more than 0.0096 on any of 8 cases" |
| C64 | Restart portfolio (4 × 1 h) | restart from scratch | mean −0.011 vs single 4 h N, 2/4 better — a wash | MEASURED | FIND §6: "Mean −0.011, 2/4 better; a basin lottery without a mean shift." |
| C65 | NLS structural search | flip/squeeze moves after N | 0.469 unchanged by 144 min | MEASURED | REV: "NLS 4-hour confirmation (case 9): 0.469 after phase 1, unchanged by 144 min of structural search" |
| C66 | GADE (gradient-assisted differential evolution) | population + gradient children | 2.03 / 1.43 / 3.17 vs matched N 0.40 / 0.41 / −0.03; ~84 % nonfinite gradients; two runs returned their best initial donor | MEASURED | GADE table; "Nonfinite gradient coordinates account for 2.84%/84.00%/83.53%"; "S2 and S3 return exactly their best initial donor" |
| C67 | PBS (physical block basin search) | block moves | 0.445 / 0.549, lose all 3 anchors | MEASURED | EVOL: "Selected W2L3/W2L4 endpoints 0.44493…/0.54947… lose all 3 respective anchors" |
| C68 | Donor-free layout lanes | random starts, fixed linear steps | 1.41–3.70 at 4 h | MEASURED | REV: "Codex layout lanes, 4 hours: 1.41–3.70 on cases 1/9." |
| C69 | Start-potential probe (newest) | 200 Adam steps from 128 + 128 candidate starts | best-of-both 0.330 mean vs N's own 16: 0.538 (N 4 h: 0.394) | MEASURED | STARTS: "Best of both pools after only 200 steps: mean 0.330 over the five cases, versus 0.538 for N's own selection and 0.394 for N's 4-hour A100 finals" |
| C70 | Uniform random starts are useless at that horizon (≥3.2) | MEASURED | STARTS: "Uniform random starts are useless at this horizon (best ≥ 3.2)." |
| C71 | Resonance-lock phase | maximise stored power before sensitivity | **proposed, not run** | — | HAND idea 5: "Resonance locking phase: maximize stored power … before sensitivity optimization" (no result in sources) |

Method paths drawn on the slice are **SCHEMATIC** (no per-step parameter vectors were saved: MEAS "EXP091 saved initial populations and final best vectors, not per-step vectors"; REV "runs don't save best parameter vectors" before r3diag). Method **scores** are MEASURED. Anytime curves of single runs (loss vs time) are MEASURED (R3D `curve`).

## 6. What we learned (Chapter 6)

| ID | Claim | Label | Source quote |
|---|---|---|---|
| C80 | Typical N mid-band (190 Hz–5 kHz) = +0.447 (n = 11); case-6 basin = −0.569; gap 1.016 | MEASURED | DEEP json: `"mid_n": 0.4467, "mid_c6": -0.569, "gap": 1.0158` |
| C81 | Band values plateau 0.277 / 0.420 / 0.478 / 0.416; case 6 0.315 / −0.149 / −0.591 / −0.564 | MEASURED | DEEP json `plateau_bands`, `case6_bands` |
| C82 | Gap > squeeze ceiling (0.5), so the gap is structural (which basin) | MEASURED + C42 | DEEP: "That gap is **twice the squeeze ceiling** (~0.5)" / FIND: "more than ideal 10 dB squeezing (−0.5) can give, so structure … must change" |
| C83 | Plateau designs reach 3.5 MW with ~100 W laser input; case 6 uses ~620 W | MEASURED | FIND: "Plateau designs reach the 3.5 MW hard limit with only ~100 W total laser input (case 1: 114 W; case 9: 100 W); the case-6 design uses ~620 W." |
| C84 | Anytime race (mean best at 15 / 30 / 60 min): winner −0.08 / −0.24 / −0.35; rank 2 +0.11 / +0.05 / −0.05; N +0.50 / +0.45 / +0.39 | MEASURED (official checkpoints) | REV: "Mean best at 15/30/60 min: winner −0.08/−0.24/−0.35, rank 2 +0.11/+0.05/−0.05, us +0.50/+0.45/+0.39." |
| C85 | Throughput is not the gap: rank 2 has our call signature | MEASURED | REV: "Rank 2 has exactly our call signature (8 points per logged call, 0.838 s/call vs our 0.829)." |
| C86 | Case-6 run anytime curve: +0.447 @5 min, +0.148 @15, −0.195 @60, −0.305 @240 | MEASURED | R3D `w6-c5-N.json at` |
| C87 | Round 3 top three −0.540 / −0.444 / −0.238 | MEASURED (official) | HAND: "Top three: −0.540, −0.444, −0.238." |
| C88 | N's seed repeats agree within 0.02 → reproducible local optimum | MEASURED | HAND: "N's seed repeats agree within 0.02" |
| C89 | "The gap is which basin the first ~15 minutes enter" | repo conclusion | FIND §7: "The gap is which basin the first ~15 minutes enter (winner −0.08 at 15 min vs N +0.50)." |

\*R3 rank 17/67 is sourced (HAND, BAND, DEEP). Whether to show it on screen is a user decision: see the NOTE in REVIEW.md.

## 7. The bet (Chapter 7)

| ID | Claim | Label | Source quote |
|---|---|---|---|
| C90 | Top-3 needs a mean of about −0.25, ~0.4 below N | MEASURED/derived | HAND: "Reaching the top three needs roughly −0.25 or better, i.e. ~0.4 below N." |
| C91 | Remaining levers: the start generator and multi-coordinate structural moves | repo conclusion | FIND §7: "Remaining levers: the start generator (what N screens and transplants) and multi-coordinate structural moves" |
| C92 | Kill rule for big ideas: not under ~+0.2 at 60 min | repo rule | HAND: "A new method that is not below ~+0.2 at 60 min on these cases is unlikely to reach the top three" |
| C93 | Running at time of writing: protected donor tournament (PT/PTC) and N-SH/N-SH2 four-hour tests; results not in | STATUS (no result claimed) | STATUS: "Launched p1 (2947279–302, 24 × 4 h) … s1/s2 (N-SH/N-SH2) still running." |
| C94 | The clean N package (submission 449) is the current scored entry | STATUS | STATUS: "Uploaded by the user as Codabench submission 449 … now the scored entry, superseding 366" |

## 8. Things the film must NOT say

- A "learned latent space" exists. It does not. The only latent-manifold idea is a post-deadline plan (C23).
- A method path is measured. Paths are schematic; scores and anytime curves are measured.
- Squeezing helped. The measured answer is that it didn't (C61, C63; FIND: "squeezing never helps, even in case 6").
- Results of the running p1 / s1 / s2 tests. Those are unknown.
- The repo's own 3-D figure is data. It is a toy (C24).

## 9. SIM — local re-evaluation of the real problem (this folder)

`sim/` holds a local venv with `dfbench==0.3.3` (differometor 0.0.5, JAX on CPU) running the public `UIFOProblem`. No cloud was used, and nothing ran on the cluster.

- The case-6 problem is rebuilt from the retained `topology_seed = 196619468` (topology `FGEGHAGDG-SDSSLLLSSSSL`) and gives `n_params = 184`.
- Evaluating the retained `best_bounded` gives **−0.30461951562** (the retained `best_feasible_loss` is −0.30461951241). That reproduces the measurement to 3e-9.
- One evaluation costs roughly 8–45 s on this shared 8-core CPU box, against ~0.5 s on an A100. That is why the slices are coarse.
- **No 2-D slice was simulated.** At 8–210 s per evaluation on this shared CPU, an 18 × 18 grid (324 calls) would have taken many hours. The 2-D terrains in Chapters 3, 5 and 7 are therefore **SCHEMATIC** (labelled on screen as "SCHEMATIC SLICE" / "SCHEMATIC MAP · MEASURED SCORES"). The measured landscape evidence is (a) the repo's r3diag laser-scale cuts (C41, Ch3 c2/c3 and Ch4 d7), (b) the family nudges in §9b (SIM-FAM) and (c) the one-mirror tuning cut in §9b (SIM-CUT).

### 9b. SIM results (local, case-6 reproduction, base loss −0.30461951562)

**SIM-FAM** (`sim/fam.py` → `sim/fam.jsonl`): every parameter of one family multiplied by (1 + 1e-6), everything else fixed. One `objective_function_aux` call per row.

| family nudge | loss | Δ vs base | feasible |
|---|---|---|---|
| base | -0.304620 | +0.00e+00 | True |
| rel1e-6:angle | -0.304620 | -1.03e-12 | True |
| rel1e-6:db | -0.304620 | -2.43e-12 | True |
| rel1e-6:length | -0.304619 | +3.04e-08 | True |
| rel1e-6:mass | -0.304620 | -4.24e-08 | True |
| rel1e-6:power | -0.304620 | -1.43e-07 | True |
| rel1e-6:reflectivity | +4.518853 | +4.82e+00 | True |
| rel1e-6:tuning | +0.823891 | +1.13e+00 | True |

Reading: reflectivity (+4.52) and tuning (+0.82) are cliffs; mass, length, power, squeeze dB and squeeze angle move the loss by ≤ 3e-8 (flats). Used on screen in Ch4 d2/d3.

**SIM-CUT** (`sim/cut_tuning.py` → `sim/cuts.jsonl`): ONE mirror's tuning (`mr12`, parameter index 15, base 359.99998°) lowered by δ; everything else fixed. `loss = sensitivity + penalty`.

| δ (deg) | loss | sensitivity part | power penalty | feasible |
|---|---|---|---|---|
| -1e-05 | +0.2230 | +0.2230 | 0.0000 | True |
| -3e-05 | +0.3067 | +0.3067 | 0.0000 | True |
| -0.0001 | +0.5869 | +0.3390 | 0.2479 | False |
| -0.0003 | +1.2013 | +0.3483 | 0.8530 | False |
| -0.001 | +1.3397 | +0.3552 | 0.9845 | False |
| -0.003 | +1.3661 | +0.3690 | 0.9970 | False |
| -0.01 | +1.0676 | +0.0694 | 0.9982 | False |
| -0.03 | +1.5263 | +0.5281 | 0.9982 | False |
| -0.1 | +1.4713 | +0.4731 | 0.9982 | False |
| -0.3 | +1.3583 | +0.3601 | 0.9982 | False |
| -1 | +1.2605 | +0.2631 | 0.9974 | False |
| -3 | +1.5580 | +0.5706 | 0.9874 | False |
| -10 | +1.4986 | +0.6348 | 0.8638 | False |
| -45 | +0.7573 | +0.7573 | 0.0000 | True |
| -90 | +1.0610 | +1.0610 | 0.0000 | True |

Reading: detuning a single mirror by 0.00001° already moves the loss from −0.305 to +0.223 (feasible). From 0.0001° to 10° the design violates a power limit (penalty ≈ 0.25–1.0). Shown as the right-hand panel of Ch4 d2 (dots = feasible, × = infeasible). This is a one-dimensional measured cut; it is not used to claim anything about the 2-D terrains, which stay SCHEMATIC.

Compute: each call took 6–213 s on the shared CPU box (logged `t`), with the full case-6 problem (184 parameters) in JAX x64.

## v2 additions (Oct 14) — sources for the new chapters

| ID | Claim on screen | Kind | Source |
|---|---|---|---|
| GW150914 | LIGO detected two black holes merging ~1.3 billion light-years away (14 Sep 2015); 4 km arms | STANDARD | Abbott et al., PRL 116, 061102 (2016): luminosity distance ≈ 410 Mpc ≈ 1.3 Gly |
| GW150914 | Arm change < 1/100 of a proton | STANDARD | peak strain ~1e-21 × 4 km ≈ 4e-18 m; proton diameter ≈ 1.7e-15 m → ≈ 1/400 |
| GWTC | "~90 events by 2021" | STANDARD | GWTC-3 (LVK, 2021): 90 candidates with p_astro > 0.5 |
| RANGE | Half the noise → 2× range → 8× volume | STANDARD | amplitude ∝ 1/distance; volume ∝ range³ |
| C13 C14 | 3.5 MW per-mirror power limit, penalty beyond | RULE | v1 claims C13/C14 (dfbench docs) |
| R3EVALS | 140,146 simulations in one 4 h run | MEASURED (official) | `competition_data/round3/leaderboard.csv`, `s_boehler` mean_evaluation_count 140145.6 |
| MATH | 10^200 designs vs ~10^80 atoms; 1 guess per ~10^195 | MATH | 10^200 / 1.4e5 ≈ 7e194 |
| AUTODIFF | All ~200 slopes for about one extra run | STANDARD | reverse-mode differentiation costs a small constant multiple of one forward evaluation |
| PHYS-EST | Best designs squeeze their own light, ~17 dB | ESTIMATE | `.journal/day-review-20261011/handoff-research/physics-limits.md` L111 (internal ponderomotive squeezing) |
| EST | Grid allows ~−0.75 … −0.95 | ESTIMATE | same file, L148 |
| MATH | Slope = change in loss / change in knob; the stacked slopes form the gradient, perpendicular to the contours; step = rate × slope | MATH | worked toys in `studio/descent_math.py` (1-D curve, 2-D quadratic bowl, 1-D parabola, narrow canyon); drawn, not campaign data |
| MATH-RAND | A random step in N dimensions lines up with downhill by ~1/√N (0.71 / 0.22 / 0.07 for N = 2 / 20 / 200); "about 1 in 14" | MATH | 30,000 seeded random unit vectors per N (`descent_math.ALIGN`); typical alignment = std of the cosine = 1/√N |
| GADE-NAN | ~84 % of counted update-gradient entries nonfinite; median 14 of 16 walkers unchanged after one hour (gradient-DE S2/S3) | MEASURED | `docs/research/review-20261003/gradient-de-diagnosis-20261006.md` (84.00 % / 83.53 %; median unchanged 14 / 13 of 16) |
| STD | Adam = momentum + per-knob step size; RL estimates the slope from sampled rewards; evolution selects among trial steps | STANDARD | general optimization background, no numbers on screen |

Shot noise ∝ 1/√P and radiation-pressure noise ∝ √P (chapter 5), the cavity resonance curve (chapter 6) and the
squeezing ellipse (chapter 7) are standard textbook shapes drawn in arbitrary units, not data.
