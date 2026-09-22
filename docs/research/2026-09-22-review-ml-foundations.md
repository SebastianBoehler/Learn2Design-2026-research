# ML foundations review: learn the complete four-hour search

Independent ML/optimization review, September 22, 2026. Research block began
15:02 UTC. This is a proposed research program, not an experiment authorization,
trained model, submission change, or prediction of competition rank.

## Decision and evidence

The outer objective is the expected **best physically feasible logged loss by
14,400 scored seconds**, averaged over unseen topologies. It is not average
proposal quality, convergence rate, surrogate accuracy, or early learning-curve
area. Negative losses make percentage comparisons across zero inappropriate.

Two coherent approaches deserve development:

1. **Structured amortized global search:** learn a joint, multimodal distribution
   of starts whose *refined population* has a good terminal result.
2. **Finite-horizon algorithm selection:** learn the terminal value of an actual
   intervention versus continuing from the same complete search state.

These are different learning problems. Endpoint examples can initialize the first;
they do not identify the counterfactual action values required by the second.
Neither assumes a learned prior or useful action-value model already exists.

Observed on reused development cases 423/424: native endpoints are
0.356683/0.151675; fixed+Adam gives −0.206510/0.187245; BASIN gives
0.332261/0.160931; QN gives 0.667315/0.415228. Thus the tested Adam refinement can
reach a negative result, fixed proposals have heterogeneous effects, and these
particular complete QN/BASIN policies are not established improvements.
The winning fixed refinement coordinates were not recorded. Its physical basin
or causal trajectory cannot be reconstructed from scalar curves alone.
Sources: [current state](../../STATUS.md) and
[evidence synthesis](2026-09-22-evidence-synthesis-and-transfer.md).

Inference, not proof: allocating probability to useful regions may matter more
than marginally improving starting merit. On case 415, CMA's better raw proposal
merit accompanied a worse four-hour endpoint than fixed proposals. This motivates
post-adaptation utility; it does not prove raw merit is useless or identify the
best representation. Overnight RELAX/EXCHANGE/SPG/MATURE outcomes remain pending
retrieval and are not used here.

## What the available data can support

The public corpus has 29,650 rows and 12,437 exact topology strings. The current
root audit reports 28,863 size-3 rows and 787 size-4 rows. Median examples per exact
topology is one; the largest group has 2,878. There are 2,171 initialization links
and 823 negative endpoints. Exact strings are not an audit of graph equivalence
or independent tasks. See the [data audit](2026-09-21-learning-data-readiness.md).

This is enough to investigate shared structural representations and a proposal
prior. It is not direct evidence that each topology has a well-sampled multimodal
solution distribution. Inferring such distributions requires cross-topology
sharing, an explicit assumption to validate. Large groups must not dominate the
training objective merely because they contain many related rows.

Reserve topology/lineage groups **before** representation or architecture choice.
Include known graph-equivalent topologies in the same group; resolve equivalence
before claiming topology-disjoint generalization. Split preprocessing, retrieval,
model training, and selection together. Keep 423/424 as development anchors, not
fresh confirmation. Report size-3 interpolation and size-4/structural transfer
separately; row-random splits would badly overstate evidence. Normalize using
training data only. Do not condition on a new topology's saved sensitivity or
power response unless that response is acquired legally inside its scoring clock.

## Approach A: a joint proposal distribution trained for adaptation

**Hypothesis.** Useful parameter combinations transfer through public component
and connection structure; representing several coupled solution modes gives a
four-hour population better support than either a single predicted mean or
independent coordinate perturbations.

**Offline representation.** Encode the documented `problem_spec` and aligned
`optimization_pairs`, parameter bounds, component/property roles, and explicitly
available frequency context. Preserve coupled parameter groups. Use a shared
latent variable across the full parameter vector; a product of independent
marginals cannot represent arbitrary cross-component correlations. Do not assume
access to optical field matrices, hidden simulator state, or exact symmetries.

A concrete first model is a graph-conditioned mixture with eight latent modes
and a shared-latent autoregressive bounded-parameter decoder. A conditional flow
is an alternative implementation, not an extra component to add automatically.
Begin with endpoint likelihood, weighting topology groups rather than raw row
counts; retain a distribution rather than regressing to a mean solution. Do not
train exclusively on the 823 negative examples or equate mixture labels with
proven physical basins. Measure duplicated outputs and mode collapse directly.

**Learning target.** Endpoint likelihood is only pretraining. Collect legal
training-task searches with retained start coordinates, solver states, timings,
feasibility, and eventual best feasible result. Associate a start with the result
of its specified refinement procedure and remaining time; an arbitrary endpoint
is not necessarily a local optimum. Ultimately select/update the proposal policy
using the terminal best of its *whole population*, not mean quality of individual
samples. Correlated promising starts can still make a poor portfolio.

Use complete four-hour training/validation outcomes for the final policy choice.
Short differentiable unrolling may provide an auxiliary learning signal, but its
loss is not a replacement for that objective. Full unrolling through the detector
is not assumed cheap or necessary: supervised return prediction and an outer
black-box search over proposal-policy parameters are viable first implementations.
Historical traces without coordinates cannot become invented training pairs.

**Complete online candidate for preregistration.** After permitted warmup and
`start_logging`, execute the verified 1,024-point reference initialization and
retain its sixteen selected starts. Generate 64 starts from each of eight learned
modes and evaluate all 512 using the same exact Objective/merit convention.
Use eight predeclared reference slots plus the best observed start within each
learned mode. This deliberate 8+8 population tests transfer while preserving broad
reference coverage; it is not an error fallback. No response-dependent free work
occurs before logging.

At the sixteen-start handoff, resume the exact native `N` inner solver used by
FIXED-REPLICATION-002 controls: original SHA256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`,
instrumented fork `b142e6dfd1e38d777ea13b9f679d520613f0c7b55b3428ca671b3e76096008b6`,
with `correction_age_enabled=false`, bound in
[the control manifest](../../lab/architecture_search/prior.json).
Preserve its coordinate representation, chain rule, boundary handling, moments,
learning-rate clocks, halving, kicks and restart policy verbatim. This supersedes
the earlier underspecified fixed-width Adam sketch; it makes no claim of numerical
stability or optimizer optimality. Only the initial handoff population changes.
Retain every completed feasible evaluation, including screening, and charge both
screens, generation, inference, compilation and recording to the same clock.

**Cost and falsifier.** First compare this policy to that exact native refiner
with reference-only starts and to the strongest complete fixed+Adam reference. Count the extra 512 calls and model inference honestly; equal proposed
point counts are not equal time. On reserved topology groups, complete matched
four-hour runs with repeats and report per-case deltas, equal-case mean and worst
harm. Better likelihood, initial merit or diversity with worse terminal utility
falsifies this policy's claimed value. A subsequent matched ablation can separate
representation, learned support and population allocation. Two development cases
cannot establish generalization.

**Primary-source transfer.** [GLENS (2026)](https://arxiv.org/html/2606.00366v1)
learns multimodal neighborhoods from solver iterates and predicts refinement
behavior. Its demonstrated goals include fast convergence and diverse local
optima on parametric benchmark/robotics families. Transfer the use of solver
outcomes and neighborhood information; do not inherit fixed-family coverage,
convergence labels, or its objective as guarantees for variable detector graphs.
Existing unrecorded iterates are not free data augmentation.
[Learning warm-starts](https://arxiv.org/abs/2212.08260) trains through a fixed
solver horizon for quadratic optimization; it supports post-adaptation training,
not convex guarantees for this nonconvex detector problem.

## Approach B: one learned intervention with complete continuation labels

**Hypothesis.** At a given point in the search, some populations benefit from
fresh support while others need uninterrupted maturation. A learned decision can
outperform applying either intervention uniformly across topologies.

This is a finite-horizon metareasoning problem. State includes the entire
population's incumbent and feasibility history, ages, optimizer memories, recent
progress and events, throughput, public task context, and remaining wall time.
GPU batch coupling means individual chains are not independent equal-cost arms.
Monotonicity of best-so-far loss does not imply diminishing returns or smooth
learning curves.

**First complete policy.** Run a frozen reference sixteen-chain search for
90 scored minutes. Exactly once, select among: continue all chains unchanged;
replace four predeclared eligible slots with fixed proposals; or replace those
slots with Approach A's learned proposals. Require valid trained proposal weights
before including the third action; otherwise preregister only the first two.
Every replacement resets the complete associated optimizer state. Preserve all
other state. Refine until 14,400 seconds, with no second learned decision.
The replaced subset/ranking rule and proposal count must be frozen with the
policy; the learner chooses an action, not an unbounded collection of hidden knobs.

**Training target and acquisition.** On training topologies, fork the exact same
90-minute state, including parameters, memories, ages, RNG and archive. For each
action, execute its frozen continuation to the four-hour endpoint. Learn the
conditional distribution of terminal feasible best loss, or the paired terminal
improvement over continuation. Separate failure to produce a feasible point from
finite loss; never manufacture a large numerical label or infinite difference.
These matched forks are additional research work requiring their own approved
schedule. Observing a replacement descendant does not reveal what its removed
parent would have achieved.

Start with a small calibrated ensemble on these measured state/action features;
architecture sophistication cannot compensate for missing counterfactual labels.
Choose actions by predicted terminal utility, with uncertainty assessed on held-out
topology groups. A single decision is intentional: labels under a fixed later
policy remain applicable only when that continuation's source, parameters and
clock semantics match deployment. Historical action labels under another future
policy are not interchangeable. A repeatedly acting controller requires later-
policy conditioning or sequential retraining; one-step returns do not justify
arbitrary repeated intervention.

**Cost and falsifier.** The 90-minute point includes initialization and inference
is charged. Preserve actual H100/A100 runtime context; matching iteration counts
is insufficient. Evaluate the frozen learned selector at four hours against
always-continue, each fixed intervention, and a preregistered random selector.
A learner that forecasts well but fails to improve complete endpoint utility
has not earned its deployment cost. Improvement over only a poor fixed action is
insufficient; establish benefit over the best complete simple policy. No early
loss gate may discard candidate runs intended to answer this comparison.

**Primary-source transfer.** [Learning to select computations](https://arxiv.org/abs/1711.06892)
provides a metalevel value-of-computation formulation, not a detector result.
[ifBO (ICML 2024)](https://proceedings.mlr.press/v235/rakotoarison24a.html) demonstrates
amortized learning-curve inference and freeze/thaw allocation. Its HPO curve prior
is not automatically calibrated for signed, event-driven feasible search curves.
[CFBO (2025)](https://arxiv.org/html/2510.21379v1) explicitly trades performance
against a budget penalty and permits early stopping. Our competition's objective
has **no reward for leaving its four-hour allowance unused**. Transfer opportunity
cost between actions, not an invented preference penalty on using time.
[Lin et al. (2025)](https://arxiv.org/html/2508.14818v1) found predictive halving
non-Pareto in their study once acquiring full training curves was counted. This
is a reason to account for label acquisition, not proof that our selector fails.

## Reopen horizons, preserve measurements

EXP121 tested its selection candidate at 45 minutes, although it contained
four-hour reference work. Its negative gate is not a four-hour candidate result.
Reconsider short-only proposal/role-prior/surrogate branches on the same basis,
checking their actual executed horizons first. Preserve old raw data and gates;
change the scope of the claim, not the historical measurement.

QN here and the historical late BFGS relay do have negative complete comparisons.
Those constrain the tested configurations, not every second-order architecture.
Short tests still establish implementation correctness, activation and measured
cost. They cannot alone reject a family at the competition horizon. Severe API,
leakage or execution defects must be corrected before a new scientific comparison.

[SPROUT](https://arxiv.org/html/2511.19364v1) is directly relevant detector research,
but its surrogate acceleration comparison uses CPU simulation and finite-
difference gradients with fixed discrete structure. It does not establish an
advantage over our exact batched gradient evaluator or unseen variable topologies.
A full-budget surrogate-assisted architecture remains a question; a cheap
predictive fit and a short failed pilot do not answer it.

## Recommendation and boundary

Prioritize Approach A's representation/data-split audit and honest proposal model
first; the public corpus already supplies a relevant pretraining resource.
Instrument future approved training searches for Approach B's matched continuation
labels. Keep online scoring cost separate from, but do not hide, offline research
acquisition/training cost. Both approaches obey the supplied public Objective and
require full-budget topology-disjoint confirmation before promotion.

Useful academic search terms: amortized global optimization; solver-conditioned
multimodal generation; post-adaptation utility; memetic search; finite-horizon
algorithm selection; computational metareasoning; contextual semi-Markov control;
topology-disjoint meta-learning; counterfactual continuation value; and
multi-fidelity selection bias. The terms identify mechanisms and assumptions,
not evidence that this competition has already been solved.
