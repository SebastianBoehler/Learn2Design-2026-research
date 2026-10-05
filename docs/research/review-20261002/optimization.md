# Optimization, statistics and meta-learning — October 2 independent review

Keep exact N366 as the measured reference. Repaired SGR is worth a controlled
replication; its favorable mean does **not** establish that geometry insertion
worked. Today's decision-changing check is whether the complete sparse policy
improves matched four-hour endpoints relative to its no-probe twin after runtime,
source and seed controls. The proposed three-batch N/NP/SG comparison addresses
this better than another breadth variant or a learned early-stop router.

## Scope and reconstruction

The boundary is N366's September 30 02:51 Berlin submission. Seven initial arms
(six original F1/F2 and F3-N) completed before that boundary and are comparator
context. F3-R completed afterward; repeats and both overnight campaigns supply
23 subsequently completed arms. No official Round 3 score is inferred.

[Reconstruction](../../../run_data/review-20261002/optimization/reconstruction.json)
contains all **30 complete arms**, their source/assignment/base/optimizer seed,
own frozen-validator results, timely feasible minima, discovery curves, clocks
and runtime identities. All own validators passed with zero Objective calls.
Four repeats were reconstructed in temporary hardlink staging with identical
frozen bytes because their retained source/results reside in separate directories;
no frozen files were modified. [614 hashed inputs](../../../run_data/review-20261002/optimization/input-hashes.json)
include complete source manifests, ZIPs, raw/runtime/state and validators.
The [reproduction script](../../../run_data/review-20261002/optimization/reconstruct.py)
uses `.venv/bin/python -B` from this checkout.

| Evidence | Deep raw inspection here | Remaining/report-derived coverage |
|---|---|---|
| Original and F3 S/N/R | Eight complete traces, sources, results, runtime, own validators | Original six and F3-N precede submission; F3 adaptive, no F3-S |
| F1/F3 N/R repeats | Four complete traces and own validators | Selected repeated cases; optimizer seeds are not new topologies |
| O1/O2/O3 N/NR | Six complete traces, policy cost/steps, clocks, validators | Initial candidate coordinates/full-state continuation not retained |
| Prospective N forecasts | Nine retained predictions, rules, raw prefix features and realized future gains | Historical 33-label corpus/calibration remains report-derived in this review |
| J1–J4 N/B, J1 N repeat | Nine full traces; B per-chain update exposure; source/runtime | J1 repeat kept outside initial N/B mean; no J2 repeat |
| Repaired J2/J3/J4 SGR | Three full traces, all nine event JSON/NPZ before/after state arrays | Physical derivative/model quality independently reviewed in physics.md |
| Original SG failures | Both failed J1 traces/results/state hashed; incomplete minima separate | Exact third-event rejected vector/Jacobian unavailable |
| Initial overnight failures | Both mechanics traces inspected: empty, no scored-start marker | Allocation failure cause remains unisolated |
| Unstarted science | J2/J3/J4 original SG and J2 N/SG repeats explicitly missing | Never imputed or scored |
| Older EXP079/080/090, donor corpus and Round 2 | Dated September 30/October 1 optimization reports read | Report-derived context, not fresh independent raw reconstruction |

[Failure and missing-arm receipt](../../../run_data/review-20261002/optimization/failure-review.json),
[forecast reconstruction](../../../run_data/review-20261002/optimization/forecast-review.json),
[state and trajectory receipt](../../../run_data/review-20261002/optimization/trajectory-review.json).
Every consequential source/raw input used by these scripts has a paired hash ledger.

## What the complete endpoints support

All deltas below are challenger minus N; positive means worse. Standard deviations
are descriptive across paired topology deltas, not uncertainty bounds or tests.
No win-count threshold substitutes for the competition's endpoint mean.

| Matched panel | Mean delta | Paired SD | Case wins | Single-case omission range |
|---|---:|---:|---:|---:|
| R, initial F1/F2/F3 | +.197340 | .199618 | 0/3 | +.095273 to +.294726 |
| R, second seeds F1/F3 | +.050959 | .044568 | 0/2 | +.019444 to +.082473 |
| R, seed averages then equal F1/F2/F3 | +.116084 | .105260 | 0/3 | +.068896 to +.172842 |
| NR, O1/O2/O3 | +.009586 | .020255 | 1/3 | −.001820 to +.017525 |
| B, initial J1/J2/J3/J4 | +.079456 | .118997 | 1/4 | +.026180 to +.114756 |
| SGR, common J2/J3/J4 | −.017971 | .029006 | 2/3 | −.027716 to −.001304 |

N also beats previous S on both original common F1/F2 cases: mean N−S −.131108.
No F3-S or S repeat is supplied. N/R's five paired observations remain three
unique topologies; pooling five runs would over-weight selected F1/F3. The
seed-weighted N/R means are .039693/.155777; initial means −.037496/.159843.
The full-policy comparison against R bundles refinement and correction-clock
choices. Restricted original S/R holds mixed clocks fixed, but opposite F1/F2
signs still do not establish a general refinement benefit.

The observed N seed ranges are **.335002 on F1, .128136 on F3 and .144984 on J1**.
Two seeds per selected case cannot estimate a population variance. They do show
that SGR's .017971 common-case mean advantage is small relative to realized
reference variation elsewhere; this motivates replication, not automatic rejection.

## Changed expectations and measured mechanism limits

**Breadth worked mechanically but lost this policy comparison.** B updated all
32 saved chains and entered all eight epochs on every case with empty recorded
failure lists. N wins three of four and every leave-one-case-out mean. Thus failure
to expose retained states does not explain the negative mean. B also changed
correction counts, bank allocation, RNG and native kicks/selection; none of those
components is causally isolated. It remains plausible that allocating depth
poorly hurt J4, but the endpoint alone cannot identify that explanation.

**Refinement is charged work, not free point quality.** NR's 1,536 evaluations
cost 165.4–183.6 scored seconds (1.15–1.28% of the budget), and its native main
updates were 69–108 fewer than N. These measured changes do not establish which
caused the adverse mean. O1 changed from N ahead at one hour to NR ahead at four;
O2 changed from NR ahead at three hours to N ahead at four. The full endpoint
supersedes intermediate nomination.

**SGR's advantage began before geometry.** For each J2/J3/J4 pair, the first 130
raw value/feasibility rows match exactly, then values diverge around 114–119
scored seconds; the first sparse event starts just after 7,200 seconds. Immediately
before that event SGR−N is −.021481 on J2, +.002347 on J3 and −.013554 on J4.
Different initial clocks are visible in learning-rate/kick logs; N/B use EPYC7302,
SGR EPYC7742. Clock-sensitive schedules, wrapper overhead and runtime can plausibly
alter trajectories, but these data do not isolate a specific cause. Identical
observed initial loss vectors are not proof of identical candidate coordinates.

All nine SGR event arrays leave X, moments, RNG, step and global incumbent
unchanged; **J2 event 0 changes best_x and best_merit through feasible parent
re-evaluation**, even with no proposals. Thus zero accepted insertion does not
mean zero effect of the whole probe policy. Zero accepted proposals cannot
support an insertion benefit; feasible archive refresh and charged probe work
remain possible policy effects. J3's SGR lead at three hours reverses by four.

Original SG failed twice late on J1 with the same compound LP guard. This
establishes recurrence, not the violated inequality. SGR completed the repaired
rejection path on J3 but is a failure-informed new source, not confirmation of
the unchanged original SG. Both failed prefixes remain outside every mean.

## Forecasting and today's three-batch design

All nine raw prefix features, fixed rules and actual remaining gains reproduce.
Recent-rate MAE is .221218/.065062/.005926 at one/two/three hours on three bases.
At O2's two-hour cutoff, recent 15-minute gain is zero while later realized gain
is **.170658**. Late accuracy neither licenses plateau stopping nor labels the
value of restarting, switching methods, removing a chain or reallocating a budget.
Those actions still need supported matched outcomes; no learned router is ready.

Recommend parallel **N / NP / repaired SG**, three complete 14,400-second arms
per lane. NP is the sparse wrapper's exact no-probe twin: it removes model,
archive-refresh, persistence and trial work together. SG−NP therefore estimates
the *whole probe-policy* contrast, not insertion alone or identical-state causality.
N−NP exposes remaining wrapper/runtime trajectory effects. Inspect all three
curves before the first event, cost and retained state as well as endpoints.

Use J2/new optimizer seed 301003 as an explicitly outcome-selected stress repeat,
plus two new outcome-blind topology draws from `Random(202610020951)` with optimizer
seeds 302002/302003. Report J2 separately and equal-weight only the two fresh bases
for a fresh-case mean. If four lanes are admitted, use the fourth for J2/401003
**N → NP → SG**, a complete three-policy second-seed block; average the two J2
seeds within topology and retain its selected status. Fixed sequential order is
an order/load confound; record exact hardware/CPU/affinities and wall/scored clocks.
No partial pair or extra seed counts as new topology breadth.

With three lanes this is 36 scored GPU-hours; four lanes 48. Qualification and
measured allocation overhead belong above these numbers. Twelve scored hours
cannot finish before actual admission+12 hours+overhead; do not shorten horizons
for the evening target. The three batches stay fixed regardless of earlier
outcomes, while a lane's failure stops its own sequence without automatic retry.
Local preparation is authorized; launch and a new cap await the human's final
approval. The closed prior cap, submission and campaigns remain separate.

![Both overnight campaigns](curves.png)

![Original, supplemental and repeated cases](curves-repeats.png)

Both plots cover all 30complete arms, preserve signed losses, and hold last timely
discoveries to 240minutes. [Plot source/output hashes](../../../run_data/review-20261002/optimization/plots-provenance.json).
No targeted external literature is decision-changing before these controls;
the unresolved questions are measured execution and intervention identification.
