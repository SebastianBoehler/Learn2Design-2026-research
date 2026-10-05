# Physical block basin search: complete and retained

Observed October 5, 2026 at **06:03:20 Europe/Berlin**. All three PBS jobs
are COMPLETED with exit `0:0`. Both full 14,400-second science arms and the
separate qualification reproduce EXACTLY under their own frozen validator in
isolated local replay. Terminal evidence and exact accounting are retained.
Submission 366 remains unchanged; the original four-wave campaign continues.

## Selected historical comparisons

Lower feasible endpoint loss is better. Each selected case matches its historical
W2 topology, base, optimizer seed and complete horizon. Execution sources and
allocation dates differ. These cases were selected using previous outcomes;
keep their comparisons separate and do not report a fresh-population mean.

| Case | Topology seed | Optimizer seed | PBS — physical block basin search | N — submitted reference | SGR — exact surrogate anchor | NP — no-probe anchor |
|---|---:|---:|---:|---:|---:|---:|
| Selected W2L3, PBS-S1 |570892381|303103|0.44493178357691315|0.41458751136521005|0.35755423762096|-0.22011561579289027|
| Selected W2L4, PBS-S2 |1525717631|303104|0.5494785409535149|0.26979740585042616|0.20441866989913282|0.3530083659981721|

PBS loses to all three anchors on each selected context. These full runs show
no endpoint advantage for the combined policy on these cases. They do not
establish population ranking, identify individual component effects or justify
replacing the submission. Keep the approved original schedule.

W2L3 base:
`6866a94fd0448a3b50395c244e9068bffa0c70c66350515fa357ae460adc4683`.
W2L4 base:
`4d778cce943c9ff4261e77dfecb12e34651662eed930b0b6795c368607c662ce`.

[W2L3 analysis and four complete curves](../../../run_data/pbs-20261004/analysis-20261005T0004/analysis.json).
[W2L4 analysis and four complete curves](../../../run_data/pbs-20261004/analysis-20261005T0404/analysis.json).
![Complete selected W2L4 curves](../../../run_data/pbs-20261004/analysis-20261005T0404/complete-curves.png)

## Measured search execution

The independent method uses public donor initialization, 32 physical/log-coordinate
basins, symmetric component polling, measured selection and adaptive radii. It
contains no native Adam loop. The own frozen validator exactly reproduces retained
proposal, selection, radius and child-continuation arrays.

| Measurement | PBS-S1 | PBS-S2 |
|---|---:|---:|
| Search generations |2105|1963|
| Accepted merit-improving moves |32267|27302|
| Exact retained transition replays |72|72|
| Gradient calls |0|0|
| Donor renewals |0|0|
| Admitted value samples |134736|125664|
| Feasible value samples |122587|107823|
| Excluded late samples / derivative placeholders |0 / 0|0 / 0|
| Best scored seconds |14399.101663589478|14389.738539457321|
| Seconds before the full horizon |0.898336410522|10.261460542679|
| Actual return, October 5 Berlin |01:38:41.298063|05:40:21.882019|

Acceptance includes improvement under the feasible-first merit policy; these
counts are not distinct feasible endpoint gains. Donor renewal was unexercised
in qualification and both full runs. Recorded execution and improving child
continuation do not establish endpoint benefit or component causality. Preserve
complete horizons despite long plateaus and late improvements.

The separate 600-second qualification remains outside full comparisons. It
reproduces endpoint1.045334857791069,77 generations,1861 accepted merit moves
and64 retained transitions after600.847204685 scored seconds.

## Exact terminal accounting

| Own job | ID | Actual start, Berlin | Actual end, Berlin | State / exit | GPU seconds |
|---|---:|---|---|---|---:|
| CPU manager |2940345|October4 21:24:39|October5 05:40:30|COMPLETED / 0:0|0|
| Infrastructure |2940347|October4 21:25:09|October4 21:25:19|COMPLETED / 0:0|10|
| Qualification and two science arms |2940348|October4 21:25:39|October5 05:40:27|COMPLETED / 0:0|29688|

Actual aggregate use is **29698 GPU seconds = 8.249444 GPU hours**, including
qualification, preparation, validation and infrastructure. This is within the
independent36240-second cap and the human15-hour ceiling. CPU manager elapsed
29751seconds does not add GPU use. Science validation completed before08:15;
local retention closed before09:00. Exact immutable ledger IDs, scheduler
ownership, source, submission nonces, runtime, driver and terminal checks pass.

## Preserved evidence and continuing original campaign

Frozen source:
`48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249`.
PBS package:
`244d9cf73d368e9c12569be802f021ea6a428ca9de98b79a378dd9c8c946f629`.

- [Qualification retention](../../../run_data/pbs-20261004/qualification-retention-20261004T2004/receipt.json):78 result/driver files,9240151bytes.
- [S1 science retention](../../../run_data/pbs-20261004/science-retention-20261005T0004/receipt.json):86 result/driver files,17142429bytes.
- [S2 science retention](../../../run_data/pbs-20261004/science-retention-20261005T0404/receipt.json):86 result/driver files,16789823bytes and exact isolated own-frozen replay.
- [Terminal retention and closure](../../../run_data/pbs-20261004/terminal-retention-20261005T0406/receipt.json):55 allocation files, exact accounting and isolated own-frozen closure/runtime checks.
- [Final audit](../../../run_data/pbs-20261004/final-audit-20261005T0410.json):2169 tests pass, three expected fixture warnings in157.42seconds; source, evidence, submission, eight complete curves and repository checks pass.

These snapshots cover290 unique result/allocation evidence files, including
overlaps, plus one launch-result record:291 unique evidence files alongside92
own source files. Raw traces, method arrays, checkpoints,
final state, logs and drivers remain preserved locally and remotely. All three
stage runtime probes verify actual A100/4CPU/32GiB-request/environment compatibility,
source/runtime clocks and zero entry evaluations. Analysis and replay made zero
additional Objective evaluations. All previous failed, expired and completed
sources and submitted N366 remain hash-verified.

At06:03Berlin, original W3manager2937160 and lanes2940438/39/40/41 remain RUNNING;
W4manager2937161 remains PENDING, with no W4 GPU IDs. Original36/64 full arms
are validated and retained; W3four/16. Its current full horizons projected at
08:23–08:38Berlin remain projections before return and own validation.
PBS closure does not pause original monitoring. No scheduler mutation, retry,
replacement, cancellation, extension, new spending, upload, commit/push,
cleanup or frozen execution-source edit occurred.

[Exact PBS terminal observation](../../../run_data/pbs-20261004/observations/heartbeat-20261005T0403.json).
[Exact original observation](../../../run_data/october3-20261003/observations/heartbeat-20261005T0403.json).
[Method and authorized schedule](block-basin-overnight.md).
