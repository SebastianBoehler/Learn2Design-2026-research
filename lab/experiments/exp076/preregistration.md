# EXP-076 preregistration: public NAAdam baseline and reset screen

Status: frozen before live provider inspection or GPU creation.
Purpose: compare submission 48 with the byte-pinned public `NAAdamGD` recipe,
test archive20/archive60 as one isolated addition, and conditionally profile
p1/p2/p4/p8 throughput and per-chain depth.

## Claim and source boundary

This is a source-pinned public-recipe H100 mechanism screen. It does not reproduce
the organizer's Round-1 `0.590 +/- 0.057` point: the organizer did
not publish that run's invocation, seeds, raw rows, runtime, or source
fingerprint. It also does not establish exact organizer-runtime identity because
RunPod cannot pre-prove the organizer's Xeon 8468 host, 16-vCPU allocation, or
128-GiB RAM.

Frozen authorities:

- observed upstream head: `39c337214a5e8452578e4945296d40e3cf9a1fb9`;
- official NAAdam source SHA-256:
  `4e999e7a27cec91ff8df0fd18b3ad61dbe17ca4a95ed7dcdadae5013ce032599`;
- public UIFO recipe SHA-256:
  `9a2f876e14ffff21b7e6a69bceb1abca43a5bd6f300a4b3445c198605d7307de`;
- submission-48 source SHA-256:
  `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.

The public invocation is explicit: learning rate `0.1`; exponential update
noise from `0.3` to `0.0`; `noise_anneal_budget_fraction=0.5`; relative noise
cap `0.25` from iteration `500`; no patience; `noise_clip_norm=None`; and every
other public default pinned in the campaign source.

## Frozen Stage A

Every arm receives 270 scored seconds. The primary states are topology 328 /
optimizer 76101 / replicate 0 and topology 329 / optimizer 76102 / replicate 0.
The exact repeat is topology 328 / optimizer 76101 / replicate 1.

Persist scored-time checkpoints at 10%, 20%, 25%, 50%, 60%, 75%, and 100% of
the budget, and evaluation-trace checkpoints at counts
1, 2, 4, 8, 16, 32, 64, 128, 256, 512, and 1024. These schedules are identical
for every arm and population size; missed checkpoints must be recorded rather
than synthesized.

The three arms are exact submission 48, exact public-recipe NAAdam, and the
same NAAdam recipe plus only feasible-archive reanchor/full Adam-state reset at
20% and 60% of scored wall time. Execution order is the Latin square:

1. control, NAAdam, reset-NAAdam;
2. reset-NAAdam, control, NAAdam;
3. NAAdam, reset-NAAdam, control.

A reset occurs before the next evaluation after its threshold, uses only the
best prior finite feasible point, clears the complete Adam state, consumes no
RNG draw, and preserves global iteration, noise key, cap activation, and
annealing progress. Without a feasible archive, parameters remain in place but
Adam state is still cleared. Only one threshold is handled per loop iteration.

Reset qualifies over plain NAAdam only if reset-minus-NAAdam is negative on
both independent primary states, its primary mean is at most `-0.10`, and its
primary and exact-repeat deltas on state 328 are both negative. If reset does
not qualify, plain NAAdam is the selected family.

The selected family advances only if selected-minus-submission48 is negative
on both independent primary states, its primary mean is at most `-0.20`, and
its primary and exact-repeat deltas on state 328 are both negative. The gate
records repeat-delta and same-arm spreads, but applies no posthoc magnitude
cutoff. Any directional repeat contradiction prevents that family from
advancing.

Every row must retain a finite feasible point and pass exact task/source,
recipe, base/fork, RNG, runtime, evaluator, strict-clock, fresh-cache,
trajectory, and reset diagnostics. Failure stops before Stage B. A pass is only
a short-horizon local result and authorizes neither a four-hour run nor a
submission change.

## Conditional Stage B

Only after Stage A passes and remaining time covers all three task deadlines
plus 300 seconds for reconciliation and cleanup, run the selected family at
p2, p4, and p8 on topology 328 / optimizer 76101 for 270 scored seconds each.
The fixed order is p2, p4, p8. The selected p1 Stage-A primary and exact-repeat
rows are the references.

For p1/p2/p4/p8, report strict-clock-admitted evaluations, evaluations per second, optimizer
generations, evaluations per chain, feasible retention, and short-horizon
loss. Stage-B loss is descriptive only. Conservative throughput divides by the
larger p1 evaluation count from the primary and exact-repeat rows. The smallest
finite-feasible size reaching at least `1.8x` is only a future EXP-077
candidate; if none qualifies, stop population scaling. Stage B cannot authorize
p16 or p32, a long run, or submission promotion.

## Resource and lifecycle gate

- Create at most one exact secure RunPod `NVIDIA H100 80GB HBM3` at exactly
  `$3.29/hour`, only after confirming zero active pods.
- Provider hard termination is 5,700 seconds after actual creation.
- Include configured storage and ambient spend; maximum campaign exposure is
  `$5.50`, and projected balance must remain at least `$4.00`.
- Bind the exact image digest, GPU UUID/model, driver, CUDA, JAX/XLA, packages,
  evaluator, CPU, RAM, OS, and canonical runtime fingerprint before scoring.
- Use versioned resilient detached tasks, exact task IDs, fresh task-local
  compilation caches, durable success/failure JSON, local exact-hash manifests,
  and exact-ID/name cleanup verified with an all-pods query.
- Stop on any identity, lifecycle, price, stock, cost, balance, remaining-time,
  or cleanup ambiguity. There is no automatic relaunch.
- Codabench, submissions, W&B, latenttrace, and all frozen historical campaign
  bytes remain immutable.
