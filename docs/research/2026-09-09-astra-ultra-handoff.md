# Handoff: Round2 research and overnight decision

From task `01a07d70-ef93-7d42-b42d-3327a23339e6`, September9,2026 CEST.
Successor: GPT-6 Astra, Ultra reasoning, saved project directly on `main`.
The user's explicit request is to continue in a new task, not this long task.

## Requested work and success checks

1. Read the root authority chain: STATUS.md; docs/submission.md and scoring.md;
   submissions/current/manifest.json; research_artifact/PAPER.md; catalog.
   PAPER's numeric narrative stops at EXP076; current STATUS/catalog supersede it.
2. Read `2026-09-09-thread-retrospective.md` beside this file. It covers only the
   predecessor task and distinguishes inherited historical evidence from new runs.
3. Perform a fresh retrospective across ALL experiments so far. Use catalog,
   frozen raw/source archives, and reports. Identify intentions, achieved signals,
   failed predictions, untested mechanisms, and what survives replication. Do not
   call a source-report review a fresh replay of every raw experiment.
4. Spend **10 actual wall-clock minutes** on new research after that retrospective.
   Record start/end clock times. Browse primary scientific sources for relevant
   state-of-the-art and unconventional approaches; connect each to the exact
   bottleneck, public Objective contract, available labels and cost. Ten minutes
   means useful research time, not a ten-minute sleep or estimated token duration.
5. Formulate the Round2 submission strategy FIRST, then choose an evidence-driven
   overnight schedule finishing around ThursdaySeptember10,09:00 CEST. Account
   for real current time, Slurm queue/setup and full horizons; don't force a9am
   estimate if arithmetic disagrees. Include lanes, comparisons, seeds, budgets,
   signal expected, gates and action after each outcome. Distinguish proposed,
   frozen, submitted, running, terminal and validated stages.
6. The latest request says plan the submission and schedule before overnight runs.
   Deliver the concrete plan in the new task before launch. Do not infer blanket
   authorization to launch arbitrary new variants from old failed experiments.
   Apply docs/operations/mlcloud.md to every exact future campaign; resolve any
   campaign approval against current user instructions, without redundant asks.
7. Own the transferred heartbeat and Friday readiness. Do not create a duplicate
   monitor. Stay quiet on routine unchanged states; report meaningful evidence,
   failures, required action and completed reviews.

## Latest user steering: maximize information per GPU-hour

Explicitly evaluate whether mechanism tests need only1h or2h, or much shorter
paired diagnostics, before reserving4h arms. Design staged stopping/promotion
criteria and meaningful contrasts; maximize independent informative data points,
not raw checkpoint count. Use historical1h/2h/4h trajectories to assess whether
short-horizon decisions predict final outcomes and where they fail.384 reversed
late; EXP101 early gains narrowed. Early losses can reject an implementation only
under a justified gate; an early win cannot establish the official4h benefit.
Compare equal total budgets including screening, training, setup and logging.
Separate cheap falsification, causal/state-fork measurements, fresh-topology
breadth and final full-horizon confirmation. Research multi-fidelity/racing and
finite-horizon allocation as candidates, not already validated solutions here.
The user wants fast iteration and the most useful signal, not four-hour runs by
habit. The new overnight schedule must explain each chosen horizon.

## User's latest performance objective

Top3 in Round2 is the primary ambition; top10 is the minimum target. The user
wants a lower mean feasible loss and an identifiable own contribution beating
the rank4-associated public reference. Do not dilute that objective into merely
beating our weak old submission. Also do not promise an unobserved rank.

We inspected a public reproduction associated with Round1 rank4, not verified
identical bytes of the ranked ZIP. Round1 displayed rank1/2/3/4 losses were
0.019674/0.070871/0.171413/0.179759. These are historical targets, not directly
predictive of Round2. User thought evaluation might not involve10 new topologies;
docs/submission.md and scoring.md explicitly say10 NEW hidden topologies per
monthly evaluation. Reverify the official current contract/deadline in research.
Development uses A10040GB; documented official evaluation is H10080GB,4h scored,
4h30 container cap. The last observed official deadline was September13,13:59 CEST.

No unmodified public submission fallback; no requirement to reinvent everything
or enlarge code for originality. Learn public principles, combine with supported
own ideas, attribute them, and demonstrate the incremental benefit against the
strong comparator. A small mathematical change can be meaningful if it works.
No Codabench upload/replacement authorization has been given.

## Scientific decision at handoff

EXP105 completed, and unchanged geometry FAILED its frozen breadth gate:

| Topology | Native | Geometry | Geometry minus native |
|---|---:|---:|---:|
|383|0.4100385954803435|0.3993400278010175|−0.010698567679325977|
|384|0.3996876376010788|0.42358004911112757|+0.023892411510048783|

Mean+0.006596921915361403; required both negative AND mean≤−0.02.
3832.61% better;3845.98% worse. Shared runtime, full candidate-pool identity,
selected16 membership/difference, own source and all four full endpoints validated.
384's slight1h/2h lead reversed at4h; explain that before inventing a new tweak.
This is development, not untouched confirmation. No automatic promotion/tuning.

EXP101377/379 both improved modestly but mean−0.00920849 FAILED−0.02.
Separate EXP104/102383 showed6.91% improvement with unresolved NumPy installation
hash mismatch; EXP105's shared-runtime replication found a smaller benefit.
EXP098 selection repeat1/2 and both historical signs reversed: closed.
EXP096 fixed LR lost2/2: retain decay. EXP099/100 physics-feature gates failed;
bounded scaling improved prediction, no downstream optimizer benefit tested.
EXP103 donor study is prepared, UNRUN. No learned action policy or PINN exists.
Public native beat our submitted method6/6 development cases; that gain is public.
The philosophical direction remains finite-horizon target hitting time / first
passage; full-state counterfactual labels are missing from current traces.

## Exact operations and pending closure

Canonical working checkout:
`/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026`.
Predecessor worktree:
`/Users/sebastianboehler/.codex/worktrees/e0bb/Learn2Design-2026`.
Both had the same HEAD before consolidation; remaining worktree research files
were byte-identical to canonical copies. Work is pushed to the PRIVATE research
remote main, not upstream artificial-scientist-lab. Do not publish private methods
as an upstream competition PR. Ignored raw/archive/corpus bytes stay local.

Read docs/operations/mlcloud.md before any cluster action. Authorized EXP105
closure only: cluster galvani, SSH mlcloud-galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal, one A100 per science allocation.

-383 science2861448, smoke2861447, completed17:28:56 CEST,29504 allocation seconds.
-384 science2861450, smoke2861449, completed17:29:52 CEST,29486 allocation seconds.
-Source cdbf7a33e6e7d2606640732a10ffdf5c684f9097dc424e2c4fe86040699e5027.
-Deployments `run_data/exp105/latest-383.json` and `latest-384.json` bind exact
  local/remote roots, archives and scripts; never reconstruct from guessed names.
-Last live owned-user queue was empty around17:40. No follow-up GPU run queued.
-Both terminal captures: `capture-20260909-1739-terminal`,45 files each.
-`run_data/exp105/completed-arms-20260909-1739-terminal.json` validates4 endpoints.
-`run_data/exp105/start-validation-20260909-1739-terminal.json` revalidates
  startup/source gates; its hardcoded progress prose is NOT terminal authority.
-`run_data/exp105/paired-endpoints-20260909-1739-terminal.json` applies final gate.
-Report `research_artifact/evidence/reports/exp105_paired_results_2026-09-09.md`.

PENDING: full controller/observer terminal closure, exact successful-root cleanup,
and once-only actual GPU debit/release of stale active reservations in
lab/round2_usage.json. No actual GPU jobs remain active. Preserve failures and
nonce tombstones. Source archives and raw must be retained/hash-verified before
cleanup. Do not delete local evidence or assume cleanup already happened.

Old EXP101/102/104 remote roots were already deleted: do not poll them again.
Regular capture.py fails on aged-out exact squeue IDs; terminal capture helper
`run_data/exp101/capture_terminal.py` uses successful exact sacct + owned queue
exclusion. Read helpers before use; old cleanup mains hardcode old deployments.
Create new exact105 adapters if needed. Frozen archives override changed checkout
validators. Existing105 local validators live in ignored run_data/exp105/.
`audit_local_evidence.py` exists in both identical research-note directories;
old helpers may reference the predecessor worktree absolute path. Keep it available.

## Budget, timeline and monitoring

Two sustained GPU lanes. Previous permission for temporary third/fourth lanes
was conditional and bounded; last high-load decision was three, then two. It is
not authority for four overnight lanes now. Protect40scienceGPUh confirmation and
12GPUh contingency. No candidate currently frozen or confirmed.

Reserved confirmation groups1000001–1000005; optimizer93101–93105 and proposal
93201–93205. Exclude them from development and donor retrieval. Read reservation
and four-worktree use audit in run_data/round2/ before any confirmation. Complete
zero-evaluation metadata, freeze candidate/comparator, validate target runtime,
and audit subsequent use before launch. Five4h+4h pairs on two lanes take24
science wallhours plus queue/setup. Recalculate feasibility honestly.

New overnight finish target: ThursdaySep10 around09:00, then review.
ThursdaySep10,20:00: interim readiness checkpoint.
FridaySep11,07:00: desired final science completion.
Friday08:00: validated package/report ready.
Friday08:00–09:00: user review/submission during Vienna layover, after06:00
Stuttgart departure. Thursday night can still be used; no extra jobs queued yet.
The user can approve upload then. Do not substitute an unconfirmed last-minute
variant for a validated candidate or describe the target as a guaranteed delivery.

Existing heartbeat id `complete-exp-082-e1-on-galvani`, every30min, name
`Round2 research and Friday readiness`. Parent paused it during consolidation;
parent will move and reactivate it on the new task after creation. Verify its
actual target/state before changing. Only one task should own this work.

## Consolidation validation

Full audit test pass attempt:728 passed and one stale generated graph failed.
Regenerated the graph from the current catalog; all5 graph tests then passed.
Artifact validator and lab.doctor both report valid; compileall passed.
No scientific implementation changed after these checks. Generated .coverage is
retained under ignored run_data/handoff-20260909/, not versioned. Historical raw
and source archives remain local/ignored; this is not a clean-clone raw-data backup.
