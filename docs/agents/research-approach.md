# Research approach

Revised December 11, 2026. `STATUS.md` holds current operational state and
submission decisions. This guide holds reusable reasoning; dated reports and
original gate outcomes remain historical evidence.

## Target and legal design space

Give independent method implementations a bounded development allocation before
using incumbent superiority as a selection gate. A strong incumbent is a control,
not the definition of the search space. Evaluate the absolute public competitor
gap as well as paired differences to N. Inspect saved physical designs and
component behavior; coordinate saturation, local polish and ideal squeezing
gains do not by themselves identify a structural cause. The completed Claude
Round3 diagnostics show a mixed squeezing/routing response across four selected
cases. See the [new independent four-policy experiment](../research/2026-10-06-layout-overnight.md)
and its linked raw. Use short screens to improve mechanisms and track early
competitiveness, while retaining full-budget confirmation and hardware limits.
Do not require a first-attempt four-hour win to permit further development.

For an outcome-exposed development panel, exact retained N anchors can free the
new allocation for candidate coverage. Match topology, public problem base and
optimizer seed; retain initializer and allocation-date differences and avoid fresh-generalization
claims. The [GADE preregistration](../research/review-20261003/gradient-de-lane-20261005.md)
uses nine fixed case indices from completed W1–W3, with no new N runs. Persistent
trajectories and measured child admission remain performance hypotheses. GADE
exercised them in remote qualification. Its first three full selected W1L1/L2/L3
endpoints lose all three respective historical anchors: GADE 3.16506/2.02659/1.42746
versus N −0.03041/0.39594/0.41024. Merit admissions do not establish endpoint benefit.
S1 improves late; S2's best appears at 2.13793 seconds. GADE ended by explicit user
cancellation on October6 after the poor partial outcomes and unusable-gradient
diagnosis. Preserve completed full horizons; the remaining schedule is uncompleted.
Three exposed cases establish no population
ranking, component causality or nine-case mean.
See the [S3 retained evidence](../research/review-20261003/auth-restored-results-20261006.md).
The [retained local-search diagnosis](../research/review-20261003/gradient-de-diagnosis-20261006.md)
finds S2/S3 return their initial donor exactly, with about84% nonfinite update
gradient entries. After one hour, retained parent snapshots have median14/13
unchanged positions out of16. All three runs push many coordinates onto bounds
in their first update; no retained child best beats the preceding incumbent.
Check local chart displacement, finite derivatives and productive continuation
before interpreting population admissions as successful search. Gradient norm
clipping does not itself bound Adam coordinate displacement. The unsuitable
chart/update and missing recovery are leading explanations, not an isolated
causal result; S1 does not exhibit the same entirely invalid-parent collapse.
Its retained raw endpoint is exact, while strict local floating-state replay differs
on Mac and a local Linux container. A bounded diagnostic reproduces decisions;
keep numerical agreement distinct from bitwise identity and never relax a frozen
gate silently. See the [qualification replay record](../research/review-20261003/gradient-de-qualification-20261005.md).

When one lane finishes before its matched peers, retain that full arm but keep
the incomplete panel explicit; never impute the missing endpoint. W4 has three
complete initial topologies: N wins L1/L3 and SGR wins L2. These three of four planned
cases give a partial descriptive mean, not the final W4 mean or population ranking.
Its first repeat pair is complete and favors N, including the two-seed comparison.
The second repeat pair remains incomplete. Keep initial panels,
repeat-only pairs and seed-averaged subsets separate. See the
[October6 restored-access evidence](../research/review-20261003/auth-restored-results-20261006.md).

Optimize minimum physically feasible logged loss within **14,400 scored seconds**,
then the arithmetic mean across competition topologies. Negative losses are valid;
use signed paired differences, not percentages across zero. A no-feasible case
uses the organizer's same-topology random-search replacement; if unavailable
locally, report the missing value and incomplete aggregate rather than drop it.
See [scoring](../scoring.md) and [submission rules](../submission.md).

Current official [submission](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md),
[scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
and [Objective API](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Objective-API-Reference.md)
were checked October 2. Use their lifecycle and resource contracts:

- Public context, context-based initialization, pre-run setters and supplied
  warmups are available before logging. Instance scoring, raw-callable acquisition
  and custom evaluation compilation occur after `start_logging()`.
- Use the supplied Objective; do not bypass it, import the simulator directly,
  encode private topology knowledge or change the supplied topology.
- Public donors, pretrained policies, alternate initializers, legal coordinate
  mappings, penalties, gradients, Hessians and timed public JAX loops are available.
  Box bounds and sigmoid mappings do not guarantee physical feasibility.
- Precision, Adam, chain/batch counts, proposal budgets and observer modes are
  method choices. The documented H100 batch measurements are not API caps.
  Sparse-call and early-finishing policies can have legitimate endpoints.
- Official H100/CPU/memory/container limits govern deployment. An A100 research
  allocation is a measured runtime, not proof of H100 transfer.
- Qualify resource identity against the live Slurm daemon: CUDA visible ordinal
  zero supplies the allocated GPU PCI identity; Slurm global ordinals need not
  match NVML indices. Freeze whole-minute wall times and distinguish requested
  RAM from the exact cgroup hard cap (Galvani currently applies 105% with page
  rounding). Reject differing limits while preserving the raw probe. See the
  [Round 3 qualification receipts](../research/2026-09-29-round3-galvani-launch.md).
  Test controller preparation and driver admission together: separate tests
  missed their conflicting ownership of the result directory, aborting job
  2925682 before any worker launch.
  For an unattended campaign, put the initial queued infrastructure gate and
  dependent controller dispatch inside an allocated CPU Slurm manager as well
  as putting science workers/validators in their own GPU allocations. Preserve
  healthy controller lifetimes when another lane cannot dispatch; an exception
  in the CPU manager otherwise terminates its cgroup descendants. The new
  manager's local failure tests and live four-lane bootstrap are recorded in the
  [four-lane launch](../research/final-round-20261001/launch.md). The
  [W3 scheduled startup](../research/review-20261003/wave3-startup.md) also
  reproduces the own predecessor and infrastructure gates from retained evidence.
  Infrastructure admission, method qualification and complete endpoint performance
  are separate evidence.
  Slurm validation-only success does not prove batch admission: it skips the
  controller's script/environment persistence. The [October10 submission diagnosis](../../.journal/day-review-20261010/fresh-submission-diagnosis.md)
  retains identical pre-ack I/O rejections with inherited and explicitly minimal
  environments. Such failures measure infrastructure, not optimizer performance.
  The generic client message does not establish disk exhaustion or permissions;
  controller logs and the actual errno distinguish the failed operation. Preserve
  rejected nonces and distinguish a local missing-environment-key failure from
  an actual scheduler rejection. Keep required controller `WORK` in any explicit
  submission environment.
  Check live user/account/QOS counters and storage quotas before assigning cause.
  [CPU-only and tiny-GPU controls](../../.journal/day-review-20261010/our-side-diagnosis/REPORT.md)
  reproduce rejection below visible limits. Hidden ancestor limits and the
  actual server errno remain unverified; do not infer a cluster-wide outage.
  A bounded [interactive CPU probe](../../.journal/day-review-20261010/alternative-submission/REPORT.md)
  completed while batch requests failed; an interactive GPU request was accepted
  but reached its allocation wait limit without executing. This narrows the
  failure to the batch path. Admission, allocation, payload execution and durable
  unattended operation require separate evidence. A successful interactive
  diagnostic does not qualify an alternate scientific campaign control plane.
  The later explicitly authorized [individual srun campaign](../research/review-20261010/individual-srun-launch.md)
  passed a fresh allocated CUDA gate and durably registered six qualifications
  plus sixty held science requests. Its first gate exposed a local batch-only
  GPU-variable assumption: validate the live scheduler identity and select
  `SLURM_STEP_GPUS` or `SLURM_JOB_GPUS` from the actual allocation kind.
  Preserve cgroup and allocated CUDA-to-PCI checks. The human accepted SSH
  logout survival for this campaign; detached login-host clients do not establish
  reboot survival. A running qualification remains distinct from a validated
  semantic gate or a four-hour endpoint.
  The [October10 trace-matching failure](../research/review-20261010/qualification-order-failure.md)
  shows why repeated exact evaluations need ordered occurrence matching. Taking
  the earliest identical batch independently can falsely report reversed order.
  Verify unchanged parameters, losses, feasibility and scored-time bounds while
  selecting strictly increasing retained positions. Local diagnostic replay does
  not replace a frozen unqualified verdict or authorize released science.
  The [fresh corrected deployment](../research/review-20261010/corrected-cr-qualification-launch.md)
  retains failed parents, reruns qualification on a new source and gates exact
  replacements independently. An authorized later-start policy changes queue
  eligibility, not the four-hour Objective budget or earlier raw.
  At17:36 Berlin, its three fresh qualifications validate and all30 releases
  match exact gates, despite observer SSH authentication expiring at15:29.
  Detached controllers can continue qualification and release during observer
  disconnection. A missing live observation is not an execution failure; restore
  access and reconcile actual accounting, raw and registered controller identity.
  The [first-wave closure](../research/review-20261010/first-wave-closure.md)
  records the next boundary: all30 workers completed and queued replacements
  started automatically, but large raw transfers still require endpoint validation.
  Scheduler success and a result export do not replace full-history verification.
  A successful infrastructure gate on one node does not qualify another allocated
  step. Capture GPU masks and cgroup identity before CUDA imports at every entry
  boundary. October 2's binding-only amendment also failed before Objective;
  device visibility cause remains unproven. Preserve healthy qualified lanes and
  distinguish runtime failure from method evidence. A later explicitly requested
  source excludedcn213 and passed new allocated CUDA captures on cn225/cn240;
  that restores operation without identifying the exact cause. See the
  [allocated CUDA failures](../research/review-20261002/runtime-failure.md).

Separate five kinds of constraint: **official/API**, **user resource authority**,
**historical preregistration**, **method design**, and **research diagnostics**.
Only apply each within its scope. A method's unsupported mode is an implementation
limitation; fix or replace its wrapper rather than narrowing every experiment.
The [restriction audit](../research/2026-09-28-self-imposed-constraints-audit.md)
records concrete examples, including the inherited 1–8 source-power filter.

For loss-landscape teaching, separate a measured physical slice from a projection
of a full-dimensional trajectory. Paths lie on a slice only when all other
physical coordinates stay fixed during optimization. Display sampled feasibility
and interpolation explicitly; retain evaluated parent identities for replacement
connections. A short CPU population run can contain only two accepted batches,
even with expanded screening omitted. That can illustrate candidate ancestry,
but cannot establish the longer-horizon effect of Adam correction-counter resets.
See the [three-round teaching preview](../research/2026-10-03-rounds-visualization-preview.md).
Choose coordinates for the explanatory question: the preview's reflectivity
raster has one sampled minimum, while an additional tuning slice reveals narrow
interference structure. Increasing resolution alone does not reveal directions
held fixed. Periodic copies can look like separate valleys without establishing
distinct basins. Do not place trajectories from one slice on another measured
surface; compatible paths require optimizer evaluations on that same slice.

## Experiment decisions and controls

For [Lux comparisons](../research/2026-12-20-lux-figures.md), identify grid size,
readout count, component set, offline library charges and the aggregation across paths.
Use the paired 4×4 control for its library effect. Compare warm full-gradient throughput
separately from time to feasible loss. The latter also depends on screening and allocation.

When tuning [Metal batch size](../research/2026-12-20-metal-scaling.md), count
both designs per second and steps per path. The full-gradient solver processes
32 designs at a time. The optimizer's parallel updates helped at widths 8–32.
At width two, each path still took over five times as many steps per second as
at width 32. Compare feasible endpoints at matched wall time before widening
the late search. Keep a fixed-cut control when testing dynamic allocation.

In the [adaptive replacement study](../research/2026-12-20-metal-pools.md), reopening
improved two weak searches but delayed a recovering incumbent. Keep a continuation
control from the same state and charge every new screen. Include recent loss progress
as a control for geometry-based scheduling. The geometry predictor's development
advantage disappeared on ten fresh layouts.

For mixed starts, test reserved places against advancing only transfers from the same
screened pool. In the [bounded Metal study](../research/2026-12-20-lux-matched.md), the
eight-transfer rule matched eight physical designs exactly and improved two at the
second cut. All ten one-minute hybrid winners descended from transfers. Keep the
cost of the offline library visible. Report both the first time the all-layout mean
reaches a threshold and the fraction of individual layouts that reach it. A median
over successful layouts can hide failures. Separate search time from process startup,
independent verification and the effect of concentrating earlier on fewer candidates.

Separate the value of moving a lane from the value of selecting it. In the
[donor-free search study](../research/2026-12-20-donor-free-search.md), low-curvature probes
improved some individual designs but never changed the surviving pair on ten fresh layouts.
Charge probes against continuation, include a reset at the same point and keep a live cut
control in the same batch. Replaying a different batch shape changed some trajectories.
For short donor-free screens, include transmission-scaled mirror tuning and mixed masses
alongside uniform and heavy-mass starts. Track feasibility at the cut as well as final loss.

When changing optical lengths, rescore the whole shortlist on a denser frequency grid before
selecting a design. In the [local grid study](../research/2026-12-20-grid-search.md), the
50-frequency leader with longer arms ranked seventh of eight at 4,000 frequencies. The winner
at 200 frequencies stayed first at 1,000 and 4,000. Report length limits separately from the
power flag. For donor-free selection, keep a fixed feasible-loss cut as a control. Rewarding
gradient reversal and high directional curvature missed more eventual winners in a short replay.

Compare starting designs under the same allocation rule. In the
[final branching comparisons](../publications/preprint-202612/claim-ledger.md#final-branching-comparisons-2026-12-16),
library starts beat random starts on all eight evaluation layouts under both halving and branching at
192 starts. The library comparison across allocation rules also changed the first cut and the number
of finalists. To measure copying alone, keep those fixed. An earlier first branch did not reliably
improve results when we reduced random starts from 192 to 96.

When comparing solvers, pair initial coordinates and seeds, then compare the
same query count and the same elapsed time. Check endpoint feasibility
separately from loss agreement. In the [December solver comparison](../publications/preprint-202612/paper/solver-comparison.json)
the mean loss difference at 120,000 queries was 0.0044, while the 20-minute
difference was 0.751. Only five of ten pairs passed both endpoint checks on
the CPU reference simulator. For mirror-mass interventions, filter by component
type as well as mass. A beamsplitter on c9 also has a suspension below 1 kg.
[Physics and feasibility receipts](../publications/preprint-202612/claim-ledger.md#revisions-after-independent-review)

When testing starts between strong archived routes, score the unmodified
parents separately from the optimized parent-neighborhood controls. On three
outcome-exposed topologies, full-route interpolation trailed both comparators
at 350 matched updates, though all 36 candidate endpoints were feasible.
Feasibility and endpoint power routes alone cannot establish that the starts
lead to a deeper basin.
[December 3 route-interpolation readout](../../.journal/2026-12-02-deeper-search/overnight/route-interpolation/readout.md)

For fixed-power local optical fitting, count Jacobian probes and infeasible
proposals against the same stock-call budget as direct search. With calibrated
radii on three exposed topologies, joint two-tuning fitting beat both matched
controls by the required 0.03 stock loss on zero nominal-power cases. A 1% power
reduction preserved the ordering of joint fitting and direct stock search.
[December 3 optical readout](../../.journal/2026-12-03-deep-search-followup/optical/readout.md)

Before compute, state the bottleneck, plausible alternatives, complete policy,
charged work, comparator, panel, horizon and outcome that changes the next decision.
Keep mechanics admission separate from the full-budget performance question.
Architectural comparisons may change several components; attributing a gain to one
component requires a suitable intervention, not just a plausible explanation.

Submission 629 (S2fT) is the final submitted artifact. The
[artifact manifest](../../submissions/current/manifest.json) records its upload state at the time.
Use the [final result](../../STATUS.md) for the organizer's evaluation. S (213) and
N (449, the regular-module rebuild of 366) retain their historical campaign identities.
Name the executed source for reused method letters. For a replacement decision,
compare the complete candidate with the strongest complete reference relevant to
the claim. Reproduce strong external baselines early, with attribution.

Reuse comparable controls: same topology/base, seeds, horizon and materially
comparable runtime. Rerun or replicate when it answers a variance or comparability
question. A per-case historical best-of-method envelope is attainability evidence,
not an executable baseline every challenger must beat. Official Round 2 controls
remain useful, but the organizer-repaired S source was not released; exact official
byte reproduction and A100-to-H100 transfer remain unverified.

The official target has no mandatory win-count, harm, throughput or repeat-spread
veto. Report these as risk diagnostics; a stricter advancement rule must be an
explicit research decision. Preserve old gate outcomes without turning them into
permanent family bans. Permission to upload remains separate from scientific merit.

Evaluate expected performance, information value and deployment readiness separately;
novelty alone is not improvement. An exploratory method choice and permission to
replace the submitted artifact are separate decisions. The
[complete official Round3 review](../research/review-20261006/round3-review.md)
reconstructs organizer-repaired N's mean0.1792141337/rank17 of67. The exact repaired
module is unavailable: preserve uploaded ZIP identity separately from official
execution provenance. Published intermediate checkpoints are conservative upper
bounds unless explicitly exact. Do not infer instantaneous method ordering, exact
remaining gain or restart value from those bounds. All ten own exact final-best
times exceed228minutes; preserve full horizons. The broad common-case top-ten
deficit motivates research, not a hidden-rank prediction. Competitive standing
regressed from10th of60 in Round2 to17th of67 in Round3; the nearly unchanged own
mean does not negate this relative weakness. Monthly case sets share no topology
seeds, so that worse rank does not isolate a causal method effect.

## Evidence horizon and sampling

| Evidence | Supported claim |
|---|---|
| Unit test or unscored probe | Implementation or identity behavior |
| Short scored prefix | Mechanics, cost and loss at that cutoff |
| Interrupted run | Retained prefix and observed failure |
| Complete four-hour comparison | Policy effect on that case/runtime |
| Repeated representative panel | Broader evidence at that sampling scope |

A short loss does not reject a four-hour idea. Preserve the nominal policy schedule
when taking a diagnostic prefix. Conversely, a working local mechanism does not
erase a measured full-budget loss. Distinguish mechanism, whole-policy performance
and causal explanation throughout the report.

Choose the cohort for the question. Freshness, corpus overlap, source count and
curated stress selection are descriptors or deliberate inclusion choices, not
universal legality gates. Record the sampling rule and selection history. A later
outcome-blind cohort can reduce selection bias without discarding old controls.

Predeclare repeat handling: average repeats within topology, then weight topologies
equally. Retain missing and failed cases in the accounting. Report per-case deltas,
mean, dispersion and influential-case sensitivity; separate stress and fresh groups.
Repeated seeds add replication, not new topologies. Small adaptively reused panels
do not establish the hidden sampling law or predict leaderboard rank.

## Supported lessons worth carrying forward

- [December 3 clean-cut review](../../.journal/2026-12-03-clean-cut-review/lead/clean-cut.md): a short screen of a
  budget-scaled method is a compressed run, not a prefix of the long one. BASE switches fidelity at half the
  remaining time and anneals over the rest, so a 1,200-s screen ends annealed near −0.62 while the native 4-h run
  posts its first full-grid value near 2,920 s. Policies that need absolute time score "none" or "fail" there,
  including GS1 global40, the toolkit's four-hour BASE. Calibrate a screen on a known long-horizon positive before
  using it as a gate, and test slow-start families at native length. On all ten ST1 Round 4 endpoints a block of
  3–8 mirrors below 0.1 kg carries +1.45 to +3.20 of loss through signal transfer at unchanged power caps; check
  a constructed start for that response (in-bounds mass ablation) before judging its class. State squeezing
  results per design: the stock objective propagates squeezing, and our deep designs are decoupled from it.
  The organizer release contains scores and checkpoint upper bounds. First place now describes its
  saddle-free quasi-Newton search and offline-refined donors in the [VALLEY paper](https://arxiv.org/abs/2612.12932).
  Use the paper's ablations for claims about its pipeline. The released scores alone cannot identify the
  other leaders' methods or optical designs.

- [December 2 fixed-state replay panel](../../.journal/2026-12-02-deeper-search/overnight/overnight.md):
  repeat the whole continuation before judging a shortlist by canonical row outcomes. In three
  same-order repeats, initial feasible losses matched within 9e-11 and gradients already differed.
  Continued feasible losses then differed by 0.026–0.117, above the 0.001 preregistered limit on all
  three cases. On the exact Ferranti checkpoint, matched H100 and A100 diagnostics first differed
  in the default XLA value-and-gradient call with identical logits. The first logit difference
  followed one Adam update later. Deterministic XLA gave exact within-allocation agreement
  through 32 updates on both GPUs. The first long Leonardo job timed out without the
  canonical result. A durable follow-up passed repeat, reverse and canonical checks over
  250 updates. Its best rejected row ranked 39th at step 50 and stock-scored 0.239 loss
  below the baseline. The frozen four challenger slots missed it. Budget long audits using
  full-pool throughput and retain each completed arm. Measure full-pool headroom and the
  frozen selection rule's gain separately before testing a policy on fresh topologies.
  [Completed replay and stock scores](../../.journal/2026-12-03-deep-search-followup/replay-readout.json).

- [December 3 alternate-route screen](../../.journal/2026-12-02-deeper-search/overnight/routes/readout.md):
  compare routes at actual matched work and independently stock-score against a strong
  same-topology final. Two alternates led at their early cutoffs, while all six arm winners
  trailed their retained finals. Power-share overlap measures routing. Use separate
  dynamical evidence for attraction-basin claims.
  A [zero-update source check](../../.journal/2026-12-02-deeper-search/overnight/alternate-source/readout.md)
  found 21 feasible low-overlap designs, all over 0.10 loss behind the retained final.
  Measure merit alongside coverage before allocating refinement to geometry-selected starts.

- [December 2 radius-calibrated positive controls](../../.journal/2026-12-02-deeper-search/overnight/adaptive-fit-readout.md):
  measure the feasible tuning radius before fitting a response. Two archived controls admitted
  joint tuning offsets at different radii under a 1% laser reduction. At 64 stock probes per
  arm, both joint and sequential fitting recovered more than 99.8% of the transfer error
  while meeting the same-point loss tolerance. Validate any blind target separately.

- [December 2 DX1 optical diagnostic](../../.journal/2026-12-02-deeper-search/physics-readout.md):
  check absolute strain transfer, noise and all power margins before treating a bright template as a
  useful start. Two archived controls reproduced the stock scorer and complex signal. The selected
  c2, c8 and c9 DX1 templates showed little cancellation between their designated arm contributions
  and exceeded the hard-side cap. Recheck all cap groups after uniform laser projection. On c8,
  the one-step projection still exceeded the detector cap, and a separate common setup sweep
  found a feasible start. At 176 stock probes per arm in the amended comparison, quantum-noise-to-transfer
  ranking cleared the 0.03 advantage over direct loss ranking on zero of three cases. Every
  candidate trailed its retained final. This bounds the tested control chart and work budget.
  Use matched continuation or response tests for dynamical basin claims. [Amended readout](../../.journal/2026-12-02-deeper-search/overnight/blind/readout.md)
  In a [fixed-power follow-up](../../.journal/2026-12-02-deeper-search/overnight/check-20261203T021533+0100/optical-readout.md),
  a 1% laser reduction admitted no extra nearby move. C8 and c9 stayed ill-conditioned
  when the common/differential tuning radius was halved. Measure feasible margins
  and response conditioning separately. Use the same feasible operating point and
  match stock work when testing a response-based policy against direct loss.

- [October 11 Fable review](../research/2026-10-11-handoff-fable.md) (evidence under
  `.journal/day-review-20261011/`, gitignored but kept in this checkout): per-chain lock
  accounting over 59 retained four-hour histories shows that genuine locks (a chain's own
  descent below 0) come almost only from library transplants (35/59 library-origin slots vs
  3/218 corpus, 2/114 native, 1/368 kick donors) and are flat-hazard reconfiguration events
  (10–20 min steps of 0.25–0.4 with mirrors swinging 0↔1), while MAL5-new admits ≈2 library
  slots per run; prefer library-majority admission and library-sourced kicks, and judge
  screens by lock-by-35-min rather than merit. Physically, deep designs are series-arm
  circulator interferometers read out through a second circulator; injected squeezing is
  decoupled for this class (20 dB changes <1e-6) and quantum noise is ≥85% of every band, so
  squeezing and laser-noise symmetry do not help this class (classes with a coupled squeezer route are a separate
  question; see the December 3 lesson above). That Round 3 comparison found about 10% more evaluations
  on the official H100 than in the A100 runs it compared. Pair on the same cluster for small effects and
  qualify deployment on the target hardware. Statistically, a two-seed Round 3 contrast of −0.079 (SE 0.051)
  replaced a one-seed −0.169; keep two seeds and an outcome-blind cohort before calling a jump.

- [Final-round gap (Oct 30)](../research/2026-10-30-final-round-gap.md): for submitted S2fT on the ten Round 4
  cases, the Ferranti H100 rerun logs about 24× as many evaluations and closes about a quarter of the 0.516 gap
  to first at four hours. This measures the submitted Adam-based method at its four-hour horizon. Second and
  third place were already below our final mean at the 15-minute checkpoint. First place's displayed mean
  moves from −0.042 at 15 minutes to −0.920 at two hours and −0.935 at four hours. Compare published early
  checkpoints as upper bounds and test speed separately for other optimizers and horizons.

- [GM1 generative starts (Nov 29)](../research/2026-11-29-gm1-result.md): a flow-matching model trained on our ~120
  orbits of solved designs reproduces the lock and per-role values but not the joint operating points that descend; at
  equal count its starts are shallower than transplants (best +0.13, 0/10 in the tested short screen). Donor-conditioned
  generation and more data per family remain untested alternatives.

- [R12 start-pool screens (Dec 1)](../../.journal/day-review-20261011/fused2/data/lab/ideas.jsonl): on 12 paired
  Leonardo topologies, prioritizing topology-similar donors (`b085`) changed 20-minute loss by +0.004
  [−0.022, +0.032]. Adding resonance-completed siblings (`b086`) changed it by +0.013 [−0.017, +0.048]. Neither
  found deeper valleys beyond the same-cluster null. Both variants used BASE's race. These results favor testing
  different initial operating points over repeating these two ways of choosing or completing donors.

- [Cavity-mirror starts (Dec 1)](../research/2026-12-01-cavity-starts.md): sampling fresh mirrors across
  transmission scales improved the three pilot cases within the same basins. On the nine remaining cases,
  20-minute loss changed by +0.017 [−0.045, +0.089]. Same-basin improvements were offset by three moves to
  shallower basins. This rules out advancing the tested start distribution at this horizon. When the
  candidate uses an evaluation recorder, compare loss and basin changes against recorded BASE. A basin-based
  pass requires an overlapping, same-setting BASE rerun.

- [Polish vs valley change (Nov 29)](../research/2026-11-29-landscape-atlas.md): use `lab basins` to split paired gains by
  endpoint power-share overlap. ffres's 300-s lead (−0.148) fades by 1,200 s. The endpoint split does not trace
  which row won or establish that a full-grid check can only polish. Test the selection cut on matched candidate
  states with identities recorded at handover.

- [Landscape atlas (Nov 29–30)](../research/2026-11-29-landscape-atlas.md): on 698 endpoints over 70 topologies, about
  7.5 power-route basins per topology; the deepest holds a third of runs and 87 % of basins were reached by one run only;
  the second basin sits about 0.09 above the deepest. The deepest basin is better in every band by similar amounts (gap
  shares 0.40 / 0.33 / 0.27 low to high), so no single band carries the basin structure; an early low-band reading on
  15 topologies did not hold. Most parallel chains end outside the winning basin. Circulator count tracks depth
  (ρ −0.46). Observations on pooled method-mixed runs, not a uniform landscape sample.

- [Search maps and spectral shape (AN1, Dec 1)](../research/2026-12-01-an1-patterns.md): on the ten recorded 4-h R4
  runs per arm, one run's final valley is mostly chance. BASE rerun with the same seed on another cluster shares the
  valley on 3/10 cases, and split or b10x shares one with BASE in 14/40 pairs, so compare valley outcomes over
  replicates, not single runs. Runs often reach the deepest known valley and leave it (9 of 40 runs; 30/40 commits
  hold it), so retaining a deep state is one lever to test in that pipeline. A design's spectral shape (lf minus its mean)
  predicts its gap to its topology's best from other topologies' designs (ρ 0.41–0.70 against a null near 0), which
  is a cross-topology signal a learned prior could use. Power shares via a jitted `power_report` cost 0.04 s per
  design (`lab/analysis/an1_share.py`).

- [Masked spectral donor pilot (Dec 2)](../research/2026-12-02-masked-spectral-starts.md): at 150 matched Adam
  updates, the masked ranker beat its unmasked counterpart on 3/4 held-out topologies, with one tie. It reached
  two deeper power routes than static donor ranking and was +0.092 shallower on average. Masking and per-mask
  selection quotas changed together. Train a future selector on target-side refinement outcomes to test whether
  it can preserve static donor strength while adding novel starts.

- [Protected commit-slot pilot (Dec 2)](../research/2026-12-02-basin-slot.md): a one-row intervention reached
  the actual commit on three of six cases. At 1,200 s, mean loss was +0.023 versus recorded Leonardo BASE
  (−0.047 to +0.096), so the pilot stopped. The layout-distance filter identified distinct candidates in
  parameter space. A recorded BASE rerun is still needed to judge changes in endpoint routing against chance.

- [Deeper-start diagnostics (Dec 3)](../../.journal/2026-12-02-deeper-search/overnight/morning.md):
  repeatability failed on all three original development cases. Capture first-call values and gradients
  at identical state before attributing divergence to the optimizer. Deterministic XLA matched through
  32 updates on both tested GPUs. Selection attribution still requires the full same-order, reversed
  and canonical repeats. Retain each arm when it finishes so a later timeout preserves its evidence.
  The radius-calibrated optical controls recovered the response around reduced-power operating points.
  Qualify blind proposals with independently rescored feasible loss at matched work before testing a
  policy against fresh same-cluster BASE.

- [HX5 null calibration (Nov 29)](../research/2026-11-29-hx5-result.md): rerunning one method gives paired differences
  centred on zero with a spread of about 0.08 per topology pair at 20 minutes and 0.04 at 5 minutes; single topologies
  can swing by 0.2. Score against an on-cluster control; the harness stays a toolkit, with no scripted research loop.

- **A 300-s read rewards a head start; a 1,200-s screen is a compressed run (Dec 1, revised Dec 3).** Screening on the 300-s read rewarded faster routes
  into the same valleys. In HX6 block 1 (`data/hx6-20261130/*/scores.json`) 21 of 30 agent screens were deeper than
  the Leonardo BASE beyond noise at 300 s (best −0.17) and none at 1,200 s, every nominee included; the
  agents optimised the metric we gave them. Our own lab nodes did the same: b10xwide, fastrung, fastrung-lb6,
  splitearly and valleypick led by 0.02–0.13 at 300 s and were level or slightly shallower at 1,200 s; b10x and
  split were level at 4 h (b039, b052), as was GX1's SPLIT after leading by 0.09 at one hour
  ([GX1](../research/2026-11-30-gx1-result.md)). The toolkit now reports 1,200 s first (1,800 s for confirms), keeps
  300 s as a cheap filter, labels 300-s-only gains `early-polish-only`, and passes an idea only when it is deeper
  beyond noise at 1,200 s or level there with `lab basins` valley changes leaning deeper beyond the BASE-rerun null
  (`lab/agentkit/gate.py`). None of the 34 screens counted on December 3 went deeper beyond noise. Use
  that gate for the tested budget-scaled schedules. Compare four-hour results at native length. For query-based
  schedules, matched query counts can diagnose slow starts. Use repeated draws and matching controls for small effects.
  ST1's frozen ten-design panel with the tested Adam polish gained 0.042 at nominal caps in 150 minutes.
  Doubling the caps improved the same panel under relaxed feasibility. PB1's separate power-release experiment
  and DX1's heavy-mass templates bound only their tested continuations. Mapping an optimizer-independent floor
  requires other steps and other starts. GX1 commit timing, power term, split and b10x ended level at native four
  hours. Later reskeep256 repeats reached deeper four-hour means than their same-cluster BASE controls.

- [DM1 skeleton flips (Oct 30)](../research/2026-10-30-dm1-result.md): from our 20 deepest designs, single discrete
  flips (mirror, mass, length, laser, squeezer) with a 300-step re-solve match equal-cost polish (−0.015, CI −0.038 to
  +0.001); deep designs (≤ −0.5) are locally optimal under single flips, and only two unfinished designs gained
  (0.12–0.18). Do not expect single-flip local search to reach −0.9.

- [INIT1 partial (Oct 31)](../research/2026-10-31-init1-partial-and-plans.md): S2fT's lock priors and donor losses
  do not predict how well a donor fits a new target (Spearman ≈ 0); a short audition does (+0.56). The prior-ordered
  cap discards most good donors, and an oracle choice of 16 donors gains about 0.12 at 4 h, visible from 15 min (10 of
  20 topologies, partial). Audition broadly before capping; do not rank donors by prior.

- [DM2 block rebuilds and TS1 typed starts (Oct 31)](../research/2026-10-31-dm2-ts1-result.md): rebuilding a whole
  cell or port (random or same-type transplant, 600-step re-solve) beats equal-cost polish only slightly (−0.014, CI
  −0.031 to −0.001), never hurts, and equals single flips; gains sit on unfinished designs and are mostly boundary
  ports, and these arms did not beat the tested panel's −0.817 endpoint. Moving a unit to a same-type position without its connecting spaces makes
  transplant starts clearly worse (+0.26 best merit at 1500 steps), so keep positional transplants. Local structure
  moves are a finishing tool for chains that lock shallow; reaching −0.9 needs a new source of structure.

- [Local EBR-style joint proposal pilot (Nov 18)](../research/2026-11-18-ebr-joint-proposal-pilot.md):
  a learned energy edits mirror reflectivities, length and power together on one laser-side arm.
  With 68 matched loss-and-gradient evaluations on each of four held-out topologies, untouched
  shared donors win all three arms. Among the two edited slots the learned proposals beat
  their untouched donors on three targets and random joint proposals on two. Keep a random
  proposal control in the same physical chart and report edited-branch outcomes alongside the
  overall feasible minimum. This test covers one arm and 16 Adam updates.
  The [strong-donor follow-up](../research/2026-11-18-ebr-strong-parent.md)
  preserves the best scouted state and compares spending equal rows on one
  continuation or on screening and refining four one-arm edits. Continuation
  wins 6/6 at both 84 and 276 rows, including the two new-to-pilot cases.
  At 276 rows, grid and learned edits cost +1.308 and +1.345 mean loss.
  Comparing equal update depth per branch alone would give the edits a win
  on four cases because it omits the extra screened and refined branches.
  Use the continuation with its real Adam state as an allocation control
  and charge every screened and refined row.
  The [two-arm follow-up](../research/2026-11-18-coupled-optical-arms.md)
  uses one refined branch per proposed edit across directly coupled
  beamsplitter ports. At 768 matched rows across 10 cases, coupled donor
  edits trail continuation by 0.138 with 3 useful wins. The phase grid
  and carrier-energy shortlist trail by 0.857 and 0.834. Keep exact
  continuation and an Adam-reset control when attributing wins.
  At fixed optics, model a fixed local oscillator separately and add
  complex fields before computing detector power caps. The carrier
  shortlist increased median starting arm power sevenfold and retained
  the best exact grid candidate on four cases. Use the field mechanics
  to construct feasible proposals and validate the ranking against
  detector loss.

- [NC1 rule-built start classes (Oct 31)](../research/2026-10-31-nc1-d0-result.md): uniform, random-skeleton and
  power-routing starts trail library transplants by 1.1–1.2 in best merit at 1500 steps on all 20 targets, and none
  of their 3 × 64 continued starts on any target goes below 0 (library 45 of 64). Depth comes from transplanted solved
  designs; a generic start prior does not recover the leaders' depth. Look for learned or physics-derived structure
  instead of tuning start distributions. D0: INIT1's silent runs hang in the first fused-kernel call during warmup
  (GPU idle). With 8 CPUs the same topology compiles in 85 s and runs normally
  ([Leonardo Q4](../research/2026-10-31-leonardo-qualification.md)), so give S2fTX runs 8 CPUs rather than 2.

- [GC1 continuation schedules (Oct 31)](../research/2026-10-31-gc1-result.md): power-limit continuation, centred
  "gray" starts, SIMP-style hardening and their combination all trail the library by 1.0–1.1 in best merit at 1500
  steps on all 20 targets, and none of their starts goes below 0. Hardening and centred starts shift results by about
  0.1 among generic starts; power relaxation does nothing, and on top of hardening it hurts. Schedules on a fixed
  topology do not create the structure that transplants carry, so a new structure source has to put structure into
  the start itself.

- [PF0 power census (Nov 1)](../research/2026-11-01-pf1-design.md): 81 % of tunings in 20 selected library
  designs were within 0.01° of a multiple of 180°. Each design carries at least two arms above 3 MW; 16 have
  a series pair through a directional beamsplitter. The 180° grid is a census convention and a mirror phase
  period. Ordinary beamsplitter reflected phase depends on incidence angle. In the tested sigmoid-Adam starts,
  starting near resonance helped recover megawatt routing, including on R3 c2. Copying carries a phase prior
  onto the changed topology. Feasibility and the coupled operating point still need to be established. [PF1 (Nov 2)](../research/2026-11-02-pf1-result.md): setting every tuning of NC1's power
  starts to resonance closes 0.68 (CI 0.60 to 0.76) of their gap to library transplants at 1500 steps on 20/20
  targets; a written-in series chain and a routing stage add nothing detectable. Use resonant tunings as a control for new library-free starts. Routing follows the lock: resonant finals carry megawatt series arms like the library's
  (2.2 legs above 3 MW, series pair in 90 %). The remaining 0.4 is a population effect (library 8th best below 0 on 19/20 targets,
  resonant 8th best +0.17 to +0.37 everywhere), not lock or routing.
  [PZ1 (Nov 4)](../research/2026-11-04-pz1-result.md): the lock must be written in and held at the bound. A log chart
  for mirror tunings beats NC1 power on 20/20 targets but closes only 0.30 of the gap and leaves most tunings off
  resonance. The same lock moved mid-box is lost, and ends behind NC1 power. Library transplants with redrawn
  tunings also end behind NC1 power, so at 1,500 steps the library's advantage did not survive losing its tunings. The library itself holds
  97 % of its mirror tunings beyond ±300°. Write resonance at the bound, not mid-range, and do not rely on a
  reparametrisation to find it.
  [KL1 (Nov 5)](../research/2026-11-05-kl1-result.md): a reader that maps every parameter to a physical role and
  draws each value from donors' values for that role (other topologies, no transplant) adds a little beyond the lock
  (role closes 0.74 of the gap, resonly 0.68), and roles beat pooled property ranges by 0.17. The donors' own
  tunings, drawn one at a time, hurt (0.14) and the library stays 0.31 deeper on 20/20: about a quarter of its
  advantage is joint, and the per-coordinate table we tested did not supply it.
  [H2H (Nov 5)](../research/2026-11-05-h2h-result.md): at the official four hours on the ten Round 4 seeds, resonant
  starts without a library trail S2fTX by 0.41 (CI 0.25 to 0.56, 0/10), and giving 8 chains to resonant natives
  costs 0.06. S2fTX itself trails seament by 0.38 (0/10). 1500-step start effects do not predict four-hour depth
  in this comparison. The starts and main loop can both contribute to the remaining gap. VALLEY's published
  ablations show gains from its step, refined library and multi-lane search within its own pipeline.

- [HX1 agent search (Nov 27)](../research/2026-11-26-hx1-result.md): 40 agent-written search methods (two arms, one
  with assigned families and a stagnation switch) all converged on the lock plus a successive-halving race over
  library transplants; assigned families widened coverage (12 vs 4 families) but none outside that recipe competed.
  Coarse grids sample the same band on their own grids. The shallow feasible transplant check gives strong
  rank agreement, while the deep endpoint diagnostic finds coarse winners as low as ranks 20–22 on the full grid.
  HX1's 10-frequency entry was 0.14 deeper than S2fTX at 30 minutes on Round 4. Its displayed value was close to
  seament's published upper bound and 0.42 above asuka's. Check feasible top-k recall before using a coarse
  ranking to cut near-converged lanes.

- [Leonardo qualification (Oct 31)](../research/2026-10-31-leonardo-qualification.md): Leonardo computes the same
  objective (step-0 merits equal to 2e-9), but CUDA 12 and 13 builds round differently and optimisation amplifies it,
  so runs are not bit-reproducible across clusters and outcomes differ by a few hundredths. Four 8-CPU runs per
  Leonardo node cost about 4 % throughput each. [Q5 (Nov 1)](../research/2026-11-01-leonardo-q5-result.md): 14
  same-code four-hour pairs show no cluster offset (Leonardo − Galvani −0.019, CI −0.076 to +0.028). Reuse Galvani
  controls only for effects clearly larger than that; keep pairs on one cluster for smaller ones. R3 c6 hung in
  warmup on Leonardo with 8 CPUs, so smoke-compile every target before a campaign and fail fast on warmup.

- [LP1 learned start prior (Oct 31)](../research/2026-10-31-lp1-learned-start-prior.md): trees trained on 19
  targets rank transplanted starts on the held-out target (Spearman +0.30; structure only +0.29, donor quality +0.10).
  Alone they trail a 20-step checkpoint and a library-only S2fT selection surrogate; a shortlist and short checkpoint
  resembles the full checkpoint in an exploratory comparison of candidate-step cost, not measured wall time.
  [Raw cross-fold audit](../../../l2d-paper/docs/2026-11-17-transfer-initialization-literature.md)
  finds training features derived from donors in ten held-out target orbits. The target's own candidate pool excludes
  its orbit and the training labels belong to other targets; effects of donor exposure are unknown. This is not a
  donor-orbit-disjoint test, nor a demonstrated four-hour saving. The all-features model and selection surrogate also
  use fixed historical priors with confirmed same-target lock outcomes in all ten R3 folds; their effect is unmeasured.
  The structure-only model excludes those prior features. [LP2](../research/2026-10-31-lp2-steering-result.md)
  finds this structure model ranks NC1 starts near chance. It does not rule out other models or training distributions.
  A [clean reanalysis](../../../l2d-paper/docs/2026-11-17-transfer-init-result.md) removes that prior and held-out
  donor orbits, then recomputes training ranks: structure-only mean Spearman is 0.288, versus 0.289 with target-only
  holdout. The retrospective matched 32-start screen favors the tested tree and retrieval over the tested LLM;
  [randomized reordering](../../../l2d-paper/docs/2026-11-17-order-diagnostic-result.md) confirms that the same
  selector favors later list positions, with some recurring choices. The prompt, model, candidate pool and short
  horizon limit the interpretation; this does not exclude other model or representation families. A
  [100-pool-per-target reanalysis](../../../l2d-paper/docs/2026-11-17-multipool-result.md) makes the compact-tree
  advantage over nearest retrieval smaller and uncertain; the richer tree performs better in this exploratory
  300-step analysis. Both use the same 20 reused targets and need fresh-target and full-horizon confirmation.
  A [feature ablation](../../../l2d-paper/docs/2026-11-17-feature-ablation-result.md) finds combined structural and
  donor features outperform each group in an exploratory fixed-tree comparison; this does not identify a causal
  physical mechanism. A separate [thin-film selector pilot](../../../l2d-paper/docs/2026-11-17-film-selector-result.md) finds a post-hoc target-kind
  donor table matches both trees on all 24 reused film cases; neither comparison tests cross-family model transfer.

- [Resonance stage 0 (Oct 25)](../research/2026-10-25-resonance-stage0-result.md): on 10 deep
  designs with scrambled tunings, restoring the true state of every Fabry-Perot cavity (resonant,
  detuned or off-peak, locked on carrier power) recovers only about half of the damage, and no
  start returns to depth after a 96-step burst. The rest sits in continuous routing phases (cavity
  common modes, beamsplitter and other non-cavity tunings), which have no discrete comb. Do not
  expect a resonance-pattern enumeration to replace donors. A donor's value includes these phases.
  Full-period coordinate descent over the routing phases from the true cavity states closes only
  about half of the remaining gap, then stalls (second sweep −0.23). The phases are co-adapted and
  need joint moves.

- The [October 10 optics review](../research/review-20261010/physics-geometry.md)
  narrows the skeleton interpretation. One mirror retained rounded loss after
  180°/360° shifts, but joint tuning shifts worsened it. This does not establish
  universal broadband phase periodicity. C4 is an exact coordinate/topology group;
  optical loss invariance and transfer onto a fixed target require separate checks.
  Heavy-mass interventions can initially damage a deep design and later recover
  through descent. Immediate perturbation loss does not establish a necessary
  mass-floor rule or a full-budget method verdict. Test coordinated optical blocks
  against intact parents and equal-cost refinement before assigning mechanism.

- [October 9 Claude continuation](../research/2026-10-09-claude-continuation.md):
  compare library and audition variants on common topology/optimizer-seed contexts;
  MAL4's retained 16-context difference is −0.2822 versus exact 449, −0.070326 versus
  MAL3. These are complete-policy A100 comparisons, not component attribution or
  hidden-rank forecasts. The [additional fresh MAL4 panel8](../research/2026-10-09-mal4-panel8.md)
  improves by −0.173088 versus exact449 on all eight matched contexts (6/8 better;
  one-topology-omission means −0.202524 to −0.107554; no missing/failed baseline
  arms). This supports retaining MAL4; the complete library-v4 and MAL5 comparisons
  below must be judged against this direct baseline. The [first two matched MAL4-v4 endpoints](../research/2026-10-09-mal4-v4-partial.md)
  both lose by about 0.38–0.39. The [complete primary comparisons](../research/2026-10-10-primary-comparisons-complete.md)
  show v4−MAL4 worsening+0.098213 on8/8,4/8better; all one-topology-omission
  means favor MAL4. The earlier partial means changed as missing arms returned.
  The asset change helped MAL3 on x13 but harmed MAL4 on this complete panel.
  The [October 10 source audit](../research/review-20261010/research-history.md)
  shows neither update is strictly nested. MAL4's 145→166 change retains only
  95 exact designs, removes 50 and adds 71; tightening rotation eligibility from
  loss≤0 to loss≤−0.25 removes 48 rotations. MAL3's 67→101 change also replaces
  two originals. These comparisons do not isolate library size: lost coverage,
  candidate competition, pruning and charged cost remain alternatives.
  Do not transfer an asset effect across policies or infer benefit from size.
  The [October 10 gap-fill audition diagnostics](../research/review-20261010/gap-fill-diagnostics.md)
  show that the 216-entry union re-admits the old-only starts that four-hour MAL4
  used on 6/6 predicted contexts. All three rungs finish under the 1800 s cap, but
  T375474331 needs 1784 s. A 2100 s MAL4-old screen admits the same 16-entry set as
  its four-hour run on one context. Use such short screens for admission questions,
  not for endpoint claims. Before reusing a qualification verifier for diagnostic
  contexts, check its hard-coded context. The engineering-seed assertion failed
  nine successful payloads after they finished.
  The [October 11 block](../research/review-20261010/overnight-block-20261011.md) measured
  MAL5-new on the ten official Round 3 seed pairs: two seeds average −0.170 versus rank 1's
  −0.540, with per-case seed SD ≈0.17. A single-seed paired win of −0.169 for the ground-up
  SPRINGFIRST v2 shrank to −0.112 against two MAL5-new seeds and to −0.036 (SE 0.052) over 26
  topologies. Confirm a jump with two seeds per case and an outcome-blind cohort before
  calling it. From identical retained states, re-lock, tuning-step scaling and early
  cooldown never moved the plateau median by 0.10; injecting the optical-spring motif into
  finished designs, opening sealed squeezers and a raw unlogged loop also gave no gain.
  Rank 1 still leads by about 0.30–0.47 within the first hour. The [02:17 panel9 results
  and first MAL5 comparison](../research/2026-10-10-first-mal5-comparison.md) show
  v4 gaining against exact449 on a different cohort. With registered controls,
  complete panel9 gains−0.338595 on8/8,6/8better. MAL5−exact449 completes16/16,
  mean−0.269617,14/16better; these different controls and topology cohorts cannot
  resolve the panel8 library contrast. The [complete MAL5 panel8](../research/2026-10-10-mal5-panel8-complete.md)
  gains−0.020665 versus MAL4 (6/8 better,zero missing arms), but omitting one
  influential topology reverses the mean. It gains−0.193753 versus exact449
  (7/8 better,all omission means negative). This changes both library and search,
  not an isolated component. The [complete MAL5 panel9](../research/2026-10-10-mal5-panel9-complete.md)
  gains only−0.006888 versus v4 (4/8 better,zero missing arms); one-topology
  omission can reverse the mean. Combined primary evidence is complete16/16,
  mean−0.062883,12/16better; all omission means favor MAL5 versus v4.
  Complete panel8 MAL5−v4 gains−0.118878,8/8better, but v4−MAL4 loses+0.098213:
  the net direct MAL5−MAL4 gain remains only−0.020665 and omission-sensitive.
  Much of this gain against v4 repairs a weaker reference; it does not establish
  robust superiority over MAL4. On T1733771593, most of the measured
  MAL5−MAL4 gain is already present in v4; arithmetic does not identify a
  winning donor or isolate a causal mechanism. Preserve complete-panel differences;
  a combined mean can mask a nearly tied panel. Always compare an improvement over a weak control with the
  recommended candidate on identical contexts before treating it as promotion.
  The [separate daytime fresh panel](../research/review-20261010/first-primary-results.md)
  validates all24 primary four-hour endpoints at one optimizer seed. MAL5-new
  gains−0.021824 versus MAL4-old,5/8better, but a one-topology omission can reverse
  the mean. Bounded phase relocking L loses+0.030726 versus MAL5-new,2/8better,
  with every omission mean positive. L wins5/8 against MAL4-old yet loses on mean
  because a large regression outweighs smaller gains. Judge the charged complete
  policy by mean feasible endpoint loss, not win count or short repair merit;
  this panel does not isolate a relocking mechanism. Keep the two optimizer
  repeats separate and retain incomplete C/R/CR arms until their raw validates.
  The [complete second-seed repeats](../research/review-20261010/first-wave-closure.md)
  favor L over MAL5-new on both reused topologies, despite the primary ordering.
  This subset measures seed sensitivity; it does not establish broader L superiority.
  T375474331's one-extra-batch audition improves merit0.426 to−0.011 and beats
  both controls; T321114008's five-extra-batch run beats v4 but loses to MAL4.
  These policy-selected branches do not isolate a causal search effect.
  Two other five-batch runs spend about32minutes more without better
  rounded audition merit, yet have opposite endpoint outcomes. Count search cost
  and evaluate mean full-budget loss, not only win count or admission merit.
  The first case loses+0.046213 after spending1920seconds more on audition.
  These cases measure the complete policy; different slots and subsequent
  optimization prevent attributing endpoint differences solely to search duration.
  The [independent raw review](../research/review-20261010/history-statistics.md)
  finds six no-extra-batch MAL5 pairs still improve by −0.028427 on average.
  One five-batch run admits no extra main-start candidate yet improves.
  Shared seeds do not ensure identical auditions; preserve exact pre-burst
  arrays, returned derivatives and associated best states before causal claims.
  Retained feasible curves cannot recover missing per-batch merit history.
  All eight MAL4 best times exceed 235 minutes, including a best about
  2.576 seconds before the horizon; preserve full-budget confirmation.
  The complete fresh x13 MAL3 panel improves by −0.084518
  against exact 449 on eight matched contexts (7/8 better, all one-topology-omission
  means negative). The complete v4 library panel improves over v3 by −0.054601
  (5/8 better; all one-topology-omission means negative), but about 92% of the net
  gain comes from one case. Without it, the mean gain is only −0.005248. Keep
  MAL4-v4's complete matched panel separate: its different policy shows a regression.
  Several later x14 allocations on galvani-cn213 fail GPU initialization and then
  Slurm memory limits. Successful
  random-topology run-local validation does not prove GPU visibility on a later
  allocation. Preserve these runtime failures and missing endpoints separately
  from method performance; do not replace or impute them automatically.
  When the human explicitly requests recovery, preserve each failed attempt and
  register a fresh source-bound identity with the same scientific policy and seeds.
  Excluding the repeatedly failing node and requiring allocated CUDA admission
  can restore operation without proving the root cause. Use one replacement
  endpoint per missing context, with lineage and no best-of-attempt selection.
  The [October 9 recovery](../research/2026-10-09-cn213-recovery.md) protects the
  exact pending queue and gates 14 prepared replacements through cluster-side
  dispatch; submission and completion remain distinct states.
  The [October10 controller wait timeouts](../research/2026-10-10-controller-wait-timeouts.md)
  show that a terminal-wait deadline includes queue residence after release.
  A controller timeout does not itself cancel or invalidate the worker. Preserve
  the failed controller outcome; any later read-only accounting closure must bind
  the previously verified released identity and retained result hashes, separately
  from scientific budget/curve validation. Future waiting limits must account for
  queue residence as well as allocated runtime. The first two affected workers
  subsequently completed0:0 and passed those separate observer closures and full
  scientific checks; their controller failures remain explicit.
  Both eight-hour x16 controllers later reach their14hour45minute waits while
  their workers still run. A larger runtime allowance alone does not cover
  queue residence. Keep long-budget scientific validation separate from the
  four-hour checker when closing these original workers through observation.
  Two v4 auditions hit the cap: one loses and one wins. Admission merit and round
  completion do not alone predict the endpoint or identify the winning donor.
  The fresh x13 T1310678489 run has audition merit 0.308
  (<0.35) but ends at feasible loss +0.241977. This contradicts a guaranteed-deep
  interpretation of the earlier 22/22 fitting-cohort relationship. Treat the
  threshold as a fallible search heuristic and evaluate MAL5's complete policy.
  The original 98-row calculation includes eight retired Round 3 rows despite its
  “fresh runs” label; keep that mixed fitting cohort separate from fresh tests. Extended-budget donor search can identify a cost or
  coverage miss under its finite candidate/pruning procedure; absence of a hit
  does not prove physical impossibility. Keep 8–12-hour diagnostic/harvest runs
  outside four-hour aggregates. A longer requested horizon changes the optimizer
  schedule, so its four-hour prefix is not an unchanged four-hour control.
  Check diagnostic serialization as well as log production: the frozen x16
  runner's last-80 phase-log truncation and exclusion of `ma5:` from key phases
  can discard its advertised batch trace. A retained feasible-loss curve remains
  useful, but cannot replace missing candidate-batch merit records.
  User direction, October 9: future research runs should retain the complete
  batch history. Persist candidate identities/origins, measured loss/merit and
  feasibility, selection/survivor decisions and scored elapsed time as batches
  finish. Use append-only durable records; presentation truncation must not
  truncate retained evidence. Save parameter/state arrays where reconstruction
  needs them, and measure recording cost within the scored budget. Complete
  history retention is distinct from an unchanged-policy loss curve or full
  gradient-tensor storage. Qualify the producer and serializer together before
  launching a new source; preserve already submitted frozen jobs.
- [October 8 full donor-policy overview](../research/overview-20261008-full.md):
  PT's complete eight-case, two-seed panel improves mean loss by 0.074566 vs exact
  449; all one-case omissions preserve a gain, but cases 1/6/7 lose. PTC2's complete
  two-seed development panel gains 0.150482, but its complete fresh panel loses
  0.011453. MA's complete 12-topology, two-seed fresh panel gains 0.073244.
  MAL gains 0.197432 over 12 first-seed contexts, including exposed panel 1;
  new panels 2–3 gain 0.232615. Compare MA on identical MAL contexts (gain 0.084533),
  not its two-seed mean. Library topology exclusion alone does not make an already
  observed evaluation panel prospective. MAL has no optimizer-seed repeat.
  PT has no prospective result. Start protection does not preserve full trajectories:
  auditions consume scored time and alter later schedules. Track cost and actual
  admission; N-SH2 case 3 spends 8,314 seconds auditioning after a memory failure.
  MA's merit admission has favorable full outcomes, but local runtime success
  does not establish H100 transfer or official rank. Compare common cohorts;
  partial repeat means cannot rank policies against full panels.
- [External review, October 7](../research/2026-10-07-basin-starts.md): a phase
  wrapper that reports progress against a shorter budget compresses the incumbent's
  whole schedule; compare against native-clock prefixes and an exact fresh control
  of the submitted module, and keep full live state when claiming continuation.
- [October 7 start-selection probes](../research/2026-10-07-basin-starts.md): an
  initial-loss screen weakly ranks measured basin potential (five initial/final
  rank correlations −0.002 to 0.446). Distant corpus donors can transfer well.
  The probe's top 16 are not N's actual jittered, diversity-selected starts.
  Broader coverage and short Adam auditions merit complete-policy tests;
  the five probes do not establish a universal pruning rule.
- [October 7 local geometry of N's endpoints](../research/2026-10-07-geometry-findings.md)
  and [measured band package](../research/basin-gap-20261007/README.md): measure what
  local moves can buy at retained endpoints before proposing a refinement method.
  Exact reduced Hessians (HVPs, active box and power constraints, verified line
  searches) at four 4-hour N designs find stiff saddles but at most 0.005 verified
  gain; bound release and power-limit projection add ~0. Eleven N arms with loss
  > 0.35 sit at +0.447 in 190 Hz–5 kHz while case 6 reaches −0.569, a gap (~1.02)
  beyond a perfect 10 dB squeezer (0.5). Target basin selection, not polish.
  Tested finite one-coordinate grids and squeezer reroutes gain ≤ 0.01 on 8 cases;
  unsampled resonances and coupled moves remain unresolved. The 60-minute G2
  implementations add less own-phase gain than Adam after compressed 15-minute N
  schedules, with reset moments and differing rerun states. These are unfavorable
  implementation screens, not common-state causal comparisons or native four-hour
  family tests. Keep their measured horizon and prefix semantics explicit.
- [October 7 four-hour replays on retired Round 3 cases](../research/2026-10-06-strategic-review.md):
  benchmark against published per-case competitor scores, and repeat seeds before
  reading a paired difference. Original N A100 repeats agreed within 0.02, but the
  [new exact-449 panel](../research/overview-20261008-morning.md) has two-seed differences
  up to 0.208350. These observations combine seed and timing/allocation effects;
  they do not isolate pure seed variance. Unfrozen-coordinate variants scatter
  up to 0.24 and lose N's donor basin
  on some cases (case 6). Four selected single-seed cases suggested a gain that eight
  cases with repeats did not confirm. A100 and official H100 finals for the same seed
  agree on average but differ per case (0.11–0.15, once 0.60): compare methods on
  the same hardware and do not read A100 finals as official per-case predictions.
- [Independent review and adversarial synthesis](../research/review-20261006/synthesis.md):
  earlier losing architecture QN already had capped logit L-BFGS, normalized
  secant tests, memory clearing, Armijo backtracking and donor restarts. Restoring
  those safeguards is a necessary repair, not new efficacy evidence. A revised
  batched basin policy must identify its actual throughput/recovery differences,
  then measure healthy displacement, useful accepted-state continuation and
  exercised recovery. Qualification counts do not establish a four-hour gain or
  isolate curvature. Feasible finite loss can coexist with unusable derivatives;
  a finite zero gradient can indicate sigmoid attenuation rather than convergence.
  Preserve globally scored feasible visits separately from productive live states.
  A normal isolated package invocation must work without research-only setters.
  Sparse transition replay is not whole-run bitwise closure; justify arithmetic
  gates before freeze and never relax older frozen validators silently.
- [October 3 complete W1 and paired repeats](../research/review-20261003/wave1-results.md):
  N wins L1/L4, SGR wins L3 and NP wins L2. NP leads the four-topology initial
  mean, but removing L2 changes the winner to N. Every leave-one-topology-out
  initial mean favors N over SGR. SGR wins both separate second-seed pairs;
  averaging seeds within L1/L2 then equally weighting topologies still favors N,
  with a much smaller margin. Do not mix this two-seed subset with the initial
  four-topology mean; NP has no repeat. Allocation differences remain, so these
  four cases and two pairs do not isolate seed variance or establish a stable
  population ranking. Keep broader predeclared coverage and paired repeats.
  Exact SGR accepted no proposals in all six full science arms. Whole-policy
  margins do not prove insertion or probe causality. SGR's initial L2 best arrived
  0.831 seconds before budget end; N's L4 best arrived28.802 seconds before end.
  Preserve full horizons rather than reject from prefixes.
  The [complete four-case W2 panel and separate repeats](../research/review-20261003/wave2-results.md)
  split initial winners: SGR wins L1/L4, N wins L2 and NP wins L3. NP leads
  the initial mean; omitting influential L3 favors SGR. Every W2 initial
  leave-one-topology-out mean favors SGR over N. Retain valid influential cases
  and report the mean alongside sensitivity. N wins both separate W2 repeat
  pairs, reversing L1's initial order. Average seeds within each topology before
  equal topology weights; keep initial four-case, repeat-only two-case and
  two-seed two-case subset summaries separate. NP has no repeat. Both W1
  repeats favored SGR; seed/context stability remains unresolved. Allocation
  differences and these small panels do not establish population ranking or
  component causality. Keep broader predeclared coverage and paired repeats.
  All12 completed SGR science arms across W1/W2 accepted zero proposals;
  endpoint margins do not establish insertion benefit. N(L2)'s best arrived
  1.527seconds before horizon; N/SGR(L4) improved until3.706/3.941seconds before
  horizon. Preserve full four-hour horizons.

- [October 3 independent raw and source review](../research/review-20261003/cross-review.md):
  a rejected deterministic proposal can repeat once its radius reaches the floor
  and its parent stays unchanged. K2's last three trials are one physical point;
  two redundant iterations cost1.821956 scored seconds. End unchanged rejection
  locally, but retain the exact old SGR ZIP as the replication reference and give
  the correction a new source/qualification. Saved work does not prove endpoint
  improvement. A matching frozen disk identity also cannot qualify a scheduler
  observation: verify live cluster and exact live/accounting user/nonce fields
  before treating numeric-job output as own campaign evidence. The local fixes
  and independent regressions are source-safe; no frozen bytes were changed.

- [October 1 mechanism qualification](../research/final-round-20261001/launch.md):
  SG's allocated prefix passed its declared model/trial gate with five models,
  five actual trials and zero accepted proposals. Report model evaluation,
  accepted insertion and subsequent update as separate mechanism evidence;
  a passing lifecycle gate does not establish the unexercised insertion path
  or four-hour benefit. Keep its accelerated qualification events separate
  from the full science schedule and preserve charged probe overruns. The
  [first SG science failure](../research/final-round-20261001/sg-failure.md)
  subsequently stopped at 12,964.870 seconds when its LP result failed a bounds
  check. Qualification did not establish complete-policy reliability; preserve
  that interrupted prefix without substituting it for a four-hour endpoint.
  The [second-seed original SG J1 run](../research/final-round-20261001/r2-failure.md)
  also failed at its third event after 12,963.943 seconds with the same guard.
  This establishes recurrence on J1, not a universal physical-model failure.
  Its lane stopped before both J2 repeats, so seed coverage is incomplete.
  The compound exception does not identify which numerical bound failed. The
  separately repaired [SGR qualification](../research/final-round-20261001/replacement.md)
  also passed with five models/five trials and zero accepted proposals; its
  unsafe-candidate rejection branch did not occur. Neither that safety branch
  nor child insertion is established by this prefix gate. B's
  allocated prefix entered all eight epochs and updated all 32 saved chains
  with no recorded mechanism failures; this checks state exposure under its
  short controller clock, not full-horizon endpoint benefit.

- [October 2 complete four-base N/B panel](../research/final-round-20261001/four-base-results.md):
  B exposed all 32 saved chains through four complete horizons without recorded
  mechanism failures, but N won three cases and the mean. B minus N +0.079456
  stays positive when any one base is omitted; the three-base partial ordering
  was more sensitive. State exposure alone is not endpoint benefit, and these
  bundled policies do not isolate component causality. N's separate J1 repeat
  differs by−0.144984, showing one-base seed sensitivity without a distribution
  estimate. Four initial-seed development cases do not establish H100 transfer.

- [October 2 complete repaired-SG comparison](../research/final-round-20261001/final-results.md):
  SGR's common three-base mean improves over N by .017971 and B by .091019;
  omitting J2 leaves only .001304 over N. No proposal entered the optimizer.
  The [independent raw review](../research/review-20261002/physics.md) finds ten
  trials but only five distinct physical points, all worsening sensitivity;
  J2 violated already-modeled soft rows. Current-parent derivative correctness
  was not independently checked. J2's first event changed slot archives despite
  zero insertion: no accepted child does not mean no policy effect. J3 rejected
  four records of one tiny numerical chart undershoot; original J1's candidate
  remains unretained, so its precise cause is unresolved. CPU models differ and
  SGR lacks seed replication. The [trajectory reconstruction](../research/review-20261002/optimization.md)
  finds first value divergence around 114–119 seconds, before 7200-second probes,
  after 130 matching value/feasibility rows. Matching seeds and early losses do
  not prove matching coordinates or a common-state intervention. SGR's J3 lead
  at three hours reversed at four. A no-probe twin tests the complete
  probe/archive/time bundle; child insertion needs a separate intervention.

- [October 2 complete three-method comparison](../research/review-20261002/final-results.md):
  SGR wins both outcome-blind fresh K2/K3 cases; equal-topology means are
  SGR0.037224, N0.056524 and NP0.117931. This strengthens complete-policy
  evidence beyond selected J2, whose two favorable seeds remain one topology.
  There is one optimizer seed per fresh case; hidden-case breadth and H100
  transfer remain untested. All nine science arms reproduce under own frozen
  validators. No SGR proposal entered the optimizer in any case.
  K2 made four feasible but worsening trials at two distinct points; K3 rejected
  four tiny numerical chart undershoots before physical trial. K2/K3 events
  changed none of the captured optimizer-state arrays; J2 refreshed archives.
  All pairs match130initial value/feasibility batches, then diverge before
  probes. These results do not isolate probe or insertion causality. The next
  causal test needs an actual common complete state, including scheduling.
  Cold derivative calls exceeded60-second probe targets on both fresh cases;
  prediction fidelity, legal chart proposals and charged cost remain separate
  requirements. NP led K2 at two hours and K3 at three hours but lost both
  endpoints to SGR. N K2's best arrived6.12seconds before budget end.
  Keep full horizons: early rankings and plateaus do not identify restart value.

- [Fresh F/U/H evidence](../research/2026-09-27-astra-retrospective.md): complete
  acquisition policies can lose despite attractive proposals; acquisition time
  displaces refinement. Source-power probes can find immediate feasible gains
  in both winning and losing full runs. Neither donor methods nor the power
  family is categorically rejected by those particular policies.
- [Sunday final review](../research/2026-09-27-sunday-final-review.md): identical
  starts/seeds coexist with early trajectory divergence before intervention.
  Wall-clock schedules, event-index randomness and small numerical changes
  interact. Retaining a parent/archive does not preserve a displaced candidate's
  counterfactual continuation. Late escape or missed escape alone proves no cause.
- [Night comparison audit](../research/2026-09-28-night-comparison-audit.md):
  selected stress cases plus filtered fresh cases form a descriptive panel.
  Curves diverged before probes; local gains cannot be summed as causal endpoint
  benefit. Richer observation cannot substitute for replication or matched
  counterfactual continuations. Ongoing results belong in `STATUS.md`.
- [Complete night refinement panel](../research/2026-09-28-night-refine-final-results.md):
  P/Q lost both stress and fresh subgroup means despite direct feasible probe
  improvements and zero live insertions. N2's P lead at two hours reversed by
  four hours; intermediate ranking was insufficient. Neither charged cap was
  exhausted. Greater unused allowances alone do not test deeper refinement;
  changing activation, depth or continuation would constitute a new policy.
- [Raw night profiling](../research/2026-09-28-night-mechanism-profile.md):
  Q rejects all 40 trials at its two initial radii despite correct derivative
  checks; it resets that scale at every probe and mostly pays startup cost.
  P's best point is a model/finite-difference sample in 13/18 episodes. Count
  every legal logged sample for score, but distinguish it from accepted-child
  benefit. Saturation, wrapper time and event proximity are descriptive;
  none by itself identifies the causal endpoint bottleneck.
- [Complete method review](../research/2026-09-28-method-evidence-review.md):
  N/S superiority changes across panels. Historical EXP121 C stopped at 2,700
  seconds; the completed deadline panel below now supplies its four-hour comparison.
  Initial refinement allocation is distinct from ongoing adaptive control.
  Select later experiments from completed comparable evidence when useful,
  but retain selection bias and compare methods on their common cases.
- [Complete deadline S/N panel](../../run_data/deadline-panel/proposed-20260928-1000/derived/sn-panel-summary.json):
  N wins the three-case mean by .087176 despite losing G1 and G2; its G3 gain
  drives the aggregate, and excluding G3 reverses the ranking. Report the target
  mean alongside influential-case sensitivity without inventing a win-count veto.
  This single-seed panel does not establish repeatability or H100 transfer; compare
  the subsequent C/R/U methods with S/N only on their common G1/G2 contexts.
- [Complete deadline refinement panel](../research/2026-09-29-deadline-final-results.md):
  R wins the C/R/U two-case selection and beats S's common-case mean by .021746,
  losing G1 but gaining more on G2. U's G1 challenger lead reverses badly on G2.
  Equal refinement evaluation counts do not make early candidate ranking a reliable
  endpoint predictor. This nominates R, not a causal explanation or independent
  confirmation. Keep the separate three-case N/S result separate; R has no G3.
  The [independent raw-curve review](../research/2026-09-29-round3-evidence-review.md)
  finds R still behind S on G2 at three hours before winning at four. R preserves
  best-visited refinement points, not full optimizer trajectories; complete-state
  continuation is a distinct intervention, not a conclusion from this result.
- [Complete independent Round 3 fresh panel](../research/2026-09-30-round3-original-results.md):
  N wins both full cases and their mean; R's gain over S on F2 does not offset
  its larger F1 loss. The prior selected deadline panel's R nomination is not
  independently confirmed. Method ranking is panel-dependent; use common-case
  paired endpoints and influential-case sensitivity. Two single-seed cases do
  not establish repeatability, hidden-score prediction or H100 transfer. The
  [Completed F3 supplement](../research/2026-09-30-round3-final-results.md) also
  favors N; N wins all three common N/R cases and every leave-one-case-out mean.
  F3 was added after F1, runs N then R sequentially, and has no S arm. Keep its
  three-case N/R analysis separate from the original S/N/R panel. Neither this
  extension nor the agreement in ranking establishes hidden-score prediction. The
  [complete second-seed F1 repeat](../../run_data/round3-repeat-20260930/retained/terminal/F1-comparison.json)
  retains N’s win but reduces its N-minus-R advantage from -0.401475 to
  -0.019444. The [complete second-seed F1/F3 repeats](../research/2026-09-30-round3-repeat-final-results.md)
  both favor N, with a repeat-only mean difference of -0.050959 and a
  topology-averaged F1/F2/F3 difference of -0.116084. Every leave-one-topology-out
  mean favors N. R’s F1 best discovery arrived nine seconds before budget end.
  Repeated ordering and a stable margin are separate claims; near-end prefixes
  can misstate the final gap. Average repeats within topology, keep initial and
  repeat-only analyses separate, and do not count optimizer seeds as new cases.
- [Sunday mechanics](../research/2026-09-27-sunday-mechanics.md) and
  [night mechanics](../research/2026-09-27-night-refine-mechanics.md): correct
  autodiff does not ensure a finite step predicts well near saturated coordinates.
  Measure local-model accuracy and cost at the intended representation and scale.
- [Fresh-panel validation failure](../research/2026-09-26-fresh-panel-validation-failure.md)
  and Sunday reconstruction discrepancies: science, diagnostics, finalization and
  allocation status are distinct. A failed serializer or numerical audit does not
  erase retained measurements, nor automatically validate the full experiment.

- [September 30 overnight qualification failure](../research/overnight-20260930/qualification-failure.md):
  exact algorithm ZIPs and matching package versions did not preserve runtime
  behavior after launch exports changed. Keep a successful control's recorded
  environment or preregister its change, and validate the measured settings
  before Objective evaluation. Both new checks failed before scoring; these
  failures do not estimate method performance. The introduced allocator setting
  is a testable cause, not an established explanation.

- [Clean Round 3 execution review](../research/2026-09-30-clean-final-review.md):
  all eight successful A100 arms recovered an oversized screen warmup through
  batch 8. Exact source does not imply identical hardware execution paths.
  R completed initial refinement but passed best-visited points into selection,
  not complete optimizer-state continuations. Verify point/moments/age/RNG and
  charged continuation semantics before attributing an effect to preservation.

- [Complete native-refinement panel](../research/overnight-20260930/final-results.md):
  NR's 64×24 refinement cost 165.4–183.6 scored seconds and left fewer main
  steps. It won O1, lost O2/O3 and worsened the equal-base mean by .009586.
  Removing O2 reverses the mean: three single-seed bases do not establish a
  stable population effect. Cost and step counts do not isolate the endpoint
  cause. N led O1 at one hour but lost at four; NR led O2 at three but lost at
  four. Preserve full-budget outcomes when evaluating pruning rules.
  All nine N forecasts were created before endpoints and reconstruct from
  frozen prefix-only rules. Recent-rate MAE improved to .005926 at three hours
  on this panel, but at O2's two-hour cutoff the preceding 15-minute gain was
  zero and the eventual additional gain was .170658. A short plateau is
  insufficient evidence to stop. The two [October10 eight-hour diagnostics](../research/review-20261010/long-diagnostics.md)
  likewise show heterogeneous late progress: endpoint gains after their own
  four-hour checkpoints are .346735 and .032067. Their horizon-dependent
  schedules prevent treating those checkpoints as matched four-hour controls.
  Forecast provenance and continuation accuracy
  are separate from untested restart, method-switch or branch-allocation value.

The donor corpus contains repeated topologies and optimized endpoints, not labels
for unchosen actions. Complete observed histories can label unchanged-policy
future gain, with source cohorts and topology-group validation kept explicit.
Intervention values require supported action outcomes or controlled branches;
forecasts alone do not label an unchosen restart or switch. See the
[October 1 independent review](../research/final-round-20261001/optimization.md).
The [November 18 branch replay](../research/2026-11-18-branch-retention-replay.md)
tests fixed-policy continuation on 50 SPRINGFIRST2 runs with target-orbit
holdouts. At minute 60, the learned score keeps 39 four-hour winners in its
top two, against 38 for both best feasible loss to date and a two-minute
audition. One run accounts for the gain. Before the 48-minute halving, the
audition keeps 45 winners through minute 47, against 37 for the learned score.
Use the audition as the baseline for a learned selector. Measure allocation
effects with paired complete policies because replay fixes the logged schedule.
Analogies and literature should supply a falsifiable mechanism, not another
framework or untested router.

## Keep evidence and the harness economical

The [observation implementation](../research/experiment-observation-20261005.md)
distinguishes evidence used in method design from diagnostics exposed in reports,
and campaign lineage from candidate ancestry inside a run. Future-only health
and synchronized runtime helpers are available without modifying frozen methods.
The offline GADE reader uses retained transition arrays and zero Objective calls;
nonuniform event samples do not describe an unbiased time average. An analytic
save/load continuation check validates one existing adapter's serialization,
not universal campaign resumability or split-versus-uninterrupted equivalence.

Retain the executed source, configuration/seeds, topology/base identity, runtime
and raw needed to reconstruct the claim. Hash immutable source/raw boundaries;
do not require a new hash for every incidental summary. Exact byte identity is
different from numerical reconstruction: use justified tolerances for recomputation
without loosening source integrity or physical feasibility.

Persist scientific records before optional analysis/telemetry. Report endpoint,
mechanism checks, artifact integrity and allocation outcome separately. Missing
provenance must stay explicit. Auxiliary samples may be sparse or outcome-selected;
use Objective-admitted timely rows and each batch member's feasibility for scoring.
W&B and optional observers never decide whether scientific evidence is retained.
Charge submission-side diagnostics and extra work to the scored clock.

Template future deployment from the qualified executed environment, not a mutable
file with the same module name. Qualify each lane's mechanics and successors
independently; a shared all-mechanics barrier can block unrelated science. The
[October 1 systems review](../research/final-round-20261001/evolution.md) records
five live/frozen differences and the remaining dispatcher barrier. A local
method-neutral runner does not establish isolated source closure, complete-state
continuation or remote readiness.

Preserve frozen artifacts and active retention dependencies. Build reusable future
code in `lab/` without copying entire campaigns or imposing S-specific telemetry
on unrelated methods. Tests should protect contracts and meaningful failure paths,
not fossilize an old GPU cap, topology filter or advancement threshold.

Exercise real producer/consumer setup at deployment seams. The held-submit
controller creates the result parent before releasing a manager; an empty parent
is valid setup, while existing execution records deny duplicate work. The
[October3 manager startup failure](../research/review-20261003/launch.md) passed
static source and assignment checks but exposed a missing producer action in the
fixture. Source closure and scientific qualification do not replace startup proof.
The [GHB qualification failure](../research/review-20261003/gradient-hop-pilot-20261005.md)
exposed another producer seam: JAX feasibility outputs can become read-only NumPy
views. Copy public outputs before in-place mask updates. Analytic writable-array
fixtures missed this; the regression now preserves the real read-only contract.
No full GHB science ran, so the failure does not estimate optimizer quality.
The [F5 pilot](../research/review-20261003/fifth-lane.md) completed its600-second
ten-source qualification with8 improving feasible children and4 verified native
continuations, then failed validation before any full science arm. Empty archive
losses use typed infinity records; compare their retained numeric arrays and
verify the encoding. Test the real empty-state producer, not only finite archive
fixtures. Replay validators in their isolated frozen repository: dependencies
inside a participant ZIP need not exist in the validator's repository closure.
The [fresh repaired F5 qualification](../research/review-20261003/fifth-lane-relaunch-20261004.md)
now passes its own frozen validator and isolated local replay:100 direct trials,
8 feasible insertions and4 verified age-one updates. Its
[three complete four-hour runs](../research/review-20261003/fifth-lane-results-20261004.md)
also reproduce under the own frozen validator. Each records8 new
parent-improving insertions,0 archive clones and4 verified continuations.
F5 loses to all three matching historical W1L1/W1L2 anchors. Its separate
full ten-source H10 endpoint0.3310533034 has no matching baseline and improved
until52.990seconds before horizon. Mechanism execution and local parent
improvement do not imply endpoint benefit. Keep selected matched contexts and
H10 separate; none establishes population ranking or component causality.
All own jobs are terminal and raw/source/runtime/driver/accounting retained;
validation and retention require no additional Objective evaluations.

The [new physical block basin search](../research/review-20261003/block-basin-overnight.md)
tests a separately designed value-only loop. Component-coupled polling, independent
step adaptation and incumbent-protected donor renewal are hypotheses motivated by
recorded mechanism gaps and seed/topology variation. Two deliberately selected
historical cases provide contextual comparisons, not fresh-population evidence.
Do not describe local tests, runtime qualification or a mechanism gate as endpoint
superiority. The same complete horizons and preserved public/raw/source contracts apply.

The [PBS qualification](../research/review-20261003/block-basin-overnight.md)
replays64 measured proposal/selection/radius transitions and actual child
continuation on one600-second context. Its1861 accepted merit improvements
include the feasible-first constraint policy; do not label them distinct feasible
endpoint gains. Donor renewal was not exercised. This qualifies the recorded
mechanism, not the four-hour endpoint performance or every policy component.
The [two full PBS cases](../research/review-20261003/block-basin-results-20261005.md)
lose to all three matched historical W2L3/W2L4 anchors despite32267/27302 accepted
merit moves and exactly replayed continuation. Acceptance counts do not measure
final endpoint advantage. Donor renewal remains unexercised in qualification and
both full runs. Best points arrived0.898/10.261seconds before horizon; preserve
full horizons. These selected contexts do not establish population ranking or
identify individual policy component effects. Own scientific/terminal closure,
runtime and exact accounting reproduce locally without new Objective calls;
29698GPU seconds closes this pilot within its independent36240-second cap.

The [complete W3 panel and retained closure](../research/review-20261003/wave3-results.md)
favor SGR on the four-topology initial mean, while NP wins two initial cases.
Both repeat pairs favor SGR. Averaging initial/repeat seeds within topology still
favors N on W3L1, but favors SGR on W3L2 and their equal-topology two-seed mean.
W1 repeats favored SGR; W2 repeats favored N; W3 repeats favor SGR. Keep initial
panels, repeat-only pairs and complete two-seed subsets separate. NP has no repeat.
These small panels do not establish population ranking or component causality.
All 18 completed W1–W3 SGR science arms accepted zero proposals. Several W3 arms
executed physical trials, including four on W3L4. Trial execution and proposal
acceptance must stay separate; neither count explains endpoint differences.
Late improvements support preserving full horizons. W3 scientific/terminal closure
and its successor gate reproduce locally with zero Objective calls; 239036 GPU
seconds closes W3. W4 own infrastructure and all five method qualifications now reproduce exactly.
The first full W4L1 initial panel exactly replays locally and favors N. Its best
point arrived 0.764046 seconds before the horizon; preserve full horizons.
The complete L1 repeat pair exactly replays: N 0.16240131661957008 beats
SGR 0.1671699578500521. Its two-seed comparison also favors N; the second
repeat pair remains incomplete.
[Retained W4 repeat pair](../research/review-20261003/auth-restored-results-20261006.md).

Read the [catalog](../../research_artifact/catalog/README.md) by question. Update
this guide after decision-changing evidence; replace superseded advice and leave
chronology in linked reports. Delegate experts concrete questions and raw receipts,
reconcile disagreements, and end reviews with a decision or bounded uncertainty.
