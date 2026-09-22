# Full-text systems review: acquire useful physical information at a payable cost

September 23, 2026, Asia/Shanghai. Independent fourth-persona review. No cloud
inspection, Objective evaluation, runtime benchmark, implementation or submission
change. Evidence ends at the completed QN/BASIN and native/fixed comparisons;
overnight outcomes are unknown here. Current submission remains 213.

## Access depth and source basis

I read the authenticated rendered article bodies, not search snippets, for:

- [Cao, Mosk and Rotter, 2022](https://www.nature.com/articles/s41567-022-01677-x):
  transport/matrix formulation, generalized control, optical eigenmodes,
  Fisher information, and the linear-response limitation in the outlook.
- [Klimesch et al., 2026](https://www.nature.com/articles/s41586-026-10898-6):
  Box 1, simulator acceleration, surrogates, differentiation, objective design,
  and simplification.

The ignored local extracts match both SHA-256 hashes in
`run_data/literature-access-20260923/access.json`; the tracked
[access manifest](evidence/2026-09-23-fulltext-access.json) preserves provenance.
These are full HTML bodies, not verified PDFs. Equations cited below are present
in the extracted rendered text. Additional primary reading: open full text of
[SPROUT](https://arxiv.org/html/2511.19364v1), sections 2.3–3.2 and appendices C–D;
JAX's public [VJP reference](https://docs.jax.dev/en/latest/_autosummary/jax.vjp.html),
[linearize reference](https://docs.jax.dev/en/latest/_autosummary/jax.linearize.html)
and [autodiff cookbook](https://docs.jax.dev/en/latest/notebooks/autodiff_cookbook.html).
No further institutional-access request is needed for this recommendation.

## What full text changes

Cao et al. make the response-operator assumption explicit. Their information
operator is F_alpha = (partial_alpha S)^dagger (partial_alpha S), with input-state
information phi^dagger F_alpha phi. The identity with the square of the generalized
Wigner–Smith operator additionally requires unitarity. These results concern
linear input/output fields with an available response matrix and derivatives.
They do not establish that optimizing every optical component is an eigenproblem.

Klimesch et al.'s Box 1 already uses differentiable JAX physics, vectorization,
sigmoid coordinates and Adam. The review's large acceleration opportunities
include replacing non-differentiable CPU simulations; our baseline already has
several of those advantages. Its surrogate section distinguishes local retraining
from iterative simulator-verified expansion. Its topology simplification changes
the experiment itself, unlike selecting coordinates to update within our fixed
supplied instance. This strengthens representation research, not a claim that
Adam is either optimal or inherently unable to reach negative feasible loss.

My changed recommendation is to make **public response information and its
acquisition cost** a concrete branch of the redesign. I previously emphasized
local scalar/derivative models and learned updates. Full text motivates a more
specific power-response geometry and a conditional amplitude block. It does not
supply new empirical evidence that either works on Learn2Design.

## The relevant cost is measured time to useful exact progress

The [previous systems review](2026-09-22-review-systems-foundations.md) bound all
244 retained evaluation shards to their result hashes. Median completed-batch
intervals were approximately 0.493/0.437 seconds for gradient4 and 0.955/0.843 for
value8 on QN423/424. These intervals include intervening updates, synchronization
and recording. They are neither kernel profiles nor a causal padding estimate.
QN accepted 95.53%/90.26% of chain slots but lost both complete four-hour cases.
BASIN obtained far more useful gradients without a robust endpoint win.

Thus neither fewer evaluations nor more accepted updates is sufficient. A new
operation should be compared by its downstream feasible improvement after paying
for compilation, acquisition, updates, exact checks and recording. No measured
occupancy, register pressure, memory bandwidth or HLO bottleneck currently
justifies a simulator/kernel rewrite. H100 transfer remains unverified.

## Prospective policy A: power-aware persistent multistart

This is my strongest near-term systems hypothesis from the new reading. It uses
power response to shape movement, without pretending powers are the full detector
response or a Fisher-information matrix.

Let z be the chosen search coordinates, L(z) the returned scalar objective,
p_j(z) a public auxiliary power and tau_j its public physical threshold. Define
r_j(z) = p_j(z)/tau_j and selected-row Jacobian J_j = partial r_j / partial z.
A positive metric is

    G = D + J^T W J,        direction = -G^{-1} gradient L,

where D is a strictly positive diagonal scale and W is positive diagonal,
weighted toward powers close to or above their limits. For a proposed move v,
v^T J^T W J v measures a *local predicted power change*. It is a constructed
trust metric, not the loss Hessian, optical scattering operator or Fisher metric.
It can suppress useful changes as well as harmful ones; feasibility is not
proved by its use. Signed slack and exact evaluation remain necessary.

**Complete initial design.** Retain the native screen and 16 persistent starts.
Use the same legal coordinate mapping for candidate and matched comparator.
At each center, compute the total-loss gradient. Initially, every 32 accepted
transitions, or after a large power-prediction error, refresh derivatives of four
constraints nearest their limits; keep row identities fixed during that refresh.
The count four and cadence 32 are testable design choices, not established optima.
Use a small positive damping floor, a capped step, and a five-value nonmonotone
merit window with at most four batched backtracking trials. Rejected chains keep
their state and halve their next trial radius. All 16 lineages persist through
the full clock; all actually evaluated feasible improvements enter the archive.
No early-loss elimination or automatic change to another solver is part of it.

**Exact API feasibility.** `value_and_grad_aux` differentiates total loss only;
`has_aux=True` does not produce derivatives of `power_values`. After logging,
`value_function_aux()` permits a wrapper whose differentiated outputs include
selected powers and scalar loss. A VJP basis can obtain those rows. Preserve the
original aux and log actual completed evaluations with public `log_evaluation`.
No private fields, recovered simulator matrix or pre-clock target derivatives are
required. Every transformed executable must first be checked against the public
reference's values, feasibility and directional derivatives; compilation is timed.

**Cost and memory.** For d parameters and k selected constraints, retain O(kd)
Jacobian entries and solve the low-rank correction using Woodbury: O(dk^2+k^3)
algebra rather than a dense d-by-d inverse. The dominant unknown is acquiring J.
A VJP closure can reuse primal residuals for several cotangents; that is not free
backpropagation. Vectorizing seeds can enlarge live buffers, so compare chunked
seed processing against full batching at equal outputs. The JAX `linearize`
reference explicitly notes that saved linearization state scales with the
computation. Neither method allows caching that state's exactness after z moves.

Keep constraint selection and seed-array shapes fixed to avoid recompilation on
row changes. Updating the metric infrequently amortizes acquisition but introduces
staleness; retain prediction residuals to measure that tradeoff. A small matrix
solve is unlikely to be the main issue, but that is a hypothesis until timed.

**Falsifier and matched comparison.** First check derivative correctness, peak
memory, compilation and refresh time; these are mechanics tests. Compare the
complete four-hour policy with the identical population, merit window and step
rules using D alone. Then compare both against native and fixed+Adam. A metric
that predicts local powers but loses endpoint quality after its cost fails this
configuration; a 10–40-minute loss deficit does not settle its four-hour effect.
The useful signature is fewer costly excursions into power violations *and*
better exact feasible endpoints, not merely smaller predicted constraint changes.

**Meta-learning target.** Learn when extra response rows repay their cost from
actual continuations on separate public topology families. Inputs can include
relative slack, prediction error, remaining time and public component roles.
The reward is terminal best-feasible improvement with acquisition time charged.
Selected successful paths cannot identify the counterfactual value of skipping
an acquisition; matched continuation data is needed.

## Conditional policy B: amplitude-block response optimization

A distinct hypothesis is to split documented source controls from geometry.
If geometry q is fixed and the relevant carrier fields obey e = H(q)a, then
an individual fixed-port power has form p_j = a^dagger Q_j(q)a for a Hermitian
positive semidefinite Q_j. However, the public hard/soft grouped outputs select
maxima and dominant/opposite sides: they are piecewise quadratic, can switch
branches, and the soft-side function need not be convex. The API exposes neither
every port nor the selected branch identity. As confirmed in the
[physics review](2026-09-23-fulltext-physics.md), a globally PSD quadratic model
of those grouped aux outputs would be incorrect. Any fitted model is local and
conditional on stable behavior, with validity checked against public outputs.

The coordinate change a_l = sqrt(P_l) exp(i phi_l) requires corresponding public
power/phase controls and their actual units/ranges. It is not automatically legal
to set powers to zero outside bounds or rotate all phases without checking the
mapping. Bounded fitting probes can replace unavailable basis probes. With m
complex amplitudes, each unrestricted Hermitian Q has m^2 real coefficients;
scalar power observations generally require enough independent probes to identify
them. All powers arrive together, but that does not eliminate this probe count.
A local restricted block is therefore more plausible than identifying every Q.

**Prospective complete policy.** Start from the same screened persistent pool.
Alternate fixed-geometry source-block updates with full-coordinate refinement.
For the source block, fit a small local power model from exact, bounded probes;
do not enforce global PSD structure on grouped outputs. Generate several jointly
amplitude/phase-adjusted candidates satisfying its
predicted limits. Evaluate true loss/aux for every admitted candidate, preserve the
best feasible archive, and use a declared finite source-block tranche before
returning to full-coordinate updates. Refresh the model when geometry changes;
never carry Q across changed optics as an exact object. Also invalidate a model
when held-out residuals or derivative discontinuities suggest a branch switch;
branch identity itself is unavailable. Source-block derivatives could replace
probes if their measured cost is lower, but only describe the current branch.

Broadband sensitivity includes frequency-dependent signal/noise behavior and
optomechanical effects; it is not established as a single quadratic or Rayleigh
quotient in a. Consequently the design above uses power structure for proposals,
while the supplied exact scalar decides progress. No scattering matrix is exposed
by the documented Objective, and no closed-form global solution follows here.

**Falsifier/cost.** Held-out bounded probes must confirm quadratic power prediction
within its declared local region. A model invalidated by frequent unobserved
branch switches or geometry changes, or
source-block improvements erased by acquisition time at four hours, defeats this
configuration. Match against ordinary masked gradient updates with identical block
budget and full-coordinate continuation. The distinct signal is useful coordinated
source changes that masked gradients fail to find, not an attractive fitted Q.
A small available source block favors this route; large m can make identification
unaffordable. That is a contingent cost result, not an algorithm-family ban.

## Surrogates: more specific ambition, different economic comparison

SPROUT's full methods and resource tables matter: its comparison uses Finesse
finite-difference optimization, whereas its surrogate runs many parallel inverse
designs and retrains on simulator-verified proposals. Its architecture predicts
powers and sensitivity outputs, with Fourier features for rapidly varying
responses. This is a constructive feasibility precedent, not an A100/H100
speedup estimate against our exact batched autodiff. It also uses substantial
training and verification resources beyond a single four-hour run.

A prospective cross-topology surrogate can still be valuable. Train from legal
public data, predict separate loss/feasibility information, and use it to generate
large proposal pools whose *exact downstream refinement value* is evaluated.
Include training data provenance and topology-level splits. A richer power head
may help proposal geometry even when scalar loss accuracy is mediocre; this is a
hypothesis, not proof. Exact-gradient continuation and a no-surrogate proposal
control remain essential.

For N proposed candidates and b exact verifications, online cost is approximately
T_load + T_infer(N) + T_acquire + T_exact(b) + T_refine. Its endpoint utility must
beat spending that same total directly on exact search. Offline training may be
amortized across tasks, but report its real cost separately. Calibration on static
held-out rows is insufficient because optimization deliberately visits unusual
regions. No mandatory local-subspace restriction follows from dimension alone.

## Decision that changes now

Prioritize an acquisition-cost/correctness prototype of selected power derivatives
before committing to dense response models or a fused long-running JIT loop.
A future experiment can then distinguish response-aware geometry from its executor.
Keep amplitude-block search as a concrete conditional alternative and surrogate
pretraining as a separate longer-horizon investment. These are proposals, not new
schedule authorization. Full four-hour comparisons and untouched topology testing
remain the empirical decision; all short-screened families remain open at that
horizon unless their exact implementation is mechanically invalid.
