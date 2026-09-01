# Problem

## Objective

A submission receives four scored hours on each hidden topology. The per-topology
score is the minimum finite physically feasible loss observed during that run; the
competition score is the arithmetic mean across ten hidden topologies. Consequently
the topology, not the optimizer random seed, is the outer generalization unit.

## Nested optimization framing

Let `G` denote one topology and `pi` one submitted search policy. The benchmark
measures

```text
s(pi, G) = min feasible loss logged by pi on G within the four-hour budget
S(pi)    = mean_G s(pi, G) over ten hidden topologies.
```

The inner problem is **budgeted constrained optimization** on one fixed landscape.
The outer problem is **algorithm generalization**: use one policy on a distribution
of related, previously unseen landscapes. This is legitimately a meta-learning or
**learning-to-optimize** problem when the policy itself is learned from prior
topologies. It becomes **per-instance algorithm selection/configuration** when
public topology or causal trajectory features choose among a frozen portfolio of
starts, optimizers, or actions.

EXP-072's parallel-8 arm is **parallel multistart**, not eight Adam trajectories
forked from one identical point. Chain zero preserved the control initialization;
the other seven chains were independently initialized. All eight searched the same
topology with separate Adam state and per-chain feasible archives, while one global
incumbent supplied the topology result.

The defensible research target is a low expected `S(pi)` on the Learn2Design
topology distribution. It is not a claim that one method provably reaches the true
global minimum of every non-convex topology landscape. The hidden ten-topology mean
also permits heterogeneous wins and losses; uniform per-topology dominance is a
stronger criterion than the official objective.

Research vocabulary and transfer bounds are recorded in
[`related_work.md`](related_work.md#r11--learning-to-optimize-over-a-problem-distribution).

## Observations

### O01 — topology variance is large

Historical matched groups show topology-level variation comparable to or larger
than many method effects. Selected single-topology minima therefore do not estimate
the ten-topology score.

- Evidence: `evidence/tables/run_catalog.csv`
- Evidence: `evidence/reports/full_campaign_retrospective.md`
- Implication: use small fresh-topology rejection screens, then broaden promising
  mechanisms before longer clocks.

### O02 — useful trajectories can cross infeasible regions

Per-step feasibility filtering and several restoration policies failed even though
successful runs preserved a finite-feasible global incumbent.

- Evidence: `evidence/tables/paired_gates.csv`
- Implication: feasibility should define the retained score/archive, not prohibit
  every transient proposal.

### O03 — reset effects depend on topology and action

Two fixed state resets helped relative to matched Adam on one fresh screen, but
removing the second reset reversed sharply across topologies; an additional fixed
third reset did not help its one reused-topology probe.

- Evidence: `archive:.weco/overnight_a100/exp043_second_reset_ablation/results/gate_report.json`
- Evidence: `archive:.weco/overnight_a100/exp044_three_reset_probe/results/seed106/arm-reset20-reset60-reset80.json`
- Implication: isolate reset count, reset action, and reset timing rather than
  treating "more resets" as a mechanism.

### O04 — boundary concentration is not evidence of a deep basin

EXP-020 directly compared sigmoid-coordinate Adam with projected and
projected-snap tails from common feasible checkpoints. Sigmoid Adam improved all
three checkpoints; both projected variants won zero of three pairs and spent less
than `0.4%` of evaluated steps feasible. This rejects simple boundary exposure or
freezing, while supporting sigmoid saturation as useful near-bound step
compression in that screen.

- Evidence: `archive:.weco/overnight_a100/results/exp020_boundary_seeds23_25_300s/summary.json`
- Interpretation boundary: topology, simulation, parameterization, and constraints
  jointly induce the optimization landscape. Boundary-heavy saved designs alone
  do not identify basin depth, volume, barriers, curvature, or feasible-set
  connectivity.
- Implication: test a heterogeneous parallel portfolio against equal-wall-clock
  Adam: retain a stable exploit chain, add diverse initializations and explicitly
  feasibility-aware proposals, and share only a global feasible archive and basin
  diversity signal. This is a candidate mechanism, not an established winner.

## Gap

The official Adam baseline is strong, but a fixed local trajectory does not exploit
plateau, feasibility, or archive evidence to decide when to abandon optimizer state
or re-enter a known feasible basin. The scientific question is whether a bounded,
observable reallocation policy improves the ten-topology mean without sacrificing
local-refinement depth.

## Key insight

Preserve one global finite-feasible archive across the entire official run, and
test proposer, state-reset, archive-reanchor, timing, and reset-count mechanisms one
at a time under paired topology evidence. A rejected implementation remains useful
negative knowledge only within its tested seeds, clock, and action definition.
