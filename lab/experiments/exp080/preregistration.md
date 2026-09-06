# EXP-080: optimizer-state/action interaction

## Question

On the two EXP-065 rescue-winning development topologies, does retaining the
exact fork Adam state change the archive-versus-rescue action ranking at the
historical 240-second horizon?

## Frozen matrix

- Reuse exact EXP-065 topology seeds 174 and 176 and optimizer seed 65101.
- Reconstruct the exact archive and role-prior-rescue parameter actions from
  each fingerprint-bound EXP-065 fork.
- Cross action `{archive, rescue}` with state mode `{reset, retained}`.
- `reset` initializes clipped Adam 0.2 at the action parameters, matching the
  historical EXP-065 tail semantics. `retained` changes only the parameters and
  preserves all three serialized Adam leaves from the same fork.
- Run every one of the eight tasks for at least 240 scored seconds through
  public `Objective.value_and_grad_aux` histories. Public aux warmup must leave
  `eval_count == 0` before `start_logging()`.
- Initialize combined best feasible loss from the shared fork archive, exactly
  as EXP-065 did. Persist the full scored trace for each task.

## Frozen interpretation

- Reset reproduction passes only if rescue beats archive on both topologies,
  reproducing the historical ordering without requiring byte-identical losses.
- For each topology define action regret as `rescue loss - archive loss` and the
  state/action interaction as `retained regret - reset regret`.
- A state-dependent action-ordering effect is observed only if retained state
  flips the archive/rescue winner on at least one topology.
- If reset reproduces both rescue wins and retained state does not flip either
  winner, the 90-versus-240-second horizon is sufficient to explain EXP-079's
  mismatch on these reused topologies; retained Adam state is not needed.
- These are selected development topologies. No selector training, submission
  mutation, W&B action, or topology-generalization claim is authorized.

## Infrastructure boundary

- Run all eight tasks sequentially on one exact secure RunPod A100-SXM4-80GB.
- A100 results are a within-runtime mechanism diagnostic, not H100 score
  reproduction. Keep the live account above the existing 4 USD balance floor,
  synchronize every durable row, then delete and verify the exact pod.
