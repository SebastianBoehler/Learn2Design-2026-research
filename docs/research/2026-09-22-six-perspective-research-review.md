# Six perspectives on the next Learn2Design search architecture

September 22, 2026. Six independent reviews and synthesis ran from
**14:52:38 to 15:19 UTC** (over 26 minutes), followed by a contract-wording audit.
This is a prospective
research synthesis, not a launch plan. It uses completed evidence through the
QN/BASIN closure; no overnight RELAX/EXCHANGE/SPG/MATURE result was assumed or
queried. The user requested first-principles reasoning, systems thinking,
problem-solving and the competition's meta-learning objective across all reviews.

## Main conclusion

The best-supported problem formulation is **learning and executing a finite-budget
search policy across detector topologies**. Its decisions include where to start,
which coordinates and update rule to use, how long to refine, and where to spend
remaining time. A more elaborate optimizer is not automatically a better policy.

There is meaningful headroom, but no demonstrated Adam ceiling. Fixed proposals
plus Adam reached -0.206510 on 423 versus native +0.356683. The same fixed policy
lost on 424. This supports investigating discovery and downstream refinement
jointly, with topology-dependent effects, rather than assuming one universal
local update can explain every loss curve.

Two complementary investments look strongest: improve the **joint distribution
of starting regions**, and learn or design **the value of further search from a
state**. Geometry, physical constraints and hardware cost can make either work
better. They are mechanisms to test, not prerequisites that lock us into the
current implementation or rule out a completely different architecture.

## Independent reviews and the fields they contribute

| Perspective | Main contribution | Detailed note |
|---|---|---|
| Gravitational-wave physics + ML | Joint power/detuning/squeezing structure; explicit physical-constraint search | [Physics](2026-09-22-review-physics-foundations.md) |
| GPU/kernel systems | Price actual useful work; derivative-informed local models and cheap learned updates | [Systems](2026-09-22-review-systems-foundations.md) |
| Mathematics/geometry | Guard coordinate transforms; batched subspace trust regions and smoothing continuation | [Mathematics](2026-09-22-review-mathematics-foundations.md) |
| ML/meta-learning | Joint proposal distributions trained for refinement utility; matched action-value labels | [ML](2026-09-22-review-ml-foundations.md) |
| Waves, flows and inverse problems | Distinguish physical interference from optimization/probability flow; test transferable structure | [Waves and flows](2026-09-22-review-waves-and-flows.md) |
| Sequential decisions/metareasoning | Incumbent-relative continuation value and the opportunity cost of allocating search time | [Decision theory](2026-09-22-review-sequential-decisions.md) |

Each brief required a complete policy, actual public-interface mapping, runtime
cost, a predicted observation, a falsifier, a matched contrast and a learning
role. Initial reviews were independent; the synthesis and subsequent critique
compare them. These are analytical perspectives, not claims of human credentials.
The four original roles remain the core; additional fields are useful when they
answer a concrete unresolved question rather than adding more persona text.

## New observations from already retained data

**Cost is part of the algorithm.** A reproducible re-analysis checked all 244
QN/BASIN evaluation shards. In QN, median composite batch-end gaps were about
0.493/0.437 seconds for gradient batches of four and 0.955/0.843 seconds for value
batches of eight on 423/424. They include evaluation, host work, synchronization
and recording. They are not kernel profiles or a measure of padding's causal
cost. Still, a policy cannot assume its extra value trials are nearly free.
[Procedure and hashes](evidence/2026-09-22-systems-batch-gaps.json).

QN accepted about 95.5%/90.3% of chain slots at its iteration decisions while its
best feasible value plateaued early. The explanation "line search never accepts"
is contradicted. That does not identify which accepted directions were useful.

**Compression exists, but does not explain the ranking by itself.** Deterministic,
hash-checked late-shard samples show roughly 16–27% of QN coordinates and 29–36%
of BASIN coordinates within 1e-6 of normalized bounds. QN's sampled logit gradients
are not uniformly tiny. Some BASIN423 coordinates even round to exact sigmoid
endpoints. This makes guarded coordinate diagnostics worthwhile, but stronger and
weaker policies both exhibit compression. It does not prove SPG will win or reveal
the missing fixed+Adam path. The mathematics note specifies masks and limitations;
the parent independently reproduced its late-sample numbers.

**The learning unit is a task, not a row.** The dataset recheck agrees with the
prior audit: 29,650 endpoint rows, 12,437 exact topology strings, with one group
having 2,878 rows. There are 28,863 size-3 and 787 size-4 entries. Exact strings
still need canonical-equivalence/lineage auditing; neither count is a guaranteed
independent-task count. Random row splitting would give misleading validation.
[Existing data audit](2026-09-21-learning-data-readiness.md).

**Power derivatives are potentially available through the legal interface.**
The post-logging public `value_function_aux()` returns a JAX-compatible function.
Differentiating floating-point power outputs is a possible lawful construction;
standard `value_and_grad_aux()` does not itself return those Jacobians. No accuracy,
GPU-memory or runtime benefit was tested here. Boolean feasibility is not a
smooth constraint residual, and clipped penalty is not signed power clearance.

**A portfolio must fit one clock.** Taking the better of two completed four-hour
runs is an eight-GPU-hour oracle, not a demonstrated four-hour mixture. A protected
static portfolio is the useful first test of complementary failure patterns.
Its reduced work per constituent can remove the maturation that made either good.
The decision reviewer gives explicit shared-clock controls and real continuation
label costs before proposing a learned allocator.

**Optical waves and optimization flows are different objects.** Coherent
interference motivates coupled proposals and sensitivity to coordinates; it does
not certify a particle-flow algorithm. Resonance-based inverse-design methods
requiring complex scattering responses cannot be imported through our scalar/aux
interface. Multi-island consensus transport is instead a distinct, testable
proposal mechanism with protected refiners and an equal-cost no-attraction control.

## Why the curves can change so much

A compact mathematical formulation is

`min_phi E_task [ min { L_task(x_t) : t <= 14400, x_t physically feasible } ]`,

where the policy with parameters phi chooses proposals, updates and allocation,
and its computation consumes the same clock. The online state includes optimizer
memory, population history, feasible incumbent and remaining time, not just x.

There are at least four competing explanations for a policy effect:

1. It reaches different useful regions through initialization or branching.
2. Its coordinates, memory, noise and update rule move differently within them.
3. It preserves or interrupts trajectories with delayed returns.
4. It spends a different fraction of the clock on useful exact search.

Whole-policy comparisons establish their combined effect. They do not assign the
improvement to one component. The appropriate follow-up is a discriminating
contrast selected after seeing the mechanism traces, not a guessed explanation.

## Candidate directions and what would admit them

| Direction | Complete-policy idea | Needed evidence before choosing a campaign |
|---|---|---|
| Joint learned proposals | Public topology/component context conditions a multimodal full-vector sampler; exact screening and sustained refinement score it | Intact joint structure beats simpler/marginal-matched proposals after charged refinement; task-disjoint evaluation |
| Incumbent-relative allocation | Compare continuing, proposing and changing dynamics by probability/magnitude of improving the final portfolio incumbent | Actual matched state forks with frozen downstream policy, not imputed unchosen outcomes |
| Constraint-aware search | Model sensitivity and signed power margins separately, use bounded normal/tangential or filter steps, retain exact feasible archive | Competitive boundary conflict and affordable, accurate public aux derivatives |
| Batched local geometry | Persistent regional/subspace models use existing derivatives and one full trial wave instead of serial masked searches | Useful model prediction/acceptance and full-budget gain after extra value/model costs |
| Smoothing/transport | Temporarily alter the proposal or estimated descent field while retaining original-objective scoring and later exact refinement | Clear advantage over an equal-cost perturbation control; no unsupported analogy to optical flow |
| Learned local update | A compact stateful model changes population dynamics at low online overhead | Diverse real training tasks, stable long horizons and gains beyond tuned analytic updates |

These are prospective families, not six ready implementations or promises of
novelty. Several were previously discussed and deferred. The changed evidence
and the missing prerequisite must be named when reopening them. A review vote
is not performance evidence.

## The important disagreement: what should we learn first?

The physics/ML reviewers favor learning coherent proposals, because endpoint
examples already exist and fixed423 demonstrates proposal-stage leverage. Systems
also considers learning the update rule, because gradients are paid for and the
online policy can be small. Decision-theoretic learning instead asks which use of
remaining time changes terminal utility.

My priority is to build on available data without pretending it supplies missing
labels: use the endpoint corpus for a joint proposal prior; acquire actual
post-refinement outcomes to train its utility and a later allocator. A fully
learned optimizer is a higher-acquisition-cost parallel research branch. This is
an engineering priority, not a rule excluding another design that offers a clearer
mechanism and cheaper decisive test.

Learning one intervention at a fixed time is initially easier to validate than
repeated switching: its labels can share a frozen continuation policy. Once the
future policy changes, old action-value labels need not remain valid. Inference
cost and the opportunity cost of displaced trajectories belong in the comparison.
Unused competition time has no intrinsic reward; external research compute cost
is a separate experiment-selection consideration.

Cross-review resolved three ambiguities. The first learned-prior comparison now
preserves the exact frozen native coordinate chart and inner solver; changing
geometry simultaneously would obscure the proposal effect. Systems regional
models and mathematical subspace trust regions are related candidate designs,
not independent empirical confirmation. Finally, observed coordinate compression
does not establish physical power-boundary obstruction: that diagnosis still
needs signed-margin evidence.

## Short-run verdicts and context cleanup

The user explicitly reopened ideas previously stopped only by short performance
screens. They remain **untested at four hours**, not disproved. Old measurements,
mechanism failures and campaign decisions remain intact. Complete QN/BASIN losses
retain their actual four-hour scope. See the [context audit](2026-09-22-context-cleanup.md)
for verified EXP075/076R/121 examples and the changes to default agent context.

A pilot can check whether a method runs, activates, stays numerically valid and
fits memory/time. Early score alone does not answer the competition-horizon
question. Conversely, a smooth convergence curve or asymptotic theorem does not
promise finite-budget success. Selection should leave room for late returns.

## What to do after the overnight evidence arrives

1. Validate all eight arms, including missing/failed/skipped outcomes, exact source,
   complete curves and activation. Compare to both native and fixed+Adam.
2. Use the outcomes to choose a bottleneck, not simply the next optimizer name.
   A RELAX/MATURE gain motivates admission/continuation contrasts; EXCHANGE needs
   a matched exchange-on/off test; SPG needs geometry versus added-evaluation and
   restart contrasts. These are conditional suggestions, not new frozen gates.
3. Select a small diverse set of full policies, including short-only historical
   ideas where a four-hour test could resolve an important question. Reserve
   replication and untouched topology groups as well as architecture exploration.
4. For learning, establish topology/lineage splits and real downstream labels
   before a larger model. Keep the strongest validated algorithm available while
   experimenting; never make submission authority an implication of a research win.

No new GPU run, cloud check, source change to submitted jobs, cleanup, heartbeat
or competition submission occurred in this research/context-cleanup block.
