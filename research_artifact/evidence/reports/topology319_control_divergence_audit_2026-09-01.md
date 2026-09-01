# Topology-319 control divergence audit

Date: 2026-09-01  
Scope: frozen EXP-072 control versus EXP-074R matched control  
Objective evaluations used by this audit: **0**

## Conclusion

The divergence is real, but its unique numerical root cause is not recoverable
from the preserved historical provenance.

The audit excludes recorded scientific-source drift, task/topology drift,
initial-state drift, and ordinary RNG variation. EXP-074R imported the frozen
EXP-072 optimizer and runner helpers and required the exact EXP-072 source
fingerprint before constructing the Objective. Both controls used topology seed
319, optimizer seed 72101, the same 1,200-second budget, identical public
problem/base identity, and byte-identical initial unbounded parameters. The
single-chain control performs no random draw after that supplied initial state.

No actual source or evaluator mismatch was found. However, evaluator *binary*
identity and runtime equivalence are not proven: neither historical row records
the remote installed evaluator/package bytes, JAX CUDA plugin and vendor-library
stack, image digest, driver, GPU UUID, XLA configuration, or equal-evaluation
trajectory. The correct conclusion is therefore “identity-matched at the
recorded scientific boundary, unresolved at the evaluator/runtime boundary,”
not “randomness” and not “the scaffold changed.”

This absence is not itself a mismatch and does not trigger the user’s mismatch
stop condition. EXP-075 may pass the local identity gate only while binding all
new work prospectively to one exact remote evaluator/runtime fingerprint and an
exact same-state repeat.

## Authoritative raw comparison

Frozen file hashes:

- EXP-072 control: `a798c717109f2a6cc3e9ca450b56432acbaeb0af2353ad1c4d686d49080a06ef`
- EXP-074R matched control: `f83b483a68bc0e721f4a252d8643491572dd0fe9a02de14c1657be51589d28b5`

| field | EXP-072 | EXP-074R | result |
|---|---:|---:|---|
| topology seed | 319 | 319 | equal |
| optimizer seed | 72101 | 72101 | equal |
| budget | 1,200 s | 1,200 s | equal |
| scientific source | `301ae7a9...` | `301ae7a9...` | equal |
| base hash | `6d887ca0...` | `6d887ca0...` | equal |
| fork hash | `4a71a03e...` | `4a71a03e...` | equal |
| pre-clock evals | 0 | 0 | equal |
| best feasible loss | 1.7579914871 | 3.8523336313 | **+2.0943421442** |
| evaluations | 3,330 | 3,314 | -16 (-0.48%) |
| feasible evaluations | 1,444 | 1,016 | -428 |
| feasible fraction | 0.433634 | 0.306578 | -0.127055 |
| scored seconds | 1200.0813 | 1200.2749 | +0.1936 |
| whole optimize wall seconds | 1263.3542 | 1276.1359 | +12.7817 |
| wall minus scored proxy | 63.2729 | 75.8610 | +12.5881 |

The loss paths already differ at the first persisted wall-time checkpoint:

| scored fraction | EXP-072 best | EXP-074R best | difference |
|---:|---:|---:|---:|
| 10% | 4.463867643 | 4.800173994 | +0.336306352 |
| 25% | 4.050170067 | 4.585111172 | +0.534941105 |
| 50% | 1.851334991 | 4.012726264 | +2.161391273 |
| 75% | 1.757991487 | 3.852333631 | +2.094342144 |
| 100% | 1.757991487 | 3.852333631 | +2.094342144 |

Reset wall times are close (`240.2685/720.2390` versus
`240.2262/720.1465`), but the rows did not preserve the evaluation index,
archive loss/state hash, or parameter hash at either reset. Wall-time curves
therefore cannot establish whether equal-evaluation numerics diverged before a
reset or whether a different iteration/incumbent crossed the reset boundary.

## What is proven

1. The current frozen source checks reproduce EXP-072
   `301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`
   and EXP-074R
   `620953ff35f77fb2c973a048b1c7df03c636d5694ecaa2cc450bed44819a47e1`.
   The latter intentionally fingerprints its detached wrapper while separately
   binding the exact EXP-072 scientific source.
2. EXP-074R’s recovery runner imports EXP-072’s `make_algorithm`, base/initial
   identity helpers, curve/summary helpers, and durable writer. Its identity
   check re-hashes EXP-072 before each task.
3. The identical fork hash proves exact host-side float64 initial-parameter
   bytes before `jnp.asarray` transfers them into the runtime. Historical rows
   do not preserve the resulting device dtype/configuration. The control uses
   the supplied initialization and has no subsequent random branch or sample.
   JAX key-based random functions are deterministic functions of their keys,
   but that fact is secondary here because no post-fork draw is made
   ([JAX PRNG documentation](https://docs.jax.dev/en/latest/101/random.html)).
4. Both provisioning contracts requested one secure A100-SXM4-80GB, the same
   mutable image tag, and the same semantic package pins. This proves the
   requested contract, not the installed artifacts.
5. The optimizer is wall-clock phased and terminal. The two runs completed
   different evaluation counts and their non-scored wall-time proxy differs by
   12.59 seconds.

## Plausible, falsifiable mechanisms

These are ranked explanations, not findings of fact.

1. **Cross-pod numerical path amplified by Adam and archive reanchoring.**
   Driver, CUDA/cuBLAS/cuSolver, GPU, XLA, or installed-artifact differences can
   perturb complex linear solves/reductions, gradients, feasibility boundaries,
   and then thousands of nonlinear updates. JAX explicitly does not guarantee
   exact numerical stability across accelerator platforms or compilation modes
   ([JAX compatibility policy](https://docs.jax.dev/en/latest/api_compatibility.html#numerics-and-randomness)).
   Prediction: equal-evaluation loss/gradient/update digests differ before the
   first reset. This is falsified if those traces match through both resets.
2. **Wall-clock/reset-iteration sensitivity.** A small throughput difference can
   place a different update and incumbent at 20% or 60%, after which archive
   reanchoring permanently changes the path. Prediction: equal-evaluation traces
   match before a reset, while reset evaluation counts or archive losses differ.
3. **Compilation/cache/order contribution.** EXP-072 reached topology 319 after
   Stage A; EXP-074R ran parallel-8 before its matched control. Both pointed at a
   pod-local persistent cache, but no cache manifest or compile timing exists.
   The public warmup method returns no value on which this code explicitly
   blocks. JAX dispatch is asynchronous and host timing requires an explicit
   readiness wait to establish completion
   ([JAX asynchronous dispatch](https://docs.jax.dev/en/latest/async_dispatch.html)).
   The observed overhead difference proves conditions differed, but does not
   prove scored-clock leakage or causal effect.
4. **Same-runtime kernel variability.** Prediction: the same-pod exact repeat,
   with equal runtime fingerprints and fresh task-local caches, diverges at an
   equal evaluation index. No historical same-state/same-pod repeat exists.
5. **Version-equal package artifact drift.** The setup commands pin versions but
   do not preserve remote wheel/RECORD/source hashes. This remains possible but
   is lower-prior than the measured cross-pod/timing differences.

There is no evidence that a particular scatter used a nondeterministic atomic
collision; the relevant differometor scatter declares unique indices. A
specific nondeterministic kernel must not be claimed without an exact repeat or
equal-evaluation trace.

## Missing provenance preventing stronger attribution

- Remote `pip freeze`, wheel hashes, installed `RECORD` and evaluator-source
  hashes for dfbench/differometor/JAX/JAXlib/CUDA plugins and numerical packages.
- OCI image digest, Python patch/build, OS/kernel/glibc, host/data center, GPU
  UUID, driver, CUDA/vendor-library versions, compute capability, and JAX/XLA
  environment.
- Cache directory state/hits, compiled-executable/HLO identity, compile and
  synchronized warmup durations.
- Run start/finish timestamps in the rows.
- Equal-evaluation first loss, gradient/update digests, evaluation counts at
  wall-time checkpoints, reset evaluation counts, and archive/parameter hashes.

`campaign.json.local_packages` is local-preflight metadata. It records local
NumPy 2.5.2 while both remote setup commands requested NumPy 2.4.6, so it cannot
be used as proof of a remote mismatch or a remote match.

## Prospective protections added for EXP-075

- A zero-Objective-evaluation runtime probe hashes dfbench/differometor source,
  normalized wheel-content/RECORD and METADATA identities, the complete raw
  resolved distribution inventory, Python/OS, determinism/timing-sensitive CUDA plus JAX/XLA
  environment, exact device/GPU/driver data, and binds a canonical
  evaluator/runtime fingerprint.
- The target-GPU probe constructs every preregistered topology/optimizer state
  with zero Objective evaluations and binds its base and fork hashes before the
  runner may construct the scored task.
- Every task uses a unique fresh task-ID compilation-cache directory; every row
  must match the probe runtime/evaluator fingerprint.
- Rows add evaluation counts at wall-time checkpoints, equal-evaluation
  loss/feasibility digests, and scored time, reanchored-chain count, evaluation
  count, and archive loss at resets, using already-produced data and zero extra
  Objective evaluations. The terminal validator rejects incomplete or
  semantically worsening best-so-far traces.
- One exact same-state pair is repeated on the same pod. Contradictory pair
  signs, excessive within-arm repeat spread, or excessive effect spread fail the
  terminal gate.
- Each fetched row is exact-hash verified by the remote-task transport and its
  local SHA-256 is durably added to the campaign manifest before the next task.

Focused zero-evaluation regression used during the audit:

```text
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' \
  lab/tests/test_exp072_runner_resource.py::test_frozen_source_file_matches_actual_campaign_fingerprint \
  lab/tests/test_exp074_recovery.py::test_frozen_source_matches_detached_executor_and_scientific_dependencies
```

Result: `2 passed`.

## Prospective EXP-075 follow-up

The exact repeat added by this audit produced decisive new evidence after the
historical review was frozen. On topology 320 / optimizer 75101, under the same
pod, campaign source, evaluator/runtime fingerprints, base/fork identities, and
fresh task-local compilation-cache policy, the primary pair delta was
`-2.3463037187` while the repeated pair delta was `+1.8039512983`.

The control loss changed from `4.7718230193` to `1.8082776946` and the parallel
loss from `2.4255193006` to `3.6122289929`. Their within-arm spreads were
`2.9635453248` and `1.1867096922`, with only seven and eight evaluations of count
difference, respectively. This proves substantial same-state, same-pod run
variability at the prospectively recorded identity boundary and falsifies the
assumption that one repeated row is an exact deterministic effect estimate.

It does not identify a particular nondeterministic kernel, prove that the same
mechanism caused the historical topology-319 divergence, or recover missing
historical runtime/evaluator provenance. The historical unique root cause remains
unresolved. The terminal result is recorded in
`exp075_terminal_result_2026-09-01.md`.
