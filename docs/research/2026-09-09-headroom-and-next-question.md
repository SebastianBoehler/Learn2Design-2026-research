# Performance headroom and next experimental question

User clarification September9 morning: the public rank-four-associated method is
an attainable benchmark, not a ceiling. Build on the measured geometry insight
and our earlier experiments to pursue larger gains. Keep attribution and test
the value of our contribution. This does not alter a completed experiment's gate.

## What the displayed leaderboard implies

The user supplied the September9 09:03 CEST Round1 leaderboard: third0.171413,
fourth0.179759, first0.019674. Beating fourth does not necessarily beat third.
The fourth-to-third gap is0.008346, or4.642883% of fourth's score; beating third
requires slightly more than that reduction on those same official instances.

Purely illustrative proportional transfer of EXP101's3.087356% mean reduction
would produce0.1742092, still behind third. Transferring fresh383's6.909113%
reduction would produce0.1673392, ahead of third. Neither is a rank forecast:
our public development topologies and A100 hardware differ from hidden official
evaluation; the public reference is not verified as the exact private ranked ZIP.
One fresh pair also has unresolved NumPy installation identity differences.

The official local FAQ defines sensitivity loss relative to Voyager on a log
scale. Zero is roughly reference sensitivity and negative sensitivity loss is
possible. This does not prove every fixed topology can achieve a negative feasible
score, an arbitrarily low score, or the same optimum. Feasibility and penalties
remain part of the actual score. Source: docs/dfbench/FAQ.md and docs/scoring.md.

## Preserve the finding without changing the old decision

All three observed geometry endpoints are lower than their native counterparts.
EXP101 misses its prespecified minimum mean improvement; that is an advancement
decision, not evidence that the improvement is zero. Keep the measured mechanism
and the failed gate simultaneously. No new submission or geometry384 is launched.

## A concrete next question from the trajectories

Geometry's mean advantage was approximately0.03685 at1h,0.02289 at2h and0.00921
at4h on377/379. Both variants still improved during the second half. Native's
2h-to4h gains were0.0334162/0.0830396; geometry's were0.0164366/0.0726515.
The data therefore do not show a universal plateau or justify unconditional
restarts. They motivate asking how to retain good initial coverage while
allocating later refinement time more effectively.

A prospective causal experiment should compare continuing a selected search
state with replacing it by a coherent new start, from identical complete saved
states and equal remaining-time budgets. Record parameters, moments, random
state, feasibility history and selection state before branching. Freeze the
branch time and action rule before seeing outcomes. Evaluate terminal feasible
loss, with threshold-hitting times as diagnostics; account for branch/setup costs.
Compare against the full public reference, and ablate the proposed intervention
from the combined candidate. Do not train a policy from unobserved counterfactuals.

This is a research question and experimental outline, not a frozen candidate or
launch-ready preregistration. Exact intervention, new development identities,
runtime image, budget and deadline tradeoff still need resolution. Prior current-
selection, fixed-LR and wider-start failures remain constraints. A general learned
controller and an unconditional reset are not established by these curves.

The existing15:00freeze/Thursday20:00 plan has limited room for another full8h
development pair followed by24h confirmation. Any launch must explicitly resolve
that critical path rather than silently shorten evaluation or spend confirmation.
