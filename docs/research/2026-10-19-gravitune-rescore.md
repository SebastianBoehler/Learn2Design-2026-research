# GraviTune dataset re-scored on the competition objective (2026-10-19)

**Correction (2026-12-11).** The −1.135 pruned-graph score comes from missing vacuum noise at open circulator ports. With vacuum restored, that design scores +0.610 and the best of the 144 reproduced pruned graphs scores −0.503. The full-grid comparison is unaffected. [Vacuum-corrected rescore](2026-10-19-pruning-study.md#bottom-line)

Question: how deep are the best broadband 3x3 UIFO designs in the full GraviTune dataset
(Klimesch & Krenn, MIT, 5,901 HDF5 files) when scored with the competition objective, and how
do they compare with our designs? Method: `tools/gravitune_rescore.py` (scan, map, re-score).
No cluster, no Codabench, nothing downloaded into a repo. Raw result files are in the shared
notes folder `.../side-session-notes/local_fdf8bbc9-.../gravitune-rescore/`.

## Bottom line

| Group | n | best | top-10 median | top-50 median | median | feasible |
|---|---|---|---|---|---|---|
| Competition corpus `dataset.h5`, top 100 by stored loss, re-scored | 100 | -0.399 | -0.350 | -0.339 | -0.333 | 100/100 |
| GraviTune **full-grid** runs (template-representable), top 200 by stored loss, re-scored | 200 | -0.407 | -0.341 | -0.328 | -0.232 | 200/200 |
| GraviTune **simplified** graphs, 150 deepest by stored loss; 144 reproduced, re-scored | 144 | **-1.135** | -0.999 | -0.852 | -0.644 | 144/144 |

Our numbers for reference: fast 2 h S2fTX factory designs, 18 fresh random topologies: median
-0.494, best -0.621, 15/18 below -0.399. 30 donor-near topologies: median -0.487, best -0.722.
Deepest R3 design: -0.828.

1. **On the fixed full 3x3 template, GraviTune is not deeper than the competition corpus.** The
   best of 200 re-scored full-grid runs is -0.4068 versus -0.3990 for the corpus. The corpus
   was distilled from GraviTune and keeps its best template designs. Fifteen of our 18 fresh
   random-topology designs are below -0.399; two of the 200 GraviTune full-grid runs are.
2. **GraviTune's deepest designs are simplified graphs.** They are the output of the
   post-optimization simplification pass followed by re-optimization: whole mirrors and spaces,
   and some boundary components, are removed, leaving 45-180 parameters (47-193 nodes; the full
   template graph has about 200 nodes and 190-200 parameters). Of the 144 reproduced ones, 103
   beat -0.407, 89 are below -0.5, 39 below -0.8, 5 below -1.0. The best is -1.1354 (72 params).
   39 of them are below -0.8, close to our deepest design (-0.828), and the median of this group (-0.644) is below all our medians.
3. **The simplified designs cannot be submitted as a competition topology.** `UIFOProblem` fixes
   the full 3x3 grid, so these designs lie outside the competition search space. See
   "Option A" below. The comparison with ours is therefore "same objective, larger design space",
   not "same problem".

## Excluded from the comparison (flagged)

Six of the 150 deepest simplified runs are not in the 144 above (`<file> run 0`; index = rank
in `simp_list.json`, by stored loss):
- idx 29 (stored -0.820, `20260422-181335_3f6b5a3f`) and idx 101 (-0.427, `20260422-183326_eeada1be`):
  `uifo_length_coupling = 'fractional_path_total'`, parameter layout not recoverable; **not scored**.
- idx 88 (-0.543, `20260422-181756_80602650`), 108 (-0.374, `20260423-102438_d9f79cb2`), 112
  (-0.307, `20260422-183326_4b0693ad`), 117 (-0.209, `20260423-103613_a095f916`): stored loss omits
  the competition power penalty; **infeasible under the competition objective** (penalty 1.2-2.5).
Including idx 29 would at most add one design at about -0.82; the headline numbers do not depend
on these six.

## What was scanned (and what was not)

- 1,918 of 5,901 files (32.5 %) were downloaded in random 1-in-40 stripes
  (offsets 1, 11, 21, 31, 0, 6, 16, 26, 36, 3, 13, 23, 33; ~2.6 GB). They hold 10,860 runs with
  `frequency_ranges == ['broadband']`, `uifo_size == 3` and a broadband-only run, all with
  50 frequencies and `qamplfreq`.
- **The top of the ranking never stabilised.** The overlap of the top-N sets between successive
  scans (738 -> 1,328 -> 1,918 files; the first two overlaps are among runs with at least 150
  parameters) was top-10: 4/10, 8/10; top-50: 25/50, 32/50; top-200: 107, 140. The task
  asked to stop when the top 50 stops changing; I stopped for cost (the remaining 4,000 files
  are about 3 h of download) and because the full-grid top-200 is dominated by one campaign
  (below). Treat the GraviTune bests above as lower bounds on what the full dataset contains;
  the true full-dataset best simplified loss may be below -1.135.
- Full-grid top 200: 194 runs are from March-2026 files, 197 are reoptimized (warm-started)
  runs, and they use only 7 topologies (104 + 90 on two of them). Simplified top 144: 126 from
  April-2026 files, 139 reoptimized. The deepest results all come from the late reoptimization
  campaigns, not from the first-generation random-topology runs.

## Mapping GraviTune -> competition problem (validated)

- Topology string: per interior cell the signature (component, source ports of its four
  `center*_m*` edges) selects A-H; per boundary cell the laser/squeezer/detector/`qhd`
  node names select L/S/D/H. 867/867 3x3 entries shared with `dataset.h5` reproduce its
  `topology_string` (15 mismatches were 4x4 entries).
- Parameters: `best_parameters` is unbounded; bounded value is `lo + (hi-lo)*sigmoid(raw)` with
  GraviTune bounds (angle 0-360, not the problem's -360..360). Matches `dataset.h5` to 1.5e-9.
- Re-score through `UIFOProblem(size=3, topology=..., n_frequencies=50)` (aux value function:
  loss and `is_feasible`), repo `.venv`, CPU, float32.
- Stored `loss_senspow` vs competition loss: for full-grid runs the median absolute difference
  is 7e-5 (99th percentile 5e-4); one outlier of 200 differs by 0.049 (rank 4,
  `20260306-153404_16c17772`, run 8: stored -0.347, `UIFOProblem` re-score -0.298). The direct
  graph evaluator (Option B) gives -0.3474 for the same run, and the graph and the template built
  from its topology string are identical (nodes, edges, fixed values, parameter pairs). The two
  paths feed parameter vectors differing by 1.5e-9, so this is a numerically fragile design, not a
  mapping error (see "Conditioning"). For `dataset.h5` top-100
  entries the maximum difference is 2.6e-5. Runs from all generations that were re-scored (including the 11 `loss_mode=full` runs seen in the
  first sample, if they reached the top lists) show no systematic offset. All 444 re-scored
  designs (200 + 100 + 144) are feasible.

## Option B: simplified graphs evaluated directly (parent session request)

`evaluate_graph` rebuilds the three modulation setups from the stored graph (q setup as stored;
amplitude/frequency setups = stored graph without signal nodes plus one modulation signal per
surviving laser), builds simulation arrays with `run_build_step` using the parameter pairs from
`constrain_inter_grid_cell_spaces(graph['parameters'], optimized_properties)`, and borrows the
reference sensitivities, loss and power-penalty/feasibility code of a host `UIFOProblem`.

Validation: the 12 best full-grid runs agree with `UIFOProblem` to about 1e-4 or better (max abs diff 1e-4); on the 150
simplified graphs 144 reproduce the stored loss (median abs diff 1.7e-10, 90th percentile 1.7e-7).
Not reproduced: idx 88 (stored -0.543, rebuilt +1.746), 108 (-0.374 / +0.825), 112 (-0.307 /
+2.219), 117 (-0.209 / +2.275), plus two where the number of parameter pairs did not equal the
stored vector (idx 29: 57 vs 62, idx 101: 94 vs 110).
**The four mismatches are power-penalty differences, not rebuild errors.** The rebuilt
sensitivity loss without penalty is close to the stored loss (-0.562 vs -0.543, -0.396 vs
-0.374, -0.311 vs -0.307, -0.216 vs -0.209), and the competition power penalty (2.3, 1.2, 2.5,
2.5) makes them infeasible. For every reproduced design the penalty is exactly 0. So GraviTune's
stored `loss_senspow` is not feasibility-filtered: 4 of 150 top simplified runs violate the
competition power limits and would be replaced by the random baseline in competition scoring.
The two parameter-count cases (idx 29, stored -0.820; idx 101, -0.427) are the only two runs
with `uifo_length_coupling = 'fractional_path_total'` among the 150 (the other 148 use
`inter_cell_equal`, or none for older files; all 200 full-grid runs have none). That scheme is
undocumented and parameterises lengths differently (stored vector 62 and 110 entries vs 57 and
94 under the template's grouping), so the vector cannot be mapped without GraviTune's code.
These two are excluded, not mis-scored; the verified set is slightly pessimistic. An
early version that cloned the template's modulation signals by position failed on
topologies with a homodyne boundary elsewhere (e.g. -0.367 vs -0.407); the shipped per-laser
construction fixed it.

Top verified simplified designs (rebuilt loss, parameters, nodes, file):
-1.1354 (72, 77, 20260423-115716), -1.0963 (45, 47, 20260422-183326), -1.0893 (45, 47,
20260423-115410), -1.0448 (58, 59, 20260423-114313), -1.0083 (67, 71, 20260423-113906),
-0.9906 (67, 75, 20260423-104309).

## Conditioning (are the numbers robust?)

Relative parameter noise (3 draws) on the rebuilt losses, `--jitter`: the six deepest
simplified designs are robust (spread at 1e-9 <= 0.0031; at 1e-7 the best -1.135 degrades to
-0.967 at worst, the next five by 0.005-0.12). The full-grid designs are fragile: the best
full-grid run (-0.407) goes from -0.407 to between -0.10 and +0.49 at 1e-7 and varies by 0.002
at 1e-9; the rank-4 outlier varies by 0.054 at 1e-9 (-0.347 -> +0.11..+0.36 at 1e-7); another
(-0.332) reaches +1.21. Fragile designs can score differently on a different CPU/GPU or
float32 summation order, so the full-grid GraviTune/corpus bests have an uncertainty of order
0.01-0.05 at float32. The simplified deep designs do not have this problem.

## Option A: can removed components be embedded in the template?

Not exactly, and not tested numerically. The simplified graphs delete edges as well as nodes
(e.g. the best design has 26 edges where the template has 73); an absent edge is an open port,
while every template choice that keeps the edge (reflectivity in [0,1] with fixed loss 5e-6,
space length at least 0.1 m, power 0 for a laser, 0 dB for a squeezer) still couples light
through. Only the laser/squeezer removals have exact neutral values (power 0, db 0).
Exactly representable in the competition template: all 200 full-grid runs (and every
`dataset.h5` entry); none of the 150 simplified graphs was found to be, since each is missing
mirrors or spaces. Whether our optimizer, searching the full template, can approach the
simplified designs' depth is an open question this note does not answer.

## Caveats

- One third of the files; see stability numbers above.
- Per-topology depth is not comparable to our per-topology means: GraviTune's best full-grid
  designs sit on 7 topologies; our factory numbers are one design per random topology.
- Stored losses come from several generations. They equal the competition loss wherever the
  design satisfies the power limits; they are not feasibility-filtered (4 of 150 simplified
  runs violate them), and 2 of 150 could not be rebuilt.
- Float32 CPU re-scores. An attempted `JAX_ENABLE_X64=1` run gave digits identical to float32,
  so x64 may not have taken effect; precision of the fragile full-grid designs was therefore
  probed with parameter noise instead of float64.
