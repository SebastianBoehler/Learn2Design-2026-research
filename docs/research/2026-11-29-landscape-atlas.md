# Loss-landscape atlas: first observations (November 29, 2026)

The lab toolkit now keeps an atlas of what our runs computed (`lab/atlas/`, `bin/lab atlas build|query|sql`). This
note records what is in it and what it shows so far. All findings are observations on pooled, method-mixed runs;
they describe where our methods ended, not a uniform sample of the landscape. Intervals are 95 % bootstrap over
topologies.

## What is recorded today

- **Runs.** 832 unique successful `result.json` under `fused2/data/` (byte copies counted once, 1 failed run
  skipped); 710 on the competition objective, the rest GraviTune band objectives and the robust power-margin track.
  Every run has its best-so-far curve (168,455 points), its endpoint vector and budget (120 s to 4 h). 70
  topologies; 54 have five or more runs. Campaigns: results/ (October sweeps), init1, h2h, leonardo-q*, ct1, gs1,
  gx1, hx1–hx5, st1, lab, r4-dff, lib-ablation, zs-smoke.
- **Chains.** 485 runs log the end merits of their parallel rows (usually 8) in `phase_log`; CT1/HX5 runs also log
  the 16 hand-over merits of the global phase. No per-row parameter vectors are stored.
- **Power routes.** ST1's diagnostics of 100 designs (`st1-20261128/diag-*.jsonl`) were the only route data; the
  atlas now computes them for every endpoint.
- **Per-frequency loss.** Not stored anywhere before. The atlas computed it on CPU (reference dfbench, float64) for
  698 of the 710 endpoints on all 70 topologies (`physics.jsonl`; the 12 left arrived during the build). On the 32
  endpoints ST1 also diagnosed, loss and power-route assignment agree exactly.
- **Not recorded anywhere:** intermediate parameter vectors, per-evaluation losses beyond the best-so-far curve,
  low-fidelity (coarse-grid) values. That is what the recorder adds for future runs.

## Observations (snapshot `manifest.json`, built 23:34 UTC)

- **Basins.** Our endpoints spread over 7.5 [6.4, 8.6] power-route basins per topology. The deepest basin holds 0.34
  [0.26, 0.42] of a topology's runs, and 0.87 [0.82, 0.91] of basins were reached by a single run. The second basin
  sits +0.087 [+0.054, +0.128] above the deepest (56 topologies with two or more basins); pooled gaps have median
  0.22 (p10 0.035, p90 0.95). Shallower basins are visited less (Spearman ρ −0.33 [−0.39, −0.25], 452 basins).
- **Frequency bands.** The deepest basin is better than the other basins in every band, by similar amounts:
  −0.36, −0.44 and −0.37 in 20–108, 121–736 and 824–5000 Hz (three equal log-width bands, 54 topologies). Its
  share of the gap leans slightly to low frequencies: 0.40 [0.33, 0.48], 0.33 [0.26, 0.39] and 0.27 [0.19, 0.34]
  against 1/3 each for an even spread. The middle band carries the largest share of within-topology endpoint-loss
  variance, 0.42 [0.39, 0.46] (low 0.29, high 0.29). So basins differ across the whole spectrum, not in one band.
  (The 15-topology subset available earlier in the day pointed to the low band; the full set does not support
  that.) Between-basin η² is near 1 in every band, but most basins hold one design, so it says little.
- **Chains.** At the end of a run the median row sits 0.094 [0.081, 0.108] above the run's best and 0.39
  [0.35, 0.43] of rows end within 0.02 of it: the rows mostly do not share the winning basin.
- **Time to depth.** Runs keep improving to the end: a 1,200 s screen run first comes within 0.02 of its own
  endpoint at a median 0.91 of its budget (160 runs), a 4 h run at 0.92. Within 0.05 of the topology's best-known
  loss: 0.26 [0.14, 0.40] of screen runs (12 topologies) and 0.24 [0.17, 0.30] of 4 h runs (40 topologies, many
  older methods). ST1's polish stages (720 s, 3,000 s) start from finished designs and are not time-to-depth data.
- **Across topologies (54 with five or more runs).** More directional beamsplitters (circulators) go with deeper
  results: ρ −0.46 [−0.65, −0.22] with the best loss and −0.47 [−0.68, −0.20] with the median endpoint, consistent
  with the series-arm circulator class identified in October. Parameter count moves the other way (ρ +0.44), since
  directional beamsplitters carry fewer parameters. Deeper topologies have fewer distinct basins per run (ρ +0.40
  [+0.15, +0.60] between best loss and basins per run). Squeezer and homodyne counts show no clear relation; faster
  evaluation does not go with deeper results (ρ −0.25 [−0.51, +0.05]).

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
