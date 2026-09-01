# EXP-073: EXP-072 continuation and parallel-population scaling

Status: preregistered, launch approved by the user on 2026-09-01.

## Purpose

Use one exact A100 SXM pod to (1) finish only the missing, already-approved
EXP-072 Stage B tasks and conditionally its frozen Stage C, and (2) independently
screen whether increasing the true-parallel Adam population from 8 to 16 or 32
improves ten-minute diagnostic results. This does not authorize a new fresh-
topology scaling test, a four-hour run, or a submission mutation.

## Bound prior evidence

- EXP-072 source: `301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`.
- Accepted Stage A summary SHA-256:
  `82a0bd85f6f1793c0d8d36224f71dc4a9f033779ae128cef497b0b0eb5603000`.
- Accepted topology-319 control-row SHA-256:
  `a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef`.
- Stage A selected `parallel8-archive20-archive60`; it cannot be reselected.
- The topology-319 control row is retained. Completed rows are never rerun.

## Lane 1: infrastructure-only EXP-072 continuation

The exact EXP-072 optimizer, seeds, budgets, task ordering, and gates remain
unchanged. Missing Stage B tasks are topology 319 candidate and both rows for
topologies 320--322: seven 1,200-second tasks. If and only if the frozen EXP-072
Stage B gate returns `run_stage_c`, run the topology-323 control/candidate pair
for 3,600 seconds each. The remote wrapper may use `os._exit(0)` only after the
original runner has durably written and the wrapper has validated the complete
success row. This changes process teardown, not scientific behavior.

## Lane 2: population-scaling screen

- Topology seeds: 140 and 144 (diagnostic reuse, never fresh evidence).
- Optimizer seed: 73101.
- Budget: 600 scored seconds per task.
- Arms: populations 8, 16, and 32, each using the exact EXP-072 archive Adam
  behavior with archive reanchors/full Adam resets at 20% and 60%.
- Dynamic stagnation restarts are disabled.
- Every arm starts from an identical per-topology fork; order is forward on 140
  and reversed on 144.

For each 16/32 arm, compute best-feasible-loss deltas and evaluation-count gains
against population 8. Retain the eligible arm with lowest mean delta only if it
has more evaluations on both topologies, at least one loss win, negative mean
delta, and worst harm no greater than +0.75. Otherwise stop scaling. Any result
is diagnostic and cannot authorize another run.

## Resource and safety contract

- One secure `NVIDIA A100-SXM4-80GB` at exactly $1.59/hour.
- Exact pod name: `learn2design-exp073-resume-scale-a100sxm-20260901`.
- Provider termination deadline: seven hours after creation.
- Maximum scored work: 19,200 seconds (5h20m).
- Maximum seven-hour GPU-plus-container-disk exposure: at most $12.
- Projected balance after maximum exposure and ambient spend must remain >= $4.
- Exact pod ID is recorded before work; deletion requires both exact ID and name.
- No GPU relaunch, deadline extension, Codabench, W&B, latenttrace, or submission
  mutation is authorized.

Raw durable JSON and fingerprints are authoritative. Partial stdout and live
metrics are not evidence. An infrastructure failure fails closed while keeping
all already-valid rows immutable.
