# EXP-069S Scheduled Clock Design

Date: 2026-08-27  
Status: frozen prospective correction  
Submission impact: none

## Decision

EXP-069 and EXP-069R remain failed experiments. Their campaign ledgers, raw
rows, source identities, and rejection outcomes are immutable.

EXP-069S repeats the viability matrix prospectively with topology seeds 308--327
and optimizer seed 69101. It retains the same four actions, shared-prefix replay,
weights, model, gates, fixed 600-second effective budget, A40 class, price
ceiling, and planned schedule:

- 120 seconds of shared prefix;
- 240 seconds during which action evaluations may start;
- all remaining tail evaluations assigned to archive refinement.

## Root cause

Objective evaluations are indivisible. In EXP-069R, the final action evaluation
started at 239.602942 seconds and completed at 240.529861 seconds. The runtime
then immediately transitioned to refinement. With the tail still fixed at about
480 seconds, measured action duration was 240.530509 seconds and measured
refinement duration was 239.630885 seconds.

Requiring both measured action duration no greater than 240 seconds and measured
refinement duration at least 240 seconds is impossible under a fixed clock when
an indivisible evaluation crosses the phase boundary.

## Frozen accounting contract

The policy allocation is defined by evaluation start time, not completion time.
The planned shares remain exactly 0.4 action and 0.4 terminal refinement of the
600-second effective budget.

Every tail row must prove:

- scheduled action and terminal-refinement shares are exactly 0.4 each;
- any action evaluation completing after 240 seconds started before 240 seconds;
- the recorded crossing duration and overshoot are internally consistent;
- phase-transition overhead is nonnegative and at most 0.1 seconds;
- measured action plus measured refinement reconstructs scored tail time within
  0.001 seconds;
- no action evaluation starts at or after the 240-second boundary;
- the finite feasible archive is retained under the unchanged fixed total clock.

This neither increases the scheduled action allocation nor extends the scored
budget. It makes indivisible work explicit and prevents that work from being
counted simultaneously against incompatible measured-duration gates.

## Identity and launch gate

- Experiment: `EXP-069S-action-viability-scheduled-clock`
- Topology seeds: 308--327
- Optimizer seed: 69101
- Mutable result root: `run_data/exp069s_action_viability/`
- Planned pod name: `learn2design-exp068-exp069s-a40-20260827-secure`

No paid launch is allowed until the literal EXP-069R regression, adversarial
schedule tests, focused suite, and full `make audit` pass; the new source is
fingerprinted; exact A40 stock, price, and balance pass; and both the provider
deadline and exact-pod watchdog are installed. Codabench, W&B, latenttrace, and
submission 48 remain outside this campaign.
