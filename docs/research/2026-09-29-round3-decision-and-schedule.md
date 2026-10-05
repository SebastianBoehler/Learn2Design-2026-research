# Round 3 recommendation and approved Galvani campaign

September 29, 2026. Initial planning clock: **12:30 Europe/Berlin**. The user
subsequently approved this new campaign on **Galvani A100, three lanes**, including
preflight and launch. The closed DEADLINE-PANEL campaign remains closed. Capacity
is not booked, and submission upload requires separate approval. The earlier H100
proposal and its frozen source bundle remain historical, unmodified evidence.

## Recommendation

**Prepare R as the provisional Round 3 entry, and compare S/N/R on two new A100
contexts before choosing between R and N.** R is a credible changed method with
measured upside; uncertainty alone is not a reason to resubmit S. N remains a
credible complete alternative. Do not invent another optimizer variant tonight.

| Existing full A100 evidence | S mean | Challenger mean | Challenger minus S |
|---|---:|---:|---:|
| R, common G1/G2 | .158801 | .137055 | −.021746 |
| N, common G1/G2/G3 | .242983 | .155807 | −.087176 |

These rows have different denominators and cannot rank R against N. R loses G1
and wins G2; N loses G1/G2 and wins G3. R was selected on its same two cases.
No repeat or H100 confirmation exists. The independent evidence review
recomputed all twelve retained endpoints and checked their raw hashes.

R uniformly refines 64 shortlisted donor starts for 24 evaluations each, then
admits 16 diverse best-visited points into S's mixed-clock search with fresh
moments. N is the complete native donor/restart policy. This is a substantive
initialization change, not a new learned controller. On G2, R is behind S at
three hours but ahead after four; short endpoint pruning is inappropriate.

The reviews converge for different reasons: numerical analysis prioritizes late
continuation; search analysis finds no validated action-value model; empirical
review keeps N in the matched panel; engineering prioritizes exact packaging and
removing workstation-dependent advancement. R/S on three contexts remains the
alternative if R is already the fixed choice; it gives broader R coverage but
does not resolve the live R/N choice. We choose the latter question now.

- [Numerical optimization and physics](2026-09-29-round3-numerical-review.md)
- [Search allocation and initialization](2026-09-29-round3-search-review.md)
- [Evidence and adversarial review](2026-09-29-round3-evidence-review.md)
- [Deployment and resource engineering](2026-09-29-round3-deployment-review.md)

## Exact approved experiment: ROUND3-A100-20260929

| Case | Topology seed | Optimizer seed | Methods | Scored horizon per method |
|---|---:|---:|---|---:|
| F1 | 1447428338 | 929101 | S, N, R | 14,400 seconds |
| F2 | 1759889150 | 929102 | S, N, R | 14,400 seconds |

The [draw receipt](evidence/2026-09-29-round3-contexts.json) fixes the first two
unfiltered draws from RNG seed 2026092901, separate optimizer seeds, public
topologies, physical base hashes and zero-evaluation construction. Both happen
to have five power coordinates; that was not an inclusion rule. The unused third
draw is not a reserve. No seventh arm, repeat, replacement or adaptive extension.

Each full arm executes its exact standalone ZIP in a fresh process/container,
with 4h30 total participant runtime including warmup and finalization. Full runs
use their nominal four-hour policy schedule. Mechanics uses the already observed
G1 context (topology 1276646315, optimizer 928101) for a 600-second prefix while
retaining that nominal schedule, so it cannot select policies or inspect the new
cases early. It must finish the R refinement and enter its main loop; no score
threshold is applied. An incomplete or failing mechanic stops science.

Target **Galvani / `mlcloud-galvani` / user `gfh527` / account `gehler` /
`a100-galvani` / QOS `normal`**. Live preflight verified that identity, partition
membership, fair-share, existing user jobs and the existing virtualenv/package
metadata. Exact receipts are in
[`galvani-preflight/`](../../run_data/round3-preparation-20260929/galvani-preflight/identity-capacity.json).
The remote WORK root and executable are frozen in the machine-readable plan;
invoke the virtualenv's `bin/python` path rather than its system-Python realpath.
The scheduler chooses one node from the partition. Actual hostname, GPU, runtime,
CPU affinity and memory cgroups must qualify before scoring. Existing unrelated
jobs remain untouched. The capacity snapshot has no unreserved three-GPU slot;
queue admission remains uncertain. No Ferranti or RunPod action is included.

Use one **one-node, three-GPU, three-task, 09:45:00** scheduled bundle: 4 CPUs and
32GiB per task, 12 CPUs/96GiB total, one A100-PCIE-40GB visible per task. Precede it
with the separately registered zero-evaluation infrastructure gate within its
original **300 GPU-second** allowance. The [launch record](2026-09-29-round3-galvani-launch.md)
retains the manually reviewed probe corrections and their actual accounting.
Its gate must finish before releasing the bundle, preserving
the three-GPU concurrency cap. Maximum total GPU allocation is **105,600 seconds
= 29h20m**; scored science is 24 GPU-hours. Cap includes idle gates and headroom,
not just physics time. No automatic retries or provider switch. The bundle may
exit early after all work, so this is a ceiling, not a forecast.

The bundle is a deliberate tradeoff: retaining three GPUs avoids a second queue
wait and additional scheduler submission machinery, but may wait longer for
contiguous capacity and charges GPU time during validation. Its feasibility
must be checked against the actual partition before it is accepted.

## Durable execution and failure behavior

The old launcher transfers and validates on the workstation before releasing
successors. The new [compute-node driver](../../lab/round3_campaign/README.md)
executes the whole fixed schedule from one frozen bundle:

1. Verify source/archive/assignment identities and per-task runtime and resource
   isolation; run three mechanics prefixes in parallel. Setup, prefixes and their
   validation share one 30-minute envelope, not separate 30-minute child limits.
2. Validate their durable results on the compute node. Only a passing scientific
   gate starts the three full F1 arms, each bounded to 4h30.
3. Persist and re-read all F1 traces/results, reconstruct endpoints and verify
   source/base/seeds, process success and policy execution; allow five minutes
   for this gate. Only all-three success starts F2. Intermediate loss cannot
   change the fixed second wave.
4. Run F2 for at most 4h30 and reserve ten minutes for final durable validation.
   Preserve partial science on failure; never relabel a failed policy complete.

Use the existing held-submit/identity/persist/readback/release controller for the
two exact scheduler allocations. Scientific stage advancement happens inside the
scheduled compute job; it has no SSH callback or login-host daemon. It survives
workstation disconnect and login reboot, not compute-node failure. No resume is
silently substituted for a fresh complete arm. A missed cutoff records `not_run`
and performs zero new evaluations. On stage failure, already running siblings
may finish within their fixed bounds; do not start successors or replacements.

The isolated driver is implemented and locally tested for failure,
corrupt/missing receipt, wrong source/base/seed, cutoff, duplicate invocation and
advancement without an observer. The bounded live qualification must prove the actual
per-task GPU/memory isolation and compute-side validation/advance path while
the observer is disconnected. The single-GPU infrastructure smoke cannot prove
three-way isolation: require separately bounded job steps/cgroups and that proof
from parallel mechanics before F1. Inject missing/corrupt science receipts in
local F1-to-F2 gate tests. Do not reboot a shared login node to test this.
The current proposal does **not** claim those runtime checks already passed.

Public Objective calls/history own scoring; no simulator bypass. Periodic durable
trace capture must be charged and identical across methods, with its overhead
reported. This is a measurement wrapper around the exact submitted optimizer,
not byte-identical historical trajectories or a simulated official result.
Pin the compatible package set and record the actual driver/JAX/CUDA/container
identities. This A100 campaign leaves H100 transfer and official-container parity unverified.
Start each 4h30 limit at participant container/payload start, including any per-arm
extraction, installation, import and finalization. Do not time only `optimize`.
Enforce absolute F1/F2 start cutoffs as well as the outer job wall time.

An approved overnight campaign also gets a fresh Codex heartbeat, quiet while
unchanged, notifying on failure, completion or required action. It observes and
retains evidence; it is not the mechanism that advances the cluster schedule.
The closed campaign heartbeat stays deleted. Retain remote and local raw; no
cleanup or cancellation of released jobs is included in this proposal.

## Decision rules

Require all six planned cells for a complete comparison. Each scientific gate
requires a finite feasible endpoint; this is an explicit campaign qualification,
not an inferred competition rule. Derive each endpoint
only from timely Objective-admitted feasible values and average the two cases
equally. Do not drop failures/no-feasible cases or fabricate organizer replacement
scores. Match hardware, dependency set, base and optimizer seed within each pair.

R is nominated before this panel: its prospective R−S contrast supplies new
confirmation evidence. Selecting the lower fresh mean of **R and N**, with exact
ties resolved R then N, is a separate new selection and remains susceptible to
winner bias. Report all per-case effects, N−S, R−N, maximum harm and influential-
case sensitivity. Win count and harm are diagnostics, not invented eligibility
rules. Do not pool this fresh panel with old A100 means or impute R on G3.

If the nominee beats S's fresh mean, recommend it with this limited evidence.
An exact tie with S is no measured gain; retain the changed-method nomination
with that statement and the same explicit upload decision.
If both changed methods lose S's mean, report unfavorable performance evidence
plainly and bring the performance/information-value tradeoff to the user before
upload. Do not automatically revert to S, and do not call novelty improvement.
Missing capacity/results do not erase existing R evidence or authorize new arms;
produce the exact readiness and uncertainty report for the checkpoint decision.
No numerical loss threshold forecasts top five or top three. Previous observed
ranks were 31/43 and 10/60 on different panels and fields.

## Backward schedule, all times Europe/Berlin

| Milestone | Target | Hard latest / response if missed |
|---|---|---|
| Local package, source review and offline driver checks | Sep29 14:00 | Do not dispatch before checks pass |
| Galvani preflight, environment and five-minute infra gate | 14:00–15:00 | Finish before science bundle release |
| Registered autonomous bundle starts | 15:00 | **18:00**; later start records not-run, no science |
| Mechanics and gate | 15:00–15:30 | At latest 18:00–18:30 |
| Full F1 batch | 15:30–20:00 | **Start by 18:30**, finish by 23:00 |
| Durable three-arm scientific gate | 20:00–20:05 | At latest 23:00–23:05 |
| Full F2 batch | 20:05–Sep30 00:35 | **Start by 23:05**, finish by 03:35 |
| All cluster validation complete | 00:45 | **03:45** |
| Local retention, comparative review, package qualifications | 06:00 | 07:30; report any unresolved gaps |
| Candidate and exact ZIP frozen; user decision sheet ready | **08:00** | No performance-changing code after freeze |
| Exact-package upload approval and portal readback | 08:00–09:30 | Upload target **10:00**, subject to approval |
| Official Round 3 deadline | Sep30 **13:59** | 3h59 buffer after target upload |

Targets assume actual capacity; none is a reservation. Campaign launch is approved;
upload is not. The
[official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026#timeline)
and [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
were rechecked September 29. September 29 AoE ends September 30 at 13:59 Berlin
(last full minute). Only the final entry before October 15 AoE determines final
competition ranking. Round 3 is a development checkpoint on ten new cases.

## Submission preparation and final research lane

New draft R and S/N comparison ZIPs are built from preserved submission213
assets and hash-verified frozen algorithm modules. They use one direct public
`OptimizationAlgorithm` subclass with an explicit entry method, preserve
attribution, and record every added wrapper behavior. All three pass the current
official static validator and isolated import checks. Exact ZIP members/hashes
and algorithm dependency closure were checked independently; see the deployment
review for receipts and the validator's seven reviewed warnings per ZIP.
Submission213 and `submissions/current/manifest.json` remain unchanged.

The earlier [frozen H100 proposal](../../run_data/round3-preparation-20260929/campaign/proposal.json)
binds 38 source/input files and nine assignments. Its source identity is
`ca51cb018928cefdf5acc0d381ee614b18b1af2377271cff6858ab3754e38a85`;
archive SHA-256 `3508a7da62fbff145a151edd4a0504ec5cc42b9f29bd0884afec5c4081d41558`.
Its **1,775-test audit**, artifact/doctor/catalog/compile checks and unapproved
CLI refusal apply only to those historical frozen bytes. See its
[audit receipt](../../run_data/round3-preparation-20260929/final-audit.json),
[entry checks](../../run_data/round3-preparation-20260929/frozen-entry-checks.json) and
[independent integration receipt](../../run_data/round3-preparation-20260929/independent-frozen-integration.json).
That integration check verified reachable entry dependencies and source equality
at its freeze; current Galvani driver/resource revisions intentionally differ.
The [Galvani launch record](2026-09-29-round3-galvani-launch.md) binds the current
source, its final local audit and exact scheduler identities. Live infrastructure
and parallel mechanics qualification remain mandatory; historical tests and
runtime metadata alone do not satisfy those gates.

Before upload, review the exact qualified ZIP hash, public API/lifecycle,
dependency installation, no-network imports/assets, feasible logged results,
4h30 container cap, memory use and source attribution. This Galvani campaign does not establish H100 qualification; static validation or
CPU import does not establish it either. If evidence requires changing the
entry after testing, create a new package identity and requalify that change.
No Codabench upload authority is included here.

After Round 3, use the cleanup freedom for controlled complete-state continuation
versus replacement, followed by an online full-policy comparison. Preserve
coordinates with their matching moments/ages, random state and remaining budget;
do not mistake an incumbent archive for a paused trajectory. The search review
specifies this experiment. Broader seeds/contexts and an independent final panel
matter more than another unused probe allowance or an untrained router. Those
October experiments need their own evidence-driven proposal and resource scope.
