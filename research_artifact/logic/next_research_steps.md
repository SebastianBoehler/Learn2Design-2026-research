# Next research steps: topology-conditioned geometry and parallel search

Status: planning document only. It is not a preregistration and authorizes no
Objective evaluation, cloud resource, four-hour run, Codabench action, W&B
mutation, or submission replacement.

## Research target

The competition asks one frozen policy to minimize the mean best feasible loss
over ten unseen topologies. A topology is therefore the outer generalization
unit; repeated optimizer seeds on one topology measure within-topology
variability, not additional independent topology evidence.

For topology `G`, the simulator, parameterization, and constraints jointly
induce a constrained landscape `(L_G, F_G)`. The goal is not to claim a universal
global optimizer. It is to learn whether observable trajectory geometry can
select or allocate a bounded portfolio that lowers expected loss on fresh
topologies without unacceptable topology-specific harm.

- Competition contract: `docs/scoring.md`, `docs/submission.md`
- Formal framing: `research_artifact/logic/problem.md`
- Current artifact: `submissions/current/manifest.json`

## What is measured already

1. **Boundary exposure alone failed.** From common feasible checkpoints,
   EXP-020 sigmoid Adam improved all three tails. Projected and projected-snap
   Adam won `0/3` and were worse by `+0.464564` in paired mean. The current
   evidence synthesis treats this as support for useful sigmoid step compression
   in that screen; it does not establish basin depth, curvature, or connectivity.
   - Raw evidence:
     `archive:.weco/overnight_a100/results/exp020_boundary_seeds23_25_300s/summary.json`
   - Frozen design:
     `.weco/overnight_a100/journal/2026-08-14-exp020-boundary-preregistration.md`

2. **Parallel multistart has real throughput and possible upside.** EXP-072's
   eight independent Adam chains exceeded `2.20x` control evaluations and won
   both diagnostic topology pairs. This was only a two-topology short screen.
   - Evidence: `run_data/exp072_parallel_adam/stage_a_summary.json`
   - Frozen design: `lab/experiments/exp072/preregistration.md`

3. **The tested homogeneous parallel-8 policy is not robust enough.** EXP-075
   won `4/6` primary pairs with mean delta `-0.636427`, but incurred
   `+1.539675` worst harm. Its exact same-state repeat reversed the effect from
   `-2.346304` to `+1.803951`. The frozen decision is
   `stop_parallel8_family`; no scaling or long run is authorized.
   - Raw gate: `run_data/exp075_replicated_parallel8/gate_summary.json`
   - Terminal report:
     `research_artifact/evidence/reports/exp075_terminal_result_2026-09-01.md`

4. **The current submission remains the control.** Submission 48 is the
   archive20/archive60 policy and scored `0.885837`, rank 31/43. The public
   NAAdam comparison has no scientific result because EXP-076 failed during
   setup before any Objective evaluation.
   - Evidence: `STATUS.md`, `research_artifact/PAPER.md`
   - Identity: `submissions/current/manifest.json`

## Hypotheses, not conclusions

- **H1 — boundary corridor:** archive improvements may concentrate near box
  faces while remaining confined to a thin physically feasible corridor.
- **H2 — topology-conditioned geometry:** graph-induced parameter couplings may
  change corridor orientation, active constraints, conditioning, and basin
  capture probability across topologies.
- **H3 — complementary roles:** a heterogeneous portfolio may be safer than
  eight equivalent Adam chains if it preserves one stable exploit lane and
  spends the remaining batch on demonstrably different search roles.
- **H4 — observable allocation:** only after sufficient topology-disjoint
  labels exist might pre-run topology features and causal trajectory features
  allocate time among frozen roles better than a uniform schedule.

## Required diagnostics

All diagnostics must be derived from values already produced by a scored
evaluation. Extra Objective calls for measurement are forbidden unless they are
declared as part of the scored arm.

- normalized distance of each physical parameter to its nearest bound;
- sigmoid Jacobian factor `sigma(z) * (1 - sigma(z))` and physical update norm;
- hard, soft, and detector-power margins available through the aux result;
- gradient/update cosine, clipping fraction, and archive-improvement events;
- per-chain feasible fraction, incumbent contribution, restart/reanchor events,
  and normalized pairwise chain distance;
- global-archive provenance: which chain and role produced every improvement;
- wall time, evaluation count, best-feasible trace, exact source/runtime/
  evaluator/base/fork identity, topology seed, optimizer seed, and replicate.

The current EXP-020 and EXP-075 records do not contain the complete per-step,
per-chain geometry above. They motivate instrumentation; they cannot be mined
post hoc into a landscape reconstruction.

## Evidence-gated sequence

### Step 1 — freeze the measurement and comparator contract

Implement a future-only trace schema and tests without changing the optimizer's
candidate sequence. Define in advance:

- an archive-improvement event;
- the `1%` normalized bound-neighborhood used for boundary occupancy;
- signed feasibility margins and how unavailable margins are represented;
- chain diversity and basin-recurrence proxies;
- a fixed sampling cadence and bounded trace size;
- exact hashes and invariants proving topology and optimizer seeds stay
  separate and diagnostics consume no new Objective evaluations.

**Advance gate:** deterministic serialization; no mock metrics; zero additional
Objective calls; source, base, fork, runtime, and evaluator identity fields are
mandatory; focused tests and the repository audit pass.

**Kill criterion:** any required quantity needs private simulator access,
pre-clock evaluation, or an undocumented Objective path. Remove that diagnostic
rather than weakening the competition contract.

The public NAAdam comparator gap remains open, but it already has a separate,
source-frozen infrastructure retry in `lab/experiments/exp076r/`. Do not create
a second retry from this geometry plan. Treat the eventual terminal EXP-076R
gate as a prerequisite comparator result; this document does not authorize
launching, resuming, or inspecting that campaign.

**Advance gate:** local zero-evaluation audit passes; target runtime matches the
frozen evaluator contract; target-GPU preflight uses zero Objective evaluations;
the exact public recipe is represented without silently adapting it.

**Kill criterion:** unresolved source ambiguity, evaluator/runtime mismatch, or
setup failure. A setup failure remains infrastructure evidence only and cannot
rank candidate optimizers.

**Authority:** this step describes a prerequisite. A retry or cloud launch needs
a new preregistration and explicit user authorization.

### Step 2 — measure geometry with the control, without an intervention

Run the exact submission-48 control with the Step-1 trace on at least three
untouched public topology seeds and two optimizer seeds per topology, plus one
exact same-state repeat. Use equal 600-second scored clocks and one bound
runtime/evaluator. Treat the three topologies, not the six runs, as the
generalization sample.

The preregistered analysis should compare archive-improving steps with eligible
finite-feasible non-improving steps within each run. Test whether improvements
are closer to bounds, more sigmoid-compressed, and closer to active physical
constraints, and whether those relationships preserve direction across both
optimizer seeds on a topology.

**Advance gate:** complete valid traces on all rows; diagnostic overhead no more
than `5%` in paired evaluation throughput; at least ten archive-improvement
events per topology; and the boundary/corridor signature has the same direction
for both optimizer seeds on at least two of three topologies.

**Kill criterion:** inadequate event count, sign instability within topology,
or a signature explained only by one topology. Report the result as descriptive
failure; do not tune a boundary operator to the inspected seeds.

### Step 3 — isolate one feasibility-aware sidecar mechanism

Only if Step 2 supports H1, fork a candidate from common strong feasible
checkpoints. Compare:

- control: continued sigmoid Adam with the global feasible archive;
- candidate: the same control plus one sidecar lane that proposes small
  boundary-directed or constraint-tangent steps and backtracks using recorded
  aux margins.

The exploit lane may still cross infeasible regions; only the sidecar is
feasibility-aware. This respects prior evidence that transient infeasibility can
be useful. Do not freeze coordinates, directly project the whole optimizer, or
discard sigmoid compression—the rejected EXP-020 mechanisms.

Use three fresh topology seeds, two optimizer seeds, 600-second equal-clock
pairs, counterbalanced arm order, and one exact repeat. Retain one finite global
feasible archive in every arm.

**Advance gate:** at least `4/6` wins; median candidate-minus-control delta at
most `-0.20`; negative topology-mean delta on at least `2/3` topologies; worst
harm at most `+0.75`; repeat sign consistency and within-arm repeat spreads at
most `0.75`; and the sidecar supplies the global incumbent in at least two
primary runs.

**Kill criterion:** any protocol/identity failure, lost feasible incumbent,
failed bounded-harm or repeat gate, or no uniquely attributable sidecar
contribution. A performance pass without sidecar contribution does not support
the geometry mechanism.

### Step 4 — test a heterogeneous parallel portfolio

Only validated roles may enter the portfolio. A first frozen composition should
keep separate parameters and optimizer moments and include:

- one exact submission-48 exploit lane;
- independently initialized sigmoid-Adam exploration lanes;
- the Step-3 sidecar only if it passed;
- at most one broader population/global-search role after the Step-1 public
  baseline comparison identifies a defensible implementation.

Roles may share the best finite-feasible archive, archive provenance, and a
novelty/basin label. They must not average parameters or Adam moments. Fix the
composition and budget shares before inspecting result losses.

Use the EXP-075 six-pair, three-topology, exact-repeat structure first. The gate
must be at least as strict as Step 3. Additionally, require each non-control role
to contribute either a unique incumbent or a preregistered diagnostic benefit;
otherwise delete that role rather than carrying decorative parallelism.

**Kill criterion:** repeat reversal, worst harm above `+0.75`, one topology
driving the entire mean, or no diversity between nominally different roles.
Do not retry the stopped homogeneous parallel-8 family under a new name.

If the short gate passes, freeze the portfolio and broaden it to at least ten
untouched 20-minute topology pairs, matching the competition aggregation count.
Optimizer-seed replicates remain nested diagnostics. Require a lower paired
mean, a majority of topology wins, bounded worst harm, and every
leave-one-topology-out mean below zero.

### Step 5 — learn allocation, then confirm hardware and full-clock behavior

Only after topology-disjoint role-outcome labels accumulate should a selector or
allocator be trained. Split by topology, use leave-one-topology-out development,
and restrict features to documented pre-run context plus causal trajectory data
available before the allocation decision. Compare the learned allocator with
the frozen uniform portfolio, not merely with single-chain Adam.

**Advance gate:** lower paired mean, a majority of topology wins, bounded worst
harm, and no leave-one-topology-out fold with non-negative mean benefit. Freeze
the feature set and controller before a fresh-topology test.

**Kill criterion:** cross-validation benefit disappears under topology-grouped
splits, a few topology identities dominate, or the selector requires post-action
or private information. In that case retain the best frozen non-learned policy.

A frozen candidate that passes breadth still needs matched A100/H100 transfer
checks because prior evidence was mostly A100 while official evaluation uses an
H100. Runtime, evaluator, source, clock, and base/fork identities must be bound
on each platform. Hardware differences are reported, not tuned away after
seeing candidate losses.

Only a new explicit approval may authorize a four-hour paired confirmation.
A four-hour pass still does not mutate submission 48. Before any upload, verify
the current competition round/deadline and portal state, rebuild and hash the
candidate archive, rerun the submission audit, and request explicit approval to
replace the Codabench artifact.

## Global stop rules

- Raw JSON and hashes override summaries, reports, and telemetry.
- A failed stage stops later stages; success authorizes drafting the next frozen
  preregistration, not automatically launching it.
- No hidden-topology claims come from public seeds.
- No selected method may depend on optimizer-seed luck presented as topology
  generalization.
- W&B remains optional secondary telemetry and never gates persistence.
- Historical `.weco/` campaign bytes remain immutable.
- No step in this document currently authorizes cloud inspection or launch,
  Codabench access, a submission change, or a four-hour experiment.
