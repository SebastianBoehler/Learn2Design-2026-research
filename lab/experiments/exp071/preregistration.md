# EXP-071 four-hour dense-reset diagnostic preregistration

Frozen 2026-08-31 before any EXP-071 Objective evaluation or RunPod launch.

This is the budget-bounded long-horizon diagnostic requested after Round 1. On
fresh topology seed 317, the exact submission-48 clipped-Adam control reanchors
its best finite feasible archive and resets Adam at 20% and 60% of one 14,400
scored-second clock. The candidate differs only by also reanchoring and resetting
at 40% and 80%. Both arms share optimizer seed 71101, initial unbounded state,
base/source/fork fingerprints, package versions, A100 evaluator-like resource,
and the whole-run best feasible objective is the outcome. Control runs first.

The one-topology long result is diagnostic, not a submission or family-promotion
gate. Spend one counterbalanced 3,600-second replication on fresh topology 318
only if dense reset beats control by at least 0.10 on topology 317. Retain the
schedule only for a later fresh-topology breadth screen if both deltas are
negative and their mean is at most -0.10; otherwise reject it. Even a pass does
not authorize submission promotion.

The long pair and conditional replication use separate exact secure RunPod
A100-SXM4-80GB pods with provider termination and a fresh live $4 balance-floor
gate. The long pod window is 8 hours 30 minutes; the replication pod window is
2 hours 30 minutes. Stop on any identity, zero-preclock-evaluation, reset-event,
strict-clock, feasible-archive, persistence, resource, or accounting defect.
Codabench, W&B, latenttrace, frozen historical bytes, and the current submission
are out of scope.
