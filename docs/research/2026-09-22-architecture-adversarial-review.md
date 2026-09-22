# Architecture-search scientific and interface review

September 22, 2026. Independent physics review during implementation. No cloud
action or Objective evaluations. This document distinguishes findings from
checks still pending; it is not launch approval or a frozen source attestation.

## Findings sent to implementation owner

1. **Preserve the module suffix when extracting initialization.** The native
   reference's `_BAKED_KWARGS` constructor override and `_public_context` helper
   appear after `optimize`. Truncating the entire source at the first
   `m = jnp.zeros_like(X)` would delete both. Replace only the function body tail,
   or insert a controlled early return while preserving all later definitions.
   Require exact reference hash, a unique function-local anchor, no resume,
   and instantiated settings `n_chains=16`, `screen_pool=1024`,
   `screen_diverse=64`. Assert the screen branch ran before returning `C/merits`.
   Hash the unchanged initialization prefix and retain all screen/start arrays.

2. **Initialize scout age when its local trajectory actually starts.** The
   first inspected basin policy sets `birth=0`, but initialization consumes
   scored time. An event at clock3600 therefore gives the original chains less
   than3600 seconds of refinement. Set initial birth to adapter.elapsed and
   anchor events relative to initialization completion, or explicitly describe
   the weaker clock-based lifetime. Do not assert one-hour local refinement
   using a lifetime that includes screen construction.

3. **Population width is part of the tested architecture.** A uses the first8
   of the16 selected native starts; native and B use16. Valid whole-policy
   comparison, but not an isolated estimate of replacing Adam by L-BFGS.
   Preserve indices, all16 original starts and restart-source identities.

4. **Logit QN leaves map saturation in place.** This is a curvature/local-solver
   hypothesis, not evidence about removing the logit Jacobian. Do not call it
   L-BFGS-B or normalized-physical-coordinate search.

5. **Measure actual evaluated points.** Every line-search trial needs original
   loss and exact feasibility; an improving feasible rejected trial still
   belongs in the scored archive. Curvature pairs use accepted coordinates and
   original gradients, not clipped gradients or proposed steps that were rejected.
   Failed line searches retain their accepted states and record costs. Returning
   from budget exhaustion during a batched call must not mix partial gradients
   with a full population or treat outside-cutoff points as recorded results.

6. **All extra warmups must precede the original clock start and follow final
   space configuration.** The public warmup helpers use deterministic midpoint
   parameters and do not consume the Objective RNG/history in inspected runtime.
   A wrapper immediately before `super().start_logging()` is a suitable point
   after native `set_space_mode`. Extra warmups in an earlier wrapper may be
   discarded by later space-mode recompilation. Record setup wall time separately.
   Arbitrary custom JIT construction/evaluation cannot be moved before logging.

## Public interface and exact objective

Allowed algorithm context: `bounds`, `n_params`, `optimization_pairs`,
`problem_spec`, budget configuration and public setters before logging. All
result-producing value/aux/gradient calls follow `start_logging()`. Public raw
callable getters are also unavailable before that call. No import of
`differometor`, wrapped-problem access, internal matrix access or second problem
construction belongs in a submission implementation.

The evaluator differentiates the original total loss, including the squashed
power penalty. `p=max(P/Pmax-1,0)/(1+max(P/Pmax-1,0))`; outside feasibility its
derivative is `Pmax/P²`. It weakens at high powers and is nonsmooth at the
threshold. Aux feasibility independently checks exact raw powers against their
thresholds. Negative feasible loss is valid and zero is not an optimization
limit. Preserve the original score while any selection merit uses feasibility.

`aux['violations']` is not a signed constraint margin. A real margin uses
`power_values[group]/power_thresholds[group]-1`. The public aux callable can be
differentiated after logging to study these margins, but the present algorithms
need not add a constraint-Jacobian computation. Neither box bounds nor Armijo
decrease proves optical feasibility. Global scored archive and local acceptance
are deliberately distinct.

## Expert physics terms checked against actual UIFO code

Read-only inspection of installed `dfbench/problems/uifo/uifo_problem.py` and
`differometor/{simulate,components,utils}.py` supports the following map. This
inspection explains the model; it does not authorize those internals in algorithms.

| Concept | Actual relevance and operational limit |
|---|---|
| Interferometer transfer functions / scattering matrices | Component scattering contributions assemble carrier and sideband linear systems. Solving them produces fields and detector response. Internal matrices are not supplied by the Objective public API. |
| Quantum shot noise and radiation-pressure backaction | Quantum covariance propagation and radiation-pressure-force/optomechanical-phase couplings exist. The Objective exposes total sensitivity loss, not separately observable shot and backaction spectra. Do not infer their separate optimization from a scalar improvement. |
| Resonance conditioning | Coupled optical linear solves and response normalization make sharp sensitivity plausible. Actual bad conditioning or resonance crossings have not been measured on423/424. Gradient variation and accepted secants are accessible diagnostics; private matrix condition numbers are not. |
| Parameter identifiability / gauges | Public properties alone do not prove an exact symmetry. A tuning phase includes a frequency-dependent multiplier in the inspected simulator; guessed phase wrapping is unsafe. Prior exact squeezer gauge recentering also failed as a search intervention. |
| Power-constraint margins | Public raw powers and thresholds provide signed normalized margins. Squashed penalties do not. |
| Logit Jacobian conditioning | `dx/dz=(upper-lower)*sigmoid(z)*(1-sigmoid(z))`. This can attenuate gradients near bounds, but an optimum can legitimately lie there; Adam is not plain gradient descent under this map. |

The implemented sensitivity combines quantum, amplitude and frequency noise in
quadrature and divides by the signal response. Increasing laser power is not a
universal improvement rule: noise contributions, optomechanical coupling and
hard power feasibility interact. Introducing a physical shortcut that presumes
one noise dominates would require case-specific measured support.

Primary sources:

- [Differometor authors' repository](https://github.com/artificial-scientist-lab/Differometor)
  supplies the differentiable frequency-domain modeling context. Its advertised
  CPU-Finesse-versus-GPU speedup is not a prediction for these already-GPU runs.
- [Miao, Yang, Adhikari and Chen, Quantum Limits of Interferometer Topologies](https://arxiv.org/html/1305.3957v2),
  Sections2.1 and4: signal/noise transfer functions and correlated shot/backaction
  tradeoffs motivate jointly optimizing optical parameters. Their topologies,
  noise assumptions and cost function differ from the supplied UIFO task; its
  numerical optimum or quantum limit is not a bound on our current scores.
- [Klimesch et al., Designing physics experiments with artificial intelligence](https://www.nature.com/articles/s41586-026-10898-6)
  motivates search-space design; graph mutation remains outside this competition's
  fixed-topology action space.

## Required evidence before interpreting endpoints

Match public problem identity, topology/optimizer seeds, complete initial pool,
native reference asset and runtime class. Preserve exact original source bytes
and generated-initializer hash; source slicing requires exact-anchor tests.
Keep full cutoff curves, all initial arrays, evaluated-state evidence sufficient
to replay scores, QN accept/reject/curvature activation, and B replacement noise,
parents, births, survivor states and state-reset records.

Report candidate-minus-native on each of423/424, mean and worst harm, plus
candidate-minus-fixed proposals as secondary evidence. This is a reused,
outcome-informed development panel; historical controls remain useful but do
not establish fresh generalization. A and B are two policies tested on two
tasks, not four independent topology samples. No early quality stop justified
by one-hour ranking:423 previously had a late reversal.

## Direct implementation follow-up

Parent-owned initializer/evaluator/recorder/worker/protocol/bootstrap/coordinator
and validator subsequently appeared and were inspected. AST extraction now
preserves the native module suffix correctly. The first scout birth is now the
actual initialization endpoint, and cohort events are offset from it; finding2
is resolved in the inspected implementation.

**Reproduced blocking extraction defect:** the initial `ANCHOR` lacks its
preceding newline. Searching for eight spaces plus `m = jnp.zeros_like(X)` also
matches the later 24-space selection reset. A zero-Objective call to
`initializer_source(actual_reference)` raises `initialization anchor not unique`.
The source contains2substring matches, but only1newline-anchored match. Fix by
exact-line matching and preserve the newline before the inserted return. An
in-memory corrected extraction compiles, retains `_public_context`, and
instantiates settings `(16,1024,64,4,8)` as intended; no simulator call was made.

**Terminal schema discrepancy:** validator initially reads each shard's
`requested` mask, while recorder/evaluator at that snapshot do not write/pass it.
Record a per-evaluated-row requested flag (true for requested points, false for
actual padding evaluations), then verify accounting. This was sent immediately
to the implementation owner; fixes and regressions must precede freezing.

The inspected adapter uses only public Objective calls. Fixed padding duplicates
the final requested point and genuinely evaluates/logs it, charging all work.
Installed Objective time-cutoff semantics return without advancing eval_count
when a completed evaluation is late; the adapter's BudgetDone branch therefore
does not accidentally reuse a previous timestamp. Earlier admitted chunks of an
interrupted multi-chunk request remain in shards and the full Objective curve.
Worker derives the official result from all feasible curve entries at or before
14400 seconds, including initialization, rather than from optimizer state.

Adapter `archive` initially covers only post-initialization evaluations. This is
not an official-score error because worker includes initialization; explicitly
label its scope or seed it from the screen if future policy logic uses it as a
full-run archive. B currently has its own per-lineage archives. Suggested extra
validator assertions: reconstructed initializer hash from frozen reference,
initial1024curve entries matching retained screen losses/feasibility, and
requested/padded row semantics. Review of provenance is not a measured scientific
benefit or a GPU runtime check. Final freeze/test results remain the owner's
responsibility.

### Resolution and focused verification

The owner corrected the newline-anchored extraction and recorded the requested
mask/request identifier in every shard. Independently rerunning `load` on the
actual reference now succeeds, preserves the public-context helper and produces
the expected16/1024/64/4/8 settings without any Objective evaluation.
`test_architecture_evaluation.py` passes all7 tests: fixed-padding accounting,
partial-budget retention, late-call refusal, count corruption, multi-shard exact
replay, persistent-scout cohort preservation and QN activation against an
analytic Objective. These establish adapter/control semantics, not optical GPU
performance. No unresolved public-API or clock blocker was found in the revised
implementation inspected here; final source freeze, runtime identity and actual
initial-screen equality still need campaign verification.
