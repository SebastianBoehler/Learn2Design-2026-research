# Problem

## Objective

A submission receives four scored hours on each hidden topology. The per-topology
score is the minimum finite physically feasible loss observed during that run; the
competition score is the arithmetic mean across ten hidden topologies. Consequently
the topology, not the optimizer random seed, is the outer generalization unit.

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

