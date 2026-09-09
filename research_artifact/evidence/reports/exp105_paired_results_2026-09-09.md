# EXP105 paired results, September9

Both science allocations completed successfully:2861448 at17:28:56 CEST and
2861450 at17:29:52. All four4h raw endpoints validate against their own frozen
source, runtime, clock, feasibility and screen artifacts.45 files retained per
allocation. Full candidate-pool comparison remains byte-identical to the earlier
verified screen evidence; selected16 differ within both pairs.

| Topology | Native loss | Geometry loss | Geometry change |
|---|---:|---:|---:|
| 383 | 0.4100385955 | 0.3993400278 | +2.609% improvement |
| 384 | 0.3996876376 | 0.4235800491 | -5.978% improvement |

Mean geometry-minus-native delta is+0.0065969219; lower is better.
The frozen gate requires both wins and mean delta<=-0.02: FAILED.
383 repeats a smaller advantage under the shared runtime.384 reverses its small
1h/2h advantage by4h. This defeats the broad improvement claim for unchanged
geometry; it does not show a universal advantage or justify a leaderboard rank.
Historical EXP101 also failed its original advancement gate; retain that failure.
No confirmation promotion or automatic neighboring variant is authorized.

The owned-user queue was empty at17:40. No follow-up GPU job is scheduled.
The existing30min research/readiness heartbeat remains active. Next useful work
is a local trace review of384's late reversal before freezing another hypothesis;
no new GPU schedule or completion time exists yet.40scienceGPUh confirmation and
12GPUh contingency remain reserved; Friday08:00 readiness remains a target.
Remote cleanup and full controller lifecycle closure remain pending.

Evidence:run_data/exp105/paired-endpoints-20260909-1739-terminal.json,
run_data/exp105/completed-arms-20260909-1739-terminal.json,
run_data/exp105/start-validation-20260909-1739-terminal.json,
run_data/exp105/paired-screen-20260909-1335.json.
