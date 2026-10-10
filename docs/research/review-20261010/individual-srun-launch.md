# Individual srun campaign, October 10

**Follow-up14:31 Berlin:**30 experiments RUN, none queued, and30 C/R/CR
requests closed unreleased after failed semantic qualifications.
The retained raw proves repeated-batch matching in our verifier caused those
failures. L and both controls qualify. See the
[failure diagnosis and actual release states](qualification-order-failure.md).
The launch snapshot below preserves its original13:45 cutoff.

At **13:45 Berlin**, all **66 worker requests have verified numeric Slurm
identities**: six engineering qualifications are RUNNING and sixty four-hour
experiments are PENDING with `JobHeldUser`. The detached individual controllers
are alive under the expected user and command. Each experiment is released only
after its matching qualification completes with validated semantic evidence.
This is actual queue admission, not a prepared plan.

## Scope and authority

The human requested individual `srun` submissions after reauthentication and
explicitly confirmed: **“SSH logout survival is sufficient today.”** This is a
campaign-specific replacement for the earlier batch-only/reboot-survival
requirement. Detached clients execute on the Galvani login host. Login-host
restart survival is unqualified and is not required for this campaign. Only
lightweight submission and monitoring execute on that host; all CUDA, evaluator
calls and semantic history verification execute inside allocated A100 steps.

The target remains `mlcloud-galvani`, Slurm cluster `galvani`, user `gfh527`,
account `gehler`, QOS `normal`, partition `a100-galvani`. Every worker requests
one A100, two CPUs,32GiB and excludes `galvani-cn213`.
The live normal policy exposes **36 simultaneous jobs / GPUs and300 submitted
jobs**. The former four-lane restriction is removed. Queue admission does not
promise allocation before the frozen actual-start cutoff of **16:15 Berlin**.

## Actual admissions

| Scope | Actual IDs | State at13:45 Berlin | Timing |
|---|---|---|---|
| Corrected zero-Objective infrastructure gate |2953697|Validated COMPLETED0:0|13:33:17–13:33:31 actual|
| C qualification |2953703|RUNNING; allocated runtime passes|13:42:17 actual start|
| CR qualification |2953704|RUNNING; allocated runtime passes|13:42:17 actual start|
| L qualification |2953705|RUNNING; allocated runtime passes|13:42:17 actual start|
| MAL4-old qualification |2953706|RUNNING; allocated runtime passes|13:42:47 actual start|
| MAL5-new qualification |2953707|RUNNING; allocated runtime passes|13:42:47 actual start|
| R qualification |2953708|RUNNING; allocated runtime passes|13:42:47 actual start|
| Sixty four-hour experiments |2953709–2953769, **excluding2953758**|PENDING, held for matching qualifications|No actual science start yet|

Use the immutable exact registration rows, not the numeric range, for cloud
operations. There are60 science IDs;2953758 is outside this campaign.
Each qualification receives2100 Objective seconds and45 minutes of allocation.
Qualification completion and verification are estimated around14:18–14:25,
subject to compilation/export/verification overhead. Science receives14400
Objective seconds and4h30 allocation time. A run starting around14:25 has an
estimated endpoint around18:25 plus startup/export overhead. Actual starts after
16:15 produce a zero-evaluation skip; budgets are never shortened to force an
endpoint by evening. Held science closes without evaluation if its qualification
fails or misses the release deadline.

The exact portfolio remains **40 new-method runs and20 controls**. C creates
coordinated donor-block proposals; R auditions phases before all parameters;
CR combines both; L performs bounded, charged phase repair before audition.
Each method has ten requests. MAL4-old and MAL5-new also have ten each.
Eight fresh topologies at the first optimizer seed form48 primary arms; two
separate topology repeats at the second optimizer seed form12 additional arms.
The repeats are not counted as additional independent topologies.

## Confirmed local adapter fix and remaining batch uncertainty

First individual gate **2953668** was admitted, allocatedcn202 and FAILED1:0
before CUDA or Objective execution. Our batch-oriented runtime required
`SLURM_JOB_GPUS`; this `srun` step supplied `SLURM_STEP_GPUS=3` instead.
Its raw failure, source and identity remain frozen.

A fresh source bundle queries the live exact Slurm allocation and validates its
owner, account, partition, QOS, nonce, RUNNING state and one allocated GPU.
It then requires the GPU variable corresponding to the actual `BatchFlag`:
step GPU identity for an interactive allocation, job GPU identity for a batch
allocation. Cgroup and exact allocated CUDA-to-PCI/UUID checks remain required.
Gate2953697 verifies one A10040GB, CUDA13, JAX GPU/x64 and the full executed
source closure. All six qualification runtime admissions pass those checks.

The **seven earlier pre-ack batch I/O rejections remain unresolved failures**,
with no numeric admission. Those tests were already individual `sbatch`
requests. Individual `srun` avoids that rejected batch persistence path; it does
not establish its server errno or prove a storage quota was exhausted. V5's
missing `WORK` remains a separate local pre-sbatch failure. No support message,
credential change, original-job cancellation or Codabench change occurred.

## Control and retention

The source aggregate is
`26f3796f66f9f129a46bf82cd9f3d842085a86228592260dde5eb08aab0fd410`.
Unique task/nonce reservations forbid retries. Every `srun` request starts held;
its numeric submission and exact scheduler identity are persisted before release.
All66 registrations retain source/spec/script and ledger hashes.

Each qualification executes the existing full-history and mechanism verifier
inside its allocation. Its source, package and semantic verdict must match its
actual successful terminal accounting. Each science controller binds its
immutable release-rule bytes, successful infrastructure receipt and matching
qualification spec/nonce/source/package before release. On a failed gate, it may
close only its own durably identified, still-held, never-released request.
No released or unrelated job is cancelled. The heartbeat only observes.

Focused checks pass for batch/step GPU selection, wrong owner/GPU/state
rejection, exact held resources/node counts, and release blocking on failed or
changed gate/source/package/job identities. All66 manifests and Bash scripts
validate; all60 scientific package/topology/optimizer/budget tuples match the
original portfolio. Actual scientific qualification and four-hour results are
still pending. Read-only monitoring retains exact raw terminal histories before
reporting validated endpoints. Repository audit commands also pass:2374 tests,
artifact validation, doctor,28-campaign audit and compilation.

Evidence: [validated live state](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T114523Z/validated-state.json),
[raw transport and queue/accounting snapshot](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T114523Z/snapshot.json),
[successful infrastructure verdict](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T113457Z/tasks/infra-individual-63e1faa2/validated-infra.json),
[failed first gate](../../../.journal/day-review-20261010/individual-dispatch/failed-infra-registration.json),
[frozen deployment and authority](../../../run_data/day-review-20261010/deployments/day-review-20261010-individual-63e1faa2/deployment.json),
[66 exact frozen requests](../../../run_data/day-review-20261010/deployments/day-review-20261010-individual-63e1faa2/individual-worker-plan.json),
[release/supervisor authority](../../../run_data/day-review-20261010/deployments/day-review-20261010-individual-63e1faa2/worker-dispatch-intent.json).
