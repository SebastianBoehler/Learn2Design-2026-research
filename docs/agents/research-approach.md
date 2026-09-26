# Research approach

Current reasoning guide, updated September 26, 2026. `STATUS.md` contains current
operational facts; frozen raw records establish what actually ran. This guide
supersedes historical recommendations, not their measurements or gate receipts.

## Optimize the complete decision problem

The target is best physically feasible loss after **14,400 scored seconds**,
then mean performance on unseen topologies. Search includes proposals,
coordinates, local updates, optimizer memory, population management, allocation
and implementation cost. The method is free to be redesigned from first
principles; neither Adam nor the latest architecture is mandatory.

Use the [contract/design-space map](../research/2026-09-22-contract-design-space.md)
to distinguish official limits from our own experiment choices. Public-context
initialization, pretrained models, custom coordinates/penalties and timed public
JAX loops are available within their documented contracts. Do not promote a
conservative implementation choice into a competition prohibition.

Ask: from this state, with this much time left, which action is likely to improve
the final result? Raw starting loss, surrogate fit, throughput, short progress and
an attractive mathematical analogy are diagnostics, not the objective.

Use first-principles physics, mathematics, ML and systems reasoning together.
Check the actual public interface and observed bottleneck before importing an
algorithm from another field. State assumptions and what would falsify them.

## Evidence horizons: short screens do not reject four-hour ideas

User clarification September 22: ideas tried only for 10–45 minutes must not be
labeled tested/rejected **at the competition horizon**. Their four-hour
performance remains untested. The same principle applies to any truncated run.

| Evidence | Legitimate conclusion |
|---|---|
| Local test / zero-evaluation probe | Implementation or infrastructure behavior only |
| Short scoring run | Activation, feasibility, runtime and performance at its recorded cutoff |
| Interrupted four-hour attempt | Observed prefix and failure; no complete four-hour comparison |
| Complete valid four-hour pair | Whole-policy effect on that case/runtime/configuration |
| Repeated, untouched full-budget panel | Broader evidence at the scope actually tested |

Keep every historical outcome and frozen gate. A gate stopping its campaign did
not permanently disqualify a family. Reopen ideas excluded solely by short-loss
screens without requiring a cosmetic algorithm change to justify reconsideration.
Do not automatically rerun broken code: fix and verify the diagnosed defect first.
Nor should a known full-budget loss be relabeled short or erased.

In new summaries always name **candidate horizon**, cases, comparator and validity.
A campaign containing four-hour *reference* runs may still have only a short
candidate test (EXP121 selection is such a case). If the executed horizon cannot
be verified, say unknown rather than treating the idea as exhausted.

Short runs remain useful for detecting defects and measuring cost. Early loss
alone cannot settle advancement/rejection for four-hour performance; any proposed
triage rule must account for known rank reversals. An intended four-hour policy
must retain its nominal schedule during a diagnostic prefix. Previously stopped
jobs remain stopped; a new full-budget test needs a newly approved schedule.

Evidence: fixed423 is behind at one hour and strongly ahead at four; BASIN424
leads early and loses at four. See the complete curves linked from `STATUS.md`.
This does not imply every slow starter will win or every experiment deserves a run.
The [September23 complete scalar curves](../research/2026-09-23-overnight-curve-analysis.md)
place fixed423's final crossover at74.8minutes and RELAX424's loss of its lead at102.5.
All four new overnight policies lose native on both reused cases at four hours.
MATURE's hour-long protection activated without benefit; SPG's low trial acceptance
identifies a step/acceptance question, not a physical diagnosis. Full local raw
replay remains pending. New algorithms must discriminate a different hypothesis
or a supported correction rather than treating activation as effectiveness.
The [first flight result](../research/2026-09-23-flight-afternoon-results.md) adds
a stronger late-recovery example: COUPLING423 is at1.375526 after two hours but
finishes0.162523, beating native0.356683. JOINT423 finishes0.106787; fixed remains
best at-0.206510. These are single reused-case policy effects, not submission
replacement evidence. A two-hour loss screen would misclassify COUPLING here.
The [completed two-case flight panel](../research/2026-09-23-flight-evening-results.md)
shows the complementary breadth risk: JOINT's 423 win is offset by a 0.254729
harm versus native on 424, leaving its mean slightly worse than native.
COUPLING improves the two-case mean by 0.081348 but harms 424 by 0.031464;
fixed retains the best mean with its own 424 harm. A strong complete result on
one case cannot substitute for a broader panel or the submission comparator.
The first matched [425 controls](../research/evidence/2026-09-23-flight-425-controls.json)
show fixed proposals finishing 0.033458 below submission 213 and 0.218138
below native after four hours on one new case. This strengthens fixed proposals
as a candidate for the prospective broader panel; it does not settle its
cross-topology mean, worst-case harm or official H100 transfer.
The subsequent [complete 425/426 panel](../research/2026-09-24-flight-final-results.md)
resolves that tentative signal negatively for this pair: fixed loses 426 to
submission 213 by 0.121760 and its two-case mean is 0.044151 worse. DE,
COUPLING and JOINT also lose both new cases to the submitted policy. Keep the
425 win visible as a real case-specific result while requiring wider evidence
before policy replacement; do not automatically reject all proposal families.
The full [September 24 retention receipt](../research/evidence/2026-09-24-full-retention.json)
also separates exact file/array/Objective-curve validation from platform-exact
transition replay: all 29 newly retained science/pilot arms pass the former;
candidate transition equality can diverge at one ULP on macOS even when the
same source passed replay on Galvani. Preserve both outcomes explicitly.
The [September 24 specialist reviews](../research/2026-09-24-next-mathematics.md)
and [Q development preregistration](../../lab/quota_dev/preregistration.md)
turn this panel into a development test of origin-stratified fixed-proposal
admission against previously measured controls. On 425/426, the
fixed policy admitted zero original-screen starts; on 426 it chose all 16 from
one proposal island. The strong 423 fixed result also chose one island, so
concentration is a candidate bottleneck, not an established cause. The user
cancelled the fresh Q/S/U schedule before its science arms began to first test
Q at full horizon on known423/425/426 controls. This is development evidence;
427/428 remain untouched for a later generalization gate. No hidden-topology
rank follows from the reused-case panel.
The [complete Q development results](../research/2026-09-24-q-development-results.md)
now show that its validated origin-stratified quota improves native on 423/425
but loses to the best retained full-budget control on all three measured cases.
Do not promote Q on this panel. Preserve its activation as mechanism evidence;
test a different proposal allocation or continuation mechanism against the
strongest control rather than treating a native-only gain as frontier progress.
Q and U acquired array-identical screen/proposal sets; only 2–3 of U's 16
selected starts survived Q's final admission on each case. All U starts were
still in Q's retained pool, so the quota chose different final starts rather
than missing proposal information. Q's four native starts were only a subset
of N's 16, and Q425's slight two-hour lead over U became a four-hour loss.
Origin breadth at admission is therefore a costed hypothesis, not a free
robustness guarantee; early continuation value is informative but still not
the competition horizon.
The subsequent [complete 426 second wave](../research/2026-09-24-second-wave-results.md)
shows PORTFOLIO narrowly beating native by 0.005108 only after 3h41m. Its
winning proposal-partition chain descended from a later public-donor restart,
not demonstrably from its original fixed proposal. REFINE's early continuation
reordered admissions but did not beat native or submission 213; DRIVE's accepted
physical profiles did not improve the whole policy. Keep mechanism activation,
lineage attribution and four-hour endpoint separate, and do not extrapolate
one known-topology advantage to the hidden ten-topology mean.
The [September 24 independent raw review](../research/2026-09-24-overnight-wave-review.md)
reconciled 39 endpoints and the second-wave hashes. P's narrow 426 win arrived
through a later donor restart and is not evidence that its initial fixed
proposal was itself the winning source. Retaining survivor moments has a
measurable one-step geometry effect, but EXP113 supplies a contrary full-budget
precedent in a different policy. Preserve both facts until the registered
P/M/T full-horizon panel on known426/425/423 resolves their interaction.
The [exact-seed P426 full repeat](../research/2026-09-25-overnight-wave-426-repeat.md)
then finished 0.405114 versus the prior 0.154376 despite identical acquisition,
admitted starts, seeds and algorithm fork. The gradient first differed only at
roughly 1e−13, but the loss trajectory diverged by step 2 and later donor
decisions changed. Treat tiny one-run margins as fragile until replication;
do not attribute this spread solely to GPU noise, telemetry or wall-clock
timing without a controlled contrast. The frozen remaining panel subsequently
completed.
The [completed nine-arm overnight panel](../research/2026-09-25-overnight-wave-results.md)
then found P/M/T three-case means .155080/.089729/.345452 versus fixed U
.055025. P's 423 win does not offset 425/426 harm. M425's lead predates its
first memory-retention event, though retained states verify the later local
smoothing; T's early time advantage does not ensure a four-hour win. The
[mathematics audit](../research/2026-09-25-next-mathematics.md) traced paired
P/M initial coordinate drift almost entirely to the optimizer's continuous
wall-clock learning-rate schedule. Treat elapsed time as part of the policy's
state and control it in future comparisons; do not infer that this first
perturbation alone explains endpoint differences.
The complete [NEXT-WAVE-001 panel](../../STATUS.md#active-next-development-wave)
and [independent reviews](../research/2026-09-25-followup-mathematics.md)
separate mechanism activation from endpoint benefit. C's first update follows
its registered update-index cooling exactly, but C426 finished .405152 versus
contemporary P .375429 and retained N .159484; C425 .174532 still lost to U425
−.032796. C also changed its starting step size, so the complete C/P contrast
does not isolate timing as an endpoint cause. U426 repeated at .277578 versus
its prior .404380, still behind N; continue to measure repeat variability.
L425 executed Lookahead and R425 produced 16 feasible near-parent routing
children, yet their endpoints .410890/.181265 both lost to U425. R's narrow
.004077 lead over historical N425 lacks a contemporary parent and does not
identify the routing child as the final winning cause. See the
[ML](../research/2026-09-25-followup-ml.md),
[physics](../research/2026-09-25-followup-physics.md), and
[systems](../research/2026-09-25-followup-systems.md) reviews. The richer aux
frames establish sampled power margins and feasible winners, but frames
triggered by incumbent improvements are outcome-selected; analyze them apart
from regular cadence frames. Current nested timing counters do not isolate aux
overhead, GPU time or the cause of endpoint spread. Record narrow future-only
timers without adding simulator calls.
The [September 26 first read](../research/2026-09-26-followup-first-read.md)
finds that H/F mechanisms activated but missed their strongest-reference gates;
U427 lost to N427. Require repeatable complete-policy gains before promotion.

## Compare fairly and preserve generalization

- Reproduce the strongest complete reference, compare to the current submission,
  and retain a strong alternative such as fixed+Adam where relevant. Beating a
  weak comparator is not evidence of frontier progress.
- Reused topologies with verified controls are efficient development anchors.
  Match base, separate topology/optimizer seeds, runtime, horizon and source.
  Repeats matter when small deltas or numerical variability affect the decision.
- Repeatedly inspecting a public case adapts the human research policy to it,
  even without training model weights. More inspected cases widen development
  coverage but do not become fresh confirmation; freeze candidates before
  drawing on an untouched topology group.
- Equal seeds do not guarantee equal floating-point trajectories. Quantify
  discrepancies relative to update scale; do not infer endpoint cause from byte
  inequality, tiny sign flips or evaluation counts alone.
- Reserve untouched topology groups before model/algorithm selection. Keep donor
  retrieval, preprocessing, training and validation group-disjoint, including
  known equivalent topologies and lineage links. Many correlated steps are not
  many independent tasks. When graph-equivalence closure is unavailable, state that
  explicitly and limit the claim to verified exact-topology/declared-lineage
  exclusion; do not silently call that graph-disjoint confirmation.
- Report per-case effects, equal-case means, worst harm and uncertainty. A large
  win can coexist with a failed harm gate. Do not pool different panels/horizons
  into a confirmation mean or turn two-case development into a rank forecast.
- Loss can be negative. Prefer absolute paired deltas over percent reductions
  across zero. A useful early curve and final endpoint answer different questions.

## Separate architecture discovery from causal explanation

Complete alternative policies may change multiple components coherently. That
is a legitimate architecture comparison. A win establishes a policy effect;
a later matched ablation is needed to identify the responsible mechanism.

For each proposed design record:

1. Suspected bottleneck and evidence, including alternative explanations.
2. Complete legal search policy and cost within the same four-hour clock.
3. Predicted observable signature and a result that would change the next decision.
4. Comparator, cases, repeats, learning split and source/runtime identity.
5. Mechanism validation and full-budget performance evaluation separately.
6. The decisive later component or interaction contrast, if the policy is promising.

Do not assume separately attractive components add. Allocation, noise, learning
rates, coordinates and memory interact and compete for time. Reserve effort for
replication and broader testing as well as new architectures. Historical deferrals
are revisable planning choices, not a fixed menu of allowed ideas.

## Learn across tasks, validate exact online utility

Learned proposals should predict distributions of useful regions or downstream
refinement value, not average incompatible solutions or optimize predictor error
alone. An allocator needs real continuation/action outcomes; observational traces
do not reveal unchosen alternatives. Preserve uncertainty and delayed returns.

The public donor corpus has 29,650 rows but 12,437 exact topology strings; these
are not automatically independent or canonically distinct tasks. Its endpoint
records lack complete optimizer/action trajectories. See the
[dataset audit](../research/2026-09-21-learning-data-readiness.md).

The public Objective supplies exact gradients. A surrogate's advantage against
CPU finite differences does not demonstrate value against our batched evaluator.
Charge online compilation, acquisition, inference, extra derivatives, recording
and proposals. Measure useful work per scored second; padding fraction is not
GPU-time fraction. Public aux autodiff may permit extra diagnostics, but their
accuracy and cost need validation; do not invent access to optical field matrices.

## Operational and evidence discipline

Use only the supplied Objective and documented public context/lifecycle. Preserve
actual feasible logging; box bounds do not enforce optical power feasibility.
No instance scoring before logging, private simulator bypass, altered topology,
or submission mutation without its explicit authority.

Frozen source/raw identities override derived text. Mechanism replay verifies
execution, not improvement. Matching optimizer memory/age belongs to restored
parameters, unless an explicit reset is the intervention. Distinguish recovered
native warmup memory errors from scored failures using actual results and
`lab/public_reference/phases.py`.

Finish parallel edits and focused tests before freezing. Keep source fingerprints,
archive hashes and script hashes distinct. Observe exact resource identities only
within the requested campaign. Per-schedule authorization is not an indefinite
GPU cap or a permit to expand; dependencies can continue without a laptop.
Account allocations once, retain failures and raw hashes, and do not duplicate an
active transfer. Current job details live in `STATUS.md` and source-bound receipts.

## Literature access with parallel reviewers

Personas identify exact primary papers and the question each would resolve.
Brief each reviewer from current `STATUS.md`, the contracts and an exact raw
receipt, rather than inheriting a dated action prompt. Require every proposed
mechanism to name its measured horizon, competing explanation, predicted raw
signature, full-budget comparator and accessed paper version. Distinguish a
mechanics observation from an endpoint result in the final synthesis.
The coordinating agent retrieves requested full texts through the user's
university-authenticated in-app browser when needed, then shares locally retained
text and source provenance with reviewers. Browser authentication does not
transfer automatically to web search or sub-agents. Open primary manuscripts
remain useful; distinguish them from the publisher version and record whether
main text, methods or supplements were actually read.

During China travel the connection can be very slow and some publishers may be
unreachable. A timeout does not establish a paywall, missing entitlement or a
regional block. Bound retries, record unresolved requests and revisit when access
improves. Do not repeatedly ask for authentication merely because loading fails.
Keep licensed article bodies in ignored local storage; commit citations, access
metadata and original analysis, not full copyrighted texts. This browser-mediated
workflow remains the default for later literature reviews after travel.

## Keep the agent context current

The [ARA alignment review](../research/2026-09-26-ara-alignment.md) records
how the living workflow maps to agent-native research principles and which
claim-to-evidence links to strengthen prospectively; it does not prescribe a
new artifact schema.

Append current campaign state, exact source identity, protocol/report links,
lineage edges and local receipt paths to `research_artifact/catalog/current_campaigns.json`.
Run `make campaign-audit` after updating it and `make current-graph` to refresh
the combined historical/current view.

Default context should be compact: current state, contracts, this guide, and
question-relevant evidence. Dated handoffs, old persona proposals, expired budgets,
`stop_*_family` labels and the EXP-076 paper snapshot are historical material.
Read them to investigate a claim; do not inherit their actions as instructions.

Measured curves and raw trajectories are evidence. A projected/interpolated 3D
surface is not the true high-dimensional loss landscape. Keep illustrative
geometry labeled and never fabricate missing coordinates from loss histories.

After meaningful results, revise supported lessons rather than accumulating
contradictory notes. Preserve historical bytes and link the relevant record.
The previous 511-line guide and long STATUS chronology are hash-preserved under
[context snapshots](../../archive/context-20260922/README.md).
