# EXP-083 interim first-gradient divergence

Observed September 4 at 22:20 CEST; campaign still running. This is a diagnostic
finding from two traced repeats, not a final campaign outcome or performance gate.

RunPod `mvig8wiq9mdgzq`, A100-SXM4-80GB. Exact submitted optimizer, topology 320,
optimizer seed 75101; separate Python processes and compilation caches. Runtime
and evaluator fingerprints match across these rows. Initial parameter hashes
match the frozen fork; initial loss is exactly `8.47845142456502` in both.

- First gradient differs at evaluation **1**: 79 of 195 coordinates differ;
  maximum absolute difference `7.105427357601002e-15`, L2 `1.2836085120419545e-14`.
- First parameter hash difference occurs at evaluation **2**.
- First recorded scalar loss difference occurs at evaluation **3**.
- The first scheduled archive reset is at 60 scored seconds, later than this
  divergence. Initial-state mismatch and reset scheduling do not explain its onset.

The first varying measured quantity is the gradient evaluated at identical input
parameters. The responsible evaluator/XLA/CUDA operation has not been localized.
Equal runtime fingerprints do not prove bitwise determinism or exclude unrecorded
execution differences. Instrumentation is inside the clock; retain the plain arm
for assessing observation effects. Do not infer a new optimizer's performance.

## Evidence

Local raw root: `run_data/exp083/evidence/results/`.

| Row | SHA256 |
|---|---|
| `0-traced.json` | `889085dc220650fe8060419ab4cf4cbdf2e37b00b9e789f4df4c1588f3ca5016` |
| `1-traced.json` | `4143c530ca646346a251046ae6376a0ffbb6f205bd2fc3fbaf0304d3caa81830` |

Remote/local checksums match. Offline validation recomputes hashes from observed
arrays, checks observed losses against trace events, and validates frozen
base/fork/control and clock semantics. Reproduce first divergence with
`python -m lab.analysis.exp083 run_data/exp083/evidence/results`.

Finish the preregistered matrix or its resource cutoff. Report variation across
all completed rows, including plain runs, without selecting attractive repeats.
