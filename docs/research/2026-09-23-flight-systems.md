# Flight systems review: spend exact derivatives on decisions that change the search

September 23, 2026. Independent GPU/JAX persona. Research only: no Objective
calls, cloud access, scoring or changes to completed campaigns. This review uses
the common [complete incumbent packet](evidence/2026-09-23-complete-incumbent-curves.json),
all eight overnight arms and four native/fixed controls. Its scalar reconstruction
is hash-verified; full new-arm array replay remains outstanding. Submission 213
is unchanged. The proposals below are full four-hour policies, not launch authority.

## Evidence and competing explanations

Lower is better. These cutoffs are reconstructed from all incumbent improvements.

| Policy/case | 60 min | 120 min | 240 min | Last gain, min |
|---|---:|---:|---:|---:|
| Native423 | .447139 | .403145 | .356683 | 238.02 |
| Fixed423 | .462334 | .120317 | -.206510 | 239.87 |
| RELAX423 | .459483 | .435842 | .430631 | 236.52 |
| EXCHANGE423 | .477479 | .463887 | .402978 | 239.17 |
| SPG423 | 1.787041 | 1.787041 | 1.787041 | 20.32 |
| MATURE423 | .458703 | .440009 | .431200 | 235.57 |
| Native424 | .258492 | .163463 | .151675 | 239.50 |
| Fixed424 | .413522 | .407746 | .187245 | 238.74 |
| RELAX424 | .197748 | .182723 | .158837 | 238.89 |
| EXCHANGE424 | .411328 | .411328 | .318798 | 239.85 |
| SPG424 | .579580 | .554781 | .547804 | 237.19 |
| MATURE424 | .233727 | .192416 | .156864 | 231.61 |

All new arms perform 1.05–3.47% fewer total evaluations than their native case;
all report zero padding. SPG nevertheless loses by +1.430358/+0.396129. Counts
mix values and gradients, so they are not equal useful-work or GPU-time measures.
They do rule out explaining the observed deficit by a large count/padding loss
alone. SPG accepts 4,506/58,400 slots on423 (7.72%) and 3,291/66,304 on424 (4.96%).
Its source reevaluates gradients even at unchanged rejected centers. Caching such
gradients is a real efficiency opportunity, but cannot establish that the direction,
coordinates or basin allocation is good. High acceptance is not sufficient either:
the earlier complete QN policy lost both cases despite high accepted-slot fractions.

RELAX424 beats native at60min and loses by120min. Fixed423 is behind native at60min
and strongly ahead by120min. EXCHANGE424 stays at .411328 through120min, then gains
late. MATURE's hour-long trial protection still loses both endpoints. Consequently
recent slope, feasibility rate, acceptance rate and a short prefix cannot alone
select the best four-hour policy or establish an Adam ceiling.

Competing bottlenecks remain (a) poor local coordinates/directions near physical
constraints, (b) insufficient probability of reaching useful basins, (c) destroying
valuable continuation state, and (d) expensive synchronization/recording. The packet
contains no GPU kernel profile and no counterfactual continuation. It cannot rank
these causes uniquely. RELAX423's 90.9% feasible fraction exceeds native's83.7%
yet its endpoint is worse: making more feasible points is not the target itself.

## Actual public execution surface

Read source: `lab/architecture_search/evaluation.py`, `recording.py`,
`quasi_newton.py`, `lab/projected_search/{solver,state}.py`, both landscape solvers,
MATURE state/solver, and installed `dfbench/core/objective.py`; checked against the
[Objective reference](../dfbench/Objective-API-Reference.md). The source adapter
chunks gradients into four and values into eight, converts results to NumPy,
retains every evaluated vector/gradient, and synchronously flushes JSON events.
These are possible host/synchronization costs, not measured dominant bottlenecks.
Do not interpret padding, device utilization or an inter-call interval as a causal
speedup estimate. Report compiled-call, host-update, recording and synchronization
costs separately in a future bounded mechanics probe.

`vmap_value_and_grad_aux` returns the derivative of total scalar loss; it does
not return power derivatives. After `start_logging`, `value_function_aux()` legally
supplies the mapped JAX callable. Its aux permits a wrapper differentiating selected
normalized powers and sensitivity; keep the original returned loss/aux for public
`log_evaluation`. No private field/optical matrix access or pre-clock custom JIT.
Synchronize completed transformed results before logging and budget admission;
never backdate a fused block's intermediate results. Fixed shapes prevent row-choice
recompilation but do not make extra reverse passes free. Preserve float64 first;
precision changes require a separate accuracy/feasibility study.

## Algorithm A: normal–tangential constrained multistart

**Hypothesis.** The scalar penalty direction mixes restoration and useful sensitivity
motion. Explicitly separating them may spend more steps moving along near-active
physical boundaries. Alternatives: feasible basins rather than constraint geometry
limit quality; public grouped-power switches invalidate the local Jacobian; or
extra reverse passes consume every gain. This is a constrained optimizer redesign,
not a claim that optical response is globally quadratic.

**Complete policy.** Use the same native public-context screen and16 starts, keeping
all16 lineages for14,400s. Work in native logit coordinates initially to avoid
conflating SPG's inverse-sigmoid scaling with the new constraint treatment. Keep
an exact feasible archive independent of the current iterate. Define
`r_j = p_j / threshold_j - 1`, and `V = max(0, max_j r_j)` using every returned
power group. Optimize public `sensitivity_loss`; use actual physical feasibility
and original returned loss for score recording.

At each center acquire sensitivity gradient and up to four power-gradient rows:
choose largest normalized residuals, with fixed-size indices and masks. Keep rows
for16 accepted moves, refreshing earlier if actual selected-power change differs
from the linear prediction by more than25% of `max(.01, predicted change norm)`
or a previously unselected constraint becomes the largest violation. These are
prospective constants, not learned truths. The selected rows need not capture every
constraint; exact trial checks always inspect all returned powers.

Compute a damped least-squares normal step reducing positive selected residuals,
then project a sensitivity descent step approximately into their Jacobian nullspace.
Use a strictly positive diagonal scale and Woodbury/small-Gram solves; cap the
combined logit infinity displacement at an adaptive radius initially .1, confined
to[1e-6,.5]. Infeasible centers accept a finite trial if V drops by at least1%
or it becomes physically feasible. Feasible centers accept only feasible trials
with sensitivity Armijo decrease (constant1e-4). Try at most two halvings per round;
otherwise retain center/derivatives and halve the radius. Double radius after a
full accepted step whose actual/model sensitivity reduction ratio exceeds .75;
shrink if below .25. Clear stale local models on nonfinite derivatives and fail
explicitly if a valid derivative cannot be obtained; do not silently switch solvers.

Feasible tangential directions may need a normal correction toward slight negative
slack; include target residual -.001 for selected near-active rows. This is a local
interior margin, not altered physical thresholds or guaranteed feasibility. Rank-
deficient rows use positive damping, never an assumed invertible J Jᵀ. Finish the
same16 searches through the full clock, with no short-loss killing or replacements.

**Cost.** With dimension d and k≤4, stored Jacobian O(16kd); low-rank algebra
O(16dk²+16k³), rather than a dense Hessian. The costly piece is sensitivity plus k
reverse sweeps and retained primal residuals. Cache derivatives only at unchanged
centers; stale Jacobians are approximate and need prediction-residual evidence.
Charge compilation, refreshes, trial values and host decisions. An acquisition
fraction near50% would materially reduce local continuation; it is a measured
tradeoff, not grounds for an invented free-derivative assumption.

**Signature/falsifier.** Record refresh seconds, all-constraint violation, boundary
crossings, model residual, accepted displacement, feasible improvement/second,
and lineages supplying incumbent gains. Correct power prediction plus poor final
scores falsifies this complete cost/geometry configuration. Bad directional checks,
OOM or failure to log real aux fails mechanics. A short loss deficit does neither.

**Controls and later cause.** Full4h paired423/424 first; compare against both native
and fixed, not just SPG. Repeat interesting small effects and include the submitted
mixed-clock reference on untouched topology groups. If useful, contrast identical
policy with selected-Jacobian geometry disabled while preserving trial budgets;
then independently vary restoration versus tangential projection. No one contrast
can identify both components. Meta-learning could choose rows/refresh times from
public roles, slack, local model error and remaining budget, trained on randomized
continuation contrasts rather than successful paths alone.

## Algorithm B: recombination followed by exact local relaxation

**Hypothesis.** Differences between independently refined individuals contain useful
correlated directions that isotropic RELAX/MATURE kicks miss. Fixed423's late gain
supports searching different starts, not this specific recombination mechanism.
Competing explanations are one fortunate start, loss of long maturation, collapse
of population differences, and invalid arithmetic across wrapped phase coordinates.

**Complete policy.** Initialize16 parent states from the same native screen. For the
first10,800 scored seconds, generate one offspring per parent using distinct indices
`child_i = parent_a + F*(parent_b-parent_c)` in legal unbounded/logit coordinates,
with F alternating .3/.8 by generation and fixed binomial crossover probability .5
(one guaranteed changed coordinate). This is a genuine learned-from-population
proposal direction; no simulator topology edits or presumed phase periodicity.
Cap each whole proposed logit displacement relative to its target parent to RMS1
without changing its direction. All randomness uses the separate proposal seed.

Give every offspring128 noisy-Adam updates using the native update rule before
parent–offspring selection; batch every16-point wave through gradient4. Evaluate
all states and log all feasible improvements. Maintain offspring's complete best
state, including its moments and age at those parameters. Replace each parent only
with its child's best physically feasible lower-loss state; among two infeasible
states compare actual maximum normalized power violation, then scalar loss. Parent
persistence prevents losing an already observed basin but does not preserve its
unspent continuation time. Log unique parents, diversity and parental contribution.

At10,800s, stop creating children, compare each current child's observed best with
its parent even if128 updates are unfinished, and refine the resulting16 states
through14,400s with native updates and preserved moments/ages. No extra finite-horizon
screen outside the scored budget; no scheduler decision from a short prefix. The
128-step selection pressure is part of the prospective four-hour algorithm and
may be wrong for delayed improvements—exactly what a complete trial must determine.

**Cost/signature.** Uses ordinary warmup paths and roughly the same expensive gradient
call shape as native; O(16d) parent/child/state memory plus archival evidence.
Generation/selection is cheap host algebra but must be timed. Unlike EXCHANGE, it
creates new correlated candidate vectors; unlike RELAX, it uses population differences
rather than isotropic perturbations. Favorable evidence is diverse new lineages
that become four-hour incumbents after substantial continuation. Low-cost children
that merely reproduce parents, erase diversity or never win after paying their
relaxation cost falsify this configuration. Tournament frequency is not justified
by asymptotic DE convergence.

**Controls/ablation/meta-learning.** Full4h423/424 with native/fixed, fresh paired seeds
and untouched cases before promotion. If promising, use exactly the same parents,
F norms, crossover masks, local-update budgets and selection, but rotate displacement
directions randomly: this tests directional information rather than more proposal
attempts. A second contrast varies relaxation lifetime, retaining full4h endpoints.
A learned F/crossover/lifetime policy needs actual offspring continuation labels,
not corpus endpoint loss alone; topology-disjoint training and inference cost count.

## Practical schedule direction and literature boundary

Implement B first if the travel schedule requires the lowest integration risk;
A deserves a separate bounded derivative-correctness/compile/memory probe followed
by full4h arms if mechanically valid. Their hypotheses are different enough for a
diverse schedule. Reserve complete native/fixed controls, then untouched cases or
repeats rather than filling every slot with cosmetic variants. Candidate prioritizing
is not permission for a particular lane count. At4h35 allocations, six serial slots
occupy27h30 per lane; seven occupy32h05 before queue/setup, beyond the stated30h30
travel window. Exact timetable belongs to the coordinator after concurrency/overrun
clarification. No automatic expansion or performance-driven offline rescheduling.

Requested centrally: Gill/Murray/Saunders2005 SNOPT (DOI10.1137/S0036144504446096),
for reduced-space constrained optimization assumptions/cost; Storn/Price1997 DE
(DOI10.1023/A:1008202821328), for population-difference mechanics. These sources were
requested, not yet read in full during this fresh pass. The prior systems full-text
review was read as earlier analysis, not as proof of current performance or as a
new reading of its cited articles. This report's specific policies are original
prospective designs derived from the inspected API and evidence, not literature
claims of superiority. Unretrieved full text must not hold up independent mechanics
or be represented as verified methods. No new numerical runtime measurements here.

## Local implementation refinement

`lab/flight_search/recombination.py` now implements B with one explicit interface
adjustment: infeasible tournament ordering uses the adapter's finite returned
penalty, because its result does not expose normalized individual powers. It does
not claim maximum-power ordering. Each child receives128 updates and a subsequent
evaluation before normal selection; an interrupted generation at10,800s uses only
already evaluated archive states. Tests cover donor distinctness, crossover/caps,
matching archive memory, coordinate resets, freeze/deadline behavior and exact replay.
These are local mechanics checks, not simulator performance results.
