# Elias Voss — numerical optimization review

October 6, 2026. Independent review before method selection or implementation edits.
Elias is a fictional expert archetype: imagined applied-mathematics training at
Bonn, numerical-analysis doctorate at Oxford, and scientific inverse-problem
solver experience. This background is a lens, not a real affiliation or evidence.

## Decision and disagreement criterion

**Revise or replace MTB; do not qualify its current draft unchanged.** Its strongest
idea is preserving finite-gradient accepted parents. Its weakest justification is
adding curvature again without showing that useful curvature is the bottleneck.
Prefer a measured sigmoid-coordinate local solver with explicit stagnation
recovery. Choose curvature only after a same-state comparison with a simpler
scaled-gradient policy establishes a useful distinction. This is a proposal,
not a measured performance ranking or permission to change frozen campaigns.

I reject acceptance counts, mathematical pedigree and novelty as evidence of
four-hour superiority. I require finite derivatives, actual physical/chart
displacement, improving continuation and a complete endpoint comparison.
An unavailable causal contrast remains unresolved; it is not a vote against a family.

## What the history actually taught

Measured gain: the exact archive20/archive60 policy beat clipped Adam on the
ten EXP-051 cases, mean signed delta −0.9157230556, with six wins. Its 10%-prefix
sign agreement was only 0.5. The useful thinking was testing the complete policy
against a concrete control, retaining late behavior and influential cases.
This does not isolate archive size or prove transfer to today's donor initializer.
Source: `.weco/overnight_a100/exp051_submission_vs_adam/results/gate_report.json`.

Measured failure: EXP-082's guarded archive-to-curvature relay lost all three
complete pairs, mean +0.4825753407. Earlier QN423/QN424 ended +0.310632/+0.263554
against native; their improvements stopped at 21.73/14.31 minutes. The kernel
review found more than half of QN's post-screen evaluated points were padding.
These are particular policies and cases, not a theorem against second-order search.
Sources: [EXP-082 closure](../../../research_artifact/evidence/reports/exp082_terminal_2026-09-06.md)
and [QN systems evidence](../2026-09-22-kernel-second-review.md).

Measured failure: PBS generated 32267/27302 merit improvements yet lost both
selected four-hour comparisons. Merit improvements can occur in inferior basins.
The reasonable but unsupported assumption was that monotone local progress
and physically interpretable polling would produce better global endpoints.
Source: [PBS closure](../review-20261003/block-basin-results-20261005.md).

Measured failure: GADE S2/S3 returned their initial donors exactly. Approximately
84% of counted update-gradient entries were nonfinite. Initial gradients were
finite; first updates put about 20% of coordinates exactly on chart bounds.
The misunderstanding arose from treating gradient clipping as a displacement
bound on Adam. Its first normalization largely cancels gradient magnitude.
Zeroing invalid gradients then hid a failure to restore productive trajectories.
The retained chronology supports this failure mechanism, but does not isolate
the simulator region, chart, initializer or step size as its sole cause.
Source: [hash-bound GADE diagnosis](../review-20261003/gradient-de-diagnosis-20261006.md).

Round3 finals measure the organizer execution; sampled checkpoints do not expose
secants, gradients, failed trials or accepted states. N366's repaired execution
source is unavailable. Therefore competitor trajectories cannot identify a best
local solver, and N366's official result cannot certify the submitted bytecode.

## First-principles audit of MTB

The draft uses 16 finite-gradient feasible basins, sigmoid coordinates, six
L-BFGS secant pairs, an infinity-norm displacement radius and measured Armijo
acceptance. It preserves rejected parents and separately archives every finite
feasible visit. These directly address GADE's loss of usable derivatives.

It is **radius-normalized Armijo L-BFGS**, not a classical quadratic trust-region
subproblem solver. Its prediction is −gᵀs, without a quadratic curvature term.
Curvature changes the direction, while normalizing every nonzero direction to
the radius removes the inverse-Hessian step magnitude. This can be a useful
heuristic, but standard trust-region conclusions do not follow.

Confirmed stagnation: an analytic no-improvement fixture with 16 two-dimensional
parents reaches radius 1e−6 after rejection. At 40 rejections, the protected
incumbent proposes exactly the same rejected point again. Renewal targets are
the two worst unprotected rows. The best row can repeat this forever. No real
Objective evaluations were made. The historical SGR repeated-rejection lesson
has therefore not been fully incorporated into this draft.

An analytic quadratic gives seven accepted steps and six stored pairs within ten
updates, reaching about 1.56e−32 loss. This establishes basic local mechanics only.
The same fixed-radius normalization rejects near-stationary overshoots; it does
not establish optical progress or explain prior QN plateaus.

The initial shortlist chooses the best 64 value scores before requesting gradients.
It can fail with fewer than 16 healthy rows despite other healthy screened points.
Feasibility and derivative health are separate facts. Declare that failure honestly
or redesign selection explicitly; do not substitute fabricated gradients.

## Alternatives and smallest discriminating tests

1. **Measured scaled-gradient basin search:** same sigmoid starts and finite-state
   acceptance; per-coordinate scaling, displacement cap and explicit renewal.
   This asks whether recovery and controlled displacement suffice without secants.
2. **Revised MTB:** capped quasi-Newton steps rather than always full-radius steps;
   scale-aware curvature screening; explicit repeated-proposal exhaustion; protected
   best archive while stalled live slots renew. This is the nearest repair.
3. **Bound-constrained L-BFGS-B:** active-set geometry can avoid sigmoid attenuation,
   but the physical/log chart already has a warning from GADE. It requires an
   independently tested metric and useful throughput; adopting a library is not proof.

The smallest informative intervention holds screened points, chart, seed and
Objective gradient results fixed, then compares first displacements, rejection
recovery, secant decisions and later incumbent improvement. A scored prefix can
qualify productive mechanics; only complete horizons answer endpoint performance.
If the new full policy changes initialization and solver together, label its result
as a whole-policy comparison and do not claim a curvature effect.

## Primary research and implications

[Liu and Nocedal's L-BFGS research/software](https://users.iems.northwestern.edu/~nocedal/lbfgs.html)
supports limited-memory curvature as an established local method. It supplies
no evidence that this loss, feasibility boundary or four-hour population policy
satisfies its usual smoothness and line-search assumptions.

[Xie, Byrd and Nocedal, BFGS with errors](https://arxiv.org/abs/1901.09063)
analyzes modified Armijo–Wolfe BFGS with bounded evaluation errors and convergence
to an error-dependent neighborhood. The optical problem's numerical health and
feasibility ordering are not established under those assumptions. The practical
lesson is to inspect curvature/error scales rather than add an arbitrary tolerance.

[Byrd et al., bound-constrained limited memory method](https://users.iems.northwestern.edu/~nocedal/PDFfiles/limited-memory.pdf)
offers an active-set alternative. Hard clipping a sigmoid-coordinate L-BFGS
proposal does not implement that method. All three primary sources were accessed
live in this review; literature is design support, not measured benchmark evidence.

## Meta-learning and qualification

Learn solver selection only from actual interventions with topology-disjoint
validation. Donor endpoints do not label whether Adam, curvature or renewal would
have helped from the same state. Candidate features can include gradient health,
accepted displacement, curvature scale, rejected-proposal repetition and scored
cost. Preserve topology/base, initializer, optimizer seed, lineage and censoring.

The own GPU qualification must demonstrate finite parents, actual displacement,
accepted improvement, at least one later update of an accepted state, and exercised
stagnation recovery. For MTB, require a retained accepted curvature pair and
subsequent use, not merely a nonzero counter. Keep mechanics admission separate
from a four-hour quality claim. I would withdraw the simpler-solver preference
if same-state evidence shows useful, productive curvature at affordable scored cost.
