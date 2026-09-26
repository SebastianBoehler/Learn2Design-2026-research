# Current Learn2Design status

Updated September 26, 2026 at 11:18 Berlin after FRESH-PANEL-001 dispatch.
Its four new matched lanes are active; completed earlier results and their
retention remain as recorded below. Cluster observations are timestamped,
not continuous monitoring. Replace current summaries when facts change.

## Active fresh public-topology matched panel

`FRESH-PANEL-001` tests frozen submitted policy 213 (`S`) against the existing
source-power policy `H` on four newly sampled public 3×3 topologies. Each lane
runs S then H for 14,400 scored seconds per arm, with the same topology,
optimizer seed, proposal seed and base within its pair. The first three lanes
were required; the fourth was admitted after the 11:17 Berlin aggregate A100
partition check showed one idle node while all three required S controls were
running. This is an exploratory public transfer test, not a hidden Round 3
score. See the [frozen protocol](lab/fresh_panel/preregistration.md),
[frozen base audit](lab/fresh_panel/bases.json), and exact
[deployment](run_data/fresh-panel/deployment.json). Source hash:
`3af0ffbd50c741e40eb7c8f4cf253c8f0225eb4f5c315d8dc64b1d9c74b8f22b`.

At the 11:18 Berlin exact-ID `sacct` readback, zero-evaluation smokes
2917670/2917674/2917678/2917682 were `COMPLETED 0:0`; S full jobs
2917671/2917675/2917679/2917683 were `RUNNING`; the four H smokes and full
jobs were `PENDING (Dependency)`. All 16 registered Galvani IDs are
2917670–2917685 under user `gfh527`, account `gehler`. There are no scored
endpoints yet. `afterok` dependencies and no-requeue policy block a failed
lane; no retry or replacement is authorized. Retain and validate all
successful raw with `lab.fresh_panel.retention` after terminal accounting.

## Completed fresh public-case matched lane

`FRESH-PAIR-001` is a separate fourth serial Galvani A100 lane, authorized
September 25 for a full-budget public generalization check. Its
[preregistration](lab/fresh_pair/preregistration.md) freezes U427 followed by
N427 on the same public base and optimizer/proposal seeds, each for 14,400
scored Objective seconds. Topology 427 had no prior scored development result
in the recorded audit; graph-equivalence closure is unproved. Topology 428
remains unused. This is not the competition's hidden evaluation.
The frozen source is
`dd556160ea90ce07375fed0d69289d4b2df4d3b3c1a40506f83c5f758d08a795`;
[deployment.json](run_data/fresh-pair/deployment.json) records exactly four
jobs, all `COMPLETED 0:0` by 07:06 Berlin. Both full raw directories passed
source, base, clock, curve, method and auxiliary validation; the
[U receipt](run_data/fresh-pair/retention-arm-0.json) and
[N receipt](run_data/fresh-pair/retention-arm-1.json) retain 745 files together.
U427 finished **0.305777** versus N427 **−0.003734**: preregistered U−N is
**+0.309511**, a case-specific loss for U. Exact
[terminal accounting](run_data/fresh-pair/terminal-accounting-20260926.json)
and 43 downloaded [allocation/log files](run_data/fresh-pair/allocation-retention-20260926.json)
complete the record. See the [short first read](docs/research/2026-09-26-followup-first-read.md).

## Read next

- [Current experiment evolution](docs/research/current-experiment-evolution.md):
  combined typed graph from the frozen experiment catalog and current campaign
  records. Update its source with `make current-graph`.
- [ARA principles and current alignment](docs/research/2026-09-26-ara-alignment.md):
  principle-level comparison and targeted documentation improvements; no schema
  migration.

- [September 26 first read](docs/research/2026-09-26-followup-first-read.md):
  all retained follow-up and 427 endpoints, raw/log accounting, preregistered
  comparisons and limits before specialist review.
- [Latest raw synthesis](docs/research/2026-09-25-followup-synthesis.md):
  complete C/P/U/L/R endpoints, physical geometry, disagreement boundaries,
  telemetry limits and the next decision.
- [FOLLOWUP-WAVE-001 preregistration](lab/followup_wave/preregistration.md):
  exact three-lane full-budget design, measured controls, seeds, mechanism
  gates, falsifiers and no-retry resource bound.
- [Four independent September 25 reviews](docs/research/2026-09-25-followup-mathematics.md):
  mathematics, [ML](docs/research/2026-09-25-followup-ml.md),
  [physics](docs/research/2026-09-25-followup-physics.md), and
  [systems](docs/research/2026-09-25-followup-systems.md) on the retained
  NEXT-WAVE-001 raw.
- [September 25 next-task handoff](docs/research/2026-09-25-next-thread-handoff.md):
  validated next-wave results, profiling inventory, research lessons and the
  requested three-lane follow-up through September 26 morning.
- [Next three-lane development proposal](docs/research/2026-09-25-next-wave-proposal.md):
  one limited contemporary clock/control wave and one distinct-method wave,
  now deployed as NEXT-WAVE-001 after source validation.
- [Completed overnight-wave results and plots](docs/research/2026-09-25-overnight-wave-results.md):
  three-case P/M/T comparison, matched controls, raw mechanism findings and
  updated figures.
- [Overnight-wave provisional 426/425 comparison](docs/research/2026-09-25-overnight-wave-interim.md):
  six validated full-budget arms, matched controls, and mechanism interpretation.
- [P426 full-budget repeat](docs/research/2026-09-25-overnight-wave-426-repeat.md):
  validated 0.405114 endpoint versus previous P0.154376, exact acquisition
  agreement, early continuation divergence, and changed donor lineage.
- [Overnight-wave raw review and methods](docs/research/2026-09-24-overnight-wave-review.md):
  independent persona findings, pipeline gaps, exact P/M/T hypotheses and
  validation limits. [Frozen protocol](lab/overnight_wave/preregistration.md),
  [exact jobs](run_data/overnight-wave/deployment.json).
- [Complete second-wave results](docs/research/2026-09-24-second-wave-results.md):
  validated REFINE, PORTFOLIO and DRIVE endpoints, mechanisms and 426 plot.
- [Second-wave raw retention receipt](docs/research/evidence/2026-09-24-second-wave-retention.json):
  six validated raw directories, 338 files and 288 MB retained locally.
- [Raw coverage and geometry explanation](docs/research/2026-09-24-raw-coverage-and-geometry.md):
  33 earlier complete science-arm census, supported method findings and limits.
- [Full-data review and method synthesis](docs/research/2026-09-24-next-synthesis.md):
  measured bottlenecks, Q mechanism and the now-completed historical schedule.
- [Original next-search preregistration](lab/next_search/preregistration.md):
  Q/S/U comparison on 427/428, superseded before any science ran by the
  user-directed pivot. [Exact submitted jobs](run_data/next-search/deployment.json)
  and [cancellation receipt](run_data/next-search/pivot-cancellation-20260924.json).
- [Completed Q development protocol](lab/quota_dev/preregistration.md): three full
  Q arms on already measured 423/425/426, after the existing Q425 mechanics
  pilot. [Exact new jobs](run_data/quota-dev/deployment.json).
- [Completed second-wave protocol](lab/second_wave/preregistration.md): REFINE,
  PORTFOLIO and DRIVE on measured426 after the Q jobs, with pilot and full
  validation. [Exact submitted jobs](run_data/second-wave/deployment.json).
- [Complete Q development results](docs/research/2026-09-24-q-development-results.md):
  all three validated four-hour endpoints and updated comparison curves.
- [September 24 specialist reviews](docs/research/2026-09-24-next-mathematics.md):
  mathematics, [ML](docs/research/2026-09-24-next-ml.md),
  [physics](docs/research/2026-09-24-next-physics.md), and
  [systems](docs/research/2026-09-24-next-systems.md) inspections of the retained
  raw data, challenge contract and candidate mechanisms.
- [Full raw retention receipt](docs/research/evidence/2026-09-24-full-retention.json):
  2,873 files, 8.22 GB, all local SHA and array checks, with replay limitations.

- [Complete flight endpoints and comparison](docs/research/2026-09-24-flight-final-results.md):
  all 18 scored arms and the fresh 425/426 panel.

- [425 control result receipt](docs/research/evidence/2026-09-23-flight-425-controls.json):
  first matched fixed-proposal versus submission-213 result on a new case.

- [Completed flight development panel](docs/research/2026-09-23-flight-evening-results.md):
  full 423/424 outcomes, updated plots and running 425 controls.

- [First flight results and updated plots](docs/research/2026-09-23-flight-afternoon-results.md):
  full423outcomes and explicitly provisional424prefixes.

- [Flight research synthesis](docs/research/2026-09-23-flight-synthesis.md): three
  new policies, expected signatures, full-budget schedule and limitations.
- [Complete overnight curves](docs/research/2026-09-23-overnight-curve-analysis.md):
  scalar evidence extracted without downloading evaluation arrays.

- [Morning handoff](docs/research/2026-09-23-morning-handoff.md): exact jobs,
  frozen sources, hypotheses, controls and retrieval/closure instructions.
- [Evidence synthesis](docs/research/2026-09-22-evidence-synthesis-and-transfer.md):
  completed results, competing explanations and related-field research.
- [Six-perspective review](docs/research/2026-09-22-six-perspective-research-review.md):
  independent physics, systems, mathematics, ML, waves and decision-theory proposals.
- [Authenticated full-text follow-up](docs/research/2026-09-23-fulltext-review.md):
  four persona reviews, central browser access and remaining literature gaps.
- [Research approach](docs/agents/research-approach.md): current reasoning rules,
  full-budget interpretation and authority boundaries.
- [Catalog reading guide](research_artifact/catalog/README.md): historical
  campaign statuses are not permanent algorithm-family verdicts.

## Submission and objective

Current submission is **213**, source/ZIP identity in
`submissions/current/manifest.json`: donor-initialized parallel Adam with mixed
native/reset-age correction clocks. Official Round 2: **0.178576, 10/60**; best
score -0.210761. No submission change is authorized by this handoff.

Target: lowest legally logged **physically feasible** loss in 14,400 scored
seconds, averaged over unseen topologies. Four-hour A100 development comparisons
are not H100 transfer validation or a top-three forecast. See competition
contracts in `docs/submission.md` and `docs/scoring.md`.

## Completed follow-up development wave

`FOLLOWUP-WAVE-001` uses three serial Galvani A100 lanes and nine full
14,400-second arms on measured 425/423/426. The first lane tests charged
headroom-constrained source-power redistribution against N425 and U425; the
next two rows test alternating exact donor births against contemporary P and
the strongest complete case reference. A 2,400-second mechanics pilot gates
the power method. The [protocol](lab/followup_wave/preregistration.md) freezes
methods, seeds, base hashes, source/validation expectations, lane dependencies
and no-retry boundary. The exact source hash is
`ee30d2efb734690d30bdde5be690580292bf48a8e7de6928dc64182aec2d9b5c`;
[deployment.json](run_data/followup-wave/deployment.json) records all 20
registered job IDs; all read back `COMPLETED 0:0` with no registered job queued
by the September 26, 10:34 Berlin check. The H425 2,400-second pilot validated
one scheduled power episode, two accepted trials, and zero power-cap overrun;
its 0.406464 loss is mechanics evidence only. All nine four-hour full raw
directories passed source, base, clock, curve, method and array validation.
The pilot and full [retention receipts](run_data/followup-wave/) account for
4,266 science files; exact [terminal accounting](run_data/followup-wave/terminal-accounting-20260926.json)
and 217 downloaded [allocation/log files](run_data/followup-wave/allocation-retention-20260926.json)
complete the local record. H425 local replay required a two-ULP bound only on
cross-host `logit` power coordinates; scientific source/raw remain unchanged.

| Four-hour feasible best, lower better | New method | Contemporary controls | Strongest retained complete reference |
|---|---:|---|---:|
| 425 | H **−0.010639** | N 0.183048; U 0.391519 | U **−0.032796** |
| 423 | F **−0.122714** | P 0.394510; U 0.414957 | P **−0.253365** |
| 426 | F 0.279631 | P 0.367626; N **0.278762** | P **0.154376** |

H installed seven feasible improving power children and beat contemporary
N/U425, but missed retained U425 by 0.022157. F executed the alternating
exact-donor rule, beat contemporary P on 423/426, but missed the strongest
retained references on both cases; F426 was 0.000869 worse than contemporary N.
No new method passes its preregistered endpoint gate. See the
[September 26 first read](docs/research/2026-09-26-followup-first-read.md)
for paired deltas, curve timing, full raw paths and interpretation limits.
Topology 428 and submission 213 remain untouched.

<a id="active-next-development-wave"></a>

## Completed next development wave

`NEXT-WAVE-001` was submitted September 25 through the held-job controller on
exact cluster `galvani`, user `gfh527`, account `gehler`, partition
`a100-galvani`, QOS `normal`. The frozen source is
`eba9faa3c2d3b5c0ba9f0c1e5b6cd289d78426ca9a00e7dae785f4a96c648639`;
[deployment.json](run_data/next-wave/deployment.json) records all 18 exact job
IDs and [preregistration](lab/next_wave/preregistration.md) records their gates.
All 3 pilot smokes and all 3 mechanics pilots completed `0:0`. Their complete
raw directories were retrieved, source/hash/curve/method validated, and retained
under [run_data/next-wave/retained-20260925/pilots](run_data/next-wave/retained-20260925/pilots).
C426 used 783 update-index cooling steps (`2915320`, 2,401s, loss 0.427654);
L425 recorded 4,256 interpolated slots (`2915321`, 2,401s, loss 0.788886);
R425 ran its first routing episode and installed 4 feasible children (`2915322`,
2,400s, loss 0.635931). These are mechanics signatures, not four-hour
performance conclusions. All 3 wave-0 smokes completed `0:0`; C/P/U full
426 arms `2915327/28/29` started together at 11:58 Berlin and all completed
`0:0` around 16:03. Their full raw directories were retrieved and passed
source-specific hash, Objective-clock, curve, method and auxiliary-data
validation at [run_data/next-wave/retained-20260925/arms](run_data/next-wave/retained-20260925/arms).
The three wave-1 smokes then completed `0:0`; the 425 C/L/R arms
`2915333/34/35` started at 16:03 Berlin and completed `0:0` around 20:08.
Their full raw directories were retrieved and passed the same source-specific
validators. All 18 registered job IDs now read back `COMPLETED 0:0` with no
campaign jobs in `squeue`. The six full arms reached their 14,400-scored-second
targets. Across three pilots and six full arms, 3,269 files totaling
1,311,949,708 bytes are retained locally under
[run_data/next-wave/retained-20260925](run_data/next-wave/retained-20260925/),
with one per-arm SHA receipt at `run_data/next-wave/retention-{pilot,arm}-*.json`.

| Validated 426 four-hour endpoint | C update cooling | P contemporary repeat | U fixed proposals | Best retained 426 control, N |
|---|---:|---:|---:|---:|
| Best feasible loss, lower is better | 0.405152 | 0.375429 | **0.277578** | **0.159484** |

All new endpoints remain above the retained native N426 control. C's cooling
schedule activated and its first update reconstructed, but it did not improve
the paired P endpoint here (C worse by 0.029723). U is the best of this wave
and improves on its historical 426 result 0.404380 by 0.126802, yet remains
0.118094 above retained N. The prior P426 endpoints 0.154376 and 0.405114
already showed large same-seed spread; these one-case differences are not
evidence of a reliable hidden-topology or H100 improvement. At 1/2/3/4 hours,
U's feasible best was 0.413896/0.406891/0.307963/0.277578, so its gain
arrived late rather than through a clearly superior initial basin.

| Validated 425 four-hour endpoint | C update cooling | L Lookahead | R routing |
|---|---:|---:|---:|
| Best feasible loss, lower is better | 0.174532 | 0.410890 | 0.181265 |

These are retained measurements. The [four-review synthesis](docs/research/2026-09-25-followup-synthesis.md)
found that both C and R narrowly beat the historical N425 but remain far
behind U425; L also loses to U425. Their activation does not establish a
frontier or H100 gain.

| Phase | Lane 1 | Lane 2 | Lane 3 | Conditional planning window, Berlin |
|---|---|---|---|---|
| Mechanics pilots | C426 `2915320` | L425 `2915321` | R425 `2915322` | Complete and raw-validated |
| Wave 0, measured 426 | C `2915327` | P repeat `2915328` | U anchor `2915329` | Complete and raw-validated at about 16:03 |
| Wave 1, measured 425 | C `2915333` | L `2915334` | R `2915335` | Complete and raw-validated at about 20:08 |

No automatic retry, extra lane, 427/428 experiment, or
Codabench submission change is authorized by this deployment. The old
`2905013/2905014` pending jobs are unrelated and untouched.

## Completed overnight development wave

`OVERNIGHT-WAVE-001` frozen source
`a367bd7c5afe3e731bdbc248e6f499dbfe8ff2ce2d1cbf0db30b7380c1e2d280`
ran unchanged. All 22 exact `galvani`/`gfh527`/`gehler` jobs in
[deployment.json](run_data/overnight-wave/deployment.json) were rechecked
`COMPLETED 0:0` on September 25. All nine full arms reached their 14,400s
scored Objective horizon. Their 3,036 raw files (907,136,458 bytes) were
retrieved and passed local source/hash/clock/curve/method/telemetry validation;
individual receipts are under [run_data/overnight-wave](run_data/overnight-wave/).
The M/T 2,400s pilots also passed raw validation; their losses are mechanics
diagnostics, not four-hour evidence. No new jobs or submission changes were
made.

| Measured topology | P | M | T | N control | U control | S control |
|---|---:|---:|---:|---:|---:|---:|
| 423 | **-0.253365** | -0.209809 | 0.417290 | 0.356683 | -0.206510 | not measured |
| 425 | 0.313491 | 0.074027 | 0.232773 | 0.185342 | **-0.032796** | 0.000662 |
| 426 | 0.405114 | 0.404970 | 0.386294 | **0.159484** | 0.404380 | 0.282620 |

Equal-topology means over **423/425/426**: P 0.155080, M 0.089729,
T 0.345452, N 0.233836 and **U 0.055025**. S has no 423 result, so its
425/426 mean cannot be placed in this three-case ranking. P's 423 win does not
offset its 425/426 harms. M's large 425 lead appeared before its first moment
retention event, though paired snapshots prove that the local state-retention
mechanism later activated. The prior P426 0.154376 did not reproduce: its
exact-seed repeat was 0.405114. These are A100 development measurements, not a
hidden-round mean or H100 result. See the [complete result](docs/research/2026-09-25-overnight-wave-results.md)
and [curves](docs/research/figures/2026-09-25-overnight-wave-curves.png).

| Lane | Wave 0: measured 426 | Wave 1: measured 425 | Wave 2: measured 423 |
|---|---|---|---|
| P: PORTFOLIO | smoke 2913780, full 2913782 | smoke 2913783, full 2913784 | smoke 2913785, full 2913786 |
| M: MEMORY | pilot smoke 2913787, 2,400s pilot 2913788; full smoke 2913789, full 2913790 | smoke 2913791, full 2913792 | smoke 2913793, full 2913794 |
| T: NATIVE_TWIN | pilot smoke 2913795, 2,400s pilot 2913796; full smoke 2913797, full 2913798 | smoke 2913799, full 2913800 | smoke 2913801, full 2913802 |

All full arms have a 14,400-scored-second Objective horizon, one A100 and a
04:35 allocation. Pilot losses are mechanics only. The known 423/425/426 N/U
controls, and S on 425/426, are reused rather than rerun. Untouched 427/428
remain reserved for later generalization; no submission 213 replacement occurs.

## Original next-search schedule, science cancelled

At 11:01 Berlin on September 24, all 14 allocations for `NEXT-SEARCH-001` were
accepted on exact cluster `galvani`, user `gfh527`, account `gehler`, partition
`a100-galvani`, QOS `normal`. Frozen source is
`aa57a390a4d154ee8f3353ba8621dd6cb563699202bc4dd34d30a3be71aafe8f`;
the exact source archive, scripts, job identities and dependencies are recorded
under `run_data/next-search/prepared-aa57a390a4d1/` and
`run_data/next-search/deployment.json`. Pilot smoke 2912338 and Q425 mechanics
pilot 2912339 both completed `0:0`. The pilot's 1,200 scored seconds, 8,192
proposals and exact Q quota reconstruction passed; its 40.3 MB raw directory is
retained locally at `run_data/next-search/pilot-retained-20260924/` and
validated independently. Its loss is mechanics diagnostic, not performance
evidence.

| Concurrent lane | Fresh 427 full arm / smoke | Fresh 428 full arm / smoke |
|---|---|---|
| 1 | Q 2912341 / 2912340 | U 2912347 / 2912346 |
| 2 | submission 213 2912343 / 2912342 | Q 2912350 / 2912349 |
| 3 | fixed proposals 2912345 / 2912344 | submission 213 2912352 / 2912351 |

The user changed the experiment sequence before any of the six full arms began:
first test Q against already measured controls on 423, 425 and 426, then reserve
427/428 for a later generalization check if warranted. All twelve listed smoke
and science jobs above were exact-ID cancelled on `galvani`/`gfh527` while still
pending; [terminal accounting](run_data/next-search/pivot-cancellation-20260924.json)
shows `CANCELLED` with 00:00:00 elapsed for each. The table is a cancelled
historical schedule, not active science. No 427/428 scored outcome exists and no
competition submission changed.

## Completed Q development three-lane schedule

The separate frozen `QUOTA-DEV-001` campaign, source
`3013e342b961d82401eaa710dec3c66dbd9521f6b03a0e26e215f127223915ee`,
was accepted on Galvani at 11:21 Berlin. Its tested archive is
`run_data/quota-dev/prepared-3013e342b961/`; all 131 local
source/control-plane tests passed. Exact user `gfh527`, cluster `galvani`,
partition `a100-galvani`, account `gehler`, QOS `normal` were checked again.

| Q development case | Smoke job | Full 14,400-second science job |
|---|---:|---:|
| 423 | 2912374 | 2912375 |
| 425 | 2912376 | 2912377 |
| 426 | 2912378 | 2912379 |

The three smokes completed `0:0` after pilot2912339; each science job started at
**11:26:21 Berlin / 17:26:21 Shanghai** on September24 and completed `0:0`.
All three full 14,400-second results passed local raw validation after 475 files
were copied. Q losses: **423 0.011132, 425 0.128569, 426 0.388637**.
[Complete comparison and curves](docs/research/2026-09-24-q-development-results.md):
Q improves native on423/425 but loses to the strongest retained control on each
case. This replaced repeated controls with three concurrent full-budget Q arms.
Historical U/N controls match all three cases; S matches only425/426. These
reused-case comparisons are development evidence, not fresh generalization.

## Completed second wave after Q

`SECOND-WAVE-001` source `b406a6f2cc72f9535dc251108c07dc908cd376990b0c2f4a7f4d9453179275a4`
passed 134 local method/control-plane tests. On September24 at approximately
12:01 Berlin, Galvani accepted the following exact `gfh527`/`gehler` jobs.
Live `scontrol` confirmed all twelve dependencies and `Requeue=0` at dispatch.
At20:37 Berlin all twelve exact jobs were `COMPLETED 0:0`, and none remained
queued. All six pilot/full raw directories passed local validation and were
retained: 338 files, 288,149,993 bytes. The complete 426 losses were REFINE
0.287717, PORTFOLIO **0.154376**, DRIVE 0.327888. PORTFOLIO narrowly beat the
best prior 426 control, native N=0.159484, by 0.005108. Its winning path came
from the protected proposal half after a public-donor restart; this single
development case does not establish cross-topology gain. See the
[complete result and curves](docs/research/2026-09-24-second-wave-results.md).

| Lane and method, topology426 | Q predecessor | Pilot smoke / 2,400-second pilot | Science smoke / 14,400-second full |
|---|---:|---:|---:|
| 1 REFINE | 2912375 | 2912475 / 2912476 | 2912477 / 2912478 |
| 2 PORTFOLIO | 2912377 | 2912479 / 2912480 | 2912481 / 2912482 |
| 3 DRIVE | 2912379 | 2912483 / 2912484 | 2912485 / 2912486 |

Each pilot smoke used `afterany` on its exact Q job; every later own-lane step
used `afterok`. Existing 426 N/S/U/Q results are the comparators; 427/428 remain
untouched. The source,
authorization, test receipt, scripts and allocation identities are frozen under
`run_data/second-wave/prepared-b406a6f2cc72/`. No submission change is authorized.

## Eight already-submitted science arms

Exact cluster **galvani**, SSH **mlcloud-galvani**, user **gfh527**, account
**gehler**. Each science job: one A100, 14,400 scored seconds, 04:35 allocation.
Read `docs/operations/mlcloud.md` before any separately requested cluster action.

| Lane | First science / smoke | Second science / smoke | Extension science / smoke |
|---|---|---|---|
| 1 | RELAX423 2906302 /2906301 | RELAX424 2906320 /2906319 | MATURE423 2906444 /2906436 |
| 2 | EXCHANGE424 2906318 /2906303 | EXCHANGE423 2906325 /2906322 | MATURE424 2906492 /2906446 |
| 3 | SPG423 2906323 /2906321 | SPG424 2906326 /2906324 | none |

All eight science arms and their infrastructure probes were **COMPLETED, exit0:0**
at the08:51 Shanghai check on September23. The last allocations ended08:43:26
(MATURE423) and08:45:38 (MATURE424). No jobs remain pending in this schedule.
Exact job/source/script identities, full raw arrays, endpoints and terminal
accounting are retained and checked. Four of eight source-specific strict local
transition replays pass; four differ at platform-level floating precision.
[Morning endpoint snapshot](docs/research/evidence/2026-09-23-overnight-endpoints.json).

The user is back on home Wi-Fi. Full raw retrieval for the flight and eight-run
overnight schedules completed into `run_data/full-retention-20260924/`:
2,873 files, 8,215,167,537 bytes, all locally SHA verified; no remote data was
removed. All 29 science/pilot arms pass source, clock, complete Objective curve,
endpoint, evaluation-shard and retained-array checks locally. Eleven strict
transition replays pass on the Mac; 18 fail equality on floating-point differences
as small as one ULP. Flight candidate replay had passed on Galvani; equivalent
on-cluster replay was not established for four older arms. All 58 exact flight
and earlier science/probe allocations have terminal `COMPLETED 0:0` accounting.
The earlier flight-search three-lane schedule ran through Thursday September24,
10:00 Europe/Berlin (16:00 Asia/Shanghai), with full last-arm overrun allowed.
Its frozen source is `e504ed0a68daee2c5b399a361634ba9785e8e724ec28bde913d9a3d4ba95b24d`;
`run_data/flight-search/deployment.json` records exact jobs as they are accepted.
Three mechanics pilots2908039/2908041/2908043 completed0:0 and passed replay.
All42allocations were accepted. First full science jobs DE2908045,
COUPLING2908048 and JOINT2908050 completed0:0 with mechanism replay passed.
Topology423four-hour feasible losses: DE0.423113, COUPLING0.162523,
JOINT0.106787. Native control0.356683; fixed control-0.206510. Two new policies
beat native on this reused case; fixed remains best. No matched submission213
comparison or new-topology confirmation is established yet.

Successor 424 jobs DE2908052, COUPLING2908055 and JOINT2908057 completed 0:0
and passed remote replay: four-hour losses 0.175260, 0.183139 and 0.406404.
Native remains best on 424 at 0.151675. Across 423/424, COUPLING has the best
new-policy mean (0.172831 versus native 0.254179), but its 424 harm is 0.031464.
Fixed proposals retains the best panel mean (-0.009632). These are reused cases;
no matched submission 213 comparison or fresh-case confirmation is complete.
At the September 24 10:17 Berlin check, all 18 scored flight arms and all
24 pilots/probes were COMPLETED 0:0, with remote mechanism replay passed.
On new 425/426, two-case means were submission 213 0.141641, native 0.172413,
fixed proposals 0.185792, COUPLING 0.345510, JOINT 0.372211, DE 0.424988.
Fixed beat the submission on 425 by 0.033458 but lost by 0.121760 on 426.
Full local arrays are retained and checked, with platform-sensitive transition
replay qualified above. Exact terminal accounting for all 42 jobs is retained.
Automatic requeue was disabled;
no desktop heartbeat is required.
[Exact schedule and verification](docs/research/2026-09-23-flight-schedule.md).
The [preregistration](lab/flight_search/preregistration.md) freezes18science arms,
three600second pilots, three concurrent GPUs and no automatic repair/retry.
[New task handoff](docs/research/2026-09-23-flight-research-handoff.md).

All successors use exact `afterok` dependencies through their own smoke jobs;
MATURE runs on two independent successor lanes. All jobs are already submitted.
Never rerun dispatch, edit frozen sources, automatically retry, replace, reassign,
expand, cancel released jobs, remove remote data or modify competition submissions.
For the completed schedule, **no heartbeat** was used: the user disabled it.
Slurm owned continuation without the laptop; new travel work must also survive
laptop disconnection through the scheduler, not depend on a desktop heartbeat.
Authorization is per experiment/schedule, not a permanent cumulative GPU-hour cap.

Receipts:
`run_data/landscape-search/deployment.json` (RELAX/EXCHANGE),
`run_data/projected-search/deployment.json` (SPG),
`run_data/maturation-search/deployment.json` (MATURE).
The handoff records their full immutable fingerprints and exact remote roots.

## Completed four-hour development evidence

These are reused cases, not fresh confirmation. Lower is better.

| Method | 423 | 424 |
|---|---:|---:|
| Native Adam | 0.356683 | 0.151675 |
| Fixed proposals + Adam | -0.206510 | 0.187245 |
| BASIN | 0.332261 | 0.160931 |
| QN | 0.667315 | 0.415228 |
| RELAX* | 0.430631 | 0.158837 |
| EXCHANGE* | 0.402978 | 0.318798 |
| SPG* | 1.787041 | 0.547804 |
| MATURE* | 0.431200 | 0.156864 |

Fixed has a large 423 gain but harms 424; its mean gain does not erase the failed
harm gate. BASIN's mean delta -0.007583 misses its -0.01 gate. QN loses both.
Early ordering can reverse. These compare whole policies; they do not diagnose
an Adam ceiling, a unique physical cause, or a universally winning replacement.
*Full local array/evaluation checks now pass. All four new policies lose to
native on both reused cases. Platform-exact transition replay is qualified above.
Do not infer a unique cause, family-wide failure or an Adam performance ceiling.

**Short screens remain short-horizon observations.** A 10/20/40/45-minute loss
comparison cannot reject an idea's four-hour performance. Earlier ideas stopped
solely by short-loss gates are eligible for prospective full-budget reconsideration.
Keep frozen outcomes, mechanism failures and exact tested configurations visible;
no old gate is rewritten and no new run is automatically authorized.

## Retention, verification and remaining obligations

QN/BASIN: all **352 files / 1,565,048,475 bytes** verified locally at
2026-09-22 13:29:46 UTC, zero missing. Receipt:
`run_data/architecture-search/complete-results-20260922/verification.json`.
Full curves and source-specific replay validate. Native/fixed controls are under
`run_data/fixed-replication/retained-20260922/arms/`. Fixed refinement coordinates
were not recorded; its valid negative endpoint cannot supply a fabricated path.

CMA001R, EXP124 and stalled-chain campaigns are closed. Older EXP118–123 have
source-specific local retention/accounting limits; use their exact closure
records before claiming completion. U420 job2904809 has no verified terminal
result in this checkpoint and is excluded from the synthesis. These older items
are not authority to inspect unrelated cloud resources during another task.

`research_artifact/evidence/overnight-20260922/manifest.json` binds 83 saved files:
three frozen source bundles, receipts/scripts, startup observations, controls,
curves and previous validation summaries. **Bulk raw arrays are not in GitHub**;
they remain in ignored local run data and retained remote storage. Remote WORK
is not a promised permanent backup. No data cleanup is authorized.

## Paper and repository context

Living four-page paper: `technical_report/main.tex` / `main.pdf`; publication
PDF/SVG/PNG figures and provenance in `technical_report/figures/`. Styles use
`tueplots` and a figures4papers-inspired palette. Static local reader:
`run_data/architecture-search/search-view-20260922/index.html`.
Measured curves are empirical evidence; the geometric schematic is illustrative.
The prior 3D explorer is archived, not an inferred physical surface.

The historical source snapshot does not preserve exact executed source for EXP-056--062;
its partial coverage must not be presented as full reproducibility. See
`research_artifact/src/index.md` for the preserved membership.

The default reading path now excludes the frozen EXP-076 `research_artifact/PAPER.md`
and expired Round 2 execution plan. Old STATUS/guide text is preserved byte-for-byte
under [context snapshots](archive/context-20260922/README.md), with hashes.
Retrieve old notes only for a specific evidence question; historical instructions
and family-stop labels do not become current constraints.

Private push destination: `SebastianBoehler/Learn2Design-2026-research`, branch
`main`, remote `private`. Organizer `origin` is not the research push destination.
System git/make are blocked by the unaccepted Xcode licence on this laptop;
GitHub Desktop's bundled git and direct `.venv/bin/python` commands work.
