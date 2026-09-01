# EXP-075 terminal result

Date: 2026-09-01
Decision: `stop_parallel8_family`

## Outcome

EXP-075 completed its preregistered 14-row matrix: six fresh-topology primary
pairs plus one exact same-state pair repeated in reverse arm order. Parallel-8
passed the frozen robust-improvement and throughput checks, but failed both the
bounded-harm and exact-repeat checks. The family is rejected; no long gate,
population scaling, four-hour run, or submission action is authorized.

The exact pod `kirjzz9xpc8yo0`, named
`learn2design-exp075-replicated-parallel8-a100sxm-20260901`, was deleted. The
terminal ledger records exact cleanup at `2026-09-01T13:56:01.598721+00:00`, and
a fresh provider query found zero active pods and the exact ID absent.

## Bound execution identity

- campaign source:
  `7f2b16db01b15b54b392892736a09cbc822e837588ea6de8fa376661fda5494e`
- frozen EXP-072 scientific source:
  `301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`
- remote runtime:
  `6cd4654201384559bad6f5d22366cd0dcb8cb4ca6d540b94a0bf97d5bb95fa95`
- evaluator:
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`
- accelerator: NVIDIA A100-SXM4-80GB,
  `GPU-bc38aca7-ab7e-ef68-4a7d-bc7e9eb2b07f`, driver `580.126.16`, JAX CUDA
  platform `12090`
- process: CPython `3.11.10`, Linux `6.17.0-14-generic`, glibc `2.35`
- evaluator packages: `dfbench==0.3.3`, `differometor==0.0.5`; runtime includes
  `jax==0.9.0.1`, `jaxlib==0.9.0.1`, and the CUDA 12 plugin/PJRT packages

The target-GPU probe used zero Objective evaluations and bound all six
topology/optimizer base and fork identities before scored work. Every row matches
the probe runtime/evaluator, exact base/fork, source fingerprints, and
`preclock_eval_count == 0`.

## Primary fresh-topology matrix

Candidate-minus-control loss deltas are negative when parallel-8 wins.

| topology | optimizer | control loss / evals | parallel loss / evals | delta | throughput |
|---:|---:|---:|---:|---:|---:|
| 320 | 75101 | 4.771823 / 1,775 | 2.425519 / 3,880 | -2.346304 | 2.1859x |
| 320 | 75102 | 4.043514 / 1,761 | 2.793133 / 3,904 | -1.250381 | 2.2169x |
| 321 | 75101 | 4.069279 / 1,777 | 2.931896 / 3,944 | -1.137383 | 2.2195x |
| 321 | 75102 | 1.462113 / 1,786 | 3.001788 / 3,944 | **+1.539675** | 2.2083x |
| 322 | 75101 | 4.013918 / 1,774 | 3.096611 / 3,920 | -0.917307 | 2.2097x |
| 322 | 75102 | 1.832894 / 1,777 | 2.126028 / 3,928 | +0.293134 | 2.2105x |

Primary summary:

- wins: `4/6`
- median delta: `-1.0273448805`
- mean delta: `-0.6364274544`
- topology mean deltas: 320 `-1.7983421484`, 321 `+0.2011459075`,
  322 `-0.3120861224`
- worst harm: `+1.5396748907`
- minimum primary throughput: `2.1859154930x`

The robustness rule passed exactly at its four-win threshold, with a favorable
median and two of three topology means negative. The worst-harm rule failed
decisively because `+1.539675 > +0.75`.

## Exact same-state repeat

Topology 320 / optimizer 75101 was repeated on the same pod, under the same
source/runtime/evaluator/base/fork identities and fresh task-local compilation
caches.

| replicate | control loss / evals | parallel loss / evals | delta | throughput |
|---:|---:|---:|---:|---:|
| primary | 4.771823 / 1,775 | 2.425519 / 3,880 | -2.346304 | 2.1859x |
| exact repeat | 1.808278 / 1,768 | 3.612229 / 3,872 | **+1.803951** | 2.1900x |

The effect sign reversed. Effect spread was `4.1502550170`; within-arm loss
spreads were `2.9635453248` for control and `1.1867096922` for parallel-8. All
exceed the frozen `0.75` repeat bounds. This proves substantial same-state
same-pod run variability at the recorded identity boundary. It does not identify
a particular nondeterministic kernel or retroactively establish the unique cause
of the historical topology-319 control divergence.

## Frozen gate

| check | result |
|---|---|
| robust loss improvement | pass |
| bounded worst harm | **fail** |
| at least 1.8x throughput | pass; minimum including repeat `2.1859154930x` |
| exact-repeat consistency | **fail** |

The decision is therefore `stop_parallel8_family`. The gate explicitly sets
fresh-topology continuation, four-hour launch, population scaling, and submission
promotion authority to false.

## Resource and cost closure

- provider window: `12,000` seconds, hard deadline
  `2026-09-01T14:18:46.604781+00:00`
- controller elapsed estimate before cleanup: `10,631.677434` seconds
- controller GPU-only estimate before cleanup: `$4.69565753335`
- local GPU-plus-configured-storage estimate through confirmed cleanup:
  `$4.71330952889`
- launch-gate maximum exposure: `$5.31826484018`, below the `$5.50` cap
- launch balance: `$21.6903628561`; post-cleanup balance snapshot:
  `$16.9464606691`, above the `$4.00` floor
- observed account balance change: `$4.743902187`; this includes ambient account
  spend and is not claimed as an isolated campaign invoice

## Frozen evidence hashes

- terminal campaign ledger:
  `446b4e9c226395c74355f0c1cfb86a09c66cdfee234b4c49660eef593b49b7d1`
- gate summary:
  `208d16c84cbccf39610ba144f461d4a0a6b54c071567c34a61dc4cc18e489e3c`
- runtime probe:
  `50d176050ee7ee78f1aa97444496f4fa85a2e218f398b4345d78439e35abe0c3`
- setup record:
  `e232d54548d398b5d5565d766550e52a08b03bc164d423fca6e5512bba410605`
- topology-319 divergence audit:
  `25822ce377caba6812622eb875abb9d831b088000dca1c6794520c9bdd775753`
- preregistration:
  `cb1b2ca33f28803595c4a4d667a5c2393b8a5d4734a3506938e1c7ca6acecf80`

The terminal ledger contains the exact task IDs, paths, byte counts, and SHA-256
for all fourteen result rows. An independent local closure audit re-hashed every
row, validated one uniform 32-field schema, recomputed the gate byte-for-byte,
and confirmed all mutation and follow-on launch authorities remain false.

No Codabench, submission, W&B, latenttrace, or frozen EXP-070--074R bytes were
modified.
