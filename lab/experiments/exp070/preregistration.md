# EXP-070 restart-CMA basin screen preregistration

Frozen 2026-08-31 before any EXP-070 Objective evaluation or RunPod launch.

The exact submission-48 control is compared with 25% BIPOP-CMA exploration in
bounded physical space followed by 75% clipped Adam 0.2 refinement from the best
finite feasible elite. Both arms share topology seed, optimizer seed, initial
unbounded state, 1,200 scored seconds, source fingerprint, and task order is
counterbalanced. CMA uses population/batch 20, at most ten restarts, and 24
generations per restart. The Objective starts logging once; all compilation and
sampling before that must consume zero Objective evaluations.

Every CMA run receives the deterministic seed `70101 + restart_index`. A run is
invalid and stops immediately if the BIPOP phase does not produce a finite
feasible elite; Adam may not fall back to an infeasible point.

Wave A is topology seeds 309--312 with optimizer seed 70101. Stop at zero wins or
any identity, lifecycle, feasibility-archive, persistence, or accounting defect.
Otherwise extend without parameter changes to topology seeds 313--316. Promotion
requires at least 5/8 wins, mean candidate-minus-control delta <= -0.25, one-sided
paired bootstrap upper 95% < 0, every leave-one-win-out mean < 0, and worst harm
<= +0.75.

Wave A may use only the exact secure RunPod A100-SXM4-80GB pod name
`learn2design-exp070-wave-a-a100sxm-20260831`. If and only if Wave A authorizes
extension, Wave B uses the separately provisioned exact name
`learn2design-exp070-wave-b-a100sxm-20260831` under the same frozen source. Each
pod has provider hard termination and a fresh live `$4` balance-floor gate.
Codabench, W&B, latenttrace, frozen historical bytes, and the current submission
are out of scope.
