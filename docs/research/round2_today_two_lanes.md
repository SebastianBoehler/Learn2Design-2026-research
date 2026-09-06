# September 6: authorized two-GPU public-reference comparison

User authorized this six-run matrix after both EXP090/091 lanes are free.
EXP091 is closed; EXP090 must be terminal before releasing either new lane.
Execution adapter: lab/public_reference, experiment EXP092. Two13h allocations,
one GPU each, no automatic extensions. Exact jobs recorded in STATUS at launch.
Source/assets pinned; rank4 metadata-only public-API compatibility patch recorded.

| Scored block after setup | Lane A: topology377 | Lane B: topology378 |
|---|---|---|
| First4h | Rank4-associated native recipe | Exact submission48 |
| Next4h | Exact submission48 | Rank14-associated native recipe |
| Final4h | Rank14-associated native recipe | Rank4-associated native recipe |

24science GPUh total plus setup; each method offered its full4h budget.
Native rank14 may stop slightly early for batch safety; preserve and report it.
Actual start depends on EXP090 completion and preflight; no invented fixed ETA.
Same-topology methods share a GPU allocation; independent process per method.
Each lane fails closed on its own error, preserving completed rows and raw logs.
No new topology or successor authorized beyond this matrix. Review all six rows
before choosing a candidate. Preserve40h untouched final confirmation window.
No Codabench change authorized. See lab/public_reference/preregistration.md.
