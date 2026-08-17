---
title: "Learn2Design 2026 optimizer research campaign"
status: active
date_created: "2026-08-17"
last_updated: "2026-08-17"
ara_schema: "0.1-inspired"
src_mode: repo_snapshot
snapshot_cutoff: "EXP-048"
live_experiment_excluded: "none"
---

# Learn2Design optimizer research artifact

This is the tracked, agent-readable research record for the optimizer campaign.
It preserves scientific logic, exact completed implementations, the branching
exploration history, negative results, and raw evidence. The operational `.weco`
directory remains an ignored laboratory; this artifact is the immutable view that
can be inspected from a clean clone.

The current snapshot ends at completed EXP-048. Its six validated raw rows and
frozen passing gate are included. A live experiment is never moved, copied,
summarized, or crystallized while it is running; no experiment is currently live.

## Layer index

| Layer | Entry | Purpose |
|---|---|---|
| Logic | `logic/problem.md` | Objective, generalization unit, and research gap |
| Logic | `logic/claims.md` | Falsifiable claims, status, scope, and proof pointers |
| Logic | `logic/experiments.md` | Declarative experiment and gate records |
| Logic | `logic/constraints.md` | Competition and evidence boundaries |
| Logic | `logic/related_work.md` | Typed literature dependencies |
| Logic | `logic/review_synthesis.md` | Independent review, provenance qualification, and next tests |
| Source | `src/index.md` | Executable-source snapshot map |
| Source | `src/environment.md` | Runtime, hardware, seed, and clock assumptions |
| Trace | `trace/exploration_tree.yaml` | Questions, decisions, experiments, dead ends, pivots |
| Evidence | `evidence/README.md` | Raw/derived evidence contract |
| Evidence | `evidence/manifest.json` | Raw archive member hashes |
| Evidence | `evidence/tables/` | Exact derived campaign tables |
| Evidence | `evidence/reports/` | Human-readable compiled views |

## Reproduction entry points

1. Run `python research_artifact/tools/validate_artifact.py` from the repository
   root. It validates this artifact without consulting `.weco`.
2. Inspect `logic/claims.md`, follow its experiment IDs into
   `logic/experiments.md`, then resolve every `archive:` pointer through
   `evidence/manifest.json` and `evidence/raw_snapshot.zip`.
3. Extract `src/source_snapshot.zip` to recover the exact ignored campaign source
   snapshot. `src/source_manifest.json` binds every member to SHA-256.
4. Treat `evidence/tables/` and `evidence/reports/` as derived views. Raw JSON in
   `evidence/raw_snapshot.zip` is authoritative.

## Crystallization rule

After a future gate closes: validate and hash every raw row, finalize the frozen
gate report, update the logic/trace entries, rebuild the two deterministic
snapshots, and run the standalone validator. Never rebuild from a partially
completed gate.

The living 2--4 page human-facing report is maintained separately at
`../technical_report/main.tex`. It is a compiled view of this artifact and never
overrides raw evidence.
