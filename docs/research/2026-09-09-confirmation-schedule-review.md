# Proposed confirmation schedule: concurrent pairs with lane crossover

This is a local scheduling and design review, not a frozen campaign or launch
approval. It changes no historical protocol. The protected panel remains
unevaluated in this review. The prerequisite is an eligible, frozen candidate
that has already passed its development gate; none is established by EXP105.

## Calendar conclusion

Five complete candidate/native comparisons require **40 science GPU-hours**.
With two GPUs, five same-allocation sequential 4h+4h pairs need three waves and
24 science wall-hours. Starting Thursday September 10 at 09:00 would finish
Friday at 09:00 before any overhead, missing the 08:00 review-ready target.

Running the two methods concurrently for each topology takes **20 science
wall-hours** and the same 40 science GPU-hours. Two persistent one-GPU
allocations, with method assignments alternating across the five topology
blocks, are a defensible calendar compromise. They remove four hours of idle
tail capacity. They do not establish same-allocation equivalence within a pair.

Assume candidate, comparator, adapter, primary gate and panel checks are frozen
by Thursday **09:00 CEST**, with local tests completed before dispatch. The
following schedule reserves 30 minutes for initial queueing, 15 minutes for the
two smokes and initial installation/probe/warmup, and ten minutes between scored
blocks. These are planning allowances, not queue guarantees.

| Block | Topology | Optimizer / proposal seeds | Lane A | Lane B | Scored interval CEST |
|---|---:|---|---|---|---|
| 1 | 1000001 | 93101 / 93201 | Candidate | Native | Thu 09:45–13:45 |
| 2 | 1000002 | 93102 / 93202 | Native | Candidate | Thu 13:55–17:55 |
| 3 | 1000003 | 93103 / 93203 | Candidate | Native | Thu 18:05–22:05 |
| 4 | 1000004 | 93104 / 93204 | Native | Candidate | Thu 22:15–Fri 02:15 |
| 5 | 1000005 | 93105 / 93205 | Candidate | Native | Fri 02:25–06:25 |

The first lane assignment must be frozen before either allocation's performance
is observed; it cannot be selected from which node seems faster. Methods get
14,400 scored seconds each. Transition time is for fresh process startup,
public warmup, zero-evaluation checks and durable validation. It cannot reduce
a four-hour arm or provide free instance-dependent computation.

Use Friday **06:25–06:45** for terminal fetch/hash/accounting, **06:45–07:30**
for final paired validation, primary decision and package evidence, and
**07:30–08:00** as review buffer. Validate completed raw rows and prepare the
unchanging package in parallel during earlier blocks. Thursday 20:00 can have
two completed pairs and an interim artifact, not completed confirmation.

This schedule has **35 minutes** of slippage before its four-hour endpoints
reach the desired 07:00 science stop. Set an operational first-score deadline
of **Thursday 10:15**: 20h science plus four 10-minute transitions then ends at
06:55 Friday. The exact mathematical boundary is 10:20, which leaves no slack.
Do not advertise the Friday target if either lane misses 10:15. At every block,
recalculate from the later lane's actual start and preserve the four-hour budget.
No final arm may begin scoring after **Friday 03:00**. A versioned absolute
07:00 stop must fail closed and preserve incomplete evidence, rather than label
a shortened arm as confirmation. No automatic resubmission or time extension.

## Budget and empirical overhead

The adjacent completed runs give an overhead calibration, not a bound on unseen
panel compile times. EXP105 took 29,504 and 29,486 allocation seconds for two
14,400-second arms: **11m44s and 11m26s overhead per allocation**. EXP102's
single-arm allocations took **7m33s and 7m14s overhead**; EXP104's single arm
took **9m17s**. These include installation, warmup, validation and other allocated
work. New topologies can compile differently.

At the nominal schedule, science plus first setup and transitions occupy about
20h55m per lane; final worker validation may add a few minutes. A proposed
**22-hour allocation ceiling per lane plus two five-minute smoke ceilings** caps
the request at **44.166667 allocated GPU-hours**, including 40 science hours.
Thus the protected envelope of **40 science + 12 overhead/contingency hours**
has at least **7.833333 hours** remaining at that ceiling. Queue time without an
allocation does not debit GPU-hours; waiting inside an allocation does. The
absolute Friday stop remains binding even if a relative Slurm limit is later.
The contingency is not authorization for extra experiments or selected reruns.

## Why retain two allocations

Ten new one-arm allocations would repeat queue admission, environment setup,
smoke/controller work and node assignment across five blocks. The two long
allocations pay queue admission once per lane and allow each lane to run both
methods under its own fixed installed environment. This reduces repeated
admission risk and permits an explicit lane sensitivity check. A long request
may itself queue longer; no current capacity or time-limit eligibility was
queried in this review. Live policy/fair-share/resource preflight is required.

Each of the ten arms must still run in a fresh child process with fresh Objective
and optimizer state. The controller must not retain a GPU context. No scores,
learned state, or cached instance evaluations may flow between topologies or
methods. Freeze and record the compilation-cache policy so alternating method
order does not silently confer a persistent-cache advantage. Each topology must
respect the official four-hour scoring clock and 4h30 per-run container envelope;
the long allocation is infrastructure around separately bounded runs.

The future adapter must have a tested, durable boundary between blocks: exact
source/runtime/base checks, bounded readiness coordination, independent raw
results and terminal validation, and fail-closed behavior when either lane
fails. It must not become an unbounded wait or a mechanism for changing arms
after reading confirmation outcomes. Initial allocations should overlap closely;
large unmatched starts invalidate the planned contemporaneous-block claim.

## Inference limits and gates

Within each topology, candidate and native run on different GPU/node allocations.
Counterbalancing across topologies limits systematic lane confounding but does
not eliminate it. With five alternating blocks, one method occupies lane A
three times and the other twice. Under a simple constant additive lane effect
`b_A - b_B`, the arithmetic mean paired difference retains **one fifth of that
lane effect**. Topology-by-hardware or method-by-hardware effects are not removed
by this calculation. Five topology pairs remain five independent topology
groups, not ten samples, and there is no within-topology lane-swap repeat.

Use an identical frozen dependency/environment artifact for both lanes and
verify normalized package hashes, evaluator identity, GPU class, precision,
deterministic settings, source/fork identity and all paired seeds/base hashes
before the first Objective call. Full runtime fingerprints should differ in
node/UUID/start time and must be retained; they are not an equality criterion.
No posthoc acceptance of a repeat of EXP104/102's unresolved NumPy hash gap.
Equal seeds do not imply bitwise numerical or throughput equivalence.

The primary endpoint remains the unadjusted arithmetic mean of the five final
candidate-minus-native feasible losses, with an explicit practical effect and
harm gate frozen before evaluation. Do not inherit EXP105's development gate
silently. Also report all five deltas, both assignment subsets, worst harm,
leave-one-topology-out means and throughput. A result explained entirely by one
lane's assignment, missing/invalid arms, or incomplete four-hour endpoints is
inconclusive. Do not correct away lane effects after seeing which correction
favors the candidate. The panel cannot be reused for tuning or replaced by easier
topologies. No partial panel supports an automatic promotion.

This is A100 confirmation if run on Galvani. It cannot establish H100 transfer or
a Round2 rank. Any required H100 compatibility check must already be ready in
the proposal; it does not fit by assuming that Galvani evidence is identical.

## Local evidence reviewed

- `run_data/round2/confirmation-panel-reservation-20260908.json`: five reserved
  groups, zero Objective evaluations, separate optimizer/proposal seeds, corpus
  exclusion and target-runtime/base reconciliation still required.
- `run_data/round2/confirmation-panel-worktree-audit-20260908.json`: dated exact
  metadata exclusions for four other registered worktrees; subsequent use and
  unregistered clones are still an explicit sealing check.
- `docs/operations/mlcloud.md`: exact authorization and identity, normal
  partition, private deployment, frozen controller, no automatic retry, and
  terminal evidence/cleanup rules apply to any future campaign.
- `lab/public_reference/fresh_pairs_preregistration.md`: EXP105's historical
  same-allocation design remains unchanged.
- EXP105 terminal closure, EXP102 morning review and EXP104 terminal reports:
  allocation overhead observations used above.

No cloud action, panel evaluation, source change, or protocol freeze was performed
for this scheduling review.
