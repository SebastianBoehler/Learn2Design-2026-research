# Executable source index

`source_snapshot.zip` is a deterministic archive of the ignored research source
through completed EXP-055. It preserves original repository-relative paths so an
agent can extract it at the repository root and inspect the exact implementation.
Every member is bound by `source_manifest.json`.

The snapshot includes experiment code, preregistrations, validators, analysis
scripts, handoffs, and literature logs. It excludes result payloads, runtime logs,
caches and virtual environments. No experiment is currently excluded as live.

## Primary mappings

| Scientific component | Snapshot path |
|---|---|
| campaign atlas | `.weco/overnight_a100/analysis/campaign_atlas/` |
| strict reset control | `.weco/overnight_a100/exp041_042_balanced_campaign/` |
| second-reset ablation | `.weco/overnight_a100/exp043_second_reset_ablation/` |
| third-reset probe | `.weco/overnight_a100/exp044_three_reset_probe/` |
| event scheduler | `.weco/overnight_a100/exp045_event_scheduler/` |
| archive reanchor | `.weco/overnight_a100/exp046_archive_reanchor/` |
| archive reanchor confirmation | `.weco/overnight_a100/exp047_archive_reanchor_confirmation/` |
| dynamic archive timing | `.weco/overnight_a100/exp048_dynamic_archive_timing/` |
| fixed archive timing | `.weco/overnight_a100/exp049_fixed_archive_timing/` |
| candidate versus Adam | `.weco/overnight_a100/exp051_submission_vs_adam/` |
| reset mechanism fork | `.weco/overnight_a100/exp052_reset_mechanism_fork/` |
| fresh mechanism extension | `.weco/overnight_a100/exp053_mechanism_extension/` |
| incumbent second-action fork | `.weco/overnight_a100/exp054_incumbent_second_action_fork/` |
| prospective selector fork | `lab/experiments/exp055/` |
| shared runtime metrics | `.weco/overnight_a100/runtime_metrics.py` |
| campaign handoffs | `.weco/handoffs/` |
| literature search record | `.weco/research/` |

The source archive is a historical snapshot, not a package imported by the active
runner. Future completed gates produce a new archive rather than editing old
experiment source in place.
