# Ready options and interpretation of second-seed repeats

Prepared September 30, 10:12 Berlin. N remains the current entry (366).
This preparation authorizes no replacement upload. Exact ZIPs were not rebuilt.

## Timing

| Arm | Scored start, Berlin | Four-hour endpoint | Minutes before 13:59 |
|---|---|---|---:|
| F1 R | 09:15:09 | 13:15:09 | 43.85 |
| F1 N | 09:21:49 | 13:21:49 | 37.17 |
| F3 N | 09:45:01 | 13:45:01 | 13.98 |
| F3 R | 09:53:27 | 13:53:27 | 5.55 |

These are scored-budget endpoints, not guaranteed times of successful return,
on-node validation, local transfer or upload. Full worker runtime can extend
beyond the scored budget. The late-results authorization still applies.
Keep N if complete validation or an approved replacement cannot finish in time.
Only the last submission received before the monthly deadline is evaluated:
[official submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md).

## Exact choices

| Option | Exact ZIP | Current static check | Selection role |
|---|---|---|---|
| N | [N.zip](../../run_data/round3-preparation-20260929/campaign-galvani-independent/packages/N.zip) | VALID | Already submitted as 366; current recommendation |
| R | [R.zip](../../run_data/round3-preparation-20260929/campaign-galvani-independent/packages/R.zip) | VALID | Challenger if complete repeated evidence changes the recommendation |
| S comparator | [S.zip](../../run_data/round3-preparation-20260929/campaign-galvani-independent/packages/S.zip) | VALID | Entry-adapted comparator; not identical to submission 213 |
| Original 213 | [Historical ZIP](../../run_data/exp112/draft-package-87cacf80.zip) | INVALID | Preserve; current direct-subclass validator rejects it |

The original 213 archive delegates to a subclass defined elsewhere. Current
static validation requires exactly one directly defined subclass in the root
entry. Its historical evaluation does not remove this present validation issue.
The adapted S comparator already passes and has completed F1/F2 evidence, but
does not become the exact historically submitted archive by renaming it.

[Hash, sizes, prepared summaries, data declarations and validator receipts](../../run_data/round3-submission-options-20260930/options.json)
bind every choice. N/R/S comparator each have seven reviewed warnings: four
private-named fields on a local context populated from public metadata and three
organizer-managed dependency declarations. All use public donor assets and
include attribution. Static checks do not install dependencies or prove official
H100 execution. No current option has verified H100 transfer.

## How N differs from previous submission 213

Submission 213 used S: eight of sixteen Adam chains normalized moments with
trajectory age since the last reset, and eight used the native global step.
N makes all sixteen chains use the native global step. Candidate selection,
donor kicks and moment resets remain; the bias-correction age policy changes
how the updates behave after those resets. N has no R initial refinement phase.

Exact archive comparison verifies identical donor dataset/index, inherited
optimizer source, reset-age modules and requirements. New entry packaging defines
a direct dfbench subclass, explicitly enables measured x64 and surfaces recorded
phase failures. These packaging changes are shared by the S comparator and N;
the matched S/N comparison therefore concerns the clock policy within that
common wrapper, not a rerun of the byte-identical historical 213 ZIP.
[Archive comparison receipt](../../run_data/round3-submission-options-20260930/N-vs-213.json).

Completed original F1/F2 means: adapted S **0.0925832814**, N **-0.0385251497**,
a **0.1311084310 lower** loss. N improves F1 by 0.2338125587 and F2 by
0.0284043034. Most of the observed gain comes from F1. This supports the current
choice on these cases; it does not establish improvement over the official
previous-round score on different hidden topologies. Completed N/R repeats favor N on both repeated cases; these do not compare
S under new seeds. H100 transfer remains unverified.

## What the repeats resolve

F1 and F3 retain their original topology/base identities. Optimizer seeds
930101 and 930103 are new and shared across N/R within each case. The four runs
test whether the complete N/R recipe ordering persists under another optimizer
seed on those same two topologies. They add replication, not four new cases.
F1/F3 were outcome-selected; this remains development evidence.

The hoped-for outcome is N leading both new four-hour endpoints, supporting
keeping N and suggesting the earlier advantage was not confined to one seed.
A reversal or split is also useful: it shows seed/topology sensitivity and makes
the large initial mean advantage less reliable. A weaker repeat advantage would
temper the expected margin without automatically reversing the recommendation.

These runs do not prove hidden-topology generalization, H100 portability,
statistical significance, superiority to S under new seeds, or the isolated
benefit of R's initial refinement. N and R also differ in correction clocks;
this is a complete-recipe comparison, not a causal ablation. Different nodes,
start times and shared-node load remain runtime confounders.

At completion, report the initial-seed three-case comparison, repeat-only F1/F3
comparison, and combined topology-weighted comparison separately. Average the
two optimizer runs within F1 and F3 before averaging F1/F2/F3; leave F2 unchanged.
Never count duplicated topologies as new cases or impute F3-S.

For each method m, combined loss is:
`((F1_initial_m + F1_repeat_m)/2 + F2_initial_m + (F3_initial_m + F3_repeat_m)/2)/3`.
Inspect paired differences, wins/harms and leave-one-topology-out sensitivity.
Reconsider R only with complete validated endpoint evidence and a persuasive
combined comparison; a short prefix, a single winning case or a mechanics
failure alone cannot automatically select R or S. Any replacement requires
explicit approval of the exact reviewed ZIP before uploading.

## Completed F1 repeat

Both complete four-hour F1 endpoints are locally retained, hash-verified and
validated against frozen source: N **-0.0630782866**, R **-0.0436343483**,
N minus R **-0.0194439383**. Each arm retains 29 raw/control/runtime files.
N wins F1 under both optimizer seeds, but the initial difference was -0.4014745083.
This supports the ordering on F1 without establishing a stable advantage.
[Paired endpoint and retention receipts](../../run_data/round3-repeat-20260930/retained/terminal/F1-comparison.json).
F3 N also completed with endpoint **0.0926970210** at 13:45:08 Berlin;
its 29 retained files pass hashing and frozen-source validation.
[Retention closure](../../run_data/round3-repeat-20260930/retained/terminal/F3repeat-N/closure.json).
F3 R completed 0:0 at 13:53:33 with endpoint **0.1751702685** and passes
hashing and frozen-source validation. Repeat-only means: N **0.0148093672**,
R **0.0657679601**. After averaging repeats within topology, the three-case
means are N **0.0396932200**, R **0.1557772220**; all leave-one-case-out means
favor N. Keep N (366).
[Complete final curves, raw and separate analyses](2026-09-30-round3-repeat-final-results.md).

## Historical incomplete snapshot · 13:05

[Loss plot](figures/round3-repeat-20260930/loss-so-far.png) and
[machine-readable receipt](figures/round3-repeat-20260930/progress.json)
come from hash-verified retained Objective traces at 13:05 Berlin. Curves show
best physically feasible logged loss, stop at the last retained row, and do not
predict the rest of the four-hour run. Checkpoints can lag live execution by about
five minutes. The plot uses a symmetric logarithmic y scale with a linear
region below 0.5.

| Equal scored-time prefix | N | R | N minus R |
|---|---:|---:|---:|
| F1, 220.66 minutes | -0.043877 | 0.132417 | -0.176295 |
| F3, 190.58 minutes | 0.095188 | 0.184758 | -0.089569 |

N leads both common-time prefixes. On F1, R led at 30 minutes (0.365291
versus N 0.408003), but N led at 60, 120 and 180 minutes. N continues to
improve late on F1; its advantage grew since the 11:05 snapshot. On F3,
N led at each of those cutoffs, but improvement has slowed and R has narrowed
the gap. These observations support keeping N while endpoints are pending.
They do not isolate the cause or establish a hidden-case margin. At this snapshot all four jobs
were running; checkpoint coverage is 220.66/225.78 minutes on F1 N/R and
195.70/190.58 on F3 N/R. Full scored endpoints and validation were pending at this dated snapshot;
all four have since completed, as reported above.
