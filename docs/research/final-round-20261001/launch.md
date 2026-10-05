# Four autonomous lanes launched, October 1

**Terminal closure, October 2:** both campaigns are complete and fully retained.
SGR 2932864 completed 0:0 at 04:05:30 Berlin; all seven exact jobs are terminal.
N beats B on the full four-base panel. Separately repaired SGR improves the
matched J2/J3/J4 mean over N/B, with zero accepted geometry proposals and a
CPU model difference. Total settled allocation, including failures, is 57.524444
GPU-hours; no further compute is scheduled. The dated records below preserve
launch history. [Final results, curves, sensitivity and retention](final-results.md).

The user approved four fresh bases plus fixed N/SG seed repeats under an
**80 GPU-hour cap** and requested launch and scheduling without SSH-dependent
advancement. The frozen maximum allocation is **275,040 GPU seconds / 76.4h**:
four one-GPU lanes of 19h05 plus one four-minute infrastructure allocation.
The zero-GPU manager requests one CPU, 4GiB and at most 24h; Slurm allocated
two logical CPUs through core rounding. It adds no GPU time.

At **14:55 Berlin N,B,R2 and manager2932092 are RUNNING**. SG2932138
FAILED `1:0` at14:05:15 after12,964.870scored seconds in J1; its LP solution
failed the declared chart/model bounds check. Its28failed-stage/control/log files
and exact terminal accounting are hash-retained. SG J2–J4 never started. A later
explicit user request authorized one separately frozen [SGR replacement](replacement.md);
the original job and source remain unchanged. [Failure and retained evidence](sg-failure.md).

Initial N J1, B J1 and repeated N J1 completed and validated, losses
**0.3151053846,0.4137861779,0.1701212265**, respectively. Their37complete raw
files reproduce under the exact frozen validator locally. The initial-seed N/B
pair favors N on this case; N's repeat differs substantially. The four-base panel
and N/SG comparison remain incomplete. [First results and evidence](first-results.md).

N now scores J2 (14:31:45→18:31:45 Berlin), B scores J2
(14:44:54→18:44:54), and R2 scores J1-SG (14:52:37→18:52:37).
Independent validation follows each finish; R2's SG outcome is unknown.
All allocations entered before13:55; infrastructure2932093 completed `0:0`
at10:03:33. Own advancement requires no workstation SSH session.

| Lane | Exact job | Actual allocation start, October1 | Current stage | First science outcome | Latest allocation end, October2 |
|---|---|---|---|---|---|
| N | 2932137 | 10:08:54 | J2 scoring; J1 validated | J1 validated14:27 | 05:13:54 |
| SG | 2932138 | 10:10:24 | FAILED during J1 | No validated science | Terminal October1 14:05:15 |
| B | 2932139 | 10:20:57 | J2 scoring; J1 validated | J1 validated14:40 | 05:25:57 |
| R2 | 2932140 | 10:25:59 | J1-SG repeat scoring | J1-N validated14:48 | 05:30:59 |

Remaining-lane end times use complete allocated budgets and require successful own gates;
actual stages can finish earlier. All science clocks remain14400seconds.
All five own qualification stages passed; all four science clocks started.
First-stage clocks and original scoring-finish expectations are retained below;
SG interrupted; the other three completed, as recorded above:

| Lane / first science arm | Actual scored start, October1 Berlin | Expected four-hour scoring finish |
|---|---|---|
| N / J1-N | 10:27:19.962 | 14:27:19 |
| SG / J1-SG | 10:29:07.089 | 14:29:07 |
| B / J1-B | 10:40:12.026 | 14:40:12 |
| R2 / J1-N-r2 | 10:48:14.586 | 14:48:14 |

Independent validation follows the scoring finish; an endpoint is not accepted
until it passes. N,B and repeated N now have validated four-hour results; SG has an interrupted prefix. B/R2 did not depend on
N/SG qualification outcomes or workstation observation.

B and both R2 qualification inventories were also retained and exactly validated
locally,44additional files (**63qualification files total**), with zero new
Objective calls. B entered epochs0–7, updated all32saved chains100–234times,
protected8states and recorded no mechanism failures. This validates its declared
short mechanical exposure; B's first completed full-horizon case is reported above.
[All-stage progress snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T085448.008292Z/receipt.json),
[B and R2 complete qualification retention](../../../run_data/final-four-20261001/stage-retention/20261001T085552.632568Z/receipt.json),
[updated exact scheduler/source snapshot](../../../run_data/final-four-20261001/observations/20261001T085441.005650Z.json).

N and SG qualification both passed their source-bound cluster validators.
Their complete raw evidence inventories,19files, were fetched with exact hashes;
both receipts reproduce with the frozen validator locally and zero new Objective
evaluations. SG exercised5physical models/5actual trials with152.455s charged
probe work and zeroaccepted proposals. Its qualification proves the model/trial
path and feasible lifecycle; it does not prove GPU child insertion, its next
update or four-hour benefit. Qualification policy events30/60/90 differ from the
full science schedule7200/10800/12960 and must not be pooled as performance tests.

[Actual job/source snapshot](../../../run_data/final-four-20261001/observations/20261001T082847.142827Z.json),
[hashed stage snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T082806.374461Z/receipt.json),
[complete N/SG qualification retention and reproduction](../../../run_data/final-four-20261001/qualification-retention/20261001T082718.992305Z/receipt.json).

[Verified launch](../../../run_data/final-four-20261001/launch-v2/verified.json),
[exact scheduler observation](../../../run_data/final-four-20261001/observations/20261001T075239.905913Z.json),
[frozen execution plan](../../../run_data/final-four-20261001/frozen-v2/plan.json)
and [live preflight](../../../run_data/final-four-20261001/preflight-v2/receipt.json).

## October 1 18:38 update

N J2 validated its full horizon at **0.3945462163**, and its six-file inventory
reproduces under the frozen validator. N J3 scoring began **18:36:06 Berlin**,
expected four-hour finish **22:36:06**. B J2 remains scoring at this snapshot.
R2 **2932140 FAILED 1:0 at18:28:45** in J1-SG-r2, at12,963.943scored seconds,
with the same third-event LP bounds guard as primary SG. Its38failed-stage/log/
control files and28,966allocated GPU seconds are retained. Neither J2 repeat
started. N/B and the separately frozen repaired SGR continue independently.
The earlier tables above are dated snapshots, not current R2 state.
[Exact R2 failure, N result, retention and changed coverage](r2-failure.md).

## October 1 19:10 update

B J2 validated at **0.4008468009** and its25-file raw inventory reproduces under
the frozen validator. Both initial-seed pairs favor N; their partial two-base
mean B minus N is **+0.0524906890**. Accepted science totals68files/fivearms.
N/B now score J3, with expected four-hour finishes22:36:06/22:49:37 Berlin;
SGR J2 is expected19:56:15, then independent validation. All three exact
GPU jobs and CPU manager remain RUNNING. Earlier updates retain their dates.
[Paired results, mechanism evidence and current clocks](two-base-results.md).

## October 1 20:07 replacement progress

The separately frozen SGR completed J2 at **0.3432410081** and advanced to J3,
20:00:49→00:00:49 Berlin. Its full raw reproduces under its own frozen validator.
N/B continue J3; original SG/R2 remain terminal failures. Keep its one-case
exploratory improvement, zero accepted proposals and CPU-model difference
separate from original SG replication.
[SGR result and runtime/mechanism limits](sgr-first-result.md).

## October 1 22:38 N progress

N J3 completed its full14,400-second horizon and validated at
**0.1589104554**. Its six-file raw inventory is hash-retained and exactly
reproduces under the frozen validator, with zero new Objective evaluations.
Accepted science totals87files/sevenarms across original and replacement.
N has begun J4 preparation within the same allocation; no J4 scored-start
marker exists yet in this snapshot. B J3 remains expected22:49:37 tonight,
SGR J3 at00:00:49 tomorrow, followed by validation. No common complete
J3 pair exists yet, so the earlier two-base paired comparison stays separate.
Exact N/B/SGR jobs and CPU manager remain RUNNING; SG/R2 failures are unchanged.

[N J3 raw retention](../../../run_data/final-four-20261001/stage-retention/20261001T203828.259529Z/receipt.json),
[validated stage and J4 preparation snapshot](../../../run_data/final-four-20261001/stage-snapshots/20261001T203803.018154Z/receipt.json),
[exact scheduler and source observation](../../../run_data/final-four-20261001/observations/20261001T203750.414031Z.json).

## October 1 23:08 paired progress

B J3 completed and validated at **0.1324681250**, beating N0.1589104554
on this case. Its25-file raw reproduces under the frozen validator. The partial
three-base mean still favors N by0.0261796825, but omitting J1 reverses it.
N/B now score their last J4 cases, **22:40:32→02:40:32 /
22:54:42→02:54:42 Berlin**. SGR J3 continues through00:00:49, then validation.
Accepted science totals112files/eightarms; exact jobs and caps are unchanged.
[Three-base results, sensitivity, mechanism and source-bound clocks](three-base-results.md).

## October 2 00:08 observation gap

Both campaign observers now fail SSH authentication. Last verified N/B/SGR
and CPU manager state was RUNNING atOctober1 23:37 Berlin. SGR J3's expected
00:00:49 scoring finish and later validation are unobserved. The allocated
workers and validators advance without SSH; retain the gap and resume the
same exact read-only observers when authentication returns. No new job, retry,
recovery, cancellation or source change occurred.
[Joint observation failure and last successful source hashes](../../../run_data/final-four-20261001/observation-gaps/20261001T220924.549236Z/receipt.json).

## October 2 00:59 observation resumed

Source-bound read-only observers succeeded after the user refreshed SSH. SGR
completed J3 at0.1604290193 and began J4 at00:05:23 during the gap.
N/B J4 continue; all three GPUs and CPU manager remain RUNNING. No job
resubmission or mutation. The gap above remains historical evidence.
[Two SGR cases, measured rejection branch and final clocks](sgr-two-base-results.md).

## Frozen methods and sequence

| Lane | Qualification, then complete science sequence |
|---|---|
| N | Known F2, then J1, J2, J3, J4 with exact submitted N |
| SG | Known F2 mechanism gate, then J1, J2, J3, J4 sparse all-constraint continuation |
| B | Known F2 mechanism gate, then J1, J2, J3, J4 full-state breadth/depth |
| R2 | Own N and SG qualification, then J1-N/J1-SG at seed201002; J2-SG/J2-N at seed201003 |

Each science arm keeps its full 14,400-second Objective horizon. Its participant
cap is 16,200 seconds and validator cap 600 seconds. Own qualification/validation
caps total 1,500 seconds per lane; repeated-lane short qualifications use N120s
and SG450s scored prefixes with separate 500s/880s participant caps.
Each lane requests one A100, four CPUs and 32GiB.

Slurm batches own their workers and validators. Each lane validates immutable
source, exact allocation/runtime and its own raw evidence before its successor.
A failure stops that lane; healthy siblings continue. The CPU manager owns the
initial infrastructure gate and GPU controller dispatch, so a queued gate can
also advance after SSH expires or a login node reboots. It supervises only
source-bound successfully dispatched controllers and preserves partial failures.

Latest full-lane admission is **October 1 13:55 Berlin**; completion and validation
must fit by **October 2 09:00 Berlin**. Scheduler deadlines and driver admission
checks enforce full sequences. Late admission does not permit truncated runs.
No retries, replacement jobs, preemption/requeue, remote cleanup or upload are
allowed. Unassigned cap headroom grants no additional compute authority.

## Source and checks

Execution source: `83d4bfdcf25162d4de1dc16e8b18b8b6fca4ca6c24e3bc29a7e66cbdc6d5395e`.
The entire deployed closure and controls passed remote SHA256 verification.
N ZIP remains `3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
SG ZIP is `c848782d6004c639bcb4fb0b7d100a4e304565def3af804b7bf76a7ca4f85658`;
B ZIP is `a2b0ccab31d70de63d6bcfdbe4881c2b97ad1f91f047f11511a3916338d910f8`.
[Source manifest](../../../run_data/final-four-20261001/frozen-v2/source-manifest.json),
[control specs](../../../run_data/final-four-20261001/frozen-v2/deployment.json).

The required repository audit passed **2,049 tests**, artifact, doctor,
current-campaign audit and compilation. The combined manager/driver/worker/
deployment suite separately passed 59 tests. Tests include delayed infrastructure,
partial dispatch, per-lane failure isolation, child GPU-mask clearing, actual
retained-raw validator compatibility and source/fork/runtime mutation rejection.
SG's real public-Objective analytic geometry/trial/state insertion and B's compiled
CPU path are locally checked. All five allocated qualification stages passed and their raw inventories reproduce
under the frozen validator.
These checks establish implementation evidence, not endpoint benefit or H100 transfer.
[Audit receipt](../../../run_data/final-four-20261001/verification-manager/audit.json).

The first staging transfer timed out before any scheduler submission. Its complete
N/B archives were hash-verified and copied into the new deployment; SG was staged
by rsync delta from N and final hashes verified. Both partial roots are preserved.
An observer-only post-transfer check initially supplied a string where Path was
required; correcting that checker left frozen source unchanged. Submission and
identity schemas are distinct and are now compared accordingly by the observer.
No failed GPU attempt, retry or additional GPU allocation arose from staging.

A **30-minute thread heartbeat**, `learn2design-final-four-lanes`, follows exact
identities, retains results and performs the declared paired/seed analysis at
terminal closure. It stays quiet while unchanged; SSH gaps affect observation
only. The scheduler and allocated drivers perform advancement independently.
The submitted N366 and all closed campaigns remain immutable.
