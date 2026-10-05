# October 5 W3: complete and retained

At October 5, 2026, **16:48:05 Berlin**, W3’s CPU manager, infrastructure and
all four GPU lanes are COMPLETED with exit `0:0`. All **16 full 14,400-second
science arms and five separate qualifications** reproduce EXACTLY in isolated
local replay with their own frozen validator. Original progress is **48/64**.
W4 remains PENDING for October 6 midnight Berlin; no W4 GPU IDs exist.
Submission 366 and the original source, budget, schedule and cutoff are unchanged.

## Complete initial fresh panel

Lower feasible endpoint loss is better. N is the current submission, SGR the
exact surrogate anchor, and NP the no-probe anchor. Each row shares its topology,
physical base and initial optimizer seed. The four topologies were drawn without
outcome filtering. Initial panels and repeat-only pairs stay separate.

| Case | Topology seed | Initial optimizer | N | SGR | NP | Winner |
|---|---:|---:|---:|---:|---:|---|
| W3L1 | 969617479 | 303201 | -0.03957059708256988 | 0.03974299538651116 | -0.03730391656545078 | N |
| W3L2 | 59312562 | 303202 | 0.36768332187704034 | 0.03078524110097458 | 0.41377492150487016 | SGR |
| W3L3 | 417749881 | 303203 | 0.25135472886651367 | 0.2929524888068451 | 0.20479057502454973 | NP |
| W3L4 | 1509746578 | 303204 | 0.23640673068981607 | 0.21990685084158293 | 0.1942251876575304 | NP |
| Equal-topology mean ||| 0.20396854608770004 | 0.14584689403397844 | 0.19387169190537487 | SGR |

SGR has the lowest four-topology mean. NP wins W3L3 and W3L4; N wins W3L1
and SGR wins W3L2. The new W3L4 base is
`ab3890c4d7bf78676b0f20b8499ad73c743eccd50ad9aabbc80a7be416405cba`.
Four cases do not establish population ranking or component causality.

## Separate repeats and complete two-seed subset

| Repeat case | Optimizer | N | SGR | SGR minus N |
|---|---:|---:|---:|---:|
| W3L1 | 403201 | -0.01286062174948647 | -0.045314137596763046 | -0.03245351584727658 |
| W3L2 | 403202 | 0.41287850274116394 | -0.13099496623978582 | -0.5438734689809498 |

Both repeat pairs favor SGR. The repeat-only equal-topology means are
N0.20000894049583873 and SGR-0.08815455191827443.
These are two optimizer-seed pairs on existing topologies, not two new topologies.

Average initial and repeat seeds within each topology before equal topology weights.

| Complete two-seed topology | N mean | SGR mean |
|---|---:|---:|
| W3L1 | -0.026215609416028175 | -0.0027855711051259432 |
| W3L2 | 0.3902809123091021 | -0.05010486256940562 |
| Equal-topology mean | 0.18203265144653696 | -0.02644521683726578 |

W3L1 still favors N after averaging both seeds. W3L2 favors SGR, and the
two-topology mean favors SGR by0.20847786828380274. NP has no repeat.
W1’s two repeats favored SGR; W2’s two favored N; W3’s two favor SGR.
The variation limits claims about a stable population ranking.

## New full returns and mechanism evidence

| New full arm | Actual October 5 return, Berlin | Best point before horizon |
|---|---|---:|
| W3L4 NP | 16:32:16.781264 | 4.702609 seconds |
| W3L2 N repeat | 16:47:43.202833 | 296.072188 seconds |
| W3L4 N | 16:46:00.918048 | 36.190105 seconds |
| W3L4 SGR | 16:46:02.627078 | 18.819267 seconds |

The W3L4 SGR arm recorded five models, four physical trials and
156.3997838497162 probe seconds, with zero accepted proposals. All18 complete
W1–W3 SGR science arms accepted zero proposals. Trial execution and acceptance
are different observations; neither explains endpoint differences or proves
surrogate component benefit. Best points near the horizon support full runs.

## Terminal accounting and retention

| Allocation | Exact job ID | Actual October 5 end, Berlin | GPU seconds |
|---|---:|---|---:|
| W3-infra | 2940437 | 00:00:15 | 10 |
| W3-P0 | 2940438 | 16:32:23 | 59522 |
| W3-P1 | 2940439 | 16:47:49 | 60448 |
| W3-P2 | 2940440 | 16:46:06 | 59527 |
| W3-P3 | 2940441 | 16:46:08 | 59529 |
| W3-manager | 2937160 | 16:47:52 | 0 |

W3 used **239036 GPU seconds** (66.398889 GPU hours), below its280140 cap.
W1/W2/W3 closed total is **716991 GPU seconds**, below the1120560 original ceiling.
The CPU manager consumes zero GPU seconds. Its exact terminal proof is source-bound
Slurm accounting, immutable identity, released ledger and validated manager driver.
This controller does not produce a GPU-style manager `outcome.json`.
The isolated own-frozen W3 predecessor gate passes with `failed_lanes=[]`.
W4 remains conditional on its own infrastructure and method qualifications.

[First final science retention](../../../run_data/october3-20261003/retention-20261005T1445/receipt.json)
verifies14 files7,678,853bytes and one EXACT local replay.
[Remaining final science retention](../../../run_data/october3-20261003/retention-20261005T1448/receipt.json)
verifies46 files45,262,422bytes and three EXACT local replays. Earlier194 W3
science files remain preserved. All158 source files remain hash-matched.
[Current runtime retention](../../../run_data/october3-20261003/wave3-runtime-retention-20261005T1450/receipt.json)
verifies83 control/runtime files,21 actual A100/4CPU/32GiB-request environment
checks and21 source-bound scored clocks with zero entry evaluations.
[Terminal closure](../../../run_data/october3-20261003/wave3-terminal-closure-20261005T1453.json)
hash-verifies184 allocation files, exact accounting, drivers and own-frozen closure.
Prior science, qualification, runtime and NP-terminal snapshots stay preserved.
[Local check error](../../../run_data/october3-20261003/wave3-terminal-local-replay-error-20261005T1452.json)
preserves the incorrect manager-file assumption; fresh local verification uses
the existing controller’s actual contract. No scientific or scheduler retry occurred.

[Analysis](../../../run_data/october3-20261003/analysis-20261005T1449/analysis.json)
reconstructs16 exact complete curves and topology/base/seed contexts.
[Full curves](../../../run_data/october3-20261003/analysis-20261005T1449/complete-curves.png).
[Exact closure observer](../../../run_data/october3-20261003/observations/heartbeat-followup-20261005T1448.json).
[Preservation audit](../../../run_data/october3-20261003/wave3-final-preservation-20261005T1452.json).
Fresh2177 tests pass with3 expected fixture warnings. Replay and analysis make
zero new Objective calls. PBS/F5 remain closed; failed GHB remains retained.
Its repaired replacement remains unapproved and unsubmitted. No source edit,
scheduler mutation, retry, replacement, cancellation, extension or upload occurred.
The original heartbeat stays ACTIVE through final original retained closure.
W4 finish bound remains October7 23:14:59 Berlin, followed by45 minutes retention.
