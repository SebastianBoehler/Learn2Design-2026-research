# Final four lanes and repaired SG: completed October 2

All seven exact jobs across the original campaign and its one authorized
replacement are terminal and retained. The last job, SGR **2932864**, completed
`0:0` at **04:05:30 Berlin**, ahead of the 09:00 validation deadline. All **12
complete science arms** reproduce under their own frozen validators; six short
qualifications remain separate. Both original SG failures and all unstarted
successors are preserved. No further compute is scheduled; submitted N366 stays
unchanged. Total allocated GPU time is **207,088 seconds / 57.524444 hours**,
including both failures, below the approved 80-hour cap.

**N remains the reference against B on the four-base panel. SGR is a promising
exploratory challenger on its three common bases.** Its complete policy improved
the measured mean, but no geometry proposal entered the optimizer, and its CPU
model differed. This does not establish a benefit from geometry insertion or
justify pooling repaired SGR with original SG seed replication.

## Complete initial-seed N/B panel

| Fresh base | N | B | B minus N |
|---|---:|---:|---:|
| J1 | **0.3151053846** | 0.4137861779 | +0.0986807934 |
| J2 | **0.3945462163** | 0.4008468009 | +0.0063005846 |
| J3 | 0.1589104554 | **0.1324681250** | −0.0264423304 |
| J4 | **0.1747569658** | 0.4140422373 | +0.2392852715 |
| Four-base mean | **0.2608297555** | 0.3402858353 | **+0.0794560798** |

N wins three of four cases; omitting any single case still favors N. B minus N
after omitting J1/J2/J3/J4 is respectively **+0.0730478419, +0.1038412448,
+0.1147555498, +0.0261796825**. B entered eight epochs and updated all 32 saved
chains in every full case, with no recorded mechanism failures. State exposure
worked, but this bundled breadth/depth policy lost the mean. The comparison does
not isolate breadth, protection, chain age or disabled native kicks as the cause.
[Original complete panel and accounting](four-base-results.md).

## Repaired SGR on common complete J2/J3/J4 only

| Common base | N | B | SGR | SGR minus N | SGR minus B |
|---|---:|---:|---:|---:|---:|
| J2 | 0.3945462163 | 0.4008468009 | **0.3432410081** | −0.0513052082 | −0.0576057928 |
| J3 | 0.1589104554 | **0.1324681250** | 0.1604290193 | +0.0015185639 | +0.0279608943 |
| J4 | 0.1747569658 | 0.4140422373 | **0.1706303570** | −0.0041266089 | −0.2434118804 |
| Three-base mean | 0.2427378792 | 0.3157857211 | **0.2247667948** | **−0.0179710844** | **−0.0910189263** |

SGR wins two cases against each comparator and the common-base mean. Omitting
J2/J3/J4 yields SGR minus N **−0.0013040225 / −0.0277159086 / −0.0248933221**;
SGR minus B **−0.1077254930 / −0.1505088366 / −0.0148224492**. Every omission
preserves the mean ordering. Without J2 the margin over N is small. Do not compare
SGR's three-base mean with N's four-base mean; case coverage must match.

This is a failure-informed exploratory amendment, not untouched confirmation.
SGR retains the original initial optimizer seeds and physical bases on J2–J4;
previously observed J1 was excluded. Its CPU is EPYC7742, versus N/B EPYC7302.
GPU class/software and other declared compatible fields match, but CPU throughput
and shared-node load may affect wall-clock trajectories. Three single-seed cases
do not establish a population effect, seed robustness or H100 transfer.

## What the mechanisms actually did

| SGR full case | Recorded models | Physical trials | Accepted proposals | Charged probe seconds |
|---|---:|---:|---:|---:|
| J2 | 5 | 5 | 0 | 157.034 |
| J3 | 5 | 1 | 0 | 151.663 |
| J4 | 5 | 4 | 0 | 166.769 |

J2's trials were physically infeasible. J3's single trial was feasible but
worsened sensitivity; J4's four trials were also feasible but worsening, with
negative actual/predicted gain ratios. Three J4 trials repeated one identical
physical point; all four trials represent two distinct points. There was no
accepted insertion, pending child update or executed child update in any case.
Feasible proposals alone did not establish useful local sensitivity prediction.

J3 exercised the repaired rejection branch on four records of one solver-success
candidate just outside the unchanged strict chart interior. It was rejected
before physical trial, and the run completed. J2/J4 did not exercise that branch.
This verifies the observed rejection path; it does not reconstruct the original
J1 failure, whose candidate/Jacobian were not retained. The measured safety fix
and performance evidence answer different questions.

## Full curves, seed sensitivity and incomplete coverage

![Complete feasible curves; SGR and N repeat are separately labeled](../figures/final-four-20261001/complete-feasible-curves-v3.png)

[Vector SVG](../figures/final-four-20261001/complete-feasible-curves-v3.svg),
[PDF](../figures/final-four-20261001/complete-feasible-curves-v3.pdf).
Only timely, independently physically feasible logged losses appear. Improvement
knots preserve each complete trace; the last best value carries to four hours.
Loss uses a logarithmic vertical scale. Failed SG prefixes are excluded.

At 7,199 seconds, before SGR's first sparse event, J2 already favored SGR over
N **0.390473 versus 0.411954**, and J4 **0.213574 versus 0.227129**. These earlier
differences cannot be attributed to later accepted geometry insertion. J4's
advantage over N narrowed to 0.004127 at the endpoint. J3 favored SGR over N at
three hours **0.171240 versus 0.172461**, then reversed at four hours. On J1,
B led initial N at two hours but lost at four. Full-horizon evidence changes
the ordering; a short prefix is not a replacement for the declared endpoint.

The separate J1 N repeat reached **0.1701212265**, versus initial N 0.3151053846,
a difference of **−0.1449841581**. One repeated base exposes seed sensitivity
without estimating its distribution. Keep that repeat outside initial-seed means.
Original SG's two J1 seeds both failed at their third LP guard before 14,400s;
neither prefix is a full endpoint. Original SG J2–J4 and both J2 repeats never
started. No original SG full comparison or SGR seed replication was completed.

## Exact closure and resource use

| Exact job | State / exit | End, Berlin | Allocated GPU seconds |
|---|---|---|---:|
| Infrastructure 2932093 | COMPLETED 0:0 | October 1 10:03:33 | 11 |
| Original SG 2932138 | FAILED 1:0 | October 1 14:05:15 | 14,091 |
| Original R2 2932140 | FAILED 1:0 | October 1 18:28:45 | 28,966 |
| N 2932137 | COMPLETED 0:0 | October 2 02:40:37 | 59,503 |
| B 2932139 | COMPLETED 0:0 | October 2 02:54:50 | 59,633 |
| CPU manager 2932092 | COMPLETED 0:0 | October 2 02:54:53 | 0 |
| Repaired SGR 2932864 | COMPLETED 0:0 | October 2 04:05:30 | 44,884 |
| Total | All terminal | Both exact queues empty | **207,088** |

Closure hash-verifies **551 retained files**, including source-bound raw,
runtime, qualification, complete and failed science, validators, controllers,
dispatch and logs. SGR J4 added 13 raw files, reproducing under its frozen
validator without new Objective evaluations. All frozen source bytes, topology
and optimizer seeds, physical constraints and 14,400-second horizons stayed fixed.
The recorded SSH gap affected observation only; Slurm advanced independently.
No retry, additional replacement, cancellation, cleanup, upload, commit or push.
No campaign jobs remain running or scheduled. The campaign heartbeat is paused after final
delivery; this chat stays open.

Original source: `83d4bfdcf25162d4de1dc16e8b18b8b6fca4ca6c24e3bc29a7e66cbdc6d5395e`.
Replacement source: `ce2b229ecad53b071562812b9da36f92b2251263ed915c86446b8f9af01787b7`.
[Combined retained closure](../../../run_data/final-four-sgr-20261001/retention-closed-20261002T021319.832130Z.json),
[paired calculations and mechanism records](../../../run_data/final-four-sgr-20261001/analysis/J2-J4-complete-20261002T021319.832130Z.json),
[source-bound curve calculations and figure hashes](../../../run_data/final-four-sgr-20261001/analysis/complete-curves-20261002-v3.json),
[SGR terminal accounting](../../../run_data/final-four-sgr-20261001/terminal-retention/20261002T021053.822684Z/accounting.json),
[SGR terminal control retention](../../../run_data/final-four-sgr-20261001/terminal-retention/20261002T021053.822684Z/receipt.json),
[SGR J4 raw retention](../../../run_data/final-four-sgr-20261001/stage-retention/20261002T020826.546251Z/receipt.json).

[Final repository audit: 2,058 tests passed, three warnings](../../../run_data/final-four-sgr-20261001/verification/20261002T022418.008453Z/audit.json).
