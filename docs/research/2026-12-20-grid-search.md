# Larger grids, longer arms and donor-free lane selection

Local development screen, 20 December 2026. Lower mean log10 strain loss relative to Voyager is better.
Every reported endpoint must pass the hard, soft and detector power checks. A power pass alone says
nothing about the permitted lengths. This study uses the released layouts and selected previous results.

[Feyer](https://www.feyer.ai/news/lux) reports −1.1620 ± 0.0072 SEM over the ten Round 4 layouts,
one four-hour H100 run each, with 192 transferred and 64 random starts. The larger-space study is
separate. I found no statement that its larger grids supplied the benchmark starts.
[Ament, §5](https://arxiv.org/html/2612.12932v1) reports growing smaller designs into larger ones,
with individual best losses of −1.18, −1.24 and −1.32 for grid sizes 3, 4 and 5 without the time limit.
Neither reference provides a matched comparison for the longer arms below.

## Changing the length limit

I selected the strongest reference-checked b218 design, Round 4 case 2, layout seed 1163171564,
optimizer seed 1143438682. Its library-started run reached −1.009589. In a separate screen, simply
multiplying all free lengths by 1.25 through 10 without retuning worsened loss for all ten b218 designs.

For case 2 I raised each free length ceiling from 4 to 40 km and kept the other bounds and power
thresholds. Eight runs scaled only starting lengths above 3 km by 1, 1.05, 1.25, 1.5, 2, 3, 5 or 9.
Each then adjusted all parameters for 2,048 queries. The 50-frequency winner ranked seventh of eight
at 4,000 frequencies. The design selected at 200 frequencies stayed first at both higher resolutions.

| Selection | Longest segment | 50 | 200 | 1,000 | 4,000 |
|---|---:|---:|---:|---:|---:|
| Original grid, initial scale 9 | 38.35 km | −1.38316 | −1.25639 | −1.26013 | −1.25923 |
| Denser grid, initial scale 2 | 30.37 km | −1.33565 | −1.32984 | −1.32830 | −1.32819 |

Stock dfbench checked both designs at 50 and 200 frequencies. The table uses stock scores at 50
and native DIFO on CPU for denser grids. The largest stock difference at 200 was 0.0000044. The denser
selection has eight length variables outside the original bounds. Its stock peak powers are
3,499,681 W of 3,500,000 W hard, 1,999.901 W of 2,000 W soft and 0.00000514 W of 0.01 W at the detector.
The tiny margins warrant tolerance tests before any hardware interpretation. A single expanded design
cannot establish a better optimizer than Lux.

[Physical parameters](data/2026-12-20-grid-search/designs.csv) are in dfbench order. Recheck with
dfbench 0.3.3, Differometor 0.0.5 and JAX 0.9.0.1 from the repository root.

```python
import csv
import jax
import numpy as np
jax.config.update("jax_enable_x64", True)
from dfbench.problems import UIFOProblem

p = UIFOProblem(size=3, topology_seed=1163171564)
with open("docs/research/data/2026-12-20-grid-search/designs.csv") as f:
    rows = list(csv.DictReader(f))
assert [r["key"] for r in rows] == ["|".join(map(repr, pair)) for pair in p.optimization_pairs]
for column in ("original_selection", "dense_selection"):
    x = np.array([float(r[column]) for r in rows])
    _, aux = p.objective_function_aux(x)
    print(column, aux["sensitivity_loss"], aux["is_feasible"], (x > p.bounds[1]).sum())
```

## Growing and shrinking case 2

I added rows below and columns to the left, preserving the top readout and right boundary.
The new cells use ordinary beamsplitters. I mapped the old left and bottom mirrors to
the adjacent interior mirrors. The six old boundary lengths become tied spacings. I tried
the four combinations of 0.12 m and 4,000 m for the two adjacent spacings. Both winners
started with both long. On return I copied 185 coordinates and restored the six original lengths.

| Path | Queries per trajectory | Best stock loss at 50 | Native loss at 200 for that design |
|---|---:|---:|---:|
| Direct 3×3 | 1,024 | −1.009638 | −1.011348 |
| 4×4 | 512 | −1.011580 | −1.010000 |
| 5×5 | 512 | −1.011865 | −1.008200 |
| 4×4 to 3×3 | 512 + 512 | −1.009344 | −1.011137 |
| 5×5 to 3×3 | 512 + 512 | −1.009349 | −1.008319 |

All eight grown and eight returned endpoints passed stock power and box checks. The larger
grids had four tries each and cost more per query. Even with this advantage the small
50-frequency improvement reversed at 200. Neither return improved on direct continuation.
This is one nested family with prior access to the target. Transfer to unseen layouts remains open.

## Choosing lanes without donors

On each of the ten released layouts, eight uniform starts and eight structured starts shared
the same random draws, with optimizer seed 20261220 plus the case number. Structured starts
used 3,600–3,999 m lengths, 180–199 kg masses, 9–10 dB squeezing, mirror tunings within
2 degrees of zero and mirror transmission fractions log-uniform from 0.0001 to 0.1.
The other settings kept their uniform draws. No library supplied these coordinates.

The solver ran all 160 lanes for 512 queries each. Eight never reached feasibility and remain
in the selection pools. Each replay used 2,560 calls per eight-lane panel and retained every
feasible result observed within that allocation. [Panel scores](data/2026-12-20-grid-search/allocation.csv)
include the full 4,096-call result separately. These are Metal results at a short horizon.

| Rule | Uniform mean | Structured mean | Both, cases 5–10 | Panels reaching full-run best out of 20 |
|---|---:|---:|---:|---:|
| 320 each | 0.982 | 0.667 | 0.846 | 0 |
| Keep best four after 128 | 0.906 | 0.488 | 0.760 | 15 |
| Revisit progress every 32 | 0.832 | 0.489 | 0.699 | 15 |
| Add curvature and gradient reversal | 1.015 | 0.490 | 0.835 | 11 |

The adaptive rules give each lane 128 calls, then assign 32 more to the best eligible lane
until the budget runs out. Each lane stops at 512. The progress score takes the smaller of
best feasible loss and current penalized loss minus its improvement over the last 64 observations.
The geometry rule subtracts that improvement times the difference in ranks of median
gradient change per unit step and mean gradient cosine, divided by eligible lane count.
Both measures compare trial to incumbent in optical chart coordinates, including rejected trials.
They measure how the gradient changes along a proposed step. They do not measure valley width directly.

I froze these rules before running cases 5–10. Progress improved on the fixed cut in just one panel
(case 5 uniform, −0.783), lost two and tied 17. On structured starts the fixed cut reached the full
best on nine of ten layouts. It beat the same cut with uniform starts on eight of ten.
An exploratory least-squares rank model holding out both panels of each layout retained 15 winners
with or without geometry features. Mean within-panel rank correlation fell from 0.468 to 0.444
when adding gradient cosine, gradient change per step, gradient norm and acceptance rate.
A replay holds trajectories fixed. A live scheduler can change batch rounding and roughness probes.
No four-hour allocation result follows from these prefixes.

## Can donor-free search get below −1.162 on one layout?

Yes, with a much longer previous search and a larger detector. Two tests used case 4 (seed 1213347751).

* I continued the two best 512-query starts per family with fresh curvature for another 4,096 calls
  each under both length limits. The best stock-checked losses were +0.14635 at 4 km and −0.22529
  at 40 km. Both came from the same structured start.
* I reopened the best result in b216, a previous four-hour H100 branching run with 192 uniform
  starts, optimizer seed 1730164762 and 2,153,436 evaluations on this layout. The receipt confirms
  an empty donor list. I applied the same eight 2,048-query restarts as for case 2 to its −0.91421
  endpoint. This is a continuation from saved parameters on the same layout. The original search
  cost is essential to interpreting the result.

The [case 4 designs](data/2026-12-20-grid-search/case4.csv) use the same CSV format. To rescore,
use seed 1213347751 and `case4.csv` in the snippet above. At 50 frequencies the winner reached
−1.19928 on stock dfbench, then −1.13063 on native DIFO at 4,000. The 200-frequency selection
scored −1.17205 on stock dfbench, −1.17449 at 200, −1.17474 at 1,000 and −1.17515 at 4,000.
Its longest segment is 22.48 km. Both pass the stock power checks and exceed six length bounds.
The early lane-selection experiment did not produce the b216 result.

## Reproduction scope

Local, gitignored receipts and scripts live in `run_data/lux-local-20261220/`. Start with
`README.md`, `SHA256SUMS`, `allocation.json`, `grid{4,5}-ref50.json`, `back-ref50.json`,
`direct-ref50.json`, `stretch-best.json`, `robust-ref.json` and `dense.json`.
`ancestry.json`, `lineage-ref.json`, `lineage-dense.json` and `longrun-best.json` cover case 4.
The three CSV files here support independent design rescoring and panel aggregation from a clean clone.

The M4 Max used a snapshot of the in-progress DIFO Metal prototype and
[the local VALLEY implementation](../../lab/valley/README.md) with fresh eigendecomposition.
The isolated snapshot enabled unverified sizes 4 and 5. At the eight grown endpoints, Metal and
native CPU agreed on feasibility and the largest relative gradient error was below 3e−13.
That comparison shares model code. The independent stock evaluator rebuilt each topology,
checked parameter order and reproduced those eight losses within 7e−7. The release checkout,
submitted package and historical source bundles were untouched.
