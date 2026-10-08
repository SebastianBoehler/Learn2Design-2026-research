# Research approach

Revised October 8, 2026. `STATUS.md` holds current operational state and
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

Before compute, state the bottleneck, plausible alternatives, complete policy,
charged work, comparator, panel, horizon and outcome that changes the next decision.
Keep mechanics admission separate from the full-budget performance question.
Architectural comparisons may change several components; attributing a gain to one
component requires a suitable intervention, not just a plausible explanation.

**S is submission 213**, identified by `submissions/history/submission-213.json`.
The current submitted artifact is N (449, the regular-module rebuild of 366), identified by
`submissions/current/manifest.json`; method letters retain their original campaign identity.
Qualify reused method letters by campaign/source. For a replacement decision,
compare the complete candidate with S and any stronger complete reference relevant
to the claim. Reproduce strong external baselines early, with attribution.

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
  insufficient evidence to stop. Forecast provenance and continuation accuracy
  are separate from untested restart, method-switch or branch-allocation value.

The donor corpus contains repeated topologies and optimized endpoints, not labels
for unchosen actions. Complete observed histories can label unchanged-policy
future gain, with source cohorts and topology-group validation kept explicit.
Intervention values require supported action outcomes or controlled branches;
forecasts alone do not label an unchosen restart or switch. See the
[October 1 independent review](../research/final-round-20261001/optimization.md).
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
