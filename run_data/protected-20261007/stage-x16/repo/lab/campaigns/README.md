# Remote campaign execution contract

The first detached executor in `remote_tasks.py`, `remote_worker.py`, and
`ssh_remote_tasks.py` is frozen into the completed EXP-074R source fingerprint.
Do not edit those modules to repair historical campaigns.

These adapters support separately authorized remote campaigns. For the existing
SSH transport, `run_resilient_task` in `resilient_remote_tasks.py` with an
`SshRemoteTaskClient` retains the v1 properties:

- one immutable task ID and specification;
- detached execution independent of the observer SSH connection;
- bounded submit, inspect, and exact-hash result fetch calls;
- reconnect without relaunch after a transport reset;
- fail-closed resource identity and cleanup permissions.

It additionally treats a failed result row as a required diagnostic artifact.
When a worker exits nonzero after writing its result path, the controller fetches
and hashes that row before raising `DurableRemoteWorkerFailed`. Fetch resets are
retried against the same exact resource. The exception carries `failure_result`,
and the local result path is durable before campaign cleanup can begin.

A campaign orchestrator may continue after a task failure only when its frozen
protocol explicitly defines that failure as an outcome for an independent arm.
Otherwise it must stop, preserve completed and failed rows, and clean up only the
exact preregistered resource. Keep allocation/worker failure separate from any retained Objective endpoint;
neither erases the other. Never invent a missing row after resource deletion.

For ML Cloud/Galvani/Ferranti execution, follow
`docs/operations/mlcloud.md`. A detached SSH task is not a Slurm job lifecycle:
the exact cluster, Slurm user, and numeric job ID must be durably recorded and
controlled independently.

The reusable ML Cloud path is:

1. freeze `SlurmJobSpec` and exact batch bytes, using the canonical private
   `$WORK/.learn2design/slurm-controller` nonce registry;
2. run `SlurmController` through `slurm_cli` inside the detached worker;
3. observe it with `MlcloudRemoteTaskClient` and `run_resilient_task`;
4. accept only a validated no-clobber controller outcome;
5. fetch and validate the experiment's required result files before exact-path
   cleanup.

If the controller observer exits after submission, rerun the thin launcher with
`--action recover` and a fresh `--observer-task-id`. It reuses the same frozen
spec/script and writes a separate outcome; it does not submit another Slurm job.

The controller outcome is an observer acknowledgement, not the complete
experiment evidence bundle. Failed ML Cloud outcomes keep cleanup denied until
the concrete experiment adapter has fetched and validated its required result
files and bound the exact cleanup paths. The core does not require a generic
tree hash or a uniform evidence bundle across experiments.

`mlcloud_smoke_plan`, `mlcloud_smoke_run`, and `mlcloud_smoke_payload` implement
the zero-Objective A100 infrastructure gate. They prove scheduler/transport/GPU
wiring only and must not be interpreted as optimizer or competition evidence.
ML Cloud SSH and rsync calls are noninteractive and bounded by explicit
connection, liveness, and transfer timeouts. Transport loss is reconciled
against the same detached task; it never authorizes a replacement submission.
