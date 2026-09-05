# EXP-087: four-hour parallel comparison — prospective protocol

Prepared September5. Code and the Slurm plan are local; no campaign is deployed
or submitted. Complete the physical-evaluator/runtime preflight and obtain launch
authorization before submission. Run on one GPU after EXP082; no long overlap.

## Question and frozen matrix

Does parallel archive Adam benefit from four hours of refinement relative to
exact submission48, with the existing20%/60% reset schedule fixed?

Fresh development topologies360/361, optimizer seeds86101/86102 and independent
proposal seeds86201/86202. Draw16 public random starts per topology. Control gets
member0, parallel4/8 get the first4/8. Freeze GPU-derived base, individual-start,
whole-population and arm-initial hashes before any scored evaluation. CPU hashes
are provenance, not a requirement for CPU/GPU bitwise equality.

| Topology | Arm order | Seconds per arm |
|---|---|---:|
| 360 | control, parallel4, parallel8 | 14,400 |
| 361 | parallel8, parallel4, control | 14,400 |

Six fresh-process workers,24science GPU-hours. Slurm requests one A10040GB,
4CPU32G,26hours including setup/warmup and contingency, on Galvani gfh527/gehler,
a100-galvani,normal. EXP085R measured roughly1–2minutes warmup per worker;
26hours leaves room without a week-long reservation. Worker timeout15,600seconds;
no automatic retry, extension or resume. Protect40GPUh untouched confirmation
and final review time. This two-topology diagnostic never authorizes promotion.

## Scientific and lifecycle contracts

Control is exact submission48, SHA256
`97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.
Package its bytes as `control/submission.py`; verify before the probe and execute
those same hash-checked buffered bytes. Pass the explicit initial member and
optimizer seed. Its own prepare/warmup/start_logging lifecycle remains intact.
No caller starts logging first. No extra target-specific preclock work.

Parallel arithmetic preserves EXP085's clipped Adam0.2 and own-chain feasible
archives/reset20/60. No corpus, curvature, noise, cross-chain cloning, n16/n32 or
adaptive restart changes. More time is the question; do not combine hypotheses.
EXP085R confirms n4/n8 runtime feasibility; n8 throughput saturates versus n4 on
both measured topologies. Its eight-minute losses do not select the four-hour arm.

GPU probe runs in an exiting child; orchestration imports no JAX. Verify expected
A10040GB/x64/evaluator and source/proposal identity before workers. Preserve runtime
fingerprints. Missing results/shared identity drift are fatal; independent worker
failures persist and permit remaining workers, but make the overall matrix failed.
Never accept an incomplete matrix as a successful comparison.

Persist complete accepted loss/feasibility/time traces, counts, per-chain minima,
and source/base/runtime/fork identity, including progress snapshots every60scored
seconds. Expired unlogged calls are absent from traces. Partial batch accounting
is an error. Exact control bytes are unchanged, including its boundary behavior.
Checkpoint I/O is inside scored time; quantify its overhead in runtime preflight.

Extract feasible incumbents at1h/2h/4h without extra evaluations. Report paired
parallel-minus-control losses, mean, median, wins, worst harm and per-chain depth.
Explicitly report absent feasible values. Checkpoints and chains are not independent
topology samples. Five untouched confirmation pairs remain required before any
submission-facing decision; no tuning on confirmation results.

## Implementation and evidence

- `lab/parallel_context.py`: public zero-evaluation setup. Actual CPU preparation
  produced16 starts with186/193 parameters on360/361;
  `run_data/round2/parallel_four_hour_zero_eval.json`.
- `lab/parallel_optimizer.py`: frozen arithmetic plus durable callbacks. Matched
  controlled-clock trace/reset/incumbent checks and storage-failure propagation.
- `lab/scalar_trace.py`, `lab/parallel_control.py`: exact-control capture/adapter.
  All12 quadratic-clock updates match the uninstrumented submitted optimizer,
  including reset boundaries; no additional evaluations. Evidence:
  `run_data/round2/exact_control_trace_replay.json` and
  `run_data/round2/parallel_control_adapter_replay.json`.
- `lab/analysis/parallel_depth.py`: independent cutoff/count/incumbent readout.
- `lab/parallel_worker.py`, `lab/parallel_run.py`: isolated worker/probe and fixed
  sequence with immediate validation and durable failure closure.
- `lab/parallel_identity.py`, `lab/parallel_bootstrap.py`, `lab/parallel_plan.py`:
  source binding, pinned runtime and one26h Slurm package through the established
  held-submit/readback/release controller. No pasted sbatch submission.

Nineteen focused tests pass across worker, runner, plan, optimizer and trace
boundaries. They cover cutoff leakage, initial-state drift, malformed evidence,
failure isolation, missing output, source identity and exact script hashes.
The exact-control adapter also passes a real CPU UIFO lifecycle check on already
used topology370: one accepted evaluation from its saved feasible archive, with
trace/count agreement. Its2-second requested clock ended at5.96seconds after an
in-flight call; this is CPU lifecycle evidence, not GPU throughput or performance.
Evidence: `run_data/round2/control_real_evaluator_smoke.json`. GPU compatibility
and instrumentation overhead preflight remain outstanding.

Freeze a fresh exact exp087- deployment below
`/mnt/lustre/work/gehler/gfh527/learn2design` only at launch preparation. After
terminal success, fetch/hash-verify all raw/probe/log/controller/source evidence,
independently reconstruct all six rows, confirm the exact job absent from queue,
then remove that disposable root while retaining controller nonce tombstones.
On any failure preserve the remote deployment. Never modify historical archives.
