# Retained Round 3 replay data

The private repository includes a byte-preserved subset of the October 7 local
retention snapshot under `run_data/r3diag-20261006/raw/`:

- 92 `result.json` files, including short screens, four-hour runs, polish and
  layout/NLS results. These are different experimental scopes, not 92 independent
  four-hour comparisons.
- Available `result.run.json`, `identity.json`, `outcome.json` and `terminal.json`
  receipts from each result's task and enclosing task directories.
- Original `local-sha256.txt` and `remote-sha256.txt` retention manifests.
- `published-sha256.txt`, listing the 337 published result/receipt files and their
  SHA-256 hashes relative to the raw directory.

The original manifests also reference uncommitted logs and binary arrays. They
describe the full retained snapshot; `published-sha256.txt` describes this subset.
Every published result/receipt matched both original manifests before staging.
Other `run_data/` contents remain ignored. These files were explicitly staged.

## Measured frequency curves

53 result files contain `diagnostics.log10_ratio_by_frequency`: 50 measured
samples on the logarithmic 20–5000 Hz grid defined by `lab/r3_replay/diag.py` and
`lab/r3_replay/summarize.py`. Use the stored samples to plot a measured curve;
band means and illustrative levels are not substitutes for those samples.

Diagnostics measure the retained best design after the scored run. They are
research measurements, not additional scored improvements or official competitor
frequency curves. Keep topology, variant, optimizer seed and budget visible when
comparing designs. Missing frequency diagnostics remain missing.

Reproduce the complete four-hour replay table without simulator calls:

```sh
.venv/bin/python -m lab.r3_replay.review run_data/r3diag-20261006/raw
```

Verify the published subset from its raw directory:

```sh
cd run_data/r3diag-20261006/raw
shasum -a 256 -c published-sha256.txt
```

See the [strategic review](2026-10-06-strategic-review.md) for interpretation.
