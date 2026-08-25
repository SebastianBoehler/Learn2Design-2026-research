# UIFO 10x exact simulator accelerator design

Status: proposed and approved in chat; awaiting written-spec review

Date: 2026-08-25

Scope: separate development and upstream-ready backend, not submission integration

## Objective

Build an exact experimental UIFO simulation backend that reduces warm batch-1
`value+gradient` latency on an H100 from the measured `260 ms` reference to at
most `26 ms` while preserving numerical outputs and optimizer decisions across
unseen public topologies.

The target excludes throughput gained by evaluating independent candidates in a
batch. Batch-16 already provides `3.16x` reference throughput, but it does not
accelerate a sequential Adam step.

## Evidence motivating the design

The frozen H100 profile in
`run_data/profiling/h100_campaign/GPU_PROFILE.md` found:

- batch-1 forward median: `309 ms`;
- batch-1 value+gradient median: `260 ms`;
- LU factorization: `82.8%` of recorded forward GPU time and `89.9%` of
  value+gradient GPU time;
- four dominant `getrf` sites in both compiled programs;
- batch-32 throughput nearly saturated while temporary memory reached
  `56.2 GiB`.

The structural profile found 701-767 dimensional signal matrices with about
`0.45%` structural density and roughly `1.2%` density after ordered sparse LU
fill. The sparsity pattern is fixed for a given topology and system family while
the numerical values change with parameters and frequency.

These measurements make dense complex128 LU the only demonstrated bottleneck
with enough Amdahl headroom for a 10x attempt.

## Success contract

### Performance

- Hardware: one NVIDIA H100 SXM 80 GB with the official CUDA 13 class of stack.
- Primary metric: synchronized warm batch-1 `value+gradient` median.
- Reference: untouched Differometor 0.0.5 through the same UIFO objective.
- Candidate: `simulate_fast` through the same objective computation and inputs.
- Repetitions: one warm call followed by at least five timed synchronized calls.
- Transfer set: ten untouched public size-3 topology seeds.
- Gate: geometric-mean speedup at least `10x`, with no topology below `8x`.
- No batching, compilation exclusion asymmetry, dense fallback, or failed row may
  contribute to the speedup claim.
- Compilation time and peak temporary memory are reported separately.

### Numerical parity

Every tested point must pass before any performance row is accepted:

- loss and auxiliary floating-point values: `rtol=1e-8`, `atol=1e-9`;
- feasibility: exact Boolean equality;
- all candidate and reference outputs and gradients finite;
- gradient relative norm error at most `1e-7`;
- gradient cosine at least `1 - 1e-8`;
- identical ordering for every candidate pair whose reference losses differ by
  more than the loss tolerance; reference ties must remain within tolerance;
- one-step Adam update direction and norm within the gradient tolerances;
- for the first 32 Adam steps, matching feasibility decisions and feasible-
  archive indices, with per-step losses within the loss tolerance.

Byte equality is not required. Previous identical reference executions have
shown byte variation despite functional agreement at these tolerances.

### Transfer points

Each topology is exercised at:

- the bounded midpoint;
- deterministic bounded random points;
- real optimizer checkpoints;
- small perturbations around checkpoints;
- finite points near observed feasibility boundaries.

Development seeds and transfer seeds are fixed before tuning and remain
disjoint. Raw results retain topology seed, point identity, source hashes,
backend versions, and hardware identity.

## Non-goals

- Do not modify the installed or vendored reference `simulate()` path.
- Do not integrate the backend into the competition submission.
- Do not import or monkey-patch Differometor from submitted code.
- Do not use mixed precision, a learned surrogate, approximate feasibility, or
  a silent dense fallback in the initial design.
- Do not count batch throughput as sequential speedup.
- Do not optimize carrier solves before the dominant signal path passes.

## Architecture

New reusable work lives under `lab/simulator_fast/`. Files remain focused and
below the repository's approximate 300-line limit.

### `SparsePattern`

An immutable description of one topology/system-family matrix pattern:

- matrix dimensions;
- CSR row offsets and column indices;
- deterministic reordering configuration;
- batch/frequency count;
- SHA-256 structural fingerprint.

Pattern construction is instance-independent for a fixed public topology. A
test-only dense extractor may establish the oracle pattern, but the benchmarked
path must assemble CSR values directly and must not materialize a dense matrix.

Any index or pattern drift is an error. It never triggers a fallback.

### Native cuDSS extension

A small C++ XLA-FFI extension links against pinned
`nvidia-cudss-cu13==0.8.0.10` runtime libraries.

cuDSS is selected because its documented interface supports:

- general complex-double CSR matrices;
- a uniform batch of matrices sharing one nonzero pattern;
- separate analysis, numerical factorization/refactorization, and solve phases;
- multiple right-hand sides;
- numerical pivoting and iterative refinement.

The native boundary receives the complete frequency batch in one call. It does
not rely on applying `vmap` to individual opaque FFI calls.

Symbolic analysis is keyed by the structural fingerprint and retained in the
stateful FFI lifecycle. Numerical values and factors are refreshed for every
parameter point. Native failures return explicit XLA errors with no plausible
output buffer.

### JAX solve primitive

The public Python seam is conceptually:

```python
sparse_solve(values, rhs, pattern) -> solution
```

The primitive supports vector and multi-right-hand-side inputs. A custom VJP
implements the exact linear-solve adjoint under JAX's complex cotangent
convention. For `x = A^-1 b`, the backward path solves the conjugate-transposed
system and propagates cotangents for `b` and the stored nonzero values of `A`.

The first correct version may perform an independent sparse transpose solve.
Factor reuse for forward and adjoint solves is allowed only after the independent
path passes parity, and the measured benchmark includes whichever behavior is
actually executed.

### `simulate_fast`

`simulate_fast` mirrors the reference simulation contract while replacing only
the large signal-system solve seam. It performs:

1. direct sparse numerical-value assembly;
2. uniform-batch numerical factorization;
3. reuse of each numerical factorization across the dependency-ordered signal,
   conjugate-transpose noise-weight, and covariance solve phases;
4. the unchanged downstream carrier, signal, noise, sensitivity, penalty, and
   feasibility calculations.

Carrier acceleration, mixed precision, and topology-specific block elimination
are separate future designs.

### Benchmark runner

The benchmark runner owns no solver logic. It:

- invokes reference and candidate public seams;
- synchronizes every timed result;
- validates parity before accepting timing;
- writes one atomic raw JSON row per topology/point/path;
- produces a derived gate report from raw rows;
- records package, CUDA, GPU, source, pattern, and fixture fingerprints;
- captures batch-1 XPlane/Chrome traces for both paths.

## Data flow

```text
public topology
  -> frozen system-family SparsePattern + fingerprint
  -> bounded parameter point
  -> direct CSR value assembly for every frequency
  -> one uniform-batch cuDSS analysis/factorization per matrix family
  -> dependency-ordered signal, adjoint-weight, and covariance solves
  -> signal/noise outputs
  -> unchanged UIFO diagnostics, loss, and feasibility
  -> custom-VJP adjoint solve
  -> parity gate
  -> accepted timing row
```

The untouched dense reference follows a separate branch from the same frozen
topology and parameter identity. Candidate output is never used as its own
oracle.

## Verification seams and vertical slices

Tests observe four approved public seams:

1. `SparsePattern`: reconstructs the reference matrix and rejects drift.
2. `sparse_solve`: matches independent dense solutions and gradients.
3. `simulate_fast`: matches carrier, signal, noise, diagnostics, loss,
   feasibility, and gradients.
4. Benchmark runner: rejects timings on any parity or identity failure and
   persists authoritative atomic JSON.

Implementation proceeds as vertical red-green slices:

1. Freeze independent oracle fixtures and make the parity reporter fail.
2. Reconstruct exact CSR matrices and pass structural identity tests.
3. Add one complex128 sparse solve, then multi-right-hand-side behavior.
4. Add the adjoint/custom VJP and pass gradient tests.
5. Integrate only the signal solve in `simulate_fast`.
6. Pass decision and short-trajectory parity locally.
7. Run the authorized H100 transfer benchmark.

Tests do not mock cuDSS internals or recompute expected values using the
candidate implementation.

## H100 campaign boundary

The user's “approve and benchmark” authorizes one bounded H100 correctness and
benchmark campaign after every platform-independent local gate passes. Native
GPU parity is the first billed stage and must pass before transfer timing runs.

Before billing:

- freeze source and fixture hashes;
- run a deployment-faithful local/container smoke;
- recheck live balance, exact H100 offer, image, CUDA version, rate, and absence
  of unrelated pods;
- preregister exact pod name, maximum duration, transfer seeds, and commands.

During the campaign:

- use one exact pod ID;
- arm provider auto-termination and a local exact-ID watchdog;
- do not touch network volumes, W&B, Codabench, submissions, or other resources.

Afterward:

- synchronize raw rows, logs, traces, binaries, and manifests;
- verify every remote/local SHA-256;
- delete the exact pod and confirm an empty scoped pod list;
- report settled balance delta.

## Failure and pivot policy

The sparse-first path is rejected if it cannot pass numerical/decision parity or
the cross-topology speed breadth gate. A failed sparse path remains useful
negative evidence but is not renamed a success through a kernel-only result.

If rejected, topology-generated block/Schur elimination becomes a new design
with its own approval. Mixed precision, relaxed tolerances, and dense fallback
are not added to this design after seeing results.

## Risks

- Ill-conditioned q systems may make sparse pivot choices disagree with dense
  LAPACK despite small residuals.
- Sparse direct solvers can underutilize a GPU on 700-dimensional matrices;
  the 50-frequency uniform batch is essential to the performance hypothesis.
- Stateful native resources must be safe under repeated JIT execution and must
  not reuse numerical factors across different parameter values.
- A mathematically correct complex VJP can still disagree with JAX conventions;
  the dense oracle gradient is authoritative.
- The local profiling image used Ubuntu 24.04 while the evaluator specifies
  Ubuntu 22.04. The final benchmark image must close this environment gap.

## Deliverables

- focused `lab/simulator_fast/` Python and native modules;
- behavior tests under `lab/tests/`;
- frozen parity fixtures with source hashes;
- atomic local and H100 benchmark rows;
- a hash-verified H100 trace bundle and gate report;
- an upstream-oriented technical report stating both accepted and rejected
  claims.
