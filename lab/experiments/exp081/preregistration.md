# EXP-081: M0 submission-48 repeat calibration

Status: scientific task frozen; infrastructure amendment recorded before retry.

## Infrastructure amendment: 2026-09-04

Galvani job `2847000` stopped before its first Objective evaluation because the
probe and science allocations had different full runtime fingerprints. The full
fingerprint includes physical-GPU identity and is therefore descriptive across
allocations, not a scientific equality gate. The retry records full provenance
for the probe and every repeat while retaining hard checks on source, evaluator,
device class, topology, seeds, base state, and fork state. This amendment changes
no scientific task, budget, estimand, or decision rule.

## Question and scope

EXP-081 measures how much the exact submission-48 control varies when the
topology, initial state, source, evaluator, and runtime class are held fixed and
the physical runtime instance is recorded. It is a measurement calibration, not
an optimizer entrant or a promotion gate. It does not reopen the stopped
parallel-8, NAAdam, or reset-timing families.

## Frozen scientific task

- Exact control dependency:
  `.weco/overnight_a100/submission_candidate_archive20_archive60/submission.py`, SHA-256
  `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`.
- Topology seed: `320`.
- Optimizer seed: `75101`.
- Three repeats: `0`, `1`, and `2`.
- Scored budget: `300` seconds per repeat.
- Frozen base hash:
  `7336b798e0c6f3504af1158f6b8c3bfc903362cb0cb9281d7cb94ac005e9b35e`.
- Frozen initial/fork fingerprint:
  `f0c4dcd485020d38e6d8c7d0e131979f3a24f91758dcfe092d9ade39bbd74479`.
- Frozen evaluator fingerprint:
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`.

The three repeats run sequentially in one allocation. Each repeat gets a fresh
Python process, fresh `Objective`, and empty task-ID JAX compilation-cache
directory. They must match the probe's campaign source, evaluator, device class,
base, and fork identities. Full runtime provenance is recorded per allocation
and repeat; node, GPU UUID, and PCI-bus differences do not invalidate a
compatible run. A completed prior row may only be reused if its frozen
scientific identity matches; failed or mismatched rows are never overwritten.

## Frozen infrastructure lane

- SSH alias `mlcloud-galvani`; cluster `galvani`.
- Slurm user `gfh527`; account `gehler`.
- Partition `a100-galvani`; QoS `normal`.
- One GPU, exactly `NVIDIA A100-PCIE-40GB`, one node, 4 CPUs, and 32 GiB RAM.
- Run the zero-Objective-evaluation probe before any repeat in the same runtime
  lane. The three science tasks are sequential `3 x 300` scored seconds.
- No cleanup authority exists outside exact EXP-081 campaign paths. Resource
  submission, monitoring, cancellation, and cleanup remain subject to
  `docs/operations/mlcloud.md` and the exact authorized job identity.

## Evidence contract

The probe records zero Objective evaluations and binds source, control,
evaluator, runtime, base, fork, and accelerator identities. Each raw repeat row
records every evaluation in order with evaluation count, scored elapsed time,
finite-or-null loss, feasibility, and running best finite feasible loss. The
row also records terminal evaluation count, scored and wall time, and all frozen
identities. Runtime probe, raw rows, and summary are durable JSON.

A repeat is incomplete if it drifts in identity, starts with a nonzero Objective
evaluation count, uses a nonfresh task cache, lacks a finite feasible result,
does not reach 300 scored seconds, or lacks one scalar trace event per Objective
evaluation. Any incomplete repeat stops the calibration with no summary claim.

## Frozen summary rules

Report all three repeats under both estimands:

1. Equal clock: for each repeat, select the latest completed evaluation with
   `elapsed_seconds <= 300.0`. Terminal overshoot is descriptive only and never
   substitutes for this cutoff.
2. Common evaluation count: set `N` to the minimum terminal evaluation count
   across the three valid rows and select the exact scalar event at `N` from
   every repeat.

For both estimands report each selected best-feasible loss, evaluation count,
and elapsed time, plus their mean and spreads. Do not name a winner, infer an
optimizer effect, or promote from either comparison.

## Decision

The only successful decision is `measurement_calibration_only`: three valid
identity-matched rows and the two descriptive comparisons exist. There is no
pass threshold. EXP-081 never authorizes E1, another Objective experiment, a
long run, a submission mutation, Codabench, W&B, or performance promotion.
