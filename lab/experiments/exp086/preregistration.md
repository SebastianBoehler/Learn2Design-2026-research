# EXP-086: shared-prefix annealed branching

User explicitly authorized one new second-GPU job capped at two hours on
September5. This supersedes the earlier no-new-overlap decision for this job only.
Galvani gfh527/gehler, normal a100-galvani, one A10040GB,4CPU32G, hard02:00:00
including fresh runtime setup. EXP082 remains unchanged. No automatic retry,
extension or sustained second lane. No submission promotion or mutation.

Two fresh development topologies370/371; optimizer87101/87102,
proposal87201/87202, perturbation87301/87302. Draw16 public random starts and
use member0 for a480-second single-chain archive Adam prefix. Persist its best
feasible parameters, loss and complete trace. No feasible prefix means failure.

Create four branches around that same prefix archive: independent standard-normal
directions times per-coordinate sigmas0,.02,.05,.1 in unbounded coordinates.
Persist the exact initial matrix and its hash; both tails use identical bytes.
Both tails inherit the prefix feasible archive, reset Adam moments at the fork,
and use own-chain archive reanchor/full reset at20%/60% of their960-second clocks.
Both use clipped Adam0.2. Plain tail adds no subsequent noise. Annealed tail adds
Gaussian parameter perturbations after each accepted update, with per-coordinate
sigmas0,.005,.02,.05 times sqrt(1-progress), using an explicit independent seed.
Chain0 remains unperturbed. This is an annealing-inspired heuristic, not exact
Langevin sampling or replica exchange; no equilibrium or convergence claim.

Order370 plain/annealed;371 annealed/plain. Two workers each run their prefix
and two tails sequentially:80science minutes total. Shared prefix cost is counted
once operationally and attributed equally to both paired alternatives.
Report prefix contribution versus new tail improvements, paired losses, per-chain
depth, resets, initial/final state hashes, warmup and total allocation seconds.
Complete finite trace reconstruction, exact counts and shared initial/identity
checks required. Two topology pairs are diagnostic only, never promotion evidence.

All target-specific work and perturbations of the prefix happen after that prefix
has been scored. Tail warmup is standard evaluator compilation only. No scoring
or target-conditioned computation occurs before the prefix logging starts.
Probe child performs only public context preparation, exits before workers, and
the GPU-free parent gate is mandatory. Source/evaluator/GPU drift is fatal.
Persist each phase immediately plus60-second progress snapshots. Independent
topology failures are recorded and the other worker may continue; incomplete
matrix is failed. Missing identity-bound output is fatal. No automatic restart.

Exact deployment root must start exp086- under
/mnt/lustre/work/gehler/gfh527/learn2design. After complete valid success, fetch and
hash-verify all raw/probe/log/controller/source evidence, confirm exact job terminal
and absent from queue, then remove only that disposable deployment. Preserve
controller nonce tombstones. On failure preserve the remote root.
