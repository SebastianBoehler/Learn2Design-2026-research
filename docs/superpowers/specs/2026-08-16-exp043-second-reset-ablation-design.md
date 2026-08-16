# EXP-043 second-reset ablation design

Date: 2026-08-16

## Objective

Determine whether the proven strict-clock reset policy needs its second Adam
moment reset at 60% of the scored budget, or whether the 20% best-feasible
restore and moment reset is sufficient.

This is one final causal experiment before the campaign retrospective. It does
not authorize another promotion, Codabench upload, or submission change.

## Evidence motivating the ablation

The strict-clock 20%/60% reset policy beat Adam 0.2 on all three fresh 30-minute
pairs in EXP-041 and lowered paired mean loss by 26.09%. The contribution of the
second reset is unresolved:

- seed 102 achieved its advantage by 60% and never found a new best afterward;
- seed 103 improved strongly between 20% and 60%, then improved again after 60%;
- seed 101 improved after 60%, but its total paired gain was small; and
- seed 95 showed that interrupting Adam state can destroy a strong trajectory.

A one-reset versus two-reset comparison isolates the second reset more cleanly
than moving its timing or introducing a new adaptive trigger.

## Frozen arms

Both arms use strict submission-clock Adam with learning rate 0.2, the same
unbounded parameterization, the same topology seed, and the same random base
within each pair. All target-dependent work remains after
`objective.start_logging()`.

### Control: 20% plus 60%

At 20% of scored time, restore the best finite-feasible incumbent and
reinitialize Adam state. At 60%, retain the current parameters and reinitialize
Adam state again. This is the validated EXP-041 policy.

### Candidate: 20% only

At 20% of scored time, restore the best finite-feasible incumbent and
reinitialize Adam state. Do not perform any later reset. No other mechanism or
hyperparameter changes.

## Experimental protocol

- Fresh topology seeds: 104, 105, and 106.
- Budget: 1,800 scored seconds per arm.
- Order per seed: control first, then candidate.
- Run all three pairs; do not stop early after two losses.
- Never restart a successful or active arm.
- Raw JSON is authoritative and is synced locally after every arm.
- W&B is optional and cannot block or replace local evidence.

Each result records finite-feasible loss, scored and wall duration, feasibility
fraction, evaluation rate, feasible-loss curve, random-base hash, source
fingerprint, reset events, the best feasible loss at 20% and 60%, and whether a
new best occurred after 60%.

## Frozen gate

The 20%-only candidate passes only if all conditions hold:

1. it wins at least two of three paired comparisons;
2. its arithmetic mean loss is lower than the control mean;
3. every arm is successful, finite-feasible, and runs for at least 98% of its
   requested scored duration;
4. all target processing is inside the scored clock;
5. random-base hashes match within every pair;
6. all arms share one frozen source fingerprint;
7. each control executes resets at exactly 20% and 60%; and
8. each candidate executes exactly one reset at 20%, restores its incumbent,
   and executes no later reset.

Post-60% improvement, feasibility density, evaluation throughput, and
quarter-clock curves are reported as mechanism diagnostics but do not alter the
pass decision.

## Interpretation and stop rule

- Pass: remove the 60% reset from the next submission-candidate validation.
- Fail: retain the 20%/60% policy as the reset incumbent.
- In either case, do not launch another paid experiment from EXP-043.

After all evidence is local and validated, stop the exact Learn2Design pod,
verify its compute cost is `$0/hr`, delete its heartbeat monitor, and begin the
broad campaign retrospective.

## Cost and safety boundaries

Six 30-minute arms require three scored A100-hours, approximately `$4.77` at
`$1.59/hr`, before minor overhead. Immediately before launch, recheck the live
balance and projected full-experiment cost. Never cross the hard `$4.00`
balance floor.

Never touch `latenttrace` or its resources. Do not upload to Codabench or alter
submission 42.
