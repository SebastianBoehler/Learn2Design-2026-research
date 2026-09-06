# EXP-090 adaptive slot allocation versus fixed branching

User requested immediate experiments September6. One second Galvani GPU,
four-hour allocation including setup. SSH mlcloud-galvani, cluster galvani,
user gfh527/account gehler, a100-galvani normal,1GPU4CPU32G.
No automatic replacement/extension. Keep existing EXP082 unchanged.

Two fresh development topologies374/375; optimizer90101/90102,
proposal90201/90202, branch90301/90302. Per topology12min shared prefix,
40min fixed four-chain tail and40min adaptive four-chain tail. Order fixed then
adaptive on374, reversed on375.184science minutes total leaves56min overhead.
Each pair has identical prefix archive, perturbations0/.02/.05/.1, inherited
incumbent, fresh Adam state and20%/60% archive resets.

Adaptive only: at20/40/60/80% of tail clock, measure per-slot archive improvement
since the preceding decision (prefix incumbent initially). Protect lowest-loss
slot and fastest improver if gain exceeds1e-6. Among remaining slots with gain
at most1e-6, replace the worst-loss slot's current state by a perturbation of
fastest improver's archive (or elite if none improved), clearing its moments.
Perturbation sigma .05*(1-clock fraction), deterministic seeded Gaussian draws.
If no unprotected stagnant slot exists, do nothing. Preserve per-slot all-time
archives; each slot's history may contain multiple branch descendants. This
reallocates future evaluations via slot replacement, not variable batch width.
No neural training, continuous noise or unbounded tree. Events record lineage
indices, donor/candidate arrays, proposal hash and decision metrics. All work
using target results occurs after logging and is charged to the scientific clock.

Log full accepted losses/feasibility/time traces plus allocation decisions,
resets and initial/base/source/runtime fingerprints. Exiting zero-eval runtime
probe must match evaluator96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68,
x64 and A100-PCIE-40GB, and prove GPU-free supervisors. Independent validator
reconstructs incumbents/counts/clocks, initial forks and allocation decisions.
Report adaptive-minus-fixed loss and actual replacement counts; zero replacements
means the mechanism was not exercised. Two-topology diagnostic only; no promotion.

Compare1/2/4 allocation checkpoints and final outcome; do not infer global optimum,
four-hour performance or complete public-method reproduction. On failure preserve
evidence, no retry. On validated terminal success fetch all science/controller/
observer/log/runtime rows, verify SHA256 and terminal accounting, then remove only
the unique exp090 deployment root in deployment.json. Keep nonce tombstones.
Earlier088/089 archives remain immutable; this is future harness evolution.
