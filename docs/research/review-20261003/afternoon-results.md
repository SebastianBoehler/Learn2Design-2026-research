# October 3 afternoon results: three initial topologies

Verified October 3, 2026 at **16:17:18 Europe/Berlin**. All four W1 GPU
allocations and CPU manager2937158 remain RUNNING. Future managers2937159,
2937160 and2937161 remain PENDING with October4/5/6 midnight eligibility.
All five qualifications and **12 complete four-hour science arms** reproduce
locally under their own frozen validator. Primary lanes now run L4; the repeat
lane runs N(L2). Four science arms remain in W1. No allocation or wave is closed.
[Exact source-bound observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T1417.json).

## Complete initial comparisons

Lower feasible endpoint loss is better. Each topology's three initial arms share
optimizer seed303001/303002/303003 respectively. Separate repeats stay outside
the initial comparison; no missing endpoint or topology is imputed.

| Initial topology | N — current submission | SGR — exact repaired candidate | NP — no-probe control |
|---|---:|---:|---:|
| L1 | **−0.0304064000** | 0.1548275672 | 0.1154975687 |
| L2 | 0.3959430272 | 0.3848623297 | **−0.0292754080** |
| L3 | 0.4102387357 | **0.3142093005** | 0.4175564262 |
| Equal-topology mean, three cases | 0.2585917876 | 0.2846330658 | **0.1679261956** |

Each method wins one topology. SGR beats N on two of three cases, but loses
their arithmetic mean by0.0260412782 because its L1 deficit is larger than
its L2/L3 gains. NP's mean leads N by0.0906655920, largely from L2.
Win counts do not replace the mean feasible endpoint target.

Removing L2 changes the mean winner to N: N0.1899161679, SGR0.2345184339,
NP0.2665269974. Removing L1 or L3 preserves NP's mean lead. This small
incomplete panel is sensitive to topology composition; it does not establish
a stable population ranking. **Keep the approved panel and paired repeats.**
Complete W1's fourth topology and the remaining waves before judging broader
coverage. No method, seed, horizon, allocation or dispatch rule changed.

| Newly completed arm | Actual participant return, October3 Berlin |
|---|---|
| N(L3), optimizer seed303003 | 15:51:55 |
| SGR(L3), optimizer seed303003 | 15:52:10 |
| NP(L3), optimizer seed303003 | 15:57:43 |
| SGR(L2 repeat), optimizer seed403002 | 16:11:58 |

L3 topology seed2050430004;
base hashf9155f92f5aa66f68a8bbc024570bb5f96c144fc1759e971596e5b33cf5d3c50.
Exact source, package, topology/base, optimizer seed, return times and mechanism
counts are bound in the [reconstruction](../../../run_data/october3-20261003/analysis-20261003T1417/analysis.json).

## Paired repeats and mechanism limits

The complete L1 repeat remains N0.0950825281 versus SGR0.0732217109, reversing
their initial-seed ordering. Its within-L1 two-seed average still favors N.
L2's SGR repeat is0.1697277920 versus initial0.3848623297, but the matched
N repeat still runs. This observed SGR run difference is not a complete method
comparison or isolated seed effect. Keep allocation provenance and average seeds
within topology before equally weighting complete topologies.

Exact SGR accepted **zero proposals across all five complete science arms**.
L3 initial recorded7models,4physical trials and156.462scored probe seconds;
L2 repeat recorded6models,4trials and157.282seconds. NP(L3) recorded no such
work. SGR's full L3 gain does not establish insertion benefit or probe causality.
Keep mechanism evidence separate from whole-policy endpoint performance.

![Complete retained four-hour curves, initial and repeat streams distinguished](../../../run_data/october3-20261003/analysis-20261003T1417/complete-curves.png)

Each curve preserves strict feasible improvements and the final14,400-second
endpoint. All12 curve endpoints exactly match their own frozen validations.
The L2 SGR repeat is shown separately and has no completed N counterpart yet.
[Vector figure](../../../run_data/october3-20261003/analysis-20261003T1417/complete-curves.pdf).

## Remaining timetable and retention

| Current final W1 arm | Recorded scored start, October3 Berlin | Projected full horizon |
|---|---|---|
| N(L4) | 15:56:34 | 19:56:34 |
| SGR(L4) | 15:56:37 | 19:56:37 |
| NP(L4) | 16:02:18 | 20:02:18 |
| N(L2 repeat) | 16:16:28 | 20:16:28 |

These horizons are projections from immutable starts, not guaranteed return,
validation or terminal times. Actual Slurm allocation limits remain N22:44:16,
SGR22:44:22, NP22:49:44 and repeat23:14:55 on October3. All four submitted
CPU managers, future eligibility and cutoff bounds remain in the
[submitted timetable](morning-results.md) and [frozen schedule](schedule.md).
Future GPU starts require complete previous-wave scientific validation and exact
terminal accounting, their own infrastructure gate and scheduler resources.

The new67files total74,417,023bytes and hash-match their remote counterparts.
All four new own frozen validations reproduce with **zero new Objective calls**.
Across three snapshots,274unique result/driver files cover17validated stages:
five qualifications and12science arms. The158-file immutable source closure is
separately retained at retained-v3. Never overwrite these snapshots or rerun
one-shot scripts against existing output paths.
[New retention receipt](../../../run_data/october3-20261003/retention-20261003T1417/receipt.json).

Submitted366 remains unchanged. No retry, replacement, rescheduling, extra spend,
cancellation, upload, execution-source edit, commit/push or cleanup occurred.
The approved four-wave ceiling remains311.266667GPUh, with at most four GPUs.
Authority ends October7 23:59:59Berlin, including45minutes for final retention.

Repository audit passed2119tests with three expected fixture warnings. Artifact,
doctor,20-campaign graph, compilation and diff checks pass. Original, corrected
and retained source manifests and the submitted366 ZIP remain hash-matched.
[Audit receipt](../../../run_data/october3-20261003/afternoon-audit-20261003T1418.json).
