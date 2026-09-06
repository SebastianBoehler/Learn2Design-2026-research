# EXP-089: single continuation versus archive branching

Approved September 6, 2026: one second Galvani GPU, hard two-hour allocation
including installation and compilation. No replacement or automatic extension.
Exact cluster galvani, SSH mlcloud-galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal; 1 A100-PCIE-40GB, 4 CPUs, 32G RAM.

One development topology 373, optimizer seed 88101, proposal seed 88201,
branch seed 88301. These seeds are separate. Preserve base and fork hashes.
A 720-second single-chain prefix produces a best feasible archive. Compare
2400-second four-chain and then 2400-second single-chain tails on fresh identical
Objectives. Both reset Adam state at their start and reanchor to their own best
feasible archive at 20% and 60% of phase time. This is an archive/reset control,
not an exact reproduction of the submitted optimizer's uninterrupted state.

Four starts are archive + Gaussian perturbations with unbounded-coordinate
sigmas (0, .02, .05, .1), generated after objective.start_logging(). No subsequent
noise injection. Single tail starts at the identical archive. Both retain the
prefix incumbent. Initial random populations and warmup are zero-evaluation;
no topology-dependent optimization occurs before logging. Scientific clocks
sum to 5520 seconds (92 minutes); allocation remainder covers setup/warmup.

Persist raw loss/feasibility/time traces every 60 seconds, phase archives,
initial arrays, counts, reset events, runtime and source fingerprints. An exiting
runtime probe must prove exact evaluator and GPU/x64 compatibility before
scoring; supervisors must hold no GPU context. Use the established tested
held-submit/readback/release controller and immutable submission nonce.

Validate counts, time windows, reconstructed feasible incumbents, exact initial
forks, seed identity, reset schedule and same runtime. Compare parallel4 minus
single final loss and evaluations per chain. One topology and fixed arm order
provide a directional diagnostic only; retain adverse results. No promotion,
Codabench change, or claim of H100 transfer. Failure stops this allocation's
experiment; preserve evidence, do not retry automatically.

Cleanup is restricted to the unique exp089 deployment root written into its
frozen deployment manifest, after terminal accounting and all raw results,
logs, probes and controller rows are fetched and hash-verified locally. Preserve
permanent controller nonce tombstones. EXP082 and EXP087 are out of scope.

This is a fresh-topology replication of EXP088, with arm order reversed.
Optimizer, proposal and branch seeds are retained to isolate the topology change.
EXP088 frozen source remains in its original local source.tar.gz; its protocol
is also retained at docs/research/exp088_preregistration.md.
