# October 2 complete J2 replication

Updated October 2, 2026 at 16:05 Berlin. **SGR wins this selected-case matched
replication:** SGR **0.3262221518**, N **0.3466378844**, NP **0.4102116863**.
All three completed their full four-hour horizons and passed their own frozen
validators. Complete stage hashes match remotely and locally; independent local
reconstruction matches with zero new Objective evaluations.
Fresh K2/K3 endpoints remain pending. This is one previously selected topology,
not evidence of a representative population mean or permission to replace N366.

## Complete matched endpoints

All three arms use topology **263691908**, optimizer seed **301003** and base
`b29d6d47a9398ef85a91938545cb4c16118933bb79ae6d074d3436bf54cd4ddb`.
Target: SSH mlcloud-galvani, cluster galvani, user gfh527, account gehler,
partition a100-galvani, QOS normal. Lower feasible loss is better.

| Method | Exact job | Feasible endpoint | Best scored seconds | Timely values / feasible samples |
|---|---:|---:|---:|---:|
| N — current submission | 2934118 | 0.34663788444018445 | 14,351.508389 | 135,432 / 114,880 |
| SGR — repaired physics-guided candidate | 2934203 | **0.32622215178910635** | 13,219.929622 | 132,739 / 111,868 |
| NP — no-probe control | 2934254 | 0.41021168627043236 | 14,265.796443 | 134,928 / 111,527 |

All three have zero excluded late samples. SGR minus N is **−0.0204157327**;
SGR minus NP is **−0.0839895345**; NP minus N is **+0.0635738018**.
All three current runtimes report EPYC7302 CPUs, unlike the earlier SGR comparison.
Nodes, GPU UUIDs, CPU affinity, start time and shared-node load remain distinct.
Matching package policies and seeds do not establish equal computational work.

## Mechanism and trajectory evidence

SGR reports **five models, zero physical trials and zero accepted insertions**.
Its three events charged **137.052097 seconds**. The first event's sensitivity
gradient took 64.308948 seconds and exhausted its event target. The second
event's constraint Jacobian took 60.019 seconds and exhausted its target.
The third event rejected four unsafe LP candidate records before a physical
trial. Rejection protected this full horizon; it did not validate insertion.
The method's `mechanism_executed=false` means its model-and-physical-trial condition
was not met in this science arm. It does not invalidate its measured endpoint.

The first event changed slot `best_x` and `best_merit` but left the live population,
moments, ages, global best, step and random key unchanged across that event.
Later events changed none of those arrays. No insertion still allows archive
changes and charged work. NP reports zero models, trials, probe events and
insertions, with its declared probe-disabled policy exercised.

| Scored cutoff | N | SGR | NP |
|---|---:|---:|---:|
| 1 hour | 0.435103 | 0.430756 | **0.428717** |
| 2 hours | **0.370200** | 0.427611 | 0.413818 |
| 3 hours | **0.362903** | 0.370914 | 0.411260 |
| Full 4 hours | 0.346638 | **0.326222** | 0.410212 |

NP's early lead and N's three-hour lead both reverse by the endpoint. All pairs
match their first 130 value/feasibility batches, then first differ around
113 seconds, before SGR's first 7200-second probe. Matching initial losses does
not prove identical coordinates. This complete-policy comparison measures
performance on this case; it cannot isolate insertion, archive refresh or probe
causality. No independent current-parent derivative check was performed.

## Prior seed remains separate

| Optimizer seed | N | SGR | SGR minus N |
|---|---:|---:|---:|
| Previous 101003 | 0.3945462163 | 0.3432410081 | −0.0513052082 |
| New 301003 | 0.3466378844 | 0.3262221518 | −0.0204157327 |

SGR wins both observed seeds on J2. These remain two repeats on one selected
topology. Runtime differences and selection remain explicit; neither this
ordering nor its changing margin establishes hidden-case generalization.
The fresh K2/K3 equal-topology mean will be reported separately.

![Completed J2 curves with optimizer seeds separated](october2-j2-progress.png)

Both panels use timely Objective-admitted feasible minima held to 240 minutes.
The right panel contains all three complete matched endpoints. Earlier failed
infrastructure, failed qualifications and expired NP remain in accounting and
supply no performance score.

## Retention and remaining schedule

Complete retained stage files: **N 7, SGR 15, NP 9**, including each raw trace,
runtime, scoring marker, result, evidence and own validation. SGR's full event
JSON/NPZ state and NP's method summary are retained. No checkpoint files were
emitted by these arms; N emitted no method-state files. Exact sources, algorithm
packages and frozen validators remain in their own preserved bundles.
Time-stamped lane log, identity, submission and driver snapshots are retained
while the allocations continue. The first N local replay resolved the venv
symlink to base Python without NumPy; its failure is preserved. Replaying via
the venv entry path passed the unchanged validator. SGR/NP replays passed directly.

- [N closure](../../../run_data/october2-20261002/J2-N-retention/closure.json).
- [SGR closure](../../../run_data/october2-20261002/J2-SG-retention/closure.json).
- [NP closure](../../../run_data/october2-20261002/J2-NP-retention/closure.json).
- [Matched endpoints, cutoff reconstruction and runtime identities](../../../run_data/october2-20261002/J2-comparison.json).
- [SGR event state review](../../../run_data/october2-20261002/J2-SG-retention/prefix-state-review.json).
- [Plot inputs, output hashes and conventions](../../../run_data/october2-20261002/J2-plots-provenance.json).
- [Updated schedule and expected round evidence](schedule.md).

All three are scoring K2. Actual starts: N **14:54:45.977667 Berlin**,
SGR **15:57:00.298926**, NP **16:03:57.271949**. Estimated K2 endpoints:
**18:54:46 / 19:57:00 / 20:03:57**. Later K3 endpoints remain estimates.
Approved resource and finish bounds remain unchanged; no further jobs or
shortened rounds are authorized.

Repository audit: **2075 tests passed**, with three warnings. Artifact validation,
doctor, current campaign graph, compilation and whitespace checks passed.
[Audit output](../../../run_data/october2-20261002/J2-SG-retention/audit-tests.txt).
