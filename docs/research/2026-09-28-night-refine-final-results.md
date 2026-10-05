# NIGHT-REFINE-001 final results

Completed September 28, 2026. All 17 registered allocations finished COMPLETED
with exit 0:0 and are locally retained: one infrastructure check, four mechanics
and twelve full 14,400-second runs. All twelve endpoints pass the frozen validator.
No failed or missing arms and no incomplete comparison panels remain. The last
allocation ended at **09:22:47 Europe/Berlin**, before the preferred 10:00 report.

## Complete matched comparison

Lower feasible endpoint loss is better. Each case has one matched optimizer seed;
the means weight cases equally. S is the submitted policy, P independent
source-power refinement, and Q independent coupled refinement.

| Case | S | P | Q | P minus S | Q minus S |
|---|---:|---:|---:|---:|---:|
| C2 | .183628258 | .186362755 | .179338310 | +.002734497 | −.004289949 |
| C3 | .177396991 | .412896521 | .413447082 | +.235499530 | +.236050091 |
| N1 | .194079454 | .183624079 | .184479725 | −.010455375 | −.009599729 |
| N2 | −.060111395 | −.030061059 | .207844925 | +.030050336 | +.267956321 |
| Equal-case mean | .123748327 | .188205574 | .246277511 | +.064457247 | +.122529184 |
| Stress mean (C2/C3) | .180512625 | .299629638 | .296392696 | +.119117013 | +.115880071 |
| Fresh mean (N1/N2) | .066984029 | .076781510 | .196162325 | +.009797481 | +.129178296 |

P wins one of four cases; Q wins two. Both lose the full mean and each subgroup
mean. Retain submission 213; these results do not support replacing it with P or
Q. No promotion or upload occurred. Historical S is secondary and was not used
to select a more favorable comparator.

## What the final raw adds

Both methods improve N1 relative to its matched S endpoint. N2 reverses that
fresh-case benefit: S reaches −.060111, P −.030061, and Q .207845. The complete
fresh comparison therefore also favors S; C3 alone does not explain the outcome.

On N2, the 7,200-second prefix minima were S .199693, P .149029, Q .296748.
By 10,800 seconds they were S −.034342, P .038972, Q .229608. P initially led S,
but S made more subsequent progress. Q's five direct probes each improved its
own incumbent by .000502–.006816, yet its full endpoint was much worse than S.
This demonstrates local operator gains and an unfavorable whole-policy outcome
on the same case. It does not establish the cause of the trajectory difference.

P charged 11.041–19.070 seconds per full run against its 100-second cap; Q charged
113.616–122.424 seconds against 240 seconds. All twelve arms report zero cap
overrun and zero live insertions; frozen validation confirms native arrays were
unchanged across probes. N2 evaluation counts were S 130824, P 130952, Q 130141
(including probe calls). A large reduction in total evaluations is not supported
as the sole explanation. Timing-dependent schedules, opportunity cost and
trajectory variability remain unisolated. Increasing unused caps alone would
not change how much work these fixed policies chose to perform.

The [final curve diagnostic](../../run_data/night-refine/monitoring/final-trajectory-diagnostic-20260928.json)
retains timely feasible minima at five cutoffs for every arm, bound to the raw
curve hashes. Earlier divergence and confounding are documented in the
[launch note](2026-09-27-night-refine-launch.md#interim-trajectory-diagnosis).
No causal benefit is inferred by summing direct probe gains.

## Scope and retained evidence

This completes the approved coupled S/P/Q design on C2/C3/N1/N2. C2/C3 were
outcome-selected stress cases; N1/N2 were fresh contexts filtered to 1–8 source
powers and exact novelty. One optimizer seed per case does not establish
repeatability, the hidden topology distribution, or H100 transfer. N3/N4 were
reserved for the unused alternative and remain unscored. Topology 428 was not
scored. These are conclusions about the tested policies and panel.

- [Final checkpoint and all 17 retention receipt links](../../run_data/night-refine/monitoring/final-checkpoint-20260928.json)
- [Validated full census and comparisons](../../run_data/night-refine/derived/summary.json)
- [Deployment](../../run_data/night-refine/deployment.json) and [preparation](../../run_data/night-refine/preparation.json)
- [Frozen protocol](../../lab/night_refine/preregistration.md)

Each retention receipt preserves raw, logs, controller outcomes, requested and
allocated GPU/CPU/memory, and exact terminal accounting. Total allocated GPU
wall time was 49.920833 hours, including mechanics; full science was 48 hours.
All raw, submitted artifacts and frozen bundles remain preserved. No retry,
replacement, cancellation, storage cleanup or submission mutation was performed.
The 30-minute retention heartbeat was deleted after all 17 receipts were verified.

Frozen source: `eeae3efecbc5d9f9c83842a20868611f5c7bd542f8dacac8137f87801201c71e`.
Archive: `79ec7f5f3a30ca2469cf8aafecab9b19d677147c676be050dc91150843965748`.
