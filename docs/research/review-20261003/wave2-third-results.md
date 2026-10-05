# W2 third initial panel — October 4, 2026

At14:03:10 Berlin, restored SSH access confirms all four W2 GPU lanes and CPU
manager RUNNING. Four additional full14400-second arms pass remote validation
and exact isolated local replay of their own frozen validator. W2 has12 of16
full arms validated; the original campaign has28 of64. W3/W4 managers remain
PENDING. No W2 allocation or wave closure is claimed. Keep the approved schedule.

## Three complete initial panels

| Fresh case / optimizer seed | N | SGR | NP |
|---|---:|---:|---:|
| W2L1 /303101 | 0.16345920015462073 | **0.1619679953448316** | 0.17773883078655664 |
| W2L2 /303102 | **0.35785467324170567** | 0.36422431476968653 | 0.43376835332054625 |
| W2L3 /303103 | 0.41458751136521005 | 0.35755423762096 | **-0.22011561579289027** |
| Three-topology equal-weight mean | 0.3119671282538455 | 0.2945821825784927 | **0.13046385610473754** |

Lower is better. W2L3 is fresh topology570892381, base
`6866a94fd0448a3b50395c244e9068bffa0c70c66350515fa357ae460adc4683`.
NP wins L3 and changes the initial mean winner from N to NP. Removing L3
restores the earlier two-case ordering: N0.2606569366981632, SGR0.2630961550572591,
NP0.30575359205355146. Removing either L1 or L2 still favors NP. This influential
case is part of the outcome-blind panel; preserve it and report the sensitivity.
Three initial contexts do not establish a stable population ranking or justify
rescheduling. L4 remains incomplete; do not impute its endpoint.

## Separate repeat stream and mechanism

The complete W2L1 repeat pair, optimizer403101, remains N0.19655275476934278
versus SGR0.3203874935036373. N wins by0.12383473873429454, reversing the initial
ordering. Averaging two seeds within L1 gives N0.18000597746198177 versus
SGR0.24117774442423445. NP has no repeat. These comparisons remain separate
from the three-case initial mean.

The W2L2 SGR repeat, optimizer403102, now completes at0.3638666455135365.
Its matched N repeat is running. No repeat-pair difference, repeat-only L1/L2
mean or two-seed L1/L2 aggregate is reported until that endpoint validates.

SGR(L3) records5 models,5 actual trials,151.718870 probe seconds and0 accepted
proposals. SGR(L2 repeat) records5 models,5 trials,150.213340 probe seconds and0
accepted proposals. All11 completed SGR science arms across W1/W2 accepted0.
Complete-policy gains and losses do not establish insertion benefit or component
causality. F5 is a separate selected-context pilot and is not pooled here.

Actual returns October4 Berlin: N(L3)12:27:58.953694, SGR(L3)12:40:11.556889,
SGR(L2 repeat)12:41:36.394547, NP(L3)12:50:18.879591. Their bests arrived
54.541/35.348/31.682/67.660 seconds before the horizon respectively.
The earlier N(L2) best arrived1.527seconds before the horizon. Preserve full runs.

## Retention and remaining stages

[New retention](../../../run_data/october3-20261003/retention-20261004T1204/receipt.json)
hash-verifies67 result/driver files totaling72,590,404bytes and4 exact own-frozen
validations. With0236/0306/0648 snapshots,194 W2 science files and12 arms are
retained. The158 execution-source files remain preserved in retained-v3.
[Analysis](../../../run_data/october3-20261003/analysis-20261004T1204/analysis.json)
reconstructs12 complete curves and exact endpoints with zero new Objective calls.

![Twelve complete W2 curves, with initial and repeats distinguished](../../../run_data/october3-20261003/analysis-20261004T1204/complete-curves.png)

[Runtime retention](../../../run_data/october3-20261003/wave2-runtime-retention-20261004T1204/receipt.json)
hash-verifies83 control/runtime files including earlier overlaps. Own frozen
infrastructure terminal/qualification/environment checks reproduce. Actual
A100/4CPU/32GiB-request checks and zero-entry source-bound clocks pass all four
remaining stages. At14:03 Berlin:

| Running stage / exact job | Actual scored start | Projected full horizon, before return/validation |
|---|---|---|
| N W2L4 /2939073 | 12:32:24.604593 | 16:32:24.604593 |
| SGR W2L4 /2939074 | 12:44:33.389780 | 16:44:33.389780 |
| N W2L2 repeat /2939072 | 12:45:53.115017 | 16:45:53.115017 |
| NP W2L4 /2939075 | 12:54:39.052567 | 16:54:39.052567 |

All times October4 Europe/Berlin. Source2c174791..., exact immutable identities,
nonces, packages and submitted366 remain unchanged. W2 validation finish bound
remainsOctober5 10:00. W1's239068GPU seconds are closed; W2 actual terminal
allocation accounting remains open. W3/W4 future admission still requires
complete W2 scientific validation and exact terminal accounting.

The [fifth lane](fifth-lane-first-results-20261004.md) remains RUNNING on F5-S2
at14:03:09 Berlin, following retained validated F5-S1. Its projected full horizon
is16:04:42.222720, before actual return and validation; F5-S3 is conditional.
Both source-bound observers succeed after human reauthentication. No retry,
replacement, cancellation, upload, commit/push, cleanup or new Objective call
occurred during local reconstruction.

[Original observation](../../../run_data/october3-20261003/observations/reauth-20261004T1203.json).
[Pilot observation](../../../run_data/fifth-20261004/observations/reauth-20261004T1203.json).

[Repository and preservation audit](../../../run_data/october3-20261003/wave2-third-audit-20261004T1204.json)
passes2,149 tests with three expected fixture warnings. Artifact, doctor,
23-campaign graph, frozen original/corrected/retained sources, submitted366,
retained hashes, all12 curve endpoints, compilation and diff checks pass.

October4 15:38 Berlin access follow-up: both exact observers fail SSH255;
a bounded check confirms `Permission denied (keyboard-interactive).` Last
successful observations14:51:59Berlin showed both campaigns running, original
28of64/W2twelveof16 full arms and F5oneof3 locally validated. Current scheduler
state and newer remote contents are unverified; new evidence is
remote-retained/local-pending. Refresh interactive `ssh mlcloud-galvani`/MFA.
Managers operate without desktop SSH; no retry, replacement, cancellation or
extension occurred. [New block receipt](../../../run_data/fifth-20261004/observation-block-20261004T1337.json).

October4 15:39:37 Berlin reauthentication follow-up: human SSH refresh restored
both exact source-bound observers. W2 manager/allfour GPU lanes and FIFTH3
manager/GPU remain RUNNING; W3/W4 managers PENDING. No new full endpoints:
original28of64/W2twelveof16 and F5oneof3 remain locally validated. This supersedes
the15:38 access block. No scheduler mutation or new Objective evaluation.
[Original observation](../../../run_data/october3-20261003/observations/reauth-20261004T1339.json).
[Pilot observation](../../../run_data/fifth-20261004/observations/reauth-20261004T1339.json).
