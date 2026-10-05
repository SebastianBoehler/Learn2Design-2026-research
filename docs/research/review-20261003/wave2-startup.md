# W2 startup — October 4, 2026

Verified at **00:06:13 Berlin**. W2 followed validated W1 closure without a
desktop dispatch. The original source and four-wave authority remain unchanged.
[Exact source-bound observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T2206.json).

| Allocation | Exact Galvani ID | Observed state |
|---|---:|---|
| W2 CPU manager | 2937159 | RUNNING; actual start00:00:02 |
| W2 infrastructure | 2939071 | COMPLETED0:0; actual00:00:06–00:00:16 |
| P0 — paired N/SGR repeats | 2939072 | RUNNING N qualification; actual allocation start00:00:21 |
| P1 — N current submission | 2939073 | RUNNING N qualification; actual allocation start00:00:21 |
| P2 — exact SGR | 2939074 | PENDING resources |
| P3 — NP no-probe control | 2939075 | PENDING priority |

Every ID comes from an immutable source-bound ledger. The observer verifies
cluster galvani, user gfh527, account gehler, partition a100-galvani, QOS normal,
source, nonce, live scheduler fields and exact accounting. Infrastructure used
10GPU seconds and finished before lane release. Its own frozen terminal,
runtime, dependency, environment and qualification checks reproduce locally.

The running lanes' pre-evaluation runtime records pass actual A100-PCIE-40GB,
four CPUs and the32GiB-request cgroup check. Their N qualification scored starts
were00:04:30.468 and00:04:40.947 Berlin. Qualification completion and full
science have not yet validated in this snapshot. Qualification results will
remain separate from full science endpoints.

The method-slot mapping rotates: repeats now occupy P0, N P1, SGR P2 and NP P3.
W2 still contains16 full science arms on four fresh topologies, including separate
paired N/SGR repeats. Running allocation bounds are19:45:21 for P0 and19:20:21
for P1 on October4. These are Slurm limits, not predicted scientific completion.
Pending starts depend on scheduler resources. Frozen W2 science finish bound
remains October5 10:00 Berlin; later waves remain eligible October5/6 midnight.

[Retention receipt](../../../run_data/october3-20261003/wave2-startup-retention-20261003T2206/receipt.json)
verifies43 immutable control/infra/runtime files against remote hashes. Local
replay uses preserved frozen imports and the corrected deployment's authorization
and specifications. No new Objective evaluation, launch, replacement, cancellation,
upload, source edit, commit/push or cleanup occurred. The corrected fifth-lane
relaunch remains prepared with authorization FALSE and its specific approval pending.

Repository audit passes2149 tests with3 expected fixture warnings. Artifact,
doctor,22-campaign audit, compilation, report links and diff checks pass.
[Audit receipt](../../../run_data/october3-20261003/wave2-startup-audit-20261003T2206.json).

## Follow-up at00:36:19 Berlin

All four GPU lanes are now RUNNING. SGR2939074 actually began00:12:51;
NP2939075 began00:23:03. The first four qualifications reproduce under their
own frozen validator: both repeats' N/SGR qualifications and primary N/SGR.
NP qualification remains running in this snapshot. Qualification endpoints are
excluded from scientific method rankings.

| Full science stage | Actual scored start, October4 Berlin | Projected four-hour horizon |
|---|---|---|
| Primary N(W2L1) | 00:19:01.329 | 04:19:01.329 |
| Primary SGR(W2L1) | 00:31:21.604 | 04:31:21.604 |
| Paired N(W2L1 repeat) | 00:32:54.853 | 04:32:54.853 |

These are clock projections; participant return and validation follow them.
There is no completed W2 full endpoint yet. Retention hash-verifies
[66 completed qualification files](../../../run_data/october3-20261003/retention-20261003T2236/receipt.json)
and [57 immutable control/runtime files](../../../run_data/october3-20261003/wave2-runtime-retention-20261003T2236/receipt.json).
The latter overlaps startup and qualification evidence; counts are not a unique
campaign total. Actual compatibility checks pass for all four lanes, including
NP's qualification and all three started science stages. Local replay makes
zero new Objective calls. [Exact observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T2236.json).

The fifth-lane corrected relaunch window expired00:35 without specific approval;
no corrected jobs were submitted. The original four-wave schedule remains active.

## Follow-up at01:06:12 Berlin

All five W2 qualifications now reproduce locally. NP2939075 passed its own
qualification and started full science on W2L1 at00:41:32.206 Berlin. Its
projected four-hour horizon is04:41:32.206, before participant return and
validation. All four lanes remain RUNNING, with no completed W2 full endpoint.
W3/W4 remain PENDING. No action or schedule change is needed.

[NP qualification retention](../../../run_data/october3-20261003/retention-20261003T2306/receipt.json)
hash-verifies14 files and reproduces the own frozen validation with zero new
Objective calls. [Exact observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T2306.json).
