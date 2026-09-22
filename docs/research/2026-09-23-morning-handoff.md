# September 23 morning handoff: evaluate four redesigned search policies

Prepared September 22, 2026, Asia/Shanghai. Start the next task in this same
checkout. This document transfers context; it does not submit new work.

## Start here

Read `STATUS.md`, `docs/submission.md`, `docs/scoring.md`,
`submissions/current/manifest.json`, `docs/agents/research-approach.md`, the
catalog reading guide and relevant entries, then this handoff.
`research_artifact/PAPER.md` is an older immutable snapshot, not live status.
Before SSH read `docs/operations/mlcloud.md`. Frozen receipts/raw JSON take
precedence over prose. Do not infer current job status from a timetable.

Suggested first message in the new task:

> Read docs/research/2026-09-23-morning-handoff.md and the repository authority
> documents. Check the exact eight science jobs and their probes, retrieve and
> verify the overnight results, and compare each policy with its preregistered
> hypothesis, native and fixed+Adam controls, full curves and four-hour endpoints.
> Retain the raw evidence, close accounting once, and update the catalog/status.
> Then repeat the four independent expert reviews with the complete new evidence
> and propose genuinely redesigned approaches. Do not launch new experiments
> until I approve their schedule. Keep the paper/figure work separate.

Read the companion [evidence synthesis and research transfer](2026-09-22-evidence-synthesis-and-transfer.md)
for the overall conclusion, competing explanations and priorities for the next days.
Also read [context cleanup](2026-09-22-context-cleanup.md): short screens do not
reject four-hour families; stale plans and the old snapshot are not active instructions.
The [six-perspective synthesis](2026-09-22-six-perspective-research-review.md)
adds waves/transport and sequential decisions to the four core roles, with
independent reviews, cross-review corrections and conditional research priorities.
Use the [contract/design-space map](2026-09-22-contract-design-space.md) to avoid
inheriting implementation conventions as competition restrictions.

## What the user wants

Aim for the strongest Round 3 method, potentially requiring several days of
model/data work. Top-three is an aspiration, never a prediction from this panel.
Question the complete architecture rather than assuming Adam or incremental
knob changes define the ceiling. Whole-policy redesign tests and subsequent
causal ablations serve different purposes; preserve both modes of reasoning.

Reusing studied cases with exact retained native controls is intentional and
compute-efficient. Also compare with fixed+Adam, which is stronger on423. These
are development cases, not independent confirmation. Small gains need repeats;
a frozen promising policy needs untouched topologies before generalization.

Authorization is per experiment/schedule, NOT a standing cumulative GPU-hour
cap. All jobs below are already submitted. No automatic resubmission, repair,
replacement, expansion, cancellation of released jobs, cleanup or competition
submission change. No heartbeat: the user explicitly disabled it for sleep.
Slurm dependencies own overnight continuation even with the laptop closed.
Do not reinterpret old numeric caps as a permanent budget or unlimited authority.

## Exact submitted schedule and observation freshness

Galvani; SSH `mlcloud-galvani`; user `gfh527`; account `gehler`;
partition `a100-galvani`, QOS `normal`. Each science arm has one A100,
14,400 scored seconds, 04:35 scheduler walltime. Its own zero-evaluation smoke
has a 00:05 allocation. Scheduler elapsed time is not the scored clock.

Last verified startup: September22 around20:30 Shanghai for the three initial
lanes. Fourth-policy dependency/readback: September22 around21:12 Shanghai.
This handoff does not constitute a fresh SSH observation. Recheck before saying
that any arm is running, complete or failed.

| Lane | First science arm / smoke | Successor science arm / smoke | Final extension / smoke |
|---|---|---|---|
| 1 | RELAX423 2906302 /2906301 | RELAX424 2906320 /2906319 | MATURE423 2906444 /2906436 |
| 2 | EXCHANGE424 2906318 /2906303 | EXCHANGE423 2906325 /2906322 | MATURE424 2906492 /2906446 |
| 3 | SPG423 2906323 /2906321 | SPG424 2906326 /2906324 | none |

Each successor smoke waits `afterok` on its listed predecessor science; each
science job waits on its own smoke. MATURE arms run independently in parallel.
Failed predecessors suppress successors; do not reassign them.

Initial scored starts: RELAX42320:22:35, EXCHANGE42420:24:23, SPG42320:26:51
on September22. Nominal first endpoints00:22–00:27 September23; second arms
roughly00:30–04:30/04:45; MATURE roughly04:30/04:45–08:30/08:45 Shanghai.
All latter times are estimates subject to queue/setup/success, not deadlines.
Never shorten a full comparison to finish by08:00.

### Receipts and immutable source identities

- LANDSCAPE-SEARCH-002: `run_data/landscape-search/deployment.json`;
  RELAX indices0/1=423/424, EXCHANGE indices2/3=424/423.
  Source `40f8e534af9596685ea46ce07f4a246806d1c3d11fceca3cb40809a54d37d808`.
- PROJECTED-SEARCH-003: `run_data/projected-search/deployment.json`;
  SPG indices0/1=423/424.
  Source `cb1904c5ef4b7bf3f1294c51219a9ba921a05274572528702b8d0cc15b765482`.
- MATURATION-SEARCH-004: `run_data/maturation-search/deployment.json`;
  MATURE indices0/1=423/424.
  Source `9a5633c52a0ef0fe198fc87b47064b233c0aa8ebd39ac438039dbfbed40daead`.

Receipts contain exact remote roots, local prepared roots and per-job immutable
identity/script hashes. The source fingerprint differs from the compressed
archive SHA256; `preparation.json` records both. Never rerun any deploy command.
`three-lane-schedule.json`, MATURE `timetable.json` and
`dispatch-verification.json` retain dependency evidence. The rejected earlier
MATURE freeze never launched; do not confuse it with the final source above.

## Why these four policies, and what would be informative

These are prospective **whole-policy** comparisons, not one-component ablations.
Frozen numeric details and validation contracts are in each preregistration.
Do not substitute a reviewer's preliminary recipe for the implemented protocol.

### RELAX — judge a proposed region after local refinement

`lab/landscape_search/preregistration.md`; physics/mathematics synthesis.
Eight persistent noisy-Adam anchors plus eight basin walkers. Walkers give
initial/trial states512 updates before admission against a saved parent. Moves
alternate all coordinates/random quarter with0.4 RMS logit displacement;
four walkers allow feasibility-preserving uphill acceptance. At7200 scored
seconds, stop new hops and refine archived evaluated states with matching memory.

Hypothesis: raw proposal fitness can miss regions whose usefulness appears only
after descent; protected anchors and final refinement preserve late improvement.
Look for activated trials/admissions, feasible discoveries from those lineages,
progress after the final refinement switch, and enough useful gradient throughput.
Risks:512 steps misrank utility, scouting opportunity cost, diversity collapse.
A gain would motivate matched-cost raw-versus-refined admission and uphill
acceptance ablations, not prove those mechanisms individually.

### EXCHANGE — persistent exploration feeding quieter refinement

Same preregistration; kernel/systems-led proposal. Sixteen lifelong RMS-scaled
chains without first-moment momentum, in four noise roles0/.25/1/2. Every128
sweeps, better evaluated exploratory states exchange with quiet roles, carrying
parameters, cached gradients, second moments, age and lineage ID together.
Roles stay with slots; no cloning/deletion or extra exchange evaluations.

Hypothesis: preserve slow lineages while delivering promising states to quieter
refinement; useful full batches avoid QN's serial line-search inefficiency.
Look for actual role exchanges, subsequent quiet-role gains and lineage survival,
plus wall-clock throughput. Risks: noisy boundary saturation, poor RMS dynamics,
insufficient quiet capacity. A win needs an exchange-on/off contrast preserving
roles/noise/updates. This is not calibrated replica-exchange sampling.

### SPG — change coordinates and local step geometry

`lab/projected_search/preregistration.md`; physics/mathematics alternative.
Sixteen chains in normalized physical coordinates, using the exact chain rule
from public logit gradients, positive-curvature Barzilai–Borwein scaling,
box-projected capped steps and one nonmonotone trial per sweep. Age-protected
restarts use unused original screen candidates. Public Objective remains intact.

Hypothesis: inexpensive projected spectral moves can improve useful movement
where logit geometry is restrictive. Check accepted/trial ratios, transformed
versus logit gradient norms, displacement, spectral updates and restart survival.
The extra value batches have a real time cost. Small logit gradients do not
prove physical stationarity; QN loss alone did not establish sigmoid saturation.
Box feasibility does not establish physical power feasibility. A win needs a
matched-coordinate/solver ablation; this is not textbook full-line-search SPG.

### MATURE — let offspring mature beside continuing parents

`lab/maturation_search/preregistration.md`; deferred ML proposal.
Eight protected anchors; after at least one local-search hour, four incumbents
continue beside four new trials (two mutations, two unused screen starts).
Both sides' competition archives start afresh after the fork. Children receive
at least one full hour before comparison. Two lottery-selected children survive
to the end; the other pairs admit a winner and generate one final trial cohort.
Parameters and their evaluated moments/age always migrate together.

Hypothesis: immediate ranking kills delayed returns. Measure birth/admission
activation, actual maturation durations, protected children, post-fork pair
winners and final incumbent ancestry. Missing birth/admission invalidates complete
mechanism activation independently of endpoint value. Risks: displacing useful
starts and protecting poor trials. A win motivates delayed-versus-immediate
admission at matched proposal/refinement cost, not an immediate trained selector.

## Evidence that motivated the schedule

Complete QN/BASIN raw closure is now verified:352 files,1,565,048,475bytes,
zero missing, recorded September22 13:29:46UTC. Earlier persona notes saying
bulk retention was incomplete are historical. Current authority:
`run_data/architecture-search/complete-results-20260922/verification.json`.

| Method | 423 four-hour loss | 424 four-hour loss |
|---|---:|---:|
| Native |0.3566827047954641|0.15167487074229605|
| Fixed+Adam |-0.2065099613081312|0.18724516197452132|
| BASIN |0.3322609332841121|0.16093057424965104|
| QN |0.667314619467719|0.415228448498193|

Fixed423 lost early and won late; fixed424 regressed. BASIN424 led at30/50/60min
before its first replacement, then lost at4h. QN plateaued after21.73/14.31min
while its mechanisms activated. None identifies a universal optimizer ceiling.
QN padding exceeded half its evaluations; that is not a GPU-time percentage.
Historical selector/initialization/CMA/correlated-proposal failures are relevant;
read the ML review and catalog rather than reintroduce them under new names.

Native423/424 jobs2903320/2903323 and complete fixed controls are pinned in each
campaign's `prior.json` and `strong-reference.json`. Native source:
`bc84f727f8409a9fd489daeb54d45f3889f4f1a26ddcd900af474b751cf11eab`.
Local controls: `run_data/fixed-replication/retained-20260922/arms/0..3`.
Native reference is not current competition submission213. No H100 transfer claim.

## Morning retrieval, validation and decision checklist

1. Check time/SSH, then use bounded read-only exact-receipt observers:
   `.venv/bin/python run_data/landscape-search/observe.py`, then the analogous
   `projected-search/observe.py` and `maturation-search/observe.py`.
   Verify cluster/user/account/job/source/script before interpreting state.
   Read the observer first; never run deployment to recover observation.
2. Check existing transfer PID, lock and progress before starting a download.
   Slow hotspot is temporary: use existing resumable transfer support, one
   transfer owner, no elaborate new transport system. An open SSH master can
   still stall; distinguish transport failure from science failure.
3. Retrieve results, full curves, events, runtime probes, controller outcomes,
   logs and inventory first; then every raw evaluation/gradient/proposal/state
   array. Preserve exact hashes and compressed source identities. Label early
   summaries provisional until full replay completes. Never delete remote data.
4. Use `lab.landscape_search.validate.validated`,
   `lab.projected_search.validate.validated`, or
   `lab.maturation_search.validate.validated` with the correct source/index and
   source-pinned controls. Check public runtime and native initialization,
   all requested/padded evaluations, exact own-run endpoint, state restoration,
   proposal/acceptance/restart invariants and actual mechanism activation.
5. Report20/30/50/60/120/180/240min losses, time to common native targets,
   useful-gradient/trial throughput, overhead and lineage provenance. Keep
   prefixes descriptive; do not call them separately optimized short-budget runs.
6. For each policy, calculate per-case and equal-case mean differences to BOTH
   native and fixed+Adam. Frozen native gate: mean delta<=-0.01 AND worst
   harm<=+0.02. A native-only pass is not superiority to fixed+Adam. Separate
   execution/replay failures, absent mechanisms, scientific losses and successes.
   No confidence intervals or rank claims from one run on two reused cases.
7. Retain terminal accounting for every exact science/probe job. Charge actual
   GPU use once under `run_data/round2/usage.lock`; remove only that campaign's
   reservations. Update matching catalog/status and supported research lessons.
8. Summarize: predicted signal, observed signal, supported/contradicted hypothesis,
   alternative explanation, and the next experiment that could distinguish them.
   Preserve failures; no automatic promotion or fresh GPU authority.

## Repeat the four independent expert reviews

The user explicitly wants the same four perspectives again after new evidence.
Provide a common verified packet, previous negative results, legal Objective
contract, runtime costs, full curves and strongest controls to each reviewer.
Have each form its proposal before reading the other reviewers' recommendations.
Use domain-specific vocabulary and primary research sources to guide retrieval.

- **Kernel/GPU systems engineer:** useful evaluations per scored second,
  fixed-shape batching, occupancy versus actual measurements, launch/host-sync
  overhead, padding, arithmetic/state layout, compilation amortization and
  legal public-API limits. Do not invent a custom private simulator path.
- **Physics PhD / gravitational-wave inverse-design researcher with ML:**
  broadband sensitivity, quantum/amplitude/frequency noise, optical resonance,
  coupled parameters, squeezing, power feasibility and tied optical properties.
  No inferred spectral Jacobian, phase symmetry or physical mechanism without data.
- **ML/meta-learning expert:** finite-budget action value, delayed credit,
  censored policy-selected trajectories, exploration/exploitation, population
  survival, task-disjoint splits and real action-versus-continuation labels.
  Millions of points from two cases are not millions of independent tasks.
- **Theoretical mathematician, geometry/number-theory background:** nonconvex
  constrained geometry, conditioning, pullback Jacobians/Hessians, saturation,
  spectral steps, local minima/saddles, dimension-scaled proposals and precise
  assumptions. Use number theory only when it gives a concrete testable mechanism.

Prior independent notes: `docs/research/2026-09-22-{kernel,physics,ml,math}-second-review.md`.
Synthesis: `2026-09-22-landscape-search.md`; extension:
`2026-09-22-maturation-extension.md`. Earlier three-persona QN/BASIN design:
`2026-09-22-architecture-search.md` and `*-redesign.md`.

Ask each for two truly redesigned policies, predicted diagnostics, failure modes,
strongest-baseline comparisons and a decisive later ablation. Reconcile into a
small prospective schedule; freeze numeric choices/stop rules before launch.
Architectural freedom does not mean attributing a whole-policy win to one part.

## Backup and paper boundary

Git push target: private `SebastianBoehler/Learn2Design-2026-research`, branch main.
`origin` is organizer upstream; do not push private research there.
Tracked packet: `research_artifact/evidence/overnight-20260922/manifest.json`.
It retains source archives, identities, submitted scripts, receipts, dated
observations, prior endpoints/curves and full-raw verification summaries, at
original relative paths inside the packet. This is not the bulk-array backup.
Ignored `run_data/` remains local and cluster storage is not a forever/backup
guarantee. On another checkout, restore only reviewed exact evidence files;
absolute local paths in receipts still refer to this workstation.

Paper/figures are a separate deliverable: `technical_report/main.pdf` and README.
Two tueplots/figures4papers-inspired vector figures cover prior QN/BASIN results
and an explicitly illustrative geometry/state schematic. Current overnight
results are excluded until validated. The rejected 3D reconstruction is archived;
PCA trajectories do not reconstruct a physical surface. Older fixed controls
lack Adam coordinate histories despite complete loss curves; do not invent them.
