# Approved overnight campaign and Friday readiness

Prepared September9,2026 after the full retrospective and609seconds of fresh
primary research. **User approved this sequence at18:21CEST, including conditional
confirmation.** EXP106 was frozen and dispatched18:50–18:51; see STATUS.md and
lab/reset_age/preregistration.md for operational identity and tightened admission
cutoffs. The schedule below is the approved planning estimate, not observed
scoring times. No candidate is currently eligible. All times below are CEST.
Working assumption: prioritize a fully evaluated contribution by Friday08:00
over broader research that cannot finish confirmation. This was the recommended
answer to the optional clarification; no answer had arrived when drafting.

Strategy first: [rationale, sources and exact intervention](2026-09-09-timed-research-and-strategy.md).
Test one change: each native chain's Adam correction age follows its existing
moment clears. Keep every other native choice. It may help or hurt. Aim top3,
minimum top10, by improving the rank4-associated public comparator; no rank is
predicted. No geometry retuning, new learned model, or unmodified public fallback.

## Sequence, budget and decisions

Only two sustained GPU lanes. Proposed environment: Galvani, usergfh527,
accountgehler, partitiona100-galvani, QOSnormal, one A100-PCIE40GB per allocation.
Exact deployment roots, names, nonces and returned job IDs must be registered
after review, before dispatch/monitoring. EXP105 IDs are closed and not reusable.
Read and complete [ML Cloud operations](../operations/mlcloud.md) for this new
campaign, including current policy, approved scope, owned load and time limits.
No live capacity or queue-time claim is made by this local proposal.

| Stage | Intended time | Lane A | Lane B | Science GPUh | Allocation ceiling |
|---|---|---|---|---:|---:|
| Local preparation | Wed18:30–19:30 | Tests, provenance, artifact | Independent review |0|0|
| Initial queue/setup | Wed19:30–20:00 | Smoke/setup | Smoke/setup |0|included below|
| Diagnostic | Wed20:00–23:10 |383 candidate90m then native90m|384 native90m then candidate90m|6|2×3.5h +2×5m =7.1667h|
| Diagnose/fetch | Wed23:10–23:30 | Validate both pairs | Decision and admission |0|included above|
| Full development | Wed23:30–Thu07:40 |385 candidate4h then native4h|386 native4h then candidate4h|16|2×8.75h +2×5m =17.6667h|
| Review/freeze | Thu07:40–09:00 | Validate all4 endpoints | Candidate decision/package |0|included above|
| Confirmation if eligible | Thu09:45–Fri06:25 | Alternating candidate/native | Opposite assignments |40|2×22h +2×5m =44.1667h|
| Final review | Fri06:25–08:00 | Evidence/accounting | Package and report |0|included above|

Intervals name **scoring starts**, not allocation starts. Ten-minute transitions
between sequential arms are included:90m+10m+90m=3h10m, and4h+10m+4h=8h10m.
These are allowances based on recent observed setup, not guaranteed ceilings.
Dev science total22GPUh, allocation ceiling24.8334h including its own overhead.
All stages total62scienceGPUh and69allocatedGPUh at their ceilings. Diagnostic
or development failure saves subsequent spend. Reserve confirmation40science
plus12overhead/contingency separately from development; confirmation can consume
at most4.1667of that12 for overhead, leaving7.8333unused at its allocation cap.
The reserve is not permission to retry or expand experiments.

## Stage0: a concrete implementation and frozen contrast

Before target evaluation, implement future code under `lab/`; keep small modules
and historical archives intact. The source diff must change only correction-age
semantics, with identical bounded instrumentation in comparator and candidate.
Freeze source/fork/archive hashes, dependency bytes, asset hashes and protocol.
Preserve public authorship/license and identify our exact contribution.

CPU tests must cover first-update age1, no-reset parity within documented numeric
tolerance, partial/all/overlapping reset masks, unchanged-survivor clears, kicks
with fewer successful injections than requested slots, and nonfinite-gradient
rescue. Global step/RNG/LR/event schedules must remain unchanged. Test the native
selection events at progress.5/.8 explicitly:90min prefixes cannot reach them.
Do not assume scalar-to-array power evaluation is bitwise identical. Check the
actual backend/dtype in smoke. No resume support is claimed; reject resumed runs.
Measure added correction bookkeeping on representative16-chain shapes; require
estimated overhead≤1% of a native iteration before freezing. This does not
certify equal end-to-end throughput, which must also be reported.

The packaging adapter must instantiate fresh underlying optimizer state on every
`optimize()` call, identically for candidate and comparator. Test repeated calls
on the same adapter object: native retains some deme restart counters across
calls, which fresh-process tests alone miss. Keep this common lifecycle isolation
explicit in the frozen contrast; do not silently include a candidate-only fix.
It preserves the per-instance behavior being tested and is not our score claim.

All arms use the public Objective lifecycle and nominal horizon14,400seconds.
Every target evaluation, screening call, custom target compilation and post-start
synchronization/logging overhead is charged. Preserve documented Objective-
provided pre-start warmups with zero-evaluation probes; they consume container
time. Do not move custom target work before logging. Prefix stopping is a separate recorded5,400second
diagnostic limit; it never changes `max_time` or gets labeled a4h endpoint.
Raw validation must distinguish prefix/full results and fail on missing data.
Freeze a per-arm4h30 container cap and full scientific clocks for full runs.

## Stage1:90minutes asks whether the mechanism operates correctly

Reuse development groups383/384 to avoid consuming fresh breadth for mechanical
debugging. Proposed new optimizer seeds92301/92302 and proposal seeds92401/92402,
respectively, shared within each pair; reconcile uniqueness before registration.
Persist exact bases and exclude each target's donor ancestry. Opposite arm order
reduces a constant order effect across the two pairs; it does not remove chaos.

One hour need not see the scheduled32% kick at76.8minutes. Ninety minutes gives
13.2minutes afterward and costs two fewer scienceGPUh than two2h pairs. Two hours
barely reaches the first selection and still misses the192minute selection.
Therefore2h is not a substitute for a full comparison. Retained curves showed
1h/4h winner agreement4/6 and2h/4h5/6 across just four groups; no calibrated early
winner rule follows. EXP105384 reversed around136–137minutes.

Record exact clear masks and correction ages, the first100 updates after a clear,
update norms, feasibility recovery and per-evaluation cost. Require actual kick
exposure and≥100 subsequent moment updates in each arm; otherwise mark mechanism
coverage incomplete. Check all paired source/runtime/base/seeds and proposal
pool identities; native and candidate must use the same screening selection rule.
The expected signal is the documented correction transient and valid finite
search, not necessarily a better90minute incumbent.

Stop this campaign for invalid source/runtime/clock/masks, absent mechanism
coverage, proven implementation failure or failed overhead gate. Native-handled
nonfinite gradients and temporarily infeasible points are not themselves bugs.
Report prefix losses and feasible archives, but do not reject efficacy from an
early loss or nominate from an early win: the raw curves do not calibrate such
a rule. The full16scienceGPUh comparison buys that answer. A failed validator
cannot pass. Do not add a loss threshold after seeing the prefixes.

## Stage2: new topology breadth at the actual horizon

Proposed groups385/386, optimizer92109/92110 and proposal92209/92210. These are
not sealed bases yet. Reconcile all historical/current use, generate zero-
evaluation public metadata, record base/source fingerprints, and audit exact
donor exclusions before declaring them fresh. A collision or incompatible
schema stops preparation; do not quietly substitute easier seeds. The protected
1000001–1000005 panel stays untouched.

Each4h arm starts from scratch. Prefix checkpoints are not resumes. Match initial
proposal arrays, assets, evaluator, normalized package installation hashes,
precision and seeds. Both arms must execute both selection stages and validate
their full native lifecycle. A trajectory can differ after its first changed
update; exact final-trajectory parity is not expected.

Gate: both topology deltas(candidate−native)<0 **and mean≤−0.02**, all4 complete
finite feasible endpoints valid, no unresolved comparator/runtime discrepancy.
Report all endpoint losses,1/2/3/4h curves, post-clear recovery, throughput and
unchanged old gates. Two groups with one seed each are development evidence,
not confirmation or H100 transfer. If the gate fails, stop the candidate and
leave the40+12 reserve unused. No automatic sibling variant or public-code upload.

At23:30 actual first scoring starts, endpoints are07:40 including the transition;
review can finish before09:00. Latest first scoring start preserving a full hour
for review is23:50. If delayed beyond that, report the new forecast and the
Friday risk; do not shorten arms or conceal the slip. Development must pass and
the final artifact/protocol must be frozen by Thursday09:00 for the nominal plan.

## Confirmation requires an explicit protocol amendment

Five same-allocation4h+4h pairs occupy24science wallhours on two lanes: too late
after Thursday09:00. Proposed amendment: run candidate/native concurrently per
topology, alternating which lane runs each. It costs20science wallhours. This is
a different hardware-control design and must be approved/frozen before panel use.
The [calendar review](2026-09-09-confirmation-schedule-review.md) details the
tradeoff and overhead. Keep the historical same-allocation protocols unchanged.

| Group | Optimizer / proposal | Lane A | Lane B | Scored interval |
|---:|---|---|---|---|
|1000001|93101 /93201|Candidate|Native|Thu09:45–13:45|
|1000002|93102 /93202|Native|Candidate|Thu13:55–17:55|
|1000003|93103 /93203|Candidate|Native|Thu18:05–22:05|
|1000004|93104 /93204|Native|Candidate|Thu22:15–Fri02:15|
|1000005|93105 /93205|Candidate|Native|Fri02:25–06:25|

Before launch, reconcile subsequent panel use across worktrees, retain zero-
evaluation evidence, verify target-runtime bases and donor exclusion, and seal
the exact candidate/comparator package. Use two persistent allocations with
fresh processes/Objective/state per arm, fixed cache policy, no cross-topology
learned state and tested bounded block coordination. Bind exact IDs to the sole
heartbeat after authorized launch. Maximum scored-start skew within a block is
5minutes; larger skew invalidates the intended concurrent comparison. Do not
start either next block without both prior arms validated and readiness checked.

Prospective full-panel gate: **mean delta≤−0.02;≥4/5 strict wins; worst harm≤+0.02;
every leave-one-topology-out mean<0; both lane-assignment subgroup means<0**.
Require all10 complete valid endpoints and artifact identity. This deliberately
keeps the development practical-mean threshold and tightens breadth/harm beyond
the old broad confirmation proposal. It is an engineering acceptance rule, not
a significance test or rank guarantee. The independent review considered−0.01;
this final proposal uses−0.02. No results were observed when choosing it.

Report unadjusted losses and lane sensitivity. Alternating five blocks retains
one fifth of a constant additive lane bias; it cannot remove method/hardware
interactions. Matched normalized environments do not prove identical hardware.
Any invalid arm makes the panel incomplete; no seed replacement, tuning,
selective retry, posthoc lane correction or partial-panel promotion. Galvani
evidence is A100 evidence; a local import/package check cannot certify H100
numerical transfer. No separate H100 campaign is hidden in this budget.

## Deadlines, evidence and authority

First confirmation scoring must begin on both lanes by Thursday10:15 to target
Friday06:55 terminal science with40minutes of transitions. Later queue entry
means08:00 readiness is no longer defensible; do not dispatch or start a block
whose complete remaining schedule cannot finish by07:00. Recompute using the
later lane's actual start and observed transition time. Final arm admission is
no later thanFriday03:00. Preserve incomplete evidence if a started arm fails;
never reclassify shortened science as full confirmation. The exact approved jobs
need a tested absolute Friday07:00 deadline in addition to relative Slurm caps:
late admission must fail, and a hung/incomplete call must end as an incomplete
result. Deadline termination must preserve durable raw evidence and failure
status; it is part of the campaign scope to approve, never a valid endpoint.

Thursday20:00: report two completed pairs if on schedule, remaining clock,
artifact identity and risks. This is interim evidence; no candidate tuning.
Friday06:25–07:30: final fetch/hashes, all gates, accounting, report and package
validation;07:30–08:00 buffer. Package contents are prepared after freeze and
checked against the evaluated hashes. Include attribution, runtime requirements,
exact seeds, raw evidence pointers and the A100/H100 limitation.

No confirmed candidate means an honest failure-to-qualify report, not a changed
submission. Submission48 remains the exact current artifact. Codabench upload
or replacement needs separate explicit authorization, including during the
Friday08:00–09:00 Vienna review window.

Approval of this proposal should specify the diagnostic and conditional full
development campaign. Confirmation amendment and panel launch require approval
before evaluation; approval may explicitly cover the conditional sequence now.
Until then the existing heartbeat tracks readiness quietly and performs no new
cloud inspection or launch. Evidence already closed: [EXP105 closure](../../research_artifact/evidence/reports/exp105_terminal_closure_2026-09-09.md).
