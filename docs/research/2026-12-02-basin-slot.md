# One protected basin slot at commit

AN1 found that the deepest known route sometimes appeared before the end of
a run and was lost. The earlier `valleypick` changed both handoff and commit
ordering. It increased route changes but moved to shallower routes more often
than deeper ones. Here BASE still chooses the starting pool, races it, and
hands off the same way. Only the four-row commit is changed.

Keep the first three BASE choices. If the fourth is within 0.45 RMS unit
distance of any of them, admit the best locked alternative at least 0.45
from all three and no more than 0.10 merit above the displaced row. Otherwise
keep the fourth. The merit window is on the scale of the previously measured
0.09 gap between the deepest and second-deepest routes. Layout distance is
used for selection. The scoring harness measures endpoint power routing.

Pilot on Leonardo A100, `aifac_p02_1675`, optimizer seed 1 and 1,200 objective
seconds. Cases `r3-c1`, `r3-c2`, `r3-c3`, `fx-c1`, `fx-c2`, and `fx-c3` are
the first three of each design set in the frozen dev panel. Match the BASE
source, seeds and recorder setting against existing 1,200-second recorded
BASE on Leonardo. Retain the output probe and the replacement event log.

The pilot can justify the remaining six cases if there are at least two
replacement events on different topologies, all outputs validate, and mean
20-minute feasible loss is below BASE. Then apply the existing lab gate to
the remaining cases before confirmation. A valley-based pass requires a
matched recorded BASE-rerun null. The pilot alone establishes no advantage.

Build with `python -m lab.r2.build_basin_slot <new-output.py>`. Runner SHA-256
`bfaefff6bd6d519c5b9647564c68827af3ecc5e0dee7f9a5dbbcf6ffacb5fd39`.

## Pilot readout

All six Leonardo jobs completed with exit `0:0`. The recovered result records
matched the registered job IDs, topology and optimizer seeds, 1,200-second budget,
and package hash. Each probe matched the recorder wrapper hash
`9f77bbb4329c13b45edf07f503dd982c079f73166f6f915d4fb3783ffe9b571d`.
The retained inner runner matched the hash above in every case. Each pilot run
had a matching recorded Leonardo BASE control from batch b088 or b090.

| Case | Job | Fourth row at commit | Pilot − BASE at 1,200 s |
|---|---:|---|---:|
| r3-c1 | 65889622 | 3 → 4 | +0.14415 |
| r3-c2 | 65889623 | 3 → 13 | −0.00040 |
| r3-c3 | 65889624 | 3 → 5 | +0.12288 |
| fx-c1 | 65889625 | Kept | +0.03386 |
| fx-c2 | 65889626 | Kept | −0.08017 |
| fx-c3 | 65889627 | Kept | −0.08218 |

Mean pilot minus BASE was **+0.023** (95% bootstrap interval −0.047 to +0.096),
with three of six cases deeper. Mean at 300 seconds was +0.040
(−0.020 to +0.109). The three actual replacements satisfy the activation
requirement. The positive mean at 1,200 seconds stops the pilot under its
prespecified rule. Each pilot case has one recorded BASE result, so no
overlapping recorded BASE rerun supports a valley-only pass.

Raw recovery is under
`.journal/day-review-20261011/fused2/data/lab/raw/b091-i055-screen-leo/`.
