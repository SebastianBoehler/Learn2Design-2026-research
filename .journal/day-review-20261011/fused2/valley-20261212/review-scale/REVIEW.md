# Review: K1 boundary-first starts at 768 lanes under `--allocation recycle`

December 13, 2026. Reviewer: Fable 5.2, independent of the implementation. Scope: `lab/valley_next/k1/scale_cells.py`,
`lab/tests/test_valley_k1_scale.py` (both uncommitted) and the planned Ferranti batch (Round 4 c1–c10, 14,400 s,
`--step valley --core difo --starts file --start-file k1-high-learned-n768 --lanes 768 --allocation recycle
--rungs 2000 --slots 24`). Nothing was edited, deployed or submitted; no cluster was touched.

## Verdict: PASS WITH FIXES

The generator is correct and the ten start files in the tree are valid. No code fix is needed before the run.
Two things must happen before submission (F1) and three belong in the readout plan (F2–F4); otherwise the batch
either fails at start or gets read as more than it tests. F5–F6 are small hardening items.

## What was checked and holds

- **Side law (question 1).** `side_law` (scale_cells.py:32–38) uses the stream `[seed, 0xFACE]`, `recombine`, and the
  log conversion of make_cells.py:45–48 line for line. On all ten b173 cases its output equals the per-column upper
  share of the K1 `high-learned` cell exactly (`np.array_equal`), and for c3–c10 the K1 file on disk equals the
  rebuilt cell. The column permutation does not change a column mean, so the law does not depend on the seed at all.
- **Concentration, interior, log scale.** `assign < .8 → INSET` and `sin²(U(arcsin √EDGE, π/4))` are the expressions
  of make_cells.py:50–56; `place` is imported, not copied. In the ten files 79.9–80.2 % of nonangular coordinates
  sit at 0.001 from a bound and the rest lie in [0.0100, 0.5000]. No off-by-one in INSET, EDGE or the log scale.
- **Angles.** Chart angle uniform in (−180°, 180°), physical angle at most 127.3° (180/√2), all inside ±360°.
  `chart.inverse` then `forward` returns the file's designs to 3e-15 of the range, so lanes start where the file says.
- **Rows.** 768 distinct rows per file, all strictly inside the box, no unpaired angle in any case, and the files
  in `k1/starts/k1-high-learned-n768/` regenerate bit for bit from b173 (sha256 equal, ten of ten).
- **Runner (question 2).** `--starts file` and `--allocation recycle` are independent branches of `Run.setup`
  (runner.py:141–143 and 168–170). Lane streams are `SeedSequence(optimizer_seed).spawn(lanes)` for every start
  kind (runner.py:148), so lane i has b177's stream. `RecyclingAllocation` reads only `queries`, `best_loss`,
  `streak` and `number` (lanes.py:204–230); it assumes nothing about where starts came from. Rows of the file are
  independent draws, so lane number carries no information and the tie-break by number is harmless. The planned
  flag line passes `recycle_problem` and `probe_problem`, and the name resolves to `<starts>/k1-high-learned-n768/t<seed>.json`.
- **Tests.** `pytest -q lab/tests/test_valley_k1_scale.py lab/tests/test_valley_k1.py lab/tests/test_valley_start_file.py`: 58 passed.

## Findings

### F1 (high, before submission) — Ferranti's recorded source has no `--starts file`

`data/lab/ferranti-source-identity.json` (checked December 11, 22:00 UTC) and b177's own `sources_sha256` show
runner.py `72cb8b92…`, starts.py `8c807f6e…`, lanes.py `76fb2da0…`: commit d3f290704. `--starts file` arrived in
6ea46d3a4 and was deployed to Galvani only. If Ferranti still holds that source, all ten jobs stop at argument
parsing within seconds, as b171 did. The start sets also exist only locally (K1 ran on Galvani).

Fix, in this order:
1. Deploy the current `lab/valley` (runner.py `ac8e8a60…`, starts.py `bc72f462…`, lanes.py `3e6ae99a…`, probe.py)
   to Ferranti when no VALLEY job of another batch is pending there, and record the new source_id in `STATUS.md`.
2. Copy the ten files to `$R/starts/k1-high-learned-n768/` and compare `sha256sum` there with the local files
   (as the K1 protocol does); after the run, compare each job's `library.sha256` again.
3. State in the readout that b177 ran d3f290704 and the new batch a later source. The diff between them leaves the
   recycle path on full-fidelity lanes unchanged (lanes.py gains one attribute; runner.py gains probe plumbing and
   the file branch), so b177 stays a valid comparator. Also check `core.source_sha256` equals b177's `6ff71c25…`.

### F2 (high, design) — most of the clock is the 2,000-query screen, and the cut can be missed

In b177 the single cut (768 × 2,000 = 1,536,000 rows) fell at 10,714–12,653 s of 14,400 s. Finalists had
1,750–3,690 s, and there were 0 or 1 replacements on seven of ten cases (at most 12). The batch therefore tests
boundary-first starts under a wide 2,000-query screen followed by a short finalist phase; recycling itself hardly acts.

Two consequences:
- The cut ranks face lanes at the horizon where the protocol expects them to be slowest (a coordinate 0.001 from
  a bound moves with 0.063 of its mid-box chart derivative). A null result is a statement about this rung, not
  about boundary-first starts at four hours; start law and rung are confounded.
- Host time per row varied from 5.95 to 8.68 ms across the K1 cells on c3, unrelated to the start law (HF 6.89 and
  HL 8.68 with the same face share; U 6.86). A node 12 % slower than b177's slowest case (c9, 123 rows/s) never
  reaches the cut.

Fix (readout, no code): report per case the cut time, finalist seconds, finalist queries and replacements next to
b177's. A case without a `halving` event is not a recycle test and is listed apart. Make the equal-rows contrast
primary for the start law: the best feasible loss over rows with `lane_queries ≤ 2000` (the same 1,536,000 rows in
both runs, independent of node speed), then the 4-hour endpoint.

### F3 (medium, reporting) — the probe rows are free for the new arm and paid for by b177

The rejects cost 96,000 rows, 788–900 s on Ferranti (b173 first-cut times), 5.5–6.3 % of the budget.
`uniform_starts(768)[:192]` equals `uniform_starts(192)` for all ten seeds and the lane streams agree, so b177's
lanes 0–191 are b173's lanes: b177 runs the probe inside its own clock, the new arm outside it.

Fix: report two endpoints per case, the new run at 14,400 s and at 14,400 s minus b173's first-cut time for that
case, read from the run's `curve`. Under `recycle` the trajectory does not depend on the budget, so this is the
equal-time arm and needs no extra job. `provenance.outside_budget_queries` already records the 96,000.

### F4 (medium, interpretation) — one arm, so the result is the package

The difference to b177 mixes face concentration, the off-face law, the log scale and the learned sides. It cannot
show what the run's own rejects add over a side table that needs no probe (HF) or over a coin (HC). Report it as
"boundary-first package against uniform". If it is positive, the next arms at 768 lanes are `high-coin` (already
supported) and `high-fixed` (needs `fixed` in `SIDES` with `make_cells.FIXED_UPPER`).

Also for the readout:
- c1 and c2 are the development cases of the idea. Give c3–c10 as the primary set and all ten beside it.
- The shared optimizer seed pairs only the roughness-probe directions (the lane stream's sole use), so the pairs
  are matched by case, not by draw. There is no second draw of b177; draw noise sits inside the standard error
  over cases (b177 against b173 had ±0.09). Give the ten case differences, their mean and standard error.
- In c3 and c10 one coordinate has all 96 rejects on one side, so all 768 lanes take that side there. This is the
  K1 law, not an error.

### F5 (low) — tests are valid but loose

- test_valley_k1_scale.py:22 compares shares with `atol=.04`. That would not catch a wrong reject source on linear
  columns or reading uncooled sides on log columns. The law is exact; assert it:
  ```python
  _, cut, source = make_cells.load_cut(run)
  _, _, p = scale_cells.scaled(result, cut, 768, "high", "learned", source["optimizer_seed"])
  assert np.array_equal(p, (k1 > .5).mean(axis=0))
  ```
  and keep the 3,000-draw comparison against `p` as the sampling check.
- Nothing checks the angles or the interior range. Add, on the 3,000-row file:
  ```python
  chart_deg = x[:, space.angle] * space.gamma
  assert np.abs(chart_deg).max() < 180 and np.unique(chart_deg[:, 0]).size == 3000
  assert np.minimum(f, 1 - f)[~near].max() <= .5 + 1e-12
  ```
- "coin ignores the rejects" (line 27) checks only a pooled mean of one half. Build the coin cell from
  `run_dir(tmp_path / "other", drift=6)` as well and assert the two `designs` arrays are equal.
- No test runs the planned combination. Add to `test_valley_start_file.py`: parse `--starts file --start-file
  k1-high-learned-n768 --lanes 768 --allocation recycle --rungs 2000 --slots 24`, assert `recycle_problem(a) is None`
  and that `Run.setup` on the stand-in objective yields a `RecyclingAllocation` with 768 active lanes.

### F6 (low) — generator hygiene

- scale_cells.py:46 lacks the shape and finite check of make_cells.py:83–84; copy it.
- scale_cells.py:76–77 hashes `scale_cells.py`, `make_cells.py`, `space.py` but not `gpt/launch.py` and
  `gpt/transport.py`, where EDGE, INSET and `cool` live (make_cells.py:145–147 records them). Add both paths.
- scale_cells.py:66: `cell.split("-")` on `high` or `k1-high-learned` raises an unpacking error before the helpful
  message; use `cell.partition("-")` or catch it. `--lanes` is unbounded; refuse values outside 2–1536.
- scale_cells.py:32: the docstring can say that the seed only keeps the stream identical to make_cells and does
  not change the law.

## Is it a fair test (question 4)?

It is a fair test of one statement: with b177's allocation and clock, do boundary-first starts built from 96,000
uniform probe rows end deeper than uniform starts. It is fair provided the probe time is charged (F3), cases that
miss the cut are separated (F2) and the result is called the package (F4). It does not test learning from
rejects, other rungs, or recycling as such.
