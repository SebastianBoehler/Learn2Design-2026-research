# Review: K1 start files, cell generator, agent cell and protocol

Reviewed 2026-12-12: uncommitted working tree of `lab/valley/{runner,starts}.py`, `lab/valley/README.md`,
`lab/valley_next/k1/`, `lab/tests/test_valley_{start_file,k1}.py` and
`docs/research/2026-12-12-k1-protocol.md`. No tracked file was edited, no cluster was touched, nothing was
committed. Scratch outputs are outside the repository.

## Verdict: PASS WITH FIXES

The code is correct. Start files are read, checked and recorded as described, the other start paths are
unchanged, the four cells differ only in the factor varied, and the rejects are the lanes' states at the
500-query cut. The real runner accepted the generated c1 start sets on the live objective.

The fixes are in the protocol and the brief. F1: the "learned side" is close to a fixed per-property table,
and for the masses it is the uniform start law read in log units, so HL − HC cannot be read as learning from
the rejects. F2: the depth readout is undefined for lanes without a feasible point, and feasibility differs
between cells from the first query. F3–F5 concern what a positive dose result, a null at 2,000 queries and
the agent contrast can be claimed to show. F6–F10 are small.

## What was run

- `.venv/bin/python -m pytest -q lab/tests -k "valley or k1"`: 121 passed, 3 skipped. The full `make audit`
  was not run (loaded Mac).
- Hash question (item 2). Local `uniform_starts` for r4-c1 (192 lanes, optimizer seed 506450585) on the
  live local objective: bounds and parameter order equal `Space`'s; `initial_y_sha256` is `af61d25c…`,
  b173 recorded `acad3d28…`. Evaluated lanes 0–3 and 96–99 once locally (8 rows, one process) and compared
  with b173's logged start rows: sensitivity agrees to 3e-12 … 1.5e-11 relative, penalty and feasibility
  equal. Details under F7.
- `uniform_starts(…, 96, seed)` equals the first 96 rows of the 192-lane draw, and
  `SeedSequence(seed).spawn(96)` gives the first 96 lane streams of `spawn(192)`.
- Reject extraction on c2 against its query log (the implementer did c1): 96 rejects, each with exactly 500
  rows, none after global row 95,997; `final_loss`, `final_feasible` and `best_loss` equal the last accepted
  row and the best feasible row. 51 of the 96 come from lanes 0–95, as the protocol says.
- `make_cells`, `export_rejects`, `validate` on b173 c1 into scratch: 36.5 % and 79.7 % on a face, as stated.
- Real runner, c1, `--starts file --start-file k1-high-learned|k1-high-coin --lanes 96 --max-evals 96`
  (one process, 96 rows each): `status success`, recorded `library.sha256` equals the manifest's hash,
  all 96 starts finite, no invalid start.
- Source drift since b173 (`d3f290704`): `chart.py`, `evaluator.py`, `step.py`, `secular.py` identical;
  `lanes.py` gained one attribute; the runner changes sit in probe branches. The halving path is unchanged.

Not checked: anything on a cluster; cases c3–c10 (their b173 results do not exist yet).

## Findings

### F1 (high, protocol): the learned side is mostly a property-level table; for masses it is the start law

`lab/valley_next/gpt/launch.py:19-26`, protocol lines 45-57 and 105-107. Measured on the c1 and c2 rejects,
upper share in normalized units (log for mass and length):

| Property (columns c1 / c2) | At the start | At the cut | Side changed in 500 queries | In the learned cells |
|---|---|---|---|---|
| mass (53 / 54) | 0.994 / 0.994 | 0.984 / 0.988 | 1.5 % / 1.2 % | 0.93 / 0.93 |
| reflectivity (53 / 54) | 0.49 / 0.50 | 0.74 / 0.72 | 43 % / 40 % | 0.74 / 0.72 |
| power (6 / 9) | 0.46 / 0.52 | 0.20 / 0.25 | 39 % / 42 % | 0.20 / 0.25 |
| length (16 / 16) | 0.99 / 1.00 | 0.69 / 0.69 | 31 % / 31 % | 0.57 / 0.55 |
| db (5 / 2) | 0.48 / 0.48 | 0.48 / 0.52 | 12 % / 23 % | 0.48 / 0.52 |

Masses are 40 % of the nonangular coordinates and do not move (median displacement 1e-4 of the log box). A
box-uniform mass lies above the log midpoint (1.4 kg) 99 % of the time, so "learned: heavy" comes from the
start law, not from the descent. For the other properties the two topologies give nearly the same shares,
and the per-column spread is close to binomial (reflectivity: sd 0.075–0.087 against 0.051), so the rejects
teach little that is specific to a site or a topology. Cooling is done in linear units and the side is read
in log units, which flips about 5 % of mass sides (0.98 to 0.93).

Failure scenario: HL beats HC and the result is reported as "online learning of sides works". The same
sides are available from a five-number table with no probe, and part of the effect is heavy mirrors and low
laser power. On c1 at query 1 the feasible starts are 3 of 192 (uniform), 52 of 96 (HC) and 94 of 96 (HL),
with median start sensitivity 6.57, 7.56 and 8.97: the learned low powers remove the penalty and nothing more.

Fix: add a start set per case, `k1-high-fixed`, with the distances of HC and sides drawn from shares frozen
on c1–c2 (mass 0.93, reflectivity 0.73, power 0.23, length 0.56, db 0.50). In `make_cells.build` after
`launches` (line 52), on the nonangular columns:

```python
f = fractions of launches["high", "coin"]; slack = np.minimum(f, 1 - f)
upper = np.random.default_rng([int(seed), 0xF1ED]).random(f.shape) < share_of_each_column's_property
fraction = np.where(upper, 1 - slack, slack)   # then to physical units exactly as launch.py:31-32
```

Read learning as HL − HF and the prior as HF − HC (8 more jobs, about 3.4 A100-h). Add to the manifest the
per-property upper share at the start (regenerated with `uniform_starts`), at the cut and in each cell.
Without the extra cell, reword the Learning decision: HL against HC tests a side prior, not learning.

### F2 (high, protocol): depth is undefined without a feasible point, and feasibility differs from query 1

Protocol lines 88-89 and 93-96. Per-lane best feasible loss does not exist for lanes that never become
feasible (14 of the 96 c1 rejects had none after 500 queries), so quartiles, case differences and standard
errors are not defined as written. Feasibility also separates the cells at once (F1 numbers), so "share of
lanes with any feasible point" and any depth statistic that drops infeasible lanes will favour HL for a
reason unrelated to descent.

Fix: state that a lane without a feasible point ranks last and that a quartile falling on such a lane is
reported as "not reached" with the count, never averaged. Add the penalized loss at the lane's accepted
point (`loss` in the query log, defined for every lane) as a second depth readout. Name one primary readout
per question before any job: for example the first-passage count at level 0 by 500 queries (the donors'
signature, 53 of 384 against 0 of 384) and the cell's best feasible loss at 2,000. The other readouts are
then descriptive. Also report invalid starts per cell.

### F3 (medium, protocol): HL − U and HC − U are package contrasts, not the dose

Protocol lines 93, 102-104; `launch.py:22-28`. The face cells differ from U in three ways: faces, the law
of the off-face coordinates (truncated sin² against box-uniform), and the log scale for masses and lengths
(in HC about 40 % of the masses sit near 10 g; in U 99 % are above 1.4 kg). A null against U still kills the
package. A positive HC − U cannot be attributed to faces.

Fix: either add a zero-dose cell with the same interior draws, sides and angles (probability 0; in
`matched` that is one more entry in the density tuple at `launch.py:27` and consumes no random draws, so
the four existing cells keep their hashes; coordinate with the module's owner), or call HL − OL and HC − OC
the dose (0.80 against 0.37 on c1) and HC − U "package against uniform".

### F4 (medium, protocol): the kill is stated beyond the measured horizon

Protocol lines 102-104 ("starting on faces is dead in this form"). The read is at most 2,000 lane queries.
A coordinate started 0.001 from a bound has a chart derivative 0.063 of its mid-box value
(`du/dy ∝ 2√(u(1−u))`), so face lanes start slowly in exactly those coordinates. AGENTS.md: short screens
do not reject four-hour families.

Fix: "dead as an explanation of the donors' early descent (up to 2,000 lane queries); the four-hour value
of face starts is not tested here".

### F5 (medium, agent cell): the matching claim is overstated and cases can leak into each other

`AGENT_BRIEF.md:4, 30-46`, `export_rejects.py:28`, protocol lines 116-125 and 79-81.

1. The brief links the protocol, which gives the HL recipe (0.8, learned sides, 76 % upper) and donor
   statistics, while the same statistics are forbidden elsewhere. A − HL then compares HL with an agent
   that was shown HL.
2. The protocol lists the optimizer seeds and the export keeps lane numbers. With `uniform_starts` the
   agent can rebuild all 192 start points: each reject's displacement, and which starts ranked in the
   better half. The algorithmic cells use neither.
3. "Donor-free runs of other topologies" admits b173 c3–c10 and the K1 results of other held-out cases,
   including the agent's own cell there. Later cases are then designed with knowledge of earlier K1
   outcomes, and the eight A − HL values are not eight held-out draws.
4. "Matched in information" is not accurate: the agent also has physics priors and the development runs.

Fix: give the agent the brief without the protocol link and forbid the protocol, or report that it knew
the recipe. Replace "donor-free runs of other topologies" by an allowlist (b173 c1–c2, b178) and forbid
b173 c3–c10 and every K1 batch for all topologies until round 1 is frozen for all cases of the wave.
Forbid regenerating the source run's starts, or allow it and say so. Protocol order: all round-1 hashes of
a wave recorded before any K1 result of any case is pulled. Reword to "matched in evaluations of the target
topology". State whether one agent session serves one case or all eight.

### F6 (low, code): `validate` does not enforce the agent accounting

`lab/valley_next/k1/validate.py:29-32`. The agent fields are checked only when `provenance.kind == "agent"`;
a file in `k1-agent-r1` with another kind passes, `"rejects_sha256": null` passes, `optimization_keys` may
be omitted, and `round` is not compared with the directory.

Fix: treat a file whose parent directory matches `k1-agent-r(\d+)` as an agent file; require
`kind == "agent"`, `round` equal to the directory's number, `rejects_sha256` equal to the file's hash, and
`optimization_keys` present.

### F7 (low, answer to item 2): the hash difference is last-bit floating point, not a different start set

`lab/valley/runner.py:154` hashes the chart coordinates, the output of `Chart.inverse`
(`lab/valley/chart.py:68-83`: `log`, `arcsin`, `cos`, `sin`). These functions are not correctly rounded and
differ in the last bits between the Mac (arm64) and the cluster nodes (x86-64). The seed handling, bounds
(dfbench 0.3.3 on both), parameter order and `chart.py` (same file hash as b173 recorded) are equal, and
the logged start losses agree to 1e-11 on lanes 0–3 and 96–99. K1's matching is not affected: start files
carry exact decimal floats and are identified by the file hash, and U draws its starts on the cluster.

Fix: say in the protocol that `initial_y_sha256` identifies starts only within one platform, and define
the U-against-b173 check on the logged start rows of lanes 0–95. STATUS places K1 on Galvani and b173 ran
on Ferranti, so that check measures cross-cluster drift; the protocol should name the cluster and keep all
cells of a case on it.

### F8 (low, operations): the deploy changes the source under queued batches

`lab/agentkit/project.json` deploy maps. K1 needs the new `runner.py` and `starts.py` on the cluster, and
the same deploy carries the undeployed probe change. Queued VALLEY jobs that start afterwards record other
source hashes than their batch mates (STATUS already notes this for the probe deploy).

Fix: deploy when the target cluster's queued VALLEY batches have started, or record the mixed sources in
STATUS. After copying the start sets to `$R/starts`, compare `sha256sum` there with the manifest before
submitting. `$R/starts` is the right place on both clusters: b173 and b178 record
`config.library = $R/libs/lib-v6.json`, so `Path.cwd().parent` is `$R`.

### F9 (low, protocol): clock margin and the rerun rule

Protocol lines 70-72. The slowest b178 case needed 2,058 s for 96,000 rows; up to 24 substitutes add up to
24,000 rows. That leaves little of 3,600 s on a slow topology, and a rerun with the same budget ends the
same way.

Fix: `--budget 5400` (the cap costs nothing when unused) and "rerun with a larger budget".

### F10 (low, code): `make_cells` accepts cuts that the batch flags cannot run

`lab/valley_next/k1/make_cells.py:84-88`, `space.py:88-97`. A b173 case with one invalid start yields 95
rejects and a 95-row file; the batch flag `--lanes 96` is then refused at setup (detected, one job lost).
An unpaired tuning or angle is a bounded scalar in the chart but is exempted from faces here.

Fix: in `make()` raise unless `len(cut) == 96`, `source["cut_queries"] == 500` and `source["lanes"] == 192`,
and unless `len(space.free) == 0` (or decide the case by hand). Record the numpy version in the manifest.

## Checked and found correct

- Other start paths: lane order, lane streams and `initial_y_sha256` are untouched (diff and tests).
- `file_starts` (`starts.py:203-234`): refuses a wrong or non-integer topology seed, wrong shape, ragged
  rows, strings, NaN, infinity, values on or outside a bound, a differing key order and missing provenance;
  it clips nothing and checks against the live objective's bounds.
- `start_file_path` (`starts.py:191-200`): the name pattern excludes separators, `..`, spaces, commas and
  colons and is a subset of the cluster flag pattern; the K1 flag string passes both `submit.sh` checks and
  the comma check in `runs.py:117`. A missing file stops the runner before the output directory is made.
- Provenance: file hash, path, schema and the file's provenance land in `result.library`; the set name is
  in `config.start_file`.
- Factorial structure: one `assign`, one `interior`, one coin and one angle array serve all cells; distances
  are equal within a concentration and sides equal across concentrations (generator audit and test).
- Angles: every angular coordinate on c1 and c2 is in a polar pair; one uniform chart angle per pair and
  lane, inside ±180/γ degrees, so the chart reproduces the file's design.
- Determinism: designs depend on `result.json` and the seed; identical reruns are byte-equal; floats
  round-trip through JSON exactly.
- Export: built from named fields; no survivor, final, curve, donor, library, path or optimizer seed.
- Uniform control: U's 96 starts and streams are b173's lanes 0–95, and the reason for a fresh U (different
  lanes funded to 2,000) is right.
- Cost: 96,000 rows per job and 11 H100-h or about 20 A100-h for 48 jobs follow from the cited timings.
