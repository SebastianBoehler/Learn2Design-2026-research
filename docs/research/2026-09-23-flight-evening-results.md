# Flight search: both development cases completed

Snapshot: September 23, 2026, 18:19 Shanghai. All six candidate runs on reused
cases 423/424 completed their four-hour scoring windows. Lower is better.
[Compact scalar evidence](evidence/2026-09-23-flight-evening-curves.json)
contains 68,936 transferred bytes, without parameter or gradient arrays.

| Method | 423 | 424 | Equal-case mean | Mean delta vs native |
|---|---:|---:|---:|---:|
| Native Adam, historical | 0.356683 | 0.151675 | 0.254179 | 0 |
| Fixed proposals, historical | -0.206510 | 0.187245 | -0.009632 | -0.263811 |
| DE | 0.423113 | 0.175260 | 0.299187 | +0.045008 |
| COUPLING | 0.162523 | 0.183139 | 0.172831 | -0.081348 |
| JOINT | 0.106787 | 0.406404 | 0.256595 | +0.002416 |

![Completed flight curves](figures/2026-09-23-flight-evening.png)

The 424 allocations 2908052/2908055/2908057 completed with exit 0:0 and passed
source-specific remote mechanism replay. Scalar extraction verified curve/event
hashes, feasible endpoints, evaluation counts and full scoring horizons. Native
and fixed controls match the topology base hashes. Full local array replay and
campaign accounting closure remain pending.

COUPLING has the strongest two-case mean of the new policies, but harms 424 by
0.031464 relative to native, exceeding the prospective 0.02 harm allowance.
JOINT's 423 advantage is offset by a 0.254729 loss on 424; its two-case mean is
slightly worse than native. DE loses both cases. Fixed proposals remains best
by this panel's mean, with its previously recorded 424 harm of 0.035570.
These reused cases support policy comparisons, not a hidden-topology rank
forecast or a claim of beating submission 213. No promotion is authorized.

All 18 COUPLING opening transitions replayed on 424, and DE recorded 48
birth/selection events. Successful mechanism execution does not establish
component causality. The JOINT contrast reinforces the need for topology breadth:
its strong first-case result does not transfer to the second case.

## Continuing schedule

At 18:18–18:19 Shanghai, the three 425 controls were RUNNING:

| Method | Job | Scored start, Shanghai | Four-hour boundary |
|---|---|---|---|
| Native Adam | 2908059 | September 23, 18:09:18 | September 23, 22:09:18 |
| Fixed proposals | 2908061 | September 23, 18:09:59 | September 23, 22:09:59 |
| Submission 213 | 2908063 | September 23, 18:10:07 | September 23, 22:10:07 |

Results require subsequent validation. After these, the dependency schedule runs
the same three controls on 426, then DE/COUPLING/JOINT on 425 and finally 426.
Approximate finishes are September 24 at 02:20, 06:30 and 10:40 Shanghai;
queue/setup delays can shift them. Fixed proposals is therefore included twice
in the remaining schedule. No fourth lane, retry, source change or submission
change was made during this observation.

At 18:21 Shanghai, exact jobs 2908065/2908067/2908069 (426 controls),
2908071/2908074/2908076 (425 candidates), and 2908079/2908081/2908083
(426 candidates) were all verified PENDING. Local observation receipts end in
`20260923T102101Z.json` and `20260923T102104Z.json` under the same directory.

Exact local observation: `run_data/flight-search/observation-20260923T101900Z.json`.
An earlier SSH authentication failure prevented observation only; after user
reauthentication the same jobs were read successfully without resubmission.
