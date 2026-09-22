# ARCHITECTURE-SEARCH-001

Approved September22,2026: two algorithms, two previously evaluated topologies
each; exactly four 14,400-second scored arms on two serial GPU lanes. There is
no standing cumulative GPU-hour cap. No submission change, automatic expansion,
retry, remote deletion or heartbeat is authorized by this experiment.

## Decision and evidence

Test whether changing local optimization geometry or allocating long-lived basin
search can improve the complete four-hour endpoint. Existing fixed proposals
won substantially on423 but harmed424 by+0.03557; both are development cases.
They deliberately cover a large win and a failure, not an unseen confirmation.
The historical native controls are completely retained and locally validated in
`prior.json`: N423=0.3566827047954641, N424=0.15167487074229605. Preserve source,
base, topology and optimizer seeds, diagnostic population, initial1024 candidates
and native16 selected starts exactly; reject mismatches before new search.

Earlier late single-incumbent BFGS relay failures do not answer from-start
batched quasi-Newton performance. Failed short restart policies do not answer
long-lived protected-anchor/scout allocation. These are whole-policy comparisons;
QN uses8 chains and BASIN16, so gains cannot be attributed solely to a single
optimizer equation. Subsequent ablations would require a new experiment.

## QN: independent batched L-BFGS

Use first8 of the exact native16 selected logit-space vectors, independent
limited-memory histories of8 pairs, exact original-loss gradients, infinity-norm
direction cap0.5. Batched Armijo search uses c1=1e-4 and8 trial scales1 through
1/128. Re-evaluate accepted points for exact gradients. Admit curvature only
when finite and sTy>1e-10||s||||y||; otherwise clear that chain's history.
Invalid or non-descent histories are explicitly reset to steepest descent.
After3 unsuccessful line searches, restart that chain at the least-used point
of the full initial pool, resolving ties by stable merit ordering. Retain every
evaluated line-search trial, including rejected trials, in the scoring curve.
There is no Adam tail or unscored optimization. Logit coordinates preserve the
public Objective contract but do not eliminate sigmoid saturation.

## BASIN: persistent anchors with long-lived scouts

All16 native starts enter original-loss Adam. Even slots are8 anchors, never
replaced. Odd slots are8 scouts. Clip gradient norm1, beta=(0.9,0.99), eps1e-8;
learning rate decays linearly0.2 to0.02 on the total scored clock. Bias correction
uses each lineage's actual age. Nonfinite gradient components become zero and
are counted; nonfinite losses never enter the archive.

At local-search start+3600 and+7200seconds, replace exactly4 worst eligible
scouts by archived feasibility merit; minimum actual lifetime3600seconds.
Keep every surviving coordinate, moment, age and archive byte-identical.
Two parents come from best refined feasible archives, or finite merit archives
if no feasible archive exists; two come from stable top256 initial-screen
candidates. Add independent Gaussian noise with logit sigma0.4. Reset only
replaced lineage state. Native feasibility merit is loss when feasible,
otherwise1000+penalty. Retain all parents, perturbations and complete before/
after state for replay. No third generation; late refinement is protected.

## Common public contract and runtime

Only supplied Objective's documented public evaluation/gradient/metadata APIs.
Zero instance-specific evaluations before start_logging. Native screening,
compilation, Python control, I/O and all search calls consume the same4h clock.
Gradient batches4 and value batches8, with genuinely evaluated duplicate-last
padding to keep shapes fixed; all duplicates count in eval_count and the curve.
Retain requested masks so padding cost is explicit. Endpoint is minimum feasible
logged loss at timestamp<=14400, even if a trial is rejected by the optimizer.
The adapter's improvement events cover post-initialization search; the final
endpoint reconstructs the complete curve including screening.

Exact target: SSH mlcloud-galvani, cluster galvani, user gfh527, account gehler,
partition a100-galvani, normal QOS, one A100-40GB per arm,4CPU,32G host memory.
Frozen runtime/dependency/package hashes and zero-evaluation infrastructure gates
must pass. Research briefs and primary sources are in
`docs/research/2026-09-22-{kernel,physics,ml}-redesign.md`; independent review in
`docs/research/2026-09-22-architecture-adversarial-review.md`.

## Schedule and interpretation

Lane A: QN423 then QN424. Lane B: BASIN424 then BASIN423. Both lanes
are eligible immediately. The user explicitly authorized existing U420 job2904809
to finish independently as a temporary third lane. Each arm has its own5min infrastructure gate and4h35
allocation limit; the scored budget is exactly4h. At most two GPUs for this schedule, temporarily three including existing U420.
Dependency afterok prevents continuation after technical failure. A weak valid
first result does not skip the second topology. Queueing and setup extend elapsed
schedule beyond8h per lane. Total allocation estimate18h40 GPU is accounting,
not a cumulative approval threshold. Durable Slurm controllers need no laptop.

Compare each family with native on each case and, secondarily, existing fixed
proposal results. Report half/hourly curves, total and useful evaluations,
line-search acceptance/curvature/restarts or scout lineage survival/replacement,
runtime and overhead. Propose a fresh panel only if mean delta<=-0.01 and worst
harm<=+0.02 across both cases; this is a next-decision rule, not statistical
significance or promotion authority. Otherwise diagnose the failed mechanism or
endpoint before proposing more runs. Neither family is trained meta-learning:
this records trajectories useful for future cost-aware algorithm selection and
post-adaptation utility learning, which requires topology-disjoint evaluation.

Retain frozen source/scripts, full raw results, arrays, gradients, candidate
histories, curves, controller logs and exact accounting locally with hashes.
Charge exact GPU time once under usage lock at terminal, removing only this
schedule's reservation. No ranking claim from these two development cases.
