# Local research harness

New method comparisons use three small boundaries:

- `experiment_context.prepare` constructs public 3×3 cases with separate topology
  and optimizer seeds. `sample_panel` describes an explicit list of seed pairs,
  preserving repeats. Source count, corpus overlap and history never filter it.
- `experiment.run` constructs a method with recorded arguments and calls `optimize` through the
  public Objective API. The algorithm owns its initialization, space mapping,
  warmup, logging start, search architecture and stopping policy.
- `experiment_scoring` extracts Objective-admitted feasible endpoints and compares
  explicit panels. Method diagnostics and resource accounting are separate.

For a local development run, using the upstream random-search example:

```bash
.venv/bin/python -m lab.experiment \
  learn2design.example_algorithms.random_search:RandomSearch \
  --topology-seed 143798382 --optimizer-seed 29 \
  --seconds 30 --output run_data/local-random-search
```

The ten-power seed above was excluded by the old night sampler. Thirty seconds
is a short development horizon; it is not a four-hour comparison. The command
executes real local physics and uses the current environment. It neither launches
cloud jobs nor simulates the official container. The default horizon is 14,400
seconds; warmup and other prelogging work still count toward the official overall
container limit when qualifying a submission.

Use an importable class or factory returning an optimizer. Its constructor
arguments are recorded and applied (`--parameters '{"learning_rate": 0.1}'` on
the CLI). In Python:

```python
from lab.experiment import run

result = run(MyMethod, 'run_data/my-method-case0', topology_seed=123,
             optimizer_seed=456, seconds=14400, parameters={'learning_rate': 0.1},
             source_files=['my_method/helpers.py', 'my_method/model.npz'])
```

The output directory must be new. It contains a source ZIP, `result.json` and
`trace.json`. The source archive captures the factory, entry class, harness and explicitly
supplied helpers/assets (`--source` on the CLI); it is **not** an automatically
complete dependency/environment lock. Include all method-specific dependencies
before using a run as reproducible scientific evidence. Runtime package versions,
hardware, physical base identity, seeds and actual timing are recorded. Capture
fork state only for experiments whose comparison depends on that state.

The factory and JSON-safe arguments define the configured policy; resolve model
arrays or other assets inside that captured factory rather than passing a live
object. Capture external inputs/dependencies used by a factory explicitly.

A worker exception is retained and raised; an available admitted curve is saved
before endpoint derivation. A useful partial curve does not turn a failed execution
into a completed policy. This in-process local runner cannot retain memory after
process termination or enforce the official 4h30 container deadline; use an
appropriate authorized process/allocation boundary for full experiments.

## Scoring and panels

`endpoint(trace, budget_seconds=..., organizer_baseline=...)` accepts the actual
logged scalar or batched losses and feasibility flags. It imposes no minimum call
count, final-call recency, continuous-run duration or exact runtime. A missing
organizer replacement for a no-feasible case stays explicit; do not fabricate it
or omit that case. Diagnostic short horizons remain labeled by their actual budget.

`compare_panel(reference, candidate, expected_reference=..., expected_candidate=...)`
uses `{case: {replicate: endpoint}}` result maps and `{case: [replicate, ...]}` plans.
It averages all planned repeats within a topology, then weights topologies equally.
Missing planned cells prevent a complete mean. Requested horizons are reported;
mixed horizons keep descriptive means but yield no better-method verdict. Signed paired differences are the
primary comparison; win count, dispersion and harm are diagnostics. No score or
local report authorizes a submission upload. Keep stress and outcome-blind panels
separate when their sampling claims differ.

The agent toolkit (`bin/lab`, [lab/agentkit/README.md](agentkit/README.md)) adds `lab basins <batch>`. It splits
the paired score by endpoint power-route overlap and reports the same split for an available matched BASE-rerun
null. Check which overlap criterion the command used before comparing splits.

## Existing code and maintenance

Named campaign packages (`public_panel`, `followup_wave`, `sunday_power`,
`night_refine`, `fresh_panel*`, `experiments/`, and others) implement their own
recorded designs. Their fixed populations, activation budgets, runtime gates,
validators and advancement rules are not templates or universal contracts for
future methods. Keep frozen source and original outcomes reproducible. Shared
remote adapters in `campaigns/` remain available for separately authorized jobs.
Do not import campaign workers/validators into a new generic runner.

Run focused `lab/tests/test_experiment*.py` tests while developing these boundaries,
then `make audit` for the repository. If system make is unavailable:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests research_artifact/tests tests concept_lab/tests
.venv/bin/python research_artifact/tools/validate_artifact.py
.venv/bin/python -m lab.doctor
.venv/bin/python -m lab.analysis.current_graph audit
.venv/bin/python -m compileall -q lab research_artifact/tools technical_report/scripts
```

Use [STATUS](../STATUS.md), [research guidance](../docs/agents/research-approach.md)
and the [catalog](../research_artifact/catalog/README.md) for the current question
and relevant evidence. Record a short supported lesson after a decision-changing
result; remove advice when evidence contradicts it. Avoid copying entire campaign
folders or requiring a new administrative framework for each experiment.

## Loss-landscape atlas and evaluation recorder (`lab/atlas/`)

`bin/lab atlas build` ingests every recorded run under the campaign data root (unique successful `result.json`:
curve, endpoint, chain end merits, budget, objective variant), computes missing endpoint physics on CPU (per-frequency
loss on the 50-point grid and ST1's power-route diagnostics, cached in `fused2/data/lab/atlas/physics.jsonl`) and writes
`atlas.sqlite` (rebuildable; `manifest.json` records its inputs). `bin/lab atlas query topologies|basins|bands|timing|
chains|cross` prints canned views with 95 % bootstrap intervals over topologies; `bin/lab atlas sql "select ..."` is
read-only SQL. Visit counts pool all campaigns, so they describe where our methods ended, not a start distribution.

The recorder (`lab/atlas/recorder.py`) runs through a generated runner wrapper (`lab/atlas/wrap.py`): it writes the
Objective's logged evaluations (time, loss, feasibility, parameter digest), a parameter reservoir, record-breaking
designs and periodic S2fTX row snapshots to `<run>.rec/` after the clock stops. `lab run submit --recorder on|off`
overrides the project-config default (`recorder.default`); every queue/run row carries `record`, an idea batch that
records also queues a recorded BASE batch for keys that lack one, and `lab score` refuses mixed pairs
(`lab/agentkit/recording.py`). `lab/atlas/smoke.py` checks on/off bit-identity on an eval-budgeted run.
