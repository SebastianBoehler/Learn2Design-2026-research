# EXP103: does joint donor structure improve early search?

Frozen September8 evening before source packaging or evaluation. User authorized
one temporary third lane for two to three hours, ending by midnight at the latest.
This tests a mechanism of the reproduced rank-four baseline. It neither trains a
PINN nor nominates a replacement submission.

## Hypothesis and intervention

Useful initial proposals contain relationships between parameters, beyond the
individual distribution of each coordinate. Compare the native initial donor
matrix with independent row permutations within each column of that same matrix.
Preserve matrix shape, bounds, every column's exact sorted values, and the
proposal/optimizer random streams. Use a separate permutation generator.

Only the initial `_build_starts` return is changed. Screening, merit ranking,
local updates, learning-rate schedule and later donor-kick code remain native.
The subsequent finite jitter screen need not have equal coordinate marginals;
only the donor matrix has the exact marginal-preservation guarantee. Scrambling
may change initial feasibility and basin quality. Report these separately.

Both arms use the first25 scored minutes of the full four-hour native schedule.
The real Objective enforces1500seconds; the transparent schedule view exposes
14400seconds and elapsed/14400 to native. Budget exhaustion and all evaluations
come from the real Objective. No compressed selection or kick schedule, checkpoint
restart, simulator bypass, or process termination defines the scientific endpoint.

## Frozen matrix and budget

| Topology | Order | Optimizer seed | Proposal seed | Permutation seed |
| --- | --- | ---: | ---: | ---: |
| 377 | intact, scrambled | 92101 | 92201 | 103201 |
| 379 | scrambled, intact | 92103 | 92203 | 103203 |

These are reused development groups. They are not independent confirmation data.
Four arms of1500scored seconds use100science minutes in one allocation, with
separate arm processes and probes. Native evaluation width and resources match
the long lanes: one NVIDIA A100-PCIE-40GB,4CPU,32G. Smoke cap5minutes; science
cap145minutes; combined allocation caps150minutes. Exact Galvani cluster/user/
account/partition/QOS: galvani/gfh527/gehler/a100-galvani/normal, accessed through
mlcloud-galvani. Stop this experiment after its one allocation; no automatic third
lane successor. A science allocation starting after21:30CEST September8 fails
before setup/evaluation, so its145minute cap cannot extend the lane past midnight.

## Evidence and scientific gate

Persist source and fork fingerprints; topology/base/corpus exclusions; evaluator
and runtime identity; zero-evaluation preflight; original/transformed donor
matrices, permutation indices and exact marginal checks; screen input and selected
starts; full evaluated feasible-loss traces and elapsed times; setup/warmup costs;
terminal raw results, controller/observer identity, hashes and Slurm accounting.
All evaluated designs must pass through the documented Objective after logging.

Lower feasible loss is better. Primary diagnostic delta is scrambled minus intact
at25minutes. Positive support requires both pairs to be valid, both deltas strictly
positive and their arithmetic mean at least0.02. This is a prospective practical
decision rule for two development groups, not a significance or generalization
claim. Failure closes this diagnostic without choosing a new permutation or seed.
No-feasible arms are reported separately and fail the finite-pair support gate;
do not invent a random-search substitution or silently discard them.

Secondary outcomes: first feasible time, feasibility fraction, screen cost,
evaluation count, and first feasible crossing of fixed loss targets0.2,0.5,1,2.
Misses are censored at1500seconds with no observed crossing; never impute a crossing
at the limit. Targets are descriptive, not four extra selection gates or a reward.
An early advantage does not establish four-hour benefit. A positive result would
justify retaining joint structure or a later proposal study, not immediate method
promotion or combining it with EXP101.

## Execution and closure

Run local transformation, schedule-view, trace, gate and controller tests. Freeze
a unique source archive, deployment, exact source manifest and script; submit a
fresh zero-Objective smoke then science afterok its own smoke through the versioned
held-submit/persist/readback/release controller and detached resilient observer.
Never reuse a task/nonce. Keep failed roots and nonce tombstones.

Cleanup scope is only the exact deployment under
`/mnt/lustre/work/gehler/gfh527/learn2design/exp103-<frozen identity>` recorded in
`run_data/exp103/latest.json`. Retain all raw/source/runtime/bank/trace/control/
observer/log/accounting files locally and verify remote/local hashes before
terminal queue exclusion and exact successful-root removal. Reservation limits
are not actual GPU usage. Preserve the separate40GPU-hour confirmation reserve.
