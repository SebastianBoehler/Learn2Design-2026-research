# Current Learn2Design status

## September22: saved context for the September23 results review

Start the next research task with
[the morning handoff](docs/research/2026-09-23-morning-handoff.md). It records
all eight already-submitted science arms, exact probe/dependency/source identities,
RELAX/EXCHANGE/SPG/MATURE hypotheses, expected diagnostics, native/fixed controls,
retrieval/validation/accounting steps and the four-persona redesign brief.
It distinguishes dated startup verification from a fresh job-status observation.
No fresh SSH, launch or monitoring action was performed for this checkpoint.

`research_artifact/evidence/overnight-20260922/manifest.json` binds exact copies
of the three frozen source bundles and receipt/identity/script records, previous
curves/results and raw verification summaries. Bulk arrays remain in ignored
local/remote run data; this Git checkpoint is not a full raw-data backup.
Push destination is the private research repository main, not organizer origin.


## September22: publication figure restyling

The two main paper figures now use tueplots0.2.4 sizing/typography and a
figures4papers-inspired palette, minimal axes and consistent line encodings.
The measured figure has two topology panels; first-hour detail and full-range
views remain separate companions. The conceptual figure replaces the checklist
with region discovery, local refinement, state feedback and feasible archive.
All curve data and scientific claims are unchanged. The four-page LaTeX draft,
PDF/SVG/300dpi PNG exports and static reader are regenerated together using
`technical_report/scripts/plot_current_results.py`; reproducible style and
continuation pointers are in `technical_report/README.md`.
This task made no cluster, scheduling, submission or monitoring changes.

## September22: static publication figures and updated four-page LaTeX draft

User rejected the laggy, ambiguous 3D reconstruction. The main reader at
`run_data/architecture-search/search-view-20260922/index.html` is now a static
SVG page with four-hour/first-hour curves, endpoint table, full-range view and
PDF/SVG/PNG/CSV exports. There is no JavaScript, WebGL or animation. Prior3D
artifacts are preserved under `archived-3d/`. A separately labeled analytic toy
landscape illustrates refinement and branching; it is not fitted to detector data.

`technical_report/main.tex` / `main.pdf` now present selected evidence through
September22: stateful constrained optimization, matched423/424 results, historical
reset motivation, geometric reasoning and the limits of meta-learning claims.
The prior draft/source/PDF is under `technical_report/history/pre-20260922-draft/`;
the immutable EXP076 research snapshot remains unchanged. New figure/table sources
and hashes are retained under `technical_report/figures/`. All8 curve endpoints
and export hashes validate;8 focused tests pass, including the four-page limit.
LaTeX builds directly; system make is blocked by the host Xcode licence (unchanged).
No cluster, submission, scheduling or cleanup actions were taken.

## September22: terrain explorer and optimizer trails reconstructed

The explorer now prominently distinguishes control-data coverage. Fixed + Adam
has a verified negative423 endpoint but its refinement coordinates were never
recorded; no final3D marker is fabricated. Its hash-verified initial proposal
coordinates can be toggled separately as orange dots, with recorded batch-end
timing, in the QN/BASIN projection. They do not alter that terrain. Native's
refinement coordinates are also absent. The table and banner state these limits.

The offline search view now reconstructs gradient-evaluated QN accepted states
and BASIN states by request/slot, breaking trails at every recorded restart or
replacement. Trajectories are decimated to180points per segment plus its best
feasible state. Terrain interpolates cell medians from150258/136453 finite
feasible post-screen evaluations on423/424; large unsupported gaps remain empty.
It is retrospective projected context, not the physical loss surface. Default
BASIN-region close-up uses the full-run best location; overview and QN regions
are selectable. Camera is cached per topology; time playback restyles only data,
without replacing map layout. Seven Python tests and JS camera/data-only playback
checks plus28 topology/view/time combinations pass. Browser/WebGL rendering is
still unverified after the earlier URL-policy block. Static terrain preview
is `run_data/architecture-search/search-view-20260922/terrain-preview.png`.
No new Objective evaluations, cluster changes, deletions or run launches.

## September22: full prior raw data verified; complete measured-search explorer

The QN/BASIN423/424 download finished at13:29:46UTC (21:29Shanghai).
All352 retained files /1565048475bytes pass hashes; zero missing files. Local
`run_data/architecture-search/complete-results-20260922/verification.json` reports
`all_raw_and_science_validated`. This closes the raw-data limitation; it does not
change prior endpoints, gates or compute accounting.

`run_data/architecture-search/search-view-20260922/index.html` now requires that
verification and all244 evaluation shards. Offline controls include topology,
time replay, 2D/3D measured-loss height, optional population-record links and
full/focused loss ranges. All post-screen records are shown; clouds sample at
most48 requested nonpadding points per shard. The export uses fixed per-topology
PCA bases from complete coverage, so projections differ from the partial preview.
`preview.png` and `replay.gif` show both topologies directly. PCA distances and
record links are not physical geometry, basin identification or individual-chain
paths. Four focused Python tests and28 trace-construction combinations pass;
static preview inspected. Browser rendering remains unverified after the earlier
local-file URL-policy block. No remote runs or frozen sources changed.

## September22,21:11Shanghai: fourth policy submitted as two overnight successors

MATURATION-SEARCH-004 is fully submitted. MATURE423 science2906444 waits for
smoke2906436, which waits for exact RELAX424 science2906320. MATURE424 science
2906492 waits for smoke2906446, which waits for exact EXCHANGE423 science2906325.
Each dependency is afterok; both new science arms are independent successors,
not serially chained. Each receives14400 scored seconds. Expected04:30-04:45 to
08:30-08:45 Shanghai September23, conditional on predecessor success and queues.
This completes the user's explicitly approved two-arm extension. Existing three
lanes remain unchanged; no heartbeat or further automatic experiments.

Source9a5633c52a0ef0fe198fc87b47064b233c0aa8ebd39ac438039dbfbed40daead;
362 policy/replay/integration/controller tests passed. MATURE continues parents
beside onehour-maturing trials, with two lottery-protected children. Final
validation requires birth and admission activation, independently of endpoint
value. Whole-policy development comparison on reused native/fixed423/424 controls.

`run_data/maturation-search/deployment.json` matches immutable
`prepared-9a5633c52a0e/dispatched.json`; exact identities/scripts retained per job.
DispatchPID21526 completed; never rerun dispatch. `timetable.json` binds the two
successor chains; live source/script/accounting/dependency readback passed in
`run_data/maturation-search/dispatch-verification.json`. EarlierPID20642/sourcee739 was rejected before any remote action
because final test edits landed after freeze; preserve the unlaunched evidence.
No GPU attempt was cancelled or repeated. Source manifests for existing two
campaigns remain unchanged. No competition submission or cleanup change.

The existing raw transferPID11675 remains active. Last retained checkpoint
13:05:28UTC reports1125337207/1565048475bytes verified (71.9percent); no final
all-raw verification yet. Do not duplicate or replace the active transfer.

Offline view:`run_data/architecture-search/search-view-20260922/index.html`, with
inline preview`preview.png`, covers old QN/BASIN423/424. Complete loss histories
against native/fixed controls; sampled point clouds reflect explicitly partial
BASIN shard coverage at export. Projection and record connections do not identify
individual-chain paths, optical distances, basins or an unvisited loss surface.
Data/cutoff tests and JavaScript syntax pass; static preview visually inspected.
Interactive browser verification was blocked by local-file URL policy.

## September22,20:30Shanghai: all three lanes running; all six arms submitted

Exact live observations verify Galvani/gfh527/gehler job, source and script
identities. LANDSCAPE-SEARCH-002 source40f8e534 (321tests) and
PROJECTED-SEARCH-003 sourcecb1904c5 (360tests) remain frozen. No duplicate dispatch.

| Lane | Active four-hour arm | Queued four-hour arm | Scored start, Shanghai |
|---|---|---|---|
| RELAX |423 /2906302|424 /2906320|Sep22 20:22:35|
| EXCHANGE |424 /2906318|423 /2906325|Sep22 20:24:23|
| SPG |423 /2906323|424 /2906326|Sep22 20:26:51|

All three initial zero-evaluation GPU smokes completed0:0. All three policies passed native-matched
initialization validation and are emitting optimizer step events. Follow-up smoke jobs
2906319/2906322/2906324 depend on successful predecessor science; each following
science job depends on its own smoke. These exact dependencies were read back.
First scored endpoints nominally00:22-00:27 Sep23; whole schedule approximately
04:30-04:45 Shanghai, subject to successful predecessors, setup and queue delays.
All jobs are already submitted. Never rerun dispatch or alter frozen sources.
No heartbeat or automatic expansion. Competition submissions remain unchanged.

Receipts: `run_data/landscape-search/deployment.json`,
`run_data/projected-search/deployment.json`; combined exact job schedule and
observation references: `run_data/landscape-search/three-lane-schedule.json`.
Both dispatch processes completed. Native423/424 controls are reused.

The existing raw download PID/process group11675 was RESUMED at12:23:32UTC after
source uploads. `run_data/landscape-search/temporary-download-pause.json` has
resume_required=false. Exact process verified active and retained verified bytes
advanced to945210129/1565048475 at12:26:42UTC. Do not duplicate this transfer.
Full prior raw/accounting closure remains pending; expert review and this new
schedule were explicitly authorized before bulk retention completed.

## September22,20:06Shanghai: two redesigned policies frozen; dispatch in progress

User superseded the earlier all-raw review wait and explicitly approved four
new4h arms on two lanes, reusing423/424 native controls. Four independent reviews
are complete: physics, ML, systems, mathematics. Synthesis:
`docs/research/2026-09-22-landscape-search.md`. Selected RELAX post-refinement basin
transitions and EXCHANGE persistent hot/cold RMS gradient search. Detailed frozen
protocol in `lab/landscape_search/preregistration.md`. No heartbeat or expansion.

321focused algorithm, replay, integration and controller tests passed; independent
scientific/control-plane review found no remaining blocker. New source
40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808.
Dispatch ownerPID16132 runs `python -m lab.landscape_search.deploy`; verify exact
PID and receipt before any continuation. NEVER start a duplicate deployment.
`run_data/landscape-search/dispatch.log`, `preparation.json` and eventual
`deployment.json`/`prepared-40f8e534af95/dispatched.json` record exact jobs.
First0/2 independent;1after0,3after2, each with own zero-evaluation smoke.

Existing raw transferPID11675 remains active with no tooling changes. Previous
four curves/non-evaluation evidence validate; full retained-array closure and
accounting remain pending. Earlier all-raw review gates below are superseded,
not a reason to block this approved new schedule. Frozen old outcomes unchanged.

## September22,19:45Shanghai: user opens expert review before bulk retention

User now explicitly requests starting the four expert reviews immediately while
remaining raw arrays download; this supersedes the earlier all-raw review gate
below. No transfer tooling changes or duplicate download are needed. PID11675
was verified active. Total inventory is1,565,048,475bytes, of which
1,515,775,236bytes are per-evaluation arrays. Full raw/science closure remains
separate and pending; the existing verifier must retain its strict closure test.

All four arms' non-evaluation inventory files now hash-verify locally. Complete
curves reproduce all endpoints; QN event checks and both BASIN replacement-state
replays pass. Evidence: `run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`.
QN loses both cases; BASIN423 wins by0.024422 and BASIN424 loses by0.009256.
The four personas may design from this evidence with explicit bulk-validation
limits. Prepare two concrete policies on two matched existing-control cases;
user now explicitly approved the same four-run schedule (two algorithms x423/424,
14400 scored seconds each, two GPU lanes). Authorization is retained at
`run_data/landscape-search/authorization.json`; no new jobs submitted yet.

## September22,19:29Shanghai: both follow-ups complete; full retention before reviews

After user reauthentication, immutable identity observations confirm both science
jobs COMPLETED0:0: QN4242905024 loss0.415228448498193; BASIN4232905026
loss0.3322609332841121. These are remote-reported endpoints until full local
validation. Sources/scripts verified by receipt-bound observers; observations
`architecture-repair/observation-20260922-111818.json` and
`architecture-basin-repair/observation-20260922-112022.json` under run_data.

User explicitly chose every raw array before any of the four expert reviews.
No personas have started. The requested synthesis is two redesigned policies
on two common existing-control topologies; no new GPU launch is authorized here.

All four science/controller inventories total1565048475bytes. QN423 already
passes full local raw/science validation. Other arms remain incomplete. Transfer
was consolidated after confirming rsync sometimes waited for SSH closure even
when every requested file had arrived. Exact old LOCAL process trees were stopped
with their existing files preserved; cluster jobs/data were untouched. Receipt:
`run_data/architecture-search/complete-results-20260922/local-transfer-consolidation.json`.

Current single transfer ownerPID11675 runs `retain-all-results.py`; do not start
another while that PID/command is alive. It streams bounded batches with lossless
XZ compression and per-file SHA checks, preserving complete files and partial
compressed-file offsets between retries. PID10728 was superseded after adding
within-file resumption; the interrupted-transfer byte-exact test passed.
Read `complete-results-20260922/transfer-progress.json` and `transfer.log` under
`run_data/architecture-search/` for live progress. Old first-results continuation
PID76133 is intentionally stopped, so its progress file is historical. Once all
files match, the worker invokes `verify-complete-results.py`; only status
`all_raw_and_science_validated` / `review_gate_open=true` in
`complete-results-20260922/verification.json` opens the four-persona review.
No heartbeat or remote cleanup. Final accounting closure still pending.

## September22,19:18Shanghai: retrieval blocked on SSH; all-raw review gate explicit

User requested completed QN4242905024/BASIN4232905026 retrieval, followed by four
independent expert reviews and two redesigned approaches. In clarification the
user explicitly chose to WAIT FOR EVERY RAW ARRAY before starting reviews.
Do not start agents from summaries while bulk retention is incomplete.

Current connection has no authenticated shared master. Both receipt-bound
observers and new second-arm inventory timed out; a bounded small exact-job
sacct check then returned255, Permission denied (keyboard-interactive).
Therefore new terminal states/endpoints are not yet confirmed. Reauthentication
requested with `ssh -M -o ControlPersist=12h -N mlcloud-galvani` left open.
Evidence: `run_data/architecture-search/second-results-20260922/access-check.json`.

QN423's84files384379854bytes are now fully retained and its complete local
validator passes, including all evaluation shards. BASIN424 bulk remains partial.
Original resumable transfer ownerPID76133 must be checked before another worker
is started. New `retain-second-results.py` inventory attempt exited on timeout;
no second transfer remains active from that attempt. Review/schema helpers are
local only; no agents, new GPU runs, cancellations or heartbeat were started.
See second-results `current-retention-status.json` and first-results
`comparison.json`/`continuation-progress.json` for exact transfer state.

## Pending user-requested review: wait for the complete current results

After QN4242905024 and BASIN4232905026 finish and all four effective arms'
results are retrieved and verified, repeat the four-persona design review:
physics/GW PhD perspective, machine-learning expert, GPU/kernel expert, and a
theoretical mathematician with geometry/number-theory expertise and a focus on
high-dimensional nonconvex optimization, curvature, conditioning, saddle points,
boundaries and coordinate transformations.
Use full curves, topology-dependent effects, lineage/mechanism evidence, runtime
costs and prior failed approaches to propose two new complete algorithms with
attribution tests. User explicitly requested waiting for those data; do not
spawn the review early. Provisional ideas only:
`docs/research/2026-09-22-postcurve-redesign.md`. No additional experiment launch
or heartbeat is implied. Existing raw-retention worker remains independent;
check its exact PID/progress before any new transfer.

## September22,15:50Shanghai: first architecture endpoints retained; both second arms running

QN4232905022 and BASIN4242905016 completed0:0. Their full curve/result/event
files are locally hash-verified and four-hour feasible endpoints reconstruct:
QN4230.667314619467719 vs native0.3566827047954641 (delta+0.31063191467225487);
BASIN4240.16093057424965104 vs native0.15167487074229605 (delta+0.009255703507354995).
QN activated2511iterations/18833curvature updates/266restart events but its best
was reached at21.73min and then plateaued. BASIN424 was better at30/50/60min
(deltas-0.051959/-0.071069/-0.063404), worse at2h/4h. Its early lead precedes
the first scout replacement at61.86min; replacement causality is unproven.

Both follow-ups started automatically and were verifiedRUNNING, oneA100 each:
- BASIN4232905026 scoring14:48:44→18:48:44Shanghai.
- QN4242905024 scoring15:06:47→19:06:47Shanghai.
No new runs, cancellation, source changes or heartbeat. Old blocked/cancelled
allocations remain excluded from the effective schedule.

Raw retention is still IN PROGRESS, not complete: inventories total173files,
778269514bytes including controller records/logs. Local resumable workerPID76133
serializes bounded transfers after the initial transfers; do not duplicate it.
Check `run_data/architecture-search/first-results-20260922/continuation-progress.json`
and exact PID before restarting. Full array/mechanism replay and final accounting
closure remain pending; current summary validation is not full raw closure.
Evidence: campaign observations20260922-073447/073755/073743; local
`run_data/architecture-search/first-results-20260922/comparison.json` and
`loss-curve-comparison.json`. The latter reconstructs12 recent candidate/native
comparisons at20/30/50/60/120/240min, with a plot and complete table. This is
retrospective development evidence from prefixes of full4h schedules.

## September22,11:12Shanghai: effective two-lane schedule fully submitted and verified

Two new research GPUs are RUNNING concurrently: QN4232905022 and BASIN4242905016,
oneA100 each. Existing U4202904809 is the explicitly approved temporarythirdGPU
until approximately11:57:09Shanghai. Both new optimizers passed initialization;
QN has real accepted L-BFGS line searches/curvature updates, BASIN its full exact
native pool and16chain start. No full-endpoint performance claims yet.

Effective four-arm schedule (all timesSeptember22,Asia/Shanghai):
- LaneA QN4232905022 scoring11:02:01→15:02:01, then QN4242905024,
  approximately15:10→19:10 aftersmoke2905023.
- LaneB BASIN4242905016 scoring10:43:50→14:43:50, then repairedBASIN4232905026,
  approximately14:50→18:50 aftersmoke2905025.
Follow-up estimates depend on setup/queueing; each scores the full14400seconds.
BASIN423replacement264tests passed; source
372a0ed7c47c71a30957282909f40a01123ef5391e60cc127c09e4f795114d06.
User explicitly approved cancelling/replacing oldpending2905017/2905018; both
were verifiedCANCELLEDwithzeroelapsed/no scoring before replacement submission.
Replacement dependencies read back exactly2905016→2905025→2905026. No heartbeat.
No further launch, replacement or expansion implied. Do not resubmit.

Authoritative consolidated receipt: `run_data/architecture-search/effective-schedule.json`.
Each arm has its own frozen source and validator: originalBASIN424 uses exact
initialization matching; QNpair and repairedBASIN423 use the reviewed bounded
scalar rule with exactallotherstate/rankings. Validate each before applying the
original four-arm comparison. Never include failedoriginalQN4232905012 as an
endpoint. OriginaldeadQNfollowers2905013/2905014 stay dependency-blockedwithout
allocation and are not part of the remaining effective timetable.

All failedoriginalQN423 raw files are locally hash-verified (6files,4032596bytes).
Previous423/424 native/fixed full raw controls also validate locally. Final
controller/accounting closures remain separate from science validation.
Evidence: `run_data/architecture-repair/startup-check.json`,
`two-lanes-plus-u420.txt`, `run_data/architecture-basin-repair/dispatch-verification.json`.

## September22: two research lanes active; approved BASIN423 replacement dispatching

QN repair source `762df82b5aa1eae962abb78a2729ee0b01b43bcad562dff7014adf5addeb311f` is dispatched and active.
Science2905022(QN423) started scoring11:02:01.468; full initialization guard passed
at122.713s, this time all scalar outputs also match native exactly. Eight-chain
L-BFGS activated with accepted line searches and curvature pairs on all8chains;
subsequentiterations/restart recorded.235focusedtests passed beforefreeze.
QN4242905024 is pending after smoke2905023, itself after QN423success;
smoke2905021 completed0:0. QN423 endpoint15:02:01, QN424 roughly19:10 subject
to setup/queueing. Receipt `run_data/architecture-repair/deployment.json`;
activation `run_data/architecture-repair/startup-check.json`. Never resubmit.

Original BASIN4242905016 continues, endpoint14:43:50; original BASIN4232905018
remains queued behind smoke2905017 and BASIN424. Existing U4202904809 is the
user-authorized temporary third lane, expectedendpoint11:57:09.

IMPORTANT: separately prepared BASIN423 numerical-guard repair source
`372a0ed7c47c71a30957282909f40a01123ef5391e60cc127c09e4f795114d06` has264focusedtests passed and is now being dispatched after approval.
User approved cancellation/replacement of exact pending Galvani/gfh527/gehler
2905017 and2905018. Both now confirmedCANCELLEDwithzeroelapsed andno scored
start. Exact authorization/readback are retained under the replacement run_data
directory. DispatchPID60689 now submits the same frozen replacement; never
duplicate that process. Prepared
receipt `run_data/architecture-basin-repair/preparation.json`; the replacement
keeps one4h BASIN423 arm after original BASIN424, no added scientific arm.
Its deployment refuses unless oldpendingjobs bothCANCELLEDwithoutscoring.
No heartbeat. Original frozen sources/outcomes unchanged.

Failed original QN423 fullraw retained locally:6files4032596bytes, allhashes
verified at11:03:03 under `run_data/architecture-search/failed423-retained/`;
transferPID60127 complete. Actualfailedscreen passed the prospective repaired
numericguard, with exactfullmeritranks. Originalattempt remainsfailed, notrescored.
Failedallocation327s recorded in exactaccounting; aggregatecampaignaccounting
closure remains for terminal. DeadoriginalQNfollowups2905013/2905014 remain
blockedwithoutallocation; do not confuse them with active repairedQN jobs.

## September22,10:53Shanghai: QN initialization guard failed; basin lane healthy

Original QN423 job2905012 failed1:0 at10:44:55 after327allocation seconds,
before QN search. Exact candidates/fingerprints/feasibility/selectedstarts match,
but17screen losses differ by<=3.552713678800501e-15 andone merit by
1.1368683772161603e-13. Both default/stable full merit rankings match.
Original blocked followers2905013/2905014 remain unchanged, with no GPU allocation.
BASIN424 job2905016 passed exact full initial-pool guard at109.982scoredseconds
and is running; its original BASIN423 follow-up2905018 remains queued.
Separate future-only QN validation repair is being prepared under
`lab/architecture_repair/`, retaining original source/results. Only losses/merits
may differ by<=1e-12 abs, rtol0; all points/selections/rankings/identities exact.
No optimizer change or added topology/full-arm variant. Original QN timetable
is superseded; basin endpoint remains14:43:50Shanghai.
Evidence `run_data/architecture-search/observation-20260922-025302.json`,
`initialization-difference.json`, hash-verified `failed423-values.npz`,
`lab/architecture_repair/numerical-audit.json`. No heartbeat.

## September22,10:41Shanghai: both architecture lanes running; two follow-ups queued

ARCHITECTURE-SEARCH-001 source
`c4d324090655b064c9ffc02b3235887fa17db094dbbb526a7fa1233075b5af23`.
User approved two algorithms on two reused topologies: QN423→QN424 and
BASIN424→BASIN423, each arm14400 scored seconds. Latest instruction explicitly
allows existing U420 as a temporary third lane; BOTH new lanes eligible now.
Native423/424 full raw controls verified.201 focused tests passed before freeze.
All eight allocations submitted under the same frozen deployment. Original
upload returned a close timeout after all bytes arrived; remote archive hash
matched and same-identity transport recoveryPID57677 finished dispatch.
Science2905012(QN423) and2905016(BASIN424) RUNNING since10:39:28/10:40:10;
smokes2905010/2905015 COMPLETED0:0. Science2905014(QN424) and2905018(BASIN423)
PENDING after own smokes2905013/2905017, themselves after corresponding first
science success. Full identities/scripts/dependencies read back; both science
pre-evaluation rows match native bases/seeds and have zero entry evaluations.
Scoring clocks started10:42:50.128(QN423) and10:43:50.110(BASIN424)Shanghai,
zero entry evaluations. Expected endpoints14:42:50/14:43:50; second arms around
18:50–19:00 subject to setup/queueing. Exact initial-pool guards still being
observed. Receipt and evidence:
`run_data/architecture-search/deployment.json`, `prepared-c4d324090655/dispatched.json`
and `observation-20260922-024410.json`. Do not resubmit.
No heartbeat, automatic expansion, retry or competition submission change.
Schedule-level allocation estimate18h40GPU; no standing cumulative GPU cap.
Design: `docs/research/2026-09-22-architecture-search.md`; exact algorithm,
validation and decision contract `lab/architecture_search/preregistration.md`.
No experimental endpoint or performance benefit claimed yet.

## September22: authorization is per experiment or schedule

User clarified that there is no standing cumulative GPU-hour cap. Approval covers
the particular experiment or schedule, including its runs, duration and concurrency.
GPU-hour totals are estimates/accounting for that scope, not a remaining allowance
or a reason to request a separate cap increase. Ask only when the proposed work
extends beyond the approved experiment/schedule. This does not authorize additional
unspecified runs. Existing scheduler walltimes and frozen campaign sources remain
unchanged. Earlier 40/44/47-hour budget wording is historical and superseded by
this clarification for future authorization decisions.

## September22,09:47Shanghai: 424 pair complete; fixed loses, panel harm gate fails

Native424 job2903323 completed0:0 at08:33:44, loss0.15167487074229605.
Fixed424 job2903325 completed0:0 at09:46:24, loss0.18724516197452132;
U-minus-N=+0.03557029123222527. All8192 proposals activated in857.554s;
full4h budgets complete, exact-source remote curves independently reconstructed.
Native424 full raw/arrays/curve locally validate. Both424 full local curves are now hash-verified with reconstructed endpoints.
Transfer PID50283 finished at10:00:28Shanghai. All four423/424 arms now pass
complete local raw/array/curve verification, including U424; see
`run_data/fixed-replication/retained-20260922/local-verification.json`.
Final controller/accounting closure remains pending.

Prospective423/424 panel: deltas-0.5631926661 and+0.0355702912, equal-topology
mean-0.2638111874. Mean criterion passes but424 exceeds the frozen+0.02 harm
bound: gate for proposing a larger panel fails. No promotion/generalization/rank
claim. Earlier419/421 slight losses remain a separate cohort. Existing U420
job2904809 verified RUNNING09:47 with full proposal/handoff and selected-start
files present; frozen initial-pool guard reached before Adam. Endpoint due11:57:09.
No new experiments or heartbeat. Schedule authorization remains per experiment,
not a cumulative GPU-hour cap. Evidence: `run_data/morning424-20260922/paired-summary.json`,
`run_data/native424-20260922/local-verification.json` and exact observation
`run_data/fixed-replication/prepared-bc84f727f840/observation-20260922-014642.json`.

## September22,07:58Shanghai: U420 scoring; three lanes active

User approved one extra four-hour fixed-proposal+Adam arm and combined47GPU-hour
cap. FIXED-EXISTING-003 sourcefd4e211b16d20e64f556b5b442fac00741147c40aad38a0ab89d0dd0bfacf640
reuses fully validated native420 loss0.32627878654238446, matching all seeds,
base/forks and initial1024-point pool.145 focused source/control tests pass.
Live exact predecessor budget41.860277778h plus new4h40 hard reservation gives
46.526944444h maximum. Existing424 jobs unchanged; third lane authorized only
for this arm. Science2904809 RUNNING since07:52:34; smoke2904808 COMPLETED0:0.
Full frozen source/script/job identities verified; scored start07:57:08.993Shanghai,
zero entry evaluations, native base/forks/source and A100 runtime checks pass.
Expected full4h endpoint11:57:09. Warmup memory error recovered as in native420.
Initial1024pool guard remains enforced; full activation/endpoint validation pending.
Dispatch complete via same-identity transport recoveryPID44079; never rerun.
Heartbeat remains paused. Both424 jobs verified RUNNING at07:52.

Completed-evidence raw transferPID39943 finished07:43Shanghai. Both inventories
locally hash-verified; all seven native/fixed arms validate completely including
full pools/curves. DE420 still has tiny strict arithmetic replay differences
(maxabs3.55e-15 first mismatch); preserve original frozen validator and outcome.
No final controller/accounting closure claimed.424 live artifacts await terminal.
Evidence: run_data/{proposal-followup,fixed-replication}/retained-20260922/local-verification.json.

## September22,07:14Shanghai: large423 win, small421 loss; raw transfer active

Overnight full4h losses:421 U0.1467351035 versus N0.1404546309, delta+0.0062804726;
423 U-0.2065099613 versus N0.3566827048, delta-0.5631926661. All four succeeded;
full downloaded curves locally hash-verified and exact-cutoff endpoints reconstructed.
423 fixed was behind at1h, ahead at2h, negative by2h06m19s. This is one large
new-case win, not a generalization/promotion/rank claim. Original419/421 both lost
slightly; keep cohorts separate. Full first evaluation:
`docs/research/2026-09-22-overnight-first-results.md`.

Original campaign all13jobs terminal0:0 (DE422scientifically skipped); successor
2903320completed0:0 at05:41:09. Both424jobs RUNNING: native2903323 endpoint due
08:33:33; fixed2903325 due09:46:14. These derive from actual scored starts.
No failures/new launches/schedule changes; heartbeat remains PAUSED per user.

Resumable raw retention PID39943, `run_data/overnight-20260922/pull-completed.py`.
Check exactPID and `progress.json` before restarting.284files255589146bytes in
current completed-evidence inventories;137813733bytes reused from prior retention,
about117.8MBnew transfer. Small metadata and four overnight full curves verified;
bulk arrays/full pool checks still transferring. Live424 mutable artifacts excluded
until terminal. DE420 strict local arithmetic replay limitation remains unchanged.
No final raw/controller/accounting closure claimed yet.

## September22,01:20Shanghai: fixed421 finished; native comparison running

Exact jobs2902214 and2903320 are RUNNING. Fixed421 completed its full4h budget
successfully at loss0.14673510350052746;8192proposals,888.46s proposal time.
Native421 scored start00:28:17, endpoint due04:28:17. No paired gain can be judged
yet. Native423 remains in its first4h arm, due01:35:24, then fixed423 follows.
Morning424jobs2903323/2903325 remain pending on correct dependencies. Expected
final ends08:40/09:50 remain estimates. No new failures or schedule changes in
compact readback. Full local421 raw/curve validation remains pending.
Evidence: `run_data/proposal-followup/prepared-3e0a0f024858/observation-20260921-172027.json`
and `run_data/fixed-replication/prepared-bc84f727f840/observation-20260921-172025.json`.
Heartbeat remains PAUSED as requested; no new jobs launched.

## September21,21:38Shanghai: both lanes scoring; overnight graph fully verified

New science2903320 recovered its warmup memory error and started N423 scoring at
21:35:24 with entry_eval_count0. By21:39 it retained the full1024-point screen
and16selected main-search starts (header observation; full arrays due at terminal).
Existing2902214 continues U/N421. All six new
source/script/job identities and dependency readbacks verified; dispatch complete.
Following jobs2903323 N424 and2903325 U424 replace only their respective finished
lanes. Expected final ends08:40/09:50 September22, subject to queue/setup; no more
than2concurrent GPUs. Full timetable: `run_data/fixed-replication/timetable.md`.
New sourcebc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab.
Evidence: `run_data/fixed-replication/prepared-bc84f727f840/dispatch-verification.json`.
Heartbeat PAUSED by user request; cluster jobs and dependencies persist with laptop
closed. Resume observation/raw verification manually later. No further launches.

## September21,21:36Shanghai: second allocation running; all follow-ups submitted

FIXED-REPLICATION-002 sourcebc84f727f840: science2903320 (N/U423 sequential),
2903323 (N424 after existing2902214),2903325 (U424 after new2903320).
Infrastructure2903319/2903322/2903324. All six immutable source/script/job and
scheduler dependencies verified. Second allocation started21:29:38; existing
2902214 remains RUNNING. Runtime/zero-entry/freshness probes pass. At21:35:58
new N423 had warmup OOM but no scored-start marker; recovery verification ongoing.
Dispatch finished; do not rerun PID12768/dispatcher. Six-ID receipt:
`run_data/fixed-replication/prepared-bc84f727f840/dispatched.json`.
User asked for NO heartbeat; `learn2design-two-lane-overnight-comparisons` is PAUSED.
All dependent jobs are durable on cluster and do not require this laptop.

Original first-wave raw transfer finished:33files137813733bytes, all exact hashes
verified locally. N419/U419/N420 full validators pass. DE420 strict local replay
fails at tiny coordinate differences (first maxabs3.55e-15); remote frozen gate
passed. Preserve strict validator and investigate arithmetic/runtime before full
local closure. No retry or scientific result change. Details and original local
interpreter error in `run_data/proposal-followup/retention-note.md` and
`first-wave-20260921/verification.json`. Controllers/logs/421 and accounting still due.

## September21,21:23Shanghai: second lane authorized and dispatching

User explicitly requested a second active lane and work through roughly09:00;
approved an increased44GPU-hour overnight envelope including PROPOSAL-FOLLOWUP-001.
New FIXED-REPLICATION-002 sourcebc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab
adds N/U423 sequential on the free lane, then N424 after existing2902214 and
U424 after new423pair. Three new science allocations plus three smoke jobs;
maximum2GPUs across both campaigns. Full4h arms, no DE retry or source changes.
Hard new18GPU-hours plus predecessor terminal actual/running cap24.923611111
is42.923611111, below44. Only matching reservations resized; no actual usage
charged yet. Preserve original reservation limit and exact accounting evidence.
145focused tests passed. Dispatch PID12768; do not duplicate.
User subsequently requested no heartbeat because laptop will close. Automation
`learn2design-two-lane-overnight-comparisons` is PAUSED. Cluster Slurm graph runs
independently; resume observation/raw retention manually after reconnecting. Pointer:
`run_data/fixed-replication/deployment.json`; frozen protocol:
`lab/fixed_replication/preregistration.md`. Expected final endpoints near09:45–10:00
September22 if promptly allocated; noon hard queue ceiling, full late arms skip.
Existing2902214 and all original scientific gates/results remain unchanged.

## September 21, 21:12 Shanghai: first wave complete; one overnight lane active

All four initial science jobs completed 0:0. Remote validated four-hour losses:
419 native 0.2608820362, fixed 0.2729814555 (fixed-minus-native +0.0120994193);
420 native 0.3262787865, DE 0.4126896215 (DE-minus-native +0.0864108349).
Both candidates were worse on their respective fresh cases. Both proposal arms
completed 8192 evaluations; proposal runtimes 854.3s fixed and 892.7s DE.
Gate2902212 admitted fixed within the frozen +0.02 replication bound, not as a
win; rejected DE. Job2902216 skipped topology422 without scoring. No reassignment.
Only science2902214 is RUNNING: fixed421 scored start20:23:24, endpoint expected
00:23 September22, then full native421 arm; pair expected around04:30. Allocation
hard end04:53:45; campaign deadline09:00. No other campaign jobs are queued.
Source/job/script identities checked; full local raw verification remains pending.
Completed arms0-3 retention started with helper `run_data/proposal-followup/retain-first-wave.py`;
check `retention-progress.json` and its exact PID before retrying. Active arm files
are excluded from this partial retention. No campaign accounting closure yet.
Evidence: `run_data/proposal-followup/prepared-3e0a0f024858/observation-20260921-131149.json`.

## September21,16:26Shanghai: all four initial science arms scoring

All four exact science jobs2902204/2902206/2902208/2902211 are RUNNING.
Scored starts: N41916:06:09, U41916:06:45, N42016:07:02, DE42016:17:42.
Full four-hour endpoints due around20:06–20:18today; supersedes earlier late
queue estimates below. Gate2902212 and both full follow-up pairs remain pending.
If admitted with prompt allocation, overnight pairs can finish approximately
04:30–05:00September22;09:00deadline remains, with no shortening/replacements.

Exact source/job/script identities and all four runtime/zero-evaluation probes
validated locally; paired base, donor population and fork identities match.
Fixed arm has recorded256x32=8192proposals,1024handoff candidates and16starts;
both native controls also retained16starts. DE has its1024-point initial screen;
its completed proposal/evolution arrays were not yet present at16:26.
Header observation is activation evidence only: full arrays/DE replay and endpoint
validation remain due at terminal. No scientific failure result is recorded.
All four stderr OOM diagnostics precede their successful scored-clock starts;
classify these as recovered native warmup diagnostics per public_reference/phases.py,
not as terminal arm failures. Preserve logs and check final phase records.
Evidence: `run_data/proposal-followup/prepared-3e0a0f024858/observation-20260921-082435.json`
and `phases-20260921-082604/validation.json` alongside that observation.
Current full timetable: `run_data/proposal-followup/timetable.md`.

## September21,16:02Shanghai: first science job running; later queue estimates delay gate

Source3e0a0f024858: science2902204 started setup16:01:06. No scored clock marker
at16:01:49. Science2902206/2902208/2902211 remain queued; current scheduler
starts16:36:44/19:44:38/20:27:22. All four initial infrastructure probes completed.
These estimates supersede the optimistic simultaneous-start scenario below.
If they hold and setup takes roughly5minutes, last first-wave endpoint is near
00:32September22. Conditional8h pairs may therefore skip against09:00deadline;
08:35allocation needs a start by00:25. Do not shorten or replace them.
All13exact identities/source/scripts verified; current full timetable:
`run_data/proposal-followup/timetable.md`. Observation:
`run_data/proposal-followup/prepared-3e0a0f024858/observation-20260921-080149.json`.

## September 21, 15:59 Shanghai: all overnight follow-up jobs submitted

PROPOSAL-FOLLOWUP-001 source `3e0a0f024858399cd55fafc9728aba9a4896cc3562ba3b53ea4c3f7f8e063138`.
Four initial science jobs:2902204 N419,2902206 U419,2902208 N420,2902211 DE420.
Conditional sequential pairs:2902214 U/N421 and2902216 DE/N422. Gate2902212.
Infrastructure:2902202/2902205/2902207/2902209/2902213/2902215.
All13 immutable source/job/script identities read back. Currently all queued;
setup estimates16:37–16:52, scientific starts unknown until dependencies clear.
Planning estimate only: initial results around21:00 and admitted pairs around
05:15 tomorrow if science resources are promptly available. Queue delay can shift
these; late full pairs skip. Scheduler science/gate deadline09:00 September22.
Hard reservation36h05GPU against separately authorized40hours; four lanes then
at most two. Full schedule: `run_data/proposal-followup/timetable.md`.
Receipt: `run_data/proposal-followup/prepared-3e0a0f024858/dispatched.json`.
141 focused tests passed; N/U factory unchanged, new DE proposal dynamics replayed
in tests. Previous CMA campaign is fully raw-verified and accounted (327files,
24.488333333GPU-hours;25.172222222including original failed attempt).
Local dispatch completed; do not rerun it. Heartbeat monitors exact existing IDs,
retains results and closes once. No competition submission changed.

## September 21, 15:56 Shanghai: prior raw closure complete; new dispatch underway

CMA-POPULATION-001R is fully closed:327 files (221994067 bytes) verified locally,
six complete four-hour endpoints, all handoff pools, selected starts, proposal
activation and cutoff curves reconstructed. Exact24.488333333GPU-hours charged
once; its matching reservation removed. Including original failed attempt,
25.172222222GPU-hours were consumed from the previous48-hour envelope.
Closure: `run_data/cma-population-repair/terminal-20260921/closure.json`;
additional controller/observer retention: `terminal-controls-20260921/receipt.json`.
CMA gate remains rejected; both conditional pairs skipped; no promotion.

PROPOSAL-FOLLOWUP-001 source3e0a0f024858 is now dispatching via exact local
PID93499. Do not start another dispatcher. Source, remote root and accepted jobs
are persisted incrementally in `run_data/proposal-followup/deployment.json`.
Four initial science lanes followed by two conditional sequential pairs;
36h05GPU maximum against the separately authorized40hours. The updated heartbeat
`learn2design-six-lane-cma-results` monitors this successor and terminal closure.

## September 21, 15:36 Shanghai: additional overnight campaign authorized

User approved up to **40 additional GPU-hours**, four initial four-hour lanes,
then at most two lanes, aiming to finish by September 22, 09:00 Shanghai.
This supersedes the earlier no-successor authorization statement below.
Preparing PROPOSAL-FOLLOWUP-001: N/U on fresh419, N/DE on fresh420;
conditional U/N421 and DE/N422 sequential four-hour pairs. Hard reservation
36h05GPU including all infrastructure. Frozen protocol:
`lab/proposal_followup/preregistration.md`. Not submitted yet.
Prepared source `3e0a0f024858399cd55fafc9728aba9a4896cc3562ba3b53ea4c3f7f8e063138`;
141 focused tests passed. Exact local continuation PID93499 waits for retention,
then verifies/closes CMA001R and dispatches the approved new source once. Check
`run_data/proposal-followup/continuation-worker.json` and exact PID before acting;
do not start another dispatcher. New receipt appears at
`run_data/proposal-followup/deployment.json` after closure and preflight.
Previous CMA raw retention continues under exact PID92300. Terminal accounting
for smoke2901795/2901797 was recovered without submission or source changes;
original observer-timeout outcomes remain preserved. Full raw verification and
once-only accounting remain prerequisites for new dispatch.

## September 21, 15:18 Shanghai: CMA comparison terminal; gate rejected

All17 exact campaign jobs completed0:0. Six four-hour development arms succeeded;
both conditional lanes recorded skipped after the gate rejected continuation.
No CMA-POPULATION-001R jobs remain scheduled. Native/fixed/CMA endpoint losses:
415:0.3338955816/0.2635250085/0.4162019238;
416:0.1678490962/0.1655804704/0.1652507343.
C-minus-N mean+0.0398539901 and C-minus-U mean+0.0761735896 fail the frozen
-0.02/-0.01gain thresholds. All four proposal arms completed8192evaluations in
891.7–897.6seconds. Fixed proposals show a development signal, not fresh confirmation.
No promotion, replacement, successor or additional compute authorized.
Source/job/script and compact controller/result hashes retained in
`run_data/cma-population-repair/prepared-c882cdf28533/compact-results-20260921-071830.json`.
Full raw retention is in progress:255files,221959969bytes in the current inventory.
Check exact local PID in `run_data/cma-population-repair/retention-progress.json`
before retrying; worker `retain-terminal.py` is active. Some detached terminal
controller records were absent at inventory time; reconcile/read back after transfer.
Exact allocated use24.488333333GPU-hours is observed, not yet charged in the usage
ledger; account once at closure and remove only this source's matching reservation.
Including original failed attempt:25.172222222GPU-hours against48authorized.
Heartbeat remains active solely for raw verification/controller/accounting closure.

## September 21, 11:50 Shanghai: proposal stage active; EXP124 raw closure complete

All six CMA-POPULATION-001R development jobs are RUNNING, with no recorded failures.
Each U/C arm has retained256 batches of32 proposals (8192 candidates), a1024-point
handoff pool and16 selected starts. Both native controls also reached main search.
Source/job/script identities verified; this is activation evidence, not an endpoint gain.
Full local proposal/curve validation is due at terminal. First-wave scored endpoints
expected15:03–15:15today; both conditional follow-up lanes still await the full gate.
If admitted and resources are promptly available, follow-ups could end around23:30today;
queue/setup delays remain possible. Supersedes earlier queued-start estimates below.
Evidence: `run_data/cma-population-repair/prepared-c882cdf28533/phase-observation-20260921-0352.json`;
updated full timetable: `run_data/cma-population-repair/timetable.md`.

EXP124 is now locally closed:294files (237280112bytes),20arms, full raw arrays,
covariance transforms, cutoff curves and both frozen gates verified. Development
C-minus-N remains+0.0498353738 worse;413/414confirmation did not launch.
Exact jobs2898293/2898294 terminal0:0;54.118888889allocated GPU-hours charged once,
only the matching EXP124reservation removed. This is older campaign accounting,
separate from the new48GPU-hour envelope. Original source/outcomes and remote data
preserved. Closure: `run_data/exp124/terminal-20260921/closure.json`.
Heartbeat remains active for the unfinished CMA campaign; no new compute authorized.

## September21,11:05Shanghai: corrected scoring started; queue delays later lanes

Sourcec882cdf28533: jobs2901783/2901785/2901787 began scored clocks at11:02:41,
11:02:57 and11:02:55 respectively. Full results are due approximately15:03today.
No worker failure reported in this readback. Jobs2901789/2901791/2901793 remain
queued, with provisional Slurm starts12:00,14:50,15:33. Full timetable:
`run_data/cma-population-repair/timetable.md` and source-bound scheduler/clock
records beside the dispatch receipt. These are not guaranteed starts. If the
complete development gate passes and queue estimates hold, the two conditional
8scored-hour lanes could finish around04:00September22, later with queue delays.
The user authorized full scored budgets, not a fixed calendar cutoff.


## September 21, 11:02 Shanghai: corrected campaign fully submitted

CMA-POPULATION-001R source `c882cdf2853358b32fb8529bea6bd214f8cacd37dfb10c0622fce48a08e20f2c`.
Initial science2901783/2901785/2901787/2901789/2901791/2901793; gate2901794;
conditional follow-up science2901796/2901798. Full17identities and exact batch
scripts: `run_data/cma-population-repair/prepared-c882cdf28533/dispatched.json`.
At11:00, first three are RUNNING in setup; remaining first-wave jobs await
resources/priority. Scheduler predicted12:00 and14:50 starts for two queued
workers; these are provisional, and the last start was unknown. No guaranteed
simultaneous six-GPU burst or completion deadline. Full four-hour budgets remain.
Heartbeat `learn2design-six-lane-cma-results` now tracks only this new source plus
EXP124 retention. Prior failed17jobs are all terminal and closed.
EXP124 transfer is resumable in `run_data/exp124/retain-and-verify.py`; check
`retention-progress.json` and the exact PID in `retention-worker.json` before
starting another transfer. It has at most3bounded attempts. Do not duplicate it.

## September 21: first wide batch failed at integration; bounded repair prepared

CMA-POPULATION-001 source607d6909e9ff is terminal. Six scientific arms failed
at `unexpected native fingerprint configuration` after their1024-point screens.
Native requests three return values whenever screen_diverse exceeds chain count,
even with the fingerprint selection option empty. The new wrapper assumed two;
this was our integration error. No proposal/main-search endpoint evidence exists.
Gate2901774 rejected continuation, and2901776/2901778 skipped scoring. All17jobs
are terminal,293raw files (1,534,062bytes) verified,0.683888889GPU-hours charged once.
Receipt: `run_data/cma-population/terminal-20260921/closure.json`.

The future wrapper now preserves original/proposed fingerprints. Actual native
class integration tests cover this path and exact control equality. A separate
CMA-POPULATION-001R repair keeps all methods/settings/gates, reuses415/416 as
explicitly previously screened development cases, and preserves unscored417/418.
Original source/data remain immutable. This operator-reviewed engineering repair
fulfills the existing user request within the same48GPU-hours: actual failed
spend plus new hard reservation is46.100555556GPU-hours. See
`lab/cma_population/preregistration.md` and `run_data/cma-population-repair/`.


## September 21, 10:42 Shanghai: six-lane campaign submitted; third-lane raw closure complete

Pilot and overnight: all139 raw files (58,233,368bytes) retained locally and
matched to remote hashes. Full starting pools, selected starts, interventions,
untouched survivors, cleared reset moments/archives and exact-cutoff endpoints
all independently verify. Receipts: `run_data/stalled-chains/terminal-20260921/closure.json`
and `run_data/stalled-chains-overnight/terminal-20260921/closure.json`.
Exact accounting rechecked;11.596388889GPU-hours remains charged once.
Old heartbeat remains PAUSED; all remote data retained. EXP124 raw retrieval is
now in progress; its original source and outcomes remain unchanged.

User authorized48GPU-hours and an initial wide batch followed by two lanes.
CMA-POPULATION-001 is frozen and submitted: N/U/C on415/416, six independent
four-hour workers; only after the complete development gate passes, two lanes
run417 C/N and418 S/C sequential full pairs. Allocation cap45h25GPU including
setup; no expansion. Source `607d6909e9ff` (full fingerprint in preparation receipt),
127focused tests pass. See `lab/cma_population/preregistration.md` and
`run_data/cma-population/deployment.json` for exact live dispatch identities.
Science IDs2901763/2901765/2901767/2901769/2901771/2901773 form wave one.
Gate2901774 admits conditional science2901776/2901778. Full exact controller
identities and infrastructure IDs are in `run_data/cma-population/prepared-607d6909e9ff/dispatched.json`.
Heartbeat `learn2design-six-lane-cma-results` is ACTIVE at20-minute intervals,
quiet while unchanged. The11 local per-job observers were stopped after dispatch
to consolidate monitoring: SSH reported a session-limit refusal. Remote Slurm
jobs/controllers remain untouched. Receipt: `local-observer-consolidation.json`
beside the dispatch receipt. Queue times are estimates, not a simultaneous-start reservation.

## September 21, 10:00 Shanghai: queue empty; Round 3 strategy reset

A fresh authenticated `squeue -u gfh527` on mlcloud-galvani returned no jobs.
There is no remaining timetable in that user's Galvani queue. No new jobs were
submitted. Earlier dated RUNNING/PENDING entries below are historical records.
User prioritizes the strongest Round 3 approach, including several days of
learning/data work. [Strategy reset](docs/research/2026-09-21-round3-strategy-reset.md)
records competing architecture hypotheses, meta-learning targets, parameter
interactions and validation sequence; it is not a frozen or authorized campaign.
Existing third-lane local evidence closure remains incomplete as recorded below.

## September 21, 09:50 Shanghai: third lane finished; small full-budget gain

Live exact-identity readback confirms pilot 2900124 COMPLETED 0:0 at 00:11:32
Shanghai and overnight 2900143 COMPLETED 0:0 at 08:21:22. Both infrastructure
jobs 2900123/2900142 also completed 0:0. The scheduled third lane is terminal.
Observation: `run_data/stalled-chains/morning-observation-20260921.json`.

Pilot: all six arms succeeded; intervention activated on both reused topologies.
P-minus-native losses were +0.0317574183 (402) and +0.0118735241 (408),
mean +0.0218154712 worse. Mean P-minus-submission was +0.0024114594 worse.
The pilot failed its superiority gate but passed the separate prospectively
approved overnight continuation bounds; the full pair therefore ran on 402.

Four-hour result: candidate 0.16326106040350724, native 0.16786593227218963,
delta -0.004604871868682386. This is a small win on one reused diagnostic,
below the -0.01 threshold for proposing broader replication. No promotion or
successor. No four-hour submission comparator was scheduled in this lane.
EXP124 remains terminal and unchanged; no replacement experiments were launched.

Initial source/job identities, scheduler records and controller result JSON were
read successfully. Subsequent bulk retention of both campaigns and a small
accounting refresh each hit bounded 60-second SSH timeouts. Full local raw-array,
curve and invariant validation remains incomplete; preserve all remote evidence.
The overnight heartbeat is already PAUSED. As it is past 09:15 Shanghai, stop
repeated access attempts and retain this limitation for later closure. Allocation
use from the successful scheduler readback: 12,386 + 29,361 GPU-seconds,
11.596388889 GPU-hours total; infrastructure elapsed seconds were zero.

## September 20, 23:27 Shanghai: pilot 4/6 complete; EXP124 terminal

Live identity-checked snapshot: `run_data/stalled-chains/update-20260920-152718.json`.
Pilot 2900124 remains RUNNING. Completed 30-minute losses on topology 402:
native N 0.47076100664801673, stalled-chain P 0.5025184249024097,
submission-recipe S 0.492934204965198. P is worse by 0.0317574183 versus N
and 0.0095842199 versus S. Initial screen and selected-start fingerprints match
across these arms. P replaced slots 11/1 at 900.96 seconds; subsequent sampled
states show both reaching feasibility, but neither beats the global incumbent.
This is activation without an endpoint gain on one reused short diagnostic.

S408 completed at 0.37788276357454936; P408 is scoring and has activated
replacement of slots 8/5. N408 is still unstarted. Pilot completion is estimated
around September 21, 00:12 Shanghai, subject to arm/setup time. Overnight jobs
2900142/2900143 remain pending on their original dependencies. The full pilot
must pass the frozen continuation gate before the four-hour P/N pair runs;
expected finish remains around 08:30, with the existing 09:00 deadline.
Completed result hashes were checked remotely; full local array retention and
validation remain pending. No campaign, submission or schedule changes.

Independent EXP124 job 2898294 completed 0:0 at 22:19:28 Shanghai after 97,414
allocation seconds on two GPUs. Its complete development panel failed the gate:
equal-topology candidate mean 0.2258973465 versus native 0.1760619727,
refine64 0.1668284177 and submission recipe 0.1788900635. Conditional fresh
413/414 work did not launch. This rejects the tested configuration, not all donor
proposals. Exact terminal-summary bytes retained and SHA256 verified at
`run_data/exp124/terminal-summary-20260920.json`; full local closure and once-only
GPU accounting remain pending. EXP124 sources, gates and records are unchanged.

## September20,21:24Shanghai: first third-lane control complete

Exact pilot2900124still RUNNING; N402completed its30minprefix at
0.47076100664801673,17024evaluations,1801.062s. P402began scoring21:23:55Shanghai.
No candidate endpoint or paired effect yet. Overnight2900142/2900143remain
PENDING dependencies. Source-bound receipt:
run_data/stalled-chains/observation-20260920-132407.json.

Locally verified raw result hash, exact-cutoff curve endpoint, runtime gate and
unchanged control intervention arrays. Counterfactual detector selected slots11/1
at900.761s; N correctly did not replace them. This establishes an opportunity to
act, not candidate activation or benefit. Partial local validation:
run_data/stalled-chains/retained/arms/0/partial-local-validation.json.
Initial-screen/selected-start array transfer remains incomplete after bounded
rsync/chunk timeouts; preserve remote evidence and finish retention later. No
changes to frozen work, job schedule, gates, submissions or EXP124.

## September20,21:00Shanghai: full overnight third-lane pair queued

User approved extending this lane through roughly09:00Shanghai September21.
Galvani/gfh527/gehler jobs2900142(infrastructure) and2900143(science) are PENDING
with exact dependencies afterany:2900124 and afterok:2900142 respectively.
Both scheduler deadlines read back as03:00CEST September21 =09:00Shanghai.
Science requests one A100,4CPUs32GiB,8h30max;126focused tests passed.
Sourceb56f08c04c90985ee412b4925b23699bdd7582f8387b9e0bfea5fa123ab9d889.
Receipt: run_data/stalled-chains-overnight/prepared-b56f08c04c90/dispatched.json;
scheduler verification: dependency-deadline-readback.json beside it.
Remote root: /mnt/lustre/work/gehler/gfh527/learn2design/stalled-overnight-20260920-125904-b56f08c0.

[Overnight protocol](lab/stalled_chains/overnight.md) checks all six pilot results
before any further scoring. Valid activation with mean early harm<=0.05 and
worst harm<=0.15permits one P/N four-hour pair on402if its intervention fired,
otherwise408. Selection is by activation, not score gain. Insufficient time,
failed/inactive or grossly harmful pilot => no further scored work. Existing
pilot source is preserved; this is a new frozen campaign. Both cases are reused,
and one full pair cannot establish broad superiority or promotion.
Expected run roughly00:15–08:30Shanghai, queue/setup dependent. No further jobs.

Heartbeat learn2design-overnight-third-lane-results is ACTIVE every20minutes in
this task to observe exact IDs, retain results/accounting and provide a morning
update. It cannot relaunch, replace, cancel released jobs or change submissions.
It pauses after closure, or reports once and pauses after09:15if access prevents
closure. EXP124remains independent and unchanged.

## September20,20:45Shanghai: third-lane stalled-chain pilot running

User authorized a short pilot. Galvani/gfh527/gehler infrastructure job2900123
completed0:0; science2900124is RUNNING on one A100,4CPUs/32GiB,3h55cap.
Source8e5de48ce8a1b7343eccfbb07dd10dddb8dc9bbf441655376af7b87ea2007a30.
Receipt: run_data/stalled-chains/prepared-8e5de48ce8a1/dispatched.json.
Remote root: /mnt/lustre/work/gehler/gfh527/learn2design/stalled-chains-20260920-124424-8e5de48c.

[Prospective protocol](lab/stalled_chains/protocol.md): complete native N versus
one extra per-chain stalled-slot donor replacement P, plus submission213recipe S.
Reused402: N/P/S; reused408: S/P/N; six30minprefixes, three scored GPU-hours.
Nominal4hschedules retained. At15min, replace at most two individually stalled
slots, excluding the best two and recently natively restarted slots. N/Srecord
counterfactual choices. Full source/package checks and114focused tests passed.
No gain claim, fresh evidence, four-hour comparison or automatic successor.
Expected finish around midnight–00:30September21Shanghai; hard cap00:40:06,
subject to initial setup/arm completion. Runtime/base/corpus probe passed with zero pre-clock evaluations. First N402
scoring began20:49:34Shanghai; complete screen and selected-start arrays exist.
The initial native warmup memory error recovered through its unchanged batch8
retry; scoring evidence confirms recovery, not a failed experiment. EXP124job2898294continues independently; no changes to its frozen gates.
Preserve remote evidence; accounting and result retention due after terminal.

## September20: official Round2 imported and assessed

Official public release pinned at53c672eca12dc36ef8e3ada91fed802ab4325bab confirms
s_boehler rank10/60, score0.17857579991714168; no failed/fallback runs. Fifth place
0.08830965538941919; winner-0.2107613631293821. All367Round2files plus leaderboard
image, Round1and support documents retained under run_data/official_round2/53c672eca12d/.
637files match pinned Git blobs; official manifests and every mean validate.
Round2:600runs/3600checkpoints. Runs8/10 explain94.2%of the net gap to fifth;
leader wins9/10. No calibrated top5expectation was established by EXP109/112.
See [result and reference review](docs/research/2026-09-20-round2-results-review.md).
Eight direct public forks audited; two additional inspectable approaches found,
without verified Round2top5source or evidence of stronger performance.
Organizer email reports compatibility repairs; original213bytes preserved.
No new compute, portal changes, external messages or remote campaign actions.

## September20: recorder smoke completed; measured replay verified

User authorized an additional recorder-only lane. Galvani/gfh527/gehler jobs
**2899597** (infrastructure gate) and **2899598** (recorder) both completed with
exit `0:0`; the recorder allocation lasted 307 seconds. Exact accounting is in
`run_data/recorder-smoke/accounting.json`. Source:
`03cc92e6129f7a63fc18fc86c219e1f342818e4a8db2394c1cbdb75aff85446f`.
Deployment: `run_data/recorder-smoke/prepared-03cc92e6129f/dispatched.json`.
Remote root:
`/mnt/lustre/work/gehler/gfh527/learn2design/recorder-smoke-20260920-030252-03cc92e6`.

The [protocol](lab/telemetry/smoke_protocol.md) uses public reused topology402,
optimizer seed130101, eight candidates, and deliberately short selection/elite-hop
schedules. This is an instrumentation check, not a method comparison. The worker
validated 136 populations /1088 evaluated states against Objective loss and
feasibility history, with 14 replacement/reset events. One refused final batch
is an explicit coverage gap. Measured recorder work: 0.971 seconds during a
120.75-second scored run; this is not a four-hour storage/throughput guarantee.
109 recorder/control-plane checks passed before dispatch.

Local result and controller terminal are retained; result SHA-256:
`76891de9f41b57da444ed909424b2285aaa9d4f37debebe9b2d526966be372d3`.
Full trajectory SHA-256:
`98700c6c2a733628c40245a81e7ba53720c019bfc2f85b499b54fb9412667d07`.
Full trajectory (3961853 bytes), both jobs' logs, identities, terminal records and
results are retained under `run_data/recorder-smoke/retained/`. Bounded chunk
transfer recovered a stalled bulk download; no MFA refresh was ultimately needed.
All raw hashes match their terminal-bound results. Local validation/export and
browser checks passed: playback, scrubbing, candidate selection, drag rotation,
320/390px layout, and missing-export error/recovery. The viewer has 1088 measured
states, 11 replacements and 3 moment resets. Retention/QA receipt:
`run_data/recorder-smoke/retention.json`; explorer export:
`run_data/search-explorer/trajectory.json`.
Preserve the remote evidence; no cleanup or replacement job is authorized.
The [future recorder adapter](lab/telemetry/README.md) is opt-in and captures the
main loop; screening/refinement prefixes are explicitly outside its coverage.

## September19,13:15CEST /19:15Shanghai: EXP124 submitted, queued

User explicitly authorized starting now. Smoke2898293 is PENDING(Resources);
two-GPU science2898294 is PENDING(Dependency), afterok its own smoke. Observed
11:15UTC in `run_data/exp124/observation-20260919-111501.json`; a scheduler start
estimate is not a promise or scored start. Do not redeploy or submit a duplicate.
Both exact source-bound identities verified: Galvani/gfh527/gehler,
a100-galvani/QOSnormal. Scientific source:
`68c765f015eaa28df5f8fba58f48e378318418362e4a02f98e895fe4f06d4776`.
Root `/mnt/lustre/work/gehler/gfh527/learn2design/exp124-correlated-proposals-20260919-111401-68c765f0`;
local `run_data/exp124/prepared-68c765f015ea`. Exact pointer `run_data/exp124/latest.json`.

Frozen [preregistration](lab/correlated_proposals/preregistration.md): C changes
only native initial-screen noise correlations; Q orientation diagnostic; N native,
S213, R fixed refinement controls. Four30min paired diagnostics then conditional
twenty4h arms, with balanced C/N repeats on411/412 and sealed413/414 confirmation.
New topology candidates passed local JSON/archive identity-history checks; fresh
runtime base/corpus checks remain mandatory before any scoring. No reserved seeds
used.138focused/control-plane tests passed before dispatch. Offline controller
uses retained pinned123environment read-only, no pip/network admission or heartbeat.
One5min oneGPU smoke plus47h55 twoGPU science≤95.916667allocatedGPUh;
scientific gates may stop early, never shorten4h arms or launch replacements.
Old heartbeat was deleted at user request. No new automation, upload, cleanup,
cancellation or successor authorized; submission213 unchanged. All older evidence/
accounting obligations remain recorded and reservations preserved.

## September19: next48h preparation authorized; heartbeat removed

User requested scheduling the proposed campaign and removing the heartbeat.
Automation `complete-exp-082-e1-on-galvani` was deleted as explicitly requested;
this does not close EXP118/120/121/122/123 evidence/accounting obligations.
The new campaign is not yet queued: implementation, source/seed/runtime gates
and held-controller dispatch must pass first. Proposed start is being clarified;
the controller must not depend on a heartbeat for any scientific admission.
EXP118 consolidation now revalidates all26local rows and exact terminal identities,
44.799444allocatedGPUh; no debit or reservation release has occurred. Receipt:
`run_data/exp118/per-file-closure-20260919/consolidated-validation.json`.

## September19: EXP118 last missing local result and arrays validated

Bounded per-file retrieval recovered block11/a (science2869122, topology399,
refine64) plus all four retained NPZs. Remote/local hashes match; frozen118
source fingerprint and `read_result` validator pass, including array identities
and full4h endpoint0.1064833876. Receipt:
`run_data/exp118/per-file-closure-20260919/validation.json`.
Together with the earlier22+3validated rows, local result/array coverage is now
26/26; this turn revalidated only the last row. Consolidated terminal/accounting
closure is still pending: no debit, reservation release or remote cleanup.
EXP120/121/122/123 obligations remain; heartbeat retained. No new science or upload.

## September19: literature review and next48h proposal, not launched

New [all-history synthesis](docs/research/2026-09-19-all-history-synthesis.md),
[primary literature review](docs/research/2026-09-19-literature-review.md),
[candidate specification](docs/research/2026-09-19-correlated-proposals.md),
[48h proposal](docs/research/2026-09-19-48h-proposal.md) and
[measured log](docs/research/2026-09-19-research-log.md).
Recommendation: test donor-correlated initial jitter on complete native, rather
than another refinement-rate change. It is an unimplemented hypothesis; only a
retained-array/CPU algebra check ran. The proposed positive path has20full4h arms,
native/213/refinement controls and95.916667maximum allocatedGPUh. Exact fresh
seed identities, implementation/source freeze and separate approval block launch.
No GPU/cloud/portal actions; submission213 and evidence-closure heartbeat unchanged.
EXP118/120/121/122/123raw/array/accounting obligations remain pending.

## September19: fresh-task retrospective and handoff

See docs/research/2026-09-19-thread-retrospective.md and
docs/research/2026-09-19-next-thread-handoff.md. The next task should begin with
measured primary literature research and all-history context, then propose a
two-lane48h campaign. No new GPU dispatch or portal mutation is authorized by
the handoff. All118/120/121/122/123closure obligations remain pending.

## September19: EXP123 completed normally; development gate failed

Reconnected through explicit SSH socket ~/.ssh/galvani-codex.sock. Receipt
run_data/exp123/compact-20260919-092652.json confirms smoke2889067 and science
2889068 COMPLETED0:0, exact queue empty. Science used133691seconds on2GPUs
(74.272778GPUh); ended September18,15:09CEST /21:09Shanghai. Blocks0–9 complete:
two diagnostic arms and eighteen4h arms. The410extension was not launched.
The final summary's incomplete panel refers to410, not missing408/409results.
Equal-topology means, averaging every replicate within topology:
D=-0.1408614338,N=-0.1742383865,R=-0.1474081741,S=-0.1618948340.
D is worse than native by0.0333769527,R by0.0065467402,S by0.0210334002.
On409 D=-0.4810545770 slightly beats N=-0.4705552598 and R=-0.4580508361,
but trails S=-0.4859802671; this does not offset408losses. Mechanism pass did
not translate into mean endpoint gain. Do not promote this multiplier or infer
all refinement is ineffective. No infrastructure failure, successor or upload.
Full local raw/array closure and once-only debit remain pending for123and older
campaigns; all reservations and roots retained. Submission213 unchanged.

## September17,23:10CEST /September18,05:10Shanghai: complete408panel favors controls

Receipt run_data/exp123/observation-20260917-211035.json: exact2889068 RUNNING;
blocks0–5 complete. Fourth D408=0.2198401287 vs S213=0.1621905991 at4h.
All four D408 mean0.1993317094 versus native two-repeat mean0.1220784868,
R0.1632344880 and S0.1621905991. D-minus-N=+0.0772532226,
D-minus-R=+0.0360972213,D-minus-S=+0.0371411102 (all worse).
D repeat range0.0952772469; N range0.3968361275. This complete one-topology
panel provides no endpoint gain despite the mechanism pass; it is not the
two-topology development verdict. R/S each have one run, not measured stability.
Block6 N/D409 began20:52:37UTC (22:52CEST /Sep18 04:52Shanghai). The controller
continues409as preregistered;410remains conditional on block9. No manual stop,
retry, new allocation or upload. Source-bound remote result hashes verified;
full local raw/array closure and exact terminal accounting remain pending.

## September17,19:06CEST /September18,01:06Shanghai: third D408 repeat loses to R

Receipt run_data/exp123/observation-20260917-170601.json: exact2889068 RUNNING,
block4 completed D0.2559189629 vs R0.1632344880 at4h (D worse by0.0926844748).
All three D408 repeats now average0.1924955696, range0.0952772469; native408
two-repeat mean0.1220784868. The initial two close D repeats did not establish
stability: this third repeat materially widens the range. No causal attribution
or final development verdict; fourth D and S408are still running,409unlaunched.
Block5 S/D408 scoring began16:47:07UTC (18:47CEST /Sep18 00:47Shanghai),
with4h endpoints expected about22:47CEST /Sep18 04:47Shanghai. Autonomous
controller continues unchanged; no manual gate, retry, upload or source edits.
Remote result hashes verified by observer; full local raw/array closure pending.

## September17,16:32CEST /22:32Shanghai: EXP123 running; mechanism passed

Exact science2889068 RUNNING on galvani-cn202; smoke2889067 COMPLETED0:0.
Receipt run_data/exp123/observation-20260917-143225.json verifies source/job identity
and remote result hashes. Blocks0–3 complete; block4 D/R408 began12:41:43–45UTC
(14:41CEST /20:41Shanghai). Its4h endpoints are due about18:41CEST /Sep18 00:41
Shanghai, subject to normal finalization. No intervention or successor submitted.
Mechanism gate passed: R response0.112246 versus D0.055536 (about50.5%smaller),
but unperturbed noise is substantial (R0.094165,D0.034436). This is a heuristic
sensitivity pass, not isolated causal proof or endpoint improvement.
Native406 repeats -0.082949/-0.096545. First408 pairs: D0.160926/0.160642;
N0.320497/-0.076340. Partial Dmean0.160784 vs Nmean0.122078: D worse by0.038705.
Native408spread0.396836 is much larger than Dspread0.000284; only two repeats
on one topology, with two more D and R/S controls pending. No development verdict
yet;409and gated410remain unlaunched. Autonomous progression continues as frozen.
Full local raw/array closure and terminal accounting remain pending.

## September17,16:30CEST /22:30Shanghai: observation blocked by SSH authentication

One bounded EXP123 observer attempt failed with keyboard-interactive permission
denied (SSH exit255). No new scheduler/result receipt was obtained. Last verified
science2889068 state remains the September16,23:59UTC PENDING(Resources) receipt;
current execution state is unknown, not inferred from elapsed time or queue ETA.
The on-cluster controller does not require SSH or heartbeat admission to proceed.
No retry, new job, source mutation, transfer, cancellation or upload performed.
All existing raw-evidence closure and accounting obligations remain pending.

## September17,01:59CEST /07:59Shanghai: EXP123 dispatched, waiting for resources

Smoke2889067 COMPLETED0:0; two-GPU science2889068 PENDING(Resources).
Receipt run_data/exp123/observation-20260916-235948.json. Source
fecfe302273723d9c6c136c4139b31bfb9892647dd0c3fe0b95f68e9006f0e2e;
local run_data/exp123/prepared-fecfe3022737; exact remote root in latest.json.
129prelaunch tests passed; prior metadata audit covers2729files,132base hashes,
805topology strings and no408–410seed matches. This is local metadata scope, not
individual revalidation of every historical run. On-cluster freshness/runtime
checks and scoring have not started. Scheduler estimate03:39:49CEST /09:39:49
Shanghai is tentative, not a start promise. The controller advances without
laptop/internet/heartbeat and stops on failed mechanism/development/contract gates.
See docs/research/2026-09-17-exp123-dispatch.md for the complete two-lane schedule.
Existing heartbeat now monitors123and retains118/120/121/122closure obligations.
No extra dispatch, upload, cleanup or cancellation; submission213 unchanged.

## September17: EXP123 authorized; prelaunch validation in progress

User explicitly authorized starting the conditional two-lane campaign. SSH access
restored; no EXP123 job dispatched yet. Future-only implementation/preregistration:
lab/gentle_refinement/. Sixteen selected EXP122 NPZs now pass file and array hashes;
see docs/research/2026-09-17-exp122-numerical-review.md. Small initial differences
amplify during refinement; endpoint causality remains unproven. Remaining launch
gates: complete local/control-plane tests, frozen historical audit, source bundle,
live cluster preflight. On-cluster zero-evaluation freshness precedes all scoring.
No upload, source mutation of completed campaigns, or old evidence closure implied.

## September17: retrospective and conditional next48h proposal prepared

See docs/research/2026-09-17-exp122-retrospective.md and
docs/research/2026-09-17-next-48h-proposal.md. No dispatch authorized or performed.
Proposed diagnosis precedes a refinement-only0.2to0.1step-multiplier experiment,
with native repeats, matched4h native/R/213controls and conditional fresh extension.
Gradient magnitude remains unmeasured locally; retained NPZ retrieval, source tests
and all-history seed/base/corpus checks are blocking prelaunch prerequisites.

## September17,00:35CEST: EXP122 completed; full-budget development gate failed

Exact science2883667 COMPLETED0:0,119607seconds on2GPUs (66.448333GPUh);
smoke2883666 COMPLETED0:0,1second on1GPU. Exact queue empty. Science ended
September17,00:07CEST /06:07Shanghai. Blocks0–9 completed20arms,16at4h.
Block9 gate failed autonomously;407blocks10–12 were not launched, not negative
results. No successor running or authorized; submission213 remains unchanged.
F averages all three repeats per topology:405=0.2522540826,406=-0.0947917424.
Two-topology Fmean0.0787311701 versus R0.0350285191, N-0.0024612005,
S0.2170317762. F-minus-R+0.0437026510; F-minus-N+0.0811923706;
F-minus-S-0.1383006061. Better than213 here, but not native or mixed refinement.
Repeat spreads0.0546171480/0.2994544320 also exceed final eligibility limit.
Summary's incomplete matched factorial panel refers to the unlaunched407
extension; the405/406development panel is complete. No infrastructure failure.
Receipt run_data/exp122/observation-20260916-223452.json retains source-bound
worker/gate summaries and scheduler accounting, not full local raw/array closure.
All118/120/121/122reservations retained pending exact closure and once-only debit.

## September16,20:30CEST: EXP122 native reference wins405; final development pair running

Block8 four-hour405: F0.2471602117 versus N0.1617316606. All three F405
repeats now complete, mean0.2522540826: better than R0.2761095727 and
S0.2894728741, but worse than N by0.0905224220. Spread0.0546171480 remains
above final eligibility limit. These are worker receipts, not local raw closure.
Exact2883667 RUNNING; block9 N/F406 began18:06:52UTC,
20:06:52CEST /September17,02:06:52Shanghai. Its results determine block9
continuation gate; no407 launch inferred yet. Existing repeat-spread exclusion
still applies irrespective of that gate. No manual change to frozen campaign.
Receipt run_data/exp122/observation-20260916-183018.json. All reservations and
raw/array closure obligations retained; no upload or additional dispatch.

## September16,16:50CEST: EXP122 reconnected; fresh repeat spread exceeds limit

Receipt run_data/exp122/observation-20260916-145010.json confirms2883667 RUNNING,
blocks0–7 worker-validated, block8 F/N405 scoring since14:01:44UTC.
New four-hour rows:406 R-0.2060525345 versus F0.0859103544;
405 F0.2821095921 versus S0.2894728741;
406 S0.1445906784 versus F-0.2135440776.
F repeats already span0.0546171480 on405 and0.2994544320 on406, both above
the frozen0.05 final eligibility limit. A third repeat cannot reduce these
ranges: final eligibility cannot pass under the current protocol. This is not
the block9 continuation gate, which still awaits all three F repeats and N
controls; no manual stop or change to the authorized coordinator.
Results remain mixed against R and favorable in the paired S comparisons;
do not select the best F repeat or claim a settled topology-average gain.
SSH restored; no infrastructure failure reported. Full local raw/array closure
and all reservations remain pending. No upload, retry or new dispatch.

## September16,07:54CEST: EXP122 observation authentication expired

One bounded observation failed with SSH keyboard-interactive permission denied.
No new scheduler/results receipt was obtained. Last verified state at05:13UTC
was2883667 RUNNING in block5; do not infer completion from elapsed time.
The on-cluster coordinator needs neither SSH nor heartbeat admission to proceed.
No retries, job mutations or bulk transfers; closure reservations retained.

## September16,07:13CEST: EXP122 first fresh comparison favors native clocks

Block4 topology405 four-hour worker receipts: F0.2274924441 versus
R0.2761095727, paired delta-0.0486171287. One fresh pair favors F; its other
two repeats and native/submission213 controls remain pending, so this is not
the preregistered topology-average gain or a promotion decision.
Exact2883667 remains RUNNING. Block5 topology406 R/F began01:45:59UTC,
03:45:59CEST /09:45:59Shanghai. No failure reported or job mutation.
Receipt run_data/exp122/observation-20260916-051319.json. Complete local
raw/array closure and all campaign accounting reservations remain pending.

## September15,23:42CEST: EXP122 candidate repeats complete; fresh panel started

Block3 F/F four-hour topology402 repeats have source-bound worker receipts:
0.1679414221 and0.1761543726, spread0.0082129505, below0.05.
Their mean0.1720478973 is worse than block2 R/R mean0.0726789888 by0.0993689086.
Two repeats on one reused diagnostic topology do not establish improved
stability or generalization; the candidate has not demonstrated a mean gain.
Exact2883667 remains RUNNING. Block4 fresh405 F/R began21:40:50UTC,
23:40:50CEST /September16,05:40:50Shanghai, without observer admission.
Receipt run_data/exp122/observation-20260915-214209.json. Block9 development
gate and fresh repeat checks remain pending. No upload or job mutation;
all raw/array closure obligations and reservations remain intact.

## September15,19:36CEST: EXP122 four-hour reference repeats diverge

Block2 R/R on topology402, optimizer130101 completed with worker validation
receipts: losses -0.0284189302 and0.1737769078, spread0.2021958380.
Same base/fork/screen identities and first refinement inputs/losses match;
first gradient hashes and second-call input hashes differ. Numerical magnitude
and cause remain unverified. This repeats the stability concern, not a fresh
topology gain or a candidate gate failure. Counts135776/136808 differ by1032.
Exact2883667 remains RUNNING; both block3 F/Ffour-hour arms autonomously began
17:35:43UTC,19:35:43CEST /September16,01:35:43Shanghai. F results remain pending.
Receipt run_data/exp122/observation-20260915-173613.json retains source-bound
worker summaries, not complete local raw/array closure. No job changes or upload;
all118/120/121/122closure obligations and reservations remain intact.

## September15,15:55CEST: EXP122 mechanism gate passed

Exact2883667 remains RUNNING. Four10min R/R,F/Farms passed the fixed-work,
input-identity and overhead gate; F/Rmean refinement time ratio0.998936.
First gradient-call inputs and losses match exactly across all four arms,
but gradient byte hashes differ from the first arm in the other three.
This localizes a numerical discrepancy to the first refinement gradient call;
its magnitude and cause remain unverified, and no endpoint benefit is established.
Both lanes autonomously began block2four-hour R/Rrepeats at13:30:31UTC,
15:30:31CEST /21:30:31Shanghai. No intervention or new dispatch.
Receipt run_data/exp122/observation-20260915-135527.json. Older closure obligations
and all reservations remain intact; no bulk transfer retried.

## September15,15:24CEST: EXP122 running and scoring both lanes

Exact2883667 RUNNING on galvani-cn218. Allocation started12:53:33UTC,
14:53:33CEST /20:53:33Shanghai, superseding the later queue estimate.
Maximum47h55 end September17,14:48:33CEST /20:48:33Shanghai.
Fresh405–407zero-evaluation history/corpus gates passed. Both block0R/R10min
arms have worker validation receipts with1536refinement points and two gradient
prefix captures. Both block1F/Farms started timed scoring13:15:33UTC;
the combined mechanism/overhead gate remains pending. No endpoint gain claimed.
Receipt run_data/exp122/observation-20260915-132435.json. All progress occurred
without heartbeat admission; no new dispatch or source change. Older118/120/121
local raw/array closure and accounting remain pending with reservations retained.

## September15,14:50CEST: EXP122 autonomous successor queued

User authorized another48h two-lane campaign after interpreting121results.
Exact smoke2883666 COMPLETED0:0(elapsed1second); science2883667 PENDING(Resources),
held-submit identities verified and released. Science has not started scoring.
Single2A10047h55 allocation plus5min1GPU smoke <=95.916667allocatedGPUh.
Full13-block path88.666667scoredGPUh; on-cluster gates can end early.
Source0cd1d505c65f934d53f4c6a035cd80680ce2997ad35097ecd7600c7f84971a95;
root /mnt/lustre/work/gehler/gfh527/learn2design/exp122-refinement-clock-20260915-124940-0cd1d505.
Local run_data/exp122/prepared-0cd1d505c65f; jobs in run_data/exp122/latest.json.
127prelaunch tests passed, all exact118/120/121predecessor jobs terminal0:0,
their queues empty. Their local closure/accounting reservations remain intact.

Ftests native clocks after unchanged fixed refinement versus Rmixed-refine,
S213and Nnative. Paired402repeats first, fresh405/406then gated407; no reserved
confirmation seeds. Full schedule/gates: lab/refinement_clock/preregistration.md.
Review: docs/research/2026-09-15-exp121-context-and-exp122.md.
Latest receipt run_data/exp122/observation-20260915-125159.json. Science queue
estimate September15,20:59:56CEST /September16,02:59:56Shanghai is provisional,
not an actual start or promise. Smoke started14:50:49CEST and passed a second later.
Science maximum end is actual allocation start+47h55; no laptop or heartbeat
admission required. No upload, retries, extra GPUs, successor or cleanup.
Local-only observer added after scientific freeze; never sync it into that root.
Existing heartbeat updated to122monitoring plus118/120/121/122evidence closure;
it is not needed to admit or continue jobs. No duplicate automation.

## September15: EXP121 completed autonomously; no promotion

Reauthenticated observation run_data/exp121/observation-20260915-122748.json
confirms smoke2875931 and science2875932 COMPLETED0:0, exact queue empty.
All15blocks/30arms have source-bound worker validation receipts. Science ended
September15,08:31:25CEST /14:31:25Shanghai after144517seconds,80.287222GPUh.
Candidate selection failed the45min gate; the coordinator completed the
preregistered reference branch without laptop intervention. No candidate4h
comparisons were launched and no promotion is authorized.
Fixed refinement beat native on fresh401/402/403 and213 on401/402/404 in their
paired comparisons, but same-seed repeat variability is material: public3spread
0.054069 exceeds0.05calibration limit, and fresh402refine repeats differ0.466881.
These receipts are not complete local raw/array revalidation or official scores.
All121/118/120accounting reservations remain pending exact closure; no new jobs,
uploads or cleanup. See docs/research/2026-09-15-exp121-initial-results.md.

## September13,19:18CEST: monitoring authentication expired

One bounded EXP121 observation failed with SSH keyboard-interactive permission
denied; no fresh scheduler or gate evidence was obtained. Last successful receipt
run_data/exp121/observation-20260913-163411.json showed2875932 RUNNING with
both lanes scoring block4. Current progress is unverified, not a job failure.
The durable coordinator requires no observer connection. No retry, MFA prompt,
new dispatch or bulk download;121and118/120closure reservations remain intact.

## September13,17:34CEST: EXP121 mechanism gate passed

Exact2875932 remains RUNNING on both GPUs. All six10min R/C/Udiagnostics
have source-bound worker validation receipts; decision2 retains the candidate
branch. Equal1536-point refinement and age12continuation meet the frozen
mechanism/overhead gate. This is not a4h endpoint gain or promotion.
The coordinator autonomously started the45min screens at15:16:21UTC(laneaR)
and15:16:15UTC(lanebU),17:16CEST /23:16Shanghai. The short comparison gate
still awaits all three screen blocks. No intervention or new dispatch occurred.
Receipt: run_data/exp121/observation-20260913-153413.json.
EXP118/120local raw/array closure and accounting remain pending; no unchanged
bulk transfer was retried and all reservations/roots remain retained.

## September13,17:03CEST: EXP121 initial mechanism comparisons progressing

Exact2875932 remains RUNNING; four10min arms (R/C on public8/10) have
source-bound worker validation receipts. Initial64candidate/merit hashes match
between R and C on each case, all used1536refinement evaluations with chunk8,
and Cretained the age12rung state. Refinement times R/C:167.99/168.81seconds
on8and168.97/170.59seconds on10. These are mechanism diagnostics, not4h gains.
Uniform-selection control Ustarted15:01:14/15:01:10UTC; full mechanism/overhead
gate remains pending both Uresults. The durable coordinator advanced without
heartbeat intervention. No new job, source change or promotion.
Receipt: run_data/exp121/observation-20260913-150336.json.

## September13,16:22CEST: autonomous EXP121 two-lane allocation running

User explicitly authorized the48h proposal to run without laptop/heartbeat
connectivity and reaffirmed after interruption. Exact smoke2875931 passed0:0;
science2875932 is RUNNING on galvani-cn232 with2A100GPUs,8CPUs,64G RAM.
Actual allocation start September13,16:22:48CEST /22:22:48Shanghai;
47h55maximum ends September15,16:17:48CEST /22:17:48Shanghai. Runtime and both
probe/scored identity gates passed. Both lanes started timed scoring at
September13,16:30:48CEST /22:30:48Shanghai (public8/10refine64mechanisms).
All four fresh401–404bases passed zero-evaluation historical/corpus separation.
Native large-batch warmup OOMs recovered before logging using its existing
batch8path; these retained diagnostics are not a scored execution failure.
The illustrative September14start in the proposal is superseded by this receipt.

Frozen source013235894d277238da2296219f21f1d49095576d2cc7eb91aac90ea634b07319;
local run_data/exp121/prepared-013235894d27, exact root and job identities in
run_data/exp121/latest.json. One durable Slurm coordinator owns both isolated
GPU lanes, stage barriers and candidate/reference branches.77.5scoredGPUh maximum
positive path; science plus smoke≤95.916667allocatedGPUh.115prelaunch tests pass.
No further interactive dispatch or heartbeat admission is required.

Original controller quarantined science while held because equivalent47:55:00
and1-23:55:00time strings differed. A tested finite-duration normalization repair
recovered the SAME2875932 without another sbatch call. Separately hashed repair
bytes reside in controller-recovery-v2; original source/spec/script/attempt/failure
remain unchanged.68focused regression/controller tests passed after repair.
Receipts: run_data/exp121/prepared-013235894d27/controller-recovery-v2/recovered.json,
run_data/exp121/observation-20260913-142656.json and
[launch handoff](docs/research/2026-09-13-exp121-launch.md).
118combined tests passed after the repair. No scientific endpoint gain is claimed.

Heartbeat updated to monitoring and evidence/accounting closure only. Do not
rerun deploy/recovery, launch successors, cancel, clean roots or upload.
Submission213and reserved1000001–1000005are untouched.118/120closure obligations
and reservations remain separate and intact; this campaign adds its own reserve.

## September 13: measured research and48h proposal completed

New task01a09a2f-6f87-7ba1-b92e-74c318061861 completed1218seconds of active
research after orientation,09:58:49–10:19:07UTC. Saved the
[research log](docs/research/2026-09-13-research-log.md),
[all-history synthesis](docs/research/2026-09-13-all-history-synthesis.md),
linked primary-source reviews and
[complete two-lane48h proposal](docs/research/2026-09-13-48h-proposal.md).
Recommendation: fixed refine64reference plus gated budget-neutral probe selection,
with native/213controls;77.5scoredGPUh within96allocatedGPUh including overhead.
This is a proposal only, not a deployed successor or authority to upload.
The user already received the completion summary. Submission213 stays unchanged.

Heartbeat closure obligations remain active: EXP118local25/26and EXP120full local
raw/array validation/accounting are still incomplete. A bounded September13
heartbeat metadata read succeeded for the missing118row (8,709,447bytes), but
this neither transferred nor validated it and does not establish repaired bulk
connectivity. No unchanged bulk download was restarted; keep all frozen roots
and existing accounting reservations. No new score or operational change.

## September 13: retrospective and research handoff to new task

User explicitly requested a new task in this project for an all-experiment/data
synthesis,20minutes of measured active scientific literature research, and a
proposed48-hour experiment schedule. Thread retrospective completed:
[reasoning and evidence handoff](docs/research/2026-09-13-thread-retrospective.md).
New task01a09a2f-6f87-7ba1-b92e-74c318061861 was created in this checkout, started,
and opened in the app. Existing heartbeat complete-exp-082-e1-on-galvani moved
to that exact task and remains ACTIVE; no duplicate monitor. Launch/prompt records:
run_data/research-handoff-20260913/. Initial globalCLI startup was rejected as too
old; the app owns the new task and the user confirmed it now works. No further
CLI dispatch should contend for that writer. Research completion must be measured
in the new task; creation is not completion. Scope is research and a proposal, not new
GPU launches or submission replacement. Existing118/120evidence validation and
accounting obligations transfer with the heartbeat; all prior science completed.

## September 13, 11:30 CEST: full EXP120 panel complete, numerical Round1 position6

Exact2871247/2871248/2871249/2871250 COMPLETED0:0; queue empty. All14runs
completed. Frozen cluster endpoint reports ten4h refine64 cases, mean .2175682262,
numerical position6 in pinned43participant Round1table. Mean/position independently
recomputed from source-bound receipt; full local raw/array validation still pending.
Published rank4 mean .1797592251; ours lower on6/10cases but large deficits3,8,10.
Old submission48 mean .8858373735:75.4% numerical reduction, not a measured75.4%gain
over current213. A100/H100 and missing official base-hash caveats remain.

Deep64 short mean delta+.0005186254 (roughly tied); wide128+.0300335250 (worse).
Both win public3 narrowly and lose2; no short mean improvement. Retain fixedrefine64
as evaluated candidate; no new source, allocations, or submission change.

EXP118 local25/26validation and both campaigns' accounting remain pending transfer.
Both targeted archives final-row-20260913-093217.tar.gz (118,475136bytes) and
terminal-evidence-20260913-093218.tar.gz (120,327680bytes) timed out after300seconds;
failed exit receipts are retained. Do not use these partial archives. Both remote
roots remain retained. No scheduled or running successor GPU jobs in these campaigns.
Evidence: run_data/exp120/observation-20260913-0752.json (observed09:30UTC),
run_data/exp120/full-panel-comparison-20260913.json and
[panel review](docs/research/2026-09-13-refinement-panel-results.md).

## September 12, 14:30 CEST: first two public four-hour endpoints; short tests running

Authenticated exact remote read verified EXP120 science2871248/2871250 RUNNING.
Block0 completed successfully on both lanes: refine64 public2 .14957688745460362,
public3 .3573947946635251, mean .25348584105906435. These are worker-validated
full14400-second endpoints with retained raw SHA receipts; local full arrays/raw
validation remains pending transfer. Current block1 deep64/wide128 public2 scored
starts13:53:03/13:53:01CEST; first1h endpoints expected14:53CEST/20:53Shanghai,
then paired public3 short tests and remaining eight public4h runs.
Evidence: run_data/exp120/observation-20260912-123048.json.

Official rank4 on these exact publiccases scored .1508238417/-.0423534314,
mean .0542352052. We are approximately tied on case2 but substantially worse on3.
Seven published participants have lower means on these two cases, which is only
a two-case numerical comparison, not a ten-case rank. A100 versus officialH100
and missing official base hashes remain comparability limits. At1h case3 ours
.4390659174 was close to rank4's sampled .4443835914; the large final gap arose
later. Do not extrapolate a close short prefix into full-budget equivalence.
Derived evidence: run_data/exp120/two-case-4h-diagnostic-20260912-1231.json.

EXP118 remains25/26 locally validated pending targeted final-row transfer
run_data/exp118/final-row-20260912-1231.tar.gz; require its success exit receipt
and archive integrity before use. Earlier failed or partial artifacts
must not be treated as captures. No source, portal or GPU scheduling changes.

## September 12, 13:51 CEST: both EXP120 allocations running; result reads denied

SSH briefly worked for the exact queue check at11:51:25UTC: science2871248 and
2871250 RUNNING, ownergfh527/accountgehler/partitiona100-galvani, elapsed4:10:41.
Both subsequent result-summary and targeted118final-row downloads were denied
keyboard-interactive authentication. No new endpoint or current block verified;
do not infer completion from the expected13:48endpoint. EXP118 remains25/26
locally validated, all26 validated by cluster. No remote mutation or accounting.
Evidence: run_data/exp120/observation-20260912-1151.json. The zero-byte failed
run_data/exp118/final-row-20260912-1152.tar.gz has an exit255 receipt and is unusable.

## September 12, 13:27 CEST: 25/26 EXP118 rows locally verified; observation expired

One bounded SSH attempt failed keyboard-interactive authentication. Current EXP120
progress is unavailable; last verified state remains both scoring at10:02CEST.
No schedule-based inference, GPU interruption, relaunch or accounting change.

The targeted transfer ended incomplete, but complete members for10/a,10/b,11/b
were recovered locally and passed the frozen runtime/base/trace/retained-array
validators. Each raw SHA matches the cluster endpoint receipt. Together with the
previous22 validated rows,25/26 are locally verified. Combined398 win .1932581003
versus .2044242716 is now locally validated;399 incumbent .1081434188 also passes.
Only399 refine64 result/arrays remain missing for local full closure. Its cluster
validated score .1064833876 and gate-pass report are unchanged from the user update.
No new performance result to notify. Keep both118 reservations until closure and
preserve120 reservations. Evidence:
run_data/exp118/partial-terminal-validation-20260912-1127.json
run_data/exp118/observation-20260912-1127.json

## September 12, 10:02 CEST: refinement gate passed remotely; EXP120 scoring

EXP118 exact science2869122/2869124 and smokes2869121/2869123 are
COMPLETED0:0, queue empty. New fresh399 full4h refine64 loss .1064833876 versus
submission213 .1081434188, delta-.0016600312. Together with fresh397,
primary mean .1999455779 versus .2608544487, delta-.0609088708; both wins.
Frozen cluster endpoint validator and both EXP120 predecessor validators report
all26 valid and development_gate_passed=true. Combined398 full4h .1932581003
versus .2044242716 remains separate single-topology evidence.

Local full raw validation of new10/11 is pending: both bulk captures timed out.
Retained exact endpoint/scheduler/progress hashes and caveat:
run_data/exp118/observation-20260912-0802.json. Partial captures have no capture.json;
do not treat them as full snapshots. Targeted read-only transfer is in
run_data/exp118/terminal-targeted-20260912-0810/science-results.tar.gz;
verify transfer exit/archive completeness before using. Earlier new-results.tar.gz
was interrupted locally because it included unchanged packages; preserve as partial.
No remote run interrupted. EXP118 accounting still pending local closure; preserve
EXP120 reservations when closing only118.

EXP120 science2871248/2871250 RUNNING from09:40:44CEST; ownsmokes passed.
Both scored starts09:47:40–42CEST, public2/3 refine64. Local progress source,
assignment, base and A100 runtime checks passed;15minlosses .2747865320/.4520685628.
First4h endpoints expected13:47:40–42CEST/19:47:40–42Shanghai today. Ten-case
panel finish remains approximately08:30SundayCEST/14:30Shanghai, queue/overhead
permitting. No official-rank claim, promotion or submission213 change.

## September 12, 05:44 CEST: EXP120 fully scheduled behind running118

Exact new Galvani science2871248/2871250, ownsmokes2871247/2871249; all PENDING
and released. Live exact identity/nonce/dependency readback passed:
2871247 afterok2869122;2871248 afterok2871247;2871249 afterok2869124;
2871250 afterok2871249. Maximum2concurrentGPUs across both campaigns.
Full14run balanced plan is durably scheduled inside the two future allocations.
Source708ffbdc9ba7037028c37a610f059fcc81fb75ab72ec7957d9847457398cdbef,
archive7fc9d22a9ff704f7bbf80418ca7d58a039599a636d2a3a8f518f2327ead007e7.
Pointer run_data/exp120/prepared-repo/run_data/exp120/latest.json; capture
run_data/exp120/prepared-repo/run_data/exp120/capture-20260912-034345-228584.
Readback run_data/exp120/dependency-readback.json. Initial source transfer failed
before submission. Exactnonce absence was verified, data transfer resumed, final
archive/source hashes verified, then unchanged frozen post-upload controller
dispatch ran once. All four identity ledgers and final jobs.json are retained.
Never rerun deploy or resume_upload.py: scheduling is complete. Source is frozen.

EXP118 remains running. Block10 combined398reported full4hsuccess .1932581003
vsincumbent .2044242716, delta-.0111661713; this second-variant result is from
an exact remote summary, not yet a newly retained full raw-validation capture.
Primary refine64secondfresh399 remains the final118test, expected09:40CEST.
Known fully validated refinement397win remains-.1201577104. Do not combine these
different variants into one two-case confirmation claim.

EXP120 estimates: start after118~09:40Saturday; two new shortvariant panels
finish~16:00Saturday; full10case4hrefine64mean~08:30SundayCEST/14:30Shanghai.
Round2deadline savedportalreceipt: SundaySeptember13 13:59CEST/19:59Shanghai.
Queue delay can reduce margin; no calendar admission cutoff. No portal mutation.
When118closes, account/release only118reservations and preserve120queued/running
reservations. Capture each campaign from its own prepared root, never MAIN116R.

## September 12, 05:40 CEST: approved EXP120 successor staged; transfer recovery active

User approved balanced follow-ups: ten full4hrefine64publiccases plus four1h
deep64/wide128comparisons on public2/3.14runs,44scoredGPUh, two23h30allocations
plus own5minsmokes (47.166667allocationGPUh ceiling). Source708ffbdc9ba7037028c37a610f059fcc81fb75ab72ec7957d9847457398cdbef;136focused/controller/dependency checks
passed and defaultrefinement numerical/source equivalence to118verified. Read
docs/research/2026-09-12-refinement-public-panel.md and prepared120preregistration.

Each new smoke will depend afterok on its matching118sciencejob; each newscience
follows its smoke. Maximum2concurrentGPUs despite retaining both campaigns
reservations. Old118rows remain untouched until exact terminal accounting.
Pointer run_data/exp120/prepared-repo/run_data/exp120/latest.json exists with
empty lanes as of05:40: NOT YET SCHEDULED. Initial90MiBsource transfer timed out
before any dispatch; exactnonce absence and no dispatch/identity records verified.
Data-transfer recovery resumes the same source/root and will execute only the
unchanged post-upload dispatch body once. Do not rerun deploy or duplicate attempts.
Recovery helper: run_data/exp120/resume_upload.py; first helper attempt interrupted
locally before dispatch to fix its missing pointer binding, raw log retained.
No cloud job was cancelled. New archive7fc9d22a9ff704f7bbf80418ca7d58a039599a636d2a3a8f518f2327ead007e7.

Expected finish~08:30SundayCEST/14:30Shanghai if successor starts promptly;
Round2deadline savedportalreceipt is13:59CEST/19:59ShanghaiSundaySeptember13.
No calendar admission cutoff; queue delay may move finish past deadline.
No authorization to replace submission213.

## September 12, 05:08–05:13 CEST: SSH restored; first fresh refinement win verified

Exact EXP118 science2869122/2869124 remain RUNNING; 22/26 science runs complete,
two currently scoring block10 and two remaining in block11. All22 completed raw
results, retained arrays, runtime/source/ZIP/base gates and frozen selection were
independently validated after complete hash-verified transfer. No failure rows.
Refine64 won both1hpublicscreens (mean delta-.0365816478); donor64 mean+.0561717705;
combined approximately tied (-.0002598410) on its different panel. Publiccase2
replica spread .0112195099. These are prioritization results, not hidden-rank claims.

First full4hfresh397: refine64 .2934077682457409 vs incumbent .4135654786232956,
delta-.12015771037755474; paired scoredstartskew4.33seconds. This is one valid
fresh endpoint win. Primary two-topology development gate is not complete.
Block10 combined/fresh398 vs incumbent ends05:34:37 /05:34:32CEST. At exact3h
checkpoint .2656305084 vs .2789629678: provisional lead, not final4hresult.
Then same refine64 candidate gets full4hfresh399, expected finish09:40CEST.
Submission213 remains finalRound2; all new evidence targetsRound3. No resubmission,
cancellation or new allocation. Evidence/review:
run_data/exp118/prepared-repo/run_data/exp118/capture-20260912-030849-774351
run_data/exp118/overnight-review-20260912-0308.json

## September 12, 04:49 CEST: observation blocked by expected SSH expiry

One bounded EXP118 capture attempt was denied by keyboard-interactive SSH
authentication. Current job states/results are unverified; last successful live
capture remains September11 11:41CEST (both block0 replicas scoring). Do not infer
progress from the timetable. Existing Slurm allocations do not require SSH, so
this observation failure is not evidence that they stopped. No remote mutation,
resubmission, cancellation or accounting. Keep monitoring; do not repeatedly ask
for MFA during the user's flight. Evidence: run_data/exp118/observation-20260912-0249.json.

## September 11, 11:41: autonomous transition verified; block0 scoring

EXP118 science2869122/2869124 remain RUNNING. Both passed mechanism checks
transitioned automatically to submitted-method publiccase2 replicas: laneA
11:39:25.852 CEST, laneB11:38:41.378 CEST. Full1hendpoints expected12:39:26 /
12:38:42. Capture hashes, runtime gates, exact job/source/ZIP, separate seeds,
zero entry evaluations, paired base identity and probe/scored identities verified
locally. No lane failure rows. Capture:
run_data/exp118/prepared-repo/run_data/exp118/capture-20260911-094115-753637.
Monitoring moves to30minutes; timetable remains on track. No new result or gain
claim; no user action required.

## September 11, 11:34: both EXP118 mechanism checks passed

Both complete 600-second combined-method checks succeeded. Independent local
read_result validation verified raw results, retained arrays, source and mechanism
gates for both lanes. Losses .4963457797182233 and .4796780821143932 are mechanism
checks, not comparative gains. No lane failure row was present. Block0 scoring
start was not yet present at capture; automatic coordinator transition is next.
Evidence: run_data/exp118/prepared-repo/run_data/exp118/capture-20260911-093417-678886.
Estimated complete timetable is in docs/research/2026-09-11-flight-window.md and
run_data/exp118/timetable-20260911.json; final paired endpoint approximately09:35
Saturday CEST, subject to actual warmup/barriers. All work targets Round3.

## September 11, 11:32: Round 2 final; current running campaign targets Round 3

The user now designates submission 213 as the final Round 2 entry. All new
performance research targets Round 3; do not replace the Round 2 upload. There is
no user-imposed calendar admission cutoff for future experiments.

Live exact capture at 11:29 confirms EXP118 science 2869122 and 2869124 RUNNING,
started 11:15:48 and 11:16:12 CEST. Own smokes 2869121/2869123 COMPLETED, exit 0:0.
Both combined-method 10-minute checks are scoring, started 11:23:47 / 11:23:11;
terminal mechanism validation is still pending. Full 26-run plan, including all
three four-hour fresh comparison pairs, is already inside those allocations.
Expected completion approximately Saturday 09:00–10:00 CEST, depending on setup
and barriers. Each allocation is capped at 23h30 from actual start. Its frozen
EXP118 code also retains the September 12 11:00 absolute limit; do not claim this
was removed from running code. Current starts leave room for the complete plan.

The earlier queue estimate of 13:18 was superseded by actual scheduler starts.
EXP119 pending-only replacement dry-run refused before any cancellation: the
old smoke had already completed and aged out of scontrol; authoritative sacct
and retained verified identities then confirmed both science jobs are RUNNING.
No cancellation, replacement deployment, new nonce or extra allocation occurred.
EXP119 is superseded unlaunched preparation; never deploy or invoke its pending
cancellation helper. Preserve active EXP118 source 9029647e and exact root.
Evidence: run_data/exp118/prepared-repo/run_data/exp118/capture-20260911-092922-369281.
Observe only these exact jobs; follow-up decisions execute on cluster without SSH.

## September11 11:14: EXP118 full flight-window queue submitted

Exact Galvani science2869122/2869124, own smokes2869121/2869123, source
9029647ebcea6483139373231b6e9a3f444180c0b612e7ada7021fd6bad1fc60.
Pointer run_data/exp118/prepared-repo/run_data/exp118/latest.json. Archive
 e8537d0dec31855e2b56326dd6ed14ba230ed7acfa6314214b6b7e827bbcfd86.
Two oneA10023h30allocations contain the full26run sequence, including three new
initialization variants and three4hfresh paired comparisons. Maximum2GPUs,
47.166667newallocationGPUhreservation, absolute11:00CEST September12cutoff.
Deployment completed through heldidentity/persist/readback/release controllers.
GPU startup and first10mincombined mechanism check not yet verified.

EXP116R is CLOSED/accounted, failedrootretained. Both full1hprefixes pass the
separate exact known-validator-defect review: canonicalA0.4375184727155639,
repeatB0.43325137452045115, spread0.0042670981951127285. Raw FAILED verdicts
preserved. Exact7990allocationGPU seconds charged once, reservations released.
Main run_data/exp116r/calibration-closure.json. Never remotelypoll/retry/clean/debit
these closed116Rjobs again. First close invocation used a relativecapturepath and
failed only while constructing finalmanifest; repeating with the actual absolute
capturepath reused identicalreview/accounting and completedclosure without duplicate
debits. EXP117remains unlaunched/superseded; its reviewedhelper is now frozen closureevidence.


## September11 10:55: SSH restored; EXP118 waits for current calibration endpoint

Live preflight confirms Galvani/gfh527/gehler/normal and A100partitionUP with
three-daymaximum, permitting the23h30plan. Only current116Rscience2868917/2868919
is in the userqueue. No new118job yet. Same testedsource9029647e; archive roundtrip
verified, artifactdoctor valid. Next: at/after11:12 capture and exactly close116R,
then submit118and verify initial10mincombined mechanism checks. No extraapproval.


## September11 10:52: EXP118 locally ready; SSH expired, not scheduled

Source9029647ebcea6483139373231b6e9a3f444180c0b612e7ada7021fd6bad1fc60;
123focused/controller checks pass. Exact397/398/399reuse audit passes. Read
run_data/exp118/README.md for reviewed closure then launch commands. The10:49live
preflight was rejected by SSH keyboard-interactive authentication; user asked to
reauthenticate. NO EXP118 jobs/reservations/nonces yet. Need valid116Rterminal
closure after11:11 plus restoredSSH before12:00initialadmission. Two23h30science
allocations will then contain the entire sequence without further SSH or laptop.
Do not describe prepared runs or heartbeat as scheduled GPU work.


## September11: 24hour flight-window extension; EXP118 preparation active

User explicitly requests new performance experiments through approximately
September12morning while flying to Shanghai, with no assumption of SSH/internet.
UNLAUNCHED117 is superseded; do not deploy it. New isolated EXP118 preparation:
run_data/exp118/prepared-repo. Read its lab/public_panel/preregistration.md and
docs/research/2026-09-11-flight-window.md. Two durable23h30science allocations,
maximum2GPUs, hardcutoff11:00CEST September12, latestinitial12:00September11.
First10mincombined mechanism check, publiccache plus three initialization variants,
then three full4hpaired runs on fresh397/398/399. Frozen adaptive priority chooses
two candidates for full tests; no automatic upload. Submitted213 remains fixed.
NOT SUBMITTED YET. Current116Rcontinues unchanged until firstcaseend11:11:08;
exact reviewed calibration closure is still required before new deployment.


## September11 10:22: both calibration prefixes scoring; checked continuation prepared

EXP116R science2868917/2868919 scored starts10:11:07.871/10:11:07.631CEST;
first endpoints11:11:08. GPU probes, exact public base, runtime and fresh process
identity checks pass. Startup receipt run_data/exp116r/scored-start-validation.json.
Latest10:21capture shows both continuing evaluations on public case1.

Native screen warmup exceeded40GB and recovered with its existing batch8 path.
Our generic EXP116R terminal phase checker is expected to reject that recovered
warmup after the full1hprefix. Do not edit running/frozen source. Existing native
lab/public_reference/phases.py already handles this case correctly; EXP117uses it.
Full raw prefixes will be separately reviewed against all original validity gates,
while original FAILED terminal verdicts remain FAILED. No performance claim yet.

EXP117 remaining-case continuation PREPARED, not submitted: source10a8d897c49d54ad73f2dcc5b4730bd123ac93598d8c6474bdf7095e9b2e498e,
117focused/control-plane tests pass. Read run_data/exp117/README.md for exact
capture, reviewed calibration closure and new deployment steps. Preparation in
run_data/exp117/prepared-repo preserves MAIN scientific/source and current runs.
Continuation only after two complete validated prefixes, exact terminal accounting
and released reservations; failure denies launch. Then10prefixes across2GPUs,
case2repeated plus remaining8cases, target completion around17:00CEST depending
on actual starts/compilation. Latestfirstscore12:30, hardcutoff19:00. Existing
heartbeat will perform review and continuation; no extra user approval needed for
this reviewed bounded continuation within the requested benchmark setup.

## September11 10:05: revised EXP116R submitted; GPU startup pending

New exact smoke2868916/science2868917 and smoke2868918/science2868919;
source e6d7385c118240f772094ecad8942399d91cf1bb5382ca259bfcc925449128e2. Pointer run_data/exp116r/latest.json;
archive2981100b656ad3ec03add0f4046f425e3ff451b90bd11f71a8c28786f6f87da1.
Same exact submission213 and public-panel budgets.114focused tests including
cross-backend identity regression and required Slurm-controller tests pass;
artifact/doctor and compilation pass. Original failed116is closed/accounted
with its remote evidence retained, not retried or cleaned. New two-lane
reservation15.166667GPUh. GPU probe/scored startup not yet verified.

## September11 10:03: EXP116 probe failure retained; reviewed EXP116R repair

Both initial science jobs2868905/2868907 failed before scoring at the metadata
identity gate. All four exact jobs terminal, queue empty,377GPU seconds charged
once, reservations released. Failed remote root deliberately retained; never
retry/redeploy/poll116 again. Receipt run_data/exp116/failure-closure.json.
The earlier finish estimates are withdrawn. No candidate or public-reference
performance conclusion follows from this infrastructure failure.

Local reconstruction of previously validated GPU case396 reproduces its exact
base hash/seeds but different diagnostic random population/fork byte hashes.
Evidence run_data/exp116/cpu-gpu-diagnostic-identity.json. EXP116 incorrectly
required all identity fields to match across CPU/GPU. Revised EXP116R requires
exact base+seeds across hosts and full identity equality within each GPU
probe/scored pair, retaining actual reconstruction before validation. Same exact
submission213, same10public cases/12prefixes/budget; new source/nonces/root under
run_data/exp116r/. Reviewed repair and regression tests; not yet deployed.
Original116frozen source remains under its original deployment/repo.

## September11 09:56: EXP116 allocations running; runtime installation

Two exact science jobs 2868905 and 2868907, with own smoke jobs 2868904/2868906, are
submitted on Galvani usergfh527/accountgehler/a100-galvani. Source 4bee8d65838513f1110551182a53f15c8554dadb2a7dc5c294c0d29442552a61.
Pointer run_data/exp116/latest.json; frozen local archive and extracted source
under its local_root. Twelve1h prefixes of exact submission213 across ten public
seed pairs, first two duplicated across lanes. Latest scored admission11:30CEST,
absolute19:00cutoff. Two allocations reserved, maximum15.166667GPUh including
smokes. No third GPU or automatic replacement. Exact captures confirm both science allocations RUNNING and both own smoke
checks COMPLETED0:0 on A100-PCIE-40GB. Shared runtime installation underway;
actual scoring startup and GPU provenance validation remain pending.
Latest capture run_data/exp116/capture-20260911-075607-868079/.
Estimated first1hresults11:00–11:15CEST, whole panel16:00–17:00, subject to
actual scored starts. Five-minute startup heartbeat active.
903tests pass, artifact checks/doctor and compileall pass. The audit exposed old
wall-clock-dependent tests and stale graph/manifest paths; fixtures and local
metadata were corrected without changing the submitted ZIP or scientific87cacf80.
Research priorities: docs/research/2026-09-11-public-panel-and-blind-spots.md.

## September11 09:50: hotspot restored SSH; EXP113/114 closed

Exact terminal capture validates all four jobs COMPLETED0:0. EXP114 two-hour
prefix on396 favors submission213 mixed0.2992055275694845 versus native
0.34348609914031825, delta-0.04428057157083376. This is not a4h endpoint.
EXP113 retention remains a valid large negative. Both exact allocations cleaned
after local hash retention;44,799allocation GPU seconds charged once, cumulative
275.2261111111111GPUh. No active reservations. Never remotely inspect, debit or
clean113/114 again. Closure: run_data/exp116/predecessor-closure.json.

User requests public-seed baseline-cache validation and follow-up research.
EXP116 protocol lab/public_panel/preregistration.md: exact submission213 on all
ten public Round1 seed pairs plus two independent-allocation repeats,12one-hour
prefixes across two A100s, nominal4h schedule retained. All ten metadata bases
reconstructed with zero Objective evaluations, no donor overlap, complete
canonical coverage. Local NumPy pinned2.4.6 in isolated metadata runtime.
Launch tests and preparation ongoing; no new job submitted yet. EXP115 remains
unlaunched and superseded. Submission213 ZIP unchanged.

## September 11: official Round1 comparison artifacts ready

User requested comparison plots for all participants. Created an interactive
all43method selector, all430run heatmap, five PNG/SVG figures and five-page PDF
in research_artifact/evidence/round1-comparison-20260911/. Pinned numerical
CSVs match the official release manifest;43means/SEMs reconstructed.
Read docs/research/2026-09-11-official-round1-comparison.md for findings and next
bounded research priorities. Rank4beats old submission on10/10official runs;
run2accounts for51.1%of mean gap, but remaining nine still average0.56676.
New submission213development evidence is plotted separately, never as an
official leaderboard score. Living research guide updated with this lesson.
Another bounded exact113/114capture failed at SSH banner exchange; endpoint
closure and new GPU launch remain blocked by connectivity. Reservations retained.

## September 11 09:07 CEST: Round 2 submission 213 uploaded

User explicitly authorized submission now and continued iteration, with work past
13:00 acceptable. Portal account s_boehler, active Round 2 phase13, created
submission **213** at09:06CEST; observed status **Submitting**, score pending.
Exact qualified EXP112 ZIP SHA256 b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c
was uploaded unchanged. User-edited method summary preserved; public-data box
checked. Attribution and MIT notice remain in the tested archive. Current manifest
updated; prior submission48 manifest preserved in submissions/history/.
Receipt run_data/exp112/submission-213-receipt.json and referenced portal snapshot.
Historical no-upload and unqualified/draft flags below are superseded by the
external qualification receipt and this explicit authorization; frozen ZIP unchanged.

EXP113 is a valid negative retention result; EXP114 terminal evidence is still
unverified. Last06:43capture showed both jobs running;08:59/09:00captures timed
out at SSH banner exchange. Preserve reservations until exact closure. EXP115
full and prefix preparations are UNLAUNCHED; old timing windows are superseded.
Do not deploy either until a revised prospective plan and predecessor closure.
User also supplied official released Round1 per-run/checkpoint data for analysis
and next-round experiment design. Keep submission213 fixed during that analysis.

## September11 06:47: EXP113 fails advancement; EXP114 running; extension to13:00

SSH restored. Full395paired original-archive validation passes; survivor retention
loss0.41168858115460977 vs currentmixed0.07199746423088715. Delta+0.3396911169237226
fails<=-.02gate. Keep qualified112candidate. Evidence run_data/exp113/block0-validation-20260911-0645.json;
report research_artifact/evidence/reports/exp113_result_2026-09-11.md.
EXP114 started automatically: native05:50:32.090374 and mixed05:49:46.505936CEST.
Both jobs2867817/2867819 RUNNING. Paired probes/runtime/full1024pool/16starts
and45.584438second startupskew pass. Endpoints07:50:32/07:49:47expected.
Receipt run_data/exp113/prefix-startup-20260911-0646.json; endpoint/recovery pending.

User extends authorized compute window to13:00CEST. New prospective plan
docs/research/2026-09-11-through-1300.md: EXP115 full4h native vs unchanged mixed
on fresh397, target08:00–12:00, latest09:00start, twoGPUs max. Prepare isolated
source/audit/tests now; not yet prepared/submitted/reserved. Existing113/114source
and08:00deadlines remain unchanged. Preserve qualified112ZIP; no upload authority.

## September11 06:40: SSH expired again; endpoint/transition unverified

A bounded exact successor capture at06:39:47CEST failed keyboard-interactive
authentication after the earlier successful refresh. Last remote evidence is
04:57: both science jobs RUNNING. Full395results and automatic396prefix transition
are now due but unverified; do not infer completion or failure. User needs to
refresh `ssh mlcloud-galvani` again. Submitted controllers are independent of SSH.
No new launch, cancellation, cleanup or accounting. Frozen112qualified artifact
and evidence remain local. Preserve113/114reservations until exact accounting.

## September11 04:27: SSH restored; both overnight lanes scoring normally

Exact jobs2867817/2867819 RUNNING, own smokes completed0:0. Both scored starts
met01:45admission: laneA01:43:07.534582, laneB01:44:31.702116CEST. Full endpoints
expected05:43:08/05:44:32, then frozen two-hour396prefix; latest start06:00.
SSH outage affected observation; both jobs continued. No redeployment or retry.

Original-archive startup checks pass: both numerical probes/runtime compatibility,
full1024pool and16selected starts match,84.167534second start skew, exact sources.
At04:23capture: A9583.7scoredseconds/79464eval; B9481.6seconds/79864eval.
First50%selection passes specified state contract: baseline clears16, challenger
clears8replaced slots and retains8survivor histories. Selection and32%/52%kicks
have100finite subsequent samples each. Full endpoint/complete age validation awaits.
Matched2h losses A0.4292851574687922/B0.4419780852351778; before first selection
can establish a benefit, so do not attribute that gap to survivor retention.
80%selection due04:55:08/04:56:32. Next useful observation after05:00.

Receipt run_data/exp113/startup-validation-20260911-0426.json, bound to prepared
run_data/exp113/capture-20260911-022325-973972.json SHA7f486fe939b9f4b4504c2c23f16c3eb30870687a3917fe9816ee1d37ccb57f75.
Read-only helper run_data/exp113/validate_startup.py is outside frozen source;
it validates current one-selection partial evidence, not full endpoint efficacy.
Keep30minute heartbeat and exact same jobs; qualified112package unchanged.

04:57capture confirms both jobs RUNNING. Baseline80%selection is observed with
44of100recovery samples; challenger captured just before its80%event. No failure
or endpoint claim. Retained prepared/run_data/exp113/capture-20260911-025640-721668.json.
Recheck full80%recovery on the next heartbeat; endpoints05:43/05:45 unchanged.

## September11 01:41: SSH expired; successor startup unverified

Exact successor capture failed after the multiplexed SSH connection broke. One
bounded retry reached Galvani but was denied keyboard-interactive authentication.
User must refresh `ssh mlcloud-galvani` for monitoring. Submitted jobs continue
independently with their frozen deadlines; last verified state remains01:32PENDING.
No failure, startup, cancellation or new submission inferred. Error receipts and
run_data/exp113/ssh-expired-20260911-0141.json retained. EXP112 qualified package
and all terminal evidence are already local. Preserve new reservations until exact
accounting can be retrieved. Do not repeat user notifications for unchanged auth.
One bounded01:46attempt again failed authentication; heartbeat reduced to30minutes
while awaiting access. Whether01:45scored admission was met remains unknown.

## September11 01:32: EXP112 qualified; overnight successors submitted

EXP112 full terminal/package validation PASSES. Candidate393loss0.17871455779643028
versus exactold0.42708498989417976; candidate394loss-0.24007248055240804 versus
exactold0.5767104896890766. Both fresh wins and mean<=.80old gate pass. Candidate
mean-0.03067896137798888 versus old0.5018977397916282; two development pairs only,
no hidden-rank claim. Report research_artifact/evidence/reports/exp112_terminal_closure_2026-09-11.md.
Terminal receipt run_data/exp112/terminal-validation-20260910-232834.json;
external qualification run_data/exp112/qualified-package-20260911-0132.json.
The same15member ZIP b2b3baf3 remains unchanged, including embedded draft flags.
Two fullA100 executions validated; H100 transfer unverified, upload not authorized.

EXP112 CLOSED: all four exact jobs completed0:0,58727GPU seconds charged once,
reservations released,45files per lane and source archives retained. Both exact
successful roots cleaned; cleanup-20260910-233032.json in each local deployment.
Never remotely poll, charge or clean112 again. Actual cumulative262.78194444444443GPUh.

EXP113/114 deployed from isolated source597f3c4a at01:30. Exact pointer:
run_data/exp113/prepared-repo/run_data/exp113/latest.json. Remote root:
/mnt/lustre/work/gehler/gfh527/learn2design/exp113-overnight-20260911-013002-597f3c4a.
LaneA smoke2867815/science2867817; laneB smoke2867818/science2867819.
Deployed archiveSHAb427257f3a9a8c2b41782c7a969d3a267654866a7ca02b0b1b8fe8a7782758a3;
source identity unchanged from review. Two future allocations reserved in MAIN.
All four jobs PENDING in capture-20260910-233048-507010.json under the prepared
run_data/exp113 directory. Own smoke/probe/scored startup validation remains.
Do not redeploy. Latest scored starts01:45/06:00; complete horizons, cutoff08:00.
Keep5minute heartbeat during startup; restore30minutes after both scored starts
validate. Package/report work proceeds alongside startup.


## September10: user extends overnight science through Friday08:00

New authorized plan: docs/research/2026-09-10-through-0800.md. Keep EXP112 frozen.
Prepare EXP113 now: a full4h paired performance attempt, current mixed candidate
versus the same mixture retaining unchanged survivor moments, fresh395 proposed.
Then EXP114: a2h native-versus-unchanged-mixed prefix on fresh396 proposed, with
nominal4h schedules and no efficacy promotion. Target01:40–05:40 and05:50–07:50
on two GPUs; new absolute cutoff08:00, superseding07:00 for successor work only.
Preparation is complete at22:34CEST: isolated successor source597f3c4a is frozen;
30 focused tests pass, and the retained source archive replays its identity and
freshness checks. Zero-evaluation395/396 reuse audit passes. Review:
run_data/exp113/review-20260910-2236/review.json. Main scientific87cacf80 remains
unchanged. These are prepared scheduled blocks, not yet submitted Slurm jobs.
Launch after EXP112 terminal evidence/accounting; commands and scope are in
run_data/exp113/overnight-handoff.md. Packaging proceeds alongside science.

Local package/attribution review passes23:30: all15ZIPmembers match frozen
source, the root defines only MyAlgorithm, static imports contain no forbidden
differometor import, and pinned public provenance/MIT attribution are retained.
Receipt run_data/exp112/offline-package-review-20260910-2330.json. The evaluated
ZIP remains byte-for-byte unchanged; full qualification is still pending and
will be an external receipt. This review does not establish H100 transfer or
authorize upload.

EXP112 second-arm progress passes Friday00:50: old393 at12219scoredseconds and
mixed394 at12110seconds; both exact science jobs remain RUNNING and candidate
package bytes match. The80%selection clears all16slots and passes all100 required
finite subsequent updates. Receipts:
run_data/exp112/second-arm-validation-20260911-0050.json and
second-arm-selection80-20260911-0050.json. Full endpoints remain01:26/01:28;
no paired qualification yet. Next action is terminal capture/validation/accounting
around01:28, then prompt successor launch before latest scored admission01:45.
No further routine partial capture is needed before terminal time.

## September10 21:33: first full endpoints pass; counterparts scoring

First full4h results rebuild successfully inside original source archives:
mixed393 loss0.17871455779643028 at139808evaluations; old394 loss0.5767104896890766
at70492evaluations. Candidate screen, mixed-age observations and all15package
files validate; exactold source validates. These are different topologies and
are not a paired efficacy comparison. Exact science jobs2866901/2866903 RUNNING.

Second arms pass explicit startup checks: old393 scored start21:25:46.196293CEST,
candidate394 start21:28:03.999905CEST. Candidate394 package matches the frozen
draft. Expected endpointsFriday01:25:46/01:28:04, then full lifecycle validation.
Receipts run_data/exp112/first-endpoints-validation-20260910-2135.json and
second-arm-validation-20260910-2133.json from scoring-start-capture-20260910-193038.json.
The first-endpoint helper only reads local retained captures and original archives;
it does not grant paired qualification or terminal accounting/cleanup authority.
No source change, additional launch, debit or cleanup.

## September10 21:00: final first-arm selection recovery passes

Both exact EXP112 science jobs remain RUNNING. Mixed393 passes partial checks at
12858scoredseconds/124888evaluations; control394 at12937seconds/63423evaluations.
Both candidate50%/80% selections cleared all16slots and each has100subsequent
finite updates. Nine clear events observed; package/source identities unchanged.
Receipts: run_data/exp112/first-arm-validation-20260910-2100.json and
first-arm-selection80-20260910-2100.json, capture scoring-start-capture-20260910-185840.json.
Next: first full endpoints21:23/21:24, validate retained results and explicit
second-arm startups. Full pairs forecastFriday01:30–01:40. No paired efficacy
decision, accounting, cleanup or new launch.

## September10 20:28: first selection and scheduled kicks validated

Exact EXP112 science jobs2866901/2866903 remain RUNNING. Both first arms pass
partial validation: mixed393 at10963scoredseconds/106536evaluations and control394
at11025seconds/54194evaluations. Candidate32%/52% scheduled kicks and50% selection
each have100subsequent finite updates; eight total clear events observed. Package
bytes still match the draft and old control source remains exact. Receipts:
run_data/exp112/first-arm-validation-20260910-2028.json and
first-arm-events-20260910-2028.json, from scoring-start-capture-20260910-182642.json.
Candidate80% selection is due20:35:46CEST; full first endpoints21:23/21:24 and
complete pairs forecastFriday01:30–01:40. No paired efficacy decision, source
change, additional launch, debit or cleanup.

## September10 18:21: both first arms scoring; closure helpers prepared

Explicit first-arm validation passes: mixed393 started17:23:46.396266CEST,
at3282scoredseconds/31952evaluations; control394 started17:23:14.172897CEST,
at3322seconds/16467evaluations. Candidate observed mixed-state/screen checks pass;
its retained package is byte-identical to draft-package-87cacf80.zip. Control
source remains exact submission48. Receipt:
run_data/exp112/first-arm-validation-20260910-1819.json. No efficacy comparison
yet. First endpoints21:23/21:24; complete pairs forecastFriday01:30–01:40CEST.

Exact EXP112 record_usage.py and cleanup_terminal.py are prepared outside the
frozen source. Both rebuild full archived terminal/package evidence before any
accounting or cleanup. Two focused tests pass: exact/idempotent charges preserve
unrelated reservations, and real partial evidence cannot charge or reach remote
cleanup. Receipt run_data/exp112/closure-preparation-20260910-1821.json.
No actual debit, reservation release or cleanup. Source87cacf80 unchanged.

## September10 17:24: both EXP112 own GPU probes pass

Both exact allocations pass their zero-Objective numerical/runtime/source/base
checks and leave the probe GPU context clean. Receipt:
run_data/exp112/probe-validation-20260910-1723.json. Old control394 began scoring
at17:23:14CEST; candidate393 progress was not yet present in this capture.
Complete explicit-arm startup/package checks remain for the next observation.
Full-pair forecast remains aroundFriday01:30–01:45CEST. Both reservations active;
no science-source changes or additional launches.

## September10 17:20: EXP109 passes; EXP112 allocations running

All four EXP109 full4h endpoints validate. Mixed beats native on387
(0.12479300964185751 vs0.17878308623246852) and388
(0.40944187154451755 vs0.4172119319516294). Mean delta−0.030880068498861442,
10.3625%lower mean loss: original both-win/mean-delta superiority gate PASSES.
The separate prospective reference floor also passes. This is two development
pairs, not significance or a hidden-rank prediction. Full report:
research_artifact/evidence/reports/exp109_terminal_closure_2026-09-10.md.

Exact EXP109 smokes/science completed0:0;46files per lane and original source
archives retained and validated. Charged59085allocated GPU seconds exactly once,
released both reservations, and cleaned only both successful exact roots;
nonce tombstones remain. Cumulative actual246.4688888888889GPUh. Never remotely
poll, clean or charge those closed roots again.

EXP112 source87cacf80 is promoted and frozen. Metadata/freshness and original
scientific identity checks pass; freeze and admission receipts are in
run_data/exp112. Both new exact one-A100/4CPU/32GB allocations are RUNNING:
393 smoke2866900/science2866901 (allocation start17:16:29),
394 smoke2866902/science2866903 (start17:18:50). Exact roots/pointers:
run_data/exp112/latest-393.json and latest-394.json. Both own smokes pass;
dependency installation and scientific probes/scoring startup remain in progress.
Reserved16science/17.666667allocationGPUh across the two lanes. Candidate393 then
old; old394 then candidate. Forecast full pairs aboutFriday01:30–01:45CEST,
pending actual scoring starts. No further deployment or retry of these pairs.

Promoted tests exposed a local test-isolation bug: the missing-freeze test called
live393deploy after freeze existed. It dispatched the approved exact source and
controller; those same recorded jobs were retained and reserved. Fixed the test
to use a temporary root, fixed test clock and fail on network access. Twelve other
submission/package tests passed and the isolated repaired test passed. No science
source changed. Incident: run_data/exp112/test-isolation-incident-20260910-1718.json.

## September10 16:49: final selection recovery and refreshed preparation checks pass

Both EXP109 second arms pass partial validation at13494/13475scoredseconds,
123696/122696evaluations. Both80percent selections clearall16slots and have100
subsequent finite updates. Receipts under run_data/exp109:
counterpart-validation-20260910-1647.json and
counterpart-selection80-validation-20260910-1647.json. Jobs remain RUNNING;
full endpoints17:00/17:01CEST. Full validity and efficacy still pending.

EXP112 read-only source/draft review passes again at16:47, source fingerprints
unchanged. Freshness audit144652 initially flagged the two local preparation
patches. Their only matching content is the exact bases.json addition, bound to
both recorded preparation receipts. patch_freshness.py verifies that exact hunk
and rejects any match elsewhere in a patch; one focused regression passes.
The complete refreshed audit144830 passes with no unexpected matches or donor
overlap. Both audit receipts remain retained; no seed or scientific source changed.
Use run_data/exp112/prior-use-audit-20260910-144830.json and
promotion-source-review-20260910-1647.json as current preparation evidence;
recheck before promotion as required. No launch, final freeze, debit or cleanup.

## September10 16:15: final selections observed; recovery coverage pending

Exact EXP109 jobs2865285/2865287 remain RUNNING. Partial checks pass at11587/
11583scoredseconds and106344/105584evaluations. Both80percent selections cleared
all16slots; the captured histories contain37/34finite subsequent updates, so the
required100sample recovery check is still pending. Recheck on the next heartbeat.
Receipts under run_data/exp109: counterpart-validation-20260910-1614.json and
counterpart-selection80-observation-20260910-1615.json. Full endpoints remain
17:00/17:01CEST; no efficacy decision or resource/source change.

## September10 15:43: monitoring checkpoint and launch handoff prepared

Both exact EXP109 counterpart arms remain valid in partial checks at9627/9615
scoredseconds,88424/87688evaluations. No new efficacy or selection decision;
80percent checks remain16:12/16:13 and full endpoints17:00/17:01CEST. Receipt:
run_data/exp109/counterpart-validation-20260910-1543.json.
run_data/exp112/launch-checklist.md records the concrete terminal retention,
separate reference-floor gate, accounting/cleanup, guarded source promotion,
freshness/freeze and sequential exact-reservation handoff. No step has executed;
both source fingerprints and all resource reservations remain unchanged.

## September10 15:10: second50percent selections pass

Both exact EXP109 counterpart arms pass partial validation at7611/7592seconds
and69944/69248evaluations. Each50percent selection clears all16slots with100
subsequent finite updates. Receipts under run_data/exp109:
counterpart-validation-20260910-1508.json and
counterpart-selection50-validation-20260910-1508.json. The80percent selections
remain due16:12/16:13; endpoints17:00/17:01CEST. No efficacy decision yet.

Future EXP112 validate_progress.py now accepts an explicit arm index and checks
only the exact frozen393/394 deployments inside their archived source. It checks
the old comparator's source separately from candidate mixed-state/screen/package
integrity. One test rejects actual EXP109 evidence without writing a result;
embedded validator compiles. Successful EXP112 runtime validation still awaits
its own jobs. This is a partial monitor, not full endpoint/package qualification.
Main scientific source and prepared package remain unchanged; no new resource.

## September10 14:36: second scheduled-kick recovery passes

Both exact EXP109 second arms pass partial validation at5538/5512scoredseconds
and50904/50272evaluations. Each has four observed clears and400finite updates;
the scheduled32% kick has100subsequent finite updates in each. Receipts:
run_data/exp109/counterpart-validation-20260910-1434.json and
counterpart-kick-validation-20260910-1435.json. Selection gates remain ahead at
15:00/15:01 and16:12/16:13; full endpoints17:00/17:01CEST. No efficacy decision.

Read-only EXP112 verify_preparation.py checks all17 original/prepared file hashes,
the complete fingerprint difference and portable draft identity. Two focused
tests cover conflicting workspace edits and missing prepared source. Actual
source review passes: promotion-source-review-20260910-1436.json. This does not
admit a launch; full closure, reference floor, accounting/cleanup, refreshed audit
and final freeze remain required. Main source3c0b017c and prepared87cacf80 intact.

## September10 13:58: counterpart partial checks pass

Exact EXP109 capture succeeds after renewed SSH login. Native387 and mixed388
pass partial source/runtime/clock/count/age checks at3468/3388scoredseconds,
31872/30912evaluations. Each has one observed clear and100finite subsequent
updates. No paired efficacy decision; full endpoints remain17:00/17:01CEST.
Receipt: run_data/exp109/counterpart-validation-20260910-1358.json.
EXP112 remains prepared and conditional; no source promotion or new resource.

## September10 13:26: first endpoints validated; counterparts scoring

SSH observation failed13:10; user renewed login and exact capture succeeded13:18.
Full first results validate: mixed387 loss0.12479300964185751 (132152evals);
native388 loss0.4172119319516294 (130856evals). Different topologies: no paired
performance conclusion. Counterparts started13:00:11/13:01:12 and passed startup
checks. Both paired1024candidate pools and16selected starts match exactly.
Expected full pairs17:00/17:01 plus closure. See
research_artifact/evidence/reports/exp109_first_endpoints_2026-09-10.md.

Exact EXP109 record_usage.py helper is prepared/tested under shared usage.lock;
full retained revalidation is required before charge/release. Two tests cover
idempotence, unrelated provider/reservation preservation and actual partial
evidence denial without ledger mutation. No debit, release or cleanup executed.

EXP112 prepared source87cacf80 supersedes provisional e7fe8a17. Candidate arm now
loads its portable entry class; worker/runner/terminal verify and retain the
archive.44focused method/package/native checks pass; prior104controller checks
remain applicable. Scientific modules/assets are unchanged. Exact public source
and asset Git blobs match commit8a9fa0f41bc922d88beeb007c6ac232a26eb4651 with
its MIT notice; draft includes licence and provenance. This is still unqualified,
with actual GPU package execution and full candidate comparison pending.
Current pointer run_data/exp112/current-preparation.json; receipt1327 and updated
prepared-changes.patch bind17paths. Draft-package-87cacf80.zip SHA
b2b3baf3e7acf3d6f87e3bcfd4138cd0b0526bfdfb47dc63d581039f202ff35c.
No final freeze or EXP112 resource. Main running source3c0b017c remains unchanged.

## September10 12:38: both selection checks pass; EXP112 adapter and draft prepared

At12:21 both EXP109 first arms pass partial source/runtime/clock/count/age checks
at12307/12256scoredseconds and113024/111576evaluations. Both50% and80% selections
clear all16slots and have100subsequent finite observed updates in EACH arm.
No full endpoint or paired efficacy decision yet. First endpoints12:55/12:56,
full pairs about17:00–17:15. Receipts explicit-arm-validation-20260910-1222.json
and selection-validation-20260910-1223.json under run_data/exp109.

EXP112 is implemented/tested in isolated run_data/exp112/prepared-repo. Prepared
source e7fe8a17 is provisional. Native candidate scientific modules remain exact
EXP109 bytes; control.py is byte-identical submission48.50method/regression,
104controller and one isolated-package tests pass. Actual incomplete EXP109 raw
capture is denied by the original full lifecycle validator. Fresh393/394 metadata
and exact reuse/donor audit pass with zero evaluations. No final freeze or resource.

Draft archive run_data/exp112/draft-package-e7fe8a17.zip loads outside checkout,
resolves assets, matches exact scientific hashes and recreates state per topology.
It remains unqualified: no fresh dependency installation, actual Objective/GPU
package run, efficacy approval or completed licence/contribution review.
Preparation record run_data/exp112/preparation-20260910-1239.json and reviewable
prepared-changes.patch retain15changed paths with original/prepared hashes.
Main running source3c0b017c is unchanged. Next: exact EXP109 accounting helper,
first/counterpart endpoint capture, and package review/real smoke preparation.

## September10 11:48: submission-first objective and Friday delivery

The user requires an attributed modified submission with approximately native
rank4 performance AND a large gain over submission48; strict rank4 superiority
is a stretch goal. Beating the old submission alone is insufficient. Keep running EXP109 and its original
gates unchanged. Prioritize new EXP112 full4h candidate-versus-old pairs on
prospective fresh393/394 for the next two-lane window only after EXP109 validity
and the new prospective reference-performance floor pass: candidate mean<=1.10
native mean and each paired loss<=1.20*native, positive native scores. This is an
engineering tolerance, not a significance test; original superiority gate stays. EXP110/111 automatic
branches are superseded; preserve their preparation, do not launch them.

Candidate is the unchanged EXP109 fixed eight/eight clock mixture, selected
before full endpoints. EXP112 has a prospective both-win/20% mean-reduction gate,
not a claim that our modification beats native or a statistical confirmation.
Protocol is specified; adapter, freshness audit, portable package and source
freeze remain to prepare. No new job or reservation. Main science source unchanged.

Target Friday08:00 review-ready,08:00–09:00 submission; science cutoff07:00.
Official phase13 reverified11:45CEST: Round2 SundaySeptember13,13:59CEST/19:59China.
China extension is conditional on access and a revised plan, not automatic.
See docs/research/2026-09-10-submission-first.md and
docs/research/2026-09-10-exp112-submission-comparison.md.

## September10 10:43: scheduled-kick recovery passed; selection checks next

Both EXP109 first arms remain RUNNING. Partial frozen-source/runtime/count/clock/
age checks pass at6385/6354scoredseconds and58704/58016evaluations. The scheduled
32% kick and100subsequent finite updates are observed in both. Full selection
coverage remains pending at10:55/10:56 and12:07/12:08. First full endpoints12:55/
12:56 and complete-pair forecast17:00–17:15 unchanged. No efficacy decision.
Receipts: run_data/exp109/explicit-arm-validation-20260910-1043.json and
scheduled-kick-validation-20260910-1044.json.

EXP109 terminal validation now exposes a reusable read-only validator, and its
exact-root cleanup helper is prepared with fresh full revalidation before any
remote mutation. Both deny incomplete/absent terminal evidence in local checks;
no cleanup or debit has executed. Receipt closure-preparation-20260910-1047.json.
EXP111 prospective survivor-moment retention is documented as the alternative
only if all EXP109 evidence is valid but its gate fails. This is an existing
public option ablation, not a novel optimizer claim. Implementation/freeze remain
pending; no resource. Prefer prepared EXP110 replication if the mixture qualifies.
See docs/research/2026-09-10-exp111-survivor-state.md.

## September10 10:10: EXP110 prepared in isolation; EXP109 continues

At10:03, EXP109 first arms pass partial source/runtime/base/count/clock/age checks
at4012/3994scoredseconds,36864/36488evaluations. Each has two observed clear events
and200finite post-clear samples. Scheduled32% kick and both selections remain
ahead; first endpoints12:55/12:56, full pairs17:00–17:15 unchanged. Receipt:
run_data/exp109/scoring-start-validation-20260910-080256.json.

Conditional EXP110 orchestration is implemented/tested in
run_data/exp110/prepared-repo, leaving current EXP109 source3c0b017c unchanged.
Prepared source8ad9cd68 is NOT a final freeze. Candidate/native scientific files
match EXP109. Fresh389/390 zero-evaluation metadata and exact prior-use/donor
exclusion audit pass.30stage/native tests and111controller/admission tests pass;
actual incomplete EXP109 evidence is rejected before deployment. No EXP110 job,
reservation or campaign freeze exists. Preparation receipt and reviewable patch:
run_data/exp110/preparation-20260910-1010.json and prepared-changes.patch.

Before launch: full EXP109 qualification, refreshed freshness audit, controlled
promotion of prepared orchestration only after EXP109 closes, final source freeze,
released reservations and live preflight. Do not deploy from the main checkout's
old stage or modify its running source early. First/terminal EXP109 capture and
validation utilities remain ready. Further local preparation should cover the
explicit counterpart-progress validator and prospective alternative if EXP109
fails; no speculative or third-lane science.

## September10 09:27: both EXP109 first arms scoring and partially validated

Mixed387 started08:55:29CEST; native388 started08:56:20. Exact science jobs
2865285/2865287 remain RUNNING. Frozen-source/runtime/base/zero-entry/count/clock,
1024screen/16start shapes and current correction-age observations pass at
1883/1814scoredseconds,17296/16568evaluations. No clears yet; scheduled kick and
both selections remain ahead. Native screened-warmup OOM recovery is observed
and accepted by the frozen mechanism contract; this is not an allocation failure.
First full endpoints12:55/12:56; complete opposite-order pairs around17:00–17:15.
No efficacy decision. Receipt: run_data/exp109/scoring-start-validation-20260910-072720.json.

First-endpoint and terminal capture/validation utilities are prepared locally
under run_data/exp109. Negative checks reject incomplete evidence; full successful
validation awaits real endpoints. EXP110 conditional fresh389/390 replication
is specified in docs/research/2026-09-10-exp110-conditional-replication.md, requiring
EXP109's unchanged gate. It remains unimplemented/unfrozen/unlaunched. Prepare its
isolated orchestration before17:00; no third GPU. Running source remains3c0b017c.

## September10 08:50: EXP109 running under renewed Friday authorization

The user explicitly requested new experiments immediately and evidence-directed
follow-ups whenever the two GPU lanes become idle, through Friday morning.
This supersedes the old Thursday09:00 pause and local-only follow-up limit below.
Science cutoff Friday07:00CEST; review ready08:00. No Codabench mutation.

EXP109 tests a fixed population of eight native-clock and eight reset-age chains,
balanced within both native demes, against native rank4 on fresh387/388. Each pair
runs full4h arms sequentially in one allocation, with order reversed across pairs.
Source3c0b017c02db82f672db45adc1b70a03c9ccbe4562647043b3e32163bce12def;
873tests plus artifact/doctor/compile checks passed before source freeze/dispatch.
Fresh-use audit and live Galvani preflight passed. Smokes2865284/2865286 completed0:0;
sciences2865285/2865287 RUNNING from08:48:09/08:48:39, in runtime setup.
Both actual A100 numerical/base probes now pass: zero Objective evaluations,
zero pre-reset arithmetic discrepancy,57–68microseconds added update cost.
Evidence: run_data/exp109/startup-probes-validation-20260910-065150.json.
Scoring starts remain pending during optimizer warmup. No efficacy result yet.

Reserve16scienceGPUh and17.666667allocationGPUh across exactly two A100 lanes.
Pointers run_data/exp109/latest-387.json/latest-388.json register exact roots/IDs;
never rerun deployment against them. Both full deltas must be negative and their
mean<=-.02, with all raw/clock/source/runtime/mechanism checks valid. Prior EXP107
failed; no improvement over rank4 is established. Expected full pairs around17:00,
subject to actual scored starts. Prepare justified successors during execution;
freeze each hypothesis/source/seeds/budget/gates before launch and retain full4h
horizons. The original20hour confirmation cannot follow within Friday cutoff;
reserved five-panel topologies remain excluded from development.

Report: research_artifact/evidence/reports/exp109_launch_2026-09-10.md.
Preregistration: lab/reset_age/mixed_preregistration.md. Sole30minute heartbeat
now covers Friday07:00/08:00; only meaningful changes notify. Closed EXP107 and
earlier remote roots stay closed. Submission48 unchanged.

## September10 06:48: EXP107 closed; reset-age candidate fails qualification

All four full4h endpoints, paired initial arrays, frozen source/runtime/base/seeds,
count/clock, complete correction-age mechanism and terminal controller/observer
lifecycle validate. Candidate3850.21835964883366793 versus native0.4172279350173308
wins; candidate3860.334478529837643 versus native0.12919544044133513 loses.
Mean candidate-minus-native+0.003207401606322491 fails both-win/mean<=-0.02 gate.
Close this candidate; no confirmation seal, EXP108 launch or further variant.

Exact sciences2864282/2864284 and smokes2864281/2864283 completed0:0. All92captured
files plus source archives/manifests retained; fresh accounting, owned-queue
exclusion and hash checks preceded removal of both exact successful roots.
Nonce tombstones preserved.59128GPU-seconds=16.424444444GPUh debited once;
cumulative230.056388889GPUh. Both reservations released; no active allocation
remains in the local ledger. Never remotely poll/reclean/redebit deleted EXP107
roots or earlier closed campaigns.

Report: research_artifact/evidence/reports/exp107_terminal_closure_2026-09-10.md.
Evidence: run_data/exp107/terminal-validation-20260910-0644.json and
run_data/exp107/usage-20260910-0647.json. Confirmation40+12reserve unused;
submission48 unchanged. Morning follow-ups through Thursday09:00 cover local
report/evidence completeness only. Friday's review now has an honest
failure-to-qualify result ready early, not a new eligible submission package.

## September10 02:24: both EXP107 first full arms validated

Candidate385 loss0.21835964883366793 (125352evaluations) and native386
loss0.12919544044133513 (119664evaluations) completed full4h. Complete frozen-source,
runtime/base/seeds, count/clock, screen bytes and both selection/age mechanisms
pass. Different topologies: no paired efficacy decision yet. Native385 counterpart
entry is retained with0evaluations; candidate386 entry/scoring still pending in
this capture. Both science2864282/2864284 remain RUNNING. Fullpairs forecast
06:30–06:45; no terminal debit, cleanup or confirmation seal/launch.
Evidence: run_data/exp107/first-endpoints-validation-20260910-0224.json.
Report: research_artifact/evidence/reports/exp107_first_arms_2026-09-10.md.

## September10 02:20: confirmation closure tools verified; EXP107 gate pending

Latest02:08 exact-job capture: both sciences RUNNING;385candidate13625scoredseconds,
118680evaluations;386native13485seconds,112112evaluations. Partial own-source/runtime
and count/clock checks pass. Both first arms now pass complete clear-mechanism
coverage, including scheduled-kick recovery and both selection stages;700/915
finite post-clear samples. First4h endpoints expected02:21–02:23.
Full-pair forecast remains Thursday06:30–06:45. No full endpoint or advancement.
Evidence: run_data/exp107/scoring-start-validation-20260910-0208.json.

Future-only confirmation integration is implemented: persistent two-lane runner,
one shared prepared runtime,22hour batch/deadline, exact-job smoke/dispatch
registry, worker context and charged barrier, full-pair validation and final
seal tooling. Independent review findings in runtime, audit and capture binding
were fixed. Full `make audit` passes868tests plus artifact/doctor/compile checks.
Synthetic five-block integration exercises real validators; no live confirmation
GPU validation or panel evaluation has occurred.

Cache-policy recording is confined to confirmation so historical runtime source
bytes remain unchanged. Cross-allocation NumPy normalized installation hashes
differ despite matching versions; confirmation requires one shared environment.
Retained proof: run_data/exp107/cross-allocation-runtime-review-20260909-2355.json.

Before any EXP108 dispatch: all four complete EXP107 endpoints and terminal jobs,
fresh untouched-panel audit, unchanged development gate, immutable final seal,
source freeze and live preflight. The seal requires complete retained-file hashes
and exact accounting/observer closure; no actual seal or EXP108 resources exist.
Read-only exact-job capture and frozen-source revalidation of downloaded pairs
are now implemented. Five synthetic relocated pairs reproduce their original
results after removing the original test tree; all raw paths remain unchanged.
Capture path/identity checks precede reads, and failed transfers retain verified
partial hashes. Complete frozen archive/import checks pass. No EXP108 remote
capture has run. Full terminal controller/spec/script/source/result/accounting
checks, exact queue exclusion and hash-checked cleanup, and idempotent actual
allocation accounting are implemented and locally tested. Direct terminal
validation binds the raw registry to lifecycle IDs and every scored interval to
its allocation. All cleanup/debit paths remain unused on real EXP108 resources.
See lab/reset_age/confirmation.md.
The sole30minute heartbeat covers Thursday06:30–09:00 for these follow-ups;
Friday07:00 science cutoff and08:00 readiness remain unchanged.

## September9 22:50: EXP107 scoring; morning forecast06:30–06:45

Candidate385 began22:21:21CEST; native38622:23:14. Both exact jobs RUNNING.
Own-source/runtime/base/zero-entry/count/clock partial checks pass;1696/1570
scoredseconds,14864/13120evaluations retained. Full1024-screen and16selected-start
shapes present. First4h endpoints around02:21–02:23, fullpairs around06:30–06:45
including second warmups. No full endpoint or efficacy decision yet. Evidence:
run_data/exp107/scoring-start-validation-20260909-2250.json.
Confirmation coordinator/deadline tests are being prepared locally; no panel
evaluation or confirmation allocation before EXP107 eligibility and sealing.
The fixed five-block schedule, whole-panel deadline and five-minute scored-start
skew now have three passing local tests; coordinator integration remains pending.
The sole30minute heartbeat explicitly covers Thursday06:30–09:00 for full-result
validation, the frozen advancement decision and conditional confirmation prep.
The user explicitly confirmed this Thursday morning follow-up window;
Friday07:00 science cutoff and Friday08:00 readiness are unchanged.

## September9 22:16: EXP106 closed; approved EXP107 full development running

All four EXP106 prefixes and exact paired starts pass frozen mechanism/validity
gates; both successful roots removed after88files/source/controller/observer/raw
validation.23060GPU-seconds debited once; cumulative213.631944444GPUh. Never poll
removed EXP106 roots again. Report: research_artifact/evidence/reports/exp106_terminal_closure_2026-09-09.md.

EXP107 science385=2864282,386=2864284; smokes2864281/2864283 completed0:0.
Exact Galvani/gfh527/gehler; twoA100 lanes,4CPU/32GB,8h45 caps. Sciences started
22:14:16/22:15:05 and are setting up isolated runtimes. Sourceed777435 is unchanged
from EXP106.385 candidate then native;386 opposite; each arm full4h. Full gate
both deltas<0 and mean<=-.02; no early efficacy gate.16scienceGPUh reserved,
allocation ceiling17.666667h including smokes; confirmation40+12 protected.
Pointers run_data/exp107/latest-385.json/latest-386.json. No retries.
110control-plane/launch tests passed; fresh-use audit and current preflight pass.
Both own A100/base/numerical probes now pass with0Objective evaluations;
pre-reset error0 and55–67microseconds added correction/update. Scoring starts
pending during optimizer warmup. Evidence: run_data/exp107/startup-probes-validation-20260909-2219.json.
Sole heartbeat now follows EXP107.

## September9 20:34: EXP106 first90minute arms validated

Latest21:37: both counterparts still RUNNING at3722/3791scoredseconds; partial
source/runtime/count/age/finite-update checks pass. Scheduled32% kick remains
ahead for these counterparts; endpoint forecast22:04–22:05 unchanged.
Evidence: run_data/exp106/counterpart-validation-20260909-2137.json.
Terminal-only capture/own-source validation prepared in run_data/exp106/capture_terminal.py
and validate_terminal.py; not executed against unfinished jobs.

Latest21:06: both counterparts actively score from20:34CEST;1831/1892seconds
and9184/11840evaluations retained. Partial own-source/runtime/count/age gates
pass. Within BOTH pairs, all1024initial candidate arrays, screen losses and
selected16 starts match exactly. Final counterparts expected22:04–22:05;
full diagnostic gates remain pending. Evidence: run_data/exp106/counterpart-validation-20260909-2106.json
and paired-arrays-20260909-2106.json.

Candidate383 finished0.4555761352; native384 finished0.4335143772. Both valid
90minute prefixes, including required32% kick,100following updates, exact ages,
finite observations, source/runtime/count/clock and full screen-byte checks.
This is not a paired efficacy comparison. Science2863759/2863772 remain RUNNING;
second-arm entry probes match and counterparts are warming up. Complete pairs
expected22:05–22:15, then frozen gates decide EXP107 admission. No new launch,
terminal debit or cleanup. Report:
research_artifact/evidence/reports/exp106_first_prefixes_2026-09-09.md.

## September9 19:30: EXP106 first arms scoring; entry checks pass

Latest20:02 capture: both jobs still RUNNING, first arms3730scoredseconds.
Retained partial source/runtime/count/age checks and first-hour full screen-byte
validation pass.383 has200finite post-clear samples; required32% kick still ahead.
No complete arm or material forecast change; no successor admission. Evidence:
run_data/exp106/partial-validation-20260909-2002.json and screen-validation-20260909-2002.json.

Science2863759/2863772 remain RUNNING. Candidate383 began18:59:46CEST, native384
18:59:26; captured1774/1778scoredseconds and8888/11136evaluations. Both complete
source snapshots, runtime/base/zero-entry/count/clock and1024-screen/16-start
shape checks pass. Native warmup OOM recovered through its existing smaller
batch path.383 already records one early kick and100finite post-clear updates
with reconstructed ages; the required32% scheduled kick and full pairs remain.
First endpoints expected20:29, complete pairs22:05–22:15 after second warmups.
No efficacy decision or EXP107 launch yet. Evidence:
run_data/exp106/scoring-start-validation-20260909-1930.json.

## September9 18:52: approved EXP106 diagnostics submitted

Exact Galvani/gfh527/gehler science383=2863759,384=2863772; own smokes
2863757/2863771. Both use frozen source ed7774355abc6423847e3003eee309c0a2f9f2a18db6d686695a2e4ef6aa0b20.
Pointers: run_data/exp106/latest-383.json and latest-384.json. Reconcile these
identities only; never rerun deploy or replace a failed job. Two GPU lanes,
6scienceGPUh reserved, allocation ceiling7.166667GPUh including smokes.
Full make audit745 tests/artifact/doctor/compile pass, plus six actual-source
regressions and one complete-snapshot import test. Both own GPU probes pass
with0Objective evaluations,0pre-reset numerical discrepancy and47–48microseconds
added correction/update. First workers reached optimizer warmup; full diagnostic
gates remain. Launch report: research_artifact/evidence/reports/exp106_launch_2026-09-09.md.
Approved conditional EXP107 and confirmation continue only after frozen gates;
no short-loss efficacy selection, no Codabench mutation. Sole heartbeat updated.

## September9 18:48: overnight sequence approved; local gates in progress

User approved the concrete reset-age plan at18:21CEST, including gated EXP106
diagnostics, EXP107 fresh development and conditional concurrent-pair confirmation.
Implementation and independent review are in progress; no new cloud job launched
yet. Approval persists across the conditional sequence. Two GPU lanes maximum,
no failed-job replacement or sibling tuning, no Codabench change. Latest diagnostic
first/second scoring20:20/22:00 protects development admission23:50/04:00.
Authority: lab/reset_age/preregistration.md and the approved overnight plan below.

## September9 18:16: retrospective complete; overnight proposal awaits review

EXP000–105, including suffixes and unrun attempts, are covered in the new full
retrospective. Fresh raw revalidation was targeted, not a replay of every run:
12 current-recipe arm hashes/checkpoints and selected historical archives/gates.
The fresh primary-source research block ran18:01:28–18:11:37CEST,609seconds.
Evidence and strategy: docs/research/2026-09-09-all-experiment-retrospective.md
and docs/research/2026-09-09-timed-research-and-strategy.md.

EXP105 terminal closure is complete:90 retained files, four source-bound full
endpoints, controller/observer lifecycle, fresh accounting and exact queue
exclusion checked. Both successful remote roots deleted; nonce tombstones
preserved.58991GPU-seconds debited once (16.386389GPUh); cumulative207.226389h.
No active reservations or successor launch. Never poll deleted EXP105 roots.
Report: research_artifact/evidence/reports/exp105_terminal_closure_2026-09-09.md.
Geometry gate remains FAILED; no eligible contribution is frozen.

Proposed next contribution: per-chain Adam bias-correction age synchronized with
existing native moment clears. Source-confirmed mechanism, untested score effect.
Plan: docs/research/2026-09-09-overnight-plan.md. Two90min diagnostic pairs, then
conditional two fresh4h+4h development pairs:22scienceGPUh, aroundThursday07:40
endpoints and09:00 review if Wednesday20:00 diagnostic scoring starts hold.
Confirmation40scienceGPUh and12overhead/contingency remain protected. Proposed
20h concurrent-pair confirmation needs an explicit protocol amendment; it trades
same-GPU pairing for alternating lane assignments and Friday08:00 feasibility.
No new campaign authorized, frozen or launched by this proposal. Existing sole
heartbeat belongs to task01a086de-8014-7cb3-bb14-29e377eb545c; no Codabench change.

Live official documentation confirms10 NEW hidden topologies and4h scored on
H10080GB. Phase13 deadline reverified September13,13:59CEST. A100 development and
confirmation cannot guarantee H100 transfer or a top3/top10 rank. Friday08:00
readiness remains conditional on approval, all gates and queue/setup timing.


## September9 17:40: EXP105 completed; advancement gate failed

Both science jobs2861448/2861450 completed0:0 at17:28:56/17:29:52 CEST.
Four full endpoints validate.383 geometry0.3993400278 vs native0.4100385955
(2.609% better);384 geometry0.4235800491 vs native0.3996876376 (5.978% worse).
Mean geometry-minus-native+0.0065969219: frozen both-win/mean<=-0.02 gate FAILED.
No broad geometry promotion. Earlier EXP101 failed gate remains failed.
Owned-user queue is empty; no follow-up GPU run scheduled. Research/readiness
heartbeat remains active. Full controller closure/remote cleanup pending.
Report:research_artifact/evidence/reports/exp105_paired_results_2026-09-09.md.

## September9 travel update: final review Friday morning

The user extended availability to FridaySeptember11,08:00–09:00CEST during the
Vienna layover after a06:00 Stuttgart departure. ThursdaySeptember10,20:00 is
now an interim readiness checkpoint, not the final cutoff. Target Thursday-night
science completion byFriday07:00, validation/package ready by08:00, and user
review/submission08:00–09:00. This adds roughly12hours to the previous target.

Keep the two sustained GPU lanes and current EXP105 schedule. Thursday night
may complete confirmation or run a small number of evidence-driven follow-ups;
choose exact arms after the earlier results, freeze/test them before launch,
and include setup/queue/validation time. No additional job is queued by this
schedule update. Protect40scienceGPUh confirmation and12GPUh contingency.
Do not tune on the confirmation panel or replace a validated candidate with an
unconfirmed last-minute change. Prepare the best validated artifact at Thursday's
checkpoint when eligible, then update it only if later evidence supports it.
The final upload remains the user's action or requires explicit upload approval.


## September9 daytime: EXP105 running on two sustained lanes

At15:40 both counterpart2h checkpoints validate. Paired2h geometry/native:
3830.4342371064/0.4425767425;3840.4304644463/0.4314430268. Small geometry
advantages remain descriptive only; fullpairs pending. Exact source/runtime,
trace/count/clock and actual screen hashes pass. Evidence:
run_data/exp105/paired-2h-20260909-1540.json. Schedule unchanged.

Latest13:35: both first4h arms completed and validated.383geometry loss
0.3993400278010175 (80024evaluations);384native0.3996876376010788 (90224).
Second arms native383/geometry384 actively score and shared-runtime entry gates
pass. Full1024candidate pools exactly match within each pair; selected16 differ.
383screen losses differ by at most1.78e-15;384all screen arrays match. No paired
endpoint decision yet. Both allocations RUNNING; fullpairs17:30–17:45 expected.
Report: research_artifact/evidence/reports/exp105_first_arms_2026-09-09.md.

User explicitly approved two full4h arms per lane, accepting results after17:00.
EXP105 runs unchanged geometry versus native under a shared runtime on383/384:
383 geometry then native,384 native then geometry. Science jobs2861448/2861450,
own smoke jobs2861447/2861449, galvani/gfh527/gehler, oneA100 per lane.
Source cdbf7a33e6e7d2606640732a10ffdf5c684f9097dc424e2c4fe86040699e5027.
Deployments: run_data/exp105/latest-383.json and latest-384.json. First allocation
started09:17:12 and second09:18:26. At09:58 both actively score and own-source,
runtime, base/seeds, zero-evaluation entry and parent-context gates pass.383 has
11424evaluations/2053.69scoredseconds;384 has12264/1958.99. Full1024candidate
pools and selected16 membership validate;383 logit-selection replay matches.
Evidence: run_data/exp105/start-validation-20260909-0958.json. No endpoint yet. Estimated first arms13:30–13:45
and complete pairs17:30–17:45CEST,
subject to setup/queue. Candidate review target18:00 supersedes15:00.
Preregistration lab/public_reference/fresh_pairs_preregistration.md; retrospective
and critical path docs/research/2026-09-09-daytime-plan.md.138 tests passed.
Bothdelta<0 and mean<=-0.02 required for candidate review; EXP101 gate remains
failed. No automatic confirmation, replacement, third lane or submission change.
Protect40scienceGPUh confirmation plus12GPUh contingency. Thursday20:00 is the
interim checkpoint; Friday08:00 is the final review-ready target per travel update.
All old night roots remain closed/deleted; monitor only these new exact IDs.

## September9 morning: access restored; all night campaigns completed and cleaned

EXP102383 job2860595 completed08:42:39 CEST with native loss0.42673632907112635;
384 job2860597 completed08:43:50 with0.41049017286342965. Both full endpoints and
smoke/science lifecycles validated;38files each retained and exact successful
remote roots removed.14853+14834science allocationseconds debited; smoke0 each.
No running or queued job remains in this authorized night campaign. Do not poll
any deleted EXP101/102/104 root again. The earlier SSH observation gap is resolved.

Fresh383 geometry0.39725263423838003 is6.9091% below native, but NumPy normalized
installation hashes differ despite matching2.4.6 version/metadata. Full candidate
pools, seeds/base, evaluator, JAX and other collected package identities match;
retain the unresolved package caveat and do not claim fully controlled replication.
EXP101's mean-gain gate remains failed. No promotion or automatic geometry384.
Morning review: research_artifact/evidence/reports/exp102_morning_review_2026-09-09.md.
Confirmation40scienceGPUh untouched; no candidate frozen or new GPU run scheduled.
Today's15:00 freeze and Thursday20:00 delivery remain targets with readiness risk.

## 05:26 CEST September9: SSH authentication blocks monitoring

Both exact EXP102 captures failed before remote observation with
Permission denied (keyboard-interactive). Last verified state was both native
jobs2860595/2860597 actively scoring around04:49 CEST; current state is unknown.
This is an observation failure, not evidence of scientific job failure. Refresh
`ssh mlcloud-galvani` interactively with MFA, then inspect the same two jobs.
No resubmission, cancellation or new campaign. Previous08:45–09:05 endpoint
expectations remain unverified until observation resumes. Failure evidence:
run_data/round2/monitoring-auth-gap-20260909-0526.json.

## 04:53 CEST September9: EXP101 closed; small wins miss advancement gate

Both full pairs validated and successful remote roots cleaned.377 geometry
0.16394444169521927 versus native0.16893837690835017;379 geometry
0.41416791522492497 versus native0.4275909632949278. Both improve, but mean delta
-0.009208491641566868 misses the frozen <=-0.02 requirement. No advancement,
nearby retuning or candidate nomination. Full candidate pools match; selected
starts differ. Own-source/raw/runtime/full-array/lifecycle checks passed;45files
per job retained.29494+29498science allocationseconds debited, smoke0 each.
Do not remotely poll or clean the deleted EXP101 roots again.

EXP102 native383 job2860595 started04:35:06 and native384 job2860597 started
04:36:36; both actively scoring with own-source startup gates passed. Expected
08:45–09:05 endpoints and09:00 review remain. Fresh383 paired effect still awaits
native383. Geometry384 remains deferred/unsubmitted; no13:15 scheduled finish.
Only these two science jobs remain active; confirmation reserve untouched.
See research_artifact/evidence/reports/exp101_paired_terminal_2026-09-09.md.

## 01:08 CEST September9: EXP104383 complete; back to two lanes

Temporary science2860593 finished00:37:40 with exit0:0, four-hour loss
0.39725263423838003 and72832evaluations. Own-source, full screen/raw/runtime and
lifecycle/observer validation passed. All37capturedfiles retained; exact successful
root cleaned after fresh accounting and queue exclusion.14957allocationseconds
(4.154722GPUh) debited; smoke2860592 recorded0seconds. No successor on this lane.
The aged-out exact squeue-ID lookup was resolved by terminal accounting plus a
successful owned-user queue listing, without retrying scientific work.

EXP1012860586/2860590 counterparts are scoring; fullpairs expected04:35–04:50.
EXP1022860595/2860597 remain dependency-queued, expectedaround09:00. Fresh383
variant cannot yet be compared; await its native counterpart. No candidate
nomination or submission change. See
research_artifact/evidence/reports/exp104_fresh383_terminal_2026-09-09.md.

## 00:34 CEST September9: first EXP101 arms complete and validated

377 geometry finished4h at0.16394444169521927;379 native finished4h at
0.4275909632949278. Both pass own-source archive, raw/runtime/base, full trace and
actual screen-byte validation. Their matching counterparts remain unfinished,
so there is no paired intervention verdict. Both science allocations continue:377
native is scoring;379 geometry entry probe is present. Complete pairs still
expected04:35–04:50. EXP104383 remains scoring near its endpoint; two EXP102
successors remain dependency-pending. No allocation cleanup or terminal debit.
See research_artifact/evidence/reports/exp101_first_arms_terminal_2026-09-09.md.

Latest observation23:00CEST: all three two-hour checkpoints pass retained source-archive,
source-fork, runtime/base, trace and complete screen-byte checks; full paired results
remain pending. Evidence: run_data/round2/overnight-validation-20260908-2300.json.
No scheduler or ETA change. Confirmation reservation additionally passes exact
topology/base text exclusions across all four other registered local worktrees;
run_data/round2/confirmation-panel-worktree-audit-20260908.json. Target-runtime
identity, subsequent-use reconciliation and candidate/protocol freeze remain open.

## 22:26 CEST: confirmation metadata reserved; live state unchanged

Local CPU preparation reserved topology seeds1000001–1000005 with five distinct
base identities, zero instance Objective evaluations and no loss-based selection.
All pass donor-corpus exclusion and exact topology/base searches of canonical
local research text plus both retained historical snapshot archives. Reservation:
run_data/round2/confirmation-panel-reservation-20260908.json. These groups are
excluded from development. This is not final sealing: other active checkouts,
subsequent use, target-runtime base reproduction and an actual candidate/protocol
must still be reconciled before confirmation. No confirmation job launched.

Exact live capture run_data/round2/overnight-status-20260908-2226.json confirms the
same three RUNNING and two dependency-pending jobs; all three evaluation counters
advanced. No completed pair, material ETA change or new candidate claim.

## Evening heartbeat: healthy runs; contribution and calendar review

Exact capture run_data/round2/overnight-status-20260908-2152.json retains all five
science identities:2860586/2860590/2860593 RUNNING,2860595/2860597 dependency-pending.
All three first-hour traces pass source/count/clock/finite-feasible checks and
captured file hashes; no complete pair or terminal promotion. Existing ETAs stand.

Concrete synthesis: docs/research/2026-09-08-contribution-hypothesis.md. The current
geometry study tests coordinate-consistent initial coverage, with public proposal
and refinement mechanisms attributed. Other historical gains are not assumed to
combine. A new same-allocation4h+4h experiment starting when the sustained lanes
free around09:00 cannot finish by15:00freeze; earliest17:00 plus setup. This is a
calendar risk for a brand-new hybrid, not permission to shorten endpoints or
consume confirmation. Morning review must reconcile an actual candidate and
evidence with Thursday delivery. No additional job or submission change.

## User clarification: combine public principles with our research

The intended direction has always been to understand the strong public benchmark,
combine its principles with our experiments and data, and demonstrate our own
incremental contribution. No requirement to reinvent every component or restart
research. Originality is not measured by patch size; public-reference gains remain
attributed to their source. Current geometry studies can inform a candidate, but
have not established a validated contribution on their own. Compare the combined
method against the reference and ablate our contribution under equal budgets.
See docs/research/2026-09-08-originality-boundary.md. Existing deployments unchanged.

## 21:05 CEST: originality constraint supersedes copied candidate path

The user requires our own method, inspired by public research. Native is public
reference code with API compatibility changes; current geometry is a one-expression
fork of it. BOTH are research-only, not eligible submission candidates. The six-pair
approximately80% improvement belongs to the public reference versus submission48,
not an optimizer improvement invented by us. No new submission was uploaded.

Existing EXP101/102/104383 deployments continue unchanged as benchmark/mechanism
studies. The September9 around09:00 review remains; the unsubmitted geometry384
follow-up is deferred pending a revised own-method plan, so13:15 is no longer an
automatic finish estimate. No public-native fallback, geometry nomination or
copied-package preparation. The existing heartbeat now enforces this decision.
Protect40scienceGPUh confirmation. Wednesday15:00 freeze and Thursday20:00 delivery
remain targets, but an eligible own candidate at reference performance is not yet
validated. See docs/research/2026-09-08-originality-boundary.md.

## 20:56 CEST: travel deadline advances freeze and delivery

User leaves forChina FridaySeptember11 morning and needs a reviewed submission
ready ThursdaySeptember10 evening. Internal review-ready deadline is now
September10 20:00CEST, superseding September12noon. Candidatefreeze advances to
WednesdaySeptember9 15:00, after the conditional~13:15 endpoint. Currentrunning
andqueuedjobsstayunchanged; a late optionalextensionmustnotdelayfreeze.
OfficialAPIphase13 reverified 2026-09-08T20:56:13.713328+02:00: cutoffSundaySeptember13 13:59CEST,
notFriday. Retained run_data/round2/portal-20260908-evening.json.

Protect40scienceGPUh confirmation. Five same-allocation4h+4h pairs in two lanes
require THREEwaves,24science wallhours plussetup/queue, not merely20hours.
TargetWednesday15:00start throughThursdayafternoon; preparepackage/attribution/
clean-environmentchecks concurrently. Confirmationpanel and exactsubmissionZIP
are not yet frozen or complete. No hiddenrankguarantee; nativewins6/6development
pairs overoldsubmission(mean1.358453→0.275398),all12rawhashesrechecked.
See docs/research/2026-09-08-travel-deadline-plan.md fordeliverygatesandtiming.


## 20:34 CEST: all three startup gates validated

Independent own-archive audit at20:33:55 passes source/manifests/evaluator/runtime/
base/seeds/corpus/zeroeval/parent-context gates for allthree running sciences.
377 is scoring1536evaluations, screen1024x187/selected16x187; exact replay of
unweightedlogitselection matches.379 is scoring1368evaluations, screen1024x201/
selected16x201.383's runtime/entryprobes pass and warmup is underway; firstscreen
pending, no endpointyet. Retained run_data/exp101/start-validation-20260908-203355-preflight.json.
Two native successorsremain dependencyqueued; fourthlaneexplicitlyunrun. Morning
conditional384 requires a NEW dated submissionadapter/source (the current
fresh_geometrylauncher expires21:00September8), withidenticalalgorithmfork.


## 20:32 CEST: user chose three lanes; no fourth lane tonight

Explicit reply: “Keep three under this load.” EXP104384 is NOTsubmitted and
will not be queued as a fourth lane. Keep currentthree sciences2860586/2860590/
2860593; temporary383endsafteritsonefull4h run, leavingtwoovernight. Native383/
384successors2860595/2860597remainqueued. Unchangedgeometry384mayqualifyasone
morning4h run aftervalidEXP101bothwinmean<=-0.02andfresh383delta<0, withfullscreen/
runtimegates. Retainbothfreshwinsmean<=-0.02nominationrule and40hconfirmation.


## 20:30 CEST: three science lanes running; overnight successors queued

EXP101377 science2860586 and379science2860590 remain RUNNING, expected fullpairs
04:35–04:50. EXP104freshgeometry383 science2860593 started20:28:23 oncn227;
full4h result expected00:35–00:50 then that lane ends. Ownsmoke2860592completed0:0.
Future-source95cf98b51def390d7ce7701e8acd6243ed5757da384d96951766db0ed76acb28
preserves original algorithm and the one-expressiongeometryfork;163focusedchecks
passed. EXP102native383science2860595 is queued aftersmoke2860594 after2860586;
native384science2860597 aftersmoke2860596 after2860590. These two4h baselines
are expected08:45–09:05, subjecttoqueue/setup. Exactpointers in run_data/exp102.
Fourthgeometry384 is prepared but NOTsubmitted: userconfirmedfourconcurrent,
but the low-loadconditionfailed(182/185usableGPUsallocated); clarificationabout
normalqueueingunderthisload is pending. Do notinterpret silenceasapproval.
EXP103 remainsunrun. Fullscreen/raw/ownarchivevalidatorsmustbefetched; no terminal
qualityclaim yet. Existingearlyreviewmarker/40hconfirmation/Sep9freeze stand.


## 20:26 CEST: evening review complete; native-baseline challenger running

The user moved the22:30 review forward and clarified that reproduced native
rank4 is the working baseline to beat. EXP101 contemporary4h geometry/native
pairs are now running:377science2860586(start20:21:59),379science2860590(start20:22:50),
with own fresh smokes2860585/2860588. Source8f417da811632ca2d67d5243d256e05bc5f1e150bf2031c90a51617ae88d5a04.
One change removes physical-range weighting from the initial logit diversity
metric. Full candidate pools/selected starts/source forks are retained. Frozen
both-wins and mean delta<=-0.02 gate; no intermediate promotion.158focused/control
checks plus final24checks passed.377 zero-evaluation/runtime/corpus/probe gates
observed;379 installation/probe preparation still in progress at this snapshot.

EXP102 native383/384 four-hour successors are prepared for around04:40–09:00,
not yet submitted. Metadata-only corpus/prior/base exclusions passed. The user
extended the temporary lane to a full4h challenger; EXP104 fresh383 is preparing,
replacing prepared-but-UNRUN EXP103 donor-prefix diagnostic. A fourth lane was
requested subject to low cluster load: capacity is182/185 usable GPUs allocated;
user clarification about normal queueing under this load is pending. No fourth
run has been launched. Existing third full run remains authorized.

Full reflection and gates: docs/research/2026-09-08-evening-review-and-night-plan.md.
Early-review marker run_data/round2/evening-review-20260908.json supersedes22:30
wait and prevents duplicate launch.40h confirmation and Sep9 18:00freeze protected.


Last reconciled: 2026-09-08

## 19:56 CEST: EXP098 complete; native retained, selection branch closed

All four full4h rows validated.377 selection0.16109061594393745 versus native
0.1540519600233822(delta+0.007038655920555248);379 selection0.34752335990169314
versus native0.38075131095045806(delta-0.033227951048764914).1/2wins,
mean-0.013094647564104833; BOTH historical pair signs reverse on repeat.
Frozen both-pairs-win gate fails: retain original native, no further selection
variant for deadline. No hidden-test promotion or submission change.
Science2858916/2858919 completed19:39:15/19:47:25,29523/29501seconds.
Both successful roots archived(41files each), hashes/control/observer/accounting
verified and cleaned; failed root/nonces retained. Total16.3956allocatedGPUh.
No lanes running or successors queued for this matrix.22:30 review remains active;
overnight work will be selected then.40h confirmation reserve unchanged. See
research_artifact/evidence/reports/exp098_terminal_paired_decision_2026-09-08.md.

## 18:04 CEST: contemporary two-hour checkpoints remain mixed

377selection0.20026156000222073 versus native0.17771522087323738;
379selection0.45914131485636644 versus native0.4864520431571506.
377 favors native;379 now favors selection after its1h deficit. Own-source/hash,
shared runtime/base/first-batch and clock/count/feasibility gates pass. Partial only;
no final paired decision. Both jobs RUNNING; full4h19:40–20:00,22:30 review unchanged.
See research_artifact/evidence/reports/exp098_contemporary_2h_2026-09-08.md.

## 17:02 CEST: contemporary one-hour checkpoints verified

Both second-arm first batches match their contemporary counterparts and historical
identities; own-source/hash/runtime/clock/count gates pass. At1h native leads:
377selection0.255189 versus native0.223749;379selection0.624187 versus native0.587414.
Preselection gaps are descriptive, not a causal effect or final paired decision.
Both science jobs continue; full4h endpoints19:40–20:00 and22:30 review unchanged.
See research_artifact/evidence/reports/exp098_contemporary_1h_2026-09-08.md.

## 15:59 CEST: first four-hour endpoints validated; counterparts running

377 current selection0.16109061594393745,83744evaluations;379 NATIVErepeat
0.38075131095045806,80376evaluations. Both full4h own-source/raw/hash/runtime,
base/seed/first-batch/clock/count gates pass. Historical-native deltas are
-0.014698287081103933/-0.03983248899643699, descriptive only;379 is not selection.
Both counterpart arms now score and startup probes pass; first batches pending.
Science2858916/2858919 remain RUNNING. Full pairs expected19:40–20:00;
22:30 review unchanged. No promotion, cleanup, launch or final usage accounting.
See research_artifact/evidence/reports/exp098_first_arms_terminal_2026-09-08.md.

## 13:49 CEST: both first arms pass two-hour checkpoint validation

377 current selection0.20026156000222073 versus historical native0.20578400225399968.
379 NATIVE repeat0.4864520431571506 versus historical native0.43474940283142605;
its historical ordering reversed since1h. This is native repeat variability,
not a selection-variant result. Both own-source/hash/runtime/base/first-batch and
trace/clock/count gates pass; package/allocation/instrumentation caveats retained.
Science2858916/2858919 remain RUNNING, counterpart arms pending in each allocation.
No contemporary paired endpoint or decision yet. No launch/stop/accounting change.
Full pairs still expected19:40–20:00;22:30 review unchanged. Evidence:
research_artifact/evidence/reports/exp098_first_arms_2h_2026-09-08.md.

## 13:15 CEST: scaling lesson confirmed; physical-feature pilot closes

EXP100 completed12:47:41 with smoke1s+science350s allocation, setup94.80s,
train/evaluation250.53s. Bounded input scaling cuts median quality macro-MAE
2.538764→0.760811 (70.03%), wins8/8 held-out groups; scaling gate passes.
Physical encodings add9.44% improvement to0.688978 with7/8 wins, but miss the
10% quality/baseline improvement gates. Stop this implementation for this pilot
window; no general disproof of physics-informed search or optimizer benefit.
All source/input/controller/runtime and raw prediction metrics verified. Extra
CPU model replay has retained numerical differences; headline gate decisions agree.
Both EXP099/100 successful roots cleaned after exact archival/terminal gates;
502GPU-seconds total across both pilots. No third-lane successor.
EXP098 first1h checkpoints validated:377selection0.255189;379native0.587414.
Bases/seeds/first batches match historical references; contemporaneous counterpart
arms remain pending within running jobs. Partial only; keep4h endpoints and
22:30 evening review. See exp100_scaling_physics_terminal_2026-09-08.md in reports.

## 12:36 CEST: sparse third-lane scaling/physics follow-up queued

User explicitly authorized a single or very few short third-lane follow-ups.
EXP100 smoke2859146 is pending(Resources), science2859147 waits afterok its own
smoke.5min+25min allocation caps total30minutes;10min training/evaluation cap.
Source a5545f4ffeedb6b42ea3df797fa7aaa062012e37629f0a04caccd50f7a978371.
Measured EXP099 input scaling amplified unseen constant features to100; this
confounds broad interpretation of its negative result. EXP100 tests raw/physical
features x legacy/fixed-bounded scaling,3seeds each;16train/4validation/8test
topology groups,11610/257/503designs, equal-topology weighting. Two records were
excluded by input-contract checks before labels.111focused checks passed; zero
Objective evaluations in preparation. Frozen gates in
lab/surrogate_followup/preregistration.md; run_data/exp100/latest.json identities.
Both EXP098 jobs remain running; no automatic EXP100 successor, no continuous
third lane. Existing heartbeat follows this pilot and retains22:30 evening review.

## 12:27 CEST: small-model pilot finished; daytime schedule verified

EXP099 smoke2858964 completed12:15:19 after1s; science2858965 completed12:18:18
with exit0:0 after150s. Setup95.32s; train/evaluation49.80s. Remote/local
result/model hashes and source archive verified; stored prediction MAE recomputed.
All three physical-feature MLP seeds fail the frozen held-out gate. This short
implementation does not establish transfer; no third-lane successor. Exact
terminal closure/remote cleanup remains pending. Both EXP098 science jobs are
actively scoring:377 at3022.51s/17680evals,379 at2514.10s/14104evals around12:25.
Estimated1h checkpoints12:34/12:43, first4h arms15:34/15:43, complete pairs
19:40–20:00; hard allocation ends20:27/20:35. No successors currently queued.
Existing22:30 review will choose overnight work; those jobs are not yet scheduled.
Evidence run_data/round2/schedule-20260908-1225.json and EXP099 validation record.

## 12:10 CEST: temporary third-lane physical-feature pilot queued

EXP099 smoke2858964 is pending; science2858965 waits afterok its own smoke.
User explicitly authorized one short third lane:5min smoke+55min science maximum,
including setup/training/evaluation; no automatic third-lane successor.
Both EXP098 science2858916/2858919 are running. Their frozen bytes stay unchanged.
EXP099 compares physical parameter encodings with normalized inputs, mean/ridge
controls and three MLP seeds on whole-topology splits4823train/1585val/1397test.
This is prediction on one held-out topology, not a learned optimizer, a PINN,
a feasibility-boundary model, or established proposal benefit. Inputs are historical
50-frequency feasible optimized designs.107 focused checks pass; zero Objective
calls during preparation. See lab/surrogate_pilot/preregistration.md and
run_data/exp099/latest.json. Existing heartbeat tracks all three exact jobs and
retains the22:30 evening review and40h confirmation reserve.

## 11:33 CEST: daytime paired repeats submitted; evening review scheduled

EXP098377science2858916 RUNNING after smoke2858915 success;379smoke2858918
PENDING(Resources), science2858919 PENDING(own smoke). Each pair8scored hours,
1A10040/4CPU32G/9hcap.377 current/native;379 native/current.165focused tests pass;
377 own-source/runtime/base/corpus/zeroeval/parent gates pass; first batch pending.
Source70c490bf24557b037745814364613ea081e03f0bcac17c3fb349439f55044394.
The failed initial377 dependency attempt is retained with no matching Slurm job;
corrected fresh smoke has no historical dependency. Both rows must win to nominate
selection; otherwise retain native. Existing30min heartbeat targets22:30 review,
then evidence-driven overnight scheduling.40h confirmation remains protected.
See `research_artifact/evidence/reports/exp098_daytime_launch_2026-09-08.md`.

## 11:19 CEST: EXP097 complete; selection requires replication

379 current0.4307838067177711 versus native0.42058379994689504, a small loss.
All three full rows validated and successful roots cleaned.2/3wins,mean delta
-0.0094492303; omitting380 reverses mean. Native remains the reference.
User requested full retrospective and daytime runs with22:30 evening review.
See `docs/research/2026-09-08-retrospective-and-day-plan.md` and
`research_artifact/evidence/reports/exp097_terminal379_matrix_2026-09-08.md`.

## 10:48 CEST: selection380 full win validated and root closed

380 current selection **0.16113662210377952** versus native **0.19045413498523192**,
delta-0.0293175129 at4h. Own-source/shared-probe/base/first-batch gates pass;
package/allocation/instrumentation caveats retained. Science2858125 completed0:0,
14804s accounted;36 terminal files/source verified and exact successful root cleaned.
377/380 now full wins;379science2858123 remains RUNNING at13201 scored seconds.
Await379 before the full-matrix robustness and candidate/repeat decision. No new
launch or promotion. See `research_artifact/evidence/reports/exp097_terminal380_2026-09-08.md`.

## 09:14 CEST: selection checkpoints mixed at two hours

379 current selection **0.4979181625299646** versus native **0.43474940283142605**;
its one-hour lead has reversed.380 **0.17820468010663162** versus **0.28779579440379394**
still leads. Own-source/hash, shared-probe/base/first-batch and cutoff checks pass.
Partial/descriptive only; full4h remains decisive, runtime caveats retained.
Science2858123/2858125 RUNNING at7526/9057 scored seconds. No terminal, launch,
cleanup or accounting change. See
`research_artifact/evidence/reports/exp097_checkpoints379_380_2h_2026-09-08.md`.

## 08:08 CEST: selection380 first checkpoint verified

At1h current selection **0.22619337640363782** versus historical native
**0.4512612883353086**, delta−0.2250679119. Own-source/hash,
base/seeds/first-batch and trace/count/cutoff checks pass. This gap precedes
scheduled survivor selection and cannot directly establish its causal benefit.
Partial/descriptive only; full4h remains primary, runtime caveats retained.
Both selection379/380 jobs progress; no terminal row, launch or accounting change.
See `research_artifact/evidence/reports/exp097_checkpoint380_1h_2026-09-08.md`.

## 07:29 CEST: fixed-LR intervention closes; native decay wins both

379 fixedLR **0.43295509154950623** versus native **0.42058379994689504**,
delta+0.0123712916. Both377/379 full4h pairs favor decay; mean delta+0.024861824618894565.
Preregistered support for retaining native decay; close fixed-LR intervention.
Own-source/shared-probe/base/first-batch checks pass; runtime caveats retained.
379science2857764 completed0:0,14816s accounted;36 terminal files/source
verified and successful root cleaned. Both EXP096 roots now closed.
Selection3792858123 started06:59:50; smoke2858122 passed1s, startup gates pass.
Selection380 continues. Finish both remaining arms before candidate/repeat choice.
See `research_artifact/evidence/reports/exp096_terminal379_paired_decision_2026-09-08.md`.

## 06:56 CEST: current-selection377 wins narrowly;380 successor running

Full4h current selection **0.16655871837053263** versus historical native
**0.17578890302504138**, delta−0.0092301847. Own-source/shared-probe,
base/seeds/first-batch gates pass. One reused pair; preselection divergence and
package/allocation/instrumentation caveats retained. No promotion.
Science2858121 completed0:0,14806s accounted;36 terminal files/source verified,
exact successful root cleaned. Selection3802858125 started06:35:19; smoke2858124
passed1s and runtime/corpus/base/parent gates pass. First-batch check pending.
FixedLR3792857764 continues near full4h; selection379 dependencies intact.
See `research_artifact/evidence/reports/exp097_terminal377_start380_2026-09-08.md`.

## 05:21 CEST: fixedLR379 ordering reverses at two hours

At2h fixedLR **0.4612438138785312** versus historical native decay
**0.43474940283142605**, delta+0.0264944110. Own-source/hash,
identity/first-batch and trace/count/cutoff checks pass. Its1h lead has reversed;
partial/descriptive only, full4h remains decisive. Runtime caveats retained.
Both science2857764/2858121 progress; four queued dependencies intact.
No launch, stop, promotion or accounting change.
See `research_artifact/evidence/reports/exp096_checkpoint379_2h_2026-09-08.md`.

## 04:50 CEST: survivor-selection377 two-hour checkpoint verified

At2h current selection **0.18936175504513958** versus historical native
**0.20578400225399968**, delta−0.0164222472. Own-source/hash,
identity/first-batch and trace/count/cutoff checks pass. Partial/descriptive
only; full4h decisive, package/allocation/instrumentation caveats retained.
Both science2858121/2857764 progress; four pending dependencies intact.
No launch, stop, promotion or accounting change.
See `research_artifact/evidence/reports/exp097_checkpoint377_2h_2026-09-08.md`.

## 04:18 CEST: fixedLR379 first checkpoint verified

At1h fixedLR **0.5832357214873196** versus historical native decay
**0.6615993616454691**, delta−0.0783636402. Own-source/hash,
base/seeds/first-batch and trace/count/cutoff checks pass. Partial/descriptive
only; full4h remains decisive and377 terminal loss remains in the comparison.
Both science2857764/2858121 progress; four queued dependencies intact.
No terminal row, launch, stop, promotion or accounting change.
See `research_artifact/evidence/reports/exp096_checkpoint379_1h_2026-09-08.md`.

## 03:46 CEST: survivor-selection377 first checkpoint verified

At1h current-merit selection **0.2218223018419516** versus historical native
forecast **0.25740911578980574**, delta−0.0355868139. Own-source/hash,
base/seeds/first evaluated batch, trace/count/cutoff checks pass. Partial and
descriptive only; full4h remains primary. Package/allocation/instrumentation
caveats retained. Both science2858121/2857764 progress; four pending dependencies
intact. No launch, stop, promotion or accounting change.
See `research_artifact/evidence/reports/exp097_checkpoint377_1h_2026-09-08.md`.

## 03:14 CEST: sixth native development win; both ablation lanes running

382 full4h native **0.39095095796080304** versus control **1.0453494766750069**,
delta−0.6543985187. Own-source validated; all six377–382 pairs now favor native.
Twelve rows revalidated: mean delta−1.0830551246, median−0.4541033206; all
leave-one-out means negative. Development evidence only, no promotion.
Science2856938 completed0:0,29326s accounted;38 terminal files/source verified
and exact successful root cleaned. EXP096 smoke2857763 passed, science2857764
started02:52:04; own-source runtime/corpus/base/parent gates pass. First-batch
comparison pending; package/allocation caveats retained. EXP097377 continues.
Four queued dependencies intact; both GPUs active. Finish frozen ablations next.
See `research_artifact/evidence/reports/exp095_terminal382_exp096_start379_2026-09-08.md`.

## 02:40 CEST: fixedLR377 loses; survivor-selection successor running

Own-source validated full4h fixedLR **0.21314126066021932** versus native
**0.17578890302504138**, delta+0.0373523576. Base/seeds/first-batch match;
package RECORD/allocation/instrumentation caveats retained. One reused pair,
no promotion;379 remains queued. Science2857762 completed0:0,14815s accounted.
All36 terminal files/source verified; successful root cleaned, nonces preserved.
EXP097 smoke2858120 passed; science2858121 started02:27:50, startup runtime,
corpus/base/zeroeval/parent gates passed. First-batch check awaits checkpoint.
382native2856938 continues; six pending dependencies intact, two GPUs allocated.
See `research_artifact/evidence/reports/exp096_terminal377_exp097_start_2026-09-08.md`.

## 02:05 CEST: replacement377 archived; mixed-history root retained

Replacement377 has44 terminal files hash-verified and all three rows revalidated
against its exact source archive. Science2852860 and staged smoke2852811 terminal
outcomes, result hashes and accounting agree. The original smoke observer/controller
failed because its spec had not been staged; that failure is preserved alongside
the later successful staged observer. Retain this mixed-history remote root under
the failed-evidence rule. No cleanup or accounting increase.
Archive `run_data/exp092/exp092-top377r-20260906-180945-66ff6479/archive-20260908-0205.json`.
At02:03 fixedLR377 has12909 scored seconds;382 native has11477, both progressing.
Eight pending dependencies intact; no new endpoint. Next decision remains full
EXP095/096/097 results. Existing queued successors reserve both lanes.

## 01:30 CEST: topology379/380 terminal evidence closed

EXP093379/380 each have42 terminal files hash-verified and all six raw rows
revalidated against their own frozen source. Smoke/science controllers, detached
observers and exact terminal accounting passed; both successful temporary roots
removed. Existing allocation hours unchanged; failed roots/nonces retained.
Closure records: `run_data/exp093/exp092-night379-20260906-211353-62cc3d0d/cleanup-20260908-0126.json`
and `run_data/exp093/exp092-night380-20260906-211437-62cc3d0d/cleanup-20260908-0126.json`.
At01:24 both science jobs2857762/2856938 progress and eight successor dependencies
remain intact. No new endpoint or launch. Replacement377 evidence closure remains.

## 00:54 CEST: fixedLR377 two-hour checkpoint verified

At2h fixedLR **0.21692057441225226** versus historical native
**0.20578400225399968**, delta+0.0111365722. Own-source/remote-local hash,
identity/first-batch and cutoff/count checks pass. Partial/descriptive only;
full4h endpoints remain decisive. Both science jobs2857762/2856938 healthy,
eight successor dependencies intact. No new launch, stop, promotion or accounting
change. See `research_artifact/evidence/reports/exp096_checkpoint377_2h_2026-09-08.md`.

## 00:21 CEST: recovery378 evidence closure

EXP094 recovery378 raw row revalidated against its exact archive;34 terminal
scientific/controller/observer/log files and source hash verified. Smoke2855592
and science2855593 terminal/queue gates passed; exact successful recovery root
removed. Original failed378 and all nonce tombstones remain. Allocation14816s
was already accounted; no budget increase. Closure `run_data/exp094/exp092-rank4retry378-20260907-074222-d7cbdc7b/cleanup-20260908-0019.json`.
At00:18,2857762/2856938 continue progressing; no new2h checkpoint or terminal
row. All eight pending dependencies unchanged. Next scientific decision remains
full EXP095/096/097 completion; no new launch, promotion, push or upload.

## 23:47 CEST: fixedLR377 first-batch identity verified

The1h checkpoint is hash-verified: fixedLR **0.2773398565090493** versus
historical native **0.25740911578980574**, delta+0.0199307407. Partial/descriptive
only; original4h schedules continue. Base/seeds/first evaluated batch match.
Full-screen/trajectory equality is not established; package/allocation and
instrumentation caveats retained. Jobs2857762/2856938 remain RUNNING; all eight
pending successors retain correct dependencies. No new job or promotion.
See `research_artifact/evidence/reports/exp096_checkpoint377_2026-09-07.md`.

## 23:12 CEST: fifth native win; fixedLR successor running

Topology381 job2856936 completed0:0 at22:20:20. Own-source validated native
**0.18294052924427356** versus control **3.7468731916563924**, delta−3.5639326624.
Native wins all five completed377–381 development pairs; no promotion.
382control validated **1.0453494766750069**; native now running on2856938.
FixedLR377 job2857762 started22:20:43 after successful smoke2857761; own-source
runtime/corpus/base/zeroeval gates pass. First evaluated batch match pending;
NumPy and other normalized RECORD drift retained despite matching versions.
Two GPUs active; remaining EXP096/097 dependency chains intact, no new jobs.
381's38 terminal files/source hash-verified and exact successful root cleaned;
29347science allocation seconds accounted. Failed roots/nonces untouched.
Official Round2 deadline reverified September13 13:59CEST. See
`research_artifact/evidence/reports/exp095_terminal381_exp096_start_2026-09-07.md`.

## 21:06 CEST: both GPU lanes queued through September8 09:00

EXP097 isolates native survivor forecasting: select_rule=current instead of
extrap; other native settings unchanged, including LR decay. Three4h arms on
reused377/379/380,12scienceGPUh plus setup,147 focused checks passed.
Source f226d1654af0482adaa064d0198a90c995c4eb9b2365eb3d12e785ca40bd8eae.
Verified chains2857762→smoke2858120→science2858121(377)→smoke2858124→
science2858125(380);2857764→smoke2858122→science2858123(379). All afterok;
only existing2856936/2856938 currently RUNNING, both control arms progressing.
Expected377selection~02:40–06:50,380~06:50–11:00,379~07:10–11:20Sept8.
Both lanes covered at09:00 subject to success/queue/setup. Frozen references
in run_data/exp097/reference-comparators.json; deployments latest-*.json.
Full4h endpoints primary;1h/2h descriptive. Own-source runtime gates pending.
30min heartbeat updated; no promotion, cancellation, push or submission mutation.

## 19:18 CEST: topology380 complete;381 rank4 validated;382 running

Topology380 job2853556 completed0:0 at18:42:25. Own-source validation confirms
rank4 **0.19045413498523192**, rank14 **0.5589148143957957**, control
**1.832581233860754**. Rank4 wins both comparisons on all four completed
377–380 development topologies; no causal attribution or promotion.
381 rank4 validated **0.18294052924427356**; control running, pair due~22:25.
382 smoke2856937 passed; science2856938 started18:42:46 with own-source
runtime gates passed. Control due~22:45, full pair~02:55September8.
Both GPUs active; EXP096 fixed-LR successors2857762/2857764 remain queued
with correct dependencies. Terminal380 root retained,43841s accounted.
See `research_artifact/evidence/reports/exp093_terminal380_exp095_progress_2026-09-07.md`.

## 17:10 CEST: fixed-learning-rate ablation queued on existing topologies

User requested reuse of existing topology reference results to save compute.
EXP096 runs ONLY rank4_fixed_lr on377/379,4h each; native constructor changes
only lr_final_frac0.1→1.0. All other settings unchanged;141 checks passed.
Verified chains2856936 → smoke2857761 → science2857762(377), and2856938 →
smoke2857763 → science2857764(379). Each science1A10040/4CPU32G/5hcap.
Source `c578d7546253ba2a1f066d701c2152e3ac969ae73d59d16687bc1784de52c777`;
exact deployments `run_data/exp096/latest-377.json` and `latest-379.json`.
Compare frozen references in `run_data/exp096/reference-comparators.json`;
require same base/first evaluated population/scientific runtime compatibility,
retain allocation and instrumentation differences.1h/2h partial trace snapshots
are descriptive only; full4h comparison decides. No fresh confirmation claim.
Expected377~22:30–02:40,379~03:00–07:10September8 plus queue/setup.
Max two allocated GPUs; no cancellation, promotion, push or upload.

## 16:40 CEST: access restored; rank4 wins378/380; successor381 running

Validated rank4 losses378 **0.2916713265146232**,380 **0.19045413498523192**.
Rank4 now beats control on all four development comparisons; no promotion.
Recovery2855593 completed14:10:14; smoke2856935 passed and successor2856936
started14:11:13, own-source runtime gates passed.381 rank4 due~18:20,full pair
~22:25.380 rank14 continues due~18:45;382 successor chain remains pending.
Both GPU lanes active. NumPy RECORD/allocation caveat on378 retained.
See `research_artifact/evidence/reports/exp094_recovery_and_exp093_pair380_2026-09-07.md`.

## 14:09 CEST: observation blocked by expired SSH authentication

Galvani returns Permission denied (keyboard-interactive). No current scheduler
or new result state could be fetched. Last verified: both active jobs healthy,
and both EXP095 afterok chains queued. Scheduler jobs/dependencies do not rely
on the local SSH session; do not resubmit or cancel. Refresh interactive
`ssh mlcloud-galvani` with MFA to restore result validation/monitoring.
Evidence `run_data/exp095/heartbeat-20260907-1409-transport.json`.

## 13:34 CEST: evening successors queued on both GPU chains

User requested scheduling before leaving around14:00-14:30, returning17:00-18:00.
EXP095 two fresh development rank4/control pairs queued with verified afterok
chains:2855593 → smoke2856935 → science2856936(top381), and2853556 →
smoke2856937 → science2856938(top382). Each science1A10040,4CPU32G,9hcap;
four scored hours per method, reversed order.137 focused checks passed.
Source `b4115af752540889977c1ff0cfe0560990073a4fe153105acf9d92fbcbc45568`.
Exact deployments `run_data/exp095/latest-381.json` and `latest-382.json`.
Expected381~14:15–22:30,382~18:45–03:00September8, plus queue/setup delays.
Both current rank4 jobs healthy; no interim scores used to choose successors.
Successful predecessors and smokes required; failures block for diagnosis.
Two allocated GPUs maximum. Runtime/science gates pending; no promotion/push.

## 10:55 CEST: topology380 control validated; both rank4 arms scoring

Topology380 control finished at **1.832581233860754**,39503 evaluations/full4h.
Own frozen-source validation and remote/local hashes agree. Job2853556 now
runs rank4; job2855593 continues missing378 rank4. Both GPUs active.
Expected rank4 results~14:15/~14:45CEST. No matched380 result yet, no promotion.
See `research_artifact/evidence/reports/exp093_control380_2026-09-07.md`.

## 10:22 CEST: topology379 complete; topology378 recovery scoring

Job2853554 completed0:0 at10:02:49. Independently validated: rank4
**0.42058379994689504**, control **0.6743919224178451**, rank14
**0.7725300544324561**. Rank4 beats control37.6%, now two complete development
wins377/379; no promotion. EXP094 smoke2855592 passed; science2855593 started
10:03:18, own-source runtime gates passed and rank4 scoring. Expected~14:15.
Original378 base/seeds/runtime versions match; NumPy RECORD hash differs and
is retained as a provenance caveat. Topology380 control due~10:35; both GPUs
active. See `research_artifact/evidence/reports/exp093_top379_terminal_2026-09-07.md`.
Terminal379 root retained. No new launches or push.

## 07:43 CEST: missing topology378 rank4 arm queued

User requested the single missing arm using corrected worker and unchanged seeds.
EXP094 smoke2855592 waits afterany2853554; science2855593 waits afterok2855592.
Both scheduler dependencies verified after release. One A10040,4CPU32G,5h cap;
rank4 only14400s on378,optimizer92102/proposal92202.135 focused checks passed.
Source `d7cbdc7bc6646bbea809f79ea4d3b76d64865a2a878ccd14293e67648397e9ea`; exact deployment
`run_data/exp094/latest-378.json`. Expected~10:05 start/~14:15 result plus queue.
Preserve original failed378 and completed controls; no extra concurrent GPU.

## 07:02 CEST: topology377 complete; topology380 successor running

Job2852860 completed0:0 at06:30:54. Validated losses: rank4 **0.17578890302504138**,
rank14 **0.3643234379562342**, control **0.38274407204139466**. One complete
development topology; no promotion. Successor smoke2853555 completed and
science2853556 started06:31:44; frozen-source runtime gates passed, control scoring.
Both GPUs active on topologies379/380; next results~10:05/~10:35CEST. See
`research_artifact/evidence/reports/exp092_top377_terminal_2026-09-07.md`. Terminal377 root retained.

## 06:05 CEST: topology379 rank4 beats rank14; control running

Validated rank4 **0.42058379994689504** versus rank14 **0.7725300544324561**
(45.6% lower loss). Control now running on2853554, expected~10:05CEST.
Topology377 final rank14 on2852860 expected~06:30; topology380 successor
chain remains queued. Both GPUs active; no promotion. See
`research_artifact/evidence/reports/exp093_public_pair379_2026-09-07.md`.

## 03:00 CEST: topology377 rank4 beats matched control

Validated rank4 **0.17578890302504138** versus control **0.38274407204139466**,
54.1% lower loss on one development pair. No promotion. Job2852860 now runs
rank14, expected~06:30CEST. Topology379 job2853554 runs rank4, expected~06:00,
then control. Both GPU lanes active; topology380 chain remains queued. See
`research_artifact/evidence/reports/exp092_pair377_2026-09-07.md`.

## 01:58 CEST: topology379 rank14 validated

Rank14 completed topology379 at **0.7725300544324561**,79,352 evaluations
over the full4h budget. Own frozen-source validation matches remote result.
Job2853554 remains running; rank4 then control follow. No matched379 pair yet.
Topology377 control on2852860 is due~02:30CEST. Both GPUs allocated and
topology380 dependencies intact. See `research_artifact/evidence/reports/exp093_rank14_379_2026-09-07.md`.

## 22:52 CEST: corrected rank4 completes topology377

Rank4 **0.17578890302504138**,89,912 evaluations, full4h budget; independently
validated against its frozen source. Matched control is now running on2852860,
expected~02:30CEST September7; no cross-topology comparison or promotion.
Topology379 job2853554 continues rank14, first result~01:55CEST.
Both GPUs active; topology380 successor dependencies intact. See
`research_artifact/evidence/reports/exp092_rank4_377_2026-09-06.md`.

## 22:18 CEST: first matched result and overnight successor running

Topology378 rank14 **0.3764523743282512** versus control **0.468780502617297**
(19.7% lower loss), independently validated; one development pair only.
Job2851456 ended FAILED1:0 at21:51:46 when rank4 hit the old worker gate.
Failed root retained. Queued smoke2853553 completed; successor2853554 started
21:52:23 and passed frozen-source runtime/corpus/zero-evaluation gates.
Topology379 is scoring rank14, with expected full-matrix finish around10:00Sept7.
Topology377 job2852860 remains scoring rank4, result expected around22:30.
Both GPU lanes allocated; topology380 chain remains dependency-blocked.
See `research_artifact/evidence/reports/exp092_top378_terminal_2026-09-06.md`. No new jobs or promotion.

## EXP-093 queued through September7 morning and afternoon

User requested concrete work for both GPU lanes through at least09:00CEST.
Two fresh-topology reference comparisons are now in Slurm, with dependencies
verified after release. Chain1:2851456 → smoke2853553 → science**2853554**
(topology379). Chain2:2852860 → smoke2853555 → science**2853556** (topology380).
Each smoke waits afterany its predecessor; science waits afterok its smoke.
Each science job has three4h methods and a13h cap,1GPU4CPU32G; at most two GPUs
can allocate concurrently.132 focused launch/scientific checks passed.
New source `62cc3d0dddd16e65966e3bc257546e6c7f95d742df0fec953acccb128e3bc437`.
Exact archives/specs/identities/dependencies under `run_data/exp093/latest-379.json`
and `latest-380.json`. Native methods unchanged; no promotion or upload.
Expected work extends to roughly14:00/18:30CEST September7 if existing runs
complete normally; scheduler delays/failures can cause gaps. Heartbeat30minutes.

## September 6 evening: two sustained research lanes authorized

User requested immediate replacement of the idle second GPU and sustained use
of up to two GPUs until the Round2 deadline. This supersedes older concurrency
and successor restrictions below. Corrected topology377 replacement science job**2852860** is RUNNING as of18:21CEST,
oneA10040/fourCPU/32G,13h cap. Its infrastructure smoke2852811 completed0:0;
result, terminal, observer and logs hash-verified. Runtime/corpus/zero-evaluation and GPU-free-parent probes
validated against the frozen source at18:28CEST. Rank4 cleared the recovered warmup and is scoring:1,904 evaluations
at306.5 scored seconds as of18:34CEST. Exact deployment: `run_data/exp092/latest-377r.json`.
Original topology378 job2851456 remains running rank14. Both GPU lanes are now
allocated. See `docs/research/round2.md` for the current envelope.
Preserve confirmation and packaging windows; no Codabench mutation authorized.

## EXP-092 first control validated (September 6, 17:55 CEST)

Topology378 control finished its four-hour budget: best feasible loss
**0.468780502617297**, 39,569 evaluations. Frozen-source independent validation
and remote/local hashes agree. Job2851456 remains RUNNING on rank14; its first
matched comparison is expected 21:45–22:15 CEST. No promotion decision yet.
LaneA remains failed; rank4 retains the known deployed warmup-gate risk. See
`research_artifact/evidence/reports/exp092_control_378_2026-09-06.md`.

## EXP-092 monitoring transferred and local correction prepared (September6)

The existing30-minute heartbeat now targets task
`01a07696-052a-7833-91a7-49c1b7f0de3a`. LaneB2851456 remains RUNNING at14:14CEST;
its zero-evaluation corpus/runtime probe and current progress were fetched with
matching remote/local hashes (`monitor-file-hashes.json` in its canonical root).
LaneA remains failed with retained evidence; no replacement or cancellation.

The new task prepared the surgical recovered-warmup gate correction and worker
regressions in worktree `/Users/sebastianboehler/.codex/worktrees/cdbc/Learn2Design-2026`.
The deployed worker and frozen archives are unchanged. The user subsequently
authorized pushing these changes to main; the corrected future harness and
visualizer are now also integrated into this canonical checkout. That worktree owns
`docs/concept-lab/MEASURED.md`, the measured replay/exporter, and
`docs/research/round2_assessment_2026-09-06.md`. The viewer uses exact-hash EXP091
sparse vectors and topology376 reconstruction (zeroevaluations, basehashmatch),
plus captured EXP092 progress; it does not fabricate missing trajectories.

## EXP-092 lane A failed (September6 13:46 CEST)

Job2851455 failed before scored evaluations: native screen32 OOM recovered to
screen8, but our overbroad "failed" message gate incorrectly rejected recovery.
435s allocation; failed evidence fetched/hash-verified, root retained. LaneB
2851456 still running control at13:56. Its later rank4 arm has the same gate risk.
Do not change running source or automatically relaunch. See
`research_artifact/evidence/reports/exp092_lane_a_failure_2026-09-06.md`.

## EXP-092 public-reference matrix submitted (September 6)

User authorized both lanes after EXP090/091 completed. LaneA topology377 job
**2851455** started13:39:44 CEST; laneB topology378 job **2851456** submitted,
started13:41:44 CEST. Each13h maximum,1A10040,4CPU32G, Galvani gfh527/gehler.
377 order: rank4/control/rank14;378: control/rank14/rank4. Each14400s scored.
112 checks passed. LaneA zero-evaluation asset/runtime probe and GPU-free parent
gate fetched and hash-verified; laneB gate pending at13:43. Both jobs running.
Source `52cb000ff7339b2e5531d1ebff955a2b89076f7c059c5c30b5eb7e3327f28475`.
Exact deployments: `run_data/exp092/latest-377.json` and `latest-378.json`.
Protocol `lab/public_reference/preregistration.md`, native assets and hashes
`lab/public_reference/assets.json`. Rank4 only metadata API compatibility patch;
rank14/control unchanged. No successor, extension, retry or upload authorized.

EXP090 closed13:37:37: adaptive loses both paired topologies, mean+0.083914.
35 files/source verified and exact-root cleanup done;3.309722GPUh.
See `research_artifact/evidence/reports/exp090_terminal_2026-09-06.md`.
EXP091 is also closed. EXP092 is the only active campaign.

## EXP-091 completed (September 6, 12:56 CEST)

Local branches **0.444933** beat wider starts **0.829313** on topology376,
wide-minus-local+0.384379. Independent validation passed;26 evidence files and
source archive hash-verified, exact-root cleanup complete.6013seconds,1.670278GPUh.
No promotion from one pair. Only EXP090 job2850668 remains active, on its final
fixed tail at13:28. Results expected13:35–14:00. No successor launched.
See `research_artifact/evidence/reports/exp091_terminal_2026-09-06.md`.

## EXP-090 first pair validated (September 6, 12:22 CEST)

Topology374: fixed4 **0.559074**, adaptive4 **0.574751**, delta+0.015677.
Adaptive loses this pair; one replacement occurred across four checkpoints.
Independent frozen-source validation passed. Topology375 underway; no promotion.
Both exact jobs2850668/2850928 remain running. EXP091 wide tail complete,
local tail underway. Expected completion windows unchanged.
See `research_artifact/evidence/reports/exp090_first_pair_2026-09-06.md`.

## EXP-091 local versus wide exploration active (September 6)

User authorized a second two-hour lane while EXP090 runs. Job **2850928**,
Galvani gfh527/gehler, started **11:16:12 CEST**, hard end **13:16:12**,
one GPU, four CPUs,32G. Topology376:12min shared prefix, then40min each for
local four-branch continuation and an incumbent plus three independent starts.
Same archive resets and optimizer; no adaptive replacement in either arm.
Expected results around13:00–13:15 CEST including setup and validation.
112 focused checks passed. At11:50 both jobs running without stderr output.
EXP091 prefix complete, wide tail underway. Zero-evaluation probe and GPU-free
parent gate fetched and hash-verified; paired scientific validation still pending.
Source `d07888d03e1151886ae32efae5ab5913cfce13063471fedd0c71f6b26f7be672`.
Evidence `run_data/exp091/exp091-adaptive-20260906-111552-d07888d0/`.
Protocol: `lab/branching/preregistration.md`. One diagnostic pair, no promotion.
Current lab.branching is EXP091; validate EXP090 using its frozen source archive.

## EXP-082 closed (September 6, 10:34 CEST)

All12 pairs validated; relay loses all3 four-hour comparisons. Final topology329:
control **0.278703**, relay **0.623969**, delta+0.345266. Mean full delta+0.482575.
No promotion; stop this relay configuration.114 evidence files and source archive
hash-verified, final accounting retained, exact-root cleanup complete.
Total science+probe39.9275GPUh. See
`research_artifact/evidence/reports/exp082_terminal_2026-09-06.md`.
EXP090 job2850668 and EXP091 job2850928 are active. Public-reference runs remain unlaunched.

## EXP-090 adaptive allocation active (September 6)

User requested immediate second-lane tests of bounded branching and adaptive
allocation. Job **2850668**, Galvani gfh527/gehler, started **10:19:02 CEST**;
hard end **14:19:02**,1GPU4CPU32G. Two fresh topologies374/375; each12min prefix,
40min fixed four-chain tail and40min adaptive tail, order reversed across pairs.
Adaptive controller protects elite/fast improver and replaces one stagnant slot
at20/40/60/80% checks if eligible. Record replacement counts, not just losses.
114 focused checks passed (104 control-plane,10 scientific). At11:50 fixed tail
complete and adaptive tail underway on374. Zero-evaluation probe and GPU-free
parent gate fetched and hash-verified; no completed pair yet. Expected paired campaign results13:35–14:00; no promotion or successors.
Source `f91d68293fe4a440bb5b435cb670c2f1168c6494bcca8072d1750e0b3ea64f40`.
Evidence `run_data/exp090/exp090-adaptive-20260906-101846-f91d6829/`.
Frozen scheduler experiment label retains 'single-versus-branching'; actual
protocol is fixed4 versus adaptive4, documented in `docs/research/exp090_preregistration.md`.
EXP082 is now closed. Public-method jobs remain unlaunched.

## EXP-089 completed (September 6)

Job2849921 completed09:48:11CEST,6026seconds (1.673889GPUh), exit0:0.
Single **0.938467** beats parallel4 **1.000655** on topology373. Across088/089,
branching has one win and one loss: no established advantage or promotion.
Independent validation and26 file/source hashes passed; exact-root cleanup done.
See `research_artifact/evidence/reports/exp089_terminal_2026-09-06.md`.
SSH restored at10:08. EXP082 job2847257 and EXP090 job2850668 now remain active.

## EXP-088 completed (September 6)

Second-lane job2848998 completed03:28:17 CEST within its two-hour cap,
using1.667778 GPU-hours. Shared-prefix four-chain continuation scored **0.579236**
versus **0.675160** for single-chain continuation: about14.2% lower loss on
one diagnostic topology. Independently validated; no promotion or new launch.
26 evidence files and source archive hash-verified before exact-root cleanup;
nonce tombstones preserved. See
`research_artifact/evidence/reports/exp088_terminal_2026-09-06.md`.
EXP-082 job2847257 remains active. EXP-087 is unlaunched.

## EXP-082 interim result (September 6, 02:45 CEST)

Two of three four-hour pairs independently validated. On topology328, control
**0.502036** beats relay **0.746904** (delta +0.244868). Together with topology327,
relay loses both completed pairs; mean paired delta +0.551230. Final pair remains
in progress; no promotion. See
`research_artifact/evidence/reports/exp082_second_full_pair_2026-09-06.md`.

## Competition

- Public round 1 is complete. The published leaderboard corroborates the
  organizer's 2026-08-31 email: submission **48** scored **0.885837** and
  ranked **31st of 43** evaluated participants; the best score was
  **0.019674**.
- The leaderboard reports for submission 48 a mean time to best of
  **9,886.05 seconds**, **56,433.1** mean evaluations, and **0.0** failed runs.
  The leader reports **4,762.53 seconds**, **140,135.2** mean evaluations, and
  **0.0** failed runs. The organizer's Round 1 plot places ranks 1--23 ahead of
  the strongest displayed `NAAdamGD` baseline at **0.590 +/- 0.057**.
- The evaluated artifact was Codabench **48**,
  `submission_candidate_archive20_archive60.zip`.
- Codabench's last locally recorded UI status remains the stale `Submitting`
  observation from 2026-08-18; the organizer email is the newer evaluation
  evidence.
- Submission 42 is the older `submission_candidate_prefix20_reset60.zip` and was
  not replaced or deleted.
- Round 2 ends **September 13, 2026 at 13:59 CEST**, verified on the live
  phase page September 4 at 21:32 CEST. Recheck portal state before submission.
- Current top-ten research plan: `docs/research/round2.md`; resume with
  `make context`. On September 5 the user replaced the former 104 additional
  GPU-hour ceiling with **time remaining until Round 2 submission**. ML Cloud
  research is deadline-limited, with **one GPU by default**. A second GPU may
  overlap only for short jobs capped at two hours including setup, never as a
  sustained second lane. Longer experiments run sequentially. Keep the
  five-pair four-hour confirmation window and final review buffer protected.
  Existing per-job limits remain frozen; the usage ledger is accounting, not
  an active cumulative cap. Older allowance figures below are dated history.
  Candidate freeze: September 9 at 18:00; review-ready artifact: September 12
  at noon. These are planning windows, not launched jobs or upload approval.

The exact submitted artifact identity is frozen in
`submissions/current/manifest.json`.

The Round 1 evidence contract and completed retrospective are recorded in
`research_artifact/evidence/reports/round1_frontier_gap_handoff_2026-08-31.md`
and
`research_artifact/evidence/reports/round1_frontier_gap_retrospective_2026-08-31.md`.
The later public-leaderboard metric and identity audit is recorded in
`research_artifact/evidence/reports/round1_public_leaderboard_forensics_2026-08-31.md`.

## Selected policy

Clipped Adam at learning rate 0.2, preserving the best finite feasible archive,
with archive reanchor plus full Adam reset at 20% and 60% of the scored clock.

EXP-051 is the strongest submission-facing public-topology evidence: candidate
mean `1.577190` versus Adam `2.492913` over ten 20-minute topology pairs, six wins,
and paired mean delta `-0.915723`. This is not a four-hour hidden-score estimate.

## Latest experiments

- EXP082 first four-hour pair validated September5 at18:29CEST: topology327,
  optimizer82103, control0.674741 versus relay1.532333, delta+0.857592.
  Both full14400second clocks and all three remote/local hashes verified.
  One substantial harm; two pairs remain. Job2847257 continues unchanged.
  See `research_artifact/evidence/reports/exp082_full_interim_2026-09-05.md`.

- EXP087 four-hour comparison is packaged locally, not submitted or launch-
  authorized. `run_data/round2/exp087-prepared-20260905-fb411dce/manifest.json`
  binds source/control/archive/script bytes; isolated extraction reproduces the
  fingerprint and JAX-free parent imports.19 focused checks and real CPU control
  lifecycle check passed. One GPU26h includes24science hours; run only after082
  and explicit launch authorization/fresh cluster and GPU runtime gates.
  Protocol: `docs/research/parallel_four_hour_protocol.md`.

- EXP086 completed September5 at15:29:28CEST, job2847876 exit0:0,5596seconds
  (1.554444GPUh). Both pairs independently validated;30 science/control files
  plus source/observer hashes verified. Topology371 reverses the early signal:
  plain0.893609 versus annealed3.885705, delta+2.992096. Overall1win1harm,
  mean+1.459562. No promotion of this frozen noise schedule. EXP082 continues.
  See `research_artifact/evidence/reports/exp086_terminal_2026-09-05.md`.

- EXP086 first pair independently validated at14:49CEST: topology370 prefix
  2.086999, plain1.259999, annealed1.187027, delta-0.072972 (about5.8% lower).
  Matched counts1412/1414 per chain. One topology only; second prefix underway.
  See `research_artifact/evidence/reports/exp086_interim_2026-09-05.md`.

- EXP086 live probe verified at14:04CEST: A10040GB/x64, zero probe evaluations,
  expected source, parent714810 and exited probe714811 absent from GPU contexts.
  Runtime/probe-gate remote/local hashes match. Topology370 prefix is scoring
  and writing progress; both exact jobs2847876/2847257 remain running.

- EXP086 launched with explicit renewed short-overlap authorization September5
  at13:56:12CEST, exact Galvani gfh527/gehler job2847876, one A1004CPU32G,
  hard end15:56:12 including setup. EXP082 continues unchanged.
  Two fresh topologies370/371:8min shared prefix, then matched16min four-chain
  plain versus annealed-noise tails.80science minutes; no promotion from this
  diagnostic.110 focused checks and local zero-evaluation preparation passed.
  Source `653b8dc0672018f1a5e54376205b62fc52c356b0d0d2252327167526e8446d4c`.
  Remote `/mnt/lustre/work/gehler/gfh527/learn2design/exp086-branch-20260905-135541-653b8dc0`.
  Local `run_data/exp086/exp086-branch-20260905-135541-653b8dc0`.
  GPU runtime/probe validation occurs inside the allocation before science.
  No further second-GPU run, extension or retry automatically authorized.

- EXP085R completed September5 at13:18:17CEST, job2847791 exit0:0,5085seconds
  (1.4125GPUh). All eight rows independently validated;36 profile files plus
  source/observer hashes verified locally. Exact disposable remote root removed;
  controller nonce tombstones retained. EXP082 is now the sole active campaign.
  Both topologies show n8 adds less than1% throughput over n4, halving chain depth.
  No promotion from eight-minute losses. Terminal evidence:
  `research_artifact/evidence/reports/exp085r_terminal_2026-09-05.md`.

- EXP085R six of eight rows independently validated at13:03CEST. Topology351
  n4/n8:2956/2968 evaluations,739/371 per chain. The second topology reproduces
  throughput saturation (n8 adds0.4% over n4). n2 underway, then n1; exact job
  2847791 remains running. See interim report for raw hashes and scoped results.

- EXP085R first topology complete and independently validated at12:44CEST.
  n8:2992 evaluations,374 per chain,loss4.081799; n4:2964 evaluations,741 per
  chain. Doubling chains adds only0.9% total evaluations on this topology.
  Four of eight cells valid; topology351/n8 underway. Both larger populations
  complete after probe isolation. See the interim profile report; no promotion.

- EXP085R n4/topology350 independently validated September5 at12:31CEST:
  2964 evaluations,741 per chain,loss4.303625. It completes after probe isolation,
  unlike the memory-confounded original allocation. Three of eight cells valid;
  n8 underway. Raw SHA and reconstruction are in the interim profile report.

- EXP085R first two rows independently validated September5 at12:19CEST.
  Topology350 n1/n2:1320/2102 total evaluations,1320/1051 per chain,
  losses0.923848/3.895571. Parent GPU isolation and raw remote/local hashes pass.
  Two of eight cells complete; n4 underway at12:24. No configuration selection
  from these eight-minute losses. See
  `research_artifact/evidence/reports/exp085r_profile_interim_2026-09-05.md`.

- EXP085R launched with renewed user authorization September5 around11:54CEST,
  exact Galvani job2847791 (gfh527/gehler), one A100, hard2h including setup.
  Separate probe child exits before workers; mandatory parent/probe GPU-context
  absence gate. Eight eight-minute cells n1/2/4/8 x topologies350/351,64science
  minutes.112 focused science/controller checks passed before launch.
  Source `93441757c26defd4375226751c7c17be276f2f6a52aeca1b448c473514e9e41b`.
  Root `/mnt/lustre/work/gehler/gfh527/learn2design/exp085-profile-20260905-115302-93441757`.
  Local root `run_data/exp085/exp085-profile-20260905-115302-93441757`.
  Original job2847777 remains cancelled and preserved.
  EXP082 continues; no third GPU, extension or automatic retry.

- EXP085 job2847777 cancelled with explicit user authorization September5 at
  11:44:48CEST. Terminal `CANCELLED by 5394`,2389seconds (0.663611GPUh),
  absent from queue. All35 raw/probe/log/control/terminal files hash-verified
  locally; remote root preserved. No retry authorized. EXP082 continues.
  Completed scores are evidence from a memory-confounded allocation, not a
  clean comparison of available GPU capacity. See EXP085 closure.json.

- EXP085 memory confound identified September5 around11:39CEST, job2847777
  still running. Exact-job process inspection: parent runner PID3770608 holds
  30,792MiB GPU memory while topology351/n8 worker PID749121 holds9,028MiB.
  The in-process GPU probe leaves JAX allocation alive in the orchestrator.
  Topology350 n1/n2 complete, n4/n8 OOM, n16 autotuning failure. These are not
  clean GPU capacity measurements. Preserve raw evidence; no auto-cancel/retry.
  Future fix: execute zero-evaluation GPU probe in a child that exits before
  workers; keep orchestration free of GPU initialization.

- EXP082 exact repeat validated September5 at11:12CEST: topology323/seed82101
  relay0.755247 versus control0.680366, delta+0.074881; original delta-0.100919.
  All nine short rows complete; the eight-primary-pair aggregate stays unchanged.
  Repeat SHA256 `d9b3d3c771ab1ab77b207a3a762fb7079bed907e37c0d5aecaf89def48c7a680`.
  Three full four-hour pairs began around10:24; estimated terminal tomorrow
  September6 at11:00–12:00CEST, hard allocation end18:43. No promotion.
  EXP085 zero-evaluation GPU probe fetched and hash-verified; runtime is the
  expected A100/x64/evaluator, both topology identities bound. Both jobs running.

- EXP-085 profile launched September5 around11:05 CEST as exact Galvani job
  **2847777**, usergfh527/accountgehler, one A100,4CPU/32G, hard two-hour
  allocation including setup. Ten eight-minute cells: populations1/2/4/8/16
  across topologies350/351,80science minutes. Nested starts and existing20/60
  archive resets; profiling only, no promotion. EXP082 continues independently.
  Source `93aba146db6e11a0a6563d489d6177096841fa6111430a1e92e73cc258319f81`.
  Exact root `/mnt/lustre/work/gehler/gfh527/learn2design/exp085-profile-20260905-110413-93aba146`.
  Local evidence: `run_data/exp085/exp085-profile-20260905-110413-93aba146`.
  No extension, retry or sustained second-GPU follow-up authorized.

- September5 robustness fix (future source only): basin steps now count accepted
  evaluations; identity-verified arm failures are recorded and independent arms
  continue, with no promotion from incomplete matrices. Shared identity/runtime
  failures remain fatal. Twenty focused checks pass. Historical EXP084 source
  archive and remote deployment retained unchanged; no retry launched.
  Existing research heartbeat now checks every five minutes. Parallel-long
  preparation remains the next priority for the free GPU slot.

- EXP-084 stopped September 5 at 09:37:57 CEST: exact science2847606
  `FAILED|1:0`, 18,544 seconds. The topology341 corpus worker completed, but
  frozen validation rejected 10,596 chain steps versus 10,595 logged evaluations.
  Four earlier rows independently revalidate; the fifth is not accepted.
  All 28 science raw/log/ledger files match remote SHA256; remote root retained.
  No retry or cleanup. Probe plus science used 5.201389 GPU-hours.
  See `research_artifact/evidence/reports/exp084_failure_2026-09-05.md`.
  EXP-082 remains running; only one GPU slot is occupied by these campaigns.

- EXP-082 eight primary short pairs validated September 5 at 09:33 CEST:
  topology326/optimizer82102 relay `0.483684` versus control `0.444787`,
  delta `+0.038897`. Across four topologies and two optimizer seeds: three
  wins, five harms, mean delta `+0.042264`. Exact repeat and conditional
  four-hour comparisons remain outstanding; no promotion.
  Pair SHA256 `5fdc81b3094b3b9ebe4e054d8413bb675f555520725da8bb6cab8593675c0e98`.
  EXP-084 topology341 random arm also validated (`0.628027`, 10,722 evaluations);
  its paired control and corpus results are not yet available locally.


- EXP-082 seventh short pair validated September 5 at 07:44 CEST: topology325,
  optimizer82102, relay `0.472467` versus control `0.466653`, delta `+0.005814`.
  Seven pairs: three wins, four harms; descriptive mean `+0.042745`, across four
  topologies with uneven seed coverage. No overall advantage or promotion.
  Raw pair SHA256 `6b1d418dce677112c5a7b960c712f2044ee8a117e083cf420f967a832bb2c3a9`.

- EXP-084 first complete topology group validated September 5 at 07:39 CEST:
  topology340 control `0.786791`, random `0.442918`, corpus `0.456490`.
  Corpus-minus-control `-0.330301`; corpus-minus-random `+0.013572`.
  Both multi-start arms win this one group, with no corpus-specific advantage.
  Corpus selected its third chain; its best was already reached during screening
  and did not improve during continuation. Three topology groups remain.
  Corpus row SHA256 `1a149a39e45b9dbe0370977cec4baab1d8bba583da3d667460c64f57a97f38b7`.

- EXP-084 first random/control pair validated September 5 at 06:36 CEST:
  topology340 random `0.442918` versus control `0.786791`, delta `-0.343873`.
  Evaluation counts 10,514 versus 10,599. The fourth screened chain was selected
  and improved further during continuation. One topology only; corpus arm and
  three other groups pending. Report: `research_artifact/evidence/reports/exp084_interim_2026-09-05.md`.

- EXP-082 sixth short pair validated September 5 at 06:04 CEST: topology324,
  optimizer82102, relay `0.483948` versus control `0.506204`, delta `-0.022256`.
  First six pairs have three wins and three harms; descriptive mean delta
  `+0.048901` (four distinct topologies, uneven seed coverage). No aggregate
  advantage or promotion. Raw pair SHA256
  `c44dd5bdadfd549df014b74883608f1d8b62dda3c28b4139ea32276b09217aea`.

- EXP-082 interim update, September 5 at 02:08 CEST: fourth short pair
  (topology 326 / optimizer 82101) independently validated: relay `4.464954`
  versus control `4.146198`, delta `+0.318756`. BFGS created a new feasible
  best, but the control improved further. First four pairs: two wins, two harms,
  mean delta `+0.074070`; no aggregate advantage or promotion. Pair SHA256
  `24f969b9c8b6a1c7952a976d70afd10584ec2e14e1e17fec803b2387551d505a`.
  Exact science job 2847257 remained RUNNING at 02:43 CEST, elapsed 8:00:23.

- EXP-084 science launched September 5 at about 04:29 CEST as exact Galvani
  job **2847606**, user gfh527/account gehler, one GPU, 14-hour cap. First worker
  passed exact GPU-probe identity before evaluation. Probe **2847596** completed
  `0:0` in 181 seconds; logs, controller records and runtime hashes verified.
  Source remains `9a374869edaf496b0c89cdba996cec280b0ebfbccbc63cb4a73cd8fa4835839c`.
  Remote root `/mnt/lustre/work/gehler/gfh527/learn2design/exp084-basin-20260905-0154-9a374869`;
  local evidence under the same basename in `run_data/exp084/`.
  CPU/GPU parameter hashes differ; topology bases, donor choices and mappings
  agree. The frozen worker enforces full equality with the GPU probe, not CPU.
  The existing **14.5 GPU-hour** reservation covers probe and science; **86.86**
  hours remain unreserved, including the protected 40-hour confirmation lane.
  No source changes, automatic retries or cleanup on failure.
  First control row (topology340, optimizer84101) hash-verified and independently
  validated at 05:33 CEST: best feasible `0.786791`, 10,599 evaluations. No paired
  basin result yet. Raw SHA256
  `d6ec7a02f24c30f0970e9d855e3c9ccee5a017de05757ecd1edd04fe2666d097`.

- EXP-082 fifth short pair validated September 5 at 04:30 CEST: topology 323,
  optimizer 82102, relay `0.579862` versus control `0.560483`, delta `+0.019378`.
  First five pairs: two wins and three harms, descriptive mean `+0.063132`.
  These reuse four topologies across seeds, not five independent topologies.
  Fifth pair SHA256 `191991cc27ecc0feebb16d8f5472b252bc2223cc76adbc4741faca236d180c39`.

- EXP-082 interim update, September 5 at 00:00 CEST: third short pair
  (topology 325 / optimizer 82101) is independently validated: relay `1.457982`
  versus control `1.235311`, delta `+0.222671`, no new BFGS feasible best.
  First three paired deltas average `-0.007491` with two wins and one harm;
  the campaign remains incomplete and no promotion is supported. Raw pair SHA256
  `a365d9254a209eaa8283cebd7e0afbd0fbf21aa9142a4d971fa884277784d6b9`.

- EXP-082 interim update, September 4 at 23:18 CEST: two short pairs are
  independently validated. Topology 324 / optimizer 82101: relay `1.397073`
  versus control `1.541300`, delta `-0.144227`; topology 323 delta `-0.100919`.
  BFGS contributes a new feasible best in both. Campaign remains running;
  these two pairs do not authorize promotion. Second pair raw SHA256:
  `37d080dba0650d9ab027d0f1a24da307777b938f0f2a62473e7555671e2f932b`.

- EXP-083 is closed, September 5 at 00:29 CEST: 23/24 valid rows (11 plain,
  12 traced); wrapper exit124, missing `11-plain.json`. Last worker finished
  before final fetch. Exact RunPod `mvig8wiq9mdgzq` deleted after all raw/probe
  JSON and logs were hash-verified locally. No replacement or top-up.
  All eleven traced comparisons first diverge in gradients at identical inputs.
  Conservative usage debit: **2.64 GPU-hours**, leaving **101.36** of the
  104-hour ceiling. `lab/round2_usage.json` is the cumulative usage ledger.
  Existing volumes still cost $0.03/hour; observed balance $0.524339.
  Terminal report: `research_artifact/evidence/reports/exp083_terminal_2026-09-05.md`.


EXP-056--062 tested the topology-initialization branch. Typed-donor transfer and
richer graph/topology-residual endpoint models were rejected. EXP-059/060 found a
topology-disjoint endpoint signal, but EXP-062 rejected its static downstream use:
the confidence-gated role prior won 2/5, had paired mean delta `-0.236713`, and
incurred `+3.361586` worst harm. EXP-061 also found the six older common-state
labels insufficient for a learned selector.

EXP-063 completed a zero-evaluation protocol audit under earlier source
fingerprint
`1e7020f1a785f2383b285073869833df89612e87190d75d335a341a1c66cd641`;
it did not audit the final executed EXP-065 source fingerprint
`32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.
EXP-064 then completed a source-matched H100 compatibility preflight with zero
pre-clock evaluations for the final fingerprint. EXP-065 produced five
independent paired topology labels at a shared fork:
two `role-prior-rescue` wins, two `archive-reset` wins, and one best-feasible-loss
tie. Mean rescue-minus-archive delta was `-0.275701`, but the worst rescue
regression was `+2.166648`. The uniform-action lane is closed; the selector-data
lane is open. EXP-066 was the conditional two-topology extension and was not run.

EXP-067 used zero Objective evaluations to freeze a posthoc candidate rule from
those five development topologies. Raw positive cosine is ascent-like;
`descent_alignment = -raw_cosine`; the geometry is the last evaluated
gradient/update leading into the fork. The zero threshold is posthoc and needs
frozen testing on fresh topologies. There is no trained controller, and submission
48 is unchanged.

EXP-080 replayed the two EXP-065 rescue-winning development topologies at the
historical 240-second horizon, crossing the exact archive/rescue parameter
actions with reset/retained fork Adam state. Both reset controls reproduced the
rescue ordering, and retaining state flipped neither winner. State retention
changed the rescue-minus-archive regret from `-2.372886` to `-2.179050` on
topology 174 and from `-0.155200` to `-1.472481` on topology 176. Under the
preregistered rule, horizon is sufficient to explain the reused-topology
mismatch and retained state is not required for the rescue ordering. This is a
two-topology, one-optimizer-seed mechanism result, not a generalization or
submission result.

EXP-081 completed the first full scientific ML Cloud workflow on Galvani after
an initial zero-evaluation infrastructure failure. Probe job `2847075` and
science job `2847087` both completed with exit `0:0`; the science allocation ran
three valid 300-second submission-48 repeats. Equal-clock best feasible losses
were `0.944503`, `4.723350`, and `1.283736` (mean `2.317196`, spread
`3.778847`). Allocation-specific runtime fingerprints were recorded rather than
used as a cross-allocation equality gate, while scientific source, evaluator,
device class, topology, seeds, base, and fork identities remained hard checks.
This is measurement calibration and end-to-end execution evidence, not E1 or a
performance promotion.

EXP-082 is the authorized guarded archive-to-curvature follow-up. Its frozen
short campaign uses four fresh topologies, two optimizer seeds, one exact
repeat, a shared 20-minute submission-48 prefix, and paired 40-minute Adam/BFGS
relay tails. If at least one valid short relay creates a new finite feasible
incumbent, three fresh paired four-hour transfer runs follow. Probe job `2847254`
completed with zero Objective evaluations and exit `0:0`; science job `2847257`
is running on Galvani under source fingerprint
`66be56aec36fc147cc37e58849a2bab13d21888adc9c654da0fabc8def7dfc1b`.

At 21:23 CEST September 4, the same science job remained RUNNING with no
restarts after MFA reconnection. The first short pair was fetched, hash-checked,
and independently recomputed from its feasible traces: control `0.918833`,
relay `0.817914`, delta `-0.100919`. This is one pair, not a campaign average.
The live Round 1 leaderboard was rechecked and unchanged; Round 2 has no
published results. See
`research_artifact/evidence/reports/exp082_first_pair_and_continuation_2026-09-04.md`
for evidence, the offline validator, and the bounded design envelope for the
user-authorized future four-hour reset and meta-policy work. No new campaign
has launched from that design envelope.

EXP-068 completed CPU and GPU action-grammar preflights with zero Objective
evaluations. EXP-069 and EXP-069R failed their frozen schedule/accounting
contracts after incomplete single-topology work. EXP-069S preserved accepted
topology-308 rows but the campaign failed with `measured phases do not conserve
the scored tail clock`. None of EXP-069/069R/069S is performance evidence for an
action, controller, or submission change.

The Round 1 frontier-gap retrospective concludes that the `0.885837` result was
compatible with the campaign's coarse four-hour forecast, while rank 31/43 and
the reported `0.019674` best score falsified the project's frontier calibration.
Round 2 should stop tuning reset timing and first validate a public
restart-population family plus matched A40/A100/H100 transfer. EXP-072 provided
the first positive true-parallel short-horizon screen: on diagnostic topology
seeds 140 and 144, both eight-chain variants beat the exact control twice and
exceeded 2.20x control evaluations. The frozen gate selected the simpler
`parallel8-archive20-archive60` arm with paired mean delta `-0.854054` versus
`-0.848260` for the stagnation-restart variant. This is two-topology diagnostic
evidence, not fresh-topology or four-hour confirmation.

EXP-074R recovered the missing topology-319 parallel-8 row. It was `+0.205732`
worse than the inherited control but `-1.888610` better than a newly matched
control while delivering 2.26x the control evaluations. The discrepancy between
the two identity-matched control outcomes prevents treating either delta as a
stable effect estimate. The frozen gate advanced to diagnostic population
scaling. On topology 140, parallel-16 delivered 1.106x the parallel-8 evaluations
but regressed loss by `+1.069244`, exceeding the frozen `+0.75` harm limit.
The campaign failed before a parallel-32 or topology-144 row was synchronized,
so the scaling gate is incomplete and no larger population is selected. The
terminal evidence report is
`research_artifact/evidence/reports/exp074r_terminal_result_2026-09-01.md`.

The topology-319 audit found no recorded scientific-source, task, base, initial
state, or explicit RNG-path mismatch between the EXP-072 and EXP-074R controls.
It could not recover a unique numerical cause because the historical rows lack
evaluator-binary, installed-runtime, GPU/driver/XLA, cache, and equal-evaluation
provenance. EXP-075 therefore bound one exact A100 runtime/evaluator and tested
six fresh pairs plus an exact same-state repeat. Parallel-8 won 4/6 primary pairs,
had median delta `-1.027345`, mean delta `-0.636427`, and minimum throughput
`2.185915x`, but incurred `+1.539675` worst harm. The repeated topology-320 pair
reversed from delta `-2.346304` to `+1.803951`; control and parallel within-arm
loss spreads were `2.963545` and `1.186710`. The frozen decision is
`stop_parallel8_family`: no long gate, scaling run, or submission action is
authorized. See
`research_artifact/evidence/reports/exp075_terminal_result_2026-09-01.md`.

EXP-076 froze a source-pinned comparison of submission 48, the public NAAdam
recipe, and NAAdam plus archive20/archive60 resets, with conditional p2/p4/p8
profiling. Its local zero-evaluation source/evaluator audit and live cost gate
passed, but the first remote setup task failed during the pinned package install.
The durable failure was fetched and hashed before cleanup; no runtime probe,
Objective evaluation, scientific row, or gate result exists. Python 3.10 versus
JAX 0.9.0.1's Python 3.11 minimum is the leading explanation, but missing pip
resolver output and target-venv identity prevent a unique root-cause claim. See
`research_artifact/evidence/reports/exp076_terminal_setup_failure_2026-09-01.md`.

EXP-076R retried only the infrastructure boundary while preserving EXP-076's
scientific source fingerprint. Python 3.11 setup and the zero-evaluation H100
runtime/evaluator probe passed, and all nine Stage-A rows were durably hashed.
Official NAAdam versus submission 48 had primary deltas `-0.737467` and
`+0.553260`, mean `-0.092104`, then reversed to `+3.247406` on the exact repeat.
Adding archive20/archive60 resets harmed both primary states by `+0.464935` and
`+0.998713` versus official NAAdam. Both frozen gates failed, so p2/p4/p8,
long-run, and submission stages were not authorized. The terminal decision is
`stop_naadam_family`; see
`research_artifact/evidence/reports/exp076r_terminal_result_2026-09-01.md`.

## Operations

- EXP-082 science job `2847257` is running on `galvani-cn214` under exact
  campaign root
  `/mnt/lustre/work/gehler/gfh527/learn2design/exp082-e1-20260904-183437-66be56ae`.
  Probe job `2847254` completed in `00:04:29` on `galvani-cn229`; its fetched
  result matched remote SHA-256
  `f434bbecbfa5bdfc7d7566304ef7c4f228e62127ba2fee2fab79ec556900b503`
  and validated one A100-PCIE-40GB, the frozen evaluator, 11 task identities,
  and zero Objective evaluations. The science job was submitted once with a
  two-day Slurm limit. A detached exact-job observer and quiet heartbeat are
  active; neither may resubmit or cancel automatically. Cleanup remains denied
  until terminal evidence is fetched and independently validated locally.
- EXP-081 is terminal under campaign source fingerprint
  `bf01c029a5ca3cc873a99c0c864b678139e87b1353f1b110c8356b554f600da8`
  and git commit `eb0a05383467cdfab3273cda322885018a98d190`. Probe job
  `2847075` completed in `00:02:33` on `galvani-cn207`; science job `2847087`
  completed in `00:21:07` on `galvani-cn232`. Three raw repeat rows and their
  summary were fetched with matching remote/local hashes and independently
  validated before cleanup. The exact remote campaign root is absent, both jobs
  are absent from `squeue`, terminal `sacct` rows remain `COMPLETED|0:0`, and
  immutable nonce tombstones are preserved. This verifies scheduling,
  execution, result retrieval, validation, and post-retrieval cleanup for the
  Galvani A100 lane. No E1, submission, Codabench, W&B, or performance action is
  authorized.
- EXP-080 is terminal under campaign source fingerprint
  `a639893fcdbd3863fadb746c13ff4d52b98aa6b92a4392846adc0a654aec7f94`,
  runtime fingerprint
  `ec160314b8fec9f0c4d3b6dbc7e33da765445c636825716e8ab2218913c4cf30`,
  and evaluator fingerprint
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
  All eight A100 rows passed identity, state-mode, trace-count, and >=240-second
  checks. Exact pod `r8dbdxvaidb7zg` returns 404, the pod list is empty, and
  account spend settled to the `$0.03/hour` ambient rate. Observed balance
  delta was `$1.294807`; ending balance was `$5.419572`, above the `$4` floor.
  No selector, submission, Codabench, or W&B action occurred.
- EXP-076R is terminal under the preserved scientific source fingerprint
  `5930d8c63519a44190a04c6dcff25fca13985ceb451681784bce04f7d4c92a23`,
  retry-controller fingerprint
  `0932ab24d1379ea7851063a95a8b0527b11b34d245a7ce20a56441a5a1913053`,
  runtime fingerprint
  `46646984a21c8c12142fec60de4ccc5de515d038a2c61618c4f868d1306cc05a`,
  and evaluator fingerprint
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
  All nine Stage-A rows are exact-hash manifested. Exact pod
  `hyrfkuk3j2sywq` is absent and cleanup is confirmed. Estimated provider cost
  was `$3.542072`; the post-cleanup balance snapshot was `$13.977821`, above the
  `$4` floor. No Stage B, p2/p4/p8, long run, submission, W&B, or latenttrace
  action occurred.
- EXP-076 is terminal with `stop_without_scientific_gate` under source
  fingerprint
  `5930d8c63519a44190a04c6dcff25fca13985ceb451681784bce04f7d4c92a23`.
  The terminal ledger records exact pod `rxlvjubymkvjsy` cleanup as confirmed;
  its launch-gate balance was `$16.737952`, above the `$4` floor. The ledger has
  an empty scientific result manifest and preserves setup failure SHA-256
  `cbae88122b6b8af0135067f729c74fdc858c7c470dd12752b7cb7394aba9de1c`.
  There is no automatic relaunch; a new source-frozen retry requires explicit
  authorization, Python 3.11+, and durable installer diagnostics. Codabench,
  submissions, W&B, and latenttrace were untouched.
- EXP-075 is terminal under campaign source fingerprint
  `7f2b16db01b15b54b392892736a09cbc822e837588ea6de8fa376661fda5494e`,
  runtime fingerprint
  `6cd4654201384559bad6f5d22366cd0dcb8cb4ca6d540b94a0bf97d5bb95fa95`,
  and evaluator fingerprint
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
  All 14 rows are exact-hash manifested, independent recomputation matches the
  terminal gate, and exact pod `kirjzz9xpc8yo0` is absent. GPU-only estimated
  cost was `$4.695658`; the post-cleanup balance snapshot was `$16.946461`, above
  the `$4` floor. Codabench, submissions, W&B, and latenttrace were untouched.
- EXP-074R is terminal under source fingerprint
  `620953ff35f77fb2c973a048b1c7df03c636d5694ecaa2cc450bed44819a47e1`.
  Its recovery gate advanced, but its population-scaling lane failed with
  `RemoteWorkerFailed: exit=1 result_exists=True` after durable topology-140
  parallel-8 and parallel-16 rows. The remote failure row was not synchronized
  and is not evidence. The scaling gate is incomplete; parallel-16 is already
  ineligible on worst harm, and parallel-32 remains unevaluated. Exact pod
  `dr3ybs7656huvp` is absent and cleanup is confirmed. No fresh topology,
  four-hour run, relaunch, submission, W&B, or latenttrace mutation occurred.
  The first EXP-074 source `a78f8fa4...` remains an immutable zero-evaluation
  transport failure.
- Future GPU campaigns must use the shared detached remote-task control plane in
  `lab/campaigns/resilient_remote_tasks.py`, backed by the frozen v1
  `remote_tasks.py`, `remote_worker.py`, and `ssh_remote_tasks.py`. Scientific
  commands run under an idempotent remote supervisor; SSH is limited to bounded
  submit, inspect, and exact-hash result-fetch calls. A reset after launch
  therefore reconnects to the same task ID without relaunching, while exact
  resource-identity mismatch fails closed. A nonzero worker exit with a durable
  result now fetches and hashes that failure row before cleanup, preserving the
  underlying exception locally instead of collapsing it to
  `exit=1 result_exists=True`. This future-only wrapper does not alter or
  retroactively repair frozen EXP-070--074R source or evidence.
- EXP-072 is terminal under source fingerprint
  `301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`.
  Stage A passed and selected `parallel8-archive20-archive60`; Stage B then
  failed on a local SSH timeout after the topology-319 control had durably
  completed. Because its paired parallel row was never run, topology 319 is not
  comparative performance evidence and the Stage B gate is incomplete. Exact
  pod `uyzpw9t0uoynt7` is absent, and no Stage C or four-hour run was authorized.
- EXP-073 is terminal under source fingerprint
  `037d6481efd9368169157dea23aebd85bf54a369c6b218dad53880d2661b5e42`.
  The zero-evaluation A100 preflight passed, but the exact pod's SSH connection
  reset during the first missing EXP-072 Stage B task. No new result row was
  durably synchronized, so Stage B remains incomplete and neither Stage C nor
  the independent 8/16/32 population screen began. Exact pod
  `9x4u422bn2ze4d` is absent and cleanup is confirmed. EXP-073 provides no new
  performance evidence and authorized no fresh-topology scaling run, four-hour
  run, or submission change.
- EXP-070 is also terminal with `TimeoutExpired` before a valid Wave-A pair on
  exact pod `326pp3hwpcmen2`; that pod is absent. Earlier failed attempts remain
  preserved under `run_data/exp070_restart_cma/attempts/`.
- EXP-071 is preregistered but not launched under source
  `4be263624c3e3d66837dff746852a9cfa81d38b5bdb8900d3f39f38ecc47d0c7`:
  one 14,400-second topology-317 pair compares exact 20/60 archive reset with
  20/40/60/80 reset, and spends a counterbalanced 3,600-second topology-318
  replication only after a long-pair delta at most `-0.10`. It remains unrun and
  has no inherited authority from EXP-072.
- EXP-065 is complete and records `ran_extension: false`; EXP-067 is a local,
  zero-evaluation hypothesis freeze.
- Do not query or touch latenttrace or unrelated infrastructure.
- Raw JSON is authoritative; W&B is secondary telemetry.

## Working tree

The cutoff-76 source snapshot does not preserve exact executed source for EXP-056--062;
similarly named checkout paths are not presented as
fingerprint-verified execution source. Frozen raw outcomes remain authoritative.
The expanded snapshot preserves the earlier cutoff-67 bytes byte-identically and
adds terminal post-cutoff source and evidence, including the EXP-075 audit,
runtime probe, ledger, gate, and 14 result rows, plus the terminal EXP-076
authority audit, campaign ledger, and durable setup failure, and the EXP-076R
setup, runtime probe, terminal ledger, rejected gate, and nine result rows. No
completed campaign bytes were rewritten.
