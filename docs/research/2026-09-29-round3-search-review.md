# Round 3: search allocation and initialization review

September 29, 2026. Local source/evidence review; no new physics run or cloud action.

## Decision-changing question

Does a new proposal improve the four-hour search, or merely create an attractive
point while changing the continuation that would otherwise have occurred?
The completed evidence supports freezing R for qualification and comparing it
with N and S. It does not identify a deadline-ready learned allocation policy.

## What can be learned from the records

The native recipe already uses a learned-from-data prior in the broad sense of
transplanting optimized public donor parameters. N screens 1,024 candidates,
shortlists 64 and admits 16 diverse starts; it also restarts and selects during
the run. S changes correction ages for half the slots. R adds 24 refinement
evaluations for each of the shortlisted 64 before S's admission and continuation.
These are complete executable methods, not baseline versus intelligence.

[The actual refinement](../../lab/probe_allocation/variants.py) returns the best
visited coordinates, not the final coordinates and their associated moments.
The best point can precede the last step, so blindly attaching the final moments
to it would not preserve a trajectory. C/U preserve all 64 point incumbents even
when only 32 receive their later refinement. The common 1,536 evaluation count
controls point work, not realized wall time or subsequent randomness.

The [completed panel](2026-09-29-deadline-final-results.md) favors R on G1/G2
and N on the separate G1/G2/G3 mean. The source review and raw timing in the
[numerical review](2026-09-29-round3-numerical-review.md) do not establish that
initial ranking predicts the endpoint. R's G2 win occurs after being behind at
three hours. The preceding night panel also reversed a two-hour ranking.
An early-loss scheduler would need evidence for its prediction horizon before
we let it retire those trajectories.

The donor corpus and rich observational logs contain selected points and actions
actually taken. They do not label the returns of actions not taken. Fitting a
router to the few winning trajectories would entangle topology selection,
optimizer noise, remaining time, and the previous controller's choices.
No trained model with an independent complete-budget validation is available.

## What cleanup changes

The [small runner](../../lab/README.md) permits method-owned initialization,
population, coordinates, precision, optimizer and allocation. It also admits
contexts without the old 1–8 power or donor-overlap filter. That is useful freedom:
we can change a whole search architecture when a mechanism merits it.
It supplies neither a hardware speedup nor evidence that float32, larger batches,
more donors, or a learned router improves this physically constrained problem.

The short-list is therefore practical for this deadline, not a claim that the
legal or promising design space consists only of R/N/S. Complete negative P/Q,
DE and CMA observations remain evidence about their executed policies. A renamed
variant or a larger allowance that was previously unused does not answer them.

## Round 3 and the final deadline

For Round 3, spend a fixed six-run panel on **S/N/R on two outcome-blind contexts**
using the same H100 environment and actual packaged entries. R/S on three gives
one extra topology for the R contrast, but does not answer whether N should be
chosen instead. With two cases, neither design calibrates top-five probability.
Use the fresh means for candidate selection and report each paired delta and
the leave-one-case-out reversal. Keep the older selected A100 panel separate.

For the final deadline, a useful new question is whether banking complete search
states and resuming them earns more than replacing them. Define a state as current
coordinates, matching moments/ages, best-point archive, random state, restart and
selection counters, and elapsed/remaining policy time. A banked point alone is
not a paused search. Checkpoint/restore must first reproduce an uninterrupted
continuation under a declared work-index experiment; real wall-clock performance
is a separate full-budget measurement.

Then branch from registered common states into three actions: continue, restart
from a banked complete state, or replace from the fixed donor policy. Freeze
the branch times and remaining budgets before outcomes; include the cost of
creating, storing and choosing states. Terminal branch outcomes can support an
action-value dataset. They still need a complete online policy comparison before
submission: replaying the best branch retrospectively is an oracle.

This proposal is distinct from simply preserving survivor moments, which has
already been tested with mixed/negative full endpoints. It is a specific research
direction for October, not a promised performance gain or a new authorized run.
