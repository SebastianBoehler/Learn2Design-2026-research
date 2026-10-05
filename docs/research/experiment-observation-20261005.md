# Experiment observations: scope and implementation

October 5, 2026. Local development only; no frozen campaign, source bundle,
submission or remote resource is changed.

## Evidence use and the two graphs

Current designs already use retained raw. The GADE preregistration explicitly
reviews W1–W3; the research guide routes reasoning to raw receipts. There is no
evidence from this review that current methods are designed without raw evidence.
This is not an exhaustive audit of every historical design decision.

The October 5 Overview presents endpoints, matched comparisons, repeats,
convergence and coverage. Physical and optimizer diagnostics also exist in
separate mechanism reports, including the September 28 night profile. Making
those diagnostics easier to find and compare is a reporting opportunity, not
proof that the evidence was ignored. The living paper still declares selected
evidence through September 28; updating it is a separate editorial task.

`research_artifact/catalog/current_campaigns.json` and the historical catalog
connect experiments and campaigns through documented lineage. Candidate ancestry
inside one run is a different graph. Some methods already retain proposal and
selection events; the optional native trajectory adapter records explicit
candidate ancestry, with declared coverage gaps. A campaign edge does not identify
which evaluated parent produced a child or prove that child caused endpoint gain.

## Optimizer measurements

`lab.telemetry.optimizer_health.summarize` accepts measured before/after positions,
the evaluated gradient and an explicit coordinate system. It reports actual step
sizes, raw gradient sizes/nonfinite entries, unchanged trajectories, population
spread, and supplied Adam moments/ages. Exact boundary occupancy requires declared
bounds. Raw gradients exceeding a supplied clipping threshold do not establish
that the algorithm actually clipped them after projection or masking.

It never evaluates the Objective. Host conversion still synchronizes arrays and
costs time; sampling and persistence belong inside the scored clock. Use existing
transition events or a declared periodic cadence, rather than recording every
update by default. Keep periodic and improvement-triggered summaries separate.
An actual step requires adjacent before/after update arrays: displacement between
sparse snapshots is not an optimizer step.

For GADE's existing transition schema, run:

```sh
.venv/bin/python -m lab.analysis.gradient_de_health /path/to/method-state
```

The command verifies each referenced transition hash and prints JSON. It reads
recorded timings and measures retained parent/child updates without new Objective
calls. It labels nonuniform sampling. This is descriptive profiling, not the
campaign's full source/endpoint/mechanism validator. At implementation time no
completed GADE science evidence was available locally for this reader.

## Runtime measurements for future sources

`lab.telemetry.runtime_profile.RuntimeProfile` measures an operation once and
waits through the caller's explicit synchronization callback. With JAX outputs,
use `jax.block_until_ready`; synchronous host work can use a callback that does
nothing. Label first-call setup and warmed calls separately. A first-call timer
mixes compilation and execution; isolating compilation requires an explicit
compile phase in the method's normal public API path.

```python
profile = RuntimeProfile()
output = profile.measure('first_gradient_call', operation,
                         synchronize=jax.block_until_ready)
```

Measure transfer and persistence in their own explicit phases when needed.
Phase timers report synchronized elapsed cost and process CPU time, not GPU
kernel duration. Synchronization changes execution overlap, so qualify the
instrumented source and measure observer overhead before science comparisons.

`sample_gpu(allocated_gpu_uuid, scored_seconds=objective.time_elapsed)` requests
utilization and used/total memory from only the exact allocated UUID. Resolve
that UUID from qualified allocation evidence, never a guessed device ordinal.
Sampling is explicit and timed; failures propagate. Sparse device utilization
does not establish per-kernel bottlenecks and can include other device activity.
This facility has not been exercised on a GPU in this local implementation.
No background sampler, silent fallback or campaign injection is introduced.

Persist `profile.report()` alongside the run's existing source/runtime identity.
Include persistence cost in the run clock; `observer_seconds` excludes external
persistence and caller-supplied synchronization already included in phase cost.

## Checkpoint continuation verification

The new analytic regression saves an existing active-trajectory checkpoint with
nonzero optimizer history, reloads it, and compares continuation against the same
in-memory branch. It checks losses, decisions, positions, archive, moments,
evaluation count and last update exactly. No public Objective is evaluated.

This validates serialization for that adapter under the same analytic objective
and branch clock. It does not prove split-versus-uninterrupted equivalence,
complete native/SGR/GADE resume support, stochastic controller restoration,
wall-clock equivalence or physical-objective transfer. SGR audit snapshots
explicitly remain unvalidated resume checkpoints. A campaign-level branch test
still needs scheduling, RNG, archive and charged-clock restoration, plus a
registered comparison under its own resource authority.

## Verification

Focused checks live in `lab/tests/test_optimizer_observation.py` and
`lab/tests/test_checkpoint_continuation_observation.py`. They cover measured-array
semantics, mismatches, synchronization, operation failures, exact-device identity,
hash tampering and serialized branch continuation. The GPU command contract is
tested with a test double; real GPU execution remains unverified.
