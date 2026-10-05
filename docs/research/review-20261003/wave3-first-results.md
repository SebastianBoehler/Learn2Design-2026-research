# W3 first full panel — October 5, 2026

Historical snapshot. [Current W3 results: two initial panels and one repeat pair](wave3-second-results.md).

The first fresh W3 topology has three complete 14,400-second initial arms.
All three pass remote validation and EXACT isolated local replay under their
own frozen validator. The separate N repeat also passes. Original campaign
progress is **36 of 64 full arms**, including four of W3's 16 arms.
No W3 allocation or wave closure is established.

## Matched initial panel

Lower feasible loss is better. Fresh W3L1 uses topology seed `969617479`,
optimizer seed `303201`, and base
`62d42962b964e103d34105ad55f9486952fdc45997e20d9361cd4edfd4468ee8`.

| Method | Full feasible endpoint | Actual October 5 return, Berlin | Seconds before horizon of best point |
|---|---:|---|---:|
| N — current submission | **−0.03957059708256988** | 04:32:30.421078 | 35.673 |
| NP — no-probe anchor | −0.03730391656545078 | 04:18:44.855320 | 53.864 |
| SGR — exact surrogate anchor | 0.03974299538651116 | 04:32:31.737233 | 8.555 |

N wins this initial panel, narrowly ahead of NP. SGR minus N is
0.07931359246908104. One fresh topology does not establish population ranking,
component causality or a reason to change the approved schedule. Preserve full
horizons: SGR still improved 8.555 seconds before its horizon.

SGR recorded six models, zero physical trials, 126.32862854003906 probe seconds
and zero accepted proposals. All 13 complete SGR science arms across W1–W3
have zero accepted proposals. This does not identify why endpoint losses differ.

## Separate repeat stream

N's W3L1 repeat uses optimizer seed `403201` with the same topology and base.
Its full endpoint is **−0.01286062174948647**, actual return 04:33:45.622928 Berlin.
Its best point arrived 54.756 seconds before horizon. The matched SGR repeat
has no validated endpoint yet. Do not impute its endpoint, calculate a repeat
pair difference, or report a two-seed method comparison until both are complete.
NP has no repeat. Keep initial and repeat comparisons separate.

## Evidence and current execution

[Initial retention](../../../run_data/october3-20261003/retention-20261005T0234/receipt.json)
hash-verifies 47 result/driver files, 42,807,252 bytes and three exact validations.
[N repeat retention](../../../run_data/october3-20261003/retention-20261005T0236/receipt.json)
adds 13 files, 7,645,633 bytes and one exact validation. Together these snapshots
retain 60 science files for four full arms. All 158 execution-source files remain
preserved. Raw, traces, checkpoints, method state, logs, driver and own validator
remain retained. Local replay and analysis make zero additional Objective calls.

[Analysis](../../../run_data/october3-20261003/analysis-20261005T0236/analysis.json)
reconstructs four complete curves with exact endpoints and context identities.
[Complete curves](../../../run_data/october3-20261003/analysis-20261005T0236/complete-curves.png).
[Runtime retention](../../../run_data/october3-20261003/wave3-runtime-retention-20261005T0238/receipt.json)
verifies 66 own control/runtime files, including overlaps, infrastructure terminal
and qualification checks, and 13 actual A100/4CPU/32GiB-request/environment probes.
Every recorded scored clock matches its source and runtime hash, with zero entry
evaluations. The matched SGR repeat had no scored clock in this snapshot. The earlier
64-file runtime snapshot remains preserved.

[Exact follow-up observer](../../../run_data/october3-20261003/observations/heartbeat-followup-20261005T0238.json)
at 04:37:55 Berlin confirms W3 manager `2937160` and lanes `2940438/39/40/41`
RUNNING. NP's W3L2 actually scored-started 04:23:10.053811; its projected full
horizon is 08:23:10.053811, before actual return and validation. N/SGR W3L2 actually scored-started 04:36:51.849186 / 04:36:52.988174,
with projected full horizons 08:36:51.849186 / 08:36:52.988174. The repeat lane
prepares SGR on W3L1 without a scored clock in this observer. W4 manager `2937161` remains PENDING; no W4 GPU
IDs are inferred. W3's science finish bound stays October 6 at 14:00 Berlin.

PBS's second full arm remains RUNNING at 04:37:54 Berlin, with its earlier
01:40:21.779606 actual scored start and projected 05:40:21.779606 full horizon.
Its first full arm is retained and validated; no PBS allocation closure exists.
[PBS first result](block-basin-first-results-20261005.md).

Frozen original source remains
`2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc`.
Exact target, submission 366, all prior sources/raw, schedules and independent
ceilings remain unchanged. W1/W2 completed use is 477,955 GPU seconds; W3's
infrastructure used 10 seconds and running lane accounting remains open.
No scheduler mutation, frozen-source edit, retry, replacement, cancellation,
extension, upload, commit/push or cleanup occurred. Monitoring stays active.

## Runtime follow-up — October 5, 05:03 Berlin

Both exact observers succeed. All four W3 lanes and manager remain RUNNING;
W4 remains PENDING. No new full endpoint or allocation closure is established.
The matched W3L1 SGR repeat actually scored-started 04:38:21.017506 Berlin.
Its projected full horizon is 08:38:21.017506, before actual return and validation.
[Fresh runtime retention](../../../run_data/october3-20261003/wave3-runtime-retention-20261005T0304/receipt.json)
hash-verifies 67 control/runtime files, all 13 actual runtime/environment probes,
all scored-clock hashes and zero entry evaluations. Own frozen infrastructure
checks pass, with zero additional Objective calls. Earlier snapshots are preserved.
PBS's second run continues; its full endpoint remains incomplete.
