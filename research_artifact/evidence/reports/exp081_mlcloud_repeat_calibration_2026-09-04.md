# EXP-081 ML Cloud repeat calibration

Date: 2026-09-04

Decision: `measurement_calibration_only`

E1 authorized: no

## Outcome

EXP-081 completed one scientific campaign end to end on the Galvani A100 lane:

1. the zero-evaluation probe was scheduled and completed;
2. the scientific job was scheduled and completed;
3. all three frozen 300-second repeats produced durable raw rows;
4. remote results were fetched and their hashes matched locally;
5. the raw rows and summary were independently validated locally; and
6. only then was the exact remote campaign root removed.

This verifies the operational loop needed for later ML Cloud experiments. It
does not imply that every future scientific task will pass, eliminate normal
queue delay, or authorize a follow-up experiment.

## Frozen identity

- Experiment: `EXP-081-m0-submission48-repeat-calibration`
- Git commit: `eb0a05383467cdfab3273cda322885018a98d190`
- Campaign source fingerprint:
  `bf01c029a5ca3cc873a99c0c864b678139e87b1353f1b110c8356b554f600da8`
- Submission-48 control SHA-256:
  `97e45c58c4a5137b04920aaa53e6db0f80ec70ba886aa5d68b871ddc7c8a44c8`
- Evaluator fingerprint:
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`
- Topology seed: `320`
- Optimizer seed: `75101`
- Base hash:
  `7336b798e0c6f3504af1158f6b8c3bfc903362cb0cb9281d7cb94ac005e9b35e`
- Fork-state fingerprint:
  `f0c4dcd485020d38e6d8c7d0e131979f3a24f91758dcfe092d9ade39bbd74479`
- Runtime lane: `galvani`, account `gehler`, partition `a100-galvani`, QoS
  `normal`, one `NVIDIA A100-PCIE-40GB`.

Scientific identity fields remained hard validation gates. Full runtime
fingerprints include allocation-specific node, GPU UUID, and bus data, so they
were retained as provenance rather than required to match across separate
probe and science allocations. All three repeats within the science allocation
had runtime fingerprint
`c5df87d8d726653f33b8de8ee93ef9937a20991063ed7bdfd3c6b63e40ecb794`.

## Infrastructure history

The first science job, `2847000`, stopped before its first Objective evaluation
because the initial implementation treated the allocation-specific full runtime
fingerprint as a cross-allocation equality gate. The preregistration records the
infrastructure-only amendment: record full provenance while enforcing the
scientifically meaningful identities. No task, budget, estimand, or decision
rule changed.

The successful jobs were:

| Task | Job | Node | Scheduler elapsed | State | Exit |
|---|---:|---|---:|---|---|
| zero-evaluation probe | `2847075` | `galvani-cn207` | `00:02:33` | `COMPLETED` | `0:0` |
| three-repeat science run | `2847087` | `galvani-cn232` | `00:21:07` | `COMPLETED` | `0:0` |

The science job waited from `17:20:31` until `17:36:00` for Slurm allocation,
then ran until `17:57:07`. That queue wait was scheduler availability, not a
delayed experiment start encoded by the project.

## Scientific rows

Each repeat ran in a fresh Python process with a fresh Objective and task-local
JAX cache. All rows began at zero evaluations, recorded one trace event per
evaluation, reached at least 300 scored seconds, and produced a finite feasible
result.

| Repeat | Terminal evals | Scored seconds | Wall seconds | Equal-clock best loss |
|---:|---:|---:|---:|---:|
| 0 | 873 | 300.044926 | 375.911948 | 0.944503 |
| 1 | 875 | 300.343530 | 375.092122 | 4.723350 |
| 2 | 871 | 300.036735 | 374.477119 | 1.283736 |

At the frozen 300-second cutoff, mean best feasible loss was `2.317196` and
spread was `3.778847`. At the common evaluation count of 871, losses were
`0.974702`, `4.723350`, and `1.283736`; mean was `2.327263` and spread was
`3.748647`. These are descriptive repeat-calibration statistics, not an arm
comparison.

## Retrieval and validation

The local evidence manifest records three raw-row hashes and the summary hash
`9ea90f9ce59d87d8352d40f446d1c8f7b5e66c7812de1804ccb022e8af18806d`.
Remote and local hashes matched. Independent local recomputation reproduced the
durable summary, including both frozen estimands. The minimum scored duration
was `300.036735` seconds and the minimum trace length was 871.

The ignored local evidence root is
`run_data/exp081_m0/mlcloud/exp081-m0r1-20260904-bf01c029/`. Its manifest,
terminal-accounting, and cleanup rows preserve the exact operational evidence
without turning allocation-specific metadata into a scientific run gate.

## Cleanup

Cleanup occurred at `2026-09-04T18:10:28+02:00`, after result retrieval and
validation. The exact remote root
`/mnt/lustre/work/gehler/gfh527/learn2design/exp081-m0r1-20260904-bf01c029`
is absent. Jobs `2847075` and `2847087` are absent from `squeue`, while `sacct`
still reports both as `COMPLETED|0:0`. The two immutable nonce tombstones remain
present with their recorded hashes.

## Decision boundary

The intended operational foundation is now verified for this Galvani workflow:
schedule, execute, retrieve, validate, and clean up after evidence is safe.
EXP-081 does not authorize E1, another Objective run, a long run, a submission
mutation, Codabench, W&B, or performance promotion.
