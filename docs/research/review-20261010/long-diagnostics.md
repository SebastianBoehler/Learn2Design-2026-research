# Eight-hour and twelve-hour diagnostic endpoints, October 10

Both exact x16 workers completed and passed source, identity, accounting,
result-hash, finite feasible curve and parameter checks. Their controllers had
timed out earlier. Separate observer closures retain that distinction.

| Exact job | Topology / optimizer seed | Actual completion, Berlin | Feasible loss at this run's 4h checkpoint | 8h endpoint | Endpoint minus checkpoint |
|---|---|---|---:|---:|---:|
|2951815|1421832150 /20261010|October10,08:59:24|+0.0065161002|−0.3402191022|−0.3467352024|
|2951816|3055352 /20261012|October10,09:00:50|+0.4430349032|+0.4109683832|−0.0320665200|

The first run makes substantial progress after four hours. The second remains
poor despite continued small improvements. This supports heterogeneous late
progress, not an average advantage for an eight-hour competition policy.
Both use the eight-hour MAL5x schedule, including its horizon-dependent learning
rate. The checkpoint is from that same long execution; it is not a matched
four-hour policy control. Neither endpoint enters the official-budget comparison.

At13:18 Berlin both twelve-hour workers validate COMPLETED0:0. Their original
controller timeout failures remain preserved beside distinct observer closures.

| Exact job | Topology / optimizer seed | Actual completion, Berlin | Twelve-hour feasible endpoint |
|---|---|---|---:|
|2951817|1563879840 /20261016|2026-10-10T13:08:26|-0.3572605024|
|2951818|286471430 /20261016|2026-10-10T13:13:50|-0.2414330879|

These MAL4-v4 harvests use a twelve-hour schedule and remain separate from
four-hour performance. All four long workers now have validated endpoints.
[Final source-bound validation](../../../.journal/day-review-20261010/check-longs-20261010T111855109483Z.json)
and [live snapshot](../../../.journal/claude-continuation-20261009/snapshot-20261010T111855109483Z.json) retain actual accounting and curves.

Evidence: [source-bound long validation](../../../.journal/day-review-20261010/check-longs-20261010T070649907707Z.json),
[original snapshot](../../../.journal/claude-continuation-20261009/snapshot-20261010T070649907707Z.json),
[controller failures and separate closures](../../../.journal/claude-continuation-20261009/check-controller-timeouts-20261010T070649907707Z.json).
Raw source identity: `ee05bc8da8038001e2f9ec2a8734d86addb5b80285b45405b9d67bbedfdbcaa5`.
