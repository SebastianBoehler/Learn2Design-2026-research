# SG interrupted during its first full science stage

At October 1 14:28 Berlin, exact Galvani job **2932138** is FAILED `1:0`.
Accounting records 10:10:24–14:05:15,14,091 allocation seconds (**3.9142 GPUh**).
The frozen lane stopped after J1; J2–J4 never started. N,B,R2 and the CPU manager
remain RUNNING. No retry, replacement, cancellation or source change was made.

The participant failed at **12,964.870 scored seconds**, before its declared
14,400-second horizon. At the third sparse event,threshold12,960,
`geometry.solve` raised `SG LP solution violates its declared chart/model bounds`.
That check jointly covers physical-chart interior, radius, total step length and
linearized power inequalities. The retained record does not identify which check
failed or contain the rejected solver vector/Jacobian; do not infer a specific
numerical cause from the exception alone. Frozen execution remains unchanged.

The first two events reached their bounded-work transition after69.426s and
66.179s, respectively. The third event failed after3.289s. Across all three:
2model constructions,0trial evaluations,0accepted children and138.894s charged
probe work. Qualification exercised models and trials on its different case and
accelerated schedule; it did not establish complete-policy reliability.

The retained feasible prefix loss **0.2251688463** is an interrupted-run
measurement, not an accepted full-horizon endpoint. It cannot fill the missing
four-base SG aggregate or support a completed N/SG paired comparison. The R2 lane
still owns its frozen N/SG sequence independently; its future SG outcomes remain
unknown. Short qualification and the failed full-stage prefix stay separate.

**28files** are retained with exact remote/local SHA256 equality: the complete
failed-stage evidence inventory, runtime, result, lifecycle clock, trace, all
sparse event records/arrays, lane controls, participant/driver logs and terminal
accounting. Identity,source,script,task and nonce match the frozen deployment.
`sacct` leaves Comment blank; nonce binding comes from the immutable verified
identity ledger and the exact accounting JobName. No accepted-stage validator is
claimed for failed science.

[Complete failed-stage retention](../../../run_data/final-four-20261001/failed-stage-retention/20261001T122706.624165Z/receipt.json),
[exact terminal accounting](../../../run_data/final-four-20261001/failed-stage-retention/20261001T122706.624165Z/accounting.json),
[source-bound scheduler snapshot](../../../run_data/final-four-20261001/observations/20261001T122753.508271Z.json),
[stage snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T122758.274914Z/receipt.json).

N J1 completed its full horizon and validated, loss0.3151053846. Its six-file raw
inventory reproduces under the exact frozen validator, with no new evaluations.
N advanced autonomously to J2 scoring at14:31:45 Berlin, expected finish18:31:45;
B J1 and R2 J1-N are still scoring.
[N J1 complete retention](../../../run_data/final-four-20261001/stage-retention/20261001T122803.948334Z/receipt.json). These are current partial
campaign results, not a method ranking, completed panel or H100 transfer test.
