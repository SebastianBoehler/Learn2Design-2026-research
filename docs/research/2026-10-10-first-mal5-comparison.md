# October 10: first MAL5 comparison and actual observer closures

Observed **02:17 CEST (Berlin), October 10, 2026**. The first of16 planned
MAL5-versus-MAL4-v4 comparisons loses by **+0.0462128291**. Fifteen comparisons
remain incomplete. Keep the MAL4 recommendation and submission449. This one
completion-selected context does not decide the complete policy or leaderboard rank.

## Matched four-hour result

Topology **1032896791**, optimizer seed **20261015**; lower feasible loss is better.
Both policies receive14,400 scored seconds, with one endpoint per policy/context.

| Policy | Job | Feasible endpoint | Best scored seconds | Evaluations |
|---|---:|---:|---:|---:|
| MAL4-v4 control | 2951783 | +0.181610314375 | 14396.945362 | 123328 |
| MAL5 candidate | 2951791 | +0.227823143427 | 14280.507134 | 106696 |

MAL5 completed **02:16:05**, exit0:0, on cn227. The control completed earlier
on cn208. Their immutable campaign source SHA256 is
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
Candidate module SHA256:
`c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
Control module SHA256:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
Both use library SHA256:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.

Candidate result SHA256:
`54e81a98241e710c984e9b51249eab485b850287612ab87d62bee69be8212624`.
Control result SHA256:
`75e103761028e260f3900adf8562f631565167f65486f6b06ea06f05033ab7d6`.
Full script/nonce/job identities, receipt hashes and source manifests are retained in
`.journal/claude-continuation-20261009/x15-first-mal5-20261010T001720186328Z.json`.
Raw task directories are beneath
`run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`, named
`x15-{mal5,mal4v4}-1032896791-20261015`.

## Search cost and missing batch history

The retained audition summaries show MAL5 spending **3611seconds**, with four
extra batches, corpus576, two of three rungs completed and best merit0.475.
MAL4-v4 spent1691seconds, corpus64, three rungs and best merit0.461.
MAL5 used1920seconds more audition time without a better retained audition best
on this case. The complete policy also changed selected slots and subsequent
optimization; these observations do not isolate search duration as the cause.

The feasible curves first record loss≤0.35 at **3914.39seconds** for MAL5 and
**1931.83seconds** for MAL4-v4. At one hour their feasible losses were0.475500
and0.247515, respectively. Both improved later, and MAL5 still lost at four hours.
These curve thresholds are measured feasible losses, not per-candidate audition
merit or evidence that the tested pool contains no fitting start.

Both saved phase logs retain only80 entries. This MAL5 policy records an aggregate
extra-batch count, not the detailed `ma5:` rows produced by separate MAL5X diagnostics.
Its key summary records four extra batches but does not reconstruct every batch.
**Detailed batch history is missing.** Preserve the frozen source and raw bytes;
do not invent first-hit batch times from the feasible curve.

## Panel9 reference against exact449

All eight original MAL4-v4 arms have completed. Five of eight have matched
exact449 controls: **mean v4−449 −0.2014566193**, better on3/5.

| Topology | Exact449 job | V4 job | V4−449 |
|---|---:|---:|---:|
| 22491953 | 2951779 | 2951787 | +0.0174339691 |
| 426142796 | 2951780 | 2951788 | −0.3515843593 |
| 453644889 | 2951781 | 2951789 | +0.2108512237 |
| 945456998 | 2951782 | 2951790 | −0.4251831847 |
| 1963535913 | 2951778 | 2951786 | −0.4588007455 |

Three exact449 originals failed; their registered replacements remain queued.
No failed loss is imputed. This availability-selected subset compares v4 to449,
not to MAL4 with the earlier library. Panel8's primary v4-versus-MAL4 comparison
remains2/8, mean+0.3876741466, with six v4 replacements incomplete. The different
panel9 control cannot resolve that warning or attribute a library improvement.

## Worker completion after controller failure

Jobs **2951790** and **2951791** are the first actual workers to complete0:0
after the [known controller waiting timeouts](2026-10-10-controller-wait-timeouts.md).
The separate observer closures bind pretimeout released identities, unchanged
failed controller outcomes, fresh terminal accounting and retrieved result hashes.
Both full feasible curves, endpoints, seeds and14,400-second budgets validate.
The remaining57 normally completed science receipts also pass, totaling59.

Each result still records `controller_status=failed`. No usual `terminal.json`
was synthesized or raw outcome overwritten. Two observer accounting receipts are
retained under the journal's `observer-closures/`; the known controller-failure
count remains17, while15 affected workers still run. The earlier14 cn213 worker
failures remain separate. No new worker or controller failure was observed.

## Running jobs and estimated results

Original95: **62 completed,19 running,14 failed,none queued**. Fifteen MAL5 and
all four long workers run. Recovery14: **seven running,seven queued**. New
replacement jobs2952635/cn225 and2952636/cn227 pass CUDA-only admission, like the
five earlier starts. CPU-only manager2952629 runs; all19 active protected original
workers exclude cn213. No replacement endpoint has completed yet.

All estimates below are **October10 Berlin time**, including startup allowance.
Running forecasts use actual starts; queued forecasts use volatile Slurm estimates.

| Workers | State | Estimated result window |
|---|---|---|
| Remaining15 MAL5 | Running | 02:27–05:00 |
| Seven v4 replacements | Running | 05:19–06:26 |
| Four v4 replacements | Queued | 06:35–07:18 |
| Three exact449 replacements | Queued | 07:01–07:18 |
| Two MAL5X eight-hour diagnostics | Running | 09:04–09:05 |
| Two MAL4-v4 twelve-hour harvests | Running | 13:14–13:19 |

Keep long diagnostics and harvests outside four-hour performance and official-budget
qualification. No new launch, retry, scheduler mutation, upload or push occurred.
