# Lab round 7 (planned): successive halving inside S2fTX's refinement; per-cluster basin nulls (November 30, 2026, ~04:40 Berlin)

SSH to all three clusters expired at about 04:10 Berlin. Jobs already running continue, but `lab run submit` stages the
method and checks the source identity over SSH before it writes any queue row, so nothing new can be queued until the
owner re-authenticates. This round was designed and tested offline.

## Fix: `lab basins` uses each cluster's own null (commit 369cd4b8)

`null_reference` now takes the cluster. Galvani keeps HX5's same-seed rerun. Other clusters pair their two oldest lab
BASE batches of the same stage and budget (and recorder setting), the later against the earlier, which mirrors how
`score` builds its cluster sigma. `lab basins --null --cluster X` honours the flag, and batch reports show their own
cluster's null, or say that none exists. The tests also exposed a bug in `runs.batches()`: it kept only the first row
of a registry-only batch. No live batch is affected; that is fixed too. Measured nulls (share criterion, 1,200 s
screen):

| cluster | pair | valley changes | deeper / shallower |
|---|---|---|---|
| Galvani | HX5 null vs screen-ref | 1/12 | 0 / 1 |
| Ferranti | b017 vs b016 | 2/12 | 1 / 1 |
| Leonardo | b014 vs b012 | 6/12 | 3 / 3 |

Revisions to earlier reads: the Leonardo valley-change counts (8–13 of 24) are at null level. On Ferranti, niche (10/24)
and b10xwide (7/24) moved runs between valleys more than chance, but neither net deeper (5/5 and 3/4).

## i039 halve (`lab/r2/refine_runner.py`, tested in `lab/tests/test_r2_methods.py`)

Rounds 2–6 found no change to BASE's race that ends runs deeper at 1,200 s. The valley is fixed when S2fTX commits 4
distinct rows at the 0.40 hand-over; those 4 rows are then refined for the rest of the budget, and only the best
counts. halve keeps BASE call for call until progress 0.60. There, the 2 worst live committed lineages restart from the
leader's best point, with S2fT's rescue noise (0.1 in the chart) and zeroed Adam moments. This happens before S2fT's
0.75 solo fork. The question is whether the lead at 0.60 predicts the final winner. A gain should appear as same-basin
polish; a valley change counts as a cost. The b031 log shows the risk: the leading lineage changed between the commit
and the solo fork.

Design: two seeds on Galvani (tight null), recorder off so that seed 1 pairs with HX5's unrecorded screen-ref. Seed 2
needs its own BASE control.

```
bin/lab run submit i039 --kind runner --flags "--halve-at 0.60 --halve-k 2" --cluster galvani --seeds 1,2 --recorder off
bin/lab run submit i000 --cluster galvani --seeds 2 --recorder off
```

Score it with `lab score <batch> --record` and `--at 300`, plus `lab basins <batch> --record`; seed 1 and seed 2 pair
separately per topology.

## Waiting on access

- 4-h pair b038 (BASE) and b039 (b10x) on Leonardo: queued. Whether any jobs started before auth expired is unknown
  until `lab run status` works again.
- Nothing else of this agent's is in flight.
