# October10: three MAL5 comparisons, with branch attribution

Observed **03:02 CEST (Berlin), October10,2026**. Three of16 planned matched
MAL5-versus-MAL4-v4 comparisons are complete. MAL5 improves their equal-topology
mean by **−0.0276721173**, with **2/3 better**. Thirteen comparisons remain missing.
Keep the MAL4 recommendation and submission449; this subset does not decide the
complete policy, library effect, hidden performance or leaderboard rank.

Both newly winning MAL5 runs performed **zero extra audition batches**. Their
gains therefore do not demonstrate that expanded audition caused an improvement.
The [first case](2026-10-10-first-mal5-comparison.md) did perform four extra batches
and lost. Preserve this distinction when interpreting the eventual panel mean.

## Matched endpoints

All three contexts belong to fresh panel9, optimizer seed **20261015**. Both
policies receive14,400 scored seconds. Lower feasible endpoint loss is better.
Each topology has one seed and equal weight; no retry endpoint selection is used.

| Topology | MAL5 job | V4 job | MAL5 loss | V4 loss | MAL5−v4 | Extra batches |
|---|---:|---:|---:|---:|---:|---:|
| 1032896791 | 2951791 | 2951783 | +0.2278231434 | +0.1816103144 | +0.0462128291 | 4 |
| 1760850142 | 2951798 | 2951784 | −0.3831870250 | −0.3335656569 | −0.0496213681 | 0 |
| 1768802637 | 2951799 | 2951785 | −0.6271462732 | −0.5475384604 | −0.0796078128 | 0 |

The mean reverses the first-case loss, but remains completion-selected. All three
exact449 original controls failed on cn213; their registered replacements run.
There is no matched449 endpoint yet for these three contexts, and no loss is imputed.
Do not substitute the five other panel9 v4-versus449 pairs as their controls.

Thirteen primary comparisons remain incomplete: **six completed panel8 MAL5
endpoints await their running v4 replacements**, and **seven MAL5 workers still
run** across panels8/9. The planned total remains16. Panel8's v4-versus-MAL4
library comparison remains2/8, mean+0.3876741466, with six replacement arms missing.
Panel9's separate v4-versus449 reference remains5/8, mean−0.2014566193,3/5better.

## What the audition summaries establish

T1760850142: MAL5 used1687seconds, best audition merit0.015; v4 used1687seconds,
best merit0.241. Selected slots and admitted native counts differ despite equal
summary duration. Their feasible curves first record loss≤0.35 at1572.04 and
1725.69seconds, respectively. MAL5's final best appears at14399.238594seconds,
about0.761seconds before the horizon.

T1768802637: MAL5 used1590seconds, best merit−0.058; v4 used1583seconds,
best merit−0.106. The v4 audition summary is better, yet MAL5's endpoint is better.
The first recorded feasible loss≤0.35 appears at980.38 and974.13seconds.
MAL5's final best appears at14396.362387seconds, about3.638seconds before the horizon.

Both MAL5 summaries record `extra=0`, three completed rungs and corpus64, matching
v4's initial search size. Both candidates ran on cn212; their controls ran on
cn214/cn208. Wall-clock scheduling and allocation differences can change executed
trajectories, but these receipts do not establish the cause of either gain.
This is a complete-policy endpoint comparison, not an isolated search treatment.

Retained phase logs have80 entries. MAL5 records aggregate extra-batch counts,
not detailed batch merit histories. Feasible curves describe when feasible losses
were observed; they cannot reconstruct missing candidate-batch histories or prove
that no fitting start exists in a finite tested pool.

## Source and receipt identities

Frozen campaign source SHA256:
`ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
MAL5 module SHA256:
`c9ed5fc8d0711efab589ecd9fe09bd16c0eb8c490119d6c8d4a48d2e2bb03129`.
V4 module SHA256:
`5377ee6f02a45cec3abe64caad0cbc77125619e43bf42625d8722f5e6fdfdc22`.
Shared v4 library SHA256:
`5636975e93075938dee0ccc902245efeca9e108720bb0df90c64e8f82dd51ecf`.

Full per-arm source/script/result hashes, job identities, explicit failed-controller
status, separate observer accounting receipts and traces are retained in
`.journal/claude-continuation-20261009/x15-mal5-three-pairs-20261010T010219628359Z.json`.
Raw tasks: `run_data/policies-20261007/raw/r3diag-x15-20261009/tasks/`, named
`x15-{mal5,mal4v4}-{topology}-20261015`. New workers2951798/2951799 completed0:0
at02:56:29. Their retained controller failures remain explicit; separate accounting
closures and full source/seed/budget/feasible-curve checks pass. All67 completed
original four-hour science endpoints validate, including ten such observer closures.
No controller success or raw terminal receipt was synthesized.

## Current state and timetable

Original95: **70 completed,11 running,14 worker failures,none queued**.
Seven MAL5 and all four long workers run. All14 replacements run with successful
CUDA-only admission; no replacement endpoint has completed. CPU-only manager2952629
runs. All11 active protected originals exclude cn213. The known controller timeout
count remains17, with seven affected workers still running. No new failure observed.

Estimated results, **October10 Berlin time**, based on actual starts with startup
allowance: remaining MAL5 **03:42–05:00**, eleven v4 replacements **05:19–06:38**,
three exact449 replacements **06:36–06:43**, eight-hour MAL5X diagnostics around
**09:05**, twelve-hour harvests **13:14–13:19**. All registered science jobs have
started. Long diagnostics and harvests remain separate from four-hour performance
and official-budget qualification. No scheduler mutation, upload or push occurred.
