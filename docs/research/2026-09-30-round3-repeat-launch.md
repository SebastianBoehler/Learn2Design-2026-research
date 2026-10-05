# Four second-seed N/R repeats — September 30

The user selected N/R repeats on F1 and F3 and explicitly authorized their
execution even if results arrive after the Round 3 deadline. This is optimizer
replication on outcome-selected topologies, not an independent breadth panel.

All four jobs were submitted, bound to exact controller identities and released.
At 08:57 Berlin all were pending; no science had started.

| Arm | Job | Optimizer seed |
|---|---|---|
| F1repeat-N | 2928374 | 930101 |
| F1repeat-R | 2928373 | 930101 |
| F3repeat-N | 2928375 | 930103 |
| F3repeat-R | 2928376 | 930103 |

[Immutable protocol](evidence/2026-09-30-round3-repeat-plan.json) fixes the same
N/R ZIPs, original topology/base identities, one complete four-hour scored arm
per allocation and no scientific retry. Each allocation has one A100 40GiB,
four CPUs, 32GiB host memory and 04:40 limit. Peak four GPUs; total authorized
allocation ceiling 67,440 GPU-seconds including infrastructure.

Source SHA-256:
`4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38`.
Remote root: `/mnt/lustre/work/gehler/gfh527/learn2design/round3-repeat-20260930-armed`.
Infrastructure 2928369 completed 0:0 in 70 seconds. Its predecessor source and
current worker, validator, runtime, probe and ZIP bytes were compared before
reusing its zero-evaluation qualification. No second infrastructure allocation.

The late-results amendment admits starts before 14:00 Berlin, with validation
by 18:40. Allocations starting later refuse science; they do not shorten the
horizon. Scheduler estimates currently put three lanes after admission; they
are estimates, not promised starts. No cancellation, replacement or retry is
authorized. A five-minute thread heartbeat monitors exact jobs and retains
terminal outcomes, raw and accounting with hash checks before analysis.

Decision check: compare N/R within each repeated topology, publish first-seed
and repeat-only results separately, then topology-weighted combined means.
Keep F2 unchanged and do not impute missing runs. Incomplete repeats do not
automatically reverse the complete-panel decision. Current submitted candidate
remains N (366); no duplicate or final-round upload is authorized.

Local receipts live under `run_data/round3-repeat-20260930/`: frozen
`prepared-armed/`, `runtime-reuse-qualified.json`, `launch-identities.json`,
`job-start-readback.txt` and retained infrastructure/dispatch evidence.
Control-plane tests and the complete updated suite pass: 1,821 tests.
