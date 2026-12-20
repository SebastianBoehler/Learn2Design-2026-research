# Search efficiency on Apple Silicon

All new searches ran on the local M4 Max using the released DIFO 0.3.1 Metal solver.
Every endpoint used the original 3×3 problem and 50 frequencies. The target was a
ten-layout mean feasible loss below [Feyer's reported −1.162](https://www.feyer.ai/news/lux).
Lower is better. The study retains the original arm length and power limits.
It uses the same ten released layouts and seed pairs as the [previous screen](2026-12-20-lux-matched.md).
All ten layouts are development cases. The new comparison measures short local
searches and uses earlier saved data for the long runs.

## Why the Mac reached useful scores sooner

The previous H100 runs included both uniform starts (b216) and library starts (b218).
Both advanced 192 trajectories for 2,000 evaluations each before cutting to 24.
The Mac hybrid used 256 cheap forward evaluations, advanced eight trajectories,
kept four after 128 evaluations per trajectory and two after 384. Its first cut
among the eight came after 1,280 evaluations versus 384,000 for b218.

| Metric across ten layouts | Earlier Mac hybrid | H100 uniform | H100 library |
|---|---:|---:|---:|
| Average evaluated designs/s | 171.0 | 154.9 | 162.5 |
| First recorded feasible result, mean s | 0.48 | 83.36 | 78.30 |
| First cut of optimised trajectories, mean s | 4.62 | 2,904.78 | 2,783.70 |
| Mean loss by 6,144 evaluations | −0.550 | +4.286 | +1.360 |
| Layout 5 evaluations to −0.8 | 1,548 | 569,358 | 399,748 |

[Per-layout timings](data/2026-12-20-metal-pools/speed.csv) count rows, including
the Mac's initial forward-only screen. The Mac counts a whole batch at completion.
The earlier runner logs the row within the batch and gives all rows the same timestamp.
The comparison uses 60 seconds on the Mac and 14,400 on H100 for throughput.
At 6,144 evaluations each old trajectory received only 32 queries. The Mac had
already given its finalists hundreds. The first-logged times include initialisation
inside each clock. Construction of the local solver and offline libraries is separate.

The older b218 profiles attribute 51.5% of wall time to objective evaluation,
44.9% to proposing steps and updating the optimiser on the host, and 78.7 seconds
on average to compilation. The H100 evaluated batches of 12 with
differometor_fast 0.1.0 and JAX. Metal runs optical solves on the GPU with
CPU residuals, chart operations and optimizer updates. At layout 5 the H100
actually completed more rows per second (187 vs 181). Evaluating different
pools and allocating very different numbers of queries explains why rankings
reverse at a short horizon. These logs provide no matched hardware test, no
thermal readings and no evidence that cooling explains the gap.

## How we changed the search

The initial bank is unchanged. The new method advances eight transfers from
the same 256 screened designs and retains the best feasible observation across
all cuts. If that loss is above −0.3 after 2,304 evaluations, it reopens the search.
This threshold was chosen after seeing the earlier failures. It fires on cases
2, 8 and 9. Two incumbents remain available while the new pool develops.

The replacement pool contains the best representative of each of 208 distinct
topology orbits from lib-v6, placed in four rotations each. Orientations are
screened by actual penalized loss. The best eight receive 128 queries each.
The best four receive 256 more, then compete with both incumbents for two places.
The extra screen and optimisation cost 832 + 1,024 + 1,024 = 2,880 evaluations.
The better of the two survivors continues after 384 further queries alongside
a projected restart, as in the earlier study.

Both libraries exclude the targets under rotations and reflections. The libraries
are related. The original 48-design harvest used starts from 48 of the 208
source orbits. Neither winning new transfer belongs to those 48. The result
uses existing offline investment, including 192 earlier A100-hours for the
48 designs. It is not a donor-free result.

## What improved in a minute

The [independent CPU scores](data/2026-12-20-metal-pools/scores.csv) give a
mean of **−0.8443 ± 0.0202** across ten layouts, compared with −0.5910 ± 0.1412 for
the previous hybrid. Uncertainty here is the sample standard error across layouts.
The paired difference was −0.2533 ± 0.1379. Five improved and five regressed.
The three affected cases changed from +0.0239 to −0.8140 on average. The seven
others changed from −0.8545 to −0.8573. This was an improvement in the worst
cases. It gives little evidence of deeper optima on already strong layouts.

| Layout | Previous hybrid | Adaptive | Winning ancestry |
|---|---:|---:|---|
| 2 | −0.0322 | −0.8542 | Second pool |
| 8 | +0.3273 | −0.8587 | Second pool |
| 9 | −0.2235 | −0.7292 | Original pool |
| All ten | −0.5910 | −0.8443 | Eight original, two new |

The previous experiment shared the original 256 starts. Both initial selection and
subsequent allocation changed. The new runs used the released wheel, while the
previous runs used the development version. Separate Mac workloads were active
during part of the series. These were consecutive runs with no dedicated hardware
isolation. The adaptive run averaged 9,049 evaluations per layout, against 10,258
in the previous experiment. We retain all ten results including regressions.

All ten [final designs](data/2026-12-20-metal-pools/endpoints.jsonl) passed the
unmodified dfbench 0.3.3 check in 64-bit precision, including a zero penalty and
the parameter box. Across the ten, peak powers reached 3,499,993.35 W, 1,999.9983 W
and 0.009935 W against 3.5 MW, 2 kW and 0.01 W. The longest spacing was 3,999.9992 m
or less. The largest absolute loss discrepancy between DIFO and dfbench was 0.000102
on case 2. These small margins say nothing about physical control tolerances.

The clock begins before reading the bank, after constructing the problem and solver.
Generation, compilation, screening, restarts and every accepted evaluation count.
A late batch cannot enter the record. Independent rescoring is outside the clock.
The [in-search mean](data/2026-12-20-metal-pools/curves.csv) first passed −0.5
in 15.75 s and −0.8 in 43.61 s per layout. The [first crossings](data/2026-12-20-metal-pools/hits.csv)
use the latest feasible observations from all ten solver traces, without interpolation.
The independent checks apply to endpoints. Averaging the ten individual crossing
times would answer a different question.

This mean at one minute is lower than the historical four-hour uniform mean of −0.812.
The stronger four-hour library mean of −0.978 remains lower by 0.134, and Lux by 0.318.
The best single case was −0.939. No per-layout Lux curve is assumed.

## Does replacement itself help?

In [matched controls](data/2026-12-20-metal-pools/control.csv) we used the same
eight transferred starts. On triggered layouts we reran the original pool without
the second screen. The exact sequences of improving losses, winner IDs and query
counts agreed through query 2,304. On the other seven the two policies are identical,
so their records are shared. The all-ten means below use DIFO's in-search scores.

| Evaluations | Continue the original pool | Reopen if above −0.3 |
|---|---:|---:|
| 5,184 | −0.5997 | −0.7044 |
| 6,144 | −0.6159 | −0.7866 |

At 6,144 evaluations replacement improved cases 2 and 8. On case 9 continuing
the incumbent was better. Its original pool already contained a late improver,
so a large cost of replacement was the delay to that trajectory. The new method
is a development result. The layout-dependent threshold needs an independent panel.

A retrospective rule gave the incumbents credit for sustained progress. Let
D1 and D2 be the positive improvements in the two most recent 256-query
intervals. Reopen if loss minus 4√(D1 D2) exceeds −0.3. That spared case 9 and
[replayed to −0.7971](data/2026-12-20-metal-pools/forecast.csv). Simply reopening
above zero gave the same decisions. This panel cannot identify the better rule.

## Does gradient geometry predict which search to keep?

I trained a predictor on the [previous donor-free panel](2026-12-20-donor-free-search.md).
Each of eight trajectories gets 128 queries. At each subsequent decision it can
receive 32 more, up to 512. The predictor finds the eight closest same-age
prefixes on other layouts after standardizing each feature. It estimates the
mean positive improvement over the best feasible loss available now, divided
by queries remaining to 512. A prefix with an infeasible endpoint contributes
zero improvement. A tie favors lower current penalized loss.

The history features are current penalized loss, two recent drops, feasibility
and acceptance rate. Geometry adds log trust radius, log gradient norm, median
cosine between gradients at the two ends of a trial, and log gradient change
per unit displacement. The simple trend rule uses the better of best feasible
loss and current penalized loss extrapolated by one more recent 64-query drop.
A fixed cut keeps two or four trajectories after 128, according to budget.

| Panel and budget | Fixed | Trend | History | History + geometry |
|---|---:|---:|---:|---:|
| [Development](data/2026-12-20-metal-pools/race.csv), 1,792 | 0.4102 | 0.3940 | 0.4002 | 0.3889 |
| Development, 2,560 | 0.3548 | 0.3605 | 0.3508 | 0.3476 |
| [New layouts](data/2026-12-20-metal-pools/held.csv), 1,792 | 0.4503 | **0.3540** | 0.4383 | 0.4526 |
| New layouts, 2,560 | 0.3875 | **0.3460** | 0.3539 | 0.3511 |

Development left each layout out in turn. We then froze the policy and trained
on all ten before applying it to ten new layouts (NumPy seed 2026122044).
We measured 40,960 Metal evaluations on the new panel. Each decision was
replayed on recorded trajectories. Masking the unused future reproduced every
allocation and score. This fixes the counterfactual trajectories and omits the
wall-clock cost of smaller batches. At 1,792 the trend beat the fixed cut seven
times, lost once and tied twice. At 2,560 it won three and tied seven.
Geometry failed the prespecified requirement to beat both alternatives at both
budgets. Current-best selection equalled the fixed cut here. These are short
prefixes on fresh designs, far from the endpoints of the library experiment.

## Can discrete changes find a deeper design?

In a [census of 68 designs](data/2026-12-20-metal-pools/census.csv) we counted
segments longer than 3 km carrying more than 3 MW. Both ends agreed on carrier
power. The average count was 3.0 on b218 and 2.2 on b216. Count and loss were
correlated among the 48 library designs (Pearson r ≈ −0.60), less so on b218
(r ≈ −0.26). Selecting a design for good performance already biases this comparison.

We [screened 256 edits of each type](data/2026-12-20-metal-pools/changes.csv)
on each of 40 saved states. One screen switched lengths or masses. The other
introduced a near-resonant mirror pair and adjusted laser powers on some trials.
The largest immediate improvement across the ten b218 endpoints was about 0.000010.
On six weaker states we compared a reset for 1,280 evaluations with 256 screens
plus 1,024 local evaluations. [Stock verification](data/2026-12-20-metal-pools/paired.csv)
covered these 18 results and the six triggered replacement controls. The first edit
family won two of six comparisons against reset and the second won three. Neither rescued the weak
transfers on cases 2 and 8 as effectively as changing the source pool.

## Which mechanisms remain worth testing?

| Mechanism and source | What it changes | Discriminating test |
|---|---|---|
| [Freeze-thaw](https://arxiv.org/abs/1406.3896) and [dynamic allocation](https://papers.neurips.cc/paper_files/paper/2022/hash/57b694fef23ae7b9308eb4d46342595d-Abstract-Conference.html) | Learn the value of continuing a trajectory | Beat the simple trend on new layouts while charging decisions. The first geometry predictor failed. |
| [Differentiable quality diversity](https://arxiv.org/abs/2106.03894) | Keep optically different candidates with similar loss | Compare equal numbers of evaluations with and without diversity in power flow and frequency response. A count of long arms alone is inadequate. |
| [Minima hopping](https://arxiv.org/abs/cond-mat/0402136) | Escape a basin with a controlled change in energy | Compare a curvature-scaled displacement with reset, paying for calibration. Measure the recovered loss. |
| [Hysteretic optimization](https://arxiv.org/abs/cond-mat/0109359) | Apply a temporary force to coordinates near a bound | Remove the force and compare with ordinary continuation. Only the original feasible loss counts. |
| [Constrained trust regions](https://proceedings.mlr.press/v130/eriksson21a.html) | Model where steps preserve feasibility | Compare paired moves at the same displacement and retain the original independent physical checks. |
| [Lux's coordinate study](https://www.feyer.ai/de/news/lux#cmp-moves) | Learn coupled directions from earlier designs | Compare diagonal and joint preconditioning with the same samples and tuning budget. Distinguish a local interaction from a better global search. |

These are adaptations and proposed controls. The original papers do not report
detector results for these variants. See the [Lux figure audit](2026-12-20-lux-figures.md)
for the P01 trials and the separate simulator comparison.

## Reproduction

Use the [runner](../../lab/valley_next/metal_match/README.md) with the seed pairs
in the scores file. The original timed runs used a small pilot wrapper. The reusable
runner reproduced every improving loss, query index and winner identifier on the
three affected cases through 6,144 evaluations. Runtime and batch counts can vary.
Local scripts, hashes, policies and raw traces are in
`run_data/metal-pools-20261220/`. The bank depends on locally archived source runs.
