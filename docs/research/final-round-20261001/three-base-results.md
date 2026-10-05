# Three common N/B bases, October 1

At 23:08 Berlin, B J3 completed its full 14,400-second horizon and validated.
Its 25-file inventory is hash-retained and reproduces under the exact frozen
validator locally, with zero new Objective evaluations. Accepted science now
totals 112 files across eight arms in the original and replacement bundles.

| Base | N | B | B minus N |
|---|---:|---:|---:|
| J1 | 0.3151053846 | 0.4137861779 | +0.0986807934 |
| J2 | 0.3945462163 | 0.4008468009 | +0.0063005846 |
| J3 | 0.1589104554 | 0.1324681250 | −0.0264423304 |
| Three-base equal-weight mean | 0.2895206854 | 0.3157003679 | +0.0261796825 |

N has lower loss on J1/J2 and in the partial mean; B wins J3. Omitting J1
reverses the partial mean to B minus N **−0.0100708729**. Omitting J2 or J3
leaves **+0.0361192315 / +0.0524906890**. The ordering depends on case coverage;
J4 remains ongoing. Preserve this sensitivity rather than extrapolating the
earlier two-base ordering. These are matched initial-seed A100 development
comparisons, not population estimates or H100 transfer evidence.

The separately declared J1 N repeat stays outside these initial-seed pairs.
Neither original SG failure supplies a full endpoint. SGR remains a separately
frozen exploratory amendment with one complete common J2 result; its J3 is
ongoing. Do not pool its changed source with original SG replication.

B J3 entered all eight epochs, updated all 32 saved chains 3,037–7,085 times
and recorded no mechanism failures. Its method-state checkpoint accounting
reports 25.621 seconds. Successful exposure across three full cases has mixed
endpoint ordering and does not isolate which policy component caused it.

| Running arm | Actual scoring start, October 1 Berlin | Expected full scoring finish, October 2 |
|---|---|---|
| N / J4-N | 22:40:32 | 02:40:32 |
| B / J4-B | 22:54:42 | 02:54:42 |
| SGR / J3-SGR | 20:00:49 | 00:00:49 |

Validation follows each finish. N/B J4 are their final scheduled cases; SGR
advances to its own full J4 only after J3 passes. Exact GPU jobs 2932137,
2932139 and 2932864 and CPU manager 2932092 remain RUNNING. Original SG/R2
remain terminal failures. Slurm owns all advancement without SSH. Frozen
resource caps and source are unchanged; no additional launch or upload.

[B J3 raw retention](../../../run_data/final-four-20261001/stage-retention/20261001T210814.383114Z/receipt.json),
[paired calculations and identities](../../../run_data/final-four-20261001/analysis/J1-J3-partial-20261001T2109.json),
[source-bound stages and actual J4 starts](../../../run_data/final-four-20261001/stage-snapshots/20261001T210800.779024Z/receipt.json),
[exact scheduler/source observation](../../../run_data/final-four-20261001/observations/20261001T210749.441945Z.json).
