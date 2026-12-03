# Matched 250-update replay plan

Prepared locally on December 2, 2026 after the Ferranti H100 and Leonardo A100
deterministic 32-update repeats agreed exactly. This is a fixed-state diagnostic.
The frozen three-case panel stays closed.

## Existing coverage

Leonardo job 65983766 already covers two identical-order audition replays and a
canonical 128-row continuation under the [long replay protocol](routes/long-protocol.md).
Use its scheduled readout before deciding whether any new run is scientifically useful.
The archived controller and source for that job stay frozen. Its worker has no reversed
audition arm. The short and long checkpoints match the original Ferranti f4-c1
checkpoint by SHA-256 `42b3ea308e8ec98eb41cd986ffc3130209ae7a131b1edbc4038fce6432337305`.

## Proposed remaining check

If the existing Leonardo audit passes within-order and canonical parity, test the
unmeasured order comparison only if the result motivates using canonical loss as a
label. Use the same frozen f4-c1 checkpoint, topology seed 354802137, optimizer seed
834827941, 16 audition IDs, saved logits, Adam moments, and best-so-far vectors.
Compare two identical-order replays, one replay with the same IDs in reversed slots,
and the canonical 128-row continuation. Run matched arms in one allocation with
batch size 16, float64 and `--xla_gpu_deterministic_ops=true`. Restore all arrays
independently for each arm. Apply Adam ages 51 through 300 and evaluate the final point
at step 300. Never reorder any optimizer state independently of its candidate ID.

Compare by candidate ID after undoing the reversal. Record first-call loss and
gradient agreement before any update, then compare logits, current and best feasible
loss, and feasibility through step 300. Preserve the first difference, worst
difference, exact candidate IDs, nonfinite gradient counts, and separate compile
and warm execution times. Compare the canonical continuation only for matching
audition IDs. Require identical feasibility and at most 0.001 loss discrepancy for
finite rows, retaining each pair's observed repeat and canonical deltas. A
nonfinite gradient or incomplete horizon blocks interpretation. Timing and
GPU-to-GPU differences are descriptive. A pass establishes parity for this
checkpoint and runtime. An independently tested protected-selection policy still
needs its own evidence.

If the existing Leonardo audit fails, preserve that failure and diagnose the first
difference before considering further GPU work. If it passes and H100 evidence is
needed, use Ferranti for the remaining matched arms and assess that allocation
independently. The proposal does not reserve a job, resource, or budget. Any future
launch needs exact campaign authorization, fresh scientific and deployment gates,
a frozen source and resource bound, zero-Objective qualification where required,
and durable identity, terminal and result receipts under the
[ML Cloud contract](../../../docs/operations/mlcloud.md).
