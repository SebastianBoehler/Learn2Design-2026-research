# Measured search explorer

The companion to [Fast search in a high-dimensional design space](../../research/2026-09-07-search-geometry.md).
The remembered terms are **target hitting time / first-passage time**. Choosing
actions to reach a target under a compute budget can be viewed as a stochastic
shortest-path problem. Search time is the cost; parameter-space distance is not.
The competition still rewards best feasible loss at four hours across topologies.

## Three historical evidence views

**Parallel paths (EXP122)** is the default historical tab. Four retained runs on topology402
contain two consecutive64-candidate populations. The viewer shows the first Adam
update, with one color per candidate and a discrete before/after control. It does
not animate invented intermediate states. Array bytes and shapes are checked
against the source-bound observation receipt; the parameter displacement is
also checked against the first clipped Adam update. PCA is fitted to the first
populations only and remains fixed. Prefix timestamps are recorder observations
after persistence, not individual candidate completion times. No replacement or
split happens in this retained step; no later ancestry is inferred.

**Landscape slices (EXP078)** displays five actual15-point triangular slices on
topologies173–177. C/A/R are real current/archive/rescue parameter states, mixed
in normalized bounded coordinates under the frozen experiment protocol. Dots
are measured. Optional translucent facets interpolate displayed heights; their
interiors and feasibility are unmeasured. Outside the triangle remains unknown.
Hashes are pinned to the retained raw rows also inventoried in the EXP124 prior
audit. This is neither a PCA surface nor the terrain beneath EXP122's paths.

**Screen & progress (EXP118)** retains the initial1024-candidate screen plus
four-hour scalar progress described below. Screening evaluations are not a
trajectory. These three views deliberately use their own topology/experiment
identities; no path is overlaid on another topology's landscape.

All geometry views support drag to orbit, Shift-drag or right-drag to pan, wheel
to zoom, and double-click to reset. Keyboard equivalents: arrows orbit,
Shift-arrows pan, +/- zoom, Home resets. Candidate selection remains available
through native controls as well as point clicks.

## Run locally

From the repository root, with Python and NumPy installed:

```sh
python -m concept_lab.search_export
python -m http.server 8766 --bind 127.0.0.1
```

Open http://127.0.0.1:8766/docs/explainer/search-explorer/. The generated export remains
under ignored `run_data/search-explorer/`; source evidence is not modified.
The exporter requires the local EXP118 closure receipt, EXP078 raw slices,
and EXP122 prefix arrays and observation receipt.
It fails explicitly if these are missing or have changed. No synthetic dataset
or remote acquisition is used. Static source alone is not a portable data bundle.

## EXP118 screen and progress

- Select one of six completed four-hour runs on topologies397/398/399. These are
  the three fresh EXP118 pairs. The398 intervention is a combined donor/refinement
  variant, not a replicate of refine64 on397/399.
- Replay the1024 initial screening evaluations. Each dot is an actual saved
  parameter vector with its matched recorded loss, feasibility and evaluation
  completion time. Screening order is not a single optimizer trajectory.
- Rotate the 3D cloud or use its overhead map. Horizontal axes are centered PCA
  of unbounded optimizer coordinates, fitted jointly to the two screens on the
  same base. Each topology has a different basis. Axes are scaled for legibility;
  projection distances cannot establish basin identity or curvature.
- Height uses asinh(loss), with ticks in original loss units. This preserves
  signed losses and compresses extreme values. Lower is better. Empty space
  means unobserved, not flat terrain. No continuous landscape is fabricated.
- Inspect points by clicking or using the keyboard-accessible candidate slider.
- Switch to the full budget to replay exact incumbent improvements against the
  paired comparator. All incumbent changes survive thinning; other current-batch
  observations are retained at approximately30s intervals. All screen batches
  are retained. Evaluation count explicitly refers to the last retained event.
- Compare target attainment at six descriptive thresholds using complete traces.
  Unreached targets are right-censored, displayed as >240min, never zero.
- Inspect base/source identities, hashes, raw JSON, arrays and the projection.

The build verifies raw/NPZ hashes against the existing closure receipt, validates
screen values against the exact trace prefix, and independently reconstructs each
four-hour endpoint against its recorded validation. That is an integrity check,
not a new scientific promotion or accounting closure.

## Live behavior and the missing path

The browser checks the local export every15seconds and offers manual refresh.
Rebuilding the export updates the open viewer. Captured time and export time are
distinct. These six runs are completed historical evidence. There is no cluster
connection or claim that the currently running campaign is being monitored.
Fetch/validation errors hide old figures and show the error.

A full geometric path cannot be recovered from loss histories. EXP118 retains
screening vectors and selected/refined states, but not the continuous population
history. Refinement merit arrays are not silently relabeled as objective losses.
Later best losses therefore have no invented position in the cloud.

## Recording contract for actual live paths

Use `lab/telemetry/native.py` in a future, explicitly instrumented campaign;
leave frozen/running experiments intact. The scientific
worker writes locally to its run directory. A separately authorized collector
copies immutable chunks; the viewer only reads them.

Each sampled evaluated vector needs scored time, evaluation ID, stable candidate
ID, loss and feasibility from that same evaluation. Preserve base/source,
topology/optimizer seeds, coordinate mapping and parameter order. A replacement
creates a new candidate ID with a recorded parent; a physical population slot is
not ancestry. Record reset/replacement events and archive identity separately.

Fix the projection from the first retained population for a live run, so incoming samples
do not move the map beneath the path. Show captured points with solid successive
connections for a continuing candidate; these are not evaluated intermediate
points. Break the line on replacement and distinguish a moment reset, which can
occur at the same position. Any fit using the full completed trajectory must
be labeled retrospective and must not be used by the optimizer.

Benchmark host transfer, serialization, synchronization and filesystem overhead
under the actual runtime, and charge it to scored time for both treatment and
control. Local CPU writer timings do not establish negligible GPU/Lustre cost.
The success check is a source-bound short diagnostic where recorded IDs and
losses match evaluator entries, replacement lineage is explicit, and overhead
is measured. The separately authorized recorder smoke uses the protocol in
`lab/telemetry/smoke_protocol.md`; its deployment identity is retained under
`run_data/recorder-smoke/`.

Across topologies, use separate maps and comparable time/score summaries.
Combining different parameter spaces into one terrain would require an additional
validated semantic alignment. Finding one universal valley is not the task.
## Full-run recorder replay

The leading panel reads `run_data/search-explorer/trajectory.json`, exported from
an actual schema-2 recorder stream. It shows successive evaluated populations,
separate candidate identities, exact archive-parent branches and moment resets.
It does not infer a surface under those paths. See
[`lab/telemetry/README.md`](../../../lab/telemetry/README.md) for recording and export.

The first complete retained example is recorder smoke2899598, topology402:
136 populations,1088 evaluated states,11 replacements and3 moment resets. The
eight-candidate,120-second schedule intentionally exercises recorder events and
is not a scientific optimizer comparison. Measured recorder work was0.971s;
the complete JSONL is3961853bytes. Both this job and its infrastructure gate
2899597 completed with exit0:0. Raw/result/controller hashes and browser checks
are retained in `run_data/recorder-smoke/retention.json`.

The dataset tells us about the optical topology and particular evaluated designs.
It does not contain the loss for every parameter combination. The full simulator
defines that function, but evaluating a two-dimensional slice still requires
additional simulator calls. PCA is a projection of measured designs, not such a
slice; several very different high-dimensional settings can overlap on this map.

## Compare runs on one topology

Build the standalone local page from the retained AN1 map and the read-only atlas database.

```sh
.venv/bin/python -m docs.explainer.search-explorer.build_comparison
```

Open `run_data/search-explorer/compare.html` directly. The page combines the AN1 map with saved evaluation samples from its recorded runs. Each sample joins a reservoir parameter vector to the loss, feasibility, and objective time at its evaluation index. All runs on the selected topology share the atlas's fixed parameter projection. Click any dot to see its provenance. The point menu lists mapped points. Atlas points with exact topology and parameter-vector matches support frequency coloring and pinned spectra.

The 3D view shows objective loss on an asinh scale. The time slider reveals samples on the recorded objective clock. The surface uses the lowest measured feasible loss in each cell of a 16-by-16 grid. A cell needs three feasible samples and each triangular facet needs three neighboring supported cells. Gaps remain visible. Different full parameter vectors can project onto the same cell, so this is a sampled minimum over a projection. The export contains private research data and stays in the ignored output directory.
