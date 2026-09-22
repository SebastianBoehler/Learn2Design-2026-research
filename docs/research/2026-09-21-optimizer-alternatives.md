# Solver alternatives for the Round 3 reset

Research note, September 21, 2026. No implementation, cloud action or experiment
launch performed for this note. Recommendations require a frozen protocol and
public-interface preflight. Evidence closure and scheduling are handled separately.

## Decision

Investigate a population global/local hybrid first, a materially different
coordinate-space local solver second, and exact curvature only after a cost
probe. Do not spend the next allocation on another late single-incumbent BFGS
relay. Changing algorithms is reasonable; assigning arbitrary clock percentages
to several algorithms is not evidence that they complement one another.

No available result identifies a method likely to guarantee top three. The goal
is a large, transferable full-budget gain over contemporary native and submission
controls. A small mean on our development panel cannot predict hidden rank.

## What has and has not been tested

- Recent strong-reference campaigns mostly retain parallel Adam and donor search.
  Older work did test other algorithms: the all-history synthesis records Adan
  reversals, incomplete EXP019 L-BFGS, and incomplete EXP070 CMA evaluation.
- EXP082 is a genuine negative for a curvature hybrid: its single-archive BFGS
  relay lost all three four-hour pairs, mean delta +0.482575. Its comparator was
  submission48, not today's native population. It switched at 70% of the clock,
  spent at most 10% on BFGS, then resumed fresh Adam. This rejects that allocation
  and implementation on that panel; it does not measure bounded, population-wide
  L-BFGS-B throughout the search.
- EXP070 used 25% random-start BIPOP-CMA then 75% single-chain clipped Adam from
  one feasible elite. Its timeout did not establish scientific inferiority.
  Repeating that recipe would also repeat a weak historical comparator and discard
  today's donor initialization and population diversity.
- The stalled-chain intervention activated, lost both short pairs, and narrowly
  won one reused four-hour pair. This shows horizon reversal, not that arbitrary
  replacement or a bigger restart budget is beneficial.

Local sources: [all-history synthesis](2026-09-19-all-history-synthesis.md),
[EXP082 terminal](../../research_artifact/evidence/reports/exp082_terminal_2026-09-06.md),
[EXP082 protocol](../../lab/experiments/exp082/preregistration.md),
[EXP070 protocol](../../lab/experiments/exp070/preregistration.md),
[strategy reset](2026-09-21-round3-strategy-reset.md).

## 1. Adaptive population proposals plus exact Adam refinement

**Hypothesis:** native donor perturbations miss useful correlated directions;
an adaptive proposal distribution can discover additional productive regions
while exact gradients remain the economical refinement engine.

Use bounded, normalized coordinates and CMA-ES ask/evaluate/tell to produce a
pool, retain multiple distinct feasible designs, then refine through the native
population machinery. Keep the native donor screen, incumbent archive and
four-hour schedule explicit. Proposal work displaces ordinary search time; it is
not free. A bounded initial insertion is the first feasibility test. Persistent
islands with repeated propose/refine/archive cycles are a larger architecture
hypothesis if that evidence warrants development.

CMA-ES adapts covariance and step size from ranked samples. The original restart
paper demonstrates benefits on some multimodal benchmark functions and losses on
others; this is mechanism precedent, not Learn2Design evidence. Full covariance
adds dimension-dependent matrix work and requires enough generations to learn.
Sources: [Hansen tutorial](https://arxiv.org/abs/1604.00772),
[Auger and Hansen IPOP paper](https://cma-es.github.io/cec2005/cec2005ipopcmaes.pdf).

**First contrast:** complete native N, hybrid C, and an allocation-matched
nonadaptive donor-proposal control U. C versus N measures whole-policy value;
C versus U tests whether distribution adaptation buys more than the extra
proposal stage. Same source assets, runtime, topology/optimizer seeds and
initial pool; retain actual proposal pools and selected-start fingerprints.
Do not require equal total evaluated points for the full wall-clock comparison.

**Admission evidence:** valid finite proposals, actual distribution changes,
more than one selected lineage, and measured proposal/setup overhead. A few
generations or a good raw minimum alone do not establish useful adaptation.
Triage broken/grossly harmful implementations; reserve full four-hour pairs to
decide performance. Confirm any winner on topology-disjoint tasks and balanced
repeats; matched starting seeds do not remove runtime trajectory variability.

**Implementation requirements:**

- Use `Objective.bounds` and public parameter conversion. Do not hard-code a
  sigmoid inverse unless the deployed space contract explicitly fixes sigmoid.
- Use fixed supported evaluation batch shapes. EXP070 warms batch20 but evaluates
  varying BIPOP populations directly, inviting extra compilation/memory costs.
- Preserve `ask` candidates and give `tell` the corresponding fitness. The pycma
  documentation warns that modifying asked solutions interacts with boundary
  handling. Do not silently clip/replace them with refined descendants.
- To rank a starting point by its post-refinement quality, explicitly define the
  composed fitness F(x) as a fixed refinement from x; report F(x) against original
  x and retain lineage. That is a separate, costlier hypothesis, not ordinary CMA.
- Record all actual Objective-evaluated candidates and feasibility, not just
  CMA's winner. Preserve the best feasible incumbent even if CMA fitness ranking
  uses the unchanged penalized scalar objective.
- Predefine ordinary convergence behavior and remaining-budget policy. Historical
  EXP070 raises if its final restart converges before the 25% boundary; do not
  inherit this as a scientific failure condition in a new architecture.

Sources: [official pycma ask/tell API](https://cma-es.github.io/apidocs-pycma/cma.evolution_strategy.CMAEvolutionStrategy.html),
[historical EXP070 source](../../lab/experiments/exp070/optimizer.py).

## 2. Native proposals plus bounded L-BFGS-B population refinement

**Hypothesis:** the existing parameter map and local step geometry limit useful
progress in already promising regions. Optimize normalized physical coordinates
with box bounds, rather than merely replacing Adam in the same saturated map.
Preserve multiple search starts and the feasible archive.

L-BFGS-B keeps limited curvature history and handles box bounds. It needs exact
gradients and line-search trials; it does not independently enforce the optical
feasibility conditions. Keep the supplied scalar objective and logged feasibility.
Source: [SciPy L-BFGS-B](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-lbfgsb.html).

**First contrast:** matched saved starts across several development topologies,
continued native Adam, Adam in normalized bounded coordinates, and L-BFGS-B in
those coordinates. This separates coordinate-map improvement from solver choice.
Do not select only starts retrospectively known to plateau. Include feasible and
recovering starts, early and later checkpoints, with fixed equal wall-clock tails.
Save Adam state for native continuation; do not give its control an unnecessary
moment reset. Follow with complete policies if local gains survive cost.

**Costs and rejection conditions:** line searches can consume many value/gradient
calls; scalar SciPy callbacks synchronize GPU work and can lose native batch
throughput. Measure trials per accepted step, loss/feasibility trajectory and
improvement per second. A lower gradient norm or fewer iterations is insufficient.
This branch earns a larger study only through useful gains across checkpoints,
not the old EXP040 self-improvement diagnostic.

A direct Optax L-BFGS implementation is possible in mapped space but has separate
logging/compile risks. Its official documentation recommends suitable line search
and reusing line-search values/gradients; that does not remove their cost or make
the mapped problem globally convex.
Source: [Optax L-BFGS](https://optax.readthedocs.io/en/latest/_collections/examples/lbfgs.html).

## 3. Population exploration plus limited trust-region refinement

**Hypothesis:** measured negative curvature or ill-conditioning makes first-order
refinement waste substantial time on selected regions. Test trust-krylov or a
bounded trust method only after measuring derivative costs on this simulator.

SciPy trust-krylov accepts Hessian-vector products, but is unconstrained: it
cannot simply receive physical box bounds. It must operate in a valid mapped
space, or a bounds-capable method such as trust-constr must be chosen. Neither
method turns optical feasibility into a solved constraint without additional
documented constraint functions and derivative semantics.
Sources: [SciPy minimize method contracts](https://docs.scipy.org/doc/scipy/reference/generated/scipy.optimize.minimize.html),
[trust-constr](https://docs.scipy.org/doc/scipy/reference/optimize.minimize-trustconstr.html).

The public Objective exposes exact Hessians and a JAX-compatible value callable,
but no dedicated logged Hessian-vector-product method in the local reference.
JAX can compose forward and reverse differentiation to compute HVPs without a
dense Hessian. This establishes mathematical/API feasibility, not measured memory,
timing, differentiability of every simulator branch or evaluation-accounting
readiness. Source: [JAX autodiff cookbook](https://docs.jax.dev/en/latest/301/cookbook.html).

**First test:** at matched retained points, verify finite Hessian/HVP output and
directional consistency; measure warmed and custom-compile cost, peak memory and
time per product relative to value+gradient. Then a bounded equal-time local
comparison against Adam and the L-BFGS-B candidate. Do not allocate a full
four-hour trust campaign before the derivative/recording contract works.

## Public API readiness applies to all three

Use only the supplied Objective. `bounds`, `n_params`, `problem_spec` and
`optimization_pairs` are public context. `value_function*` getters and evaluations
require `start_logging()`; custom JIT compilation then consumes scored time.
Objective-provided warmup is different. Every line-search trial can contain the
winning feasible design, so retain its actual parameters, loss and aux; repeating
the previous point to imitate an evaluation count is not faithful evidence.

The checked-in L-BFGS example retrieves its raw callable and compiles/evaluates
before logging, then duplicates prior-point logs for internal trials. The checked-in
SciPy BFGS adapter also retrieves its callable before logging. These examples are
not drop-in compliant templates under the current competition lifecycle. The CMA
example reads the wrapped `problem`; use documented Objective context instead.
Do not alter these historical/upstream files as part of experimental preparation.

Sources: [submission contract](../submission.md),
[Objective API](../dfbench/Objective-API-Reference.md),
[L-BFGS example](../../learn2design/example_algorithms/lbfgs_gd.py),
[BFGS example](../../learn2design/example_algorithms/scipy_bfgs.py),
[CMA example](../../learn2design/example_algorithms/pycma_cmaes.py).

## Connection to meta-learning

Collect proposal lineage, local-solver choice, checkpoint state and downstream
best-feasible improvement per time tranche. This can support a learned proposer
or solver selector later. Endpoint designs alone do not identify the best action
from a given state. The first unconditional hybrid must beat strong unconditional
controls before a contextual model can claim added value. Keep topology/lineage
splits outside training, retrieval and hyperparameter selection.

The next study should answer one uncertainty well within its compute cap. It is
acceptable to compare a complete new policy before ablation, but report its scope
accurately: CMA proposals plus native Adam is a global-search hybrid test, not an
exhaustive redesign or a test proving that Adam is the bottleneck.
