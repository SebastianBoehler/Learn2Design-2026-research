# Complete second-seed N/R repeats

September 30, 2026. **Keep exact N, already submitted as 366.** All four
full-budget repeats completed successfully, were retained with matching
remote/local hashes, and passed the validator from the retained frozen source.
The last allocation ended at **13:53:33 Berlin**, before the 13:59 deadline.
Complete campaign closure and final analysis finished after the deadline;
no replacement upload occurred.

## Complete repeated endpoints

Lower physically feasible endpoint loss is better. These are the same F1/F3
topologies with new paired optimizer seeds, not new independent cases.

| Topology | Optimizer seed | N | R | N minus R |
|---|---:|---:|---:|---:|
| F1 | 930101 | -0.0630782866 | -0.0436343483 | -0.0194439383 |
| F3 | 930103 | 0.0926970210 | 0.1751702685 | -0.0824732475 |
| Repeat-only mean | | **0.0148093672** | 0.0657679601 | **-0.0509585929** |

N wins both repeats. Its advantage is smaller than the initial-seed advantage
on both topologies. On F1, the N-minus-R difference changes from -0.4014745083
to -0.0194439383; on F3, from -0.1879777732 to -0.0824732475. The ordering
repeats locally; the magnitude is sensitive to optimizer seed and runtime.

![Complete repeat curves](figures/round3-repeat-20260930/loss-final.png)

[Vector plot](figures/round3-repeat-20260930/loss-final.svg) ·
[PDF](figures/round3-repeat-20260930/loss-final.pdf) ·
[Machine-readable comparison](figures/round3-repeat-20260930/final-summary.json).
The curves show cumulative minimum feasible Objective-logged loss through the
full 240-minute budget, holding the last discovery until the completed endpoint.
The y scale is logarithmic above magnitude 0.5 and linear below it.
The earlier [13:05 snapshot](figures/round3-repeat-20260930/loss-so-far.png)
remains a dated incomplete prefix, not the final result.

## Separate analyses and influence

Average the two optimizer runs within F1 and F3, then average the three
topologies equally; F2 has only its initial run. Do not pool all five runs
as five independent cases.

| Comparison | N mean | R mean | N minus R |
|---|---:|---:|---:|
| Initial seed, F1/F2/F3 | -0.0374963753 | 0.1598434760 | -0.1973398513 |
| Repeat only, F1/F3 | 0.0148093672 | 0.0657679601 | -0.0509585929 |
| Within-topology averages, F1/F2/F3 | **0.0396932200** | 0.1557772220 | **-0.1160840020** |

| Topology | Averaged N | Averaged R | N minus R |
|---|---:|---:|---:|
| F1, two seeds | -0.2305791487 | -0.0201199254 | -0.2104592233 |
| F2, one seed | 0.3210297116 | 0.3235969838 | -0.0025672722 |
| F3, two seeds | 0.0286290972 | 0.1638546076 | -0.1352255104 |

Leaving out F1/F2/F3 respectively gives mean N-minus-R differences of
-0.0688963913 / -0.1728423668 / -0.1065132478. Each favors N. N wins all five
observed paired runs across three unique topologies; this is descriptive,
not a significance test or hidden-rank prediction.

The original S/N/R comparison remains separate: its F1/F2 means are S
0.0925832814, N -0.0385251497 and R 0.1634957406. No S repeat or F3-S exists.
S is the previous-submission comparator (213); R is the experimental
refinement challenger, not the previous submission.

## Retention and resources

| Arm | Exact job | Completion, Berlin | Allocated seconds |
|---|---|---|---:|
| F1 R | 2928373 | 13:15:21 | 14,687 |
| F1 N | 2928374 | 13:21:58 | 14,681 |
| F3 N | 2928375 | 13:45:08 | 14,670 |
| F3 R | 2928376 | 13:53:33 | 14,664 |

Every job completed 0:0 in the frozen galvani / gfh527 / gehler /
a100-galvani / normal scope. Each arm retains 29 raw/control/runtime files.
All four reconstructed endpoints match their on-node validation and driver
completion; controller outcome/terminal hashes match the exact driver bytes.
Final remote re-verification covers the retained scientific and dispatch files.
Infrastructure 2928369 used 70 seconds. Total allocation usage is **58,772
GPU-seconds (16.33 hours)**, below 67,440 authorized; science scored usage is
57,600 GPU-seconds (16 hours). Every science allocation is below 16,800 seconds.

[Campaign retention closure](../../run_data/round3-repeat-20260930/retention-closed.json)
binds the four arm closures, support/dispatch/runtime-reuse receipts and exact
terminal accounting. Source is
`4f9cb34cdaa036a717e2e96bf37accbe3f8acdac8e3a702348138d21b9a5dd38`.
The infrastructure probe executed its recorded predecessor source; unchanged
runtime boundaries were qualified explicitly for this scientific source.
All starts were admitted. No refusal, shortened arm, retry, cancellation,
replacement, remote cleanup or automatic upload occurred.

Raw Objective traces:
[F1 N](../../run_data/round3-repeat-20260930/retained/terminal/F1repeat-N/20260930T112636Z/results/F1repeat-N/trace.json) ·
[F1 R](../../run_data/round3-repeat-20260930/retained/terminal/F1repeat-R/20260930T112007Z/results/F1repeat-R/trace.json) ·
[F3 N](../../run_data/round3-repeat-20260930/retained/terminal/F3repeat-N/20260930T114955Z/results/F3repeat-N/trace.json) ·
[F3 R](../../run_data/round3-repeat-20260930/retained/terminal/F3repeat-R/20260930T115850Z/results/F3repeat-R/trace.json).

The eight initial S/N/R endpoints were independently reconstructed again with
their own retained frozen validators; the exact submitted N ZIP matches the
repeat package. [Reconstruction receipt](../../run_data/round3-repeat-20260930/analysis/final/initial-reconstruction.json).
Final repository audit: **1,821 tests passed**, with artifact, doctor, campaign
graph and compile checks all passing. [Audit receipt](../../run_data/round3-repeat-20260930/analysis/final/audit.json).
The complete plot and endpoint values were checked in the rendered review page.
The four-repeat heartbeat is deleted; no further monitoring is needed.

## Lessons and remaining uncertainty

R's F1 best discovery occurred at 14,391.34 scored seconds, about nine seconds
before the budget ended. The 13:05 prefix suggested a much larger N lead.
Use full horizons to decide the endpoint; even a near-end prefix can misstate
the final margin. Preserve prefix plots as dated evidence.

These repeats answer whether ordering persists on the selected F1/F3 cases
under a second optimizer seed. They do not isolate R refinement's causal effect:
N/R differ in correction clocks as well. Node, GPU, start time and shared load
remain possible confounders. Two outcome-selected repeats add replication,
not representative breadth or superiority to S under new seeds. The official
target remains the mean feasible four-hour loss across ten hidden topologies,
as rechecked in [upstream scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md).
H100 transfer remains unverified.

Carry forward the review habit: recover the exact artifact and raw identity,
read the official objective, distinguish campaign choices from legal limits,
check complete endpoints and influential cases, then ask which uncertainty
could change the decision. Current priorities remain exact-package H100
qualification and outcome-blind topology breadth; this report authorizes no
additional compute. The stronger local ordering supports keeping N, while the
smaller repeated margins discourage projecting the initial gain onto hidden cases.
