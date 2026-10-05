# Round 3 deployment and deadline review

**Scope revision, September 29:** the user subsequently approved Galvani A100,
three lanes. The [current campaign plan](2026-09-29-round3-decision-and-schedule.md)
supersedes this review's H100 proposal and authorization state. This dated review
retains its original evidence; A100 confirmation leaves H100 transfer unverified.

September 29, 2026, 12:33 Europe/Berlin. Deployment persona; local inspection only.
There are 21h27m until the September 30 10:00 upload target and 25h26m until
the recorded 13:59 Berlin deadline. Capacity is neither inspected nor booked.
The decision-changing check is whether the exact candidate ZIP can execute a
complete four-hour policy with retained feasible evidence inside 4h30 on H100.

## Recommendation and current readiness

Prepare R as the candidate, with matched entry-adapted S/N companion packages.
Use one bounded compute-node schedule for the next approved campaign. The existing
deadline launcher cannot satisfy the new unattended-advancement requirement.
No new cloud action, spending, upload or submitted-artifact replacement is authorized.

The current [official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/submission.md)
specify root `submission.py` and `requirements.txt`, H100 SXM5 80GB, 16 vCPUs,
128GiB RAM, 40GiB disk, Ubuntu 22.04/CUDA13, four scored hours and a 4h30
total runtime. The current validator checks archive/source form; its local mode
does not reproduce official infrastructure. The [official timeline](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/README.md#timeline)
retains September 29 AoE for Round 3 and October 15 AoE for the final entry.
Upstream was read live; the validator source is retained with its commit and hash.

| Boundary | Current evidence |
|---|---|
| Measured R method | Completed A100 G1/G2, exact frozen source and raw receipts |
| Portable ZIP | R/S/N built reproducibly; frozen optimizer dependencies preserved |
| Static admission | Current official validator passes all three, seven warnings each |
| Isolated import | All three load outside the checkout and reconstruct expected fork hashes |
| Package physics/mechanics | Not run |
| H100/full-budget package execution | Not run |
| Official container/disk/CPU/RAM qualification | Not established |
| Durable overnight compute driver | Implemented; 16 local failure/control-flow tests pass; live isolation pending |
| Upload | Not authorized; submission 213 remains unchanged |

## Concrete local packages

Builder: [lab/round3_package/build.py](../../lab/round3_package/build.py).
Rebuild into a new path with `.venv/bin/python -m lab.round3_package.build
--method R --output <new-path>.zip`; methods are limited to the review's S/N/R.
The builder verifies the entire frozen deadline source ZIP, manifest and members
before choosing the portable dependency closure. It never reads mutable working
optimizer modules or changes submitted/frozen artifacts.

| Method | ZIP SHA-256 |
|---|---|
| R | `8969ec0bd2930097defef2e8e623b69aac1dc7e51bc785f5bda9509f28dc65c0` |
| S | `93d70621b4257b3dabe58f7ce9cc643ea04778253a87a79177ea49feacf4a350` |
| N | `3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96` |

Files: [R draft](../../run_data/round3-preparation-20260929/draft-r.zip),
[S comparator](../../run_data/round3-preparation-20260929/draft-s.zip),
[N comparator](../../run_data/round3-preparation-20260929/draft-n.zip),
[R manifest](../../run_data/round3-preparation-20260929/manifest-r.json),
[static receipt](../../run_data/round3-preparation-20260929/static-validation.json),
[isolated local checks](../../run_data/round3-preparation-20260929/local-checks.json).
Each ZIP is about 94.55MB and includes attribution, original license/provenance,
donor assets, requirements, exact scientific modules and a member identity record.

The new entry directly subclasses `OptimizationAlgorithm` because the official
static checker cannot resolve the old indirect entry. It delegates to the frozen
loader, sets the measured x64 setting and surfaces recorded phase failures.
The existing narrowly recognized prelogging screen-warmup recovery remains intact.
No new optimizer fallback is added. S is consequently an entry-adapted comparator,
not byte-identical submission 213. Scientific forks match retained S/N/R receipts.

Campaign file observers are excluded. This can change timing and therefore the
trajectory: exact package execution is required for the next matched comparison.
The inner optimizer overwrites the Objective algorithm label; identify arms by
explicit method, fork and ZIP hash, never by that label alone.

Four static warnings refer to `_optimization_pairs` on synthetic public-context
objects created from documented `optimization_pairs`; call sites were reviewed.
Three warnings say inherited JAX/dfbench/differometor requirement declarations are
organizer-managed and ignored. Preserving those declarations does not pin the
organizers' evaluator. Record actual installed versions and evaluator hashes.
Ten focused tests cover source corruption, no-clobber/determinism, scientific byte
preservation, isolated constructors, fresh instances, x64 and surfaced failure.
No Objective evaluations were performed by these checks.

## Why the previous control plane is insufficient

[deadline launch](../../lab/deadline_panel/launch.py) invokes one stage from the
workstation, waits for each detached controller, fetches with rsync, then validates
locally before the next stage. SSH expiry therefore blocks advancement even while
Slurm jobs survive. [remote_worker](../../lab/campaigns/remote_worker.py) detaches
a login-host process; this alone cannot survive a login-node reboot. The frozen
launcher also hard-codes its source, A100 identity, campaign and old deadline.

The shared held-submit controller supplies exact job identity, nonce reservation,
no-clobber ledgers and recovery. It automatically releases its job after identity
verification and has no separate persistent dependency-DAG gate. Its current spec
requires positive GPU count, so a zero-GPU supervisor needs additional work.
Plain `afterok` cannot assert raw integrity, declared policy or scientific validity.

## Smallest suitable new architecture

The prepared [compute driver](../../lab/round3_campaign/driver.py) uses one proposed
Slurm bundle: one node, three tasks, three H100 GPUs, 16 CPUs per
task, 384GiB total RAM, 09:45:00 maximum. A compute-node driver starts three
exclusive `srun` workers, each bound to one GPU, 16 CPUs and 128GiB. Each worker
executes its extracted exact ZIP in a separate directory/process. The driver and
all stage inputs reside under the private campaign WORK directory before release.
No successor stage requires SSH, a login daemon, local retention or a heartbeat.
The driver requires separate source-bound authorization and the shared controller's
exact durable `identity.json` before any step. A one-use state claim prevents
replay. All nine assignment/plan identities are checked before the first worker.

Run 30 minutes of simultaneous mechanics: 25 minutes maximum for prefix workers
and five minutes for validation; then
S/N/R on fresh case F1 for at most 4h30 each, a five-minute durable validation
barrier, and S/N/R on F2 for at most 4h30 each, followed by ten-minute finalization.
Each full run has a 14,400-second Objective budget and its own 16,200-second
outer process limit. A nonzero exit, incomplete horizon, wrong identity, missing
raw or failed reconstruction stops advancement. Preserve all partial results.
No retries or replacements. A failed child stops its active siblings through their
own `srun` process groups. At most 30 seconds of failure retention uses the existing
validation reserve; a timed-out arm remains failed even if it exits successfully
while flushing. Decisions never erase failed or missing arms.

The maximum is 29h15m allocated GPU time plus one separate one-GPU five-minute
zero-Objective infrastructure smoke: **29h20m**, peak three GPUs. A diagnostic
failure also stops early. Exact accounting is job allocation time; stage scientific
receipts use job ID plus task/stage IDs, rather than inventing separate Slurm jobs.

This is a proposal for Ferranti `h100-ferranti`; user/account/QOS, node capacity,
wall-time policy and runtime are unverified until an authorized exact preflight.
Contiguous three-GPU capacity and the longer reservation may worsen queue delay.
If unavailable, revise the schedule explicitly; do not silently switch accelerators.
The whole bundle architecture avoids new scheduler dependency support. Local tests
exercise source/assignment corruption, duplicate starts, cutoff, runtime differences,
missing receipt, shared resources and child failure. A real local subprocess test
proves timeout remains failure through graceful exit. The driver requires three
distinct GPU/step identities, disjoint measured CPU affinity and memory limiters,
and matching runtime compatibility across all stages. Actual Slurm isolation
remains unverified. The [offline campaign package](../../run_data/round3-preparation-20260929/campaign/proposal.json)
freezes the implementation, assignments and inputs after combined local checks.

## Backward schedule and release checks

| Berlin time | Required outcome |
|---|---|
| Sep 29 14:00 target | Local package/control-flow checks and exact proposal frozen |
| 14:00–15:00 | Authorized exact-target preflight and bounded infrastructure checks |
| 15:00 bundle target | Whole approved schedule starts through exact controller |
| 18:00 hard actual-start cutoff | Compute driver admits schedule or exits before scoring |
| 23:05 latest F2 start | First panel durably validated; cutoff applies in driver |
| Sep 30 00:45 target / 03:45 hard end | Both panels and final evidence durable on cluster |
| 06:00 | Local retention and complete matched comparison reviewed |
| 08:00 | Scientific choice and exact final ZIP frozen |
| 08:30 | ZIP readback, qualification receipt and concrete upload approval request |
| 10:00 target | Approved upload plus portal identity/status readback |
| 13:59 official deadline | Remaining upload buffer, not routine research time |

The dispatch targets are proposed, not queue guarantees. The driver checks both
absolute cutoffs and remaining allocation time before each child process.
Its fixed 23:05 F2 cutoff preserves finalization within the 03:45 outer deadline.

Local tests cover duplicate starts, wrong package/runtime, corrupt/missing raw,
failed child and exhausted budget/cutoff. During bounded live qualification,
demonstrate advancement after the workstation observer exits, with no SSH
callbacks in the compute driver. A login reboot does not kill this scheduled
compute process; compute-node loss remains a preserved failure, never a retry.
After launch, a quiet heartbeat may observe and retain exact registered resources;
it is not part of scientific advancement. Upload authority remains separate.
