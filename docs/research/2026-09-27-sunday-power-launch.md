# Sunday bounded-power campaign launch

Final execution state: all15 allocations terminal and retained; see the
[final raw review](2026-09-27-sunday-final-review.md). The timetable below is
historical; no jobs remain live. Fresh-chat authorization
and reviewed alternatives are in the [handoff](2026-09-27-sunday-launch-handoff.md).
The [preregistration](../../lab/sunday_power/preregistration.md) is frozen with
source; this launch record will append actual resource identities and decisions.

## Design and review

Two independent GPT-6 Astra/ultra specialists implemented/reviewed optical
constraints and optimization/state semantics. Root owns harness, preflight,
deployment and finalization. A adds H's bounded source-power move to S only at
ordinary due replacement slots. B uses a joint physical constraint model through
legal timed auxiliary derivatives. Both preserve S's positional mixed clocks,
parent/global evidence archive and ordinary population schedule.

CPU loop comparison confirms disabled intervention hooks match submitted mixed
S evaluated coordinates/ages through kick and selection; state tests cover
same-deme eligibility, due-only admission, both correction-clock groups and
parent preservation. Operator tests validate real analytic objective calls and
raw finite-difference/trial evidence. These do not establish GPU readiness.
Independent review found a malformed test assertion and one omitted prelaunch
test; both were corrected before freezing. Final prelaunch receipt:161passed.

The600s mechanics prefixes explicitly invoke diagnostics at/after300s on an
authentic feasible near-active parent, without live child insertion. Nominal
Objective budget remains14400 so schedules are not compressed. A cap100s,
Bcap120s include measured operator work; in-flight calls can overrun and reject
readiness. Actual trials are logged and original feasibility/loss is checked.

## Frozen identities and compute budget

- Experiment:`SUNDAY-POWER-001`.
- Source:`ffaf0930b9be31c43ecd73ebc80114e17f39d931e73c784b1472aff885b94438`.
- Archive:`c9d5f4e52bdfbcc08e3a4d483c439c80455a0f2d83410d79b1c74bcadb1f4f0d`.
- [Preparation/test manifest](../../run_data/sunday-power/prepared-ffaf0930b9be/).
- [Exact deployment](../../run_data/sunday-power/deployment.json).
- Remote:`/mnt/lustre/work/gehler/gfh527/learn2design/sunday-power-20260927-084910-ffaf0930`.
- SSH`mlcloud-galvani`; cluster`galvani`; user`gfh527`; account`gehler`;
  normal QOS on`a100-galvani`. One A100-PCIE-40GB per job.
- Eight full arms:32science GPU-hours. Four diagnostics:40scored GPU-minutes.
  All allocation limits sum to38h25m including setup/finalization and smoke.
  Four lanes, two serial full waves; no third wave or automatic retry.

Retained S controls are reused with exact bases, topology/optimizer/proposal seeds
and source-bound result identities. Repeats use the same seeds. No new controls,
topology428, Codabench mutation, cleanup, commit or push is authorized.

## Registered mechanics

|Key|Job|Case/method|Observed start Berlin|Observed state|
|---|---|---|---|---|
|infra-smoke|2919759|zero Objective|10:49:17|COMPLETED0:0 at10:49:18|
|mechanics-0|2919761|case2/A|10:50:06|RUNNING at10:50|
|mechanics-1|2919762|case3/A|10:50:09|RUNNING at10:50|
|mechanics-2|2919763|case2/B|10:50:13|RUNNING at10:50|
|mechanics-3|2919764|case3/B|10:50:16|RUNNING at10:50|

Every diagnostic depends on the completed infrastructure job via afterok. Full
arms are not registered until terminal mechanics and persisted raw validation
decide B readiness. No short-run loss selects the alternative. Actual full-job
starts and evening completion estimates will be recorded after scheduler readback.

The scored clocks began10:54:43.874–10:54:51.012, following Objective-supplied
warmups. The600s diagnostics therefore nominally end around11:04:44–11:04:51.

At10:55 the completed infrastructure job had aged out of `scontrol`. Attaching
a new afterok to that old ID risks Slurm's MinJobAge rejection. The scientific
archive and frozen deployed code remain unchanged. A separate local-only
[full dispatch driver](../../lab/sunday_dispatch.py) now checks durable terminal
mechanics/readiness receipts before submitting wave1 without an obsolete
scheduler dependency; wave2 depends on its exact freshly registered wave1 job.
Independent review accepted this narrow correction. Two additional driver tests
passed; [driver qualification](../../run_data/sunday-power/prepared-ffaf0930b9be/full-driver.json)
records its exact bytes separately from scientific source. The full launch gate
will bind these bytes, source/archive, frozen decision and all mechanics receipts.
The original frozen `deploy.py full` path is retained and will not be invoked.

Heartbeat`sunday-learn2design-campaign-retention` runs every30minutes in this chat,
quiet while unchanged. It only monitors registered IDs, retains success/failure
raw, reports meaningful events and analyzes evening endpoints; it cannot launch
or retry jobs. It pauses after terminal accounting and raw retention close the
campaign. Slurm owns job continuation.

## Mechanics decision and full dispatch

All four prefixes completed their600s measured horizons; A validated and B failed
readiness. [Measured outcomes and diagnosis](2026-09-27-sunday-mechanics.md).
At11:05:29 the source-bound decision selected eight A arms, before full scoring.
Both A initializer arrays equal retained S exactly. All four terminal mechanics
allocations and complete raw are retained, including B's failed final validation.

|Lane|First full arm / job|Second full arm / job|11:06:51 scheduler readback|
|---|---|---|---|
|0|A case0 /2919806|A repeat case2 /2919807|First RUNNING from11:05:47; second afterok2919806|
|1|A case1 /2919808|A repeat case3 /2919809|First RUNNING from11:05:53; second afterok2919808|
|2|A case2 /2919810|A repeat case0 /2919811|First FAILED1:0 at11:06:10; second CANCELLED dependency11:06:17|
|3|A case3 /2919812|A repeat case1 /2919813|First RUNNING from11:06:04; second afterok2919812|

[Full scheduler receipt](../../run_data/sunday-power/scheduler-full-20260927-090651.json)
verifies exact user/account, source-bound names/roots, resources, no-requeue,
first-wave empty dependencies and exact second-wave afterok identities. The
[launch gate](../../run_data/sunday-power/prepared-ffaf0930b9be/full-launch-gate.json)
binds scientific source/archive, decision, mechanics receipts and local driver.

Job2919810 received a nominal GPU allocation on galvani-cn205, but CUDA
initialization returned CUDA_ERROR_NO_DEVICE. The runtime gate rejected CPU
execution before constructing/scoring the Objective. Its raw directory is empty;
the stderr, controller failure and terminal accounting are retained. Its queued
dependent2919811 never started and was cancelled by Slurm's registered
kill-on-invalid-dependency policy. This is an infrastructure failure, not an A
optimization outcome. No automatic retry/requeue occurred.

The two exact unscored arms have a [prepared local replacement plan](../../run_data/sunday-power/replacement-plan/plan.json),
using the same source, full horizons, one serial replacement lane, maximum four
campaign lanes and exclusion of galvani-cn205. The user explicitly approved this
plan; the original unsubmitted plan is retained as historical preparation and
[separate authorization](../../run_data/sunday-power/replacement-plan/authorization.json)
binds its exact hash. Preserve the original attempts.

Arm0's observed scoring start was11:10:09.422. The three remaining first endpoints
are expected about15:10–15:20 and their repeats about19:15–19:40 if resources stay
available. Scheduler allocation ceilings run to15:40:47–15:41:04 for the first
wave; four hours of science is measured after logging. Dependent starts are
unknown in Slurm and estimates are not reservations. No horizon is shortened.

Evening analysis command:`.venv/bin/python -m lab.analysis.sunday_power --write`.
It revalidates complete science using the frozen source and writes only derived
summary JSON/Markdown. It reports pending/missing/failure separately and weights
repeats within case. Seventeen focused analysis tests passed. The analyzer preserves original and
replacement attempt histories, counts only the registered replacement endpoint
for each replaced logical arm, and does not claim complete panels while pending.

## Approved replacement lane and restored timetable

The unchanged source/archive and eight-A decision are copied into a separate
replacement root. The local-only [replacement driver](../../lab/sunday_replacement.py)
passed six focused tests plus independent scope/identity/dependency review. Its
[launch gate](../../run_data/sunday-power/replacement-plan/launch-gate.json) binds
approval, both original failure receipts, source/archive and driver bytes.

- Replacement arm2/case2: **2919839**, RUNNING from11:20:24 on galvani-cn219.
- Replacement arm6/repeat case0: **2919840**, PENDING afterok2919839.
- Both exclude galvani-cn205; one GPU, four CPUs,32GiB,04:35 allocation limit,
  no requeue. [Exact scheduler receipt](../../run_data/sunday-power/scheduler-restored-20260927-0921.json).
- Separate [deployment](../../run_data/sunday-power/replacement-plan/deployment.json)
  and usage reservation preserve original2919810/2919811 unchanged. This is the
  explicitly approved replacement pair; no further retry is authorized.
- The30minute heartbeat now covers all15 exact allocations. Replacement terminal
  retention uses `python -m lab.sunday_replacement_retention arm-2` or `arm-6`;
  original retention keeps its original command and directory.

All times below are September27 Europe/Berlin. Observed scored starts differ
from allocation starts because Objective-provided warmups precede logging.
The second wave starts only after its own predecessor succeeds and capacity
becomes available. Estimates assume comparable warmup and no material queue gap.

|Lane|First job / case|First scored start|First scored end|Second job / case|Second scored start estimate|Second scored end estimate|
|---|---|---|---|---|---|---|
|0|2919806 / A0|11:10:09 observed|15:10 expected|2919807 / A2 repeat|15:15–15:30|19:15–19:30|
|1|2919808 / A1|11:10:24 observed|15:10 expected|2919809 / A3 repeat|15:15–15:30|19:15–19:30|
|2 restored|2919839 / A2|11:24:54 observed|15:24:54 expected|2919840 / A0 repeat|15:30–15:45|19:30–19:45|
|3|2919812 / A3|11:10:36 observed|15:11 expected|2919813 / A1 repeat|15:15–15:30|19:15–19:30|

Plan for validated full-panel comparison around20:00, with20:00–22:00 as the
review/queue buffer. No scientific horizon is shortened to meet a clock target.
Each case has two A runs against its retained S control. Repeats reuse seeds;
they assess complete-policy variability, not generalization to fresh topologies.

Replacement retention/analysis qualification:38focused tests passed (6dispatch,
15retention,17analysis). Both real replacement ledger identities passed local
validation. [Verification receipt](../../run_data/sunday-power/replacement-plan/local-verification.json).
At11:22:56, replacement2919839 had no stderr and had not yet persisted its scored
start; its11:25 scoring start remains an estimate, not an observed time.

At11:25:25, the scoped heartbeat observed four RUNNING full arms and four
PENDING exact afterok dependents, with no new terminal result. Replacement
2919839 persisted its scored start at11:24:53.799; its nominal endpoint is
15:24:53.799. The original seven terminal allocations remain locally retained.
[Heartbeat and scored-origin receipt](../../run_data/sunday-power/monitoring/heartbeat-20260927-092525.json).

Latest checkpoint15:30: first wave completed; eleven allocations retained, four
repeats scoring. [First-wave results and current timetable](2026-09-27-sunday-power-results.md).
At19:24, repeats2919807/2919809/2919813 were COMPLETED0:0; all three have
been retained. Case1/2 repeats validated locally; case3 repeat has a1ULP
reconstruction discrepancy and remains provisional. Only2919840 remains RUNNING.
[Scoped scheduler receipt](../../run_data/sunday-power/monitoring/heartbeat-20260927-172456.json),
[repeat checkpoint](../../run_data/sunday-power/monitoring/second-wave-checkpoint-20260927-1728.json).

Final replacement2919840 completed0:0; case0 repeat loss0.215283 passed frozen
local validation. All15 allocations are retained. Both panels remain incomplete
under strict local validation because first case0/repeat case3 have exact
reconstruction discrepancies. Provisional eight-run mean0.208957 versus
S0.159086; keep S213. The completed retention heartbeat is stopped.
[Closure checkpoint](../../run_data/sunday-power/monitoring/final-checkpoint-20260927.json).
