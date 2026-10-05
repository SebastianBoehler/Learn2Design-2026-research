# Active deadline-panel qualification and continuation

September 28, 2026. The user approved the bounded A100 campaign in this chat.
**Reduced schedule approved at 18:32 Berlin: recover/qualify R/U, then waves
1–4; omit wave 5.** See the [amendment](2026-09-28-deadline-reduced-schedule.md)
and `execution/reduced-schedule-authorization.json`. Original five-wave records
below remain historical; the amendment governs continuation.
This runbook records that scope; exact job IDs and live preflight receipts are
filled by the launching agent. Writing this document performed no remote action.
The earlier [proposal](2026-09-28-deadline-campaign.md) and frozen bundle retain
their preparation-time status; record authorization and deployment separately.

## Final closure — September 29

All 18 approved allocations completed 0:0 and are locally retained/validated.
Wave 4 ended at 12:06:04–21 Berlin. The frozen six-arm selector nominated **R**;
G1/G2 means S/N/C/R/U are .158801/.231076/.184166/.137055/.292714.
R minus S is −.021746 on those common cases. Separate three-case N/S means
are .155807/.242983; R's unmeasured G3 prevents a three-case comparison.
[Final report](2026-09-29-deadline-final-results.md) and
[complete raw/accounting summary](../../run_data/deadline-panel/proposed-20260928-1000/derived/final-summary.json).

All 18 retained-directory hashes match their validated receipts. All 48 source
archive members, frozen operational files and selector match their source records.
The local sorted-key plan is semantically identical to the archived plan.
Final exact-job snapshot `monitoring/20260929T101015.382351Z.json` has an empty
queue, all COMPLETED 0:0 accounting and a free launch lock. Total allocated elapsed
GPU time is **180,543 seconds**, peak concurrency three; every science start was
before the cutoff. `selection.json` is durable and nomination-only. The continuation heartbeat was deleted after complete retention. No further
campaign jobs are authorized. All historical stage observations below retain
their dates; final closure supersedes their running/awaiting descriptions.

## Authority and immutable identity

Campaign: **DEADLINE-PANEL-20260928**. Current authorized work comprises the
infrastructure smoke, five mechanics prefixes, twelve full science arms, scoped
monitoring, retention and the predeclared W selection for nomination only. Continue successful approved stages
without requesting fresh permission for each stage. Failures authorize retention
and diagnosis, not a replacement arm, changed method or expanded allocation.

- At most **three concurrent GPUs**, including infrastructure and mechanics.
- Current maximum **203,700 allocated GPU-seconds = 56 hours 35 minutes**: one
  5-minute infrastructure allocation, five 30-minute mechanics allocations and
  twelve 4h30 science allocations. Original 252,300-second receipt is preserved.
- Exact target: SSH alias `mlcloud-galvani`, cluster `galvani`, user `gfh527`,
  account `gehler`, partition `a100-galvani`, QOS `normal`.
- Local prepared root: `run_data/deadline-panel/proposed-20260928-1000`.
- Remote root: `/mnt/lustre/work/gehler/gfh527/learn2design/deadline-panel-20260928-1000`.
- [Final proposal receipt](../../run_data/deadline-panel/proposed-20260928-1000/proposal.json).
  Source: `ecf18801de6fdf56fea2e3689d7174c083f0851d97c0948b961ac81146b5688c`.
  Archive: `15d5f664efba74cca85240cc6ae15dcf6f65d9fc2df5da6df4435dd9681a7e34`.
- Frozen plan and per-task specifications/assignments live in that prepared
  root. Preserve them, its source ZIP and the superseded 0956 draft.

Root-owned operational records under the prepared root are:

- `authorization.json`: authorized flag, exact source, maximum concurrency 3,
  maximum allocation 252300 GPU-seconds.
- `uploaded.json`: verified source and exact remote root after upload/preflight.
- `execution/intents/<stage>.json`: durable stage intent and exact task keys.
- `execution/<key>-task.json`: immutable reconnectable controller task.
- `execution/<key>-outcome.json`: detached controller outcome.
- `execution/<key>.json`: validated or failed-retained local receipt.
- `execution/controls/<key>/`: registered science start-guard script, spec and
  original-identity receipt, preserving the frozen proposal and scientific source.
- `retained/<key>/`: raw allocation/controller/runtime files and worker outputs.

All 14 static guarded controls were uploaded and read back exactly; their
archive hash is `1e94b5d401ba96e1b2dd967b0717aa8dfe8feea1ef230b1862ea982dbf898e0d`.
The operations code and tests are frozen separately in `execution/ops-source.zip`
and `execution/ops-source-manifest.json`; preserve these working files until
retention closes. Scientific source remains unchanged. `execution/validation.json`
records 1,715 passing full-suite tests, 29 passing focused operations tests,
artifact/doctor/catalog checks and the frozen-source comparison.

These receipts identify exact jobs, retention and the next stage. Do not infer
a job ID from a task name or reconstruct an existing task as a new submission.
The [preflight receipt](../../run_data/deadline-panel/proposed-20260928-1000/preflight.json)
passed at **08:11 UTC / 10:11 Berlin**. The
[approved upload receipt](../../run_data/deadline-panel/proposed-20260928-1000/uploaded.json)
verified all 48 source files and the exact archive at **10:13:53 Berlin**.
Upload verification alone does not establish allocation or scientific completion.

H100 qualification requires separate authorization. This A100 approval does
not authorize Codabench changes, topology 428 scoring, storage cleanup, unrelated
resource inspection or arbitrary retries. Submission 213 stays unchanged.

## Stage sequence and IDs

Use the exact adapter stage names below; the frozen plan's waves are 1–5.

| Stage | Exact prepared task keys | Completion needed before advancing | Job IDs |
|---|---|---|---|
| `infra` | `infra-smoke` | [Validated retained receipt](../../run_data/deadline-panel/proposed-20260928-1000/execution/infra-smoke.json) | `2922473` completed 0:0 |
| `mechanics-a` | `mechanics-0`, `mechanics-1`, `mechanics-2` = S/N/C | All three completed and retained; prefixes and policy validated | S `2922475`; N `2922476`; C `2922477` |
| `mechanics-b` | `mechanics-3`, `mechanics-4` = R/U | Completed 0:0; recovered, retained and validated | R `2922542`; U `2922541` |
| `wave-1` | `arm-0` S G1a; `arm-1` N G1a; `arm-2` S G2a | Completed 22:41; all retained/validated | `2923169`, `2923168`, `2923170` |
| `wave-2` | `arm-3` N G2a; `arm-4` S G3a; `arm-5` N G3a | Completed Tue 02:49; all retained/validated | `2923576`, `2923575`, `2923577` |
| `wave-3` | `arm-6` C G1a; `arm-7` R G1a; `arm-8` U G1a | Completed Tue 07:00; retained/validated | `2924262`, `2924263`, `2924264` |
| `wave-4` | `arm-9` R G2a; `arm-10` U G2a; `arm-11` C G2a | Completed Tue 12:06:04–21; retained/validated; W = R | `2924464`, `2924463`, `2924462` |
| `wave-5` | Original repeat arms 12–14 | Omitted by approved amendment; do not submit | None |

The [first mechanics readback](../../run_data/deadline-panel/proposed-20260928-1000/first-mechanics-readback.json)
registers those three exact IDs. At 10:19 Berlin, S had passed its A100 40GB,
CUDA 13 and JAX x64 runtime probe; N/C runtime probes were not yet present.
This is startup evidence, not a completed mechanics or performance result.

Use a whole-stage completion barrier; never let a delayed preceding allocation
create a fourth simultaneous GPU. No short loss ranking stops or changes an arm.
The complete S/N panel after `wave-2` is an interim finding, not a reason
to cancel C/R/U. Actual starts replace the illustrative Monday-noon timetable.

`run-next(stage)` means one invocation of the bounded launch adapter, selecting
the next stage from the table only after reading existing intents and receipts:

```bash
.venv/bin/python -m lab.deadline_panel.launch \
  --prepared run_data/deadline-panel/proposed-20260928-1000 --stage infra
```

Replace `infra` with `mechanics-a`, `mechanics-b`, then `wave-1` through `wave-4`
in that order; do not fire off multiple adapter processes. The local lock and
barriers prevent overlapping stages. If an observer is interrupted, reinvoke
the same recorded stage to reconnect its tasks; inspect failures before advancing.
Never delete an intent, receipt or task to force a second submission.

After `wave-4`, use `select_challenger` from the frozen selection module with
all six retained arm-6 through arm-11 result/horizon records and the original
plan. Persist its output as immutable `selection.json`; verify if already present.
Selection supports nomination only. Do not invoke preparation's rendering branch,
render/upload arm 14, or launch wave 5 under the reduced schedule.

## Before the first release

Complete [ML Cloud preflight](../operations/mlcloud.md) on the exact authorized
target. Retain current cluster/user/account/partition/QOS, capacity and relevant
job-state evidence. Verify the proposed runtime exists and matches the declared
A100/CUDA/evaluator requirements; its path in `proposal.json` was unverified at
preparation. Run heavy imports and JAX probes only in scheduled allocations.

Transfer the exact archive, verify its archive hash and source manifest, and
preserve private campaign permissions. Use the existing versioned resilient
transport and held-submit/persist/verify/release controller. Every release needs
its durable exact identity and no-clobber nonce ledger. Do not use interactive
`sbatch`, submit a replacement after a transport timeout, or edit frozen code
to pass a runtime mismatch. Resolve ambiguous transport by inspecting/recovering
the same immutable task and nonce; do not call `sbatch` again for it.

## Mechanics admission: actual scoring and policy identity

All five mechanics tasks use declared G2: topology seed **2016296891**, optimizer
seed **928102**, nine source-power coordinates. Each requests a 600-second prefix
while the method sees the nominal 14,400-second schedule. For each task retain:

1. Exact controller identity, runtime probe and terminal Slurm state/exit code;
   successful `process.json` bound to the frozen source; verified retained files.
2. `scored-start.json` showing zero entry evaluations, nominal 14,400 seconds
   and requested stop 600. `horizon.json` must say `mechanics_prefix`, requested
   stop 600 and **actual scored time at least 600**. An exiting process or nominal
   budget field alone does not prove the prefix ran.
3. `result.json` execution `returned`, evidence `recorded`, and
   **`policy_execution.status == "as_declared"`**. A caught donor/index failure
   can leave a valid endpoint while executing another policy; it fails admission.
4. Reconstructed timely feasible prefix endpoint from retained Objective rows;
   planned topology/base and optimizer identity; finite correctly shaped screen
   and selected-start arrays. S/N start identity should agree. R/C/U must retain
   their intended refinement, exactly 1,536 evaluated points, and C/U survivor
   selection/state evidence. Their post-refinement starts need not equal S/N.
5. Actual warmup, initial refinement, persistence/finalization and memory behavior
   sufficient for a four-hour run within its 4h30 allocation. Record the existing
   source's warmup retry path if used. No new fallback or shorter science budget.

Optional diagnostic serialization failure remains separate from score validity;
inspect its missing information without relabeling a successful intended policy
as failed. Required method identity and scientific trace retention are not optional
diagnostics. Preserve any failed prefix and stop its dependent release.

## Full science, W barrier and cutoff

Each science arm must retain `process.json`, runtime/controller records, the
worker's result/horizon/trace/source ZIP, initial/refinement arrays and diagnostics.
Check requested stop and nominal budget 14,400; `kind == "full"`; actual scored
time at least 14,400; declared policy identity; and raw endpoint reconstruction.
The last admitted curve row normally precedes 14,400: do not require it to reach
the deadline or substitute a later auxiliary snapshot for the scored endpoint.

Retain and validate all six C/R/U arms 6–11 before selecting W. W is the lowest
equal-case mean; exact ties resolve **R, C, U**. Failed/missing cells block
selection; no surviving-case average or partial-prefix substitute. Original
final-wave controls remain historical, and arms 12–14 are omitted by amendment.

**Do not start new A100 science at or after September 29, 10:30 Europe/Berlin.**
The adapter checks new-stage dispatch time and requires the exact science
controls generated by [start_guard.py](../../lab/deadline_panel/start_guard.py).
Those registered batch scripts check actual allocation entry before invoking
the scientific worker. At/after 08:30 UTC they retain a failed `process.json` and
exit 78 before scientific execution. The guard is an execution-only amendment;
it preserves the original proposal, script/spec identities and scientific source.
Prepare each science key's control, then transfer and verify its exact amended
script/spec before release; arm 14 requires its rendered W assignment first:

```bash
.venv/bin/python -m lab.deadline_panel.start_guard \
  --prepared run_data/deadline-panel/proposed-20260928-1000 --key arm-0
```

Repeat only for the declared keys in the next wave. Existing controls are
validated without overwriting them. The staging CLI also prepares these controls;
use its `--keys` list for static arms 0–13 and retain verified upload receipts before
launching their waves. At the cutoff, record unstarted
trailing stages as skipped; keep running approved arms and finish retention.
Do not silently shorten a run, cherry-pick cases or issue broad cancellations.
Existing controller rules govern exact held-job rollback; cancelling a released
job requires applicable exact-job authority. Queue delay is not a new spend grant.

## Monitor, retain and close

The scoped heartbeat ID `deadline-panel-a100-continuation` ran every 15 minutes
and was deleted on September 29 after complete retention.
Its existence does not change the allocation cap, method schedule or barriers.
`monitoring/20260929T005510.167802Z.json` verifies wave 2 completed 0:0 at
02:49:21–31 Berlin and all six S/N full outcomes retained/validated.
`derived/sn-panel-summary.json` records S/N means .2429830186/.1558070711;
N minus S is −.0871759474. N wins G3 by .4060784946 but loses G1/G2 by
.0202695748/.1242810775. Without G3, N minus S is +.0722753262. This is a
three-case, single-seed A100 comparison; repeatability and H100 transfer are unverified.
All raw traces, source, endpoint reconstructions and declared policies pass.
`monitoring/20260929T055848.841013Z.json` verifies wave 3 completed 0:0 at
07:00:18–22 Berlin. SSH expired at 06:40; original transport failures are retained.
The user reauthenticated at 07:58 and the existing observer resumed downloads;
all three local receipts validated before the frozen wave-4 gate passed.
`derived/wave-3-summary.json` records C/R/U G1 .2055369474/.1926930864/.1806418347.
U leads the three on G1 but all lose to S; no two-case ranking or selection yet.
`monitoring/20260929T060209.495255Z.json` verifies the final approved wave running:
R G2 2924464 on cn214 started 08:01:37; U G2 2924463 on cn240 and C G2
2924462 on cn213 started 08:01:35. Allocation limits are 12:31:35–37 Berlin;
scored finish is expected around 12:06 if warmup resembles previous waves.
The live wave-4 observer holds the lock (exec session 59718); leave it running.
All nine earlier full arms and qualification are retained/validated. After wave 4,
retain/validate all six C/R/U and persist nomination-only W; never launch wave 5.
The user requested future whole-schedule cluster-side orchestration to avoid this
workstation SSH dependency. This frozen campaign implementation stays unchanged.
Recovery records are `execution/mechanics-{3,4}-recovery-{task,outcome}-20260928T1634Z.json`.
Their retained `recovery-provenance.json` explains the local canonical outcome
copy; original remote observer states and genuine recovery outputs are preserved.
`derived/overview-20260928T143456Z/` exports the earlier verified S/N/C losses.
ML Cloud's maintenance notice permits running jobs to finish while compute nodes
drain for kernel updates; it announced an 11:00 login reboot with no recovery ETA
(`monitoring/maintenance-notice-20260928.json`). Earlier transport/auth failures
remain preserved. Remote observer PIDs 461372/461375 are now absent, although
their saved states say `running`; see `monitoring/observer-liveness-20260928T101658Z.json`.
At user direction, verified stale local mechanics observer PID 97950 was stopped
with SIGTERM; its lock cleared. Recovery observers use the original exact jobs
and nonces and fresh observation IDs. Original remote observer states are preserved.
Local outcome aliases have explicit recovery provenance; no failed outcome is overwritten.
No replacement or cancellation was performed; wave 1 is the first science release.
The 10:48 Berlin snapshot confirms all three initial mechanics jobs completed
0:0 and retained; R/U are queued. S/N/C scored 600.470/600.329/602.145 seconds
with the nominal 14,400-second schedule. Their complete screens match, S/N
selected starts match, and C retained its 1,536-evaluation refinement with
32 survivors and moment age 12. All used the inherited screen-warm OOM retry;
the intended policies completed. This qualifies mechanics, not endpoint efficacy.
Exact completed accounting totals 136,513 GPU-seconds, recorded once per ID in
`monitoring/accounting/`; requested caps remain fixed and unused time cannot
fund additional arms.

Use the scoped snapshot command for compact progress and durable registrations:

```bash
.venv/bin/python -m lab.deadline_panel.snapshot \
  --prepared run_data/deadline-panel/proposed-20260928-1000
```

It reads only intended tasks, verifies their identities, queries only their
numeric IDs and writes `monitoring/<UTC timestamp>.json`. If `launch_lock_held`
is true, leave the existing observer running. Do not launch another stage.
After it exits, validated receipts determine the next stage; an interrupted
observer without a failed receipt can reconnect the same stage.

The user approved the reduced schedule and observer recovery at 18:32 Berlin.
Advance only waves 1–4, at most 203,700 allocated GPU-seconds including existing
work. Dispatch wave 1 before Monday 20:00; retain the Tuesday 10:30 actual-start
cutoff. Select W after all six C/R/U pass, for nomination only; omit wave 5.

Read only this campaign's registered cluster/user/job IDs and exact paths.
Recover an interrupted observer against the same immutable task. Fetch only
missing/unverified evidence; local matching receipts need no duplicate transfer.
Retain failed allocations as well as successes. Reconcile exact terminal
GPU-seconds once per allocation, including smokes, without charging repeated
observations again. Preserve every nonce, source bundle and raw directory.

Update `STATUS.md` with actual stage, exact registrations, validated coverage,
failures/skips, remaining authorized work and evidence links. Add/update the
campaign in `research_artifact/catalog/current_campaigns.json` with its frozen
source, authorization/deployment/retention pointers and current evidence scope;
do not replace old campaign verdicts. Run the focused catalog audit after edits.
Keep analysis and partial means separate from validated complete comparisons.

After all approved work is terminal and retained, report full paired means and
remaining uncertainty; no G1 second-seed repeat is included. Compare W/S/N only
on their common G1/G2 contexts. Preserve the
separate three-context N/S result. Stop the scoped heartbeat after closure;
completion does not authorize H100, a new A100 arm or an upload.

## Scoped heartbeat

The now-deleted heartbeat was updated at approval to follow this amended four-wave
schedule, its 203,700-second cap and nomination-only W selection. It advances
successful stages without further approval and remains quiet while unchanged.
Its original five-wave prompt is superseded by the saved automation and separate
authorization amendment. Preserve failures, exact IDs, frozen source, cutoff and
retention rules; no retries, H100, Codabench mutation, job cancellation or cleanup.
