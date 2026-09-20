# Recording search geometry

`record_native` is an opt-in adapter for future, fresh native rank4 runs. It binds
an instrumented `optimize` method in memory; it never edits the frozen source or
changes an already running campaign. The exact original fork and instrumented
source hashes accompany the stream.

```python
from lab.telemetry.native import record_native

with record_native(algorithm, objective, source_text, output / 'trajectory.jsonl',
                   dict(source_sha256=campaign_source,
                        topology_seed=topology_seed, optimizer_seed=optimizer_seed)):
    algorithm.optimize(objective, random_seed=optimizer_seed)
```

Here `source_text` must hash to `algorithm.module.source_fork['fork_sha256']`.
The wrapper requires the existing fresh-algorithm adapter and rejects resume,
custom reparameterization, ES, crossover, iterate averaging and polishing. These
need their own explicit position/ancestry hooks before they can be recorded.
Main-loop positions are captured before updates, including gradients' evaluated
inputs, never guessed from final losses. Screening/refinement prefixes are
outside this adapter's coverage and labeled as such.

Every complete accepted main-loop batch is retained with full unbounded vectors,
individual evaluation IDs, loss and feasibility. A mismatch in evaluation counts
produces a coverage-gap record instead of assigning losses to unscored positions.
The stream persists public topology specification, bounds, parameter order and
the sigmoid mapping after `start_logging()`. This identifies the search space;
it does not evaluate the landscape between samples.

Replacement creates a new candidate ID in the same execution slot. Selection
and elite hops point to the exact historical archive evaluation used as parent.
The native selection operation preserves the slot's older archive; the recorder
preserves that distinction even when the slot now holds a different candidate.
Donor injections identify their external topology/entry without inventing a
same-topology parent location. Moment resets preserve candidate IDs. Kick resets
also clear the matching archive references. Random rescue has no inferred parent.

JSONL records flush and fsync synchronously. Conversion, serialization and durable
write time are measured inside the run's clock. Recording all vectors has real
I/O and storage cost; inspect the smoke measurement before enabling long runs.
This is deliberately opt-in, not silently added to scientific comparison lanes.
The existing schema-1 `SnapshotWriter` remains separate and unchanged.

## Replay

Fetch the exact job's raw stream and verify its hash against the retained result.
Then, from this repository:

```bash
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m concept_lab.trajectory_export \
  run_data/recorder-smoke/retained/recorder/trajectory.jsonl
```

The exporter validates identities and ancestry and writes the ignored local
`run_data/search-explorer/trajectory.json`. It fits PCA once to the first recorded
population; later points use that same basis. Live prefixes can be exported when
their last JSONL record is complete. The viewer refreshes this local export every
15 seconds. Fetching/exporting is explicit; the web page does not contact a cluster.
Use a new stream and a new job identity for each future smoke; never rerun a
submitted deployment nonce.

See [smoke protocol](smoke_protocol.md) for the bounded cloud validation, including
the mandatory infrastructure gate. Failed cloud runs are retained, not replaced
automatically. Frozen manifests in `run_data/recorder-smoke/` identify deployed
bytes even if this working checkout changes later.
