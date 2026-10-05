# Corrected October 3 deployment — running

Current October3 20:17:18 Berlin state: W1's four GPU lanes, infrastructure and
CPU manager completed exit0:0. All16 full science arms and five qualifications
validate locally and are hash-retained, with exact terminal accounting and frozen
succession checks. Future managers remain PENDING for October4/5/6 midnight.
[Complete W1 results and remaining timetable](wave1-results.md). The bootstrap
rows and follow-ups below preserve their original observation times.

The human approved the pending exact cancellation/relaunch request with
“Also plan approved yeah, it’s running already right now.” Approval was applied
on October3 at03:19Berlin. Each old pending manager2937148/2937149/2937150 was
reverified against its frozen cluster/user/account/partition/QOS/resources/script/
nonce/ledger before individual cancellation. Allthree are CANCELLED by5394,
exit0:0, elapsed0s. Old2937147 remainsFAILED exit1:0 after2s. No old GPU job
was submitted. No remote source, raw or directories were deleted.
[Cancellation receipts](../../../run_data/october3-20261003/approved-cancellation/complete.json).
Slurm includes the cancelling UID in its state; receipts preserve that full field.

Corrected source:
`2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc`.
The preserved158 execution-source files and24 task specifications verified before
staging. Existing authorization.json was changed from false to true after user
approval; that external execution gate is outside the immutable source manifest.
The four-wave scientific assignments/horizons/caps are unchanged. All new jobs
use fresh source/root/nonces. Target: Galvani, usergfh527/accountgehler,
partitiona100-galvani/QOSnormal; remote rootoctober3b-20261003-through7.

Forty-three targeted regressions passed in0.80s before relaunch. Live preflight
refreshed cluster/user/associations/partition72h limit/QOS/capacity/fair-share/clock/
exact dependencies. Full source/control readback passed remotely. The durable
launch task completed successfully, registering allfour CPU managers.
[Preflight](../../../run_data/october3-20261003/relaunch-preflight/receipt.json).
[Launch receipt](../../../run_data/october3-20261003/relaunch/launch-result.json).

| Task | Exact job | Verified state atOctober3 03:25Berlin |
|---|---:|---|
| W1 CPU manager | 2937158 | RUNNING, actual start03:23:37 |
| W2 CPU manager | 2937159 | PENDING, eligibleOctober4 00:00 |
| W3 CPU manager | 2937160 | PENDING, eligibleOctober5 00:00 |
| W4 CPU manager | 2937161 | PENDING, eligibleOctober6 00:00 |
| W1 infrastructure | 2937162 | COMPLETED and validated |
| W1 N | 2937163 | RUNNING qualification/warmup, actual start03:24:16 |
| W1 SGR | 2937164 | RUNNING qualification/warmup, actual start03:24:22 |
| W1 NP | 2937165 | PENDING resources |
| W1 N/SGR paired repeats | 2937166 | PENDING priority |

The allocated infrastructure proves one NVIDIA A100-PCIE-40GB, GPU backend,
CUDA13/x64 and exact dependency/runtime settings,4CPUs and the expected
36,077,723,648-byte memory cgroup hard limit for the32GiB request. No Objective
calls were made by infrastructure. Its result/terminal/source/runtime hashes
validated before lane release. Pending queue estimates are not actual starts.
[Allocated infrastructure evidence](../../../run_data/october3-20261003/infra-status-20261003T0125.json).
[Source-bound observation](../../../run_data/october3-20261003/observations/corrected-infra-20261003T0125.json).

Each GPU lane owns its qualification/science/validation sequence. Every executed
method gets an own600s scored qualification; every science arm gets the full14400s
horizon. Complete method qualification/science has not yet validated. A failed
lane stops itself; healthy siblings finish; incomplete waves block future GPU
admission. Successors require previous-wave complete scientific validation and
exact terminal accounting. The frozen latest-start bounds apply to queue admission.

All four managers are scheduled now and survive desktop disconnection. The30min
heartbeat follows only this corrected deployment through October7 23:59:59Berlin.
It retains/analyzes exact receipts and stays quiet while nothing actionable changes.
MaximumGPU reservation1120560s=311.266667h; no additional wave or retry is authorized.
Submitted366 is unchanged; Gdistinct remains excluded; no cleanup/upload/commit/push.


Follow-up atOctober3 03:29Berlin: both first lanes remainRUNNING and have no
recorded driver failure. NP and the paired-repeat allocation remainPENDING.
[Latest exact observation](../../../run_data/october3-20261003/observations/current-running-20261003T0128.json).
[Initial immutable lane runtime/clock markers, when emitted](../../../run_data/october3-20261003/initial-lane-runtime-20261003T0128.json).
Qualification completion and four-hour science have not yet been claimed.

Follow-up atOctober3 03:34Berlin: all four GPU lanes areRUNNING. NP2937165
actually started at03:29:44 and paired-repeat2937166 at03:29:55Berlin.
All four initial qualification runtime captures prove A100-PCIE-40GB/GPU backend,
4CPUs and36,077,723,648-byte memory limits. The transferred bytes hash-match
their remote files and each immutable scored-start runtime hash. Qualifications
have started but have not completed or validated; no full science endpoint exists.
[Exact observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T0135.json).
[Hash-verified runtime retention](../../../run_data/october3-20261003/runtime-retention-20261003T0135.json).

AtOctober3 03:38:42Berlin, N's600-second qualification isvalidated by its own
frozen validator. N's first L1 full science arm ispreparing; its scored start
has not yet been recorded. Other lanes still run qualifications. Qualification
endpoints are mechanics evidence and are excluded from full science comparisons.
[Source-bound qualification observation](../../../run_data/october3-20261003/observations/heartbeat-20261003T0139.json).
[Hash-matched N qualification raw and driver retention](../../../run_data/october3-20261003/qualification-retention-20261003T0139/receipt.json).
Refreshed repository audit passes2119tests with three expected fixture warnings;
artifact, doctor,20-campaign audit, compilation and diff checks also pass.
[Test log](../../../run_data/october3-20261003/heartbeat-audit-tests-20261003T0135.txt).
