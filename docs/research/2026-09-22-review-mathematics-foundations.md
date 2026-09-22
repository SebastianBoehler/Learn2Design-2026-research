# Independent mathematics review: geometry, finite horizons and transferable policies

September 22, 2026. Independent foundations review; no new experiment authorization,
Objective evaluations or cloud actions. Read current authority documents, public
Objective implementation, historical evidence catalog, evidence synthesis and
morning handoff before proposing the architectures below. Current overnight
RELAX/EXCHANGE/SPG/MATURE outcomes were unavailable to this review.

## Decision and evidence horizon

The target is the best physically feasible, actually logged loss by 14,400 seconds,
not fastest initial descent, minimum surrogate loss or asymptotic stationarity.
Fixed423 reached -0.206510 versus native +0.356683 while retaining Adam refinement.
That directly contradicts an established Adam ceiling. It does not identify which
coordinate geometry, basin or physical mechanism explains the gain. Fixed424 was
worse than native, so proposal transfer is heterogeneous.

QN's two full four-hour losses and the earlier three full EXP082 losses are useful
negative evidence for those complete policies. A 10–40-minute screen can establish
activation, numerical failure, overhead or its observed short-horizon performance;
it cannot reject a family for the four-hour target. Reopen candidates excluded only
on early loss. EXP099/100 surrogate screens and shorter selection studies do not
establish that learned allocation cannot improve the final endpoint. Conversely,
late improvement is possible, not guaranteed: protect enough exploration to measure
it without treating every stagnant trajectory as promising.

My two prospective designs are (1) a fully batched small-subspace trust-region
population and (2) an antithetic smoothing-continuation portfolio. They target
local model quality and search dynamics respectively. Neither is a promoted winner.
Prefer the first if current geometry experiments show useful directional signal
but poor step acceptance; prefer the second if exact refinement is effective after
region discovery and perturbation results leave smoothing untested. New evidence
from the already authorized campaigns should determine the next decision.

## What the actual coordinate evidence says

For default logit coordinates z, u=sigmoid(z) and
`grad_z L = diag(u*(1-u)) grad_u L` in exact arithmetic. Physical parameter mapping
can add its own scaling. A small logit gradient is therefore not automatically
physical stationarity. Nor does dividing by that Jacobian automatically produce a
better optimizer: it can amplify numerical error and genuinely large sensitivity.

I sampled three evaluation shards per verified QN/BASIN arm: first, middle and
last. Each selected shard's SHA256 matched its result.json inventory. I retained
only requested gradient rows, deterministically subsampling at most 512 per shard.
These are policy-biased current trajectory points, not independent examples or
necessarily incumbent solutions. Evidence root:
`run_data/architecture-search/complete-results-20260922/verification.json`;
arm paths come from its review packet and per-arm result.json shard inventories.
Reproduction: select shard indices `{0, len(shards)//2, len(shards)-1}`; form
`idx=flatnonzero(gradient_call & requested)` then
`idx=idx[::max(1,len(idx)//512)][:512]`. Stable sigmoid uses separate positive
and negative exponential formulas; inverse-gradient statistics exclude points
with any zero Jacobian or nonfinite gradient. Norm-ratio denominator is bounded
below by 1e-300. No Objective was evaluated for this diagnostic.

| Late shard | Rows | Coordinates with u outside [1e-6,1-1e-6] | Median norm-infinity grad_z | Median norm ratio grad_u/grad_z |
|---|---:|---:|---:|---:|
| QN423 | 215 | 16.00% | 2.2683 | 29,833 |
| QN424 | 194 | 27.26% | 1.3780 | 3,316,351 |
| BASIN423 | 512 | 35.52% | 2.8890 | 340,970 |
| BASIN424 | 512 | 28.83% | 0.2999 | 205,618 |

Norm ratios are per-point ratios, then median, using invertible finite points.
BASIN423 had 32/512 points with at least one sigmoid coordinate rounded exactly
to zero or one, and no nonfinite raw gradients. Its norm medians use the remaining
480 points. Other listed late samples had no noninvertible points. The unit-step
projected-gradient residual nearly saturated at one and is not useful as an
unscaled stationarity diagnostic here.

There is observed coordinate compression, but it occurs in both stronger and
weaker policies. QN's flat best-so-far curve does not show every live chain has a
small gradient. Missing native/fixed refinement coordinates prevent a paired
geometric explanation of fixed423. These observations justify guarded geometry
measurements; they do not causally diagnose saturation or predict SPG's outcome.

## Architecture 1: small-subspace trust-region population

**Hypothesis.** A local quadratic model can earn its extra trial evaluations if it
uses complete batches and avoids the serial line-search/underfilled-population
costs of the tested QN policy. This is a new complete policy, not evidence that
curvature now works.

- Use the same logged 1,024-point initialization and 16 exact starts as native.
  Keep 16 independently evolving logit centers for the full horizon. No replacement
  in this first design; this intentionally isolates local geometry from allocation.
- Each sweep evaluates one full 16-point gradient wave and one full 16-point trial
  value wave: four public gradient batches of four, two value batches of eight.
  There is no inner line search or masked padding. Partial final waves still log
  real observations, but do not fabricate missing comparisons.
- Per center retain at most eight accepted secant pairs. Build a symmetric
  limited-memory SR1 model from identity, replaying retained pairs chronologically;
  skip an update unless
  `abs(r dot s) >= 1e-8*norm(r)*norm(s)`, with r=y-Bs. Clear incompatible history
  after any externally imposed coordinate/state reset. Rejected trial gradients
  are neither evaluated nor inserted as accepted secants.
- Use a rank-at-most-eight orthonormal basis containing the current gradient,
  recent accepted step directions and seeded Gaussian complement directions.
  Handle zero/rank-deficient vectors explicitly. This is refreshed local geometry,
  not a fixed low-dimensional embedding that might exclude the optimum.
- Project B into that basis; symmetrize and cap eigenvalues to [-100,100] as a
  prospective numerical safeguard. Solve the small trust-region subproblem with
  a Cauchy-decrease safeguard, allowing negative curvature. Initialize radius 0.5
  logit L2, bounds [1e-4,2]. Apply an infinity displacement cap 0.5 and recompute
  predicted decrease on the actual capped step.
- Accept a finite trial if original total loss decreases and actual/predicted
  reduction is at least 0.1. Reject nonpositive predicted reductions. Shrink radius
  by 0.5 after rejection; expand by 2 for ratio above 0.75 on the trust boundary,
  respecting bounds. A rejected center keeps its coordinates and gradient.
- All evaluated feasible points enter the official best-so-far archive regardless
  of internal acceptance. At budget exhaustion return the best actual feasible
  archive point; do not substitute a quadratic-model minimizer.

**Contract/cost.** Only supplied `vmap_value_and_grad_aux` and `vmap_value_aux` after
logging starts. The gradient is of total loss; aux supplies physical feasibility.
No residual Jacobian, optical simulator internals or Hessian-vector API is assumed.
With these batch widths the extra two value calls are real overhead. Full gradients
are already computed, so subspace algebra does not make derivative cost disappear.
At these dimensions the linear algebra is probably secondary; measure it.

**Falsifier and contrast.** Full four-hour feasible endpoint, useful accepted
progress per scored second, model agreement and radius-collapse frequency.
A matched control keeps starts, batching, basis, trust rules and budget but replaces
SR1 curvature by a scalar identity model. That isolates model value from better
batch utilization. Early model disagreement can identify mechanics worth fixing;
early endpoint loss alone does not reject the four-hour family. Existing native
controls compare complete policies but do not substitute for that causal ablation.

**What theory does not prove.** Random-subspace trust-region results require
smoothness, bounded model curvature and suitable gradient/sketch alignment.
The constraint penalty and practical truncations need separate analysis. Results
can use ambient-dimension-independent subspace size without dimension-independent
iteration complexity: Gaussian-sketch bounds include d/l factors. Neither those
bounds nor eventual first-order stationarity guarantee our best four-hour loss.

## Architecture 2: antithetic smoothing-continuation portfolio

**Hypothesis.** Averaging nearby original gradients can temporarily remove
fine-scale directional variation and route refinement into different useful
regions. This differs from adding noise to optimizer updates: smoothing changes
the estimated descent field itself. It may also erase valuable narrow resonances.

- Start from the same 16 screened exact starts. Eight are persistent native-style
  anchors. Eight are smoothing centers with independent optimizer states.
- For each smoothing center z, draw xi~N(0,I/d), evaluate z+sigma*xi and
  z-sigma*xi, and average their original total-loss gradients before clipping.
  Use this average for the center's native-style Adam update. Use independent
  seeded draws across centers and sweeps; preserve the native anchor recipe.
- Prospective local-search schedule: sigma=0.5 for 30 minutes, 0.25 until 60,
  0.1 until 90, then zero for the rest of the four-hour budget. Clock starts once
  initialization ends, so final exact refinement is slightly under 150 minutes.
  Reset center moments/ages only when sigma changes; anchors never reset.
- During smoothing, eight anchors plus sixteen perturbed points cost 24 gradient
  evaluations, six full batches of four per sweep: 50% more gradient points than
  the ordinary sixteen-chain wave. At sigma zero evaluate each center once,
  restoring sixteen points/four batches; never evaluate duplicate zero-noise pairs.
- Do not record an averaged loss as if it were an actual Objective observation.
  Each perturbed sample is logged and checked for physical feasibility separately.
  Centers need not be directly evaluated until sigma zero. Archive every actual
  feasible sample; final ranking always uses the unchanged original objective.

**Contract/cost.** Public batched gradients with aux are sufficient. Sampling in
logit space keeps mapped parameters bounded, but does not guarantee power
feasibility. The penalty and supplied Objective remain unchanged. No mid-run
`penalty_fn` replacement, hidden residual access or new unlogged score is needed.
The extra gradient work and reduced independent-center count must earn their cost.

**Falsifier and contrast.** The primary question is the full four-hour endpoint
after substantial exact refinement, not smoothed loss or a 30-minute curve. Record
antithetic gradient alignment/cancellation, actual step size, feasibility fraction
and original-loss trajectories. A matched contrast evaluates/logs the same two
points but uses a seeded random member's gradient instead of their average, with
the same centers, anchors, schedule and total wall budget. That tests averaging
against equal-cost stochastic perturbation. A later sigma-zero control can test
whether any gain simply came from the anchor/center allocation.

**What theory does not prove.** Graduated optimization has global results for
special families with nearby minimizers at adjacent smoothing scales and locally
strongly convex smoothed neighborhoods. Neither property is established here.
Differentiation under the smoothing expectation needs regularity/integrability;
penalty boundaries and narrow optical features require care. Two antithetic samples
are a noisy gradient estimator, not exact convolution. This is a finite-budget
search heuristic, not a certified continuation to the global optimum.

## Transfer and meta-learning across hidden topologies

Learn quantities that affect a decision: downstream feasible improvement at a
specified remaining horizon, local model agreement, or a useful smoothing scale.
A raw initial loss label or a short-prefix rank is not the four-hour target.
Policy-biased logs do not identify what an unchosen intervention would have done.
Keep controlled maturation/continuation labels and use task-grouped held-out
validation; millions of correlated evaluations on two topologies are still two
topologies. Cases423/424 are development, never fresh confirmation.

Gradient-covariance active subspaces are defined relative to an input distribution.
The empirical covariance of our selected trajectories describes their visitation,
not an intrinsic global subspace of unseen detectors. High curvature can dominate
that covariance without pointing toward the best feasible basin. Start any learned
metric with public parameter roles and scale-invariant summaries, retain online
adaptation and complement exploration, and require endpoint improvement on unseen
tasks before promotion. Do not use number theory or low-discrepancy sampling merely
for novelty: neither resolves missing downstream labels or unknown basin geometry.

Dense perturbations need explicit units: coordinate RMS rho produces Euclidean
length about rho*sqrt(d), whereas N(0,I/d) fixes expected squared Euclidean length.
Equal numerical amplitude across these conventions is not a matched perturbation.

## Primary sources inspected and limits of transfer

- [Cartis, Fowkes, Shao: randomised subspace methods](https://arxiv.org/abs/2211.09873).
  Full paper inspected for model assumptions, Gaussian-sketch dimension dependence
  and derivative-cost advantages. Its nonlinear least-squares examples do not
  authorize residual/Jacobian access absent from our public contract.
- [Hazan, Levy, Shalev-Shwartz: graduated optimization](https://proceedings.mlr.press/v48/hazanb16.html).
  Paper definition of the special centered/local-strong-convexity family inspected;
  those assumptions are unverified for this problem.
- [Constantine, Gleich: computing active subspaces with Monte Carlo](https://arxiv.org/abs/1408.0545).
  Primary abstract inspected for gradient outer-product construction and sampling
  distribution dependence; no claim of a proven low-dimensional detector landscape.

These papers motivate prospective mechanisms, not expected scores or rank claims.
The decisive comparison remains complete feasible four-hour performance with
matched initialization, preserved raw evidence and measured implementation cost.
