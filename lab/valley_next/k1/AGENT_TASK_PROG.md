# Task: write a program that proposes start designs for any interferometer topology

This file and the rejects files named below are your whole brief. Instead of proposing start points for one
topology, you write a **program**: a start law. We run it, unchanged and without you, on topologies you have not
seen, and compare it with other start laws at equal queries.

## What the job does with the program's output

For a given topology the program returns n designs (n = 96 here). The job starts one fresh VALLEY lane (a
trust-region descent on the bounded design, full frequency grid) at each. After 500 queries per lane the better
48 lanes continue, after 1,000 the better 24, and those stop at 2,000 queries. The readout is the best feasible
loss the job reaches; lower is better. A design is feasible when it meets the simulator's power limits.

## The program

One Python file, `program.py`, defining

```python
def generate(rejects: dict, n: int, seed: int) -> list[list[float]]:
    ...
```

- `rejects` is the parsed rejects file of the target topology (format below). Topologies differ in their
  components and number of parameters (about 180–200); read everything from `rejects["parameters"]`.
- Return n designs, each a list of one physical value per parameter in the order of `rejects["parameters"]`.
- Deterministic for a fixed (rejects, n, seed); different seeds give different draws.
- Python standard library and `numpy` only. No file, network or subprocess access, no simulator import, no
  objective evaluation. It must run in under 60 s for n = 96.
- Values follow the rules of the start files: physical units (reflectivity as a fraction, mass in kg, length in
  m, power in W, squeezing in dB, angles in degrees), finite, strictly inside (`low`, `high`) of each parameter,
  each polar angle within ±180/`chart_gamma` degrees, all n designs distinct.

## The rejects format

Each rejects file holds `topology`, `topology_seed`, `beamsplitter_gamma` and:

- `parameters`: for each coordinate its `key` (component and property), `property`, `low`, `high`, `scale`
  (`linear`, `log` for masses and lengths, `angular` for tunings and squeeze angles), `polar_partner` and
  `chart_gamma`. The lanes move in a chart that treats each (reflectivity, tuning) and (db, angle) pair as polar
  coordinates: the reflectivity or squeeze level sets the radius, the polar angle is `chart_gamma` times the
  physical angle.
- `rejects`: 96 lanes that started uniformly in the box, ran 500 queries each and ranked in the worse half of 192.
  For each: `design` (its point after 500 queries), `loss` and `feasible` there, and `best_feasible_loss`.

The program may use the rejects (it will get the target topology's own rejects when it runs), general physics,
or both.

## What you may use while writing it

- This file and three rejects files, for developing and testing the program on different topologies:
  `rejects-t872225868.json` (the first target), `rejects-t23618854.json` and `rejects-t1163171564.json`
  (development topologies), all in the directory you are given.
- General physics and optimization knowledge.
- The public simulator and benchmark packages (`dfbench`, `differometor`, `difo`) as installed, read only, to
  understand topologies, parameters and power limits; `lab/valley/README.md` and `lab/valley/chart.py`.

## What you must not do

- Evaluate the objective or run the simulator for any topology. Report `objective_evaluations: 0`.
- Read any run data (`.journal/…/raw/` and anything else), any other rejects file, start file, manifest or
  result, any file of saved designs (`lib-v5.json`, `lib-v6.json`, `dataset/dataset.h5`, submissions), or
  `STATUS.md`, `docs/research/`, `.learnings/`, `.journal/` outside your directory, or `lab/valley_next/` other
  than this file.
- If your harness preloads project instructions or a memory index, do not act on their content about this
  problem, and say so in `method`.

## Hand over

Write `program.py` and `report.json` in your directory. `report.json`:

```json
{"agent": "<harness and model>", "wall_seconds": 0, "objective_evaluations": 0,
 "inputs": ["<every file and command you used>"], "method": "<the start law and why, in a few sentences>"}
```

Check the program on all three rejects files with

```sh
.venv/bin/python -m lab.valley_next.k1.run_program <dir>/program.py --rejects <rejects file> --seed 1 \
    --agent check --out <a temporary directory outside the repo> --report <dir>/report.json
```

(run without reading its source). Exit 0 means the job will accept the output. Then report the sha256 of
`program.py` and stop: the program is frozen from then on.
