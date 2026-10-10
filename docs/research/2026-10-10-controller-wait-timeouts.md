# October 10: controller waiting deadlines reached before workers finish

Observed **01:47 CEST (Berlin), October 10, 2026**. Seventeen original x15
controllers recorded `TimeoutError: Slurm terminal accounting deadline exceeded`.
Their exact science jobs remain **RUNNING** in fresh, identity-verified Slurm
accounting. This includes the final original MAL4-v4 job2951790 and all16 MAL5
jobs2951791–2951806. These are controller failures, not17 failed GPU experiments.
The earlier14 cn213 worker failures remain separate, with replacements registered.

## Cause and effect

Each affected immutable specification sets `controller_timeout_seconds=43200`
(12hours). `SubprocessSlurmScheduler.terminal()` starts its waiting deadline when
the controller calls it after releasing the verified job. The wait includes
queue residence as well as worker execution. The queue consumed enough of that
limit for the deadline to expire before these workers finished.

The terminal-wait loop issues accounting reads and raises on expiry. It does not
cancel the worker. `SlurmController._finish()` writes `terminal.json` only after
that wait returns. Therefore these controllers will not produce the usual
terminal receipt while their independent Slurm workers continue. The immutable
failed `control/outcome.json` is retained; it must never become synthetic success.

Four long workers also have finite controller waits: 53,100seconds for the
eight-hour diagnostics and67,500seconds for the twelve-hour harvests. Their
controllers have not recorded this failure at the observation cutoff. Monitor
their actual receipts separately; their queue time can consume the same allowance.
The replacement controller specifications use seven-day waiting limits.

## Read-only completion validation

No scheduler mutation, controller restart, new submission, retry or frozen-source
change was performed. The17 failed outcomes and pretimeout verified job identities
are retained locally under `.journal/claude-continuation-20261009/controller-timeouts/`.
The discovery snapshot is `snapshot-20261009T234717446101Z.json`; exact source,
script, nonce, job and failed-outcome hashes are in each witness. Original bytes
also remain in their remote task directories.

The local observation tools now register only the exact, identity-bound terminal
waiting error. An eventual completed worker can be checked against its existing
witness, original verified submission and identity, fresh exact completed0:0
accounting, and retrieved result/failed-outcome hashes. This produces a distinct
local **observer accounting receipt**, never a replacement controller receipt.
Full scientific seed, source, budget, feasible-curve and endpoint checks still
apply. A running job, another error, identity mismatch or changed result is rejected.
The controller failure remains explicit in every such scientific result.

Helper: `controller_timeout_receipts.py`; registration: `check_controller_timeouts.py`;
scientific validation: `check_current.py`, all beneath the continuation journal.
Run registration after observation and before scientific validation. Current57
completed original four-hour endpoints still pass their normal receipt checks.
No timed-out worker has completed or received this new accounting closure yet.

Verification used actual17 failed rows plus isolated copies of retained receipts:
wrong identity/error/hash,17 premature running-job closures and a corrupt result
were rejected; a distinct completed-accounting receipt was accepted. This is
zero-evaluation observer verification, not live terminal closure qualification.

## State and scientific interpretation

Original95: **60 completed,21 running,14 failed,zero queued**. Recovery14:
**five running,nine queued**; their successful CUDA admission receipts remain
unchanged. CPU-only manager2952629 runs. All21 active protected originals exclude
cn213. All four long workers run and remain outside four-hour aggregates.

No new scientific endpoint appeared in this observation. The primary v4-versus-MAL4
contrast remains2/8 and MAL5-versus-v4 remains0/16. The incremental panel9 v4-versus449
reference is4/8,2/4better,mean−0.1455249780, with three failed/missing controls
and one running/missing v4 arm. Keep MAL4 recommendation and submission449.
Worker result estimates remain about02:17 for the last v4 arm and02:20–05:00 for
MAL5. The read-only observer will check terminal outcomes when they become available.

## Actual closure qualification:02:17 Berlin

Workers2951790 and2951791 completed0:0 at02:11:57 and02:16:05, respectively.
Both passed the prepared read-only accounting closure and full source/seed/budget/
feasible-curve validation. Their failed controller outcomes remain unchanged;
no ordinary terminal receipt was synthesized. The known failure count stays17,
with15 affected workers still running. See the [first MAL5 result and receipt
identities](2026-10-10-first-mal5-comparison.md). This supplies actual terminal
qualification beyond the isolated verification described at the earlier cutoff.

## Eight-hour diagnostic controllers:04:32 Berlin

Fresh observation on October10 also records exact terminal-wait timeouts for
the two x16 MAL5X controllers: **2951815** (T1421832150@20261010) and
**2951816** (T3055352@20261012). Both original Slurm workers remain **RUNNING**
on cn208/cn221, with actual starts00:54:34/00:55:34. No new worker failure,
cancellation or scientific endpoint is observed. Estimated diagnostic finishes
remain around09:05 Berlin; these eight-hour results are separate from four-hour
performance and official-budget qualification.

Each immutable controller limit is53,100seconds, or14hours45minutes. The wait
includes queue residence, so its expiry does not imply eight hours of scored
execution or termination of the independent worker. Preserve each failed outcome,
original submission and pretimeout identity witness; do not restart or resubmit.
Witnesses: `controller-timeouts/2951815.json` and `2951816.json`, beneath the
continuation journal. Discovery snapshot: `snapshot-20261010T023227904220Z.json`;
pretimeout snapshot: `snapshot-20261010T021732100408Z.json`.

The exact failed-outcome hashes are
`cb0c593f3e4af8278800b3d79ce23b7dca2c86825e2286b89746c2f3b13e9b2b`
and `b298c17cbb88b2a2d1c600faa8e743df45abff11a761f7881cf02b2a47c44d00`.
Full specs, source/script hashes, identities and both witnesses are retained in
`x16-controller-timeouts-20261010T023227904220Z.json` beneath that journal.
The local helper correctly rejects accounting closure for both running workers.
Once each original worker completes0:0, separate retrieved-hash accounting closure
and full long-budget/source/seed/feasible-curve validation remain required.
`check_current.py` covers four-hour science only; it does not validate these
eight-hour scientific results.

The controller-timeout total is now19:17 x15 plus two x16. Twelve affected x15
workers have completed and passed separate observer closures; seven affected
workers still run, including the two diagnostics. The two twelve-hour harvest
controllers have no observed failure yet. Original95 remains72complete/9running/
14worker failures; all14 replacement workers and the CPU-only manager still run.
All nine active protected originals exclude cn213. No jobs queue; all42 source
hashes and previous durable receipts remain unchanged. All69 completed four-hour
science endpoints validate. Primary MAL5-versus-v4 remains5/16, mean+0.0076939158;
MAL4 recommendation and submission449 remain current.
