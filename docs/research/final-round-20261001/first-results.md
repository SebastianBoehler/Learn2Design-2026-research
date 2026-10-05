# First complete J1 results, October 1

At14:55 Berlin, three full14,400-second science arms have validated and their
complete raw inventories reproduce under the exact frozen validator locally.
These are A100 development observations on **one fresh base**, not a completed
four-base panel, a hidden-topology score prediction or an H100 transfer test.

| Arm | Optimizer seed | Validated feasible endpoint loss |
|---|---|---|
| J1-N | 101002 | 0.3151053846 |
| J1-B | 101002 | 0.4137861779 |
| J1-N-r2 | 201002 | 0.1701212265 |

The initial-seed paired difference **B minus N = +0.0986807934** favors N on J1.
The N repeat is0.1449841581 lower than initial N; its two-seed within-J1 mean
is0.2426133055. Seed sensitivity is substantial on this case. Preserve the
predeclared B comparison against initial N only; pooling N repeats into that
comparison would change its seed weighting. Do not count repeats as new bases.
No four-base mean or complete N/SG pair is available.

Primary SG failed at12,964.870seconds. Its feasible prefix0.2251688463 remains
an interrupted-run measurement, not an accepted full-horizon endpoint. The
[SG failure record](sg-failure.md) retains its complete raw and terminal accounting.
R2's own SG run is now scoring; its outcome is unknown.

B entered all8full-horizon epochs, updated all32chains3,064–7,155times,
protected8states and recorded no mechanism failures. Checkpoint work cost35.473s
on the scored clock. That confirms measured state exposure and cost; it does not
identify the causal explanation for B's J1 endpoint difference.

B and repeat N added **31hash-verified raw files**, taking retained accepted
science inventories to37files across these three arms. Source/package/base/seed,
runtime compatibility and endpoint reconstruction checks passed with no new
Objective evaluations. Qualification inventories and failed science are separate.

| Current scoring arm | Actual scored start, October1 Berlin | Expected four-hour scoring finish |
|---|---|---|
| N / J2-N | 14:31:45 | 18:31:45 |
| B / J2-B | 14:44:54 | 18:44:54 |
| R2 / J1-SG-r2 | 14:52:37 | 18:52:37 |

Each lane advanced autonomously on the cluster after its own validator passed.
Independent validation follows the scoring finish; a future failure stops its
own remaining sequence. No retry, replacement, source change or upload occurred.
Current manager2932092 and exact GPU jobs2932137,2932139,2932140 remain RUNNING.
Primary SG2932138 remains FAILED; no closed or submitted artifact changed.

[N J1 raw retention](../../../run_data/final-four-20261001/stage-retention/20261001T122803.948334Z/receipt.json),
[B and repeat N raw retention](../../../run_data/final-four-20261001/stage-retention/20261001T125533.657055Z/receipt.json),
[source-bound paired and seed calculations](../../../run_data/final-four-20261001/analysis/J1-partial-20261001T125637.723139Z.json),
[exact scheduler snapshot](../../../run_data/final-four-20261001/observations/20261001T125459.126164Z.json),
[stage snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T125504.887147Z/receipt.json).
