# Refinement panel results — September 13

EXP120 completed all fourteen scheduled runs. Exact Galvani science jobs
2871248/2871250 and smokes2871247/2871249 are COMPLETED with exit0:0; the exact
queue is empty. No successor allocation was launched. Source remains
708ffbdc9ba7037028c37a610f059fcc81fb75ab72ec7957d9847457398cdbef.

The frozen cluster endpoint validator reports ten complete four-hour refine64
results with mean **0.2175682262**. Recomputing the mean and numerical insertion
against the pinned Round1 table gives **position6**, behind rank5's0.2152029262.
This is a local A100 diagnostic against official H100 scores, with no official
base hashes available; it is not an official or hidden-topology rank.

| Public case | Refinement | Published rank4 | Difference |
|---|---:|---:|---:|
| 1 | 0.020877 | 0.373649 | -0.352772 |
| 2 | 0.149577 | 0.150824 | -0.001247 |
| 3 | 0.357395 | -0.042353 | +0.399748 |
| 4 | 0.368253 | 0.417748 | -0.049495 |
| 5 | 0.347005 | 0.365558 | -0.018552 |
| 6 | 0.265105 | 0.347795 | -0.082691 |
| 7 | 0.158819 | 0.176604 | -0.017785 |
| 8 | 0.170739 | -0.010159 | +0.180898 |
| 9 | -0.059148 | -0.125474 | +0.066327 |
| 10 | 0.397060 | 0.143401 | +0.253659 |
| Mean | **0.217568** | **0.179759** | **+0.037809** |

Six cases favor refinement numerically, but larger deficits on3,8,10 outweigh
those wins. Breadth of wins and aggregate performance answer different questions.
The old Round1 submission48 scored0.8858373735, so the new mean is75.4%lower
numerically on the released panel. This does not establish a75.4%gain over the
current submission213, for which full public-panel contemporary controls were
not run. EXP118's two fresh matched comparisons provide the direct evidence
against213: both wins, mean delta-0.0609088708; local validation remains25/26rows.

## Additional refinement effort

Both alternatives used3072refinement evaluated points versus1536forrefine64,
with all work inside the timer and the nominal four-hour optimizer schedule
preserved during one-hour tests.

| Short variant | Case2 delta vs refine64 | Case3 delta | Mean delta |
|---|---:|---:|---:|
| Deep64:64candidates ×48steps | +0.007399 | -0.006362 | +0.000519 |
| Wide128:128candidates ×24steps | +0.065461 | -0.005394 | +0.030034 |

Deeper refinement is approximately tied on this two-case screen; broader
refinement is worse on average. Neither supplies positive mean evidence to
replace the tested refine64 recipe. These are short-run findings, not full-budget
rejections of either family. Do not tune specifically to the released worst cases
and then call those cases fresh validation. No follow-up compute is authorized
by this analysis itself.

## Evidence and remaining work

Exact scheduler and source-bound cluster endpoint/short-review receipts:
run_data/exp120/observation-20260913-0752.json (actual observation09:30UTC).
Locally recomputed comparison:
run_data/exp120/full-panel-comparison-20260913.json.

Cluster validation completed, but local full raw/array verification and terminal
accounting remain pending data transfer. Large prior transfers timed out; partial
archives are not complete captures. Keep roots, raw files and existing budget
reservations until exact closure, then debit each allocation once and remove only
its own reservations. No new submission was prepared or uploaded by this review;
submission213 remains in place. Round2 cutoff is September13 at13:59CEST in
Germany and19:59Shanghai, per the retained portal receipt.
