# First overnight N/NR pair

Observed September 30, 2026 at **23:37 Berlin / 21:37 UTC**. This is an
interim result from O1 only; O2 and O3 remain unresolved. Both science allocations
and the independent zero-GPU analysis lane are running.

## Complete four-hour endpoints

| Case | N | NR | NR minus N |
|---|---:|---:|---:|
| O1 | 0.17085080101125766 | 0.16455775631832084 | **-0.006293044692936817** |
| O2 | unresolved | unresolved | unresolved |
| O3 | unresolved | unresolved | unresolved |

Lower signed feasible loss is better. Both O1 arms completed their full
14,400-second budgets and have finite physically feasible endpoints. Their
on-node validation and own driver completion receipts agree, and the frozen
local validator independently reproduces each endpoint. O1's required raw,
runtime, result, validation and driver files match local hashes and both remote
inventories. The snapshot as a whole is still changing because O2 is running;
allocation closure and final GPU accounting remain pending.

The three-base equal-weight mean and all leave-one-base-out means are
**unresolved**. O1 supplies a modest favorable NR comparison on one base and one
optimizer seed; it does not establish a broader improvement or H100 transfer.

NR activated all 64 candidates × 24 refinement steps (1,536 evaluated points)
in 175.414 scored seconds. N completed 7,798 main steps and NR 7,690. Their
best feasible points arrived at 14,253.553 and 14,214.114 scored seconds,
respectively. The endpoint difference is the complete policy comparison,
including refinement cost and subsequent native-clock search. These diagnostics
do not isolate why the trajectories differed or establish the benefit of
preserving optimizer state; NR passes best points into fresh main moments.

## First prospective N forecast errors

These three fixed-rule predictions were recorded at 20:28:10, 21:28:32 and
22:28:43 Berlin, before N's terminal validation at 23:27:52. Their unchanged
rule/source hashes, prefix features and prefix hashes reconstruct from the
retained full trace. The error calculations below are a local interim analysis
after endpoint availability; the on-cluster CPU lane continues independently.

| N cutoff | Actual subsequent gain | Zero prediction | Recent-rate prediction | Frozen cohort-mean prediction |
|---|---:|---:|---:|---:|
| 1h | 0.0510533256 | 0 | 0.3136473463 | 0.2322695343 |
| 2h | 0.0412046578 | 0 | 0.0239344693 | 0.1360381843 |
| 3h | 0.0145478593 | 0 | 0.0276187227 | 0.0404966847 |

The recent-rate and cohort-mean rules overpredicted O1's remaining gain at one
hour; recent-rate underpredicted at two hours and overpredicted at three.
N still improved by 0.014548 after three hours. Three correlated cutoffs on one
base do not validate general forecast accuracy or an intervention/restart policy.
Existing historical and current-N cohorts remain separate; NR is outside this
prospective forecasting cohort.

## Schedule and evidence

Both O2 arms entered scoring after their own O1 validation: NR at 23:32:17.733
and N at 23:32:34.023 Berlin. Their scoring clocks end around **03:32 October 1**;
validated results are expected around **03:35–03:45**. O3 is estimated around
**07:40–08:00**, dependent on each lane's preparation and validation. The exact
science allocation deadline remains **09:23:12**; CPU finalizes by **09:45** and
the combined report is due by **10:00 Berlin**. No launches, retries or cancellations
were performed for this observation.

Corrected source: `4c1afdd7c78a102dbfbdc45a0eae61bf03a54c9f021a94f9a6cccbe4c249e7ef`.
Exact Galvani/user `gfh527`/account `gehler` science jobs: N **2930587**, NR
**2930588**; CPU analysis **2930575**. Lifetime allocated usage at the 21:37:16
UTC observation was **33,014 GPU-seconds**, including 2,526 settled qualification
seconds; this is a live elapsed estimate, not final terminal accounting.

- [Retained snapshot receipt](../../../run_data/overnight-20260930/campaign-galvani-corrected/retained/20260930T213735.597958Z/retention-receipt.json)
- [Locally reconstructed paired report](../../../run_data/overnight-20260930/paired-report-O1-20260930T213735Z/comparison.md)
- [Stable O1 hashes, driver agreement and forecast reconstruction](../../../run_data/overnight-20260930/paired-report-O1-20260930T213735Z/first-pair-verification.json)
- [Operational checkpoint](../../../run_data/overnight-20260930/checkpoint.json)
