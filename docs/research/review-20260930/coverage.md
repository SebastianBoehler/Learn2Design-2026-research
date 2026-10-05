# Raw coverage and comparability ledger

This review independently reconstructs **150 distinct complete local histories
across 29 recorded topology bases**, plus **600 official Round 2 endpoints** on
ten shared hidden cases. These are evidence counts, not independent sample sizes
or an entire-project experiment census. The machine-readable
[coverage ledger](../../../run_data/review-20260930/coverage.json) joins paths,
hashes, sources, seeds, endpoints and horizons; it asserts all 150 local raw paths
and content hashes are distinct. Reproduce with
`.venv/bin/python lab/analysis/review_20260930_coverage.py`.

| Cohort | Independently checked | Comparability boundary |
|---|---|---|
| Official Round 2 | 600 endpoints, 3,600 checkpoints, 60 participant means, all 366 release-manifest files | Intermediate summaries mostly sampled upper bounds; competitor source and full trajectories absent |
| EXP051 | 20 frozen rows, ten paired 1,200-second endpoints, raw ZIP/member identities | Archived summaries rather than full evaluation arrays; different baseline/horizon from later campaigns |
| EXP079/080 | 33 short action rows, including three no-feasible records | Action sets, source/runtime and starting hashes differ; current-start 240s cell missing |
| EXP092–095 | 12 complete traces on six development cases; 17 source archives checked across historical cohorts | Complete public-recipe comparison against old48; external attribution; selection and recovered-allocation caveats |
| EXP098/101/105 | 12 complete traces and exact 1/2/3/4h prefixes | Reused/adaptively selected cases; negative and reversing geometry/selection results retained |
| EXP109/112 | Eight complete traces | Two native-control cases and two old48-control cases answer different questions; pre-clear divergence limits age attribution |
| September 23–26 campaigns | 58 complete traces: flight 18, earlier search 8, overnight 9, quota 3, second 3, next 6, followup 9, fresh pair 2 | Method means with different case sets are descriptive; twelve short pilots excluded explicitly |
| Fresh S/H/U/F | 16 complete traces on four reused cases | H case 1 has raw but no finalized result; original S validator failed; proposal seeds/policy costs differ |
| Sunday A | Eight complete traces on four reused cases | Two frozen local revalidation outcomes remain provisional; repeat seeds do not add topology breadth |
| Night S/P/Q | 12 complete traces on two selected stress and two source-count-filtered fresh cases | Four-case mean is descriptive; 80 Q trial arrays permit finite-step analysis, not same-parent S counterfactuals |
| Deadline S/N/C/R/U | 12 complete traces | S/N three cases; C/R/U only G1/G2; don't compare different-case means or impute R-G3 |
| Round 3 originals/supplement/repeats | 12 complete traces; five N/R pairs across three bases | F3 adaptively added and sequential; no F3-S or repeated S; initial and repeat effects differ |
| Public donor corpus | 29,650 selected records, canonical row correspondence, exact topology concentration and parent links | Optimized feasible endpoints; repeated families and eleven parent states; current hidden sampling law unknown |
| Git | 327 reachable commit records and targeted changes | Git omits ignored early raw and substantial post-September 26 work; commit time is not execution time |

Raw reconstructions are separate from replaying all simulator calls or optimizer
transitions. The new ledgers verify their declared raw/source boundaries; they
do not claim fresh multi-gigabyte array replay for every campaign. Existing
September 24 full-retention closure identities were checked separately in
[receipt audit](../../../run_data/review-20260930/full-retention-receipts.json).
Its 16 linked receipts match. Flight's catalog “partial retention” label is stale
relative to that dated closure and currently present raw; update it in a later
phase with the exact qualification limits.

## Reproduction entry points

```
.venv/bin/python lab/analysis/review_20260930_round2.py
.venv/bin/python lab/analysis/review_20260930_round3.py
.venv/bin/python lab/analysis/review_20260930_late.py
.venv/bin/python lab/analysis/review_20260930_campaigns.py
.venv/bin/python lab/analysis/review_20260930_coverage.py
.venv/bin/python lab/analysis/review_20260930_plots.py
```

Persona-specific scripts and receipts are linked in [physics](physics.md),
[optimization](optimization.md) and [evolution](evolution.md). They read retained
data; no Objective experiments or model training are required.

## Required identity and missingness distinctions

Keep topology/base, optimizer seed, proposal seed, source, fork lineage, hardware,
horizon and selection history distinct. Canonical case labels in the new Round 3
ledger are verified against exact base hashes; `F1repeat` is an assignment alias,
not another topology or a reason to omit the repeat from within-topology averaging.

There are 199 retained `trace.json` files under the repeat tree, mostly successive
snapshots. The latest scientific comparison contains **four terminal repeat
arms**, not 199 experiments. Canonical terminal paths are bound explicitly.

Do not repair a missing branch with a sibling's result. H's complete raw endpoint
does not manufacture successful finalization; excluding that harmful case from
the mean would change the question. Strict reconstruction failures remain frozen
failures even where independently retained endpoint science is usable.

The remaining gaps include unreviewed early experiments, unreleased competitor
trajectories/source, full causal lineage around some late escapes, frequency
signal/noise arrays for mechanism claims, the hidden topology distribution and
official H100 execution. None is supplied by a favorable sampled prefix, a
passing unit suite or a named review persona.
