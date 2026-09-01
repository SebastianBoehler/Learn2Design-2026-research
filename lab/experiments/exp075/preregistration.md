# EXP-075 preregistration

Status: frozen before provider inspection or GPU creation.  
Purpose: test the submission-48 archive20/archive60 control against
`parallel8-archive20-archive60` on untouched topology seeds while directly
measuring same-state run variability.

## Historical identity gate

The frozen topology-319 controls differ by `+2.0943421441562895` loss despite
matching topology seed 319, optimizer seed 72101, budget, scientific source,
base hash, and exact initial-parameter hash. The audit excludes recorded
scientific-source, topology, initial-state, and explicit-RNG drift. It does not
prove remote evaluator binary identity or a unique numerical cause because the
old rows lack installed-package hashes, driver/CUDA/GPU identity, XLA/cache
state, and per-evaluation/reset-state traces.

Launch is forbidden if the zero-evaluation audit finds any recorded source,
task, base, or fork mismatch. Historical missing runtime provenance is handled
prospectively: the target pod must freeze and bind evaluator-package source
hashes, normalized wheel-content/RECORD hashes, the complete raw resolved
distribution inventory, Python/OS, JAX/JAXlib/CUDA plugin and vendor-library versions,
determinism/timing-sensitive CUDA plus JAX/XLA environment, GPU
UUID/model/driver/compute capability, and a canonical runtime fingerprint before
any scored task.

The preregistered evaluator baseline is dfbench source
`e23605e0339c556ad836bc9c286e4619c236cf0dceb5a3f6d003a4851f4ea258`,
differometor source
`ce6b54f02575d4e2d377f71cae02ff300c7754ce0fce753168c5bdafed5d4ec3`,
and their combined package/source fingerprint
`96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.
The normalized RECORD identities exclude installer markers and generated
bytecode while retaining the wheel-declared package contents, so the identity
is invariant to `pip` versus `uv` and Python bytecode version.
Any mismatch stops before constructing a probe Objective or creating scored work.

## Scientific matrix

- Arms: exact EXP-072 `submission48-archive20-archive60` control and exact
  EXP-072 `parallel8-archive20-archive60` candidate.
- Untouched topology seeds: 320, 321, 322.
- Optimizer seeds: 75101 and 75102 on every topology.
- Budget: 600 scored wall-clock seconds per arm.
- Primary matrix: six paired comparisons, 12 arms total.
- Exact repeat: repeat topology 320 / optimizer 75101 for both arms, producing
  two additional rows. It uses the reverse arm order from the primary pair.
- Order is counterbalanced across the six primary pairs: three control-first
  and three parallel-first pairs.
- Every result is keyed by exact task ID, topology seed, optimizer seed,
  replicate, arm, campaign/scientific source, base/fork hashes, evaluator and
  runtime fingerprints. Existing result bytes may only be reused if all fields
  validate exactly.

The repeated pair is not a seventh independent topology/optimizer sample. It is
used only to quantify same-state run variability and consistency.

## Frozen terminal gate

Let delta be candidate loss minus control loss; lower is better. Promotion of
parallel-8 within the research plan requires all of:

1. At least 4 of 6 primary pair wins.
2. Median primary delta at most `-0.20`.
3. Negative topology-mean delta on at least 2 of 3 topology seeds.
4. Worst primary harm at most `+0.75`.
5. Candidate/control evaluation-count ratio at least `1.80x` in every primary
   and exact-repeat comparison.
6. Both the primary and exact-repeat topology-320/75101 deltas are negative.
7. Absolute primary-versus-repeat delta difference at most `0.75`, and the
   within-arm loss spread across the exact repeat is at most `0.75` for each arm.
8. Every row has the same bound runtime/evaluator fingerprint, zero pre-clock
   Objective evaluations, a strict scored clock, a finite feasible archive,
   the exact preregistered source/base/fork/task identity, a complete monotone
   best-so-far wall-time/equal-evaluation trace, and reset time/evaluation/archive
   diagnostics.

Any failed condition stops the family. A pass authorizes only the statement
that parallel-8 passed this replicated 10-minute research gate. It does not
authorize a four-hour run, another population size, submission promotion,
Codabench, W&B, or latenttrace mutation.

## Infrastructure and cost gate

- Provider: one secure RunPod `NVIDIA A100-SXM4-80GB`, 80 GB class, exact pod
  name and ID, exact configured image tag, and exact price gate.
- All commands use the future-only resilient remote-task wrapper over the
  frozen v1 executor. Nonzero-worker and deadline rows must be fetched,
  exact-hash verified, and durably preserved before cleanup; unresolved remote
  state denies cleanup.
- Provider `--terminate-after` is mandatory. The hard campaign window is 3 h
  20 min and maximum projected campaign cost must be at most `$5.50`, including
  configured container storage. Projected account balance after maximum cost
  and ambient spend must remain at least `$4.00`.
- A live balance/spend/stock snapshot is required immediately before creation.
  Any failed identity, runtime, stock, price, cap, balance, or remaining-time
  check stops before creation or before the next task.
- Cleanup is exact-ID/name only. Frozen EXP-070--074R, submissions, Codabench,
  W&B, and latenttrace are immutable and out of scope.
