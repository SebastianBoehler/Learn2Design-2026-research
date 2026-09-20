# EXP112: modified candidate versus submission48

Prospective protocol September10 at11:48CEST, before EXP109 first full endpoints.
Status updated12:38: adapter and portable draft prepared/tested in isolation;
source freeze, GPU validation, qualification and deployment pending. See
run_data/exp112/preparation-20260910-1239.json and prepared-changes.patch.
The draft import/asset/fresh-state test is not an actual Objective or H100 run.
Authority: user's submission-first clarification and two-lane Friday window.

## Hypothesis and fixed methods

The unchanged EXP109 fixed eight/eight correction-clock mixture materially
improves our old submitted algorithm on fresh problems at the official4h budget.
This is a whole-method comparison. It does not attribute the whole improvement
to our modification, prove incremental superiority over the public reference,
or establish leaderboard rank. EXP109 remains the separate ablation evidence.

Candidate scientific modules and fork must match EXP109 source
3c0b017c02db82f672db45adc1b70a03c9ccbe4562647043b3e32163bce12def.
Do not change donor population, clocks, even-slot mask, optimizer, search logic
or seeds after observing outcomes. Comparator is submission48, manifest ZIP SHA
78945cf383a3d6c50c8128c74ee3f85124b2804e4241352d12ec52b4b5390e98 and
submission.py SHA97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8.
Bind exact comparator bytes and any previously validated compatibility adapter.

| Fresh topology group | Order | Optimizer seed | Proposal seed |
| --- | --- | ---: | ---: |
|393|candidate then submission48|93901|94001|
|394|submission48 then candidate|93902|94002|

These groups are proposed, not yet certified fresh. Before freeze, generate
zero-evaluation metadata and audit exact topology/base against retained runs,
worktrees, archives and donor corpus. Reject overlap without substituting seeds.
Do not use reserved1000001–1000005 or EXP110/111's registered groups.

Each arm starts fresh and receives14400scoredseconds with16200s process cap.
Use one allocation per pair, matching evaluator, base, seeds and initial input.
Do not demand identical method-internal donor screens from different algorithms.
Validate candidate1024-screen/16-start and mixed-clock mechanics separately;
validate old-method execution against its own source and behavior contract.

## Admission, evidence and decision

Before deployment: all EXP109 endpoints and lifecycle valid, resources closed
and reservations reconciled, prospective source/metadata/fork frozen, exact
runtime/clock/count checks tested, and own zero-Objective GPU probes passing.
Its strict rank4 superiority gate may pass or fail; retain that result without
revision. Additionally require the prospective reference-performance floor:
EXP109 candidate mean<=1.10*native mean and each candidate<=1.20*paired native,
with positive native scores. This is an engineering tolerance, not statistical
confirmation. Invalid evidence or a failed performance floor denies admission. No EXP110/111 concurrent successor.

Require all four finite feasible full-budget results, immutable raw/source/runtime
and terminal evidence. First qualification requires candidate loss lower on BOTH
fresh groups and arithmetic mean candidate loss at most80% of the old mean.
The20% threshold is a prospective engineering decision for a material first win,
not a power calculation, an80% improvement promise or statistical confirmation.
If the old mean is nonpositive, this relative gate is inapplicable: report and
deny automatic qualification rather than changing the metric after results.
Report both raw pairs, absolute deltas and mean ratio, including any regressions.
Failure means no qualification; do not pool historical reference wins to pass.

A pass supplies only two fresh development pairs. Submission readiness also
requires attribution/contribution review and clean offline package verification
with scientific equivalence to the tested candidate. Do not claim that the
public method's six old-submission wins validate our exact new candidate.

## Capacity and deadlines

Two one-A100/4CPU/32GB science allocations,8h45caps, each with5min own smoke:
16scienceGPUh and17.666666667allocationGPUh maximum. No reservation exists yet.
Target Thursday17:15–17:45 to Friday01:30–02:15. Latest first scored starts
Thursday21:30, second Friday02:00; all science ends Friday07:00. Admission must
leave enough setup, queue, full horizons and terminal validation allowance.

Exact provider scope: mlcloud-galvani, cluster galvani, user gfh527, account
gehler, partition a100-galvani, QOSnormal. Preregister unique roots with prefixes
exp112-submission-comparison393-* and exp112-submission-comparison394-* under
/mnt/lustre/work/gehler/gfh527/learn2design before any action. Use the held-submit
controller, unique nonces, durable pointers, original archives, shared usage lock,
idempotent accounting and exact successful-root cleanup after full retention.
No third GPU, failed-job retry, shortened arms or Codabench mutation.

## Packaged candidate execution, prepared September10 13:25CEST

The candidate arm loads the entry class from its portable archive, whose exact
scientific modules and assets match EXP109. Archive construction and extraction
are instance-independent work before logging, within the existing process cap.
The worker, runner and terminal validator verify the retained archive against
the frozen source; raw retention includes the package ZIP. The old comparator
remains its exact original class. This is an orchestration/packaging check, not
a change to candidate scientific behavior, scored duration, seeds or gates.
Isolated local import tests pass; actual GPU/package execution awaits EXP112.

Pinned public source commit8a9fa0f41bc922d88beeb007c6ac232a26eb4651 matches
the frozen reference SHA. Dataset and canonical-index Git blobs match the same
repository tree, which contains only its root MIT licence. The draft includes
that notice and exact source/data provenance; contribution and efficacy review
remain separate. Evidence: run_data/exp112/provenance-20260910-1313/verified-provenance.json.
