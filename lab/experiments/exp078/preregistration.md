# EXP-078: action-aligned local landscape pilot

## Question

Does the local loss/feasibility geometry between the current point (C), best
feasible archive (A), and frozen role-prior rescue (R) explain which EXP-065
action won on held-out topology seeds 173--177?

## Frozen protocol

- Optimizer seed: 65101. Topology seeds: 173, 174, 175, 176, 177.
- Restore C and A from the fingerprinted EXP-065 forks. The serialized gradient
  is integrity-checked but not paired with C: EXP-065 serialized post-update
  parameters beside the gradient from the preceding evaluation.
- Reconstruct R with the frozen EXP-060 role-prior artifact and require its
  exact historical parameter hash.
- Interpolate in normalized bounded unit coordinates on the 15-point triangle
  `(alpha, beta) = (i/4, j/4)` where `i + j <= 4`.
- Start separate replay and landscape clocks through the public warmup API.
  Evaluate exact C once in each independent Objective.
- Require the two C losses and gradients within `rtol=1e-8, atol=1e-9`, and
  exact feasibility. On failure, persist the failed gate and do not probe that
  topology's other 14 points. Total scored evaluations are 16 per topology:
  one independent replay plus the 15-point landscape.
- Record loss, feasibility, gradient norm, and parameter/gradient hashes at
  every accepted point. Do not optimize from these measurements.

## Interpretation gate

This five-topology run is developmental evidence only. It may motivate a
separately preregistered expansion, but cannot train or validate a selector and
cannot support a generalization or submission claim.
