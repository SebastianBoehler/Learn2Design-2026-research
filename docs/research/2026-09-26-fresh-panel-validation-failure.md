# Fresh public panel: four complete controls, no paired H result

Observed September 26, 2026, after the four control jobs ended at 15:21–15:22
Berlin. This note records an execution and validation failure, not an H versus
submission-213 comparison. The [frozen protocol](../../lab/fresh_panel/preregistration.md)
specified four fresh public 3×3 topologies, each with a submitted-policy S
control followed by H for 14,400 scored seconds.

## Exact outcome

The four S jobs 2917671, 2917675, 2917679 and 2917683 all ended `FAILED 1:0`.
Their H smoke/full successors were cancelled by their registered `afterok`
dependency chains; no H science scored. The four initial zero-evaluation smokes
completed `0:0`. The [deployment](../../run_data/fresh-panel/deployment.json)
contains all 16 exact IDs, source `3af0ffbd50c741e40eb7c8f4cf253c8f0225eb4f5c315d8dc64b1d9c74b8f22b`.

All four optimizers reached more than 14,400 scored seconds and wrote complete
curves and `result.json` rows with `status=success`. The worker then called the
frozen post-run validator. At `lab/fresh_panel/validate.py:22` it evaluated
`row['identity']['problem_spec']`, but `parallel_context.prepare` supplies an
identity with base hash and seeds and no `problem_spec` member. Thus every
control raised `KeyError: 'problem_spec'` after scoring, causing its Slurm job
to exit nonzero and blocking H. Earlier GPU out-of-memory diagnostics appear in
stderr, but the recorded full curves show those messages were not the terminal
exception. No job was retried or replaced.

| Public lane | S job | Scored seconds | S feasible loss |
|---:|---:|---:|---:|
| 0 | 2917671 | 14,401.276 | 0.177908 |
| 1 | 2917675 | 14,401.490 | 0.107397 |
| 2 | 2917679 | 14,402.226 | 0.181263 |
| 3 | 2917683 | 14,402.089 | 0.169773 |

These four S endpoints are **independently audited raw observations**, not
successful campaign-arm receipts. The [failure retention receipt](../../run_data/fresh-panel/failure-retention-20260926.json)
binds exact terminal accounting and local SHA-256 manifests for 1,257 raw
files (112,159,015 bytes), plus the matching allocation identity and logs.
The independent audit checked frozen source, assignment, base hash, S fork,
zero scored entry, complete clock and curve, feasible endpoint, evaluation
count, method traces, raw file hashes, and auxiliary-array schema. The frozen
validator did not issue `validated.json`, so its official gate failed.

## Decision

There is **no H−S paired endpoint** on any of these four cases. The campaign
cannot establish whether H transfers better or worse than submission 213, and
its four S numbers alone should not be compared to official Round 3 scores.
The next iteration should first correct and test the validator against an
actual zero-evaluation identity record, then freeze a new source and obtain a
new campaign authorization before any replacement scoring. These registered
chains remain terminal and unchanged.
