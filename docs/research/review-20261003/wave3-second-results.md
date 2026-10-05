# W3: two full initial panels and one repeat pair

At October 5, 2026, 08:50:21 Berlin, eight W3 science arms have completed
their full 14,400-second horizons. All eight pass remote validation and EXACT
isolated local replay under their own frozen validator. Original progress is
**40 of 64 full arms**, including eight of W3's 16. W3 remains RUNNING;
scientific completion of these arms does not close their allocations or wave.

## Matched initial panels

Lower feasible endpoint loss is better. Each row compares the same topology,
base and optimizer seed. N is the current submission; SGR is the surrogate
anchor; NP is the no-probe anchor.

| Fresh case | N | SGR | NP | Initial winner |
|---|---:|---:|---:|---|
| W3L1 | −0.03957059708256988 | 0.03974299538651116 | −0.03730391656545078 | N |
| W3L2 | 0.36768332187704034 | **0.03078524110097458** | 0.41377492150487016 | SGR |

W3L1 uses topology `969617479`, optimizer `303201`, base
`62d42962b964e103d34105ad55f9486952fdc45997e20d9361cd4edfd4468ee8`.
W3L2 uses topology `59312562`, optimizer `303202`, base
`eaa1345c6113a36b1d3c8fa60be7d2ad149632dd6ac8fe1085da1545a23d4eae`.
SGR minus N is −0.33689808077606576 on W3L2. Its advantage appears late
in the four-hour curve. Preserve full horizons.

The equal-topology initial means across these two completed cases are
N 0.16405636239723523, SGR 0.03526411824374287 and NP 0.1882355024697097.
This is a partial-wave description, not a population ranking or component
causal claim. Two of four scheduled W3 initial topologies remain incomplete.

## Separate repeat and two-seed subset

The complete W3L1 repeat pair uses optimizer `403201` and the same base.

| Comparison | N | SGR | SGR minus N |
|---|---:|---:|---:|
| Repeat only, W3L1 | −0.01286062174948647 | **−0.045314137596763046** | −0.03245351584727658 |
| Initial and repeat averaged within W3L1 | **−0.026215609416028175** | −0.0027855711051259432 | 0.02343003831090223 |

SGR wins the repeat, while N retains the better two-seed average on W3L1.
Keep both summaries separate from the two-case initial means. W3L2 repeats
are incomplete. NP has no repeat; do not impute missing arms or repeat scores.

## New returns and mechanism evidence

| Newly validated arm | Actual October 5 return, Berlin | Best point before horizon |
|---|---|---:|
| W3L2 NP | 08:23:10.911733 | 21.001 seconds |
| W3L2 N | 08:36:53.412319 | 317.651 seconds |
| W3L2 SGR | 08:36:54.274088 | 89.899 seconds |
| W3L1 SGR repeat | 08:38:21.081152 | 423.955 seconds |

Both new SGR arms record five models, zero physical trials and zero accepted
proposals. Probe time is 129.7751064300537 seconds on W3L2 and
137.62821459770203 seconds on the W3L1 repeat. All 15 completed W1–W3 SGR
science arms accepted zero proposals. This count does not explain endpoint
differences between policies or establish a causal component benefit.

## Retained evidence and current execution

[New science retention](../../../run_data/october3-20261003/retention-20261005T0651/receipt.json)
hash-verifies 67 result/driver files, 72,353,454 bytes and four EXACT own-frozen
local validations. Earlier 47-file and 13-file science snapshots remain preserved.
[Fresh runtime retention](../../../run_data/october3-20261003/wave3-runtime-retention-20261005T0652/receipt.json)
hash-verifies 75 control/runtime files and 17 actual A100/4CPU/32GiB-request
runtime/environment checks, matching source clocks and zero entry evaluations.
Own frozen infrastructure checks pass. All 158 source files remain preserved.

[Analysis](../../../run_data/october3-20261003/analysis-20261005T0653/analysis.json)
reconstructs eight complete curves with exact endpoints and matching contexts,
with zero additional Objective calls.
[Full curves](../../../run_data/october3-20261003/analysis-20261005T0653/complete-curves.png).
[Preservation audit](../../../run_data/october3-20261003/wave3-second-preservation-20261005T0655.json).

[Exact observer](../../../run_data/october3-20261003/observations/heartbeat-20261005T0650.json)
confirms manager `2937160` and lanes `2940438/39/40/41` RUNNING.
W4 manager `2937161` remains PENDING; no W4 GPU IDs exist in this receipt.

| Current stage | Actual scored start, October 5 Berlin | Projected full horizon |
|---|---|---|
| W3L3 NP | 08:27:41.905634 | 12:27:41.905634 |
| W3L3 N | 08:41:25.698742 | 12:41:25.698742 |
| W3L3 SGR | 08:41:24.898902 | 12:41:24.898902 |
| W3L2 SGR repeat | 08:42:56.388918 | 12:42:56.388918 |

These horizons precede actual return and own validation; they are not completion
evidence. W3's science finish bound stays October 6 at 14:00 Berlin.
W1/W2 closed use is 477,955 GPU seconds; W3 infrastructure used 10 seconds.
Running lane accounting remains open. PBS and F5 remain closed and retained.

Original source remains
`2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc`.
Submission 366, prior frozen/failed/expired/raw bundles, schedules and ceilings
remain preserved. No new scheduler submission, retry, replacement, cancellation,
extension, execution-source edit, upload, commit/push or cleanup occurred.
Monitoring remains active through original terminal retained closure.
