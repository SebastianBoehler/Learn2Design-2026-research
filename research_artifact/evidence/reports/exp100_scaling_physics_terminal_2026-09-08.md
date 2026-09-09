# EXP100: scaling improves transfer; physical-feature gate not met

Completed September8 at12:47:41CEST; independently reviewed13:15. Raw GPU
predictions, frozen source and own allocation records remain authoritative.

## Result and decision

Fixed bounded inputs reduce median-seed quality macro-MAE from2.538764 to
0.760811, a70.03% reduction, with wins on8/8 held-out topologies. The scaling
diagnostic passes. Adding the physical encodings reduces it further to0.688978
(9.44%), with7/8 topology wins. This is below the preregistered10% threshold
and only3.67% below the strongest ridge baseline0.715258; the physics gate fails.
Its pooled median within-topology Spearman is0.308420; breadth, ranking and
power noninferiority pass, quality and baseline improvement thresholds fail.

Stop this physical-feature implementation for the current pilot window. Retain
bounded scaling as a demonstrated engineering lesson. The result neither proves
an optimizer improvement nor disproves physics-informed optimization broadly.

## Every trained seed

| Representation and scaling | Seed | Quality macro-MAE | Median topology Spearman | Best epoch / epochs run |
|---|---:|---:|---:|---:|
|physical_bounded|100001|0.650605|0.309716|7 / 88|
|physical_bounded|100002|0.688978|0.284028|7 / 88|
|physical_bounded|100003|0.727184|0.297667|2 / 83|
|physical_standardized|100001|0.808578|0.334053|496 / 500|
|physical_standardized|100002|1.003770|0.147921|493 / 500|
|physical_standardized|100003|0.864525|0.283362|495 / 500|
|raw_bounded|100001|0.760811|0.271577|8 / 89|
|raw_bounded|100002|0.681372|0.303041|10 / 91|
|raw_bounded|100003|0.822235|0.258100|5 / 86|
|raw_standardized|100001|1.977405|0.014741|4 / 85|
|raw_standardized|100002|2.538764|0.216662|5 / 86|
|raw_standardized|100003|3.730892|0.080837|70 / 151|

Epoch indices are zero-based. Validation selects checkpoints; no test-driven
seed, epoch or architecture selection. All12 models retained. Some standardized
physical models reached500epochs; bounded models stopped after83–91epochs.
Longer allocation alone was not an identified remedy.

## Per-topology median-seed quality MAE

| Test group | Raw standardized | Raw bounded | Physical bounded |
|---|---:|---:|---:|
|20|0.957758|0.471764|0.421108|
|21|2.359829|0.526352|0.337576|
|22|3.148641|0.935302|0.858331|
|23|2.153857|0.599556|0.501705|
|24|1.057767|0.501044|0.492574|
|25|4.297643|1.216222|1.318108|
|26|2.839944|0.567100|0.479420|
|27|3.103607|1.076497|1.049757|

## Provenance, costs and limits

16training/4validation/8test topology groups;11610/257/503 designs. Equal topology
weighting. Two entries excluded before labels for unverified parameter indexing.
Inputs are historical feasible optimized designs at50frequencies, not an unbiased
initial-design sample. No Objective evaluations. Test groups were unused byEXP099,
not claimed untouched by all earlier public-corpus research.

Smoke2859146 used1second; science2859147 used350seconds (5min50s). Setup94.80s,
model fitting/evaluation250.53s. Both exited0:0. EXP099 used151seconds total;
both sparse pilots together used502GPU-seconds (8min22s), below their caps.

60EXP100 and48EXP099 scientific/control/observer files retained and hash-checked;
with source/input hashes the cleanup gates checked64/52 files. Exact successful
remote roots removed after terminal accounting and queue exclusion; nonce
tombstones and all local scientific evidence retained.

All per-topology metrics and row-weighted MAE recomputed from raw test predictions.
All source archive members/input hashes/pinned packages/hardware/controller gates
passed. Additional12-model CPU replay differs from GPU inference (maximum
absolute difference0.021656 across all arms); strict1e-4 tolerance fails for some
outputs. Keep this cross-backend caveat; cause not isolated. CPU median quality
gains remain70.04% for scaling and9.43% for physics, preserving the key decisions.
No bitwise or tight CPU/GPU equivalence is claimed.

Evidence: `run_data/exp100/latest.json`, retained source/archive,
`validation-20260908-1310.json`, `model-replay-validation-20260908-1315.json`,
`archive-hashes-20260908-1309.json`, `cleanup-20260908-1314.json` under its root.
Exact protocol: `lab/surrogate_followup/preregistration.md`.
