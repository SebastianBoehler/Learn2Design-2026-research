# Donor-free search and when to continue a lane

Local study, December 20, 2026. A lane is one optimizer trajectory. Lower feasible broadband
loss is better. All comparisons use a 3×3 detector and the usual power limits. Free length
ceilings stay at 4 km except in the final expansion. There are two separate panels of ten
layouts, the released Round 4 cases and ten newly generated topologies. The case numbers
in the two panels do not refer to the same layouts.

## Starting without a library

Changing the initial optics helped more than changing the allocation rule. The
[60 winners](data/2026-12-20-donor-free/physics.csv) all passed stock dfbench power and
parameter checks at 50 frequencies. The largest absolute difference from Metal was 1.03 × 10⁻⁷.
Each cell below averages the best feasible loss per layout. Each method used four starts
for 256 queries each and two survivors for another 512 each, or 2,048 evaluations per layout.

| Initialization | All ten released | Cases 4–10 | Feasible starts at 256 out of 40 |
|---|---:|---:|---:|
| Uniform | 0.7802 | 0.8495 | 39 |
| Previous structured | 0.5119 | 0.5769 | 36 |
| Mirror tuning within 0.005° | 0.3273 | 0.3152 | 31 |
| Tuning scaled with transmission | 0.3058 | 0.3032 | 27 |
| Scaled tuning and mixed masses | **0.1698** | **0.2252** | 26 |
| Scaled tuning and flipped reflectivities | 0.3635 | 0.3503 | 27 |

The mixed recipe beat uniform on 10/10 and previous structured on 8/10. After the three pilot
layouts I kept the six recipes fixed. On cases 4–10, mixed minus previous structured averaged
−0.352 ± 0.142 standard error over seven pairs, with five wins. Leaving out the largest win
still gives −0.258. The additional effect of mixing masses is uncertain. Against scaled tuning
alone it averaged −0.078 ± 0.079 with four wins. Only one random draw per case was tested.
The released cases were already known from earlier development.

I started with the [structured sampler](2026-12-20-grid-search.md#choosing-lanes-without-donors).
For each mirror I multiplied the tuning in degrees by (1 − R) × 180 / (8π), where R is its
power reflectivity. This approximates a narrower useful tuning range for highly reflective
mirrors. It does not measure coupled cavity linewidths. In the mixed arm each suspended mass
had a 20% chance of receiving a log-uniform draw from 10⁻¹·⁹⁵ to 10⁻⁰·⁵ kg. The routing variant
instead flipped R to 1 − R on 35% of interior mirrors in expectation. Extra draws restart the
initial random stream, so the masks may correlate with other starting coordinates.

## Moving along a valley

I used the [VALLEY-inspired optimizer](../../lab/valley/README.md) with a fresh eigendecomposition
of its symmetric rank-one (SR1) curvature estimate. The low-curvature subspace contains the half
of its eigenvectors with smallest absolute eigenvalues. The estimate uses the optimizer state at
the cut. The displacement starts at the best feasible point, which may differ from the current point.

I regenerated three [previously screened donor-free starts](2026-12-20-grid-search.md#choosing-lanes-without-donors)
per released case from their initial coordinates with new optimizer streams. Two were structured
and one uniform. After 512 calls each, I gave every fork 512 more and retained the better of
parent and child. Within each fork group the perturbed restarts share a fresh random stream.
The comparison is conditional on the screened starts. Their earlier selection cost is additional.

| Intervention | Mean over 30 parents | Mean best of three per layout |
|---|---:|---:|
| Continue unchanged | 0.4843 | 0.3597 |
| Reset optimizer at best point | **0.4481** | 0.3413 |
| Random direction, radius 0.1 | 0.4507 | 0.3631 |
| Same random direction projected and normalized, radius 0.1 | 0.4539 | 0.3522 |
| Projected negative gradient, radius 0.1 | 0.4627 | 0.3377 |
| Redraw four mass coordinates | 0.4661 | 0.3491 |
| Calibrated random direction | 0.4495 | **0.3307** |
| Calibrated projected random direction | 0.4590 | 0.3475 |
| Calibrated projected negative gradient | 0.4752 | 0.3590 |

Reset beat continuation for 23/30 parents. The difference was −0.0362 ± 0.0182 standard
error across ten layout means. Reset changes the trust radius, curvature, random stream and
possibly the exact point. Only two parents improved by less than 0.02 in the final 128 calls,
so the screen says little about fully stalled trajectories.

At radius 0.1 the median absolute first change in penalized loss was 2.668 for random motion
and 0.0000198 for its projection. All 30 projections stayed feasible and within 0.02, versus
zero random moves. This is a local measure of sensitivity. It did not predict final depth.

For the calibrated variants I paid six objective calls and 506 local queries. I took the largest
feasible displacement no worse than the parent by more than 0.02. The random radii ran from
10⁻⁶ to 0.1 by decades and the projected radii were 0.1, 0.3, 1, 3, 10 and 30. The respective
median choices were 0.0001, 1 and 0.3. All feasible probes counted toward the best score.
I chose this calibration after the first four layouts. See the [matched branches](data/2026-12-20-donor-free/forks.csv),
[radius sweep](data/2026-12-20-donor-free/radius.csv) and [calibration](data/2026-12-20-donor-free/adaptive.csv).

## Deciding which lanes continue

On the released layouts I replayed the 12 survivors of the six initializers. The common first
stage cost 24 × 256 calls. After 128 more per survivor the fixed policy kept the lowest feasible
losses. The adaptive policies allocated blocks of 32 calls, capped at 768 per lane, with access
only to observed prefixes. Every policy retains all previously seen feasible scores.

| Total calls per layout | Fixed cut | Last 64 calls of progress | Two windows | Equal allocation |
|---|---:|---:|---:|---:|
| [8,448](data/2026-12-20-donor-free/tight.csv), enough to finish two | 0.1534 | 0.1312 | 0.1301 | 0.2406 |
| [9,984](data/2026-12-20-donor-free/replay.csv), enough to finish six | 0.1197 | 0.1197 | 0.1197 | 0.1883 |

The two-window rule subtracts the geometric mean of the last two nonnegative 64-call drops
from current penalized loss, then takes the lower of this forecast and best feasible loss.
At the tighter budget it recovered 7/10 full-panel winners versus 5/10 for the fixed cut.
It won three, tied six and lost one. Capping the one-window forecast using the product of
trust radius, gradient norm and acceptance rate gave the same final scores as one window.
These replays compare scheduling on recorded trajectories. They cannot capture arithmetic
changes when a different set of lanes runs together.

### Paid probes on ten newly sampled topologies

I drew ten fresh seeds with NumPy generator seed 2026122013. Each layout received two
independent starts from each of the four new recipes. The two controls below use the same
128-call prefixes. Comparisons stay within each test because the batch shape changes after
selection. The 1,792-call budget and the direct probe rule were fixed before reading scores.

For the [live test](data/2026-12-20-donor-free/live.csv), I measured the objective and gradient
at one, three and ten times the current trust radius along a downhill direction. I tested
the single eigenvector closest to zero curvature and the negative gradient projected into
the low-curvature half. Each lane moved only if its best feasible probe improved its previous
best. The optimizer kept its curvature estimate. Then the best two lanes each got 372 more
calls. The fixed control spent the 24 saved probes on 12 additional ordinary queries per finalist.
The same prefixes and unperturbed trajectories match exactly within the paired live experiment.

| Decision at 128 | Mean loss | Lanes improved by probes out of 80 | Improved lanes selected | Layout wins vs fixed |
|---|---:|---:|---:|---:|
| Fixed cut | 0.39415 | — | — | — |
| Single eigenvector | 0.39456 | 14 | 4 | 1/10 |
| Projected gradient | 0.39108 | 13 | 1 | 1/10 |

**Neither probe changed the selected pair on any layout.** The projected probe helped one
survivor enough to offset nine small losses. Its paired difference was −0.00307, with a
95% bootstrap interval of [−0.01072, +0.00093] from 20,000 resamples of layouts.
The single eigenvector gave +0.00041 [−0.00086, +0.00132]. The probes tested a way to
improve individual trajectories. They supplied no selection advantage at this cut.

### Scheduling without extra probes

I also recorded all eight starts to 512 calls and [replayed](data/2026-12-20-donor-free/decisions.csv)
a 32-call scheduler. Starting at call 128, it compares current penalized loss minus an estimated
gain with best feasible loss and uses the lower value. Only lanes below 512 remain eligible.
The scalar forecast uses the last 64 calls of actual loss reduction. For each accepted step p,
the directional version measures how much downhill slope remains along p after stepping.
It clips (g_after · p)/(g_before · p) to [0,1] for a downhill step. The angle version uses
(1 + cosine)/2 instead. Weight these fractions by positive realized drops and multiply the
scalar forecast by 0.5 plus the weighted mean. This gives a 32–96 call forecast.

| Method | 1,792 calls, two can finish | 2,560 calls, four can finish |
|---|---:|---:|
| Fixed cut | 0.41019 | **0.35483** |
| One preselected random lane plus best remaining | 0.40496 | 0.39521 |
| Recent progress | 0.39400 | 0.36046 |
| Progress scaled by directional slopes | **0.39387** | 0.36836 |
| Progress scaled by gradient angle | 0.41494 | 0.36836 |
| [Two consecutive windows](data/2026-12-20-donor-free/patient.csv) | 0.41473 | 0.36836 |

At the smaller budget, directional slopes changed the final score on just one layout relative
to recent progress. Against fixed selection they won two, tied four and lost four. Removing
the largest win reverses the mean advantage. With four finishers the fixed cut won on mean.
The two-window replay, added after inspecting the first two layouts, did not repeat the
improvement on the released panel. I would keep a fixed cut as the default.

Two exploratory checks tested the value of preserving alternatives. At 1,792 calls the second
ranked lane never beat the leader by 512, yet the overall winner came from rank 4 or worse
five times. [Keeping the leader and choosing the challenger](data/2026-12-20-donor-free/hedge.csv)
by time to close the gap gave the same ten scores as the fixed cut. Integrating downhill
directional derivatives along accepted steps did not change that result. Averaging over all
seven possible challengers improved the mean to 0.39888. This [random-slot check](data/2026-12-20-donor-free/reserve.csv)
went the other way on the older structured starts and with four slots here.

The first 128 queries matched exactly across the live and replay experiments. Continuing in
batches of six then two versus eight produced different traces on four [control layouts](data/2026-12-20-donor-free/controls.csv).
The largest endpoint difference was 0.112. The active batch width and native worker setting
both changed. I verified the replay choices again with unread suffixes masked. All 30 live
winners and 46 distinct endpoints of the main and two-window replays passed box and power
checks on native DIFO CPU, with loss differences below 2 × 10⁻¹⁶. That check shares model
code. Stock dfbench checked the released-panel initialization and deep-design results separately.

## The cost of cutting a recovering branch

I tried larger displacements on two selected layouts. On released case 2 I continued the mixed
winner. On case 4 I used the best 4 km branch from the earlier donor-free 4,096-call extension.
I ran 384 queries to fit curvature on each, then gave eight branches 2,048 calls each.
The [branch table](data/2026-12-20-donor-free/deep.csv) includes the raw score and the retained
parent when the branch lost. The [curves](data/2026-12-20-donor-free/curves.csv) use raw scores.

| Layout | Parent | Reset | Projected gradient, radius 10 | First call beating parent |
|---|---:|---:|---:|---:|
| Released 2 | −0.42680 | −0.54028 | **−0.77215** | 401 |
| Released 4 | 0.13270 | **0.10882** | 0.24863 | Never |

Both large moves ranked seventh of eight at call 384. On case 2 the move started at +2.617
and beat the final reset score only at call 581. In hindsight, extrapolating one more 128-call
drop at 384 ranks the case 2 move first and the case 4 reset first. That checkpoint was chosen
after observing both trajectories. It motivates testing a recovery window, with no evidence
yet for a universal cutoff. Stock dfbench verified all 16 retained designs at 50 frequencies.

## Extending the donor-free case 2 design

I reopened both the large move and reset endpoints. For each I kept one 4 km control and
six 40 km branches. Only initial lengths above 3 km were multiplied by 1, 1.5, 2, 3, 6 or 9.
All coordinates remained adjustable for 2,048 calls. I then took the three lowest losses
at 200 frequencies and optimized each for 1,024 further queries directly at that resolution.
The final selection used 200 frequencies. The 1,000 and 4,000 grids were checks only.

| Ancestry and search | 50 | 200 | 4,000 |
|---|---:|---:|---:|
| Reset, 4 km | −0.55744 | −0.54597 | −0.54650 |
| Large move, 4 km | −0.81194 | −0.81173 | −0.81078 |
| Reset, 40 km, selected at 200 | −1.18602 | −1.14412 | −1.13499 |
| Large move, 40 km, selected at 200 | −1.28641 | −1.27624 | −1.27538 |
| Large move, 40 km, further search at 200 | **−1.29304** | **−1.28995** | **−1.28610** |

The 50 and 200 columns use stock dfbench. The 4,000 column uses native DIFO CPU outside its
standard 50-frequency configuration. The final design descended from the scale 3 branch and
scored −1.28603 at 1,000 frequencies. The case 2 search spent 57,728 gradient queries at 50
and 3,072 at 200 including all six initializer groups, the curvature fit, eight deep branches,
14 continuations and three refinements. Extra validation calls and exploratory work on other
layouts are separate. No previous four-hour endpoint or transferred design supplied a start.

Six length variables exceed 4 km and the longest is 39.73 km. Stock peak powers at 200 were
3,499,966.47 W of 3,500,000 W hard, 1,999.968 W of 2,000 W soft and 0.00155 W of 0.01 W at
the detector. These margins are small. A simulated power pass establishes no hardware tolerance.
The [earlier library-started expanded design](2026-12-20-grid-search.md) remains deeper at
−1.32819. Neither one-layout score establishes a win over the ten-layout Lux benchmark.

## Reproduction

The [seven case 2 designs](data/2026-12-20-donor-free/case2.csv) use topology seed 1163171564.
Use the [stock verification snippet](2026-12-20-grid-search.md#changing-the-length-limit) with
the new CSV path and the column names from its header. The final design is in `refined`.
Set `n_frequencies=200` on UIFOProblem for the optimization-grid check. Versions were
dfbench 0.3.3, Differometor 0.0.5 and JAX 0.9.0.1.

Local gitignored scripts, search states, source hashes and score receipts are in
`run_data/donor-free-20261220/`. Start with `README.md`, `protocol.md`, `choice.md`,
`SHA256SUMS`, `reconcile.log` and `refined-ref200.json`. The study used the isolated
DIFO Metal snapshot from the grid study on an M4 Max. The 200-frequency optimizer ran on
native CPU. All budgets count queries. The different methods can have different runtimes.
