# October10: complete MAL5 panel9 is nearly tied with MAL4-v4

Observed **05:09 CEST (Berlin), October10,2026**. All16 MAL5 science workers
are now completed0:0. The complete eight-case panel9 comparison gains only
**−0.0068875747** versus MAL4-v4, with **4/8 better** and zero missing arms.
Omitting one topology can reverse that small lead. Keep MAL4 as the method
recommendation while the remaining six primary comparisons await v4 replacements.
Submission449 remains current; this result does not authorize an upload.

The combined primary MAL5-versus-v4 comparison is **10/16**, mean
**−0.0755001769**, **6/10 better**, with six failed original v4 arms awaiting
replacements. The two available panel8 pairs account for most of this aggregate
gain; those v4 controls previously lost badly to MAL4. The complete panel9
result does not establish a repeatable advantage from expanded audition.

## Complete panel9 comparison

All contexts use topology seeds below, optimizer seed **20261015**, and14,400
scored seconds per arm. Lower feasible endpoint loss is better. Each topology
has one optimizer seed and equal weight. All16 endpoints validate. These are
original workers, without retry selection or loss imputation.

| Topology | MAL5 job | MAL4-v4 job | MAL5−v4 |
|---|---:|---:|---:|
| 22491953 | 2951801 | 2951787 | −0.0379653414 |
| 426142796 | 2951804 | 2951788 | +0.0028578258 |
| 453644889 | 2951805 | 2951789 | −0.1176729369 |
| 945456998 | 2951806 | 2951790 | +0.0212449351 |
| 1032896791 | 2951791 | 2951783 | +0.0462128291 |
| 1760850142 | 2951798 | 2951784 | −0.0496213681 |
| 1768802637 | 2951799 | 2951785 | −0.0796078128 |
| 1963535913 | 2951800 | 2951786 | +0.1594512721 |

One-topology-omission means span **−0.0306502670 to+0.0089389057**.
The complete panel8 MAL5-versus-MAL4 comparison remains−0.0206646717,
6/8better, with its own omission sign reversal. Panel9 has no MAL4-v3 arm;
do not infer a direct MAL5-versus-MAL4 comparison on all16 contexts.

Against matching exact449 controls, MAL5 gains−0.1958734684 on **5/8 panel9
contexts**,4/5better. Combined panels8/9 gain−0.1945683983 on **13/16**,11/13better.
Three failed exact449 controls remain missing and their replacements still run.
These secondary comparisons cannot isolate the library/search changes or predict
hidden/H100 rank. The primary library contrast, v4-versus-MAL4 on panel8, remains
**2/8**,mean+0.3876741466,zero wins; six replacement endpoints remain missing.

## New endpoints and retained search evidence

T426142796: MAL5 ends−0.1859673006 versus v4−0.1888251264, delta+0.0028578258.
Both use corpus64 and three completed audition rungs. MAL5 records zero extra
batches,1526seconds spent versus1519; merit0.181 versus0.192. First feasible
loss≤0.35 appears at1442.43 versus1437.21seconds. Better audition merit does
not imply a better endpoint. MAL5's final best arrives14194.165051seconds.

T453644889: MAL5 ends+0.0565014456 versus v4+0.1741743826, delta−0.1176729369.
MAL5 records four extra batches,corpus576,three rungs,3601seconds spent versus
1754. Rounded best merits are0.438 and0.439. The feasible curves first reach
loss≤0.35 at3864.87 versus2148.90seconds. Expanded audition costs1847seconds
and improves this endpoint, despite nearly unchanged rounded merit.
MAL5's final best arrives14379.855694seconds.

T945456998: MAL5 ends−0.2157401269 versus v4−0.2369850621, delta+0.0212449351.
MAL5 records five extra batches,corpus704,three rungs,3604seconds spent versus
1661. Merit improves0.376 to0.369, but the endpoint worsens. First feasible
loss≤0.35 appears at3753.45 versus1844.51seconds; audition costs1943seconds.
MAL5's final best arrives14392.855022seconds.

These selected branches have different survivors and subsequent optimization;
they measure the complete policy rather than an isolated causal search effect.
Only aggregate key phases and the final80 phase entries are retained. Full
candidate-batch history is missing explicitly; feasible curves cannot reconstruct
it. Preserve frozen jobs and require durable complete history for future runs.

## Source identities and validation

Frozen campaign SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
MAL5 module:
`c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
MAL4/v4 module:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
V4 library:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.
MAL4 v3 library:
`23dc809717e1d1e475b4818de46ca09104e6eaddefeee7ebcf2094e5085c24f7`.
Exact449 module:
`f9838fc7b3eaa50823b6dffdb8c25a7c7c19f757b87991cf9559dbb5d8dc22fa`.

Full per-arm source/script/result identities, topology/optimizer seeds, deltas,
search traces, accounting closures and42 unchanged source hashes are retained in
`.journal/claude-continuation-20261009/x15-mal5-panel9-complete-20261010T030916471047Z.json`.
Raw panel9 tasks are in `run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`.
New jobs2951804/2951805/2951806 finished0:0 at04:50:31/04:53:52/04:54:16
on cn226/cn214/cn208. All74 completed original four-hour science endpoints validate,
including17 separate observer closures. Known controller failures remain failed;
no raw terminal receipt or controller success was synthesized.

## Remaining timetable

Original95: **77 complete,4 running,14 worker failures,none queued**. All14
replacements and the CPU-only manager run. Four active protected originals
exclude cn213; all replacement CUDA admission receipts and previous durable
receipts are unchanged.19 known controller wait timeouts remain explicit;
only the two diagnostic workers among those affected still run. Both harvest
controllers have no observed failure. No new worker/controller failure.

Estimated results, **October10 Berlin time**, from actual starts plus startup
allowance: eleven v4 replacements **05:19–06:38**, three exact449 replacements
**06:36–06:43**, eight-hour diagnostics around **09:05**, twelve-hour harvests
**13:14–13:19**. Long science remains separate from four-hour qualification and
requires its own full-budget/curve validation. No scheduler mutation, upload or push.
