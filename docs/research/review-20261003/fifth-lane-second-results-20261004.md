# Repaired fifth lane: second complete four-hour result

Observed October 4, 2026 at 16:07:20 Berlin. F5-S2 passed its own frozen
remote validator and exact isolated local replay. Its full 14,400-second
feasible endpoint loss is **0.41073863382079284**. Lower loss is better.
FIFTH3 source remains
`7f0b72f0dc7c24ba6c74573bcb70e4a15aab10631b35bf82696706af305a7dba`.

## Matched historical context

Topology 227491392, optimizer 303002, base
`17c34050985a9f9ddd8052df298f38b8d133c0bdb968f5b4bb37c19e14af8cdd`
and the full horizon match W1L2's initial anchors. Execution sources and
allocation dates differ and remain recorded separately.

| Method | Full-horizon feasible endpoint | F5 minus anchor |
|---|---:|---:|
| N — current submission | 0.3959430272077731 | +0.014795606613019763 |
| SGR — exact surrogate anchor | 0.3848623296759931 | +0.025876304144799744 |
| NP — exact alternate anchor | -0.029275408001528485 | +0.44001404182232134 |
| F5 — repaired pilot | 0.41073863382079284 | — |

F5 loses to all three historical anchors here, as in the
[first selected context](fifth-lane-first-results-20261004.md). Both selected
contexts show mechanism execution without an endpoint advantage. They do not
establish a population ranking or identify component causality. The separate
optimizer 403002 repeats and short qualification are excluded. The remaining
ten-source case has no matching baseline; keep it separate. Preserve the
authorized pilot order and original four-wave schedule.

## Mechanism and full horizon

Four events record 100 direct trials, 64 archive evaluations, eight feasible
insertions that improve their evaluated parents, zero archive clone insertions
and four verified actual age-one updates. Probe time is 48.098410 seconds.
These are recorded mechanisms, not proof that a component improves the endpoint.

Actual scored start was 12:04:42.222720 Berlin; actual return was
16:04:42.691765. The best feasible point arrived at 14,207.383259 scored
seconds, 192.616741 seconds before the full horizon. Late evaluations are
excluded; no horizon was shortened.

## Retained evidence

[Science retention](../../../run_data/fifth-20261004/science-retention-20261004T1408/receipt.json)
hash-verifies 29 completed result/driver files totaling 51,719,496 bytes.
Full raw, trace, method arrays, checkpoints, continuation records, driver logs
and own validation are retained alongside 90 frozen execution-source files.
Isolated local replay exactly equals the remote validation. No new Objective
evaluations were made.

[Analysis](../../../run_data/fifth-20261004/analysis-20261004T1408/analysis.json)
reconstructs four complete curves with exact endpoints and verifies matching
topology/base/optimizer/horizon. Source identities and trace hashes stay separate.
[Curve figure](../../../run_data/fifth-20261004/analysis-20261004T1408/complete-curves.png).
The first case's four curves remain in its own earlier analysis.

[Runtime retention](../../../run_data/fifth-20261004/science-runtime-retention-20261004T1412/receipt.json)
hash-verifies 35 control/runtime files including overlaps. Own infrastructure
terminal/qualification checks reproduce. Actual A100/4CPU/32GiB-request and
environment checks pass Q/S1/S2/S3. Every recorded stage clock is source-bound
with zero entry evaluations. Snapshots and one-shot scripts use fresh paths.

## Remaining work

At 16:11:53 Berlin, manager 2939342 and GPU 2939344 remain RUNNING.
F5-S3 scored-started **16:09:13.602573 Berlin**, after validated F5-S2.
Its projected full horizon is **20:09:13.602573**, before actual return and
validation. Two of three full pilot arms are locally validated and retained.
No allocation closure or terminal bill exists. Infrastructure 2939343 remains
COMPLETED0:0 in 10 GPU seconds.

Slurm ends October 4 at 22:21:39 Berlin. Scientific validation cutoff October 5
02:15, retention 03:00, additional 53,040 GPU seconds and cumulative pilot
ceiling 53,911 seconds remain unchanged. No retry, replacement, released-job
cancellation, extension, upload, commit/push or cleanup occurred.

At 16:07:21 Berlin, all four original W2 lanes and manager remain RUNNING;
W3/W4 managers are PENDING. Original 28/64 and W2 12/16 full arms remain
locally validated. W2's remaining projected horizons are 16:32–16:54, before
actual return and validation. [Original W2 report](wave2-third-results.md).
[Original observation](../../../run_data/october3-20261003/observations/heartbeat-20261004T1407.json).
[Pilot observation](../../../run_data/fifth-20261004/observations/heartbeat-followup-20261004T1409.json).
[Pilot authority](fifth-lane-relaunch-20261004.md). Monitoring remains active.

[Repository and evidence audit](../../../run_data/fifth-20261004/second-science-audit-20261004T1416.json)
passes 2,149 tests with three expected fixture warnings. Artifact, doctor,
23-campaign graph, compilation, diff, frozen/retained source hashes, submitted366
ZIP, science/runtime hashes and eight complete curve endpoints pass.
