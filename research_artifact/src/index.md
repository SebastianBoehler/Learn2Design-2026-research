# Executable source index

Source coverage: **partial**. The evidence cutoff is EXP-076, while
`source_snapshot.zip` is a deterministic archive only of the source members that
are actually available and verified at that cutoff. It preserves repository-
relative paths, and every included member is bound by `source_manifest.json`.
The cutoff is not a claim that exact executed source exists for every experiment.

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
| current EXP-065 validator and EXP-067 policy freeze | `lab/experiments/exp067/` |
| replicated fresh-topology parallel gate | `lab/experiments/exp075/` |
| source-pinned public NAAdam/reset screen | `lab/experiments/exp076/` |
| resilient detached task transport | `lab/campaigns/` |
| shared runtime metrics | `.weco/overnight_a100/runtime_metrics.py` |
| campaign handoffs | `.weco/handoffs/` |
| literature search record | `.weco/research/` |

The source archive is a historical snapshot, not a package imported by the active
runner. Future completed gates produce a new archive rather than editing old
experiment source in place.

No exact executed-source mapping is asserted for EXP-056--062 or procedural
EXP-063--066. The similarly named paths in the main checkout are untracked and
are not treated as executed source without fingerprint proof. Frozen raw rows and
fingerprints establish the outcome and identity boundaries; they do not supply
missing source bytes. The tracked cutoff-67 code validates EXP-065 evidence and
freezes EXP-067 without being relabeled as EXP-065 campaign execution source.

The frozen EXP-065 raw records contain five topology samples: two rescue wins, two
archive wins, and one tie; mean rescue-minus-archive delta `-0.275701`; worst
rescue regression `+2.166648`. The uniform-action lane is closed and the
selector-data lane is open, but no controller was trained. EXP-067 adds only a
zero-evaluation posthoc freeze, and submission 48 is unchanged.

The through-076 source archive adds the completed EXP-068--076 harnesses and
future-only resilient remote-task wrapper without relabeling failed campaigns as
performance evidence. EXP-075 is exact-fingerprint bound and terminal: its
robustness and throughput checks passed, while bounded harm and same-state repeat
consistency failed. No experiment is live and submission 48 remains unchanged.

EXP-076 source is frozen under fingerprint
`5930d8c63519a44190a04c6dcff25fca13985ceb451681784bce04f7d4c92a23`.
Its setup failed before a remote runtime probe or Objective evaluation; source
availability must not be mistaken for scientific execution.

EXP-076R reuses that exact scientific source and isolates its future-only retry
controller under
`0932ab24d1379ea7851063a95a8b0527b11b34d245a7ce20a56441a5a1913053`.
The controller source is `lab/experiments/exp076r/`; the successful runtime is
bound by `run_data/exp076r_public_naadam/infrastructure/runtime_probe.json`.
Nine Stage-A rows executed, while conditional p2/p4/p8 remained unrun after the
frozen gate rejected both candidate families.
