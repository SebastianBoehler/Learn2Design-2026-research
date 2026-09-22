# Physics perspective on the next complete search policies

September 22, 2026. Independent theoretical-physics/GW-instrument perspective,
with ML experience; not an attribution of opinions to any named researcher.
Read-only evidence and public API/source review; no simulator evaluations, cloud
access, or launches. This note proposes algorithms; the campaign protocol must
freeze the final implementation and numeric choices.

## Recommendation

Use the approved four runs to contrast **population quasi-Newton search**
with **persistent basin discovery and refinement**, each on the
same two existing-control cases, 423 and 424. These address different possible
limits: slow movement inside promising regions, versus insufficient discovery
and revisiting of regions. A complete policy is a legitimate experimental unit.
Successful whole-policy results should earn later component ablations.

After implementation discussion, my immediate choice is full-run population
quasi-Newton in the existing logit coordinates. It changes the local solver
without introducing uncalibrated physical-unit steps and a new box handler at
the same time. The bounded-coordinate design below remains a subsequent option.
Logit quasi-Newton does **not** test whether removing sigmoid saturation helps.
The previous late single-incumbent BFGS relay is a negative result, but not a
test of either whole-population architecture.

## What the actual physics permits us to claim

The challenge fixes an optical graph and optimizes its continuous parameters.
The public component roles include reflectivity, tuning, mass, length, laser
power, squeezing strength and angle. Coupled space lengths are single variables;
one must not untie them. Adjusting reflectivity can alter effective light routing
within that graph; it does not authorize changing the supplied topology.

The implemented loss is

`mean_f(log10(S_candidate(f)/S_reference(f))) + sum_j penalty_j`.

At feasible settings the default power penalties vanish. Negative loss is
allowed; zero is a reference sensitivity, not an optimization bound. The score
is not a detection probability, astrophysical event rate, or arithmetic-average
sensitivity. General detector noise intuition must be checked against this
simulator's quantum, amplitude and frequency noise model, not substituted for it.

For raw power ratio `r=P/Pmax`, the default penalty is zero for `r<=1`, otherwise
`1-1/r`. Its violated-side derivative is `Pmax/P²`; it weakens at very high
power and has a kink at the threshold. It is **not detached from gradients**.
The independent feasibility flag tests all raw powers. `aux['violations']`
contains squashed penalties, not signed physical clearances; use public
`power_values` and `power_thresholds` to obtain `P/Pmax-1` when needed.

The sigmoid map supplies another possible conditioning problem. In normalized
physical coordinates `y=sigmoid(z)`, `dL/dz=y(1-y)dL/dy`; a small logit gradient
can reflect proximity to a bound rather than small physical gradient. Adam
partly compensates gradient scaling, so the squared-Jacobian argument for plain
gradient descent must not be asserted for Adam. Near-bound behavior can also be
a legitimate constrained optimum. Measure projected gradients and accepted
physical displacements instead of declaring all saturation harmful.

Optical interference makes correlated parameter effects plausible. It does not
prove that a common covariance, Euclidean donor distance, or role-based block
is the correct search geometry. Likewise, angle names do not certify a period
for every parameter. Use supplied bounds today; do not wrap tuning or length
coordinates on guessed periods. Exact squeezer gauge recentering already had
a negative three-case result (EXP030B), and penalty homotopy EXP031 also lost.

Sources for these statements: [public parameter/physics overview](../dfbench_overview.md),
[Objective API](../dfbench/Objective-API-Reference.md), installed
`dfbench/problems/base_problem.py` (penalty, loss and feasibility inspected), and
[earlier physics derivation and evidence](2026-09-07-six-perspectives/physics-phd.md).
Installed code inspection establishes local semantics; deployment must verify
the frozen runtime identity. Submission code must use only public Objective APIs.

## Policy A: population quasi-Newton; bounded geometry as a later contrast

For today's implementation, retain each selected start's existing logit vector
and optimize the original total loss with independent limited-memory curvature
for every chain throughout four hours. Backtracking must test actual original
loss descent. A failed line search leaves the accepted state unchanged and is
recorded; it must not manufacture accepted steps or curvature. Clear unusable
curvature and follow the explicitly frozen descent-direction policy. Log every
real trial with exact aux and keep every feasible improvement. The finite trial
limit is a runtime control, not a guarantee of finding a valid step.

This is a meaningful new solver architecture even with the same coordinates.
Record whether curvature directions activate and whether line-search cost
consumes the available advantage. Do not call it L-BFGS-B. The more ambitious
bounded-coordinate follow-up would implement these steps:

1. Preserve the verified donor assets and initial 1024 candidate screen, its
   evaluation budget, and selection of 16 starts. A solver redesign does not
   require discarding a useful initializer. Retain all initial identities.
2. Represent each chain by `y=(x-lower)/(upper-lower)` in `[0,1]^d`; use each
   supplied bound, not hard-coded component scales. Evaluate the original
   objective and exact physical gradients, then apply the range chain rule.
3. Maintain independent limited-memory curvature state for every chain. Take
   bound-constrained descent steps with an explicit trust radius and bounded
   line-search effort. Keep all 16 chains active through the main search.
4. Store curvature pairs using the **actual accepted displacement after bounds
   handling** and the gradient difference at those exact evaluated points.
   Reject nonfinite or nonpositive-curvature pairs. Reset only the affected
   chain's state after replacement. All evaluated trial points enter the same
   best-feasible archive, including useful trials not accepted by line search.
5. Keep the inherited diversity/selection/replacement policy explicit, or replace
   it with one frozen policy shared across both cases. Never present gains as a
   pure solver effect if that allocation also changes.

For an implementation today, fixed-shape batched projected limited-memory
quasi-Newton with backtracking is a practical candidate. It is **not L-BFGS-B**
unless the generalized Cauchy/subspace machinery is actually implemented.
Prototype settings such as memory 8, normalized infinity-norm radius 0.05 and
at most 8 backtracking trials are engineering starting points, not evidence-based
optima. They need numerical tests and an in-run cost/activation record; do not
silently conduct an unapproved tuning grid.

Public path: pre-run `set_space_mode(False)`, `bounds`, `optimization_pairs`,
and matching Objective warmups; after `start_logging()`, either batched
`vmap_value_and_grad_aux` on physical `x`, or
`value_function_aux(unbounded=False)` transformed by JAX and manual
`log_evaluation` of the **original loss, physical parameters and exact aux**.
Custom compile time belongs to the four-hour clock. If retaining an unbounded
Objective for the common screen, coordinate conversion and logged parameter
semantics must be explicit and tested; do not log normalized `y` as physical `x`.

Box projection does not enforce optical power limits. Preserve exact feasible
incumbents; do not silently soften feasibility or report an internal merit as
the official loss. Keep the original scalar penalty for this first comparison.
An adaptive constraint/filter method is a separate later architecture question.

Activation evidence: fraction of chains taking accepted curvature steps,
backtracking evaluations/time, projected-gradient norms, bound occupancy,
physical displacement, per-chain descendants and feasible discoveries. Better
conditioning metrics without better four-hour feasible loss are not success.
Costly line searches or mostly rejected curvature would explain a useful
negative result. EXP082's all-three loss remains relevant caution.

Method precedent: [original L-BFGS-B authors' description](https://users.iems.northwestern.edu/~nocedal/Abstracts/erice.html).
That algorithm solves box constraints; it does not certify coupled optical powers.

## Policy B: sustained basin discovery with protected long trajectories

The alternative should change the search controller throughout four hours:
maintain a bounded archive of promising distinct designs, repeatedly perturb
archive members, locally refine descendants, and update the archive using
observed post-refinement outcomes. Initial raw loss is not its only fitness.
This differs from 8192 proposals followed by the old search unchanged.

A feasible first design uses the same native local Adam engine, while allocating
16 chains into 8 continuing chains and 8 discovery chains. At fixed 30-minute
boundaries, replace only 4 discovery slots; give continuing chains the whole
remaining horizon. Draw half of replacements from archive-centered perturbations
and half from the existing donor generator. Retain all feasible incumbents and
ancestry. These numbers are provisional design choices requiring one freeze,
not learned optimal allocations. The unchanged continuing subset is essential
to test discovery without universally cutting off slow useful trajectories.

Perturbations can alternate whole-vector and public-property blocks (tuning/
angle, reflectivity, other), in normalized bound units. This is a hypothesis
about useful interventions, not an asserted cavity decomposition. Do not claim
physical basin identity from response fingerprints or normalized distance;
use them only as explicit diversity heuristics. Avoid another detailed covariance
fit from a small number of early target samples: CMA/DE have not supported that
cost on the cases tested so far.

The discriminating record is lineage: did a later proposal produce a new best
feasible design after refinement, when, and at what displaced search cost?
Keep both current and best-ever chain states and the exact moment-reset policy.
If a winner arises only from untouched continuing chains, do not credit the
discovery mechanism automatically. Endpoint comparison decides the policy's value;
mechanism attribution needs subsequent matched continuations.

The original [basin-hopping paper](https://arxiv.org/abs/cond-mat/9803344) motivates
ranking locally minimized regions rather than raw proposals. Its molecular
benchmarks do not establish performance on this optical task; our finite-time
refinement is not exact basin minimization.

## Existing-control panel and decision

Use 423 and 424 for **both algorithms**, preserving each case's native topology,
optimizer seed, base identity, runtime/evaluator class and initial screen.
Their native endpoints are respectively `0.3566827047954641` and
`0.15167487074229605`. Parent must bind the exact verified raw hashes before
dispatch. Reusing these controls saves two baseline runs per candidate and
directly supports comparisons among methods on these same tasks.

This selection deliberately spans the observed fixed-proposal success and harm:
U-minus-N was `-0.5631926661` on 423 and `+0.0355702912` on 424. It is useful
development evidence, with outcome-informed case selection and separate-runtime
uncertainty; it is not a topology-disjoint confirmation set. No new optimizer
may start from previously discovered target optima: reuse control scores and
common initializers, not target-specific optimized parameters as free training.

Freeze candidate-minus-native mean and per-case harm criteria before dispatch.
For example, mean <=-0.01 with neither case worse than +0.02 can decide whether
to propose a wider panel; these are practical thresholds, not significance tests
or a ranking forecast. Also report candidate versus U as a secondary comparison.
Do not pool the two algorithms as four independent replications. Complete all
four hours unless invalid:423's fixed method lagged at one hour and first went
negative only after approximately two hours six minutes.

## Meta-learning and the Krenn/Klimesch connection

The [Nature perspective, Designing physics experiments with artificial intelligence](https://www.nature.com/articles/s41586-026-10898-6)
frames representations and search spaces as central design choices. Our inference:
we can redesign the optimizer's search space and policy, while the challenge
still fixes the supplied optical graph. Topology discovery papers do not grant
access to graph mutation or private simulator operations here.

Longer-term, learn the distribution of **useful refinement outcomes** conditional
on public graph roles and current state, rather than imitate one optimum or fit
loss alone. Archive lineages from today's policies can expose proposal-to-
refinement outcomes, but an allocator still needs counterfactual continue versus
replace comparisons. Protect held-out topology/lineage groups. The current corpus
has 29,650 rows but only 12,437 exact topology strings and many singleton groups;
a random row split is not credible generalization evidence.

[SPROUT](https://arxiv.org/html/2511.19364v1) directly models detector responses and
powers and iterates verified inverse designs into training. Its million-example
acquisition rounds and CPU Finesse comparator differ from our exact GPU
autodiff regime. It motivates exact verification and separate feasibility
modeling; it is not evidence that training a surrogate today is cheaper than
using the four approved exact-search runs.

Read with the [strategy reset](2026-09-21-round3-strategy-reset.md),
[learning-data audit](2026-09-21-learning-data-readiness.md),
[optimizer history](2026-09-21-optimizer-alternatives.md), current `STATUS.md`,
and the normalized experiment catalog. No source, job, submission or historical
outcome was changed by this review.
