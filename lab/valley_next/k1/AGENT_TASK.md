# Task: propose 96 start designs for one interferometer topology

This file and your rejects file are your whole brief. You design the starting points of an optimization run;
other start sets for the same topology run as identical jobs, and the sets are compared at equal queries.

## What the job does with your file

It starts one fresh VALLEY lane (a trust-region descent on the bounded design, full frequency grid) at each of
your 96 designs. After 500 queries per lane the better 48 lanes continue, after 1,000 the better 24, and those
stop at 2,000 queries. The main readout is the best feasible loss the job reaches; lower is better. A design
is feasible when it meets the simulator's power limits.

## Your input

`rejects-t<topology_seed>.json`, given to you with this file:

- `topology`, `topology_seed`: the 3×3 UIFO grid to design for.
- `parameters`: for each coordinate its `key` (component and property), `low`, `high`, `scale` (`linear`,
  `log` for masses and lengths, `angular` for tunings and squeeze angles), `polar_partner` and `chart_gamma`.
  The lanes move in a chart that treats each (reflectivity, tuning) and (db, angle) pair as polar coordinates:
  the reflectivity or squeeze level sets the radius, and the polar angle is `chart_gamma` times the physical angle.
- `rejects`: 96 lanes that started uniformly in the box, ran 500 queries each and ranked in the worse half of
  192. For each: `design` (its accepted point after 500 queries), `loss` and `feasible` at that point, and
  `best_feasible_loss` (the lowest feasible sensitivity loss it saw, or null).

## What you may use

- This file and your rejects file.
- General physics and optimization knowledge.
- The public simulator and benchmark packages (`dfbench`, `differometor`, `difo`) as installed, to understand
  the topology string, the parameters and the power limits; `lab/valley/README.md` and `lab/valley/chart.py`.
- Of the run data under `.journal/day-review-20261011/fused2/data/lab/raw/`, only `b173-i075-r4-fer/r4-c1-*`,
  `b173-i075-r4-fer/r4-c2-*` and `b178-i075-harvest2/` (uniform-start runs on other topologies), directly or
  through `bin/lab`.

## What you must not do

- Read any other run data: every other directory under `raw/`, any official or archived result, any run of
  your topology.
- Read any file of saved designs: `lib-v5.json`, `lib-v6.json`, `dataset/dataset.h5`, submissions, archives.
- Read `STATUS.md`, `docs/research/`, `.learnings/`, `.journal/` outside the three run directories above,
  `lab/valley_next/` other than this file, or any other start file, manifest or result of this experiment,
  for any topology.
- Rebuild the start points of the run your rejects come from, or look up its seeds.
- Evaluate the objective for your topology, locally or anywhere. The job is this cell's only evaluation
  channel. If you evaluate anyway, count the rows and record them.

If you are unsure whether something is allowed, leave it and say so in `method`.

## Output

Write `k1-agent-r1/t<topology_seed>.json` in the starts directory you were given:

```json
{"schema": "learn2design.valley.starts.v1",
 "topology_seed": 0,
 "optimization_keys": ["<the key of every parameter, in order>"],
 "designs": [["<96 rows, one number per parameter, in the order of parameters>"]],
 "provenance": {"kind": "agent", "agent": "<harness and model>", "round": 1,
                "rejects_sha256": "<sha256 of your rejects file>", "wall_seconds": 0,
                "objective_evaluations": 0, "inputs": ["<every file and command you used>"],
                "method": "<how you chose the 96 starts, in a few sentences>"}}
```

- Values are physical: reflectivity as a fraction, mass in kg, length in m, power in W, squeezing in dB,
  angles in degrees.
- Every value must be finite and strictly inside (`low`, `high`); a value on a bound is refused.
- Keep each polar angle within ±180/`chart_gamma` degrees (±90° on mirrors and squeezers, ±127.3° on
  beamsplitters); the chart wraps larger angles, so the lane would start elsewhere.
- The 96 designs must differ. Lane order matters only for ties at the cuts.
- `wall_seconds` is your time from first reading this file to the validated output.

## Check and hand over

```sh
.venv/bin/python -m lab.valley_next.k1.validate <your start file> --rejects <your rejects file>
```

Run the command without reading its source. It exits 0 when the job will accept the file and the accounting
is complete. Report the printed `sha256` and stop: the file is frozen from then on.
