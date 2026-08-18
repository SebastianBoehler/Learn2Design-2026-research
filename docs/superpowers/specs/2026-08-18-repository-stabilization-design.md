# Repository Stabilization Design

## Goal

Make the Learn2Design research checkout safe and efficient for future Codex-led
work while preserving frozen experiment bytes, the submitted archive20/archive60
ZIP, and all historical evidence.

## Boundaries

- Do not launch, inspect, modify, or stop any pod.
- Do not modify or replace Codabench submission 48.
- Do not rewrite frozen experiment sources or raw result JSON.
- Preserve unrelated report and research-artifact changes already in the working tree.
- Keep historical handoffs and rejected experiments; supersede stale statements
  through one current status document rather than editing history.
- Keep new Python modules below 300 lines and add no dependency.

## Architecture

The root `AGENTS.md` and `STATUS.md` form the default Codex context cluster.
Future campaign work lives in a small `lab/` package with reusable validation,
event logging, cleanup, telemetry-queue, graph, and offline-analysis primitives.
Frozen `.weco/` campaigns remain immutable evidence and are captured by the
deterministic research snapshot.

The experiment graph is generated from a normalized JSON catalog. The catalog is
authoritative; Mermaid is a derived view. Offline analysis consumes persisted JSON
or checkpoint arrays and never claims four-hour transfer from short public runs.

## Evidence treatment

EXP-054 remains a descriptive failed promotion gate. Its numerical decision is
retained, but the repository must state that its strict-clock gate condition was
not mechanically validated and that its fork arrays were not synchronized locally.
This caveat does not alter the submitted archive20/archive60 candidate.

## Success checks

- Focused tests and artifact validation pass.
- The snapshot cutoff and tests agree on EXP-054.
- The snapshot contains EXP-054 source and all 16 JSON records.
- `STATUS.md` records submission 48 and the EXP-054 caveat.
- Cleanup attempts all exact resources even if one stop fails.
- Telemetry failures cannot prevent scientific completion.
- The graph validator rejects missing evidence and contradictory current submissions.
- Offline transfer and geometry commands produce deterministic JSON from fixtures.
- No frozen `.weco` source or raw JSON changes.
