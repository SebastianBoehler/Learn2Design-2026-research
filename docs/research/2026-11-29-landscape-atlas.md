# Loss-landscape atlas: first observations (November 29, 2026)

The lab toolkit now keeps an atlas of what our runs computed (`lab/atlas/`, `bin/lab atlas build|query|sql`). This
note records what is in it and what it shows so far. All findings are observations on pooled, method-mixed runs;
they describe where our methods ended, not a uniform sample of the landscape. Intervals are 95 % bootstrap over
topologies. Snapshot: `fused2/data/lab/atlas/manifest.json` (built 21:34 UTC).

## What is recorded today

- **Runs.** 737 unique successful `result.json` under `fused2/data/` (11 byte copies counted once, 1 failed run
  skipped); 615 on the competition objective, the rest GraviTune band objectives (39) and the robust power-margin
  track (83). Every run has its best-so-far curve (157,875 points), its endpoint vector and budget (120 s to 4 h).
  70 topologies; 54 have five or more runs. Campaigns: results/ (Oct sweeps), init1, h2h, leonardo-q*, ct1, gs1,
  gx1, hx1–hx5, st1, lab, r4-dff, lib-ablation, zs-smoke.
- **Chains.** 391 runs log the end merits of their parallel rows (usually 8) in `phase_log`; CT1/HX5 runs also log
  the 16 hand-over merits of the global phase. No per-row parameter vectors are stored.
- **Power routes.** ST1's diagnostics of 100 designs (`st1-20261128/diag-*.jsonl`) were the only route data; the
  atlas now computes them for every endpoint.
- **Per-frequency loss.** Not stored anywhere before. The atlas computes it on CPU (reference dfbench, float64):
  206 of 590 distinct endpoints so far, on 15 topologies; the build keeps filling `physics.jsonl` (restartable).
  Cross-check: on the 32 endpoints ST1 also diagnosed, loss and power-route assignment agree exactly.
- **Not recorded anywhere:** intermediate parameter vectors, per-evaluation losses beyond the best-so-far curve,
  low-fidelity (coarse-grid) values. That is what the recorder adds for future runs.

## Observations

- **Basins.** Our endpoints fall into many power-route basins: 9.4 [6.9, 11.9] per topology (15 topologies with
  routes). The deepest basin holds 0.16 [0.11, 0.22] of each topology's runs; 0.70 [0.62, 0.76] of basins were
  reached by a single run. The second basin sits +0.081 [+0.019, +0.190] above the deepest; pooled basin gaps have
  median 0.17 (p10 0.02, p90 0.58). Shallower basins are visited less (Spearman ρ −0.30 [−0.45, −0.12] between
  gap and visits, 126 basins).
- **Frequency bands.** Low frequencies carry the basin structure. In three equal log-width bands, 20–108 Hz holds
  0.47 [0.41, 0.54] of the within-topology endpoint-loss variance (121–736 Hz 0.28, 824–5000 Hz 0.25). The deepest
  basin is better than the other basins in every band, but 20–108 Hz gives 0.49 [0.31, 0.67] of the gap and
  121–736 Hz 0.40 [0.31, 0.52]; above 824 Hz the share is 0.11 [−0.08, +0.29]. Basin identity explains 0.90
  [0.87, 0.93] of the low-band variance (η²) and 0.74 [0.61, 0.87] of the high band. Source: `lab atlas query bands`.
- **Chains.** At the end of a run the median row sits 0.093 [0.080, 0.107] above the run's best and 0.39
  [0.35, 0.44] of rows end within 0.02 of it: the rows mostly do not share the winning basin.
- **Time to depth.** Runs keep improving to the end: a 1,200 s screen run first comes within 0.02 of its own
  endpoint at a median 0.92 of its budget, a 4 h run at 0.92 (13,236 s). Within 0.05 of the topology's best-known
  loss: 0.40 [0.21, 0.59] of screen runs (12 topologies) and 0.24 [0.17, 0.30] of 4 h runs (40 topologies, many
  older methods). ST1's polish stages (720 s, 3,000 s) start from finished designs and are not time-to-depth data.
- **Across topologies.** The number of directional beamsplitters (circulators) in the topology tracks depth: ρ −0.85
  [−0.96, −0.56] with the best loss and −0.81 [−0.96, −0.50] with the median endpoint (15 topologies; more
  circulators, deeper), consistent with the series-arm circulator class identified in October. Parameter count
  moves with it (ρ +0.85; directional beamsplitters carry fewer parameters). Balanced homodyne readout goes with a
  smaller share of runs in the deepest basin (ρ −0.63 [−0.87, −0.19]). Evaluation speed does not predict depth
  (ρ −0.23 [−0.52, +0.06], 54 topologies). Topology features cover only the 15 topologies with physics so far.

## Evaluation recorder (future runs)

Proposal evaluated: storing every full-grid evaluation's 50-frequency vector would need a second kernel output on
every evaluation (a change to the executed engine) and about 200 MB per 10^6 evaluations. Implemented instead
(`lab/atlas/recorder.py`, via a generated runner wrapper, deployed sources unchanged): every Objective-logged
evaluation (time, loss, feasibility, 64-bit parameter digest), a 2,048-vector reservoir, every record-breaking design
in float64, and S2fTX row snapshots every 16 dispatches, written after the clock stops; per-frequency vectors are
computed offline for stored vectors. CPU on/off smoke (`lab/atlas/smoke-cpu-20261129.json`, 2,502 evaluations):
best, endpoint and all 39 curve losses bit-identical; dump 0.14 s after the clock; 0.97 MB (mostly the reservoir).
That smoke did not reach the fused loop; the snapshot hook is tested as read-only in `lab/tests/test_atlas_recorder.py`.

GPU smoke, batch b015-i000-screen (BASE, r3-c2, 1,200 s, Galvani job 3177913 on cn227, 37 min, ~0.62 A100-h):
the run succeeded with BASE's steered sha256 and wrote 25,254 logged evaluations (0.30 MB) and the reservoir
(1.14 MB). The chain snapshots failed to write (S2fTX doubles its rows at the solo fork; fixed by padding, unit test
added), so that run has no `chains.npz`. Throughput: 24,960 global-phase evaluations and 1.33 s per fused dispatch,
against 23–44 k and 0.98–1.40 s for unrecorded 1,200 s Galvani runs (an unrecorded run on the same node: 23.2 k,
1.40 s). The global phase, which the recorder does not touch, was slow by the same factor, so this is node speed.
The hook itself costs about 0.3 µs per dispatch (a copy every 16th dispatch) against ~1.1 s per dispatch; the dump
runs after the clock. Expected storage: about 1.6 MB per 1,200 s screen run, about 10 MB per 4 h run (≈ 300 k logged evaluations at 12 B each, the reservoir, and ~480 row snapshots).

Owner decision (November 29) applied: `recorder.default` is on for batches submitted from now on; both arms of
every scored pair share the setting (`lab score` refuses mixed pairs), and a recorded idea batch queues a recorded
BASE batch for any of its keys that lack one. Rows queued before this change carry no `record` field and stay
unrecorded.
