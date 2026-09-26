# Flight search: all scored arms complete

Observed September 24, 2026 at 10:17 Berlin / 16:17 Shanghai. All 18 full
four-hour science jobs and all 24 accompanying pilot/probe jobs on exact Galvani
user `gfh527`, account `gehler`, completed with exit `0:0`. Each science job
reported a successful 14,400-second scored run and passed its source-specific
remote mechanism validation. Frozen source:
`e504ed0a68daee2c5b399a361634ba9785e8e724ec28bde913d9a3d4ba95b24d`.

Lower physically feasible loss is better. The reused 423/424 native and fixed
rows are previously validated historical controls on matching topology bases;
submission 213 was run only on the two new cases.

| Method | 423 reused | 424 reused | 425 new | 426 new | New-case mean |
|---|---:|---:|---:|---:|---:|
| Native Adam | 0.356683 | 0.151675 | 0.185342 | 0.159484 | 0.172413 |
| Fixed proposals | -0.206510 | 0.187245 | -0.032796 | 0.404380 | 0.185792 |
| Submission 213 | — | — | 0.000662 | 0.282620 | **0.141641** |
| DE | 0.423113 | 0.175260 | 0.428494 | 0.421481 | 0.424988 |
| COUPLING | 0.162523 | 0.183139 | 0.276289 | 0.414730 | 0.345510 |
| JOINT | 0.106787 | 0.406404 | 0.354012 | 0.390410 | 0.372211 |

![Complete 425/426 feasible-loss curves](figures/2026-09-24-flight-fresh.png)

Fixed proposals beat submission 213 by 0.033458 on 425, but lost to it by
0.121760 on 426. Its equal-case mean is 0.044151 worse than the submission.
The new policies all lose to both native and submission 213 on both fresh cases.
COUPLING had the best two-case mean among the new policies on the reused cases,
but that development signal did not carry to 425/426. Thus none of the new
policies meets the preregistered follow-up gate on the fresh cases. Submission
213 is best by the two-case fresh mean; native is best on 426 alone.

This is one optimizer seed on each of two new topologies, with exact topology,
declared-lineage and donor-corpus exclusion checks. Graph-equivalence closure
is not certified. The A100 results do not establish the ten-hidden-topology
Round 3 score, official H100 behavior or a rank. The strong 425 fixed-proposal
win and 426 reversal illustrate why a one-case test was insufficient.

The [source-bound 425 receipt](evidence/2026-09-23-flight-425-controls.json)
and ignored local observations `run_data/flight-search/observation-20260924T081747Z.json`
and `observation-20260924T081746Z.json` bind exact final jobs and result SHA-256
hashes. Exact accounting for all 42 jobs is retained under
`run_data/full-retention-20260924/flight-search/accounting.json`.
The [verification receipt](evidence/2026-09-24-full-retention.json) binds
every local inventory, hash check, replay result and accounting record.
All 1,904 flight files (5.08 GB) are locally SHA verified.
The full local validator passes all six N/U/S science controls and the DE
mechanics pilot. Exact transition replay for the twelve candidate science arms
and the other two pilots diverges under strict equality on this Mac, beginning
with floating-point differences as small as one ULP. The same executed source
passed its candidate mechanism replay on the cluster. A separate local pass
verified all 21 science/pilot source identities, complete scoring clocks,
Objective curves, endpoints, evaluation shards and retained arrays while
excluding the platform-sensitive transition replay. This qualification is
recorded under `run_data/full-retention-20260924/flight-search/` in
`replay-validation.json` and `array-validation.json`; it is not a claim of
byte-identical local transition replay. The eight earlier runs are also retained:
969 files (3.14 GB), all source/clock/curve/evaluation arrays checked locally.
Four of their eight strict transition replays pass on the Mac; the other four
encounter tiny floating-point equality differences. Their mechanism replay on
the source cluster was not separately established, so that limit stays open.
