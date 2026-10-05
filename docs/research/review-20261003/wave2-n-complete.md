# W2 N lane complete; remaining panel and repeat still open

Observed October 4, 2026 at 16:37:22 Berlin. N's final full 14,400-second
arm W2-P1-W2L4-N passes its own frozen remote validator and exact isolated
local replay. Endpoint loss is **0.26979740585042616**. Lower loss is better.
Original campaign now has **29/64** full arms locally validated; W2 has
**13/16**. This is one completed lane, not wave closure.

The fresh W2L4 context is topology1525717631, optimizer303104, base
`4d778cce943c9ff4261e77dfecb12e34651662eed930b0b6795c368607c662ce`.
The best point arrived at14396.294043541 scored seconds, **3.705956459 seconds
before horizon**. Full horizons remain necessary. SGR/NP on this context and
the matching N repeat on W2L2 are incomplete at this observation. Do not
impute endpoints, rank W2L4 methods or compute a four-case panel mean.
The [three complete initial panels and separate repeat comparison](wave2-third-results.md)
remain unchanged. NP has no repeat; initial and repeat comparisons stay separate.

## Retention and exact lane accounting

[Science retention](../../../run_data/october3-20261003/retention-20261004T1438/receipt.json)
hash-verifies13 new result/driver files totaling7,115,643bytes. Full raw,
trace, checkpoint, runtime, result, driver logs and own validation are retained.
Isolated local replay exactly equals the remote own validation with zero new
Objective calls. Across five W2 science snapshots,207 files retain13 full arms.

[Lane terminal retention](../../../run_data/october3-20261003/wave2-n-terminal-retention-20261004T1438/receipt.json)
hash-verifies38 allocation files including earlier overlaps. Exact source,
nonce, Slurm ownership, identity, terminal/result and driver hashes pass the
own frozen read-only checks. Driver closure agrees with the retained
qualification and all four N science validations.

N lane2939073 is **COMPLETED exit0:0**. Actual allocation October4
00:00:21–16:32:31 Berlin consumed **59,530 GPU seconds =16.536111 GPU hours**,
including qualification, preparation and validation. This is N's lane bill,
not aggregate W2 accounting. Original source remains
`2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc`.
No frozen execution source was edited.

[Analysis](../../../run_data/october3-20261003/analysis-20261004T1438/analysis.json)
reconstructs13 complete curves with exact endpoints and labels W2L4 incomplete.
[Curve figure](../../../run_data/october3-20261003/analysis-20261004T1438/complete-curves.png).
No new Objective calls or imputation. Fresh snapshot paths preserve prior bytes.

## Remaining jobs

At16:37:22 Berlin, paired-repeat2939072, SGR2939074, NP2939075 and
manager2937159 remain RUNNING. W3/W4 managers2937160/2937161 remain PENDING.
Remaining full-horizon projections are16:44:33.389780(SGR),
16:45:53.115017(N repeat) and16:54:39.052567(NP), before actual return and
validation. W3 infrastructure still requires all four W2 lane closures and
its own admission checks; no future GPU IDs are inferred.

FIFTH3 manager2939342/GPU2939344 remain RUNNING on F5-S3 at16:37:21.
Its actual scored start16:09:13.602573 projects a20:09:13.602573 full horizon
before return/validation. Two pilot full arms remain retained and validated.
[Pilot report](fifth-lane-second-results-20261004.md).
[Original observation](../../../run_data/october3-20261003/observations/heartbeat-20261004T1437.json).
[Pilot observation](../../../run_data/fifth-20261004/observations/heartbeat-20261004T1437.json).
Keep the approved schedules and independent ceilings. Monitoring stays active;
no retry, replacement, cancellation, extension, upload, commit/push or cleanup.

[Repository and evidence audit](../../../run_data/october3-20261003/wave2-n-audit-20261004T1441.json)
passes2,149 tests with3 expected fixture warnings. Artifact, doctor,23-campaign
graph, compilation, diff, preserved frozen/retained sources, submitted366 ZIP,
new science/terminal hashes and13 complete curve endpoints pass.
