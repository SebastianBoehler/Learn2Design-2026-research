# EXP-079: dynamic action-response pilot

## Question

Does equal-budget optimizer behavior from action-aligned starts explain the
EXP-065 continuation winners better than EXP-078's instantaneous landscapes?

## Frozen matrix

- Topologies 173--177; optimizer seed 65101.
- Five starts for every topology: C `(0,0)`, A `(1,0)`, R `(0,1)`, A/R midpoint
  `(0.5,0.5)`, and balanced interior `(0.25,0.25)`.
- Coordinates are EXP-078 normalized bounded-unit C/A/R coordinates; exact
  vertices remain exact unbounded arrays.
- Reset the optimizer state at every start. Use clipped Adam with learning rate
  0.2 for exactly 90 scored seconds through the public Objective API.
- Public warmup must leave `eval_count == 0` before `start_logging()`.
- Record start loss/feasibility, gradient norm, normalized derivatives toward A
  and R, sampled feasibility-boundary distance, time to first feasibility, and
  the full best-feasible trace.

## Gates and interpretation

- Bind all inputs to exact EXP-065 manifests, the frozen role-prior artifact,
  and the five exact EXP-078 result hashes.
- The first scored evaluation must reproduce the EXP-078 start loss and
  feasibility within `rtol=1e-8, atol=1e-9` and exact feasibility.
- A task succeeds only after at least 90 scored seconds with a complete public
  history. Persist each of 25 tasks independently.
- This is developmental evidence. Do not train a selector, mutate a submission,
  or claim topology generalization from these five reused topologies.
