# Repository Stabilization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stabilize repository truth, add a future-only campaign harness, generate an evidence graph, and add reproducible offline analyses without altering frozen experiments or the submitted ZIP.

**Architecture:** Root context files route Codex to current truth. A dependency-free `lab/` package owns reusable future behavior; immutable `.weco` campaigns remain evidence and are snapshotted. Normalized JSON drives graph and analysis views.

**Tech Stack:** Python 3.12, pytest, JSON/JSONL, NumPy, Markdown, deterministic ZIP snapshots.

**Spec:** `docs/history/agent-plans/specs/2026-08-18-repository-stabilization-design.md`

## Global Constraints

- Work in the exact checkout because ignored EXP-054 state is not present in a new worktree.
- Never mutate frozen `.weco` experiment source or raw JSON.
- Never launch or inspect infrastructure and never alter Codabench.
- Add no dependency and keep each new Python file below 300 lines.
- Use test-first red-green cycles for executable behavior.

---

### Task 1: Establish current context and durable submission identity

**Files:**
- Create: `AGENTS.md`
- Create: `STATUS.md`
- Create: `submissions/current/manifest.json`
- Create: `submissions/current/README.md`

**Interfaces:**
- Consumes: audited archive20/archive60 hashes and Codabench submission 48.
- Produces: a single current-state entrypoint for humans and Codex.

- [ ] Write the current-state documents with authority order, safety boundaries,
      submission hashes, EXP-054 result and caveat.
- [ ] Verify every referenced path and hash from the checkout.

### Task 2: Add future campaign integrity primitives with TDD

**Files:**
- Create: `lab/campaigns/spec.py`
- Create: `lab/campaigns/rows.py`
- Create: `lab/campaigns/events.py`
- Create: `lab/campaigns/cleanup.py`
- Create: `lab/campaigns/telemetry.py`
- Create: `lab/tests/test_campaigns.py`

**Interfaces:**
- Produces: `ExperimentSpec`, `validate_row`, `append_event`,
  `stop_all_exact`, and `publish_queued`.

- [ ] Write failing tests for exact identity, finite scores, append-only events,
      cleanup-all semantics, and nonblocking telemetry.
- [ ] Run the tests and confirm expected missing-module failures.
- [ ] Implement the smallest production modules that satisfy the tests.
- [ ] Run the focused tests to green.

### Task 3: Add graph generation and validation with TDD

**Files:**
- Create: `research_artifact/catalog/experiments.json`
- Create: `lab/analysis/graph.py`
- Create: `lab/tests/test_graph.py`
- Generate: `research_artifact/graph/experiment_graph.mmd`
- Generate: `research_artifact/graph/experiment_graph.json`

**Interfaces:**
- Produces: `validate_catalog`, `build_graph`, and `render_mermaid`.

- [ ] Write failing tests for missing evidence, duplicate current submissions,
      rejected/promoted edges and deterministic Mermaid output.
- [ ] Run red tests.
- [ ] Implement catalog validation and graph generation.
- [ ] Generate and verify the repository graph.

### Task 4: Add offline transfer and geometry analysis with TDD

**Files:**
- Create: `lab/analysis/transfer.py`
- Create: `lab/analysis/geometry.py`
- Create: `lab/tests/test_analysis.py`
- Generate: `research_artifact/evidence/reports/offline_analysis_summary.json`
- Generate: `research_artifact/evidence/reports/offline_analysis_summary.md`

**Interfaces:**
- Produces: `sign_stability`, `summarize_transfer`, and `checkpoint_geometry`.

- [ ] Write failing deterministic fixture tests.
- [ ] Run red tests.
- [ ] Implement short-clock sign-stability and checkpoint-only geometry metrics.
- [ ] Run analysis on available EXP-051 curves and EXP-052 checkpoints.
- [ ] Label all outputs as diagnostic and not a four-hour prediction.

### Task 5: Add repository doctor and monitoring surface with TDD

**Files:**
- Create: `lab/doctor.py`
- Create: `lab/tests/test_doctor.py`
- Create: `Makefile`

**Interfaces:**
- Produces: `python -m lab.doctor` and `make audit`.

- [ ] Write failing tests for snapshot freshness, current submission uniqueness,
      ignored active experiments, and report cutoff drift.
- [ ] Run red tests.
- [ ] Implement deterministic read-only checks.
- [ ] Add `make audit` using explicit focused test paths.

### Task 6: Snapshot EXP-054 and correct active documentation

**Files:**
- Modify: `research_artifact/tools/snapshot_policy.py`
- Modify: `research_artifact/tests/test_snapshot.py`
- Modify: `research_artifact/PAPER.md`
- Modify: `research_artifact/src/index.md`
- Modify: `research_artifact/logic/review_synthesis.md`
- Modify: `technical_report/README.md`
- Modify: `technical_report/main.tex`
- Modify: `technical_report/sections/discussion.tex`
- Modify: `technical_report/Makefile`
- Regenerate: research snapshot ZIPs/manifests and `technical_report/main.pdf`

**Interfaces:**
- Consumes: immutable EXP-054 source and raw JSON.
- Produces: internally consistent EXP-054-cutoff artifacts with caveat.

- [ ] Change the stale cutoff test first and confirm it fails against EXP-053.
- [ ] Update snapshot policy and active narrative.
- [ ] Rebuild deterministic snapshots without replacing unrelated derived views.
- [ ] Verify EXP-054 membership and artifact validity.
- [ ] Correct report figure dependencies and rebuild the PDF.

### Task 7: Remove active runtime noise without deleting evidence

**Files:**
- Modify: `.gitignore`
- Create: `docs/history/archive/README.md`

**Interfaces:**
- Produces: clear rules for caches, W&B runtime, old submissions and immutable evidence.

- [ ] Ignore root W&B runtime, caches and local environments.
- [ ] Document recoverable cleanup candidates without deleting them.
- [ ] Confirm frozen evidence remains present and unchanged.

### Task 8: Verify the complete migration

**Files:**
- Review: all files above and the working-tree diff.

**Interfaces:**
- Consumes: all task outputs.
- Produces: evidence-backed completion report.

- [ ] Run `make audit`.
- [ ] Run artifact validation and snapshot membership checks.
- [ ] Compile every new Python module.
- [ ] Build the technical report.
- [ ] Compare hashes of frozen submission and EXP-054 raw rows with the baseline.
- [ ] Review diff for unrelated or generated noise and report remaining caveats.
