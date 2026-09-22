# First overnight wave: endpoint check

Observed September 23 around 00:33–00:38 Asia/Shanghai. All three first arms
completed successfully (Slurm COMPLETED, exit 0:0). Exact cluster/user/account,
job and frozen source/script identities were checked against dispatch receipts.
Each ran the full 14,400-second scoring budget. The recorded result hashes and
validation stamps match; complete curves were hash-checked and their feasible
endpoints reconstructed remotely. Local full-array replay remains pending.

| Method / case | Four-hour loss | Native | Fixed + Adam | Difference from native |
|---|---:|---:|---:|---:|
| RELAX / 423 | 0.430631 | 0.356683 | -0.206510 | +0.073948 |
| EXCHANGE / 424 | 0.318798 | 0.151675 | 0.187245 | +0.167123 |
| SPG / 423 | 1.787041 | 0.356683 | -0.206510 | +1.430358 |

Lower is better. These three complete configurations lose to both controls on
their respective reused development cases. They are one case per method so far;
the second topology runs are still active. No family-wide rejection or causal
attribution follows. SPG's best feasible value arrived at20.32min; RELAX and
EXCHANGE continued finding improvements near the end. None reached its native
four-hour endpoint. Full cutoffs and provenance are in the
[endpoint evidence](evidence/2026-09-23-first-wave-endpoints.json).

Second-wave science jobs2906320 (RELAX424),2906325 (EXCHANGE423),2906326 (SPG424)
were RUNNING at the check. First job's scoring began00:30:46 Shanghai; the other
two were still in startup at their respective snapshots. Expect roughly04:31–04:40
for their scored endpoints, conditional on normal setup. MATURE successors remain
scheduled as before; they were not separately re-observed in this check.

The user requested **loss values only for now**, deferring bulk retrieval until
hotel Wi-Fi tomorrow. The local transfer was stopped before the raw stage. Two
campaign summary sets are hash-verified locally; SPG's local summary transfer
was interrupted. Approximately1.166GB total inventory is retained remotely.
No automatic resume or heartbeat. Local resume helper and frozen inventories:
`run_data/landscape-search/pull-first-results.py` and
`run_data/landscape-search/first-results-20260923/`. Do not duplicate an active
transfer; check exact progress/PID and obtain the user's requested resume timing.
Full campaign closure, raw replay and final accounting remain pending.

The preceding authenticated-literature reviews intentionally retain their earlier
evidence cutoff. These new outcomes should inform the next synthesis; they do
not retroactively turn prospective mechanisms in those notes into tested claims.
