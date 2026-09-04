# EXP-082: guarded archive-to-curvature relay

Status: frozen before any EXP-082 Objective evaluation or cloud submission.

## Question

Can a bounded BFGS relay from the same finite feasible archive improve local
exploitation over Adam continuation, and does any measured benefit survive the
official four-hour horizon?

EXP-040 is hypothesis-generating only. Its fixed-step L-BFGS direction won two
of three five-minute pairs, but the L-BFGS phase itself created no new feasible
incumbent. EXP-082 changes the intervention rather than tuning those seeds: a
logged SciPy BFGS phase uses ordinary Objective calls, preserves the archive,
then hands its best finite feasible point back to Adam.

## Short common-state stages

- Fresh topology seeds: `323`, `324`, `325`, and `326`.
- Optimizer seeds: `82101` then `82102`.
- One exact repeat: topology `323`, optimizer seed `82101`.
- Each pair runs one exact submission-48 prefix for `1,200` scored seconds.
- Both `2,400`-second tails start from the same serialized finite feasible
  archive. Arm order is counterbalanced.
- Control: fresh clipped Adam at learning rate `0.2` for the full tail.
- Relay: logged SciPy BFGS from the archive, capped at `360` scored seconds,
  followed by fresh clipped Adam from the best finite feasible point seen by
  the relay or the preserved archive.
- SciPy receives no raw Objective callable. Its cached `fun`/`jac` adapter calls
  documented `value_and_grad_aux()` after `start_logging()` and counts every
  distinct evaluated point once.

Stage A is the four topology pairs under optimizer seed `82101`. Continue to
Stage B unless all four candidates both lose and fail to create a new feasible
incumbent during the relay. Stage B adds the second optimizer seed and exact
repeat. Runtime-instance differences are descriptive; source, evaluator,
device class, topology, optimizer seed, base, shared archive, budget, trace,
and feasibility identities remain hard checks.

## Four-hour transfer stage

Run three paired official-horizon tasks on fresh topology seeds `327`, `328`,
and `329` under optimizer seed `82103` after structurally valid short stages.
The transfer stage is eligible when at least one short relay creates a new
finite feasible incumbent. This is a mechanism eligibility rule, not a
performance threshold.

- Control is the exact submission-48 implementation for `14,400` scored
  seconds.
- Candidate matches its clipped-Adam/archive-reset path through 70% of the
  clock, starts BFGS from the preserved archive, caps BFGS at `1,440` scored
  seconds, then resumes fresh clipped Adam from the best preserved point.
- Each arm starts from the same deterministic initial parameters. The full
  pairs are official-horizon transfer evidence, while the short shared-fork
  pairs remain the causal mechanism evidence.

Report every valid four-hour pair regardless of sign. No result in EXP-082
authorizes a submission mutation by itself.

## Evidence and operations

The zero-evaluation probe records the source, evaluator, accelerator class, and
base identities without calling the Objective. Each task writes its raw trace
and terminal row durably before aggregation. A failure preserves its durable
row and stops new science tasks; it never triggers an automatic replacement.

Target `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QoS `normal`, one A100-PCIE-40GB, four CPUs, and 32 GiB
RAM. The scientific job may request up to 48 hours. Cleanup is restricted to
the exact campaign root and occurs only after terminal accounting, result
retrieval, and local validation. Codabench, the current submission, W&B, and
unrelated cloud resources are out of scope.
