# ML Cloud operating contract

Read this file before any Galvani or Ferranti setup, job submission, monitoring,
cancellation, or storage cleanup. It governs future campaigns only and never
authorizes a GPU run by itself.

## Local and scheduler identity

The operator workstation has local SSH aliases `mlcloud-galvani` and
`mlcloud-ferranti`. Their key, username, MFA material, and recovery codes stay
outside this repository. Never copy credentials, SSH configuration, or secret
environment files into the checkout or a job log.

Live state verified on 2026-09-04:

- Galvani Slurm account: `gehler`
- QOS associations: `normal,vs`
- `$HOME` mode: `0700`
- `$WORK` mode: `0755`, below a `0750 root:gehler` group-only parent
- default umask: `0022`
- normal A100 partition: `a100-galvani`
- preemptable A100 partition: `a100-preemptable-galvani`

Treat this list as a dated observation. Re-query the scheduler before every
campaign; current Slurm output overrides this document.

`docs/submission.md` is the sole authority for official evaluator hardware.
Galvani, Ferranti, and official-evaluation rows are separate hardware lanes and
must not be pooled without an explicit transfer gate.

## Resource and isolation model

Slurm assigns consumable GPU, CPU, and memory resources and enforces jobs with
cgroups. A requested GPU is job-scoped, but the physical node is not exclusive
by default: other users may occupy other GPUs and CPU/memory allocations on the
same node. Shared-node load may affect wall-clock throughput, compilation, I/O,
or thermals even when scientific state and seeds match.

Do not inspect, signal, or clean up another user's processes. Keep work inside
the Slurm allocation. Slurm cgroups terminate job processes at job end; any
surviving process is an infrastructure failure to report, not a reason for a
broad `pkill`, `killall`, or process sweep.

Login nodes are only for lightweight file preparation, compilation checks,
submission, and monitoring. Run JAX, Python optimization, evaluator calls,
package builds, and intensive I/O on a scheduled compute node.

## Preflight gate

Before `sbatch`, complete every item:

1. Obtain current user authorization for the exact campaign action. Earlier
   access approval is not approval for a new experiment.
2. Read the root authority chain and freeze the experiment source, seeds, arms,
   wall-clock budget, promotion/stop gates, expected outputs, and cleanup scope.
3. Run the required zero-evaluation and local validators.
4. Freeze the target SSH alias, cluster, account, partition, and QOS in the
   campaign before connecting. On that exact cluster, capture the live identity,
   partition policy, capacity, fair-share, and job state. The placeholders below
   must resolve from the frozen campaign rather than defaulting to Galvani:

   ```bash
   ssh <frozen-ssh-alias>
   SLURM_CLUSTER=<frozen-cluster>
   SLURM_ACCOUNT=<frozen-account>
   SLURM_PARTITION=<frozen-partition>
   SLURM_QOS=<frozen-qos>
   LIVE_CLUSTER=$(scontrol show config | awk -F= '/^ClusterName/{gsub(/ /,"",$2); print $2}')
   test "$LIVE_CLUSTER" = "$SLURM_CLUSTER"
   sacctmgr show associations user="$USER" format=Cluster,Account,User,Partition,QOS
   scontrol show partition "$SLURM_PARTITION"
   sinfo -S+P -o "%18P %8a %20F"
   sshare -A "$SLURM_ACCOUNT" -u "$USER" -l
   squeue -u "$USER"
   ```

5. Resolve every existing relevant job by exact job ID. Other tasks may belong
   to another thread; never cancel or adopt them by name, list position, or user.
6. Select the smallest adequate CPU, memory, GPU, node, and wall-time request.
   Use a normal partition unless the frozen protocol explicitly tolerates
   preemption and restart from a durable checkpoint.
7. Put a versioned batch script with the experiment source. Logs and result rows
   must use an experiment/job-specific path below `$WORK`, never `$HOME`.
8. Create private campaign directories with mode `0700` and run with `umask 077`.
   The observed default `$WORK` permissions and `0022` umask allow other members
   of the sponsoring group to read ordinary files.

Stop before submission if any identity, source, evaluator, dependency, hardware,
storage, or resource gate differs from the preregistration.

## Submission contract

Use `sbatch` for durable work and `srun --pty bash` only for bounded debugging.
Keep scheduler arguments in the versioned script rather than an unrecorded shell
command. A normal one-GPU script must state at least:

- exact job name and Slurm account;
- partition and QOS;
- one node and one task;
- exact GPU count, CPUs, memory, and wall time;
- absolute output and error paths below `$WORK` containing `%j`; `$WORK` and
  other shell variables are not expanded inside `#SBATCH` directives;
- strict shell mode and private umask;
- the single versioned experiment entry point.

Submission must run through a versioned, focused-tested on-cluster Slurm
controller under `set -euo pipefail` and `umask 077`. A pasted interactive
`sbatch` command is not an approved campaign control plane. The controller must:

1. acquire an experiment/task-specific no-wait lock and atomically reserve the
   cluster/user/nonce below the deployment-fixed
   `$WORK/.learn2design/slurm-controller` root;
2. freeze a unique submission nonce and validate every required cluster, Slurm
   user, account, partition, QOS, experiment/task, source hash, absolute log
   path, and identity-ledger field;
3. fail before submission if the final ledger, temporary ledger, or completed
   task identity already exists, or if `squeue`/`sacct` already contains the
   nonce;
4. read the exact batch-script bytes once, hash those bytes, and submit those
   same buffered bytes to `sbatch` on standard input so validation and submission
   cannot observe different script versions;
5. call `sbatch --hold --parsable` with explicit `--account`, `--partition`,
   `--qos`, and `--comment=<submission-nonce>` arguments;
6. parse `jobid[;cluster]`, require a numeric job ID, and require the submitted
   cluster to match the live frozen cluster;
7. atomically create a no-clobber ledger containing the job ID, cluster, Slurm
   user, account, partition, QOS, submission nonce, experiment/task ID, source
   hash, and exact submitted batch-bytes hash;
8. read the ledger back and verify `scontrol show job` matches every frozen field,
   including `UserId` and `Comment`, while the exact job remains held;
9. release only that exact cluster/job ID after all durable identity checks pass;
   and
10. on a failure before release, cancel only when the controller-created job is
    durably identified and verified held; otherwise quarantine it, preserve a
    durable failure row, and never submit a replacement automatically.

The shared nonce reservation uses private owner-controlled directories (`0700`)
and an owner-only immutable row (`0600`). It is a permanent tombstone: `run`
never treats an existing reservation as permission to submit, even when its
contents match. `recover` requires the exact reservation, full v2 attempt, and
same frozen specification. Do not delete or reuse a reservation automatically.

Once an `sbatch` attempt begins, a retry must never call `sbatch` for that nonce.
If acknowledgement or the controller is lost before ledger creation, reconcile
the frozen nonce against the exact cluster and Slurm user. Recover one matching
held job and finish persistence/verification; quarantine zero or multiple matches
without release or resubmission and require explicit operator resolution. This
rule must tolerate scheduler-visibility delay rather than treating an immediate
zero-match response as proof that submission failed.

After a numeric `sbatch` response or one-match nonce reconciliation, persist and
read back `submission.json` before `scontrol`. Before any fail-closed pre-release
cancel, persist and read back `rollback.json`, verify the exact job is still the
frozen held allocation, cancel only that ID, and preserve exact terminal
accounting in `rollback-confirmed.json`. A cancellation or accounting error must
not replace the original controller error.

Recovery checks an exact one-shot `sacct` identity row before `scontrol`. A job
that has aged out of `scontrol` can be finalized from accounting only when the
full identity ledger was already durably verified before release. Terminal
accounting beside only `submission.json` is quarantined; it cannot synthesize a
verified identity after the fact.

The cluster, Slurm user, and job ID—not its human-readable name—are the lifecycle
authority. The identity ledger is immutable; duplicate invocation must fail
rather than overwrite it. Do not daemonize work outside `srun` or create an
untracked second scheduler job.

Authorization to launch through this controller includes fail-closed rollback of
the exact unreleased held job created by that attempt. It does not authorize
cancelling a released, pending, or running job; that still requires current
explicit authorization for its exact cluster, Slurm user, and job ID.

`lab/campaigns/resilient_remote_tasks.py` remains the transport-resilient task
boundary for future GPU campaigns. For ML Cloud it must run the versioned Slurm
controller and recover the same immutable remote task after an observer reset;
it does not replace the held-submit/persist/verify/release Slurm lifecycle above.

The implemented boundary is split by responsibility:

- `durable_artifacts.py` provides future-only no-clobber persistence without
  changing historical experiment fingerprint inputs;
- `slurm_spec.py`, `slurm_scheduler.py`, `slurm_controller.py`, and the focused
  `slurm_*` ledger/validation modules freeze and enforce scheduler identity,
  deployment-wide nonce reservation, held submission, durable readback,
  release, terminal accounting, and exact-job rollback;
- `slurm_cli.py` records an immutable success/failure outcome for a detached
  observer;
- `mlcloud_remote_tasks.py` binds the existing reconnectable worker to one SSH
  alias, live cluster, and user;
- `mlcloud_resilient_tasks.py` reconciles a valid durable controller outcome
  when only the detached wrapper exit is ambiguous;
- `mlcloud_smoke_plan.py`, `mlcloud_smoke_run.py`, and
  `mlcloud_smoke_payload.py` provide the zero-Objective infrastructure probe.

Before a scientific launch, run the focused control-plane tests:

```bash
.venv/bin/python -m pytest -q \
  lab/tests/test_slurm_control_store.py \
  lab/tests/test_slurm_spec.py \
  lab/tests/test_slurm_controller.py \
  lab/tests/test_slurm_controller_readback.py \
  lab/tests/test_slurm_controller_hardening.py \
  lab/tests/test_slurm_cli.py \
  lab/tests/test_slurm_scheduler.py \
  lab/tests/test_mlcloud_remote_tasks.py \
  lab/tests/test_mlcloud_smoke.py \
  lab/tests/test_resilient_remote_tasks.py \
  lab/tests/test_resilient_remote_tasks_unknown_failure.py
```

Then freeze a new task/nonce and use `mlcloud_smoke_plan` plus
`mlcloud_smoke_run` as the infrastructure gate. Never reuse a completed or
failed task directory. Recovery uses `slurm_cli recover` with the same frozen
specification and script, a new no-clobber outcome path, and no `sbatch` call.
The thin `mlcloud_smoke_run` entry point exposes this as `--action recover` plus
a fresh `--observer-task-id`; normal launches remain the default `run` action.

The ML Cloud SSH adapter sets `BatchMode=yes`, a 15-second connection timeout,
one connection attempt, and 15-second server-alive probes with a three-miss
limit. Result transfer additionally has a 60-second rsync I/O timeout. Thus an
expired or stale multiplexed connection fails as a bounded `TransportError`;
the observer reconnects to the same immutable remote task and never submits a
replacement Slurm job. If the one-hour MFA-backed SSH master has expired,
refresh it interactively with `ssh mlcloud-galvani` or
`ssh mlcloud-ferranti` before starting the noninteractive controller.

The first live Galvani gate on 2026-09-04 exposed Slurm's fixed-node encoding
`NumNodes=1-1`; job `2846357` remained held and was cancelled exactly. The
regression fixture now covers that scheduler form and pre-release parser errors
roll back the exact returned job ID. Intermediate job `2846358` completed and
exposed additional review gaps. After those fixes, the final current-source,
zero-evaluation smoke job `2846428` completed on one A100-PCIE-40GB with exit
`0:0`. Its source
(`ff8c072b9fc54e9bb345ed3d01d78debf00bf07e0916b66c124ebfec23dfa6c0`),
script, result, terminal, and observer hashes plus the failed-gate evidence and
cleanup row are retained under ignored `run_data/mlcloud_smoke/`. Hash-verified
local evidence was fetched before the exact remote campaign and empty temporary
project root were removed; a fresh queue/path probe confirmed cleanup.

No ML Cloud scientific job may launch unless these tests pass and its own
scientific preregistration, runtime probe, result validation, and cleanup gates
extend this infrastructure-only contract.

A failed ML Cloud controller outcome denies cleanup by default. A concrete
experiment adapter decides which result files are actually required, validates
those files, and binds exact cleanup paths before cleanup can become permissible.
There is no generic campaign-tree or evidence-bundle hashing requirement.

## Overnight schedule autonomy

User direction, September 29, 2026: deploy the whole approved overnight schedule
before leaving it unattended. Validation and dependent-stage dispatch must run
on the cluster and survive workstation disconnection, expired SSH authentication
and login-node reboot. Plain Slurm success dependencies do not replace scientific
validation. Preserve the approved order, concurrency/allocation caps, cutoff,
exact job identities and failure-stop rules. Durably retain and validate stage
outputs on the cluster before releasing its successor; off-cluster transfer can
resume independently when SSH returns. Verify this control flow before launch.
This is a requirement for future campaigns, not permission to edit frozen active
controllers or expand an existing campaign. DEADLINE-PANEL's September 29 delay
is recorded in [its launch record](../research/2026-09-28-deadline-launch.md).

## Runtime and terminal provenance

Before the first Objective evaluation, persist an immutable runtime/identity
probe alongside the raw results. At minimum record:

- experiment/task ID, Slurm job ID, cluster, account, partition, QOS, node, and
  start time;
- requested and allocated GPU/CPU/memory resources;
- GPU name, UUID, driver, CUDA, and `CUDA_VISIBLE_DEVICES`;
- OS, kernel, CPU, Python, JAX/JAXLIB/XLA, and installed-package fingerprints;
- evaluator/scaffold identity and hashes;
- scientific source, base, fork, and input fingerprints;
- topology and optimizer seeds as separate fields;
- deterministic/nondeterministic runtime settings and initial compilation/cache
  state.

During execution, write the evaluation curve and warmup/compilation boundaries
durably. At terminal state, append a separate terminal record with end time,
Slurm state/exit code, wall-clock stopping state, output/result hashes, and the
exact runtime/result manifest. Never rewrite the pre-evaluation probe.

Record a full runtime fingerprint for each allocation, but do not require two
distinct allocations to have the same full fingerprint. Node names, GPU UUIDs,
PCI addresses, and start times are descriptive provenance. Scientific campaigns
should gate only their preregistered compatibility fields, such as evaluator
identity, accelerator class, dependency versions, and deterministic settings.
Persist other differences for analysis instead of aborting useful work.

Use atomic durable rows and exact SHA-256 manifests. Transport logs, W&B, and
derived summaries never replace the raw row. Shared-node occupancy is a possible
runtime confounder; do not claim bitwise or wall-clock equivalence across nodes,
GPU models, driver stacks, or unrecorded co-tenancy.

## Monitoring

Monitor one recorded job ID at a time:

```bash
squeue -j "$JOB_ID"
scontrol show job "$JOB_ID"
sacct -j "$JOB_ID" --format=JobID,JobName,Partition,State,ExitCode,Elapsed,NodeList
```

A disconnected SSH session does not end an `sbatch` job. Reconnect to the
recorded cluster and inspect the same ID only after its recorded `UserId` matches
the live Slurm user. Do not resubmit merely because observation failed. A nonzero
exit, timeout, preemption, node failure, or missing row is an outcome to preserve;
it does not authorize an automatic replacement run.

Use `scancel "$JOB_ID"` only when the current task explicitly authorizes stopping
that exact released job and cluster/user ownership was reverified. The sole
exception is the controller's authorized rollback of its exact unreleased held
job. `scancel -u`, name-wide cancellation, and broad process signals are outside
the cleanup contract.

## Terminal cleanup gate

Cleanup is complete only when every item is evidenced:

1. Fetch or retain every durable success/failure row and exact-hash it before
   deleting temporary data.
2. Capture final `sacct` state, exit code, elapsed time, node, allocation, stdout,
   stderr, and runtime/result manifests for every exact cluster/user/job ID.
3. Confirm each job is terminal. If an authorized cancellation is required,
   cancel only that exact ID and wait for its terminal accounting row.
4. Confirm no preregistered campaign job remains in `squeue`. A user-wide listing
   may verify state but never authorizes changes to other jobs.
5. Let Slurm cgroups terminate descendants. Exit interactive allocations and
   verify their exact job IDs are terminal.
6. Remove only preregistered job-specific `$SCRATCH` paths and exact disposable
   staging, cache, unpacked-environment, container-image, or duplicate-data paths
   below `$WORK`. Validate the concrete path and job ID before deletion. Preserve
   frozen raw rows, logs, manifests, environment definitions and hashes needed
   for reproduction, and all historical bytes.
7. Measure remaining campaign storage. ML Cloud performs no backups; copy
   important results off-cluster before deleting their only remote copy.
8. Record a cleanup row containing exact job IDs, terminal states, retained
   artifacts and hashes, removed paths, remaining storage, and timestamp.

On Lustre, prefer `lfs find` and `lfs df`; avoid recursive `find`, `ls -R`, `du`,
or directories with thousands of tiny files. `$SCRATCH` is temporary and may be
purged. `$WORK` is durable working storage, not a backup.

## Official references

- Account access: <https://portal.mlcloud.uni-tuebingen.de/user-guide/accounts/account_access/>
- Galvani jobs: <https://portal.mlcloud.uni-tuebingen.de/user-guide/galvani/galvani_slurm/>
- Ferranti jobs: <https://portal.mlcloud.uni-tuebingen.de/user-guide/ferranti/ferranti_slurm/>
- Accounting: <https://portal.mlcloud.uni-tuebingen.de/user-guide/accounts/accounting/>
- Storage: <https://portal.mlcloud.uni-tuebingen.de/user-guide/galvani/galvani_storage/>
- Community rules: <https://portal.mlcloud.uni-tuebingen.de/user-guide/good_conduct/>
- Reproducibility: <https://portal.mlcloud.uni-tuebingen.de/user-guide/research_data_management/reproducibility/>
