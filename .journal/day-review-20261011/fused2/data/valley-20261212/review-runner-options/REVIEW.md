# Review: VALLEY runner options (`MAX_LANES` 1536, `--starts chart-uniform`, `--allocation recycle`)

Reviewed 2026-12-12: uncommitted working tree of `lab/valley/{runner,lanes,chart}.py` and
`lab/tests/test_valley_runner_options.py`. No tracked file was edited.

## Verdict: PASS WITH FIXES

No crash, stall, accounting or default-path defect found. One behaviour of the recycle rule (F1) can quietly
spend the tail of a 4-h job on lanes that have no feasible point; fix it, or confirm the feasible count at the
cut, before a `chart-uniform` + `recycle` arm is submitted. F2–F5 are small and optional for the first runs.

## What was run

- `.venv/bin/python -m pytest -q lab/tests/test_valley_*.py lab/tests/test_agentkit_runs.py`: 70 passed.
- CPU end-to-end, the suggested command plus `--starts chart-uniform` (difo, 12 lanes, chunk 4, rung 30,
  3 slots, window 40, tolerance 100, 600 evals): `status success`, `eval_count == evaluations_total == 600`,
  one `halving` + `finalists` event, three `replacement` events with `reason: settled`, final states
  6 paused / 3 retired / 3 active, 191 parameters, `library = {kind: chart-uniform, seed}`.
- 200,000 `chart_uniform` draws on the test chart: forward inside the box, pullback finite everywhere.
- 1536 `ValleyStep(191)`: 448 MB of eigenbases, allocated in 0.02 s; one cold observe + propose per lane
  costs about 1 ms on the Mac.

## Findings, by severity

### F1 (medium, behaviour): a lane with no feasible point holds a finalist slot forever
`lanes.py:196-198`. `_settled` requires a finite `old_best`, so a finalist that never becomes feasible is
retired only on radius collapse. The reserve is ranked feasible-first, so once its feasible lanes are used up,
every settled (feasible) finalist is swapped for an infeasible lane that then cannot leave. After `--slots`
such swaps the whole evaluator works on lanes with no feasible point until the clock ends, and retired lanes
never return.

How likely: promotions per run are about (queries − lanes × rung) / window, roughly 100 for 2.3M queries,
1344 lanes, rung 500, window 16000. The lock needs fewer than about `slots` + 100 feasible lanes at the cut.
In the CPU run with chart-uniform starts only 2 of 12 lanes were feasible at their start and 4 of 12 after
30–70 queries; two never-feasible lanes (2, 3) ended in slots. I have no measurement at rung 500.

Fix (`lanes.py`, replace lines 196-198):
```python
        old_queries, old_best = marks[0]
        if lane.queries - old_queries < self.window:
            return False
        if not math.isfinite(lane.best_loss):
            return True  # a full window in the slot without a feasible point
        return math.isfinite(old_best) and old_best - lane.best_loss < self.tolerance
```
A lane that turns feasible inside its window still counts as gaining (old best infinite, new best finite).
Update `test_recycling_never_retires_a_lane_without_a_feasible_point` (test file lines 69-76) to expect a
`settled` replacement after one window, and add a case where the lane turns feasible inside the window and
stays. If the current rule is intended, keep it and instead read the feasible-lane count at the cut from the
first run's `halving` event before launching more.

### F2 (low, throughput): `--slots` not a multiple of `--chunk` leaves the last batch short
`runner.py:245-248`. After the cut each sweep sends `ceil(slots / chunk)` calls; `--slots 20 --chunk 12`
costs two calls for 20 rows (about 17 % fewer rows per call) and compiles a second batch shape. The default
24 with chunk 12 or 4 is fine. Fix: add `a.slots % a.chunk == 0` to the recycle validation, or note it in the
help text.

### F3 (low, tests): gaps in what the tests pin
`lab/tests/test_valley_runner_options.py`.
- No accepting case: every `main(...)` call must fail, so a validation that rejected all recycle arguments
  would pass. Add one test that `parser().parse_args` plus the recycle check accepts
  `--allocation recycle --rungs 500 --slots 24`, or a stubbed `Run.setup` test asserting
  `isinstance(run.allocation, RecyclingAllocation)` and `rung == a.rungs[0]`.
- Nothing asserts that `chart-uniform` leaves lane RNG streams untouched or that the default path keeps its
  `initial_y_sha256`. By reading, both hold (see below); a two-line test comparing
  `SeedSequence(seed).spawn(n)` use across `--starts` values would pin it.
- `chart_uniform` test covers one scalar and the mirror radius; add the squeezer pair, the angle range and
  `np.isfinite(chart.batch_pullback(y, ones)).all()`.
- `test_lane_bound_allows_wide_arms` asserts `>= 1344`, not the value; harmless.

### F4 (low, validation): recycle-only flags are silently ignored under `--allocation halving`
`runner.py:245`. `--slots`, `--settle-window`, `--settle-tolerance` without `--allocation recycle` run the
paper schedule with no message; a forgotten `--allocation recycle` in `--flags` would cost a job. Fix: give
the three options `default=None`, fill the defaults (24, 16000, 3e-4) inside the recycle branch, and
`p.error` if any is set under halving. Note that this changes `config` values for default runs from numbers
to null, so if byte-stable `config` matters, keep the current form and accept the risk.
`--settle-tolerance inf` is accepted (every feasible finalist leaves after one window); `nan` is rejected.

### F5 (docs): `lab/valley/README.md` does not mention the three options
The "Implementation choices" table still says default 48 lanes and describes only halving and donor starts.
Add one row each for `--starts uniform|chart-uniform` and `--allocation recycle`, marked "Extension".

## Checked and found correct

- **Default path.** `--starts donors|uniform` call the same functions with the same arguments; `chart.inverse`
  now runs before `SeedSequence.spawn` instead of after, which consumes no randomness. `Allocation` is built
  with the same arguments. The only change in a default `result.json` is four added `config` keys and the new
  source hashes.
- **Seed streams.** `chart_uniform` draws from `default_rng([seed, 0xC4A7])`; box-uniform uses
  `[seed, 0x5EED]`; lanes use `SeedSequence(seed).spawn(lanes)`. The three are distinct and lane streams are
  the same for every `--starts` value.
- **`initial_y_sha256` and schema.** The hash covers the float64 C-ordered chart coordinates in all three
  branches. `library`, `donors` (`[]`) and the endpoint records keep their shapes. `replacement` events gain
  `reason` and `lane_queries`; `lab/valley_next/fable` readers use only `lane`/`substitute`/`lanes`. No code
  in `lab/` branches on the state strings, so the new `"retired"` is safe.
- **Query accounting.** Retired and paused lanes stay in `Run.lanes`, so `finish()`'s
  `eval_count == sum(lane.queries)` holds (600 == 600 in the run).
- **Main loop.** After the cut `active` always holds exactly `min(slots, valid lanes)` lanes: swaps are
  one-for-one, and `invalid_start` can only arise on a start query, which precedes the cut. Every loop pass
  queries each active lane once, so the loop cannot spin without evaluating, and with an empty reserve lanes
  run to the clock. `--max-evals` ended the run on the exact row count.
- **Roughness probes and collapse.** A lane paused between its two probes keeps `pending` and
  `restore_radius` and resumes with the second probe, as in the existing replacement path. A reserve lane
  that was already collapsed when paused costs one query before it is passed over. Plain Adam never
  collapses and settles on the loss rule alone.
- **Settle window.** Marks start at the first check in the slot (cut + 1 query, or promotion + 1), so every
  finalist gets at least one full window; the comparison spans between 1 and 1.125 windows.
- **`chart_uniform`.** Polar radius 0 and scalar coordinates 0 or S have probability zero, and `_polar`
  keeps the pullback finite even there. Mirror tunings land in ±90°, beamsplitters in ±127.3°, squeezer
  angles in ±90°, which is the same branch `chart.inverse` gives donors. The arcsine law does put about 0.6 %
  of scalar draws where the chart Jacobian is below 1 % of its maximum; those coordinates start slowly but
  are not stuck. All 12 lanes of the CPU run had finite start gradients.
- **1536 lanes.** 448 MB of eigenbases against the 60–64 GB job requests; `result.json` grows to a few MB.
  The cut needs lanes × rung queries (768k at rung 500), which fits difo on an H100 but not the reference
  core: there a wide arm never reaches the cut and ends as a plain round-robin with status success.
- **Cluster flags.** `chart-uniform`, `recycle`, `3e-4` and a single `--rungs` value contain no comma and
  match `submit.sh`'s `^[A-Za-z0-9._=: -]*$`.

## Style

- "chart-uniform" is uniform in polar radius, so it is not uniform in area of the (y_i, y_j) plane; the
  docstring says so, the `--help` text does not.
- `chart_uniform` is duplicated in `lab/valley_next/fable/startprior.py` and `RecyclingAllocation` in
  `allocation.py`; the prototypes could import from `lab.valley` once this lands.
