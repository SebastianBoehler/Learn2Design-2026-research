# Complete overnight N/NR results

All three independent lanes finished successfully on October 1, 2026 at about
**07:38 Europe/Berlin**, before their allocation limits and the 10:00 report target.
The final snapshot is closed: **241 files / 44,015,480 bytes** match the local
and both stable remote inventories. All six full four-hour feasible endpoints
reproduce under the retained frozen validator and agree with their own driver
receipts. The zero-GPU analysis lane also completed with all nine prospective cells.

## Paired endpoint comparison

Lower signed feasible loss is better. NR is the native N policy with a fixed
64-candidate × 24-step initial refinement; its cost remains inside the same
14,400-second scientific budget. Each physical base receives equal weight.

| Case | N | NR | NR minus N | Winner |
|---|---:|---:|---:|---|
| O1 | 0.17085080101125766 | 0.16455775631832084 | -0.006293044692936817 | NR |
| O2 | 0.18387602922908877 | 0.2162723717309376 | +0.032396342501848835 | N |
| O3 | 0.16962244843890456 | 0.1722757849778272 | +0.002653336538922635 | N |
| Equal-base mean | **0.17478309289308366** | 0.18436863767569522 | **+0.009585544782611552** | **N** |

N wins two bases and the mean. This panel supports keeping N as the reference;
it does not support promoting this NR policy. The mean depends materially on O2:
removing O2 reverses its sign. Three bases with one optimizer seed each do not
establish a stable population effect or rule out other refinement policies.

| Omitted base | Remaining mean NR minus N |
|---|---:|
| O1 | +0.017524839520385735 |
| O2 | -0.001819854077007091 |
| O3 | +0.013051648904456009 |

No missing, failed, nonfeasible or prefix-only endpoint is included. Every result
is admitted using the exact source, assignment, package, runtime compatibility
and registered job identity. Recorded worker returns extend slightly past the
nominal clock; endpoints are reconstructed strictly from timely samples.
Worker wall time, scored return, retained scored time and checkpoint duration
remain separate in [clocks.csv](../../../run_data/overnight-20260930/paired-report/clocks.csv).

## Complete curves and mechanics

![Complete four-hour curves, with a later linear view](../../../run_data/overnight-20260930/paired-report/loss-comparison.png)

![Endpoints and equal-base mean](../../../run_data/overnight-20260930/paired-report/endpoint-comparison.png)

All three NR arms activated the prescribed 1,536 refinement evaluations. Their
policy failure lists, and all three N failure lists, are empty.

| Case | NR refinement scored seconds | N main steps | NR main steps |
|---|---:|---:|---:|
| O1 | 175.41411018371582 | 7,798 | 7,690 |
| O2 | 183.61572527885437 | 7,490 | 7,421 |
| O3 | 165.44986176490784 | 8,344 | 8,249 |

These are whole-policy comparisons. They do not isolate refinement quality from
charged cost, subsequent trajectory changes or fewer native steps. On O1, N led
at one hour and NR won at four. On O2, NR led at three hours and N won at four.
Intermediate ordering does not identify the full-budget winner.

The retained O1 mechanism audit confirms identical initial loss/feasibility
vectors but lacks before-refinement candidate coordinates; do not interpret that
as proof of exact candidate-coordinate identity or preserved optimizer state.
[O1 mechanism audit](../../../run_data/overnight-20260930/paired-report-O1-20260930T213735Z/O1-mechanism-review.json).

## CPU lane: fixed-rule forecasts

The lane retained 33 existing labels in separate historical and current-N
cohorts. It froze three rules before new endpoints and made all nine new N
forecasts from one-, two- and three-hour prefixes. Local verification confirms
their timestamps precede the endpoints, their features use only the prefix,
and their rule/source/package hashes match. There are **zero prospective gaps**;
NR is outside this forecasting cohort. The original on-cluster reports and
receipts remain unchanged in the final snapshot.

| Forecast cutoff | Zero-gain MAE | Recent 15-minute-rate MAE | Frozen cohort-mean MAE |
|---|---:|---:|---:|
| 1h | 0.1149297089 | 0.2212183165 | 0.1173398253 |
| 2h | 0.0820543170 | **0.0650616252** | 0.0770635547 |
| 3h | 0.0467627314 | **0.0059256292** | 0.0385344350 |

Errors average within base, then weight the three new bases equally at each
cutoff. Nine cells are three correlated cutoffs on three bases, not nine
independent cases. Retrospective cohort-mean errors leave the evaluated base
out; new predictions use the original frozen means without refitting.

![Nine prospective remaining-gain forecasts](../../../run_data/overnight-20260930/paired-report/forecast-comparison.png)

The recent-rate rule is most accurate at three hours on this panel, but it
substantially overpredicts at one hour. On O2 at two hours, the preceding
15-minute gain is exactly zero, so this rule predicts no further improvement.
The observed additional gain to four hours is **0.1706577155203826**. A short
plateau is therefore insufficient evidence to stop a trajectory. These are
continuation outcomes; no restart, alternative method or branch-allocation
intervention was tested, so forecasts do not establish intervention value.

The final calibration was locally reconstructed. Hash and endpoint checks are
exact; derived floating-point sums agree within absolute/relative 1e-12 because
of tiny cross-runtime rounding differences. This does not relax scientific
endpoint admission.

## Actual completion and resources

Exact Galvani user gfh527/account gehler, partition a100-galvani, QOS normal.
Completion times below derive from the recorded allocation start plus the
terminal Slurm elapsed seconds. Every registered corrected job is COMPLETED 0:0.

| Lane | Exact job | Allocation finish, October 1 Berlin | Allocated GPU seconds |
|---|---|---|---:|
| NR science, O1 → O2 → O3 | 2930588 | 07:37:09 | 44,037 |
| N science, O1 → O2 → O3 | 2930587 | 07:37:22 | 44,050 |
| CPU forecasting, zero GPUs | 2930575 | 07:37:35 | 0 |

Corrected infrastructure 2930576 used 2 GPU seconds; qualification 2930577 used
890. The previously closed failed campaign used 1,634. Lifetime total is
**90,613 GPU seconds / 25.170278 GPU hours**, below the approved **104,400 / 29h**
cap; peak two GPUs. Six scored science arms account for 86,400 seconds.
No relaunch, retry, replacement, further cancellation, cluster switch, remote
cleanup or upload occurred. The independent cluster workers and validators
completed through the SSH observation gap. Submitted artifact N (366) is unchanged.

## Reproduction and limits

Corrected immutable source:
`4c1afdd7c78a102dbfbdc45a0eae61bf03a54c9f021a94f9a6cccbe4c249e7ef`.
The qualified compatibility fingerprint matches historical N. This is A100
evidence; hidden-case ranking and H100/official-container transfer are unverified.
Different GPU UUIDs and CPU affinities across the lanes are retained. Matching
compatibility fields do not establish identical wall-clock execution or node load.
Technical qualification success and recovered warmup failures are not scored
method benefits or evidence of a specific allocator cause.

- [Closed final retention and exact accounting](../../../run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T053955.470099Z/retention-receipt.json)
- [Final source-bound comparison and reproduction command](../../../run_data/overnight-20260930/paired-report/comparison.json)
- [Local forecast reconstruction and all nine receipts](../../../run_data/overnight-20260930/paired-report/forecast-verification.json)
- [Preserved original CPU report](../../../run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T053955.470099Z/analysis-results/lane3-results.md)
- [Original CPU calibration and threshold diagnostics](../../../run_data/overnight-20260930/campaign-galvani-corrected/retained/20261001T053955.470099Z/analysis-results/calibration.json)
- [Plot source, input and output hashes](../../../run_data/overnight-20260930/paired-report/plots-provenance.json)
- [Final repository audit: 1,959 passed; artifact, doctor, graph and compile checks pass](../../../run_data/overnight-20260930/paired-report/repository-audit.json)
- [Earlier two-pair snapshot and estimated schedule](O2-interim-results.md)
