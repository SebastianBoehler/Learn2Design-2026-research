# October 10: first panel-9 MAL4-v4 controls

Observed **01:02 CEST (Berlin), October 10, 2026**. Two of eight fresh panel-9
contexts now have validated four-hour MAL4-v4 and exact449 endpoints. One wins
substantially and one loses slightly. Their equal-topology mean difference is
**−0.2206833882**, with **1/2 better**. Six comparisons remain incomplete.

Keep the MAL4 recommendation and submission449. This compares a complete v4
policy against the current submission, not library v4 against library v3.
Panel9 has no matched MAL4-v3 arm. It therefore cannot resolve the earlier
two unfavorable v4-versus-MAL4 results on panel8 or establish a library benefit.
MAL5-versus-v4 remains **0/16 completed comparisons**.

## Matched endpoints

Optimizer seed **20261015**; lower feasible loss is better. Each topology has
one optimizer seed, with equal topology weighting and no retry selection.

| Topology | Exact449 job | MAL4-v4 job | Exact449 loss | MAL4-v4 loss | v4 − 449 |
|---|---:|---:|---:|---:|---:|
| 1963535913 | 2951778 | 2951786 | +0.285744124 | −0.173056621 | −0.458800745 |
| 22491953 | 2951779 | 2951787 | −0.035885630 | −0.018451661 | +0.017433969 |

V4 jobs completed at **00:54:30** and **00:55:32**, respectively, both exit0:0.
Their best feasible losses appeared at **14,357.901081** and **14,325.530351**
scored seconds. Full feasible curves, endpoint minima and 14,400-second budgets
validate. The mean gain depends on T1963535913: omitting it leaves a loss,
while omitting T22491953 leaves a gain. This two-case, completion-selected subset
does not establish a full-panel mean, hidden-population benefit or leaderboard rank.

Five v4 and five exact449 arms completed, but only two contexts overlap.
The other completed v4 losses are +0.1816103144 (T1032896791), −0.3335656569
(T1760850142) and −0.5475384604 (T1768802637). All three exact449 originals failed
on cn213; registered replacements remain queued. These unpaired absolute losses
are not differences against controls. Three other v4 arms still run.
There are **three failed/missing control endpoints and three running/missing v4
endpoints**, producing six missing comparisons. No loss is imputed.

## Provenance and operational state

Executed source SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
V4 module SHA256:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
V4 library SHA256:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.
Exact449 module SHA256:
`f9838fc7b3eaa50823b6dffdb8c25a7c7c19f757b87991cf9559dbb5d8dc22fa`.
Submission identity remains in `submissions/current/manifest.json`.

Raw: `run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`, exact task IDs
`x15-{clean,mal4v4}-{topology}-20261015`. Candidate nodes are cn208/cn221;
control nodes are cn206/cn211. Allocation differences remain possible runtime
confounders; these A100 observations do not establish H100 transfer.
Result, terminal and controller hashes, immutable source/script/nonce/job identity,
seeds, budget and full feasible curves validate. Complete per-arm identities and
receipt hashes are retained in
`.journal/claude-continuation-20261009/x15-v4-vs449-partial-20261009T230220.json`;
all completed original science receipts validate in
`check-current-20261009T230220788021Z.json` beside it.

Original95: **58 completed, 21 running, 14 failed, two queued**. Running workers:
16 MAL5, three MAL4-v4, two eight-hour MAL5X diagnostics. All14 replacements and
two twelve-hour harvests remain queued. CPU-only manager2952629 runs; all23
active protected originals exclude cn213. No new failures or scheduler mutations.
MAL5 results are estimated **02:20–05:00 Berlin** from actual starts; diagnostic
results approximately **09:05**, including startup allowance. Keep long runs
outside four-hour performance. Retain original failures and replacement lineage.
