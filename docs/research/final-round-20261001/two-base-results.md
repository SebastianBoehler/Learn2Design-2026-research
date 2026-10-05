# First two common N/B bases, October 1

At 19:10 Berlin, both initial-seed N/B pairs have completed their full
14,400-second horizons and independently validated. B J2 added 25 hash-verified
evidence files; its endpoint reproduces under the exact frozen validator locally
without new Objective evaluations. Accepted science now totals 68 files across
five arms, including the separately weighted J1 N repeat.

| Base | N | B | B minus N |
|---|---:|---:|---:|
| J1 | 0.3151053846 | 0.4137861779 | +0.0986807934 |
| J2 | 0.3945462163 | 0.4008468009 | +0.0063005846 |
| Two-base equal-weight mean | 0.3548258005 | 0.4073164894 | +0.0524906890 |

N has the lower loss on both completed bases. Omitting either base preserves
the direction, but the magnitude depends strongly on J1: omitting J1 leaves
only +0.006301. J3/J4 remain ongoing; this is a partial A100 development panel,
not a four-base conclusion or an H100 transfer result. The N repeat on J1
remains a seed diagnostic and is excluded from these initial-seed pairs.
Neither original SG failure contributes an accepted endpoint. Repaired SGR
will be compared separately on common complete J2/J3/J4 pairs only.

B J2 entered all eight epochs, updated all 32 saved chains 3,071–7,191 times,
protected eight states and recorded no mechanism failures. Its method-state
checkpoint accounting reports 33.603 seconds. State exposure is established;
these bundled policies do not isolate the cause of the endpoint difference.

| Running scoring arm | Actual start, October 1 Berlin | Expected four-hour scoring finish |
|---|---|---|
| N / J3-N | 18:36:06 | 22:36:06 |
| B / J3-B | 18:49:37 | 22:49:37 |
| SGR / J2-SGR | 15:56:15 | 19:56:15 |

Exact N 2932137, B 2932139 and SGR 2932864 remain RUNNING; CPU manager 2932092
is RUNNING. Independent validation follows scoring, then each surviving lane
advances within its frozen allocation without SSH. Original SG and R2 are
terminal failures; their raw and accounting remain separate and retained.
The settled-failure upper bound remains 64.676944 GPU-hours. No additional
launch, retry, source change or upload is authorized.

[B J2 complete retention](../../../run_data/final-four-20261001/stage-retention/20261001T171056.448718Z/receipt.json),
[paired calculations and identities](../../../run_data/final-four-20261001/analysis/J1-J2-partial-20261001T1711.json),
[exact scheduler observation](../../../run_data/final-four-20261001/observations/20261001T171017.621132Z.json),
[source-bound stage snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T171033.162908Z/receipt.json).
