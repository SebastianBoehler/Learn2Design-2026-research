# Review: VALLEY runner `--allocation probe` (probe and refine)

Reviewed 2026-12-12: uncommitted working tree of `lab/valley/{probe,runner,lanes}.py`, `lab/valley/README.md`
and `lab/tests/test_valley_probe.py`. No tracked file was edited, no cluster was touched.

## Verdict: PASS WITH FIXES

The implementation is correct on the points that decide whether a result can be trusted: coarse rows and both
compilations are charged to the scored clock, the reported `best` comes only from 50-frequency rows, refine lanes
start exactly at the coarse endpoints with new curvature, and both query counters are checked.

Two items block the intended Ferranti submission. F1: on the H100 a coarse row costs about 0.7 of a full row,
not 0.2, so the planned probe stage takes 55–85 % of the 4 h on R4-class topologies and more than the whole
clock on slow harvest topologies. F2: `probe.py` is missing from the cluster deploy map, so the redeployed
runner fails at import. F3 breaks the log analysis on probe runs. F4–F8 are small.

## What was run

- `.venv/bin/python -m pytest -q lab/tests -k valley`: 74 passed, 3 skipped.
- The coordinator's CPU smoke (seed 23618854, optimizer seed 5, 16 lanes, 40 probe queries, rung 20, 4 basins
  x 2, jitter 0.05, refine rung 20, 120 full rows): `status success`, `eval_count == evaluations_total == 120`,
  `coarse_evaluations_total == 480`, 480 coarse rows all `scored: false`, `query: null`, `best: null`;
  events `halving` and `finalists` (probe), `basins` at t = 76 s, first full row at t = 135 s (its compile is
  on the clock), `return` at 168 s. Only 1 of 16 probe lanes had a feasible coarse point; the other three
  basins came from never-feasible lanes by current loss.
- Fresh objectives built on their own, evaluated at the four basin endpoints and at the reported best:
  the 50-frequency sensitivities equal the logged start rows of refine lanes 16, 18, 20, 22 to all printed
  digits (5.450753555450151, ...), and the reported best is reproduced to one ulp. So the full objective is
  not altered by the coarse one, and copy 0 of each basin starts at the coarse endpoint. The fresh
  10-frequency value at lane 11's endpoint equals the logged `coarse_best`. Coarse and full sensitivity
  differ by 0.03–0.05 at these shallow points.
- Chart round trip `forward(inverse(x))` on all 16 coarse endpoints of the real 191-parameter chart (53 mirror
  pairs, 5 squeezer pairs): worst error 2.8e-15 of the box width. Box faces round-trip exactly; angles on the
  box face (±360°) return as 0°, the same optical state, and cannot come out of `forward`.
- Per-row cost from H100 raw: `b163-i075-r4-fer/r4-c2` query log (first 96,000 rows) and `result.json` timing
  of b158–b178.
- `python -m lab.valley_analysis.logs` on the smoke directory: `KeyError: 5` (F3).

Not checked: anything on the clusters, including whether Ferranti's `differometor_fast` 0.1.x accepts
`n_frequencies=10` with `allow_unverified`, and the coarse evaluator time on an H100. Determinism was checked
by reading only.

## Findings, by severity

### F1 (high, budget): a coarse row costs about 0.7 of a full row on the H100, so the planned probe does not fit
`probe.py:4` ("about 0.2 of a full query"), board entry 15:30 ("the probes are only 5x cheaper"),
`runner.py:194-203` (no time limit on the probe stage).

The 0.2 holds for the evaluator alone (CPU smoke: 45 ms coarse vs 261 ms full per row, ratio 0.17). On the
H100 the evaluator is less than half of a row. b163 r4-c2, first 96,000 rows: evaluator 3.08 ms, optimizer
algebra 4.51 ms, chart 0.09 ms, wall 7.8 ms per row without the compile. The algebra (SR1 eigen-update and
step, NumPy on one CPU core, 191 dimensions) does not depend on the frequency grid; it was 4.0 ms per coarse
row on the Mac too.

Planned command: 1536 x 500 + 768 x 500 + 384 x 1000 = 1,536,000 coarse rows.

| topology class | coarse row | probe stage | share of 14,400 s |
|---|---|---|---|
| R4 (b163/b173), evaluator ratio 0.17 | 5.2 ms | 8,000 s | 56 % |
| R4, no evaluator saving on the GPU | 7.8 ms | 11,900 s | 83 % |
| harvest b178 c2–c5 (first rung 12–14 ms full) | 7.6–9.3 ms | 11,700–14,300 s | 81–99 % |
| harvest b178 c1 (first rung 20 ms full) | 14 ms | 21,800 s | over the clock |

When the clock ends inside the probe stage the run returns `status failed`, `best null`, error
"no finite feasible evaluation". That is loud, not misleading, but the 4 h are lost. When it ends shortly after,
the run succeeds with a result that mostly reflects a short refine stage.

Fix, both parts:
1. Size the probe from measured cost. First run one short Ferranti job (for example `--budget 900 --lanes 96
   --probe-queries 200 --probe-rungs 100 --basins 12 --rungs 200`) and read `coarse_evaluator_seconds /
   coarse_evaluations_total` and the `basins` event time. Then choose lanes and probe queries for the share of
   the clock you want. At 5.2–9.3 ms per coarse row, 384,000 rows cost 2,000–3,600 s: `--lanes 768
   --probe-queries 1000 --probe-rungs 250:500`, or `--lanes 384 --probe-queries 2000 --probe-rungs 500:1000`
   if rank needs 2,000 queries to mean anything (board weak point 2).
2. Add a clock limit so the stage can never eat the run. `probe.py`:
```python
    def __init__(self, lanes, probe_queries, probe_rungs, basins, separation, per_basin, bounds, spawn, refine,
                 deadline=math.inf):
        ...
        self.deadline = deadline

    def advance(self, now):
        events = [dict(e, fidelity=self.phase) for e in self.inner.advance(now)]
        late = self.phase == "probe" and now >= self.deadline
        if self.phase == "probe" and (late or not self.inner.active):
            for lane in self.inner.active:
                lane.state = "probe_clock"  # stopped by the clock limit, still ranked
            ...
            events.append(dict(phase="basins", t=now, reason="clock" if late else "queries", ...))
```
   `runner.py`: flag `--probe-seconds` (float; in `PROBE`; validated `0 < probe_seconds < budget`), passed as
   `deadline=a.probe_seconds`. Add a test: lanes below `probe_queries`, `advance(deadline)` switches with
   `reason == "clock"`. Correct the docstring and README to "the evaluator part is about 0.2; a whole row
   about 0.7 on the H100".

If the coarse stage should really be cheap, the lever is the optimizer, not the grid: Adam rows cost 0.05 ms of
algebra (b152, b156). A probe-only step rule would be a separate option and a separate review.

### F2 (high, deployment): `probe.py` is not in the cluster deploy map
`lab/agentkit/project.json:127-134` (Galvani) and `:235-242` (Ferranti) list the deployed `lab/valley` files by
name; `probe.py` is absent, and `runner.py:22` imports it unconditionally. After deploying the new `runner.py`
every VALLEY job fails with `ModuleNotFoundError: lab.valley.probe`, including the pending b176 and b177 jobs
(539271–539290), which import the package when they start.

Fix: add to both maps
```json
    "src/pkg/lab/valley/probe.py": "lab/valley/probe.py",
```
and deploy `probe.py` in the same step as `runner.py`. A test that every `lab.valley.*` module imported by
`runner.py` appears in each deploy map that contains `runner.py` would catch the next one.

The pending jobs will run the new `runner.py`. By reading and by the existing runner tests, the default,
`halving` and `recycle` paths are unchanged (same lane order, seeds, `initial_y_sha256`, counters); the query
rows gain `coarse_query` and `fidelity`. Their `sources_sha256` will record the new files.

### F3 (medium, analysis): `lab/valley_analysis/logs.py` crashes on probe runs
`logs.py:103-109` and `:123-126`. The probe stage adds its own `halving` and `finalists` events. `analyse`
builds `lanes` from scored rows only, so the probe lane numbers in those events are missing: `KeyError`
(reproduced on the smoke). Fix:
```python
        if event["phase"] != "halving" or event.get("fidelity") == "probe":
            continue
...
        if e["phase"] == "finalists" and e.get("fidelity") != "probe":
```
Any other reader that takes the first `finalists` event of a `phase_log` now gets the probe one.

### F4 (medium, design of the first run): 24 basins with `--rungs 2000:4000` changes two things at once
`runner.py:155-158`. The refine stage is the plain `Allocation`: 24 -> 12 -> 6 finalists. Six lanes then hold
the evaluator for the rest of the clock in half-filled calls. Partial calls cost more per row: b164 (24
finalists, full 12-row calls) 3.1 ms evaluator per row, b158/b162 (4 finalists) 4.6–4.9 ms. And the run differs
from its natural control b173/b178 (192 uniform starts, rungs 500:1000:2000:4000) in both the starts and the
allocation, so a difference cannot be assigned to the probe selection.

Suggestion, not a code fix: for the first arm use `--basins 192 --rungs 500:1000:2000:4000`, the b173 allocation
on probe-selected starts, on b173's topologies and seeds. Otherwise keep finalists a multiple of 12
(`--basins 48 --rungs 2000:4000`, or `--basins 24 --rungs 2000`). Copy 0 of each basin logs the full-grid loss
at the coarse endpoint as its `start` row, so the rank agreement between `coarse_best` and the full grid can be
read from the first run.

### F5 (low): an invalid start can be chosen as a basin
`probe.py:43-51`. Lanes with a non-finite coarse start loss (`state == "invalid_start"`) have a finite
`current.x` and rank last, so they fill basins when fewer than `--basins` distinct endpoints exist. The refine
lane is then invalid again. Fix: in `select_basins`, `if getattr(lane, "state", "") == "invalid_start": continue`.

### F6 (low, reporting): fields that read wrongly on probe runs
- `runner.py:289`: `evals_per_second` divides full rows by the whole wall time, probe stage included. Add
  `coarse_evals_per_second` or document it. `optimizer_seconds`, `chart_seconds` and `compilation_seconds`
  mix both stages; the split is only recoverable from the query log.
- `runner.py:280-281`: when the clock ends in the probe stage the error says "no finite feasible evaluation".
  Say "clock ended in the probe stage" when `self.evaluated == 0 and self.coarse_evaluated > 0`.
- `runner.py:268-274`: refine lanes do not record their source lane and copy index; they follow only from the
  order in the `basins` event. Set `lane.source = (source.number, copy)` in `spawn` and write it.
- `probe.py:81`: the event key `fidelity` holds `probe`/`refine`, while rows and lanes use `coarse`/`full`.
  Name it `stage`.
- `lab/valley/rescore.py:31-43` rescoring a probe result compares each coarse lane's 10-frequency `saved_loss`
  with the stock 50-frequency loss without saying so. Carry `lane.get("fidelity", "full")` into the endpoint.

### F7 (low, tests): the runner side is covered only by the smoke
`test_valley_probe.py` tests `select_basins`, the phase switch and the arguments on stub lanes. Nothing pins
`Run.spawn` (copy 0 unjittered, copies jittered, fresh `ValleyStep`, `fidelity == "full"`, numbering from
`len(self.lanes)`), the routing in `Run.query` (coarse rows never set `self.best`, `scored` false, separate
counters) or the accounting check in `finish`. One test with the `Batch` stub of `test_valley_runner.py` and two
fake evaluators would do.

### F8 (info)
- `--basin-jitter` with `--per-basin 1` is accepted and ignored.
- The separation is a linear unit-box RMS: tunings span ±360° in the box but the chart reaches ±90° (±127° for
  the centre splitter), and −90° and +90° are the same state. With donor-free starts the 0.01 default only
  removes exact duplicates (smoke minimum 0.36). The docstring's "basins" are distinct endpoints.
- All probe lanes keep their eigenbases until the end (about 450 MB at 1,536 lanes); harmless at 64 GB.

## Checked and found correct

- Clock: one wall clock from the full objective's `start_logging`; `budget_exceeded` is computed from the time
  at each read, so it ends the probe stage too. The coarse objective has no budget and always logs. Both
  compilations fall inside the clock.
- Scoring: `self.best`, `curve`, `curve_queries` only from full rows; coarse rows carry `scored: false` and
  their own counter; `finish` checks both objectives against their lanes.
- No coarse information in the full model: each refine lane has a new `ValleyStep`, radius and roughness
  state; a call that mixes fidelities raises.
- Phase switch happens inside `advance`, so `active` is never seen empty between stages; no basins or a clock
  end in the probe stage give `status failed`.
- Ranking: `CoarseAllocation.rank` is `coarse_rank`; paused and replaced lanes stay candidates; collapse
  replacement works in the probe stage.
- Seeds: refine streams `[optimizer_seed, 0xBA51, source, copy]` are separate from the lane streams and from
  `chart_uniform`.
- Submission: the intended flags pass `submit.sh`'s pattern and contain no comma; probe flags are refused
  outside `--allocation probe`, recycle flags inside it; `--nfreq 10` is refused with probe.
- Logging load: the coarse objective stores one time stamp and one loss per call, about 128,000 calls for
  1.5M rows, the same order as existing wide runs.
