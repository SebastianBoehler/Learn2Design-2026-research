# EXP-091 local branches versus independent exploration

User requested immediate second lane September6 while EXP090 runs. One Galvani
A100-PCIE-40GB,2h hard allocation including setup,4CPU32G, gfh527/gehler,
partition a100-galvani QOSnormal, SSH mlcloud-galvani. No automatic successors.

Fresh topology376, optimizer91101, proposal91201, branch91301.
Shared12min prefix; wide then local40min tails,92science minutes total.
Local: archive + Gaussian perturbations0/.02/.05/.1.
Wide: same archive as member0, plus three original independent public random
starts (population members1–3). Both use four slots, fresh moments, inherited
best feasible prefix archive, and20%/60% per-slot archive resets. No adaptive
slot replacement in either arm. If an independent branch fails to improve the
prefix incumbent before reset, it reanchors to that inherited archive: this
explicitly tests wider proposals within our existing reset policy.

Target-dependent branch construction occurs after logging. Warmup/population
sampling stays zero-evaluation. Keep full trace, count/time, feasibility,
initial arrays and source/base/proposal/runtime fingerprints. Independently
validate wide members against zero-evaluation population hashes and local
members against seeded perturbations. Preserve all-time incumbent. Compare
wide-minus-local loss, per-chain evaluations and which branch improved the
prefix incumbent. This one-topology diagnostic tests start-region exploration,
not adaptive allocation, shortest-path optimality or public-method reproduction.
It complements EXP090 without modifying its frozen source or results.

Runtime gate requires x64/singleGPU/A10040 and evaluator
96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68;
exiting probe plus GPU-free supervisors. Failure preserves evidence, no retry.
On validated terminal success fetch all raw/probe/log/controller/observer files,
verify remote/local SHA256 and Slurm accounting, remove only exact unique exp091
root in deployment.json, preserving nonce tombstones. No promotion from one pair.
