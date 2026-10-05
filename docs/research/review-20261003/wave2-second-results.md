# W2 second initial panel and first repeat pair — October 4, 2026

At08:48:20 Berlin, four additional full14400-second arms validate remotely and
reproduce exactly with their own frozen validator locally. W2 has8 of16 full
arms complete; the original campaign has24 of64. Allfour W2 lanes and manager
remain RUNNING, with no allocation or wave closure. W3/W4 managers remain PENDING.
Keep the approved October7 schedule and full horizons.

## Complete initial panels

| Fresh case / optimizer seed | N | SGR | NP |
|---|---:|---:|---:|
| W2L1 /303101 | 0.16345920015462073 | **0.1619679953448316** | 0.17773883078655664 |
| W2L2 /303102 | **0.35785467324170567** | 0.36422431476968653 | 0.43376835332054625 |
| Two-topology equal-weight mean | **0.2606569366981632** | 0.2630961550572591 | 0.30575359205355146 |

Lower is better. W2L2 is unfiltered fresh topology117353019,
base6fc07d0f68cbda4be4941b6b7c42d92c048997659e5221dcda851d6db0b13a75.
N beats SGR by0.006369641527980863 on L2; SGR narrowly won L1. These two
initial contexts do not establish a population ranking. Do not add the repeat
as a third topology or impute later contexts.

## Separate W2L1 repeat pair

Optimizer403101 uses the same W2L1 topology1915248906/base625e15ee9519b32c07f0df7a128be237e9f77d6cfb8f285177caa4043a1ff9ae.
N0.19655275476934278 beats SGR0.3203874935036373 by0.12383473873429454.
This reverses the initial-seed ordering on this topology. Averaging the two
seeds within this one topology gives N0.18000597746198177 versus
SGR0.24117774442423445. NP has no second seed. Keep initial two-case,
repeat-only and two-seed one-case summaries separate. Seed, wall-clock and
allocation differences remain; this pair does not isolate their contributions.

N(L2) actually returned08:23:29.146 Berlin, SGR(L2)08:35:48.693,
SGR(L1 repeat)08:37:16.377 and NP(L2)08:45:57.046. N(L2)'s best arrived
**1.527 seconds before the horizon**. SGR(L2)/NP(L2) bests arrived163.377/72.302
seconds before it. Preserve full horizons; prefixes do not reject a family.

SGR(L2) recorded8 models,4 actual trials,150.049 probe seconds and0 accepted
proposals. SGR(L1 repeat) recorded5 models,4 actual trials,151.008 probe seconds
and0 accepted proposals. Allnine completed SGR science arms across W1/W2 have
zero accepted proposals. Full-policy ordering does not show insertion benefit
or component causality. The separate F5 short qualification is not pooled here.

## Retention and next stages

[New retention receipt](../../../run_data/october3-20261003/retention-20261004T0648/receipt.json)
hash-verifies67 new result/driver files and4 own frozen validations. Together
with the earlier0236/0306 snapshots,127 W2 science result/driver files and8
validated arms are retained. [Analysis](../../../run_data/october3-20261003/analysis-20261004T0650/analysis.json)
reconstructs8 complete curves with exact endpoints and zero new Objective calls.
The earlier0648 analysis directory records an attempt made before transfer
completed; it has no result and remains preserved. The fresh0650 analysis is valid.

![Eight complete W2 curves; initial and repeats remain separate](../../../run_data/october3-20261003/analysis-20261004T0650/complete-curves.png)

[Runtime retention](../../../run_data/october3-20261003/wave2-runtime-retention-20261004T0650/receipt.json)
hash-verifies75 control/runtime files including earlier overlaps. Actual frozen
A100/4CPU/32GiB-request checks pass allfour current stages with zero entry
Objective evaluations and source-bound clock/runtime markers. At08:50:23 Berlin:

| Running stage / exact job | Actual scored start | Projected full horizon, before return/validation |
|---|---|---|
| N W2L3 /2939073 | 08:27:58.624 | 12:27:58.624 |
| SGR W2L3 /2939074 | 08:40:11.204 | 12:40:11.204 |
| SGR W2L2 repeat /2939072 | 08:41:35.152 | 12:41:35.152 |
| NP W2L3 /2939075 | 08:50:18.385 | 12:50:18.385 |

All times October4 Europe/Berlin. N/SGR/NP L3 optimizer303103 is separate from
repeat403102. W2 finish bound remainsOctober5 10:00. Exact source2c174791...,
identities, nonces, packages and submitted366 remain unchanged. W1 total
239068GPU seconds is closed; W2 final allocation accounting is still open.
The separately authorized [fifth lane](fifth-lane-relaunch-20261004.md) runs its
first science arm after fresh validated qualification. No retry, replacement,
cancellation, upload, commit/push or cleanup occurred.


[Repository and retained-evidence audit](../../../run_data/october3-20261003/wave2-second-audit-20261004T0650.json)
passes2,149 tests with three expected fixture warnings. Artifact, doctor,
23-campaign graph, source/hash, submitted366, all8 trace endpoints, compilation
and diff checks pass. No new Objective calls were made during reconstruction.


October4 09:18 Berlin operational follow-up: SSH authentication now rejects
both exact observers with `Permission denied (keyboard-interactive).` Current
scheduler state cannot be refreshed. Cluster managers operate independently;
new evidence is remote-retained/local-pending, with contents unverified locally.
No job was resubmitted, cancelled or changed. Refresh interactive SSH/MFA to
resume observation. See the [failure receipt](../../../run_data/october3-20261003/observations/ssh-blocked-20261004T0718.json)
and current STATUS for the last confirmed states.


October4 10:28 Berlin access follow-up: human SSH/MFA reauthentication restored
both exact observers. W2 manager/allfour GPU lanes and FIFTH3 manager/GPU are
RUNNING; W3/W4 remain PENDING. No new fullscience endpoint completed:24 original
arms remain validated and F5-S1 still runs its first full horizon. Source-bound
identities match; no scheduler action or new Objective evaluation occurred.
See current STATUS and its fresh reauthentication observation links.
