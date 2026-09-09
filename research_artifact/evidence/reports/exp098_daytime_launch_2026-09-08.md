# EXP098 daytime contemporary selection pairs

September8 user requested retrospective-first review, daytime runs, evening review
around22:00–23:00, then overnight scheduling. Full review:
docs/research/2026-09-08-retrospective-and-day-plan.md.
Two4h-per-arm pairs are frozen in lab/public_reference/preregistration.md.
377 current/native;379 native/current. Same base/seeds as historical comparisons;
shared allocation/runtime per pair, isolated processes and symmetric snapshots.
165 focused local tests pass, including actual checkpoint emission for both methods.
Source70c490bf24557b037745814364613ea081e03f0bcac17c3fb349439f55044394.

Exact current deployments:
-377: exp092-repeat377-20260908-112643-70c490bf, smoke2858915, science2858916.
-379: exp092-repeat379-20260908-112817-70c490bf, smoke2858918, science2858919.
Each science1A10040/4CPU32G/9hcap; each smoke1GPU/2CPU8G/5mincap.
No historical smoke dependency. Each science afterok its own smoke; immutable
controller identity/source/script readback verified before release, detached observers.
At11:33,377science RUNNING after successful0s smoke;379smoke PENDING(Resources),
science PENDING(own smoke dependency). The second allocation is not yet running.

377 own-source archive, runtime/shared probe, corpus exclusion/canonical coverage,
base/seeds, zero evaluations and GPU-free parent gates passed. First evaluated batch
awaits checkpoint/result. Package RECORD differences from historical references
persist; new paired rows must share runtime.379 scientific startup gates are pending.
Evidence: run_data/exp098/latest-377.json/latest-379.json;377 heartbeat-20260908-1132
capture/hash/runtime-comparison; run_data/exp096/heartbeat-20260908-1133-transport.json.

Initial377 attempt exp092-repeat377-20260908-112303-70c490bf failed before an
allocated job: sbatch rejected dependency on an aged-out completed historical job.
Retained failed controller/observer evidence and verified no exact matching queue
or accounting row. Failed root/nonce retained. New root/nonce corrected only the
smoke dependency; no retry or modification of the failed identity.
See run_data/exp098/failed-377-deployment.json and its failed-reconciliation.json.

16scienceGPUh =8reserved repeat plus8additional daytime development, leaving the
40h untouched confirmation reserve intact. Gate: all four rows valid and both
contemporary full4h current-minus-native deltas negative; otherwise native remains
default and this selection variant closes for the deadline. No early quality stop.
Review targeted22:30 via the existing30min heartbeat (first wake at/after22:30).
Only then choose/freeze overnight work from complete evidence. No overnight job
is queued now; no upload/push/cancellation. Deadline API reverified today:
September13 13:59CEST, phase13; run_data/round2/portal-20260908-1130-provenance.json.
