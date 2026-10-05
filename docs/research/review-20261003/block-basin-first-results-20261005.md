# First full physical block basin result — October5, 2026

Observed02:03Berlin. PBS-S1 completed the full14400-second selected W2L3 context,
passed its own frozen remote validator and reproduced EXACTLY in isolated local
replay. Its endpoint is0.44493178357691315. No new Objective calls were made for
validation or curve analysis. PBS-S2 is running; no allocation closure exists.

## Matched selected context

Topology570892381,optimizer303103,base
6866a94fd0448a3b50395c244e9068bffa0c70c66350515fa357ae460adc4683 and horizon14400
match the retained W2 anchors. Source/allocation date differ. The case was selected
using previous outcomes; this is not an unfiltered population test.

| Method | Complete feasible endpoint | PBS minus anchor |
|---|---:|---:|
| PBS — physical block basin search |0.44493178357691315|—|
| N — submitted reference |0.41458751136521005|0.030344272211703105|
| SGR — exact surrogate anchor |0.35755423762096|0.08737754595595315|
| NP — no-probe anchor |-0.22011561579289027|0.6650473993698034|

Lower is better. PBS loses to all three anchors here. The combined physical
value-only policy provides no endpoint advantage on this selected case. Do not
infer population ranking or identify which component caused the difference.
The second full case remains separate and incomplete; do not impute its endpoint.

## Complete measured mechanism and curve

PBS records2105 search generations,32267 accepted merit-improving moves and72
retained transitions. Own validation exactly reconstructs public bounded proposals,
measured selection,radius adaptation and child continuation for retained transitions.
Accepted merit moves include the feasible-first constraint policy; they are not
32267 distinct feasible endpoint gains. Gradient calls and donor renewals are both0.
Renewal remains unexercised in this case. Mechanism execution does not imply
endpoint benefit or component causality.

The curve contains134736 admitted value samples,122587 feasible. The best point
arrived14399.101663589478scored seconds,0.898336410522seconds before horizon.
Actual participant return wasOctober5 01:38:41.298063Berlin after14400.392779589
scored seconds; retained scoring span14401.160971403. Full endpoint reconstruction
uses the fixed14400-second horizon. Preserve full horizons despite long plateaus.

[Four complete curves and exact context/endpoints](../../../run_data/pbs-20261004/analysis-20261005T0004/analysis.json).
![Complete selected W2L3 curves](../../../run_data/pbs-20261004/analysis-20261005T0004/complete-curves.png)

## Retention and remaining run

[Science retention](../../../run_data/pbs-20261004/science-retention-20261005T0004/receipt.json)
hash-verifies86 result/driver files,17142429bytes and one exact own-frozen validation.
The92 own execution-source files and prior78qualification files remain preserved.
[Runtime retention](../../../run_data/pbs-20261004/science-runtime-retention-20261005T0004/receipt.json)
hash-verifies33control/runtime files including overlaps,actual Q/S1/S2 A100/4CPU/
32GiB-request/environment/source-clock/zero-entry-evaluation and own infra/terminal checks.
Frozen source48ff85be6c85c63d7ea37a29cc5967095042f2ba18f533599d66d14c14f6c249 and
ZIP244d9cf73d368e9c12569be802f021ea6a428ca9de98b79a378dd9c8c946f629 remain exact.

PBS-S2 actually scored-startedOctober5 01:40:21.779606Berlin on selected W2L4,
topology1525717631,optimizer303104 and its registered base. Projected full horizon
is05:40:21.779606 before actual return/own validation. Its endpoint is unverified.
CPUmanager2940345/GPU2940348 remain RUNNING;infra2940347 COMPLETED0:0/10seconds.
No full allocation accounting exists yet. Scientific validation cutoff08:15,
retention/authority09:00 and GPU hard end07:25:39 remain unchanged.

Original W3manager2937160/all4lanes2940438/39/40/41 remain RUNNING first science
at02:03Berlin;W4manager2937161 PENDING. Original32/64fullarms unchanged.
[Exact PBS observer](../../../run_data/pbs-20261004/observations/heartbeat-20261005T0003.json).
[Scope and qualification](block-basin-overnight.md). [W3 startup](wave3-startup.md).
All sources/raw/submitted366 remain preserved. No execution-source edit,scheduler
mutation,retry,replacement,cancellation,upload,commit/push,cleanup or extension.
