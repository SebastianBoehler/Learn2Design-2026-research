# Fixed Round 3 Galvani A100 campaign

This package prepares the approved six-arm Galvani campaign in
[`2026-09-29-round3-plan.json`](../../docs/research/evidence/2026-09-29-round3-plan.json).
It is deliberately specific to S/N/R on F1/F2, preceded by three mechanics
prefixes. It does not replace the general experiment harness or the shared
Slurm identity controller.

Build a new offline source directory after all local checks pass:

```bash
.venv/bin/python -m lab.round3_campaign.preparation --output <new-local-directory>
```

The directory binds the nine assignments, exact standalone ZIPs, evaluator
policy, runner/scorer and controller dependencies to one source manifest and
reproducible source archive. It includes an unapproved authorization template.
Preparation performs no network request, cloud inspection, submission or physics.

Campaign preflight and launch are approved on Galvani A100, with three lanes of
4 CPUs and 32GiB requested each (12 CPUs/96GiB total). The frozen runtime policy
separates this allocation from Galvani's verified 105% cgroup hard cap, rounded
down to 4096-byte pages. Complete the exact preflight in
[`mlcloud.md`](../../docs/operations/mlcloud.md), bind the real remote directory,
executable/container and node list, then render the two exact Slurm specifications
for the shared held-submit controller. Persist its normal identity ledgers before
release. Approval is bound once to the prepared source and resource ceiling;
recovery must never submit a duplicate allocation.

The compute-node driver runs the frozen sequence, bounded by both elapsed time
and absolute cutoffs. It launches one isolated worker per GPU through `srun` and
validates all three receipts before the next stage. The worker executes its exact
ZIP with `python -I`; it loads research context/scoring helpers separately so the
source tree cannot shadow the package's `lab` imports. Each worker preserves raw
traces and failure state. The validator reconstructs the feasible endpoint and
checks execution, identity, horizon, refinement and runtime evidence.

The driver must run inside the registered three-GPU allocation. An unapproved
local bundle cannot launch workers. Source data is immutable; execution artifacts
are under `results/` and `driver/`, separate from the source manifest. Reentry
fails instead of rerunning an arm. The pipeline contains no SSH or workstation
callback, and a heartbeat is not needed to advance stages.

Local tests establish these control-flow and source boundaries. They cannot
establish live Slurm step isolation, CUDA/A100 behavior, memory enforcement,
dependency installation, queue availability or official-container equivalence.
The single-GPU infrastructure smoke and three-way mechanics checks remain
mandatory before science. H100 transfer remains unverified. The old H100 source
bundle and its audit are historical evidence; the revised Galvani source needs
its own frozen identity and final audit. Upload requires separate approval.
