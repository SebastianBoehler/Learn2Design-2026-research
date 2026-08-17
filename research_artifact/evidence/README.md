# Evidence contract

Raw JSON is authoritative. `raw_snapshot.zip` contains exact repository-relative
bytes from completed experiments through EXP-048; `manifest.json` records every
member's byte size and SHA-256. The standalone validator checks the archive without
accessing `.weco`.

The archive also preserves the early Weco proxy's per-step JSONL, candidate source,
and output traces. These are exploration-process evidence, not competition-score
rows; retaining them prevents failed autoresearch directions from collapsing into
only their final summary.

## Derived views

- `tables/run_catalog.csv`: deduplicated run-level catalog from the frozen atlas.
- `tables/experiment_summary.csv`: method/budget/evidence-scope aggregates.
- `tables/paired_gates.csv`: normalized paired gates and exact mean deltas.
- `tables/official_baselines.csv`: challenge baseline values.
- `reports/campaign_atlas_report.md`: compiled campaign overview.
- `reports/full_campaign_retrospective.md`: interpretation and evidence boundaries.
- `reports/final_implementation_review.md`: implementation/clock audit at handoff.

Derived tables never override raw evidence. EXP-045 through EXP-048 claims point
directly to their frozen raw gate reports. EXP-048 was crystallized only after all
six rows passed synchronization, hash, strict-schema, and frozen validation
barriers and its gate was recomputed from those rows.

## Archive URI format

`archive:.weco/path/to/file.json` means the exact member named
`.weco/path/to/file.json` inside `raw_snapshot.zip`. `source:path` addresses a
member of `src/source_snapshot.zip`; `artifact:path` addresses an ordinary file
inside this artifact. A proof pointer is invalid if its target is missing.
