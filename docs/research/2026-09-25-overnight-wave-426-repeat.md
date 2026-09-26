# PORTFOLIO 426 full-budget repeat: the previous win did not reproduce

September 25, 2026, 01:22 Berlin. Exact Galvani job **2913782** completed
`0:0` at 01:15:16 Berlin. Its [full raw directory](../../run_data/overnight-wave/retained-20260924/arms/0)
and [retention receipt](../../run_data/overnight-wave/retention-arm-0.json)
passed the frozen source, allocation, hash, 14,400-second clock, feasible
Objective curve, policy and telemetry validators. Lane P's 425 smoke completed
and full job **2913784** started at 01:15:40 Berlin. M/T 426 full jobs were
still running at this observation.

| 426 four-hour result | Best feasible loss |
|---|---:|
| Previous P, job 2912482 | **0.154376** |
| Native N, retained control | 0.159484 |
| Submission 213 S, retained control | 0.282620 |
| Fixed proposals U, retained control | 0.404380 |
| **P repeat, job 2913782** | **0.405114** |

The repeat is **0.250738 worse** than the prior P run and **0.245630 worse**
than N. Two runs on one public case cannot estimate P's distribution, but the
previous 0.005108 margin over N is clearly not a stable same-seed result.
The repeat lost even to U by 0.000733; this small U comparison alone is not
meaningful beside the observed P repeat spread.

Both P runs used the same topology/base, optimizer and proposal seeds. Their
algorithm fork hash is identical
(`94e3a17e484fc14a9dda6d1fc6a98ae49811e850e5c4dfa5714fa9f7a2052ed2`).
The entire native acquisition and all 8,192 proposal candidate/merit/loss/
feasibility/fingerprint arrays are **array-identical**, as are selected indices
and the 16 admitted coordinates. Proposal event timestamps alone differ.
At the first continuation wave, X, moments, ages, feasibility and losses match
exactly; gradients differ by at most 1.71e−13. The second continuation wave's
first loss differs by 6.68e−5; by step 5 at least one loss differs by 0.348.
These observations establish very early trajectory divergence from an equal
admission, not its unique cause. Wall-clock state and low-level numerical
ordering both remain plausible contributors; the new sparse paired telemetry
changes observation overhead but does not call the Objective again.

**September 25 follow-up:** the [full-panel mathematics audit](2026-09-25-next-mathematics.md)
now identifies elapsed-clock learning-rate drift, rather than gradient
roundoff, as essentially the entire first-update coordinate difference in
same-start P/M pairs. The old P426 trace lacks its second-step coordinates,
so an exact old/new decomposition is impossible. Its bounded first-update
clock-rate difference predicts a local loss difference containing the observed
6.68e−5 step-two gap. This strongly supports a clock contribution to the
early divergence but does not identify the full 0.250738 endpoint spread.

The original P first restarted three proposal-deme slots at step 1,935; the
repeat's first restart was at step 2,037, with a different slot assignment.
Subsequent donor and selection choices diverged. The old winner's donor entry
7016 arrived at step 3,563, was copied at selection and won at the near-final
14,398-second evaluation. The repeat did not choose that donor. Its full curve
stayed near 0.405 late: best feasible losses at 1h/2h/3h/4h were
0.412757/0.407495/0.406043/**0.405114**, versus previous P
0.414970/0.407373/0.172884/**0.154376**. The repeat completed **130,280**
logged evaluations, more than the previous run's **127,952**; failure to reach
the same update count is therefore not an explanation. The recorded telemetry
capture timer was about 28.47 seconds; the portfolio-audit timer overlaps it,
so adding the two does not measure total overhead. Hardware/runtime speed and
instrumentation also differed. We cannot isolate their causal effects from
these two runs.

The decision for this campaign remains to finish the frozen M/T 426 and P/M/T
425/423 arms. Their paired case results will tell us whether any complete
policy improves a shared-case mean and worst harm. Do not promote P from its
prior single win, infer that fixed proposals are useless, or revise the queued
arms based on this result. A future replication design should hold the scored
clock, logging burden and runtime compatibility as closely as feasible and
measure run-to-run dispersion before claiming small deltas.
