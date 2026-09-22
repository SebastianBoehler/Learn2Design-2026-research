# LANDSCAPE-SEARCH-002

User approved four new full four-hour arms on two concurrent Galvani A100 lanes:
two algorithms, each on existing-control development cases423 and424. This
approval is per schedule, not a standing GPU-hour allowance. No extra experiment,
automatic repair, conditional expansion, heartbeat, cleanup or submission change.

## Evidence and question

Four independent physics, ML, systems and mathematics reviews are recorded in
`docs/research/2026-09-22-*-second-review.md`. The user explicitly allowed those
reviews before the previous bulk evaluation arrays finish downloading.
`run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`
contains hash-verified non-evaluation evidence and reconstructed full curves;
full raw closure remains separate. No change to the previous frozen campaigns.

QN lost both cases (+.310632,+.263554 against native), plateauing at21.73/14.31min.
BASIN won423 (-.024422) and lost424 (+.009256); its early424 advantage preceded
the first replacement. Descriptive curve/slot reconstruction locates both final
BASIN winners in replacement lineages, but cannot establish a causal benefit
against the unobserved continued parent. Fixed+Adam423 was an early loser and
large final winner; avoid extinguishing every late-improving lineage.

We test two coherent search architectures. This four-run design estimates whole
policy effects on reused cases. It does not isolate each changed component and
does not establish generalization or a top-three leaderboard forecast.

## Common contract

Exact cluster galvani, SSH mlcloud-galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal. Each science allocation1A100,4CPU,32G,
04:35 walltime; exactly14400 scored seconds per arm. Each of four separate
zero-evaluation infrastructure probes1GPU,2CPU,8G,00:05. Nominal scientific
work16GPU-hours; maximum allocation18h40GPU including probes. No automatic retry.

Indices0/1 are RELAX423/424; indices2/3 EXCHANGE424/423. First arms0/2 have
independent probes. Probe1 waits for successful science0; probe3 for successful
science2. Each science arm waits for its own successful probe. Invalid
dependencies terminate without scoring. Dispatch order0,2,1,3 starts both lanes
promptly. The scheduler owns continuation; closing the laptop does not cancel
jobs. Queue delays remain possible; no deadline implies a shortened comparison.

Reproduce the native1024-point screen and16 selected starts. Topology seed
separate from optimizer_seed199682+topology and proposal_seed200682+topology.
Reference sourcebc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab;
native423job2903320 and424job2903323 have fully verified local raw controls.
`prior.json` binds native identities; `strong-reference.json` binds the complete
fixed+Adam controls. Original gradients and physical feasibility are supplied
through the public Objective. No private simulator access, invented residuals,
prelogging instance evaluation, periodic wrapping or changed topology.

The only cross-allocation numeric initialization tolerance is absolute1e-12,
relative0 for scalar losses/merits, with identical nonfinite categories and
complete stable/default merit ranking. Parameters, fingerprints, feasibility,
selected starts, source/base/seed identities remain exact. Own-run curves must
reconstruct endpoints exactly. Use the source-specific full-array validator.

## RELAX: post-refinement basin transitions

Sixteen full gradient slots, eight even-slot persistent noisy-Adam anchors and
eight odd-slot basin walkers. Anchors use native-style betas(.9,.99), norm-one
gradient clipping, epsilon1e-8, LR.2→.02 over four hours, noise.05→.005 by
30percent of budget. They are not bitwise native controls: population allocation,
NumPy RNG and arithmetic differ. Walkers use deterministic Adam local steps.

Relax initial states and each trial for512 complete gradient updates before
deciding. Keep an evaluated best trial with its matching parameters, moments,
age, loss, feasibility and penalty. Preserve each saved parent during a trial.
Accept feasible over infeasible; accept non-increasing feasible loss; four warmer walkers
also accept a worse feasible trial with probability exp(-delta/T), temperatures
0.01,0.03,0.1,0.3. Other four temperatures0. Between infeasible points require
strictly smaller finite penalty. Never displace a feasible parent by an
infeasible trial. Invalid trial states cannot earn admission. This is a finite
optimization heuristic, with no detailed-balance or global-convergence claim.

Propose from accepted parent by a Gaussian logit direction normalized to exactly.4 RMS
over moved coordinates. Alternate all coordinates and a random quarter
(ceil(d/4), at least1). The sparse move limits dimension-driven displacement;
it is not an assumed optical symmetry. Reset trial moments/age at proposal birth.
Keep each walker's best feasible archive regardless of acceptance. At7200seconds
start no further hops: restore the best evaluated archived state, with matching
optimizer memory, and continue local refinement through14400. An unfinished
trial contributes all legally logged feasible values even if never accepted.

Hypothesis: post-relaxation utility admits useful transitions that raw-point
ranking misses, with protected long-duration trajectories and a final two-hour
refinement period. Risks include poor512-step utility estimates, wasted trials,
ancestral collapse and lost effective population width. Later ablations should
separate pre/post-relaxation admission and uphill acceptance at matched cost.

## EXCHANGE: persistent exploratory and quiet gradient chains

Sixteen lifelong lineages in four groups of four. Slot noise multipliers
0,.25,1,2. Norm-one clipped gradients update a second moment with beta.99 and
lineage-age bias correction; no first-moment momentum. Epsilon1e-8, LR.05→.005
linearly over14400sec, drift infinity norm capped.5. Independent Gaussian logit
noise standard deviation.05→.005 linearly over14400sec, times slot multiplier.
These are optimization scales, not calibrated thermodynamic temperatures.

Every128 complete gradient sweeps, before the update, pair each quiet slot
with its corresponding slot in the next exploratory group, rotating groups1–3.
Swap only when the explorer has a better evaluated feasibility-first ordering:
feasible dominates; then smaller feasible loss or smaller infeasible penalty.
Swap parameters, cached gradient/aux, RMS moment, age and lineage ID together.
Noise roles remain attached to slots. No lineage is cloned or deleted and no
extra Objective call is used for exchange. Retain each legal feasible evaluation.

Hypothesis: sustained exploration supplies useful states to quiet refinement
without truncating slow lineages or paying serial line-search costs. RMS drift,
heterogeneous noise and exchanges all differ from native; a whole-policy win
cannot be attributed to exchange alone. Later decisive ablation: disable only
exchanges with identical roles, starts, noise streams and scored cost.

## Validation and decisions

Run focused algorithm/numeric/replay/integration tests and required Slurm tests
before source freeze. Validate the actual native initializer contract. On-cluster
runtime gate binds evaluator/dependency versions, A100 class and zero preclock
evaluation. Use full4-gradient batches with all16 useful points; no line searches
or padded short requests. Nonfinite gradients fail explicitly, without a
silent substitute update. Record timing used by every update once for replay.

Retain all scored arrays, curves, state/lineage transitions, RNG provenance,
controller records, runtime probes and log hashes. Validate endpoints, exact
evaluation coverage and policy activation independently of endpoint improvement.
Transfer summaries/curves first for early interpretation; keep raw retention
status explicit and do not equate partial download with completed closure.

Report each case and mean against native AND the fixed+Adam policy, plus the
best observed same-case method as descriptive context. Frozen native screening
gate: mean candidate-minus-native<=-.01 and worst harm<=+.02. Passing only this
gate is not evidence of outperforming fixed+Adam or the current submission.
Do not propose broad confirmation as the strongest method if its paired mean
still loses to fixed+Adam on this panel. No automatic continuation or promotion.

Report20/30/50/60/120/180/240min best-feasible curves, time to native targets,
mechanism activation, useful-gradient throughput and final lineage provenance.
These cutoffs are descriptive; main endpoint remains the full four hours.
Compare actual wall-clock costs, not evaluation counts as a proxy for GPU time.
Meta-learning would need actual action/continuation outcomes and topology-disjoint
splits; these four trajectories do not supply missing counterfactual labels.

Record exact GPU allocations once under the shared usage lock. Preserve failed
attempts, dependency skips and all original data. Leave unrelated jobs untouched.
