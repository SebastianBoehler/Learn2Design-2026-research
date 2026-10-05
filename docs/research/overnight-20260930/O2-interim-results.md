# Two overnight N/NR pairs

Observed October 1, 2026 at **06:28 Berlin / 04:28 UTC**, after SSH
authentication was restored. All three active jobs remain RUNNING. The cluster
continued its own worker/validation sequence during the observation gap.

## Complete four-hour endpoints

| Case | N | NR | NR minus N |
|---|---:|---:|---:|
| O1 | 0.17085080101125766 | 0.16455775631832084 | **-0.006293044692936817** |
| O2 | 0.18387602922908877 | 0.2162723717309376 | **+0.032396342501848835** |
| O3 | unresolved | unresolved | unresolved |

Lower signed feasible loss is better. Both completed pairs reproduce under the
frozen local validator and agree with their own on-cluster driver receipts.
All 28 required completed-case files match both remote inventories and local
hashes. The complete retained snapshot remains open because O3 and CPU analysis
are still running. The three-base mean and leave-one-base-out means remain
**unresolved**; no incomplete case is omitted or imputed.

NR wins O1 and loses O2. On O2, N's incumbent at three hours was 0.2915734365
and NR's was 0.2539696551, yet N finished better at four hours. O1 also changed
ordering between one and two hours. Intermediate ordering does not establish the
full-budget winner. These are policy comparisons on two bases with one optimizer
seed each; they do not isolate a causal refinement benefit or establish transfer.

O2 NR activated 64×24 refinement points in 183.616 scored seconds, then ran
7,421 main steps; N ran 7,490. Both policy failure lists are empty. NR's best
feasible O2 point arrived at 14,399.702 seconds, inside the nominal budget.
Refinement cost and subsequent search are included in the endpoint comparison.

## Updated plots

Solid curves are complete O1/O2 runs. Dashed O3 curves are unvalidated prefixes
captured at 06:28 Berlin, through about 2.84 scored hours; their unobserved
remainder is shaded. They supply no O3 endpoint or forecast. Both full log-scale
and later linear-scale views use best feasible loss from the retained traces.

![Complete pairs and separately marked O3 prefixes](../../../run_data/overnight-20260930/paired-report-O1O2-20261001T042845Z/loss-comparison.png)

![Validated O1/O2 endpoint comparison](../../../run_data/overnight-20260930/paired-report-O1O2-20261001T042845Z/endpoint-comparison.png)

## Remaining schedule

All times are **October 1, Europe/Berlin**. Estimates are conditional on successful
completion and validation; they do not imply an observed outcome.

| Milestone | Time |
|---|---|
| O3 NR actual scoring start | 03:37:02 |
| O3 N actual scoring start | 03:37:14 |
| Four-hour scoring clocks end | 07:37:02 / 07:37:14 |
| Expected validated final pair | approximately 07:40–08:00 |
| Science allocation hard deadline | 09:23:12 |
| CPU analysis | finalizes once all three N cases validate; seal by 09:45 |
| Combined retained report | by 10:00 |

At the fresh observation, lifetime allocation usage was **82,344 GPU-seconds**,
including 2,526 settled qualification seconds. This live estimate is separate
from final terminal accounting. Maximum lifetime usage remains **103,326** below
the authorized **104,400**; peak two GPUs. Exact jobs remain N 2930587,
NR 2930588 and zero-GPU CPU analysis 2930575. No launch, retry, cancellation,
remote cleanup or upload occurred during reconnection.

- [Exact retained snapshot](../../../run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T042845.716410Z/retention-receipt.json)
- [Frozen local reconstruction and all three comparison rows](../../../run_data/overnight-20260930/paired-report-O1O2-20261001T042845Z/comparison.json)
- [Completed-case stable hashes and driver agreement](../../../run_data/overnight-20260930/paired-report-O1O2-20261001T042845Z/second-pair-verification.json)
- [Plot inputs, prefix limits and reproduction identity](../../../run_data/overnight-20260930/paired-report-O1O2-20261001T042845Z/plots-provenance.json)
- [First-pair prospective forecast verification](O1-interim-results.md)
