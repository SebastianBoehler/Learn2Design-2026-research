# Research approach

Current reasoning guide, updated September 22, 2026. `STATUS.md` contains current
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

## Compare fairly and preserve generalization

- Reproduce the strongest complete reference, compare to the current submission,
  and retain a strong alternative such as fixed+Adam where relevant. Beating a
  weak comparator is not evidence of frontier progress.
- Reused topologies with verified controls are efficient development anchors.
  Match base, separate topology/optimizer seeds, runtime, horizon and source.
  Repeats matter when small deltas or numerical variability affect the decision.
- Equal seeds do not guarantee equal floating-point trajectories. Quantify
  discrepancies relative to update scale; do not infer endpoint cause from byte
  inequality, tiny sign flips or evaluation counts alone.
- Reserve untouched topology groups before model/algorithm selection. Keep donor
  retrieval, preprocessing, training and validation group-disjoint, including
  known equivalent topologies and lineage links. Many correlated steps are not
  many independent tasks.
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
