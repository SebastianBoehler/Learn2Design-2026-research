# STALLED-CHAINS-001 — prospective third-lane pilot

User authorized a short 2–4 GPU-hour pilot on September20. Hypothesis: progress
of a deme's best chain can mask unproductive individual chains. Reallocate up
to two stalled nonelite slots during the main search, retaining the native donor
proposal, moment reset and global correction clock. This tests trigger/recipient
allocation; it does not identify mathematical basins or propose a new donor model.

Six sequential 30-minute scored arms: topology402 N,P,S; topology408 S,P,N.
Topology seeds are deliberately REUSED diagnostics, not fresh confirmation.
Optimizer/proposal seeds180101/181101 on402 and180102/181102 on408. N is complete
attributed native, S is the submission213 mixed-clock recipe, P changes only N's
extra per-chain intervention. All retain nominal14400s schedules and complete
1024-point donor screen,16chains, native kicks, selection and LR decay.

Snapshot each slot's best merit at the first completed main iteration at/after
300s. At/after900s, exclude the two lowest-merit slots and any slot natively
kicked since that snapshot. Among finite slots improving by less than0.005,
replace the worst up to two once, using native diverse-donor kick machinery.
Do not replace slots merely because their instantaneous loss is poor. Reset
moments/archive exactly as native kicks; preserve the Objective's all-time
feasible incumbent. No repeated pilot-specific intervention. N and S record
the same counterfactual choice without acting. All target-dependent work is timed.

Persist runtime/base/fork/separate seeds, full screen and initial starts, exact
pre/post intervention arrays, decision timing, post-intervention slot merit,
feasibility and exact-cutoff curves. Shared instrumentation is charged to every
arm. Same seeds do not imply identical trajectories; record actual pool and
selected-start equality. No statistical claim or ranking forecast from two cases.

Validity: all6 successful rows, exact source/runtime/base compatibility, full
screen/starts, complete30min trace, finite feasible endpoints, intervention
changes exactly its selected slots and clears only their moments/archive.
Mechanism: at least one P event, meaningful position change, >=600s subsequent
observations; report whether replaced slots recover feasibility, beat their old
archive, or improve the global incumbent. No event => inconclusive trigger.
Decision: a candidate-minus-N mean <=-0.01, neither paired harm >0.05, and a
candidate-minus-S mean <=0 earns a proposal for repeated four-hour validation;
it does NOT authorize that successor. Lesser/noisy effects => retain diagnostic
and decide using activation/recovery data; do not call a short loss a family-wide
rejection. Invalid rows => no comparison. No parameter sweep or auto-successor.

Deployment: SSH mlcloud-galvani, cluster galvani, user gfh527, account gehler,
partition a100-galvani, QOSnormal. One A100-PCIE-40GB,4CPUs,32GiB,3h55 hard cap;
preceding zero-Objective smoke1GPU/2CPU/8GiB/5min, total <=4GPUhours. Existing
2898294 continues independently; recorder2899597/2899598 are terminal. Reuse
pinned EXP123 runtime read-only with no installs. Frozen source + immutable
submission ZIP, held-submit controller, unique task/nonces. Preserve all remote
outputs and nonce tombstones; no cleanup or released-job cancellation authorized.
Stop on source/runtime/evaluator/identity/validation failures; no retry dispatch.
