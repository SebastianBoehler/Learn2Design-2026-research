# Measured two-coordinate preview of the three submitted rounds

This is a local teaching artifact with real UIFO evaluations and recorded
candidate ancestry. It does not compare official four-hour endpoint performance.

The standalone viewer is
`run_data/rounds-visualization-preview-20261003/index.html`. Its embedded Plotly
runtime and measured data work offline. Adjacent JSON/JSONL files provide the
raw receipts; `manifest.json` hashes the bundle and reproduction source.

## Physical slice and measurement

The public donor is dataset entry 0, hash `a4486bd98582c3fb58f2b94b`, topology
`ABBGDGBEA-SLLLSDSLSLSL`, size 3, with 194 continuous parameters and 50
frequencies. Its reproduced loss is 0.49631598528228343, physically feasible,
versus saved loss 0.496315598487854. These values agree within 1e-5.

Only parameter 101 (`mr32/reflectivity`) and parameter 60
(`ml22/reflectivity`) vary. The other 192 physical settings stay at the donor.
The axes were chosen by the largest absolute reflectivity gradients at that
donor, rather than by comparing algorithm endpoints.

Each axis contains 12 uniformly spaced bounded settings plus the exact donor
coordinate: 13 by 13, or 169 measured points, of which 42 are feasible.
The public Objective recorded 504.851337 seconds on the local CPU for the grid.
Cold compilation adds time. This is not a GPU throughput estimate.

The surface interpolates between these coarse points. It cannot establish
unsampled minima, basin boundaries or fine structure. Gray surface colors mark
infeasible samples, not a continuously measured feasibility boundary. Both
physical and logit coordinate displays refer to the same two parameters.

## Submitted policies and teaching changes

- Round 1: submission 48, one Adam chain, archive return and memory resets at
  20% and 60% of the time budget.
- Round 2: submission 213, method S, 16 donor-initialized chains, selection and
  replacements. Eight correction counters reset with moments; eight continue.
- Round 3: submission 366, method N, the same population architecture with all
  correction counters continuing after moment resets.

The source is extracted from the hash-checked submitted ZIPs. Instrumentation
records evaluated states and exact parent evaluation IDs. Submitted files are
preserved. The Objective wrapper expands each two-coordinate candidate into
the fixed 194-coordinate physical design before calling the public Objective;
it applies the sigmoid chain rule to selected gradients.

All three teaching runs use optimizer seed 31003 and a target of 180 scored
seconds. Round 2 and 3 omit the expanded 1,024-candidate screen and begin with
16 donor-initialized candidates. Batch size is capped at eight for local memory.
The restriction changes the optimization problem, and the omitted screen
changes initialization selection. These are not unchanged benchmark runs.

Only accepted main-loop evaluations appear as paths and best-feasible curves.
Donor preparation and any final unrecorded work do not appear in those curves.
Long batches can overshoot the target time. Exact elapsed times, phases and
terminal states are in each round's JSON and raw JSONL.

Dashed connections represent recorded replacements or archive returns.
Intermediate points on these lines were not evaluated. A replacement with no
subsequent accepted evaluation has no drawable child endpoint. Round 2 and 3
have very few recorded steps; this preview does not demonstrate the long-term
effect of correction-counter policies.

The corrected viewer gives each round its own surface and loss curve, with
common axis ranges. It marks the initial interval without a recorded state:
first accepted frames occur at 4.320s, 128.258s and 125.361s, respectively.
These times include work before the first completed main-loop batch; the
absence of an earlier trajectory is not proof of inactivity. Round 2/3 first
frames have identical 16 vectors and losses. At their second frames eight
vectors remain identical and eight differ; maximum paired loss difference is
0.000814881845. Their best recorded feasible loss is identical. Small changes
and overplotting previously made the combined viewer look like one run.

The existing 13-by-13 reflectivity raster has one strict four-neighbor sampled
minimum. This does not prove a single continuous basin or exclude finer
structure. It provides no measured basis for drawing several distinct valleys.

## Additional phase slice

The human requested more landscape structure and an explanation of donor-based
parallel search. The corrected viewer includes a separate workflow diagram and
a link to `phase.html`. This additional measured slice frees tuning 153
(`m34/tuning`) and 117 (`mr33/tuning`), chosen by the strongest absolute tuning
gradients at the same reproduced donor. The other 192 physical values stay fixed.

`phase-detail.json` and `phase-detail.jsonl` retain 324 evaluations, 197 feasible,
with 313.702592 scored seconds on local CPU. Each axis samples one bounded
180-degree mirror-tuning interval plus the original donor coordinate. The
measured structure includes narrow diagonal low-loss regions. Optical tuning
is periodic; visually separated low regions can belong to one periodic valley.
The sampled/interpolated surface does not establish independent full-space basins.

The original round trajectories do not belong to this phase slice. `phase.html`
shows only the measured surface and marks unfeasible points. New optimizer runs
on these two parameters would be required to add compatible paths.

The initial symmetric phase probe included angles outside the physical bounds
because donor values were close to -360 degrees. Its JSON and invalid-domain
receipt are preserved and excluded from the viewer. A later detail-measurement
attempt was interrupted after an import-only source edit during execution;
its partial raw and both source versions remain in
`phase-detail-source-drift-attempt/`. The completed replacement used unchanged
source, and the renderer verifies its source hash, raw/summary equality, terminal
completion and physical bounds. This local work used no cloud resources.

Rebuild the additional viewer with
`.venv/bin/python -m lab.rounds_visualization.phase_view`.
`phase-manifest.json` hashes the measurements and viewer separately.

An initial reduced 64-candidate screening attempt exhausted the short budget
before a recorded main population existed. Its failed raw log and failure
receipt are retained separately. No endpoint is claimed for that attempt.

## Reproduction and validation

Code: `lab/rounds_visualization/`. Focused gradient and fixed-coordinate checks:
`.venv/bin/python -m pytest lab/tests/test_rounds_visualization.py -q`.
The repository audit also validates all existing research contracts.
The completed audit passed 2,123 tests with three expected fixture warnings;
artifact, doctor and campaign audits were valid. Browser checks exercised method
filters, physical/logit coordinates, surface visibility, the time slider and
playback through its stopped final state, without browser errors. Raw and derived
replays agree, all three slice identities match, and submitted ZIP hashes match
their retained submission manifests.

Use `.venv/bin/python -m lab.rounds_visualization.render` to rebuild the viewer
from the retained measurements. It rejects empty, incomplete or inconsistent
replays and differing slice identities. No optimizer needs to rerun.

Fresh measurements require changing the module's `OUT` constant to a fresh
directory, then running `pilot` and `measure` as modules. Existing raw outputs
are protected against replacement. No cloud resources or Codabench submission
changes were used for this preview.
