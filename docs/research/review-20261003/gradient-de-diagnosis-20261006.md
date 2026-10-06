# GADE local-search diagnosis — October 6, 2026

The first three retained full runs show failing local search dynamics. S2 and
S3 return exactly their best initial donor. Most later parent trajectories
have entirely nonfinite gradients and often do not move. This explains wasted
search within these runs; it does not isolate the original cause of those
gradients or establish that differential evolution is intrinsically unsuitable.

All analysis below reads existing arrays, with zero Objective evaluations.
The [diagnostic receipt](../../../run_data/gade-20261005/diagnosis-20261006T0938/diagnosis.json)
hash-checks every retained transition against its evidence manifest, summary
and final state. The [analysis script](../../../run_data/gade-20261005/diagnosis-20261006T0938/analyze.py)
is separate from frozen execution source and its validator.
Remote frozen method validation passes; local bitwise method closure remains
unvalidated. These descriptive counts do not replace that gate.

## Measured failure pattern

| Full run | Best initial donor | Final feasible loss | Improvement | N final loss |
| --- | ---: | ---: | ---: | ---: |
| S1 / W1L1 | 3.5821479372301592 | 3.165057931772409 | 0.4170900054577502 | -0.030406399981051557 |
| S2 / W1L2 | 2.026586007193709 | 2.026586007193709 | 0 | 0.3959430272077731 |
| S3 / W1L3 | 1.4274570652033471 | 1.4274570652033471 | 0 | 0.41023873569534586 |

For S2/S3, the returned unit-coordinate point is bitwise equal to the selected
best initial donor. Their best logged visits occur at 2.13793/7.38790 seconds.
Both nevertheless complete their full 14,400-second horizon.

Nonfinite gradient coordinates account for 2.84%/84.00%/83.53% of the counted
S1/S2/S3 parent and child update entries. These totals exclude measured final
child calls, matching the frozen summary's counter. After the first hour,
retained parent snapshots have median entirely nonfinite-gradient counts
0/14/15 out of 16, and median exactly unchanged-position counts 0/14/13.
Final parent evaluations contain 0/11/13 entirely invalid-gradient rows.
Parent retention is sparse after the first two generations; these medians
describe retained observations, not every update or a time-weighted average.

The first retained entirely invalid parent appears at 171.50 seconds in S2
and 139.93 seconds in S3. Both affected points are still feasible. Feasible
finite loss therefore does not guarantee a usable derivative.

## Mechanism and interpretation

1. **The local coordinate policy takes disruptive first steps.** All initial
   parent gradients are finite. After one update, the fraction of coordinates
   exactly on chart bounds rises from 0.87%/1.14%/0.42% to
   17.65%/20.33%/20.85%. First-update loss worsens for 10/7/12 of 16 parents;
   only 11/10/9 remain feasible at the next evaluation.
   This is measured displacement and degradation, not an inferred trajectory.
2. **Gradient clipping does not make these Adam steps small.** The frozen
   [update policy](../../../run_data/gade-20261005/retained-v1/repo/lab/gradient_de_method/policy.py)
   starts at approximately 0.02 in normalized physical/log coordinates.
   On a first Adam update, moment normalization largely cancels gradient
   magnitude, leaving an approximately sign-based coordinate step. A 0.02
   tuning step corresponds to 14.4 degrees over the public [-360,360] range.
   A 0.02 log-length step multiplies length by about 1.236, away from clipping.
   These are substantial changes to a transplanted optical design.
3. **Invalid gradients are neutralized without repairing the trajectory.**
   The policy replaces nonfinite entries with zero, keeps updating moments
   and clips positions to the chart. Initially momentum can still move a row;
   later it decays and many positions become exactly unchanged. Parent best
   states are preserved separately, but live parents do not automatically
   return to them after deterioration. The incumbent is protected from child
   replacement, not from its own subsequent gradient steps.
4. **The population layer fails to rescue the best basin.** All child states
   use the same local update rule. Across 15/24/28 measured admissions,
   zero retained child best merits beat the preceding population incumbent.
   Admissions improve worse targets; they do not demonstrate global progress.
   The fixed four-child policy and absence of donor renewal do not replenish
   productive parents when most live trajectories lose usable gradients.

The strongest explanation is an unsuitable local chart/update policy followed
by persistent derivative failure, with insufficient recovery. Exact hard
projection, step size and the simulator's numerical regions are leading
suspects for the derivative failure; the retained chronology does not prove
which causes it. S1 never develops entirely invalid parent gradients, so
invalid-gradient collapse alone cannot explain all three endpoint gaps.

## Comparison and decision

The retained N ZIP uses Adam in unbounded sigmoid coordinates, with a 1024-point
initial screen, basin kicks and later selection. GADE scores 64 donors and
uses a different initializer, a direct bounded physical/log chart, different
Adam variance decay and DE children. A sigmoid update shrinks physical
displacement near bounds; hard projection does not provide that behavior.
These are several simultaneous differences, so the gap cannot be attributed
solely to screening, DE, persistence or the correction-age policy.

Initialization alone does not explain the gap. N's retained phase logs report
post-screen best losses approximately 3.414/1.186/3.503 for these cases.
In S3, GADE starts substantially better at 1.427, yet N improves to 0.410
while GADE stays at 1.427. S1 starts are also close. See the hash-bound
[N phase-log comparison](../../../run_data/gade-20261005/diagnosis-20261006T0938/native-comparison.json);
these initial N figures are rounded logs, not exact endpoint reconstructions.

The next decision-changing comparison would hold initial points fixed and
compare local coordinate/update policies before adding population search.
It should retain first-step feasibility, gradient finiteness, boundary contact,
parent motion and incumbent improvement. That is a future experiment, not
authorization to edit, relaunch or replace this active frozen lane. Mechanism
qualification must remain distinct from evidence of productive optimization.

Only three of nine selected historical contexts are complete. All outcomes
were exposed during design, allocation dates differ, and starting populations
are not matched. No population ranking or causal component claim follows.
The current allocations, full horizons, authority and cutoffs are unchanged.
