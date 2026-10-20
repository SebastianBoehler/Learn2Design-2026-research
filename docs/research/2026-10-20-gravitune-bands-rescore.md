# GraviTune re-scored on every frequency band (2026-10-20)

Question: band by band, are our 3x3 UIFO designs deeper than the best GraviTune design (Klimesch & Krenn,
MIT) on the same objective? This extends the broadband-only [re-score of Oct 19](2026-10-19-gravitune-rescore.md)
to the whole dataset and all 26 GraviTune bands. CPU only, plain differometor, float64; no cluster.

Code: `tools/gravitune_fetch.py` (download), `tools/gravitune_bands.py` (index, score),
`tools/gravitune_bands_report.py` (summary), `tools/gravitune_vacuum.py` (vacuum at open circulator ports),
`tools/gravitune_rescore.py` (`make_problem(topology, band)`, `evaluate_graph(..., band=)`), tests in
`lab/tests/test_gravitune_bands.py`. Tracked summary: [`data/2026-10-20-gravitune-bands-rescore.json`](data/2026-10-20-gravitune-bands-rescore.json).
Per-band rows (gitignored): `tools/gravitune_cache/out/<band>.jsonl`.

## Bottom line

1. **Where we have results (4 of 26 bands), our best design is deeper than GraviTune's best physical
   design on every band. Our median is deeper on 3 of them.**
   - supernova: ours −0.989 / median −0.945 vs GraviTune −0.884.
   - post_merger: ours −0.991 / −0.954 vs −0.902.
   - 29_166: ours −0.848 / −0.766 vs −0.183. GraviTune has only jointly optimised designs on this band.
   - broadband: our best −0.830 vs GraviTune −0.503. That is a vacuum-corrected *pruned* graph, outside the
     competition template. Our fresh-topology factory median, −0.49, is not deeper than −0.503. On the fixed
     template GraviTune's best is −0.413, and our median beats it.
2. **The other 22 bands are open.** Our sweep results are not in yet. The bands where GraviTune is deep and
   the claim is at risk: 4_8 **−1.341**, 5_10 **−1.164**, narrow_post_merger −0.933, cosmology −0.887,
   5_29 −0.834, 2753_4126 −0.828, 954_5500 −0.714, 166_954 −0.710. These are the targets to beat.
3. **Only 4 bands have dedicated (single-band) GraviTune runs:** broadband, cosmology, supernova and
   post_merger. The other 22 occur only in joint multi-band experiments, which optimise one shared design
   for the mean of 2–10 bands. Their per-band designs are a weaker baseline than a dedicated run. A
   "deeper than GraviTune" claim on those bands must say "deeper than GraviTune's jointly optimised designs".
4. **Re-score = stored, so the band objective is the same.** Per-band median |re-score − stored| is
   ≤ 1.5e-5 and the 90th percentile ≤ 2.6e-3, over 50 runs per band. In every band GraviTune's re-scored
   best is its rank-1 stored run. Physical noise and penalties can only add to the stored per-band loss,
   so the stored best bounds every unscored run.

## Per-band table

GT = GraviTune. "Runs all / single" counts every 3x3 run covering the band / runs from single-band
experiments. Full-grid statistics are over the top 50 runs by per-band stored loss (best / median of the
top 10 / median of all 50), feasible only. "Simplified" = pruned graphs, re-scored stock and with vacuum
at open circulator ports; GraviTune has them only on broadband. "Ours" = arm A (S2fTX, 2 h, broadband
donors, 10 R3 topologies, verified three ways). Broadband "ours" = deepest R3 design / factory median on
fresh topologies. Values are mean log10(sensitivity / Voyager) + penalty; lower is deeper.

| band | GT runs all / single | GT stored best | GT full-grid best / top-10 / median (n) | max abs(re-score − stored) | GT simplified stock → vac best / median (n) | ours best / median (n) | ours deeper than GT best? |
|---|---|---|---|---|---|---|---|
| broadband | 33421 / 33421 | -1.135 | -0.413 / -0.392 / -0.342 (50) | 4.9e-02 | -1.135 → -0.503 / +0.781 (305) | -0.830 / -0.490 (–) | best only |
| cosmology | 5129 / 2067 | -0.887 | -0.887 / -0.758 / -0.649 (50) | 1.2e-02 | none | – / – (–) | no data (ours) |
| supernova | 4323 / 2829 | -0.884 | -0.884 / -0.622 / -0.359 (50) | 1.3e-03 | none | -0.989 / -0.945 (10) | yes (best and median) |
| post_merger | 4035 / 4035 | -0.902 | -0.902 / -0.813 / -0.649 (50) | 1.4e-02 | none | -0.991 / -0.954 (10) | yes (best and median) |
| narrow_post_merger | 4556 / 0 | -0.933 | -0.933 / -0.833 / -0.459 (49) | 8.3e-03 | none | – / – (–) | no data (ours) |
| continuous_1 | 261 / 0 | +0.178 | +0.178 / +0.217 / +0.311 (50) | 1.9e-03 | none | – / – (–) | no data (ours) |
| continuous_2 | 261 / 0 | -0.151 | -0.151 / -0.048 / +0.165 (50) | 1.1e-03 | none | – / – (–) | no data (ours) |
| continuous_3 | 261 / 0 | -0.307 | -0.307 / -0.072 / +0.192 (50) | 1.2e-03 | none | – / – (–) | no data (ours) |
| continuous_4 | 261 / 0 | -0.491 | -0.491 / -0.073 / +0.251 (50) | 8.9e-04 | none | – / – (–) | no data (ours) |
| continuous_5 | 261 / 0 | -0.509 | -0.509 / +0.018 / +0.258 (50) | 1.2e-03 | none | – / – (–) | no data (ours) |
| continuous_6 | 261 / 0 | -0.218 | -0.218 / +0.042 / +0.258 (50) | 2.6e-03 | none | – / – (–) | no data (ours) |
| continuous_7 | 261 / 0 | -0.422 | -0.422 / +0.061 / +0.224 (50) | 1.0e-03 | none | – / – (–) | no data (ours) |
| continuous_8 | 261 / 0 | -0.406 | -0.406 / -0.008 / +0.184 (50) | 1.3e-03 | none | – / – (–) | no data (ours) |
| continuous_9 | 261 / 0 | -0.181 | -0.181 / +0.037 / +0.224 (50) | 1.4e-04 | none | – / – (–) | no data (ours) |
| continuous_10 | 261 / 0 | -0.166 | -0.162 / -0.101 / +0.139 (50) | 4.2e-03 | none | – / – (–) | no data (ours) |
| 4_8 | 3190 / 0 | -1.341 | -1.341 / -1.189 / -1.096 (50) | 7.3e-04 | none | – / – (–) | no data (ours) |
| 5_10 | 3190 / 0 | -1.164 | -1.164 / -1.084 / -1.001 (50) | 5.1e-05 | none | – / – (–) | no data (ours) |
| 5_29 | 3173 / 0 | -0.834 | -0.834 / -0.598 / -0.477 (50) | 2.1e-03 | none | – / – (–) | no data (ours) |
| 5_1379 | 234 / 0 | +1.045 | +1.045 / +1.198 / +1.557 (50) | 3.3e-04 | none | – / – (–) | no data (ours) |
| 6_1000 | 3190 / 0 | -0.200 | -0.200 / -0.009 / +0.165 (50) | 1.2e-03 | none | – / – (–) | no data (ours) |
| 29_166 | 3173 / 0 | -0.183 | -0.183 / -0.118 / +0.053 (50) | 2.1e-04 | none | -0.848 / -0.766 (10) | yes (best and median) |
| 166_954 | 3173 / 0 | -0.710 | -0.710 / -0.374 / -0.147 (50) | 1.0e-03 | none | – / – (–) | no data (ours) |
| 954_5500 | 3173 / 0 | -0.714 | -0.714 / -0.442 / -0.167 (50) | 3.4e-03 | none | – / – (–) | no data (ours) |
| 1379_2753 | 234 / 0 | -0.419 | -0.419 / +0.019 / +0.147 (50) | 3.9e-05 | none | – / – (–) | no data (ours) |
| 2753_4126 | 234 / 0 | -0.828 | -0.828 / -0.150 / +0.008 (50) | 1.1e-04 | none | – / – (–) | no data (ours) |
| 4126_5500 | 234 / 0 | -0.643 | -0.643 / -0.268 / -0.083 (49) | 3.6e-04 | none | – / – (–) | no data (ours) |

Single-band-only GraviTune bests (the dedicated runs): cosmology −0.887 (45 of its top 50 are single-band), supernova −0.884 (29 of 50). Both are the overall bests.
The broadband stored best (−1.135) is the open-circulator-port artefact. Vacuum-corrected it is +0.610.

**Adding our sweep results:** `tools/gravitune_bands.py summary` reads arm-A rows (`t<k>A-<band>-c<n>`,
status success) from `.journal/day-review-20261011/fused2/data/results/*.jsonl` and regenerates the JSON and
this table (`markdown()`). Re-run it after the 15-band and dense-band sweeps land, and paste the printed table here.

## Coverage and method

- **Files:** 5,901 / 5,901 HDF5 files at commit `75608e0`, each checked against its git blob SHA, 7.06 GB, in
  `tools/gravitune_cache/files/` (gitignored). 5,221 files are 3x3 and 680 are 4x4. There are 57,163 3x3 runs;
  3,397 broadband runs have no loss (failed runs) and are excluded.
- **3x3 experiment families:** broadband 3,343 files; post_merger 329; supernova 230; cosmology 122;
  (cosmology, narrow_post_merger) 200; (supernova, narrow_post_merger) 99; continuous_1..10 100;
  (5_29, 29_166, 166_954, 954_5500) 390; (4_8, 5_10, 6_1000) 290; (5_1379, 1379_2753, 2753_4126, 4126_5500) 118.
- **Per-band stored loss:** `mean log10(sensitivities_<band> / Voyager target on that band)`. This equals
  `loss_senspow` to ~1e-8 on single-band runs, and the joint `loss_senspow` is exactly the mean over the
  experiment's bands. Multi-band runs store one `best_parameters` row per band (shape bands × params, in
  `frequency_ranges` order); band k is scored with row k. Each band's runs are ranked by this loss.
- **Objective:** `make_uifo_problem(resolve_grid(band), size=3, topology=...)` from differometor-fast `6025ae7`
  (grid only, plain differometor engine). Broadband uses dfbench's competition `UIFOProblem` grid.
  `problem.objective_function_aux` on the bounded vector, float64, feasibility from aux.
- **Full-grid runs** (graph maps to a topology string): bounded vector `lo + (hi − lo) * sigmoid(raw)`.
  Topology mapping matches `dataset/dataset.h5` on 400 / 400 random 3x3 entries.
- **`inter_cell_equal` runs (886 3x3 files):** the template rebuilt from the topology string has different
  fixed values from GraviTune's graph. Re-scores were off by up to 2.9 decades (4_8, 6_1000). These graphs
  are evaluated directly (`evaluate_graph`), which matches stored to ≤ 3e-6. Two band bests come from such
  runs: 5_10 (−1.164) and 6_1000 (−0.200). Strictly, they lie outside the competition template.
  `fractional_path_total` runs (85 files) are skipped: their parameter layout is not recoverable.
- **Simplified (pruned) runs exist only on broadband.** They are scored stock and with vacuum at open
  circulator ports. With the corrected patch, vacuum never improves a design (vac − stock ≥ 0 on all 305;
  284 change). So all 305 simplified runs whose stored loss beats the full-grid best (−0.413) were scored
  (`--max-stored −0.413`, 3 `fractional_path_total` candidates skipped). That covers every run that could
  beat −0.413 after correction. 20 do. The best is −0.5034 (`20260213-093449_07de1de4`, 161 parameters,
  barely pruned), the top-10 median −0.479. The heavily pruned graphs (stock −1.135 … −0.77) all rise above
  +0.5. This confirms the [pruning study](2026-10-19-pruning-study.md).

## Defects found and fixed on the way (affect other tools)

- **`fused2/vacfix.py` gives history-dependent results.** It exec's a copy of `differometor.build`, and the
  copy creates its own empty `LINKING_FUNCTIONS`, while `differometor.simulate` indexes the original list,
  imported by reference. Linked-parameter indices from the patched build then point at whatever earlier
  builds left in the original list. Vacuum first in a fresh process fails ("Empty branch sequence"). In
  long processes, 26 of 305 broadband values were wrong, by up to 1.08 decades (07de1de4: −0.060 instead of −0.503).
  `tools/gravitune_vacuum.py` shares the original list. Its values do not depend on evaluation order, and
  they reproduce the pruning study's independent in-template embedding (idx 3: 0.66364; idx 6: 0.71068) and
  its vac numbers (0.6096, −0.503). So the pruning study's published numbers stand. Any *new* use of
  `vacfix.py` should switch to the shared-registry version. `vacfix.py` is unchanged here.
- **`gravitune_rescore._tables()` was nondeterministic.** It probed boundary signatures on a readout-less
  template with `uifo(random=True)`, which randomly turns the probed cell into a detector. 'L'/'S' then
  disappeared from the lookup in some processes, and full-grid runs were silently misfiled as unmappable.
  The table is now the fixed name map.
- `UIFOProblem.__init__` re-simulates the Voyager reference for every topology (85 % of a build).
  `cache_voyager_reference()` reuses it per grid; targets and losses are bit-identical (checked).

## Reproduce

```bash
.venv/bin/python tools/gravitune_fetch.py --jobs 16
.venv/bin/python tools/gravitune_bands.py index
.venv/bin/python tools/gravitune_bands.py score --band supernova --top 50
.venv/bin/python tools/gravitune_bands.py score --band broadband --top 50 --top-simplified 100000 --max-stored -0.413 --shard 0/12
.venv/bin/python tools/gravitune_bands.py summary
```

Set `MPLCONFIGDIR` to a writable folder if matplotlib cannot build its font cache (parallel runs crashed on it here).
Run cost: about 6 CPU-hours on a shared 14-core laptop.
