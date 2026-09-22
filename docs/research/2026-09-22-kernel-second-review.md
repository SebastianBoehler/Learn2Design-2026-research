# Independent systems review: optimize useful search per scored second

Date: 2026-09-22. Reviewer: kernel/GPU systems perspective.
Independent draft; no other new persona's conclusions or provisional redesign
note were consulted. No GPU, SSH, source or transfer changes were made.

## Evidence boundary

Read authority documents, current catalog, implementations in
`lab/architecture_search/`, all four reconstructed complete curves and
`run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`.
Non-evaluation hashes, endpoints and mechanism event/state replay are checked.
Bulk evaluation-array validation is unfinished. These are reused development
cases, one trajectory per method/case; neither sampling uncertainty nor H100
transfer has been established.

| Policy | 423 endpoint minus native | 424 endpoint minus native |
|---|---:|---:|
| QN | +0.310632 | +0.263554 |
| BASIN | -0.024422 | +0.009256 |
| Fixed proposals + native Adam | -0.563193 | +0.035570 |

QN's last improvement occurs at21.73/14.31minutes. Recorded curvature updates
and restarts establish activation, not useful curvature or exploration.
BASIN424 leads at30/50/60minutes, before its first replacement, then loses.
BASIN423 ends better; its winning scout was born62.07minutes into the run.
The group minima (.33226 scouts versus .43121 anchors on423) are descriptive:
removing replacement would change trajectories and allocation, so this is not
an estimated causal gain from replacement. The analogous424 gap is only.000832.

## What the code establishes about execution

`Evaluator.evaluate` compiles/uses gradient batches4 and value batches8.
Any short request duplicates its last point. QN advances8 chains, serially
backtracks rejected subsets, then reevaluates accepted points with gradients.
Every call converts device results to NumPy and records arrays. BASIN uses
16 full gradient slots, therefore no padding.

QN423:56240 useful requested points/118780 post-screen points;62540 padding.
QN424:58984/134960;75976 padding. The duplicate fractions are52.65%/56.30%.
These are **evaluation fractions, not GPU-time fractions**. Mixed value/gradient
costs, compiler amortization and occupancy prevent deriving a speedup from them.
BASIN423 uses115344 requested gradient points; BASIN424128392. QN's claimed
higher evaluation count does not mean more useful gradient work.

QN uses17492/19313 objective calls; BASIN28836/32098. Host synchronization alone
cannot explain their ranking: BASIN makes more calls yet does better. Loss
plateaus also make a purely faster QN implementation an unattractive next study.
A100 occupancy, bandwidth saturation or CUDA launch bottlenecks have not been
measured. Writing custom simulator kernels would exceed the legal interface.

JAX dispatch is asynchronous; meaningful timing must wait for the result, as
host conversion already does here. Measure total objective+aux completion,
optimizer update and evidence-writing separately. Avoid timing dispatch only.
[Primary JAX documentation](https://docs.jax.dev/en/latest/async_dispatch.html).

## First choice: persistent hot/cold gradient population with state exchange

The organizing idea is a joint exploration/refinement process throughout four
hours. It does not select a permanently winning early prefix, kill slow chains,
run a proposal tournament, or switch all resources to curvature late in the run.
Its cheap exchange uses information already paid for by gradient calls.

A concrete first policy to preregister:

1. Reproduce the exact1024-point native screen and16 starts on423/424. Keep
   initialization fixed for these tests; do not simultaneously introduce the
   fixed-proposal initialization that dominates423 but harms424.
2. Assign four persistent deterministic refiners and three four-chain explorer
   groups. All16 remain alive for the entire budget. Use the documented logit
   coordinate system and exact public objective gradient/aux outputs.
3. At each sweep evaluate all16 points in four full gradient batches. Maintain
   per-chain RMS gradient scale with decay.99, bias-corrected by lineage age,
   but no first-moment momentum. Normalize each raw gradient to norm at most1
   before updating the scale. Cap the infinity norm of the proposed drift at.5.
   Use step size.05→.005 linearly over the scored four hours.
4. Add independent Gaussian coordinate noise with base standard deviation
   .05→.005 and group multipliers0,.25,1,2. These constants define an optimization
   heuristic in logit units, not physical temperatures or an exact sampler.
5. Every128 complete sweeps, match each refiner to one explorer, rotating the
   three groups. If the explorer has better evaluated feasibility-first merit
   (feasible loss; otherwise1000+penalty, matching current screening), exchange
   their complete evaluated state and cached gradient. Swap RMS scale and age
   with the state; keep noise roles attached to slots. Then advance both.
   Rejected exchanges cost no new objective call. Preserve each lineage's best
   feasible archive separately and never substitute an unevaluated point.
6. Stop at the same14400-second budget. Retain all evaluations, role/lineage
   permutations, noise draws, exchanges and feasible incumbents for replay.

This is a complete policy proposal, not a tuned optimum. RMS scaling is retained
for parameter anisotropy; removing Adam momentum makes the first implementation
simpler than an exchange of incompatible momentum states. That is a scientific
change and must not be attributed solely to exchange in a whole-policy win.
No extra warmup evaluations, private internals, Hessians or simulator residuals
are required. Available public warmup shapes remain4-gradient/8-value.

**Hypothesis:** persistent exploratory trajectories discover basins that cold
trajectories refine without the continual noise disturbance of native Adam.
Preserving all chains avoids deleting a fixed423-like late bloomer. Full batches
and no line search keep the useful-gradient rate close to BASIN's adapter cost.
Cold/hot competition has research precedent, but the cited convergence results
assume conditions such as local strong convexity around a unique global optimum
that are not established here. Our adaptive scaling, feasibility merit and
finite-budget implementation are additional departures.
[Dong and Tong, Replica Exchange for Non-Convex Optimization](https://arxiv.org/abs/2001.08356).

**Failure modes:** noisy logit trajectories saturate boundaries; exchanging
feasible but locally inferior basins destroys diversity; four refiners cannot
exploit enough unrelated starts; RMSProp drift underperforms Adam; feasibility
penalties dominate explorers. Exchanges can simply duplicate a currently lucky
region. This policy earns no Bayesian sampling interpretation.

**Decisive follow-up ablation:** identical16 starts, gradients, group roles,
noise streams and wall-clock budget, exchanges enabled versus disabled. Measure
cold-lineage gains after exchange and total feasible endpoint, not exchange
count. A second contrast with all role multipliers equal tests heterogeneity.
The four approved whole-policy runs cannot supply both attribution contrasts.

## Second choice: simultaneous multiscale gradient-aided polling

This alternative asks whether useful spatial trials can beat serial line-search
work without using Adam or an inverse-Hessian estimate.

Keep16 persistent starts, grouped into quartets. For each quartet obtain4 exact
gradients. Each chain proposes four genuine candidates: two distances along the
normalized descent direction (radius and radius/4), plus an antithetic pair
along a newly drawn orthogonalized random direction of that radius. Batch these
16 trials into two value batches8. Cache and retain every feasible result.
Accept the best improving trial per chain using the frozen feasibility-first
merit. Expand radius by1.5 after an accepted outer-radius trial, leave unchanged
after an inner trial, and halve on all failures; restrict radius to[1e-4,2]
logit units. Start radius.25. Recompute gradients only on current accepted
states on the next quartet visit. No serial Armijo halvings or L-BFGS memory.

To retain global exploration, every eighth visit replaces the random-direction
pair with two new independent public random points, honestly logged. A chain
can adopt a globally proposed improvement; the other chains are unaffected.
This is explicitly a mixed local/global polling policy. It is not a theorem-backed
trust-region method: two random directions do not provide a fully linear model,
and nonsmooth feasibility ordering complicates sufficient-decrease arguments.

Every requested point is useful, but a quartet now pays one gradient call plus
two value calls. **Zero padding does not make it free.** It wins only if these
spatial comparisons enable better improvements per second than direct updates.
Keep the initial implementation in the public logit coordinates to avoid an
additional geometry change. A future bounded-space metric is a separate study.

**Hypothesis:** multiple simultaneous trial scales reduce serial divergence and
avoid fragile secant directions; antithetic/global proposals escape some local
basins. **Failure:** thirds of the budget spent polling unhelpful directions,
dimension-concentration effects, monotone admission rejecting necessary uphill
paths, or needless reevaluation after accepted value-only trials.

**Decisive follow-up ablation:** replace the antithetic pair by additional descent
scales while keeping16 trials/quartet, exact costs, seeds and initial states.
This distinguishes spatial exploration from a batched line search. A useful
count-matched comparison must also report wall-clock curves because value and
gradient costs differ.

## What would change the ranking

If complete arrays show QN makes physically tiny moves because sigmoid Jacobians
collapse, prioritize an explicitly tested coordinate-metric redesign over either
proposal. If BASIN's apparent scout lineage cannot survive full replay, withdraw
that supporting observation. If synchronized objective timings show controller
or logging dominates, improve that common adapter first with an identical-policy
trace check, not an unexplained simultaneous algorithm change.

Conversely, if useful gradient cost dominates and existing lineages improve late,
the first policy is preferable: no extra value stages, no serial stopping and
no early truncation. EXP082 lost allthree four-hour curvature-relay pairs; this
and the new QN results oppose another cosmetic curvature relay. EXP056/057 and
EXP124 oppose assuming a richer proposal model automatically improves endpoints.

## Meta-learning and next decision

Neither first implementation needs pretrained weights. Learn only after logging
post-refinement utility per lineage: next30/60/120-minute feasible improvement,
cost, censoring, start geometry, public parameter roles, local gradients and
feasibility trajectory. Train allocation/exchange models on topology-disjoint
splits; do not treat thousands of steps from423/424 as independent topologies.
Saved endpoints alone are insufficient labels for continuation decisions.

Evaluate each whole policy against matched native423/424 and their strongest
same-case fixed/BASIN results; keep per-case harm and full curves visible.
Two reused cases cannot establish generalization or a top-three prediction.
Further tuning should depend on full-budget gain, useful-gradient rate, exchange
lineages or poll acceptance, and time-to-common-feasible-target. The selected
20/30/50-minute checkpoints remain retrospective diagnostics.
