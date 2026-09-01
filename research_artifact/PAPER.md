---
title: "Learn2Design 2026 optimizer research campaign"
status: active
date_created: "2026-08-17"
last_updated: "2026-08-31"
ara_schema: "0.1-inspired"
src_mode: repo_snapshot
snapshot_cutoff: "EXP-067"
live_experiment_excluded: "none"
---

# Learn2Design optimizer research artifact

This is the tracked, agent-readable research record for the optimizer campaign.
It preserves scientific logic, exact completed implementations, the branching
exploration history, negative results, and raw evidence. The operational `.weco`
directory remains an ignored laboratory; this artifact is the immutable view that
can be inspected from a clean clone.

The current snapshot ends at completed-zero-evaluation EXP-067. EXP-056 rejected
typed-donor initialization; EXP-057/058 rejected richer endpoint representations;
EXP-059/060 established a topology-disjoint role prior; and EXP-062 rejected its
static downstream use after failing breadth and worst-regression gates. EXP-061
found the six older common-state labels insufficient for a selector. EXP-063 then
completed an earlier-fingerprint protocol audit, not an audit of the final EXP-065
source. EXP-064 completed the final-fingerprint compatibility preflight, and
measured EXP-065 added five paired topology labels. EXP-066 was the conditional
extension and remains unrun. No experiment is currently live.

EXP-065 observed two rescue wins, two archive wins, and one tie. Mean
rescue-minus-archive delta was `-0.275701`, with worst rescue regression
`+2.166648`: the uniform-action lane closed and the selector-data lane opened.
Those are five topology samples, not ten independent tails or fifteen stages, and
they authorize zero trained controllers. EXP-067 used zero Objective evaluations
to freeze a posthoc zero-threshold hypothesis. Raw positive cosine is ascent-like;
`descent_alignment = -raw_cosine`; the geometry is the last evaluated
gradient/update leading into the fork. The threshold requires frozen testing on
fresh topologies before any generalization claim.

The strongest submission-facing result is EXP-051: the exact local
archive20/archive60 candidate reached mean loss `1.577190` versus `2.492913` for
matched Adam over ten 20-minute topologies and passed its frozen gate. This exact
candidate was uploaded as Codabench submission 48. The organizer reported by
email on 2026-08-31 that it scored `0.885837`, rank 31/43, with reported best
`0.019674`; no public leaderboard row or hidden per-topology data had been
retrieved. Submission 42 is an earlier policy. EXP-054/055, EXP-062, and
EXP-065/067 all left submission 48 unchanged.

Post-snapshot EXP-068/069/069R/069S records are not folded into the frozen
cutoff-67 archives. EXP-068 was zero-evaluation preflight work; all three EXP-069
campaign variants failed schedule/accounting validation and are not performance
conclusions. The complete evidence boundary, public-algorithm audit, GPU transfer
matrix, and gated Round 2 plan are maintained in
`evidence/reports/round1_frontier_gap_retrospective_2026-08-31.md`.

Post-snapshot EXP-072 screened true-parallel Adam under source fingerprint
`301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`.
On diagnostic seeds 140 and 144, both eight-chain arms won both pairs and delivered
at least 2.20x the control evaluation count. The frozen Stage A gate selected the
simpler parallel archive arm at paired mean delta `-0.854054`. Stage B then ended
in an infrastructure timeout after only its topology-319 control row completed;
without the paired candidate it supplies no fresh-topology performance estimate.
No Stage C, four-hour confirmation, or submission change was authorized.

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
