# Current Learn2Design status

Last reconciled: 2026-09-07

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
