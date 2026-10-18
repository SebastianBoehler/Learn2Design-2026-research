# UIFO 10x Exact Simulator Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use
> superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to execute this plan task-by-task.

**Goal:** Build and benchmark a separate exact sparse UIFO backend that reduces
warm sequential H100 value-plus-gradient latency from about 260 ms to at most
26 ms across unseen topologies without changing numerical or optimizer
decisions.

**Architecture:** Preserve Differometor as the dense oracle. Assemble the fixed
signal-system sparsity pattern directly, send each 50-frequency complex128
uniform batch to cuDSS through one JAX/XLA FFI primitive, and use implicit
linear-solve differentiation for gradients. Accept timings only after layered
solver, simulator, feasibility, gradient, ranking, and trajectory parity gates
pass.

**Pinned stack:** Python 3.12, JAX/JAXlib 0.9.0.1, dfbench 0.3.3,
Differometor 0.0.5, C++17, CMake, nanobind 3.0.0, cuDSS 0.8.0.10, CUDA 13,
and H100 SXM 80 GB.

**Approved design:** [2026-08-25-uifo-10x-exact-simulator-design.md](../specs/2026-08-25-uifo-10x-exact-simulator-design.md)

## Frozen acceptance contract

- Primary metric: synchronized warm batch-1 value plus gradient; batching does
  not count toward 10x.
- H100 gate: geometric mean at least 10x across transfer topology seeds 201-210,
  with no topology below 8x.
- Development seeds are 42, 180, and 181; transfer seeds remain sealed until
  the source freeze.
- Loss and aux: `rtol=1e-8`, `atol=1e-9`; feasibility exactly equal.
- Gradient relative norm error at most `1e-7`; cosine at least `1 - 1e-8`.
- No mixed precision, learned surrogate, dense fallback, submission
  integration, W&B, or Codabench mutation.
- Raw atomic JSON and source, fixture, environment, pattern, binary, and pod
  fingerprints are authoritative.
- No pod is created until every platform-independent gate and the
  deployment-faithful container preflight passes.
- A paid-stage failure closes the campaign. Code or threshold changes require a
  new checkpoint and separate approval before another paid launch.

## Execution order

1. [Phase 1: protocol, patterns, and fixtures](2026-08-25-uifo-10x-exact-simulator-phase-1-foundations.md)
   freezes the contract and independent dense-oracle evidence.
2. [Phase 2: sparse assembly, cuDSS, and differentiation](2026-08-25-uifo-10x-exact-simulator-phase-2-native-integration.md)
   builds the exact complex128 backend.
3. [Phase 3: simulator parity and benchmark gates](2026-08-25-uifo-10x-exact-simulator-phase-3-parity-benchmark.md)
   proves numerical and optimizer-decision transfer before timing acceptance.
4. [Phase 4: H100 orchestration and sealed transfer](2026-08-25-uifo-10x-exact-simulator-phase-4-h100-campaign.md)
   runs the one authorized paid campaign, verifies hashes, deletes the exact
   pod, and reports accepted or rejected evidence.

Each checkbox is a small test-first step. Execute phases in order; do not expose
transfer seed results to implementation work, and do not proceed past a failed
gate.
