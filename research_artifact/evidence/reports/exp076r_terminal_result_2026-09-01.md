# EXP-076R terminal result

Date: 2026-09-01
Decision: `stop_naadam_family`

## Outcome

EXP-076R repaired the setup-only failure from EXP-076 without changing the
frozen scientific source. It completed the preregistered Stage-A matrix: two
primary topology/optimizer states comparing submission 48, the public-recipe
NAAdam implementation, and NAAdam plus archive20/archive60 resets, followed by
one exact repeated three-arm state. Both promotion gates failed. Conditional
p2/p4/p8 profiling was therefore not authorized or run.

The exact pod `hyrfkuk3j2sywq`, named
`learn2design-exp076r-naadam-h100sxm-20260901`, was deleted. The terminal ledger
records cleanup at `2026-09-01T21:12:42.546724+00:00`, and the exact ID and name
were absent from a post-cleanup provider query.

## Bound execution identity

- frozen scientific source:
  `5930d8c63519a44190a04c6dcff25fca13985ceb451681784bce04f7d4c92a23`
- retry controller:
  `0932ab24d1379ea7851063a95a8b0527b11b34d245a7ce20a56441a5a1913053`
- remote runtime:
  `46646984a21c8c12142fec60de4ccc5de515d038a2c61618c4f868d1306cc05a`
- evaluator:
  `96c2d637800937dd82cd91e18e55a60cabdafbd15f90fe66b9d556091dd82e68`
- accelerator: NVIDIA H100 80GB HBM3, compute capability 9.0, driver
  `580.126.09`, JAX CUDA platform `13000`
- process: CPython `3.11.14`, Ubuntu 22.04.5, Linux `6.8.0-106-generic`
- evaluator/runtime: `dfbench==0.3.3`, `differometor==0.0.5`,
  `jax==0.9.0.1`, `jaxlib==0.9.0.1`, CUDA 13 plugin/PJRT, NumPy `2.4.6`

Setup used pinned `uv==0.9.5` to create `/opt/l2d-exp076r` with Python 3.11.
All nine setup steps completed with return code zero, and both source
fingerprints were independently recomputed inside the target environment. The
zero-evaluation runtime probe matched the blocking GPU, CUDA, OS, package,
evaluator, source, base-state, and fork-state identities. Only the organizer's
advertised CPU count/model and RAM differed, so an exact organizer host is not
claimed.

## Stage-A rows

Loss is lower-is-better. Every arm ran for 270 scored seconds.

| topology | optimizer | replicate | arm | best feasible loss | evals |
|---:|---:|---:|---|---:|---:|
| 328 | 76101 | 0 | submission48 | 4.446114 | 1,102 |
| 328 | 76101 | 0 | official-naadam | 3.708647 | 1,085 |
| 328 | 76101 | 0 | reset-naadam | 4.173581 | 1,082 |
| 329 | 76102 | 0 | submission48 | 2.807730 | 1,029 |
| 329 | 76102 | 0 | official-naadam | 3.360990 | 1,017 |
| 329 | 76102 | 0 | reset-naadam | 4.359703 | 1,018 |
| 328 | 76101 | 1 | submission48 | 1.259147 | 1,099 |
| 328 | 76101 | 1 | official-naadam | 4.506553 | 1,078 |
| 328 | 76101 | 1 | reset-naadam | 4.257611 | 1,086 |

## Frozen gates

Official NAAdam versus submission 48:

- primary deltas: `[-0.7374674422, +0.5532602462]`
- primary mean delta: `-0.0921035980`; required at most `-0.20`
- worst primary harm: `+0.5532602462`
- exact-repeat delta: `+3.2474062814`, versus primary `-0.7374674422`
- effect spread: `3.9848737236`; direction consistency failed
- within-arm repeat spreads: official NAAdam `0.7979067899`, submission 48
  `3.1869669337`

NAAdam plus resets versus official NAAdam:

- primary deltas: `[+0.4649347306, +0.9987126481]`
- primary mean delta: `+0.7318236893`
- worst primary harm: `+0.9987126481`
- exact-repeat increment: `-0.2489422127`, versus primary
  `+0.4649347306`; direction consistency failed
- reset within-arm repeat spread: `0.0840298466`

Both candidate families failed. The gate sets `selected_arm` to null and every
Stage-B, long-run, population-scaling, and submission authority to false.

## Interpretation boundary

Proven: under the bound H100/runtime/evaluator and these two primary states,
official NAAdam did not meet the frozen robust-improvement rule, its exact
repeat contradicted the primary direction, and adding archive20/archive60
resets harmed both primary states. The nine raw rows are exact-hash manifested.

Not proven: a unique cause for the same-state loss spread, equivalence to the
organizer's complete host, or reproduction of the organizer's `0.590 +/- 0.057`
hidden-UIFO baseline. The public leaderboard reports a ten-hidden-UIFO mean;
these are 270-second local topology rows and are not directly comparable.

Plausible contributors include wall-clock stopping interacting with compilation
and device scheduling, and nondeterministic GPU kernels. The captured runtime,
environment, fresh task-local compilation cache, evaluation curves, and
equal-evaluation traces narrow that uncertainty but do not identify a specific
kernel or establish bitwise determinism.

The next scientific step should first quantify and control this repeat
variability, for example with multiple exact repeats and an evaluation-count
controlled lane. It should not blindly sweep p2/p4/p8 on a family that failed
its single-walker entry gate. The preregistered population variants would have
used independent walkers with separate Adam state, archive, and random-noise
keys; they do not share discoveries during optimization.

## Resource and evidence closure

- launch balance: `$16.5127208977`; projected floor: `$11.2473784319`
- hard provider deadline: `2026-09-01T21:43:09.457653+00:00`
- controller elapsed time: `3,869.379361` seconds
- estimated campaign provider cost: `$3.5420722712`; this is not claimed as a
  settled invoice
- post-cleanup balance snapshot: `$13.9778210624`, above the `$4.00` floor
- all nine result rows are exact-ID and exact-hash manifested; there are no
  failure artifacts

Frozen procedural hashes:

- authority audit:
  `38facba2269748a3911ea0162d3a19a82d6298427c0ef9093cc4350d6054eade`
- terminal campaign ledger:
  `0e8505dbd649660ec86b5882b74f8b0fa5e691ad98cc8e969024326f9e1ac1f8`
- Stage-A gate:
  `6ecf09bb0c8a1a342e6d0967f404589300e9905b40e5286b1bfe1c259021ccf3`
- setup record:
  `bc60276dff452151ceabc88fcd983454737136d02d9a0bedb1bbed4c46e4fb14`
- runtime probe:
  `9ab8c86531d92ed4f3d5017a0c371be60d96c7b1036f84fdabd1c4edf487dffb`

No Codabench, submission, W&B, latenttrace, or frozen EXP-070--076 bytes were
modified.
