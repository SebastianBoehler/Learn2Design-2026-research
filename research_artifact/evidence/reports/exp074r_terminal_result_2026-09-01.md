# EXP-074R terminal result

Date: 2026-09-01  
Campaign source: `620953ff35f77fb2c973a048b1c7df03c636d5694ecaa2cc450bed44819a47e1`

## Outcome

EXP-074R recovered the missing topology-319 parallel-8 comparison, passed its
frozen recovery gate only against a newly matched control, and entered the
conditional diagnostic population screen. The population screen then failed
before a complete 8/16/32 by two-topology matrix existed. No population-scaling
gate was evaluated and no larger population was selected.

The exact pod `dr3ybs7656huvp`, named
`learn2design-exp074-detached-recovery-a100sxm-20260901`, was deleted and exact
cleanup is recorded as confirmed. No fresh-topology run, four-hour run,
submission promotion, Codabench mutation, W&B mutation, or latenttrace mutation
was authorized or performed.

## Durable recovery evidence

All rows have matching base and fork fingerprints, zero pre-clock evaluations,
and a valid strict clock.

| comparison | parallel-8 loss / evaluations | control loss / evaluations | candidate minus control | throughput ratio | decision |
|---|---:|---:|---:|---:|---|
| inherited EXP-072 control | 1.963723 / 7,496 | 1.757991 / 3,330 | +0.205732 | 2.2511x | run matched control |
| new matched control | 1.963723 / 7,496 | 3.852334 / 3,314 | -1.888610 | 2.2619x | run population scaling |

The large difference between the two otherwise identity-matched control rows is
material. The frozen gate passed, but one topology-319 comparison is not a
stable effect-size estimate. It supports testing parallel exploration further;
it does not establish fresh-topology or long-horizon superiority.

## Durable scaling evidence

Only two topology-140 rows were synchronized:

| arm | best feasible loss | evaluations |
|---|---:|---:|
| parallel-8 | 3.209398 | 3,544 |
| parallel-16 | 4.278643 | 3,920 |

Parallel-16 produced 1.1061x as many evaluations but its loss was worse by
`+1.069244`. This already exceeds the frozen `+0.75` worst-harm limit, so
parallel-16 cannot become eligible even if a second topology had favored it.
There is no durable parallel-32 row and no topology-144 scaling row.

The campaign terminated with `RemoteWorkerFailed: exit=1 result_exists=True`.
Because the failed remote result was not synchronized before exact cleanup, it
is not scientific evidence and its contents are not reconstructed here.

## Decision

- Retain parallel-8 as the only positively screened parallel arm.
- Reject parallel-16 under the frozen diagnostic gate.
- Treat parallel-32 and the overall scaling gate as unevaluated.
- Do not infer fresh-topology, four-hour, or submission readiness from EXP-074R.

## Frozen local evidence fingerprints

- terminal campaign ledger:
  `966c552693e79ce57ca8101400aa4d53cfc0d272ab0519a11befc4d44382c4b4`
- recovery summary:
  `0217d4dfde820b87bf596ec71f746508932e3d463107cebfe467f72236c5db05`
- topology-319 parallel-8 row:
  `fc44260bccf8b897ba9c93e0c6ed87df09319487b114310ab132e58a9182c1ca`
- topology-319 matched-control row:
  `f83b483a68bc0e721f4a252d8643491572dd0fe9a02de14c1657be51589d28b5`
- topology-140 parallel-8 row:
  `9aa229459d22f41ecf4b4303447bd15169b970ae4cd32b220d08bba0deca183c`
- topology-140 parallel-16 row:
  `c993e78b3d3808ff6f3e5cfcd3289bc54a4c0b0d9705e8447d733bce523672ec`
