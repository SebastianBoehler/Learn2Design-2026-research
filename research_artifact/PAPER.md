---
title: "Learn2Design 2026 optimizer research campaign"
status: historical
date_created: "2026-08-17"
last_updated: "2026-09-01"
ara_schema: "0.1-inspired"
src_mode: repo_snapshot
snapshot_cutoff: "EXP-076"
live_experiment_excluded: "none"
---

# Learn2Design optimizer research artifact

> **Historical record (note added December 11, 2026).** This artifact is the September 2026 snapshot
> through EXP-076 and is superseded. The competition ended with submission 629 (−0.418, rank 13 of 110). The
> current account of the entry and the follow-up experiments is `technical_report/arxiv/main.tex`; current
> operational state is in `STATUS.md`. Statements below about running experiments, current submissions and
> priorities describe September 2026.

This is the tracked, agent-readable research record for the optimizer campaign.
It preserves scientific logic, exact completed implementations, the branching
exploration history, negative results, and raw evidence. The operational `.weco`
directory remains an ignored laboratory; this artifact is the immutable view that
can be inspected from a clean clone.

The current numeric cutoff ends with terminal EXP-076R. EXP-056--062 closed the static
topology-initialization branch; EXP-063/064 separated earlier-fingerprint audit
from final-fingerprint compatibility; EXP-065 added five paired topology labels;
EXP-066 remained unrun; and EXP-067 froze a zero-evaluation posthoc hypothesis.
EXP-068--074R record zero-evaluation checks, failed schedule/transport attempts,
the positive two-topology parallel-8 diagnostic, and an incomplete population
screen. EXP-075 and EXP-076R rejected the parallel-8 and public-NAAdam families
under replicated gates. This is the snapshot cutoff, not live operational state.
For current campaigns and Round 2 priorities, read `../STATUS.md` and
`../docs/research/round2.md`; EXP-082 is running as of September 4.

EXP-065 observed two rescue wins, two archive wins, and one tie. Mean
rescue-minus-archive delta was `-0.275701`, with worst rescue regression
`+2.166648`: the uniform-action lane closed and the selector-data lane opened.
Those are five topology samples, not ten independent tails or fifteen stages, and
they authorize zero trained controllers. EXP-067 used zero Objective evaluations
to freeze a posthoc zero-threshold hypothesis. Raw positive cosine is ascent-like;
`descent_alignment = -raw_cosine`; the geometry is the last evaluated
gradient/update leading into the fork. The threshold requires frozen testing on
fresh topologies before any generalization claim.

The strongest submission-facing development result remains EXP-051: the exact local
archive20/archive60 candidate reached mean loss `1.577190` versus `2.492913` for
matched Adam over ten 20-minute topologies and passed its frozen gate. This exact
candidate was uploaded as Codabench submission 48. The organizer reported by
email and the public leaderboard corroborated that it scored `0.885837`, rank
31/43, against a reported best of `0.019674`. Submission 42 is an earlier policy.
All later experiments left submission 48 unchanged.

EXP-072 screened true-parallel Adam under source fingerprint
`301ae7a9fd15f9b8fdd81655ec08a5467bce7a5794403120cc83b501b19eda70`.
On diagnostic seeds 140 and 144, both eight-chain arms won both pairs and delivered
at least 2.20x the control evaluation count. The frozen Stage A gate selected the
simpler parallel archive arm at paired mean delta `-0.854054`. Stage B then ended
in an infrastructure timeout after only its topology-319 control row completed;
without the paired candidate it supplies no fresh-topology performance estimate.
EXP-074R recovered the missing comparison but exposed a `+2.094342` difference
between identity-matched controls and rejected parallel-16 on worst harm.

EXP-075 bound one exact evaluator/runtime and tested parallel-8 against submission
48 on six primary pairs across untouched topologies 320--322, plus one exact
same-state repeat. Parallel-8 won 4/6, had mean delta `-0.636427`, median delta
`-1.027345`, and at least `2.185915x` throughput, but worst harm was `+1.539675`.
The exact repeat reversed from delta `-2.346304` to `+1.803951`; control and
parallel within-arm loss spreads were `2.963545` and `1.186710`. Robustness and
throughput checks passed, bounded harm and exact-repeat checks failed, and the
frozen decision stopped the parallel-8 family. No long gate, population scaling,
four-hour confirmation, or submission change is authorized.

EXP-076 froze a source-pinned public-NAAdam/reset screen, but its first remote
setup task failed during dependency installation. The resilient task wrapper
preserved the exact failure before cleanup; no runtime probe or Objective
evaluation ran. Python 3.10 versus JAX 0.9.0.1's Python 3.11 minimum is the
leading explanation, not a uniquely proven cause because pip diagnostics and
the target-venv identity are missing. EXP-076R repaired only that boundary while
preserving the scientific source. The Python 3.11 H100 runtime/evaluator probe
passed and nine Stage-A rows completed. Official NAAdam's two primary deltas
versus submission 48 were `-0.737467` and `+0.553260`, with mean `-0.092104`;
the exact repeat reversed to `+3.247406`. Reset-NAAdam harmed both primary states
relative to official NAAdam. Both frozen gates failed, so conditional p2/p4/p8
was not run and the family stopped without a submission change.

## Layer index

| Layer | Entry | Purpose |
|---|---|---|
| Logic | `logic/problem.md` | Objective, generalization unit, and research gap |
| Logic | `logic/claims.md` | Falsifiable claims, status, scope, and proof pointers |
| Logic | `logic/experiments.md` | Declarative experiment and gate records |
| Logic | `logic/constraints.md` | Competition and evidence boundaries |
| Logic | `logic/related_work.md` | Typed literature dependencies |
| Logic | `logic/review_synthesis.md` | Independent review, provenance qualification, and next tests |
| Logic | `logic/next_research_steps.md` | Evidence-gated geometry and parallel-search sequence |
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
