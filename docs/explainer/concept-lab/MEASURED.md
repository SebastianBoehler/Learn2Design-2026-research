# Measured experiment replay

The inline chapter at `#measured` combines three uses: understanding search,
inspecting captured progress, and preparing a reviewable contribution. Nothing
has been published. Open the article through a local HTTP server.

## Three different objects

- **Physical topology G:** actual component types and orientations for topology
  376, decoded through the public dfbench helper. Grid adjacency is drawn with
  schematic positions, not measured optical lengths or a port-level ray trace.
  The reconstructed problem specification, bounds and parameter ordering exactly
  match frozen base SHA-256 `82dabcc7a88ed06039c004c519fd29e0a6dcdb3722395d8ce5c57893d7ce48eb`.
  Reconstruction used zero Objective evaluations.
- **Measured progress:** all archive improvements plus approximately 400 regular
  current-batch observations per EXP091 phase. The current statistic is the best
  feasible member of that batch; an infeasible batch has no current score.
  Both tails inherit the prefix archive. Replay clocks are phase-relative.
- **Sparse states in parameter space:** EXP091 saved initial populations and
  final best vectors, not per-step vectors. The first evaluation supplies each
  start's loss and feasibility. The first trace occurrence of the final best
  supplies its attainment time. There are 12 saved points across the three phases.
  No lines connect them; the omitted trajectory cannot be reconstructed.

PCA is fitted once across all saved 192-dimensional unbounded `z` vectors,
centered without coordinate standardization. SVD signs are fixed by making each
axis's largest absolute loading positive. The first two axes retain 49.04% and
28.04% of the saved-point variance; 22.92% is discarded. This is a statement about
these sparse vectors, not the full optimizer trajectory. Loss is the third axis.
The renderer uses a shared scale across phases and a rotatable orthographic
camera. Its layout cannot measure physical distances or local curvature.
The exported center, basis, vectors, coordinates and hashes allow reconstruction.
Physical settings θ are not projected; their reconstruction needs the recorded
bounds and public coordinate map. Gradients were not saved.

## Live means captured local artifacts

EXP092 writes count/time progress every 60 seconds, then complete batched
loss/feasibility/time traces at method completion. It does not write parameter
or gradient trajectories. The page displays capture time and flags snapshots
older than 35 minutes. Refresh fetches local JSON; it does not query a cluster.
A failed refresh clears the figures and displays the error. It never substitutes
synthetic data. No captured row means exactly that, not a measured zero.

The existing 30-minute heartbeat owns cluster observation. Before its read-only
refresh, read canonical STATUS and `docs/operations/mlcloud.md`; this command is
scoped to Galvani gfh527/gehler job 2851456 and its exact EXP092 root:

```sh
/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/bin/python \
  -m concept_lab.refresh_exp092 \
  --canonical /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026 \
  --topology run_data/visualizer/topology376.json
```

Run from this worktree. It reads atomic snapshots, verifies remote/local hashes,
retains them under the canonical lane root and regenerates the local export.
It never submits, cancels or deletes jobs. Terminal scientific validation and
cleanup still require the frozen campaign workflow, not the viewer exporter.
Lane A uses its already retained failed evidence and is not queried again.

To rebuild from already captured local evidence without SSH:

```sh
/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/bin/python \
  -m concept_lab.measured_data \
  --canonical /Users/sebastianboehler/Documents/GitHub/Learn2Design-2026 \
  --topology docs/explainer/concept-lab/data/measured-sources/topology376.json
```

The exporter verifies EXP091's terminal row against its retained hash manifest
and the frozen source archive against its deployment digest. It independently
reconstructs phase counts and feasible minima. EXP092 raw rows remain partial
or failed evidence until independently validated against frozen source.
Raw download links and SHA-256 values appear inline. An exported hash establishes
byte identity; it does not by itself establish scientific correctness.

## Future vector telemetry

`lab/telemetry/snapshots.py` is an opt-in writer, imported by no active campaign.
It samples already evaluated host vectors at most once every 60 scored seconds.
Loss, feasibility, evaluation identifier and persistent branch IDs travel with
the same vector. Branch/reset/replacement events persist separately with parent
and archive-evaluation IDs, without inventing a loss for an unevaluated proposal.
Use new branch IDs after replacement; never reuse a slot number as ancestry.
Sampling, device synchronization, serialization and I/O belong to scored time.
The caller must account for writer overhead and attach the matching bounds,
parameter order, source/base identity and coordinate contract.

A local 100-sample benchmark replayed real 4 × 192 host vectors: median 0.257 ms,
p95 0.374 ms, maximum 0.529 ms per sample including JSON write, flush and fsync;
1,495,914 bytes total. This measures CPU persistence on this Mac only. It includes
no GPU-to-host transfer, simulator work or shared-filesystem effects. A future
accelerator pilot must measure those costs before adopting telemetry. No such
pilot or new GPU campaign was launched. Reproduce with a fresh output path;
existing telemetry files fail closed rather than being overwritten.
