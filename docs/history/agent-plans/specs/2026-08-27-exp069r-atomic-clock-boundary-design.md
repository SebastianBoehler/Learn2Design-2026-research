# EXP-069R Atomic Clock Boundary Design

Date: 2026-08-27  
Status: frozen prospective correction  
Submission impact: none

## Decision

EXP-069 remains a failed experiment. Its raw rows, campaign ledger, source
fingerprint, topology seed, and rejection are not changed or reinterpreted.

EXP-069R repeats the viability matrix prospectively with topology seeds 288--307
and optimizer seed 69101. It keeps the same four actions, shared-prefix replay,
120-second prefix, 240-second planned action allocation, 240-second minimum final
refinement, weights, gates, A40 resource class, and cost ceiling.

## Root cause

DFBench Objective evaluations are atomic and cannot be preempted. The EXP-069
action loop checked the clock before beginning an evaluation at less than 240
seconds. That evaluation completed at 240.0927996635 seconds. The original
validator compared this completion time directly with the 240-second planned
allocation and correctly rejected the row under its frozen semantics.

The action policy did not schedule another evaluation after 240 seconds, and the
final refinement still received 240.229659319 seconds. This motivates a new
prospective accounting contract, not retroactive acceptance or a larger action
budget.

## Corrected clock contract

The planned action ceiling remains exactly 240 seconds, or 40% of the effective
600-second budget. Runtime evidence records the start and completion timestamps
of the last atomic evaluation.

An observed completion beyond 240 seconds is valid only when all of these hold:

- the scheduled boundary is exactly 240 seconds;
- the final evaluation started strictly before 240 seconds;
- it finished at the recorded action-window completion time;
- the recorded overshoot equals completion minus 240 seconds;
- the overshoot is no longer than that single evaluation;
- terminal archive refinement still receives at least 240 seconds.

An evaluation starting at or after 240 seconds fails validation. Therefore the
new contract cannot authorize 40.1% exploration merely by changing a threshold.

## Identity and success check

- Experiment: `EXP-069R-action-viability-clock-corrected`
- Topology seeds: 288--307
- Optimizer seed: 69101
- Mutable result root: `run_data/exp069r_action_viability/`
- Planned pod name: `learn2design-exp068-exp069r-a40-20260827-secure`

The redo may launch only after focused boundary tests and `make audit` pass, the
fresh source fingerprint is frozen, live A40 identity and price match, balance
covers the conservative provider window, and an exact provider termination
deadline plus local stop watchdog are installed. Completion requires synchronized
raw rows, campaign validation, gate computation, and confirmation that the exact
pod stopped. Codabench, W&B, latenttrace, and submission 48 remain untouched.
