# Strategic review: where the gap to the top three comes from

**Correction (2026-12-11).** Round 3 checkpoint upper bounds and logged call intervals describe the released records. They cannot establish an exact early gap, equal private work, or that late refinement cannot matter. Matched S2fT reruns later measured a four-hour throughput effect. [Claim ledger A4 and C4–C5](../publications/preprint-202612/claim-ledger.md)

October 6, 2026. Independent review (Claude) of the challenge, the repository's
history and the official Round 3 data, with short Galvani diagnostics. Final
deadline: October 15 AoE. This document supersedes nothing frozen; it argues for
a change of direction.

## Bottom line

1. **The gap is about 0.4–0.7 in mean loss, not 0.02–0.1.** Round 3: rank 3 −0.238,
   rank 2 −0.444, rank 1 −0.540; our N +0.179 (rank 17). Every campaign since
   Sept 10 compared N against N-variants, where effects are ±0.02–0.10 and seed
   noise on one topology is ~0.10–0.15. That program could not find a 0.5 gain.
2. **Throughput is not the differentiator.** Rank 2 has exactly our call signature
   (8 points per logged call, 0.838 s/call vs our 0.829). The winner logs 8 points
   every ~61 s from a custom loop. Same compute class; the algorithm differs.
3. **The gap opens immediately.** Mean best at 15/30/60 min: winner −0.08/−0.24/−0.35,
   rank 2 +0.11/+0.05/−0.05, us +0.50/+0.45/+0.39. It is not a late-refinement or
   restart-policy problem. Rank 3 starts worse than us (+0.94 at 15 min) and then
   improves 0.64 after the first hour; we improve 0.21. N plateaus; others don't.
4. **N inherits a foreign design and freezes much of it.** Donors come from unrelated
   topologies (Hamming distance 7–11 of 21 characters). The transplant maps donor
   values to logit space with a 1e-12 clip, so any donor coordinate at a bound gets
   |z|≈27.6, where Adam's step is ~1e-10 of the range: frozen for the whole run. In
   the corpus's 200 best designs 50–74% of parameters sit at bounds. The winners also
   beat the best corpus entry (−0.40), so transplanting corpus designs has a ceiling.
5. **We never measured against the real bar, never inspected our designs, and never
   questioned the coordinate system.** Round 2/3 seeds and every competitor's
   per-case scores are public, but no method was ever replayed on them; runs don't
   save best parameter vectors; all ~120 experiments used sigmoid/logit coordinates.

## The challenge and its true bounds

Minimize the best feasible logged loss within 14,400 s after `start_logging()`,
averaged over 10 hidden size-3 UIFO topologies; one H100. Loss is
`mean_f log10(S(f)/S_Voyager(f))` over 50 log-spaced frequencies plus a squashed
power penalty; feasibility requires hard ≤3.5 MW, soft ≤2 kW and detector ≤10 mW.
Parameters (174–207): reflectivity [0,1], tuning [−360°,360°], mass [0.01,200] kg,
length [0.1,4000] m, laser power [0,200] W, squeezing [0,10] dB and angle.

Measured cost structure (official H100 scaling chart, size 3): value-and-grad costs
about the same as a value (≈840 ms per batch of 8, ≈11 points/s at best); exact
Hessians cost ≈90 s per call (≈350 gradients) and are not worth it. The simulator
hard-codes complex128 dense LU solves, so float32 is unavailable. Everyone runs at
~10 points/s; the lever is what gets evaluated.

The phase entering mirror reflections is `2·tuning·n·cos(α)`: mirror tunings are
180°-periodic, beamsplitter tunings are not. The squeezer phase is `2·angle`.

## What went wrong in the research process

- **Incumbent trap.** Reproducing the public rank-4 ParallelAdam was right in early
  September. Afterwards every new family had to beat that tuned incumbent in its
  first 4-hour panel. Immature implementations of new families (DE, PBS, GADE, F5,
  QN) lost and were read as evidence against the family. Only N-variants survived.
- **Wrong reference point and underpowered panels.** Decisions were "candidate − N"
  on 2–4 cases. The relevant scale is "distance to the top-3 per-case scores".
- **Process cost.** Preregistration, bitwise replay, hash retention and persona
  reviews made each iteration cost days. STATUS.md grew to ~950 lines of receipts.
- **Over-applied horizon doctrine.** "Short screens cannot reject 4-hour families" is
  right for small effects. A method that must gain 0.5 can be falsified at 30–60 min
  against published competitor checkpoints.
- **Over-generalized negatives.** QN423/424 (L-BFGS) ran in logit coordinates with
  16–35% of coordinates saturated (gradient attenuation 1e4–1e6). That is a
  coordinate failure, not evidence against curvature methods.

## Experiments started today (Galvani, short, A100-PCIE-40GB)

Harness: `lab/r3_replay/` replays retired Round 3 cases, saves the best design and
diagnoses it (saturation, squeezer 10 dB angle scan, laser power scaling,
per-frequency deficit). Jobs go through the tested Slurm controller.

- **Wave 1 (R3DIAG-001):** N vs `loose` (1e-4 clip) vs `triangle` (non-saturating
  reflecting map for tunings/angles) × Round 3 cases 1, 3, 5, 9 × 30 min.
  Question: does unfreezing coordinates change the early trajectory by ≥0.15?
- **Polish (next):** from each wave-1 design, 10 min of L-BFGS-B in normalized
  physical coordinates with exact box constraints vs N-style Adam from the identical
  start. Question: does a precise local solver give large systematic drops (a
  candidate for rank 2's uniform −0.27 between 120 and 180 min)?

Results: see the section appended below once retained.

## Recommended direction to October 15

Judge every method by its per-case distance to the published Round 3 top-3 at
15/30/60 min (A100 minutes ≈ 0.4–0.5 H100 minutes), then confirm the best one or two
with full 4-hour runs on all ten Round 3 cases before the final upload.

1. Days 1–2: diagnostics (above); decide whether coordinates, local solver or
   initialization is the dominant failure.
2. Days 2–5: build a two-phase method that is not N: structure exploration
   (on/off mirrors, laser/squeezer usage, tunings at resonance) with
   non-saturating coordinates, followed by bounded quasi-Newton refinement.
   Give it three or more 30–60 min iteration rounds before judging it.
3. Days 5–7: 4-hour confirmation on all ten Round 3 cases (≈40 GPU-hours, run 8–10
   in parallel), against published per-case finals.
4. Days 7–8: package, validate with the upstream validator, upload with approval.

## Cleanup recommendations

- Rewrite `STATUS.md` to one page: current submission, the bar, active jobs,
  decision queue. Move dated receipts to an archive file.
- Shrink `docs/agents/research-approach.md` to rules that change decisions: the
  competitor yardstick, two evidence tiers (fast exploration vs confirmation), and
  what a new family needs before it is judged.
- Make best parameter vectors part of every run result.
- Stop GADE (broken: ~84% nonfinite update gradients, all completed arms lost by
  1.0–2.8). Consider stopping MTB science arms (logit-coordinate L-BFGS on exposed
  cases versus N anchors answers an outdated question). Cancel the two stale
  `architecture-search` jobs stuck in `DependencyNeverSatisfied`. All need approval.
- Stop fictional-persona reviews; they generate hedging, not decisions.

## Results so far (October 6, ~20:00 Berlin, A100-PCIE-40GB, 30 min)

| Case | N | loose | triangle | Official N @30 (H100, UB) | Winner @30 (UB) |
|---:|---:|---:|---:|---:|---:|
| 1 | +0.438 | +0.446 | +3.726 | +0.490 | −0.157 |
| 3 | +0.386 | +0.431 | +3.693 | +0.449 | −0.187 |
| 5 | +0.411 | +0.413 | — | +0.463 | −0.189 |

- Unfreezing saturated coordinates (`loose`) changes nothing. `triangle` fails because
  tunings then move ~36° per step: N's sigmoid saturation accidentally protects
  donor resonances. The binding difficulty is per-coordinate scale.
- L-BFGS-B polish from N's case-1 design gains only 0.002 in 10 min: N's designs are
  at local optima. The gap is structural (which basin), not local refinement.
- Every N design sits at the 3.5 MW hard cavity-power limit (97–99.8%) and leaves
  squeezing unused; forcing 10 dB at any angle changes nothing (squeezers are not
  routed to the readout). Our ~+0.4–0.5 deficit to the reference matches one
  missing 10 dB squeezer (log10 √10 = 0.5).
- Running: `sqz10` (squeezing pinned at 10 dB, otherwise N) and `sqzloose` (plus
  unfrozen routing) on cases 1, 3, 5, 9; polish for cases 3, 5, 9.
  Fetch: `rsync -a mlcloud-galvani:/mnt/lustre/work/gehler/gfh527/learn2design/r3diag-20261006/tasks/ run_data/r3diag-20261006/results/`
  then `.venv/bin/python -m lab.r3_replay.summarize run_data/r3diag-20261006/results`.

## Completed diagnostics and the overnight NLS lane (22:00 Berlin)

Squeezing waves at 30 min (A100): `sqz10` (pinned 10 dB, otherwise N) changed
nothing beyond −0.02. `sqzloose` (pinned plus unfrozen routing) gave case 9
0.479 → 0.289 (20–60 Hz band +0.40 → −0.22), case 3 +0.10 worse, cases 1/5
unchanged. Squeezing pays on some topologies when the light paths can change;
my earlier "one missing 10 dB squeezer explains the deficit" was an overclaim.
L-BFGS-B polish gained 0.001–0.005 on all four cases (Adam 0.000).

Codex's four layout lanes (2945704–07) at ~25 min on case 1: 1.91–3.88, versus
N 0.44. They test donor-free starts; fixed linear step sizes for reflectivity and
uniform partial-mirror starts are the likely weaknesses.

NLS (job 2945747) tests structural search from good designs instead of random
ones. A no-move control child in each round separates structural gains from plain
continuation. Summaries: `tasks/l1-nls-lane/result.json` and `arms/*.json`.

## October 7 morning: 4-hour pairs and a correction

Same A100, same seeds, 4 h: N vs sqzloose — case 1 0.297/0.411, case 3 0.375/0.325,
case 5 0.402/0.122, case 9 0.407/0.297 (sqzloose 3/4 better, mean −0.08). New
cases 2/4/6/7 vs official H100 N: sqzloose better on 1/4. N on case 9 scored
−0.198 officially (H100) but 0.407 on A100 with the same seed: single runs can land
in very different basins.

Correction: a per-frequency angle-oracle (`lab/r3_replay/squeeze_oracle.py`) shows
every squeezer in the case-5 and case-9 sqzloose designs has zero angle sensitivity.
No squeezed light reaches the detector; those gains are not squeezing. The
high-frequency gain / low-frequency loss pattern is the power/bandwidth trade-off,
so unfreezing is the likely active ingredient. Pinned squeezing makes the optimizer
decouple squeezers (wrong-angle anti-squeezing is costly, and at zero coupling the
angle has no gradient). Running: `loose` 4 h on cases 1/3/5/9 (2946001/03/05/08)
and N A100 controls on 2/4/6/7 (2946002/04/06/07); restart-portfolio qualification
2946009 queued (`lab/nls/portfolio.py`).

## Direction: geometry of the design space (October 7)

The overnight runs say the binding problem is the metric of the design space, not
the optimizer family. Each parameter type lives on its own manifold with its own
natural scale:

- Mirror tunings: circles (period 180°, beamsplitters 180°/cos α), needing steps
  at cavity-linewidth scale (~1e-3–1e-1°) near resonance.
- Reflectivities: log-transmission scale (finesse ∝ 1/T); logit is natural.
- Mass, length, power: multiplicative (log) scales.
- Feasibility: a curved boundary surface; our designs sit on the 3.5 MW hard limit.

Evidence: N gets tuning scales only by accident (sigmoid saturation protects donor
resonances); the triangle map (constant 36° steps) destroyed resonances; Codex's
fixed linear steps cannot hold R=0.9999; unfreezing helps late in 4-hour runs.

Principled fix: let local curvature set each direction's step. The Fisher/Gauss-
Newton metric of the 50-point sensitivity curve is not legal in a submission (the
Objective exposes only scalar loss, gradient and aux; importing differometor is
forbidden). Legal route: Hessian-vector products of `obj.value_function()` inside
our own JAX loop (≈2–4 gradients each; a full Hessian costs ≈350), used in
Newton-CG / trust-region steps. Test after the seed-noise runs, on 4-hour Round 3
cases against same-hardware N.

Side artifact for the joint publication, after October 15: a design-space world
model (latent manifold of the corpus designs with a learned flow toward better
designs), mainly as an analysis of which structures distinguish good designs.

## October 7 review: all 4-hour runs (32 runs, raw hash-verified)

Raw: `run_data/r3diag-20261006/raw/` (1075 files, hashes match the cluster).
Analysis: `.venv/bin/python -m lab.r3_replay.review run_data/r3diag-20261006/raw`.

Across 8 Round 3 cases, same A100 class, seeds averaged within case:

| Comparison | Mean diff | Wins | Note |
|---|---:|---:|---|
| sqzloose − N | +0.052 | 3/8 | case 6 +0.36, case 7 +0.24, case 5 −0.17, case 9 −0.15 |
| loose − N | +0.064 | 4/8 | case 6 +0.42 |
| sqzloose − loose | −0.012 | 5/8 | |

- No variant beats N. The earlier "3 of 4 better, −0.08" came from four
  selected cases with one seed each; it does not hold on eight cases.
- N is highly reproducible on A100: second-seed finals differ by 0.010–0.021.
  sqzloose repeats differ by up to 0.24 (case 5: 0.122 vs 0.360). Unfreezing
  turns the outcome into a basin lottery: sometimes better, often worse.
- Case 6: N keeps a donor basin worth −0.305; both unfrozen variants lose it
  (+0.06/+0.12). Saturation protecting donor structure is sometimes N's key asset.
- N on A100 vs the official H100 run, same seed: no systematic offset (mean
  difference −0.012 and median −0.016 without case 9), but individual cases land in
  different basins: cases 2/4/7 differ by 0.11–0.15 in both directions and case 9
  by 0.60 (official −0.198, two A100 seeds ≈0.40). A100 runs make 87–95% of the
  official evaluations, so speed is a minor factor; trajectory chaos across
  hardware (and the organizers' unreleased repair) is the likely cause. Same-hardware
  comparisons remain valid; A100 numbers do not predict official per-case scores.
- NLS 4-hour confirmation (case 9): 0.469 after phase 1, unchanged by 144 min of
  structural search (moves accepted 1/366 squeeze, 13/296 flip, 2/149 control).
- Codex layout lanes, 4 hours: 1.41–3.70 on cases 1/9. Both families are closed.
- Nearly every run finds its best between 233 and 240 min; N gains only ~0.04 in
  the last two hours.

Implication: N sits in a reproducible local optimum; coordinate tweaks add variance
without moving the mean. Keep submission N366 unless a method beats same-hardware N
clearly. The design-space geometry direction (curvature via Hessian-vector products)
and the structural question of why top teams reach −0.5 remain open. Prediction for
the running N.4 portfolio: little or no gain, because N's seed variance is small.
