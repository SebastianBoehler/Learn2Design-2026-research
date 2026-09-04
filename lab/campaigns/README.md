# Remote campaign execution contract

The first detached executor in `remote_tasks.py`, `remote_worker.py`, and
`ssh_remote_tasks.py` is frozen into the completed EXP-074R source fingerprint.
Do not edit those modules to repair historical campaigns.

Future GPU campaigns must call `run_resilient_task` from
`resilient_remote_tasks.py` with an `SshRemoteTaskClient`. It retains the v1
properties:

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
exact preregistered resource. Infrastructure must never convert a failed row into
scientific evidence or reconstruct a row after resource deletion.

For ML Cloud/Galvani/Ferranti execution, follow
`docs/operations/mlcloud.md`. A detached SSH task is not a Slurm job lifecycle:
the exact cluster, Slurm user, and numeric job ID must be durably recorded and
controlled independently.
