# Round2 monitoring and measured visualizer handoff

User requested a NEW GPT-6 Astra task in this project and transfer of the existing
30-minute automation, plus continued experiment monitoring, candid top10 research
assessment, week planning, updated guide/docs and actual experiment 3D visuals.
This document supersedes earlier handoff snapshots. STATUS.md and raw evidence
remain authoritative. Created September6 about14:00CEST.

## Canonical checkout and worktree caveat

Canonical live research checkout: /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026.
Many current lab files, reports and run_data artifacts are uncommitted/ignored.
New task may have a clean worktree: READ canonical STATUS, this handoff, protocol,
source manifests and evidence using absolute paths. Do not assume these exist in
new worktree or reinterpret their absence as lost evidence. Use canonical frozen
archives for analysis; implement guide/visual changes in your worktree and copy
only necessary context files intentionally. Do not commit/push without request.
Keep files under300lines, surgical, no frameworks or synthetic live data.

## Immediate operational correction — highest priority

At13:56 only job2851456 is RUNNING (control arm). LaneA2851455 FAILED13:46:59,
435seconds=0.120833GPUh, zero scored evaluations. Its rank4 screening warmup
requested48.17GiB onA10040. Native public code caught this and recovered to
screen_chunk8 successfully. OUR harness worker.logged() matches any phase_log
message containing "failed", so it rejected the earlier recovered warmup message
at the first screening evaluation. Corpus transplants had succeeded. Our validator
has the same overbroad message check. This is our harness defect, not a negative
rank4 result. Fix locally in future-only source and test this exact recovery case.
Do not change frozen/running source. LaneB has the same risk when it reaches rank4
(~21:50), but control/rank14 can still produce valid rows. Explain options to user
once concrete, without silently cancelling/relaunching. Current authorization
covers original six-row matrix and monitoring/cleanup; no automatic retry policy.
Report: research_artifact/evidence/reports/exp092_lane_a_failure_2026-09-06.md.
Science+observer raw fetched/hash-verified; failure-file-hashes.json and
failure-accounting.txt retained under laneA localroot; failed remote root retained.
No whole matrix result can be claimed without successful replacement comparison.

## Current question and signal

The user's core intuition: explore different regions, preserve diversity, branch
from promising designs, reallocate effort as trajectories develop. Test complete
public recipes first; don't keep making tiny fixed Adam/reset variants.
EXP082 relay loses3/3fullpairs, mean delta+.482575; stop this configuration.
EXP088/089 shared-prefix branching: one win, one loss, no reliable advantage.
EXP090 fixed4 beats adaptive4 on both374/375: .559074 vs .574751 and
.444654 vs .596804. Actual replacements1/3; mean adaptive-minus-fixed+.083914.
This specific stagnation/replacement policy failed, not all adaptive search.
EXP091 local4 .444933 beats wide4 .829313 on376, delta+.384379. One pair only;
independent starts under the same20/60 archive resets do not establish universal
coverage effects. Full terminal reports and hash-validated raw in run_data.
All082/088/089/090/091 roots cleaned; do not inspect/relaunch them.

Only verified leaderboard result is submission48 Round1 .885837, rank31/43.
No verified Round2 top10 result, no complete public-recipe reproduction yet.
Single-topology .44 values are NOT comparable to hidden leaderboard means.
EXP092 should compare native rank4/rank14-associated recipes and submitted48
on377/378 at4h each;1h/2h/4h curves reveal whether extra runtime changes ranking.
Associated public repos are not hash-proven exact leaderboard ZIPs. A10040
results are proxies for official H10080. No reliable numeric top10 probability.

## Coming-week plan, conditional on evidence

Sep6-7: repair harness locally, recover comparison plan explicitly, validate native
reference rows and monitor original active lane. No silent resubmission.
Sep7-8: strongest complete reference versus at most one justified modification
on fresh matched topologies; if mixed, replicate rather than add mechanisms.
Promising hypothesis: preserve public recipe's diversity and informed corpus
starts, selectively deepen trajectories. Learned EBT/meta-controller is speculative
and not justified as a new training program this week. Validate baseline first.
Sep9 18CEST candidate freeze. Reserve40GPUh five untouched4h candidate/reference
pairs; do not tune on confirmation results. H100 transfer only if authorized/ready.
Sep10-12 confirm and package exact artifact; review-readySep12noon.
DeadlineSep13 13:59CEST last verifiedSep4, recheck official portal before upload.
No upload authorized. Old104GPUh ceiling retired; current two13h lanes explicitly
authorized, not indefinite dual-GPU operation. No promised top10 placement.

## Guide and measured live visualizer — implement while waiting

Entry docs/explainer/concept-lab/index.html; chapters and README, VISUALIZATIONS.md;
landscape-3d.js, landscape-renderer.js, landscape-model.js,
coordinate-geometry.js; Python export/schema in concept_lab/ and focusedtests.
Retain academic cumulative article and inline figures. Existing3D surfaces are
ANALYTIC TEACHING MODELS, never label them measured UIFO landscapes.
User wants actual physical topology + actual optimization path, branch/reset
progress and eventually shareable contribution to challenge. Build lean local
prototype with verified real artifacts, update explanations, browser-test mobile.

Crucial data limitation: EXP092 only saves batched losses/feasibility/time, first
population HASH, base hash and runtime. It does NOT persist full parameter vectors
or gradients per step. Its progress files only expose counts/time. Cannot infer
3D optimizer trajectories from hashes or loss curves. Inspect other historical
raw files for genuine vectors/sparse snapshots before choosing replay data. Show
available measured loss/time now; label missing path telemetry honestly. Do not
modify running experiments to add telemetry or spend new Objective evaluations.
Prepare future lightweight sampled vector/branch-ID/parent/reset telemetry as
separate opt-in experiment instrumentation, with measured overhead and reproducible
projection; never turn current comparable runs into instrumented variants midrun.

Separate physical graph G (fixed within an optimization) from parameter trajectory
z(t) and physical settings theta(t). A2D/PCA projection + measured loss asheight is
not the full landscape; gradients projected into3D are not reconstructible without
vectors. Explain projection variance/distortion, coordinate units, current versus
best feasible archive, and measured/inferred/schematic labels. Surface requires
additional objective samples on a fixed slice; don't invent it or evaluate it
without separate compute authorization. A local artifact-refresh visualizer is
fine; no live cluster credentials in browser, no polling inside objective loop.
Success: actual data provenance links, measured curves, replay where true vectors
exist, explicit current telemetry gaps, working responsive controls and updated
guide. No publication/push authorized yet.

## Monitoring contract snapshot (older statements overridden above)

Continue authorized EXP092 Learn2Design public-reference comparison in /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026. Begin make context and STATUS.md. Read docs/operations/mlcloud.md before cluster actions. Notify only meaningful new results, failures, completions or required input; remain quiet for healthy setup/running/pending. User explicitly authorized both13h one-GPU lanes after090/091finished. No automatic retry, cancellation, extension, new job, push or submission mutation.

Only EXP092 active. Exact Galvani gfh527/gehler, a100-galvani normal, oneA10040/fourCPU/32G per job. LaneA topology377 job2851455 started September6 13:39:44CEST, hardendSeptember7 02:39:44. LaneB topology378 job2851456 submitted/pending priority at13:41; scheduler estimated14:50:39, not guaranteed. Capture actual start/end when it runs. Each independently executes three14400-second native methods; failure stops only its own lane and preserves evidence. No cross-lane replacement or scientific adaptation. Orders377 rank4/control/rank14;378 control/rank14/rank4. Expected completion roughly12h plus setup after each actual start, hard13h. Controller observation timeout26h includes queue. 112 focused tests passed. Runtime probes/parent GPU-free/corpus gates pending at13:41.

Exact deployments:
A remote /mnt/lustre/work/gehler/gfh527/learn2design/exp092-top377-20260906-133831-52cb000f; local run_data/exp092/exp092-top377-20260906-133831-52cb000f; script821eb4d2b3403d974753ba2aa68dd522bf0d32603bcc23da99592116efc482fd.
B remote /mnt/lustre/work/gehler/gfh527/learn2design/exp092-top378-20260906-133902-52cb000f; local run_data/exp092/exp092-top378-20260906-133902-52cb000f; scriptc0411965a23659c051b35781206c4241e9e87c83384d0903e7cd548d55e89dee.
Shared source52cb000ff7339b2e5531d1ebff955a2b89076f7c059c5c30b5eb7e3327f28475. Local latest-377.json/latest-378.json contain archive hashes. Native public code/data frozen in source archives; lab/public_reference is execution harness. Do not modify deployed code. Rank4 Imbernoulli commit8a9fa0f41bc922d88beeb007c6ac232a26eb4651 with original dataset and canonicalindex; only compatibility patch maps private metadata reads to documented Objective API. Rank14 YesterdaysLemon f117bed969a483699c1cb21c8d5a1a8fe3bd3989 unchanged defaults. Control exact submission48 SHA25697e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8. Not hash-proven leaderboard ZIPs; A100 proxy not hidden H100 score reproduction. No scoring changes or learning from first row midmatrix.

Follow lab/public_reference/preregistration.md. Local zero-evaluation preparation showed both topologies absent from dataset and all11678 size3 donor keys covered (759 size4 donor keys absent, irrelevant to these size3 targets). Deployed probe verifies target-class coverage and absence before science. Worker records full batched Objective losses/feasibility/timestamps, first evaluated population hash, base identity, actual counts and60s progress. Native starts are not the unused16-proposal diagnostic fingerprint. Rank14 native safety stop is retained; validate actual scored time and report last evaluation. Use lab.public_reference.analysis.validate with exact source, raw method-result.json and runtime_probe.json; verify source first. Completed method validations and summary must match independently reconstructed results. Report1h/2h/4h checkpoints, per-method counts and paired deltas; no promotion from two development topologies. Do not emit duplicate notifications for already reported rows.

At successful terminal each exact lane: fetch all raw/probe/log/controller/observer/accounting files, verify remote/local SHA256 values and sourcearchive hash, identity/outcome summary hash and terminal accounting, confirm job absent from ownqueue. Then remove only its exact preregistered campaign root, preserving nonce tombstones, and record cleanup/evidence/accounting. Failures preserve root and durable partial rows, no replacement. Pending job has no logs yet; missing logs before start are expected. Shared-source files may evolve locally later, then use isolated frozen archive for analysis. Use absolute .venv/bin/python path without resolving symlink so numpy remains available.

CLOSED do not inspect/relaunch: EXP0902850668 completed13:37:37,11915s3.309722GPUh. Adaptive lost both374/375, mean delta+.08391350092843546; replacements1/3.35 files+source verified, root removed, terminal report exp090_terminal_2026-09-06.md. EXP0912850928 completed12:56:25,6013s1.670278GPUh;376local.444933 versuswide.829313,26files+source verified root removed. EXP082 completed relay0/3fullwins mean+.482575,39.9275GPUh,114files verified root removed. EXP088/089 closed onebranchwin/oneloss;086mixed;085Rshortnegative;085cancelled;084failedrootpreserved;083RunPoddeleted. All evidence in respective reports/run_data.

Keep STATUS/catalog/round2usage accurate (13h reservations each until terminalactual), no old104h ceiling. DeadlineSeptember13 13:59CEST recheck before upload; freezeSeptember9 18, reviewreadySeptember12noon. Protect40scienceGPUh untouched confirmation. Await six-row matrix to choose next plan, no new campaign authorized. Continue30min heartbeat through both lanes and final evidence cleanup; when finished no further actionable monitoring, delete heartbeat and notify final comparison.


Latest13:43CEST: BOTH jobs running. LaneB2851456 started13:41:44, hardendSeptember7 02:41:44; ignore earlier14:50queue estimate. LaneA runtime_probe and probe_process_gate fetched/hash-verified, zeroevaluations, correctsource, corpus absent, canonicalcoverage true. LaneB gate pending. Expected fullmatrix around02:00CEST with bothhardends02:39/02:41. User launch confirmation notified; quiet until substantive results/failure.
