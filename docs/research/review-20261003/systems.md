# Independent systems and operations review — October 3, 2026

Reviewer: delegated `systems_review`. This records the independent final report.

## Introduced finding

**[P2] Verify live cluster and job ownership before recording observations.**
`lab/october2_campaign/observe.py` checked the SSH username and frozen disk
identity, but not live ClusterName or returned accounting/job ownership.
A drifted SSH target could query another cluster's coincident numeric job ID and
record foreign rows as registered campaign evidence. All replacement observer
entry points use this program.

The reviewer reproduced frozen galvani/gfh527 identity with returned
ferranti/another-user/another-account rows. The observer accepted them and made
zero live-cluster queries. Correct the mutable observer: verify live cluster;
compare full frozen fields; filter accounting by user; require one exact
accounting identity/nonce; check live scontrol identity when available; retain
aged-out scheduler errors. Preserve all old closures and frozen sources.

No other actionable introduced defect was confirmed in the reviewed execution seams.
Current catalog text incorrectly says SGR remains active and omits October2.
These are living-catalog corrections, separate from algorithm defects.

## Independent retained verification

| Check | Result |
|---|---:|
| Master-bound reports/analysis/plots/closure receipts | 73 hashes match |
| Four frozen source bundles | 271 files match, identities reconstructed |
| Science/qualification inventories | 124 files match |
| Arm-associated retained captures | 239 files match |
| Terminal control inventories | 230 files match |
| Own frozen validators, without Objective construction | All12 pass |
| Exact retained terminal identities | All15 match |
| GPU allocation accounting | 134952s /37.4866666667h |

The54s failed/infrastructure allocations are included. Managers have zero GPU
seconds. DEADLINE without allocation has no invented score or allocation cost.
Terminal/empty-queue claims are verified in retained observations, not a new live read.

All nine science arms have zero entry evaluations and complete14400s horizons.
Compatibility signatures agree at3745b4f3586de7f9f82f9247c34a00d9343fe843a00aba3cda7d028edb032cf9.
N runs on cn213, SGR on cn225, NP on cn240. Matching compatibility does not prove
equal wall-clock trajectories. Worker wall-minus-scored-return time is about
258–365s. Trace checkpoint cost about22–28s already sits inside scored time;
do not add it twice. GPU wall allocation includes preparation and qualification.

CUDA failures precede Objective execution. Node exclusion restores new visibility
without proving the cause. A short lifecycle qualification does not exercise all
late events or establish insertion, endpoint benefit or H100 transfer.

## New campaign control plane

Reuse the ownership pattern, not closed wrappers or nonces:

1. Allocated CPU manager owns infrastructure, controllers and terminal supervision.
2. Each GPU lane owns qualification, full science, own validation and successors.
3. Held-submit controller owns immutable reservation, identity verification/release.
4. Desktop heartbeat observes/retains; it does not replace on-cluster succession.
5. Failed lanes stop independently; healthy released lanes retain their lifetimes.
6. Reserve every batch's complete budget and admission envelope before submission.

FINAL-FOUR hardcodes methods/four stages/19h05 allocations. October2 hardcodes
three stages, selected J2, old sources/seeds, October3 cutoffs and17h managers.
Neither directly implements a campaign through October7. Create a small new
wrapper with existing control/runtime primitives. Avoid another string-specialized
historical source for materially different scheduling or state restoration.
Test producer, prepared driver, validator and manager together before dispatch.

Include qualification, preparation, full scoring, validation, infrastructure and
driver/retention slack in the aggregate allocation cap. Existing stage-cap sums
have no separate bookkeeping allowance. Multi-day ownership requires live partition
limits and bounded managers/successor managers;17/24h lifetimes cannot silently
span October7. SSH loss never permits another sbatch for the same nonce.

No new resource reads were authorized by this review. Before any cloud action,
resolve lane meaning, cap and exact Berlin cutoff, then freeze method/source/
seed/base/target identities and complete docs/operations/mlcloud.md.

Coverage: all16 October2 and12 final-campaign modules; tracked executable Slurm
scheduler/spec/smoke, fresh-panel validation/persistence, capture/power profiles
and research-context diffs; relevant tests/call sites and retained evidence above.
Other historical untracked families and the complete evaluator were not exhaustive.
Focused checks:118 passed in63.63s. No source, artifact, credential, submission,
resource or global memory was edited. See [synthesis](cross-review.md) for fixes.
