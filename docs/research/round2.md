# Round 2: evidence, priorities, and execution

> Historical September 2026 plan. Its dates, budgets, running states and next
> actions are superseded. Start at [current status](../../STATUS.md) and the
> [current research guide](../agents/research-approach.md). Short-run campaign
> decisions below do not reject algorithm families at the four-hour horizon.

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


LATEST DECISION, September8 21:05 CEST: [Originality constraint](2026-09-08-originality-boundary.md) supersedes every native fallback, copied-candidate nomination, public-package preparation and automatic geometry384 follow-up below. These public-derived methods are research-only. Existing jobs continue; the09:00 review stays. The unsubmitted384 extension is deferred, and13:15 is no longer its automatic finish estimate. Thursday20:00 remains a delivery target, but no eligible own candidate at reference performance has yet been validated. Earlier readiness reasoning based on adopting the public recipe is superseded.

Travel deadline update: [Thursday delivery plan](2026-09-08-travel-deadline-plan.md) now requires candidate freeze WednesdaySeptember9 15:00 and a reviewed submission package ThursdaySeptember10 20:00. The prior Saturday packaging target is superseded.

Updated September 8, 2026 evening. This is the current research plan. It supersedes the
unlaunched budget envelope in `exp082_first_pair_and_continuation_2026-09-04.md`
and older next-step recommendations, not their measured evidence or frozen runs.

Current review and schedule: [September8 evening decision](2026-09-08-evening-review-and-night-plan.md).
Older timetable and proposal files below are historical. EXP101 native-versus-
geometry pairs377/379 are running as jobs2860586/2860590; EXP104 fresh geometry383
is running as2860593. Native383/384 successors2860595/2860597 are dependency-queued
through roughly09:00 September9. The user chose three lanes under high cluster
load, returning to two after the single temporary four-hour run. No fourth lane.
The short donor-structure EXP103 is prepared but unrun. See STATUS.md and exact
deployment pointers for source, probes, accounting and current progress.

Native rank4 reproduction is the working baseline to beat. Both contemporary
geometry deltas must be negative with mean<=-0.02; fresh383 must also win with
full-screen/base/runtime compatibility before one unchanged384 morning arm may
be frozen. Both fresh wins and mean<=-0.02 are required for nomination. Otherwise
retain native and close this intervention. No leaderboard-rank claim or submission
mutation follows from development scores. Protect40h untouched confirmation and
September9 15:00freeze. The old22:30wait is superseded by the completed early review.

## September 8 sparse third-lane follow-up authorization

The user explicitly extended third-lane permission to a single or very few sparse
follow-ups, roughly30–60minutes each. This is not a permanent third GPU lane.
EXP100 uses a5min smoke plus25min science cap, including setup/evaluation. It
checks a measured scaling weakness in EXP099 with a controlled2x2 comparison
and broader topology coverage. No automatic EXP100 successor; retain the final
confirmation reserve and evening review. See lab/surrogate_followup/preregistration.md.

## September 8 temporary third-lane exception

The user explicitly authorized a short third GPU lane for the small-model pilot.
EXP099 has a5min smoke plus55min science maximum, including setup/training/evaluation,
with no automatic third-lane successors. Existing two EXP098 jobs stay frozen.
The clarified objective is a physics-informed search strategy across unfamiliar
landscapes; this pilot tests physical input features on a held-out topology, not
an already-trained general optimizer. See lab/surrogate_pilot/preregistration.md.

## September 6 night: concrete coverage beyond 09:00

User requested both lanes have scheduled experiments through at least09:00CEST
September7, possibly longer. EXP093 freezes fresh development topologies379/380,
all three unchanged reference methods, four scored hours each.379 follows current
job2851456;380 follows2852860. Each chain uses a5min infrastructure smoke afterany
its predecessor, then a13h science allocation afterok its smoke. Scheduler
readback verifies dependency before release; at most two GPUs can be allocated.
These are independent reference replications, not final confirmation topologies.
See `lab/public_reference/preregistration.md` and `run_data/exp093/latest-*.json`
for exact submissions. Expected chains extend into September7 afternoon; queue
availability and failures can introduce gaps. Heartbeat remains30minutes.

## September 6 evening: sustained two-GPU authorization

The user now requests both GPU lanes remain productive until the Round2
deadline, including starting the free second GPU immediately. This supersedes
the earlier one-GPU default, two-hour second-lane limit and per-successor
approval wording below. It authorizes bounded, evidence-driven successors on
Galvani gfh527/gehler with at most two concurrently allocated GPUs. Dependency-blocked successors
may be queued as two serial chains.
Freeze and validate every campaign before submission; reconcile exact jobs
before filling a slot. Keep current job caps and deployed bytes unchanged.
Preserve failed evidence and use new identities for corrected replacements.

First fill: repeat topology377's rank4/control/rank14 four-hour matrix with the
corrected native recovered-warmup gate. The original had zero scored evaluations.
Finish the two-topology reference comparison, then spend the available lanes on
fresh matched comparisons that resolve the leading uncertainty. Do not tune on
final confirmation topologies. Candidate freeze remains September9 18:00 CEST;
protect40 science GPU-hours for five untouched pairs and review-ready packaging
by September12 noon. Stop new jobs that cannot finish with validation time before
the September13 13:59 CEST deadline; recheck its official value. No upload or
submission replacement is authorized. Scheduled monitoring may launch qualified
successors within this envelope without asking again.

## September 6 priority correction: public-method reproduction first

User requested a stronger external baseline before further local variations.
We have not reproduced the complete rank-4-associated portfolio or the exact
rank-14-associated restart recipe at four-hour duration. EXP075/085 population
screens, EXP072 restart variants, and EXP088/089 archive branching do not fill
that gap. Compute limits contributed, but experimental prioritization also did.

After the already authorized EXP082/089 finish, prioritize preparing a pinned
public-recipe comparison over launching the prepared EXP087 population sweep.
Keep EXP087 frozen and unlaunched. Proposed first diagnostic: rank4-associated
public recipe, rank14-associated public recipe, and exact submission48 on the
same two fresh development topologies, four scored hours per arm (24 science
GPU-hours, sequential one-GPU allocation). This is a planning estimate, not a
frozen preregistration or launch authorization. Audit exact entry points, dataset
assets, evaluator APIs and clock compliance before freezing source or seeds.
Preserve native initialization/restart/selection semantics; document necessary
compatibility changes and attribution. Do not silently replace their method
with our Adam/reset implementation or shrink its population for convenience.

Compare full curves and paired minima on matched hardware. A100 results are a
local public-topology comparison, not reproduction of hidden H100 scores.
A valid two-topology screen selects a reference for further validation; it does
not establish top-ten performance. Reserve the existing untouched confirmation
window. Only after a strong reference is established, test one proposed change
against it. Running campaigns remain unchanged and no new GPU job is authorized.

## Target and deadline

The live [phase page](https://submit.learn2design2026.com/competitions/4/#/phases-tab)
was verified September 4 at 21:32 CEST: **Round 2 ends September 13 at 13:59 CEST**.
The target is top ten, with near-zero feasible mean as the stretch objective.
Round 1's tenth-place score was `0.365211`, our score `0.885837`, and the leader
`0.019674`. Those imply reference gaps of `0.520626` and `0.866163`, respectively.
Round 2 has different hidden topologies and competitors may improve; neither
number predicts its cutoff. Zero is a sensitivity reference, not an error floor.

On September 5 the user superseded the 104 additional GPU-hour ceiling:
**the governing budget is the time remaining until Round 2 submission**.
ML Cloud experiments may exceed that former cumulative allowance. The user's
later September5 clarification sets **one GPU as the default**. A second GPU
may overlap only for short jobs capped at **two hours including setup**, with a
known end time. Do not chain short jobs into sustained second-GPU usage. Longer
experiments run sequentially; no week-long or multi-GPU reservations. Preserve
the final confirmation and submission-preparation windows. Existing deployed
job limits stay frozen.
Choose additional experiments by expected information and completion time,
including queue, setup, analysis and validation; do not spend time merely because
compute is available. `lab/round2.json` records work estimates, not a spending cap.
`lab/round2_usage.json` retains resource accounting and historical reservations.

## What the campaign taught us

Read the raw evidence for a numerical claim. The catalog and these conclusions
route that read; they do not replace it.

| Stage | Finding | Consequence now |
|---|---|---|
| Initial search and EXP-018–024 | Restarts, projected/boundary methods and perturbed walkers did not reliably beat the gradient path; throughput work alone did not solve basin quality. | Preserve gradient refinement and score feasibility independently. Infeasible intermediate points need not terminate a trajectory. |
| EXP-025–040 | Restoration, noise, semantic initialization, pools and curvature produced isolated successes with weak transfer or causal attribution. Short outcomes changed at longer horizons. | A branch earns more compute by answering a new causal question, not by getting another attractive minimum. |
| EXP-041–051 | Reset timing was nonmonotonic. Archive restoration mattered. EXP-051's ten paired 20-minute topologies favored archive20/60: mean delta `-0.915723`, median `-0.148931`, six wins. | Retain the exact submission as a control. Its improvement was partly large rescues, not uniform superiority. |
| EXP-052–055 | Shared-state tests exposed dependence on prefix and action; a selector was not established. | Separate parameter reanchor, optimizer reset, timing, and fresh restart. Preserve shared-fork evidence. |
| EXP-056–062 | Endpoint prediction did not establish downstream performance. EXP-062 won two of five with mean delta `-0.236713` but worst harm `+3.361586`. | Do not deploy the static prior uniformly. Test a diverse shortlist against an equally funded random shortlist if offline compatibility works. |
| EXP-063–067 | Five topology labels gave two rescue wins, two archive wins, one tie. The cosine separator is posthoc. | Freeze and prospectively test it. Five labels cannot support the guide's learned controller claim. |
| EXP-068–069S | Action grammar/model code exists, but schedule/accounting failures prevented a valid campaign. | Do not import the complete trajectory model into the deadline path. Establish one reliable action and one decision first. |
| EXP-070–074R | Transport failures lost comparisons; parallel evaluation increased throughput, but partial pairs cannot establish effects. | Detached execution and durable failure retrieval stay. Reconnect to exact jobs rather than relaunch. |
| EXP-075–076R | Parallel-8 and public NAAdam both had repeat sign reversals; reset-NAAdam harmed both primary states. | Keep these exact implementations stopped. Diagnose equal-evaluation divergence; do not blame GPU UUIDs or randomness without evidence. |
| EXP-080 | Two reused rescue-winning topologies reproduced the short-horizon ordering without needing retained Adam state. | Horizon matters; this is a mechanism replay, not fresh-topology validation. |
| EXP-081–082 | ML Cloud execution/retrieval works. Repeat variation remains large. EXP-082 has one verified favorable short pair and is still running. | Finish its frozen stages, then judge the four-hour rows. Do not promote its first pair. |

Evidence reviewed includes the full retrospective and paired-gate tables,
frozen raw gates for EXP-051/062/065/075/076R, EXP-080/081 terminal records,
the current EXP-082 raw pair, and representative current optimizer, feature,
trajectory-model, analysis, snapshot and Slurm modules. This is a campaign-wide
review, not a claim that every one of the repository's source lines was audited.

The earlier August 17 retrospective's restrictions on pre-clock public-context
access were superseded by the current official contract: documented context,
sampling and Objective warmup are allowed before logging; result-producing
evaluation is not. Likewise, its leaderboard forecasts predate the actual Round 1
result. Historical recommendations must carry their date when reused.

## What stronger public entries do differently

The public [rank-4-associated implementation](https://github.com/Imbernoulli/Learn2Design-2026/blob/main/submission/parallel_adam_submission.py)
uses corpus-transplanted starts, screening and multi-chain selection. The
[rank-14-associated implementation](https://github.com/YesterdaysLemon/learn2design/blob/main/submission/submission.py)
uses different learning rates and per-member stagnation restarts. Their public
source was checked again; it is not a checksum-verified copy of the evaluated ZIP.
Do not infer the leader's algorithm from evaluation counts.

We tested homogeneous chains and static priors, not the complete first strategy.
Our EXP-072 restart screen also used different learning rates/timing semantics
from the published per-member recipe and was not four-hour confirmation.
This leaves a concrete gap: **quality and diversity of basin proposals, followed
by enough refinement time and selective budget allocation**. It does not justify
copying every feature, using private evaluator internals, or assuming a win.

The best near-term portfolio is conditional: a retained exploit trajectory plus
one independently useful proposer/refiner mechanism. EXP-082 tests refinement;
the corpus lane tests proposal quality. Combine them only if their contributions
justify the clock they consume. Two individually positive deltas do not prove
their combination is additive.

## User-requested parallel revisit — September 5

The deadline budget now includes a prospective longer parallel test; see
`parallel_long_revisit.md` for the public-code refresh and exact proposed scope.
The old EXP-075 result remains rejected under its historical gate. New work asks
whether4/8 chains improve at the true four-hour horizon, after a bounded runtime
profile. Estimated additional science25.67 GPU-hours; freeze sources/seeds and
fit queue/execution/analysis before candidate freeze. Current jobs are unchanged.

## Deadline allocation

| Window, CEST | Work | New science GPU-hours |
|---|---|---:|
| Sep 4–6 | Finish existing EXP-082; local review, protocol and source work | Existing allocation |
| Sep 5–6 | Conditional first-divergence numerical diagnostic | 2 |
| Sep 5–7 | One four-hour archive20/60 versus archive20/40/60/80 pair | 8 |
| Sep 5–8 | Offline corpus compatibility first, then matched basin screen | 12 |
| Sep 6–8 | Twenty training plus eight held-out action-label topology groups | 14 |
| Sep 9, 18:00 | Freeze one candidate and its submission requirements | 0 |
| Sep 9–11 | Five untouched topology pairs, four hours per arm | 40 |
| Sep 10–11 | One four-hour hardware-transfer pair if official-class access is available | 8 |
| Sep 12, 12:00 | Review-ready ZIP, exact identity, evidence and recommendation | 0 |
| All stages | Setup, warmup, failed allocations and contingency reserve | 20 |
| **Initial work estimate** | **84 science + 20 overhead; expandable within deadline** | **104** |

Dates are target windows, not scheduler reservations. At most one new GPU may run
while EXP-082 occupies the other slot. Freeze each exact matrix, source, resource
request and stop rule before launch. Unused hours remain unused or move to the
confirmation reserve with an explicit local plan revision; no silent overrun.
Do not spend the confirmation reserve on another screen. If a lane cannot be
implemented and tested in its window, defer it rather than steal the final check.

- **Repeat diagnostic:** EXP-081 already diverges at evaluations 4 and 7
  against repeat 0, before its first 60-second reset. Differences exceed `1e-6`
  at evaluations 14 and 16. Equal-count endpoint variation is already established;
  do not spend compute reproducing that conclusion. Conditionally instrument the
  first 32 evaluations with parameter and gradient fingerprints to locate the
  numerical origin. The cause is not yet established. A repeat is not a new topology.
  Hash-verified trace excerpts: `docs/research/exp081_first_divergence.json`.
- **Reset diagnostic:** one pair answers whether the mechanism merits further
  attention, not whether a mean improves. More reset ablations are lower priority
  than the final paired test. This reduces the previous 48-hour reset allocation.
- **Basin screen:** four topology groups with three one-hour arms each:
  submission 48, random-diverse shortlist and corpus-diverse shortlist.
  Implementation specification: `docs/research/basin_screen.md`; exact protocol
  and seeds remain to be frozen before launch; the current screen uses twelve science hours. Start with corpus
  coverage/lineage/role compatibility without Objective evaluations. Preserve
  diversity in parameter space; mere topology distance is not basin diversity.
  Offline metadata audit September 4: 29,650 entries / 12,437 topology strings;
  823 stored negative-loss entries span 37 topology strings. Three recorded
  parent families contain 746 entries (509/133/104); 77 are other roots.
  The fourth distinct direct-parent value is blank, not another family.
  All referenced parents exist, and the recorded ancestry has no cycles.
  Use lineage-aware grouping; revalidate feasibility with the current evaluator.
  Metadata fingerprint and counts: `run_data/round2/corpus_coverage.json`.
  The zero-evaluation donor-contract check runs locally via
  `run_data/round2/check_corpus_contract.py`; inspect `corpus_contract.log`
  and require completed `corpus_contract.json` before choosing donor examples.
  The completed dimension check matches all 823 entries; 807 have strict bound
  violations. In the largest group (509 entries), maximum excess is only
  `1.083e-12` of parameter range. Do not reject these as gross incompatibility.
  The full 37-topology check is complete: every violation is at most
  `1.116e-12` of its parameter range. Evidence: `corpus_contract_magnitudes.json`.
  Future protocol: allow only explicit projection within `2e-12` of normalized
  bounds, reject larger violations, record corrections, and evaluate feasibility
  under the current evaluator. This is input compatibility, not a loss replay.
- **Meta lane:** six-minute common prefix plus two twelve-minute action tails
  uses thirty minutes per topology, fourteen hours for twenty-eight groups.
  This differs from the older guide horizon and requires its own protocol.
  First test the unchanged EXP-067 rule. Train a one-feature threshold only if
  twenty training groups and at least five wins per action exist. Keep the eight
  test groups sealed until model selection and freeze; nested topology-grouped
  validation stays inside training. No neural trajectory generator for Round 2.

## Decision rules for this research loop

The inner loop optimizes parameters on a single topology. Meta-learning learns
an action rule across topologies. The agent's autoresearch loop changes code or
protocols between completed experiments. These are three different loops; a
more elaborate agent prompt is not itself a learned optimizer.

For each new experiment, store one hypothesis, the exact changed mechanism,
control, independent topology groups, optimizer seeds, scored budget, compatible
runtime fields, expected files and decision rule. Keep full scientific provenance
for that input set, not a hash of unrelated docs or the entire checkout.

For short screens, use paired mean/median, topology-level signs, worst harm and
mechanism contribution. A sign reversal prompts uncertainty analysis; it is not
proof that all variants in the wider family fail. Frozen historical decisions
stay unchanged. Any new test must identify what it changes and why.

At the September 9 selection point, prefer a candidate with an actual four-hour
advantage. Short-screen winners alone remain high-risk candidates. Do not combine
untested mechanisms to manufacture a stronger-looking submission.

The five-pair final confirmation uses one frozen candidate and new topology seeds.
Predeclare: all rows valid; negative paired mean and median; at least three of
five topology wins; no harm above `+0.75`; report every pair and leave-one-topology-
out mean. A leave-one-out sign change makes the result inconclusive rather than
permission to drop that topology. These are practical selection criteria, not a
statistical guarantee of top ten. If it fails, retain submission 48 or another
already validated artifact; do not tune on the same confirmation set.

A100 results are development evidence. Use the hardware reserve for official
H100-class transfer only after verifying available access and freezing that
campaign's identity. If unavailable, explicitly report the remaining transfer
uncertainty. Top-ten or near-zero claims require the official hidden evaluation.

## Lean repository and context discipline

Start a resumed session with `make context`, then `STATUS.md` and this plan.
Read the exact raw evidence and implementation relevant to the next decision.
The frozen submission manifest is the control identity; the experiment catalog
routes completed decisions; snapshot manifests describe their historical cutoff.
Do not force all of them to pretend they share the newest cutoff.

`make audit` validates tests and frozen artifacts. `make refresh` explicitly
regenerates graphs, offline reports and the technical PDF. Run focused tests
while changing a module; use the full audit at coherent checkpoints. A routine
change does not need a new report, model abstraction or parameter knob.

Keep the existing Slurm controller and detached observer. New experiments should
reuse their launch/recover/fetch interface. Do not refactor 18,000 lines of frozen
experiment code for cosmetic uniformity; remove duplication where a new caller
actually needs a shared implementation. Retain historical failures as evidence.

After each result, update only: raw validation, the experiment decision, current
status, and the next workstream in `lab/round2.json`. Preserve rejected ideas and
their falsifier. On a context reset, use those files and the exact job ledger;
never restart a job because the agent forgot it.

Keep: feasible archive, official clock, exact input/source identity, separate
seeds, topology-disjoint evaluation, bounded resource ownership and durable
results. Remove as research blockers: dirty unrelated files, descriptive runtime
fingerprint differences, historical snapshot lag, rebuilding PDFs on every check,
stale per-stage approval language when current authorization already covers it.
Final Codabench upload still needs explicit authorization after the ZIP and
evidence are ready. The present request authorizes preparation and bounded
research, not changing the current competition submission.
