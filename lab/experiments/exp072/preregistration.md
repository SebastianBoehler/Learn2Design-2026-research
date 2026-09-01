# EXP-072 preregistration: true-parallel Adam basin screen

## Frozen question

Can eight independently initialized clipped-Adam chains, evaluated concurrently with one
`vmap_value_and_grad_aux` call, improve best feasible loss per wall-clock relative to the exact
submission-48 archive20/archive60 control? Does a per-chain stagnation restart add value beyond
the parallel portfolio itself?

## Frozen design

- Optimizer seed: `72101`; chain zero shares the control initial state and fork fingerprint.
- Control: exact single clipped-Adam(0.2) archive resets at 20% and 60%.
- Parallel: eight independent clipped-Adam(0.2) states; per-chain feasible archives and the same
  20%/60% reanchors; one batch-eight vmapped gradient call per optimizer step.
- Restart: the parallel arm plus per-chain 8%-of-clock stagnation restarts alternating fresh
  basins and shrinking perturbations around the global feasible elite.
- Stage A: topology seeds 140 and 144, all three arms, 600 seconds each.
- Stage B: selected parallel arm versus control, fresh seeds 319--322, 1200 seconds each.
- Stage C: selected arm versus control, fresh seed 323, 3600 seconds each.

Stage A requires at least one win, negative mean delta, worst harm at most +1.0, and at least
1.8x evaluations on both seeds. Stage B requires at least three of four wins, mean delta at most
-0.20, worst harm at most +0.75, every leave-one-out mean below zero, and at least 1.8x minimum
throughput. Stage C requires a directional win and 1.8x throughput. No gate authorizes a four-hour
run, Codabench replacement, W&B mutation, or submission promotion.

## Resource and stop contract

One exact secure RunPod A100-SXM4-80GB at $1.59/hour may run for at most seven provider hours.
The provider deadline is mandatory, total campaign cost is capped at $12, and projected balance
must retain $4. Stop and delete the exact pod after the first failed stage, lifecycle error, source
identity mismatch, GPU mismatch, or completed Stage C. Historical campaign bytes remain frozen.
