# Research Artifact Migration Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a tracked, agent-readable research artifact that preserves the Learn2Design campaign's claims, executable sources, exploration history, negative results, and exact evidence without modifying the active `.weco` laboratory.

**Architecture:** Keep `.weco` as the operational source of truth for live experiments. Build deterministic, immutable snapshots through completed EXP-046 into `research_artifact/`; explicitly exclude live EXP-047 until its gate closes. Human-readable claim and experiment indexes point to content-addressed source and raw-evidence archives.

**Tech Stack:** Markdown, YAML, Python 3 standard library, deterministic ZIP archives, SHA-256, pytest.

## Global Constraints

- Never modify, move, rename, or read-write any active EXP-047 path.
- Never touch latenttrace, Codabench, or frozen submission 42.
- Raw JSON remains authoritative; normalized tables are derived views.
- Negative claims must be scoped to the tested seeds, clocks, and implementation.
- Generated archives must be deterministic and fully hash-validated.
- Keep implementation files below the 300-line soft limit.

---

### Task 1: Artifact structure and scientific indexes

**Files:**
- Create: `research_artifact/PAPER.md`
- Create: `research_artifact/logic/problem.md`
- Create: `research_artifact/logic/claims.md`
- Create: `research_artifact/logic/experiments.md`
- Create: `research_artifact/logic/constraints.md`
- Create: `research_artifact/logic/related_work.md`
- Create: `research_artifact/src/index.md`
- Create: `research_artifact/src/environment.md`
- Create: `research_artifact/trace/exploration_tree.yaml`
- Create: `research_artifact/evidence/README.md`

**Interfaces:**
- Consumes: completed campaign records through EXP-046.
- Produces: stable claim IDs, experiment IDs, evidence pointers, and dead-end nodes.

- [x] Write the root manifest and layer index with snapshot cutoff EXP-046.
- [x] Record falsifiable, scope-bounded claims with proof pointers.
- [x] Record experiment gates and the branching exploration history.
- [x] Document competition constraints and organizer clarifications separately from empirical claims.

### Task 2: Deterministic snapshot builder

**Files:**
- Create: `research_artifact/tools/build_snapshot.py`
- Create: `research_artifact/tools/snapshot_policy.py`
- Test: `research_artifact/tests/test_snapshot.py`
- Generate: `research_artifact/src/source_snapshot.zip`
- Generate: `research_artifact/src/source_manifest.json`
- Generate: `research_artifact/evidence/raw_snapshot.zip`
- Generate: `research_artifact/evidence/manifest.json`
- Generate: `research_artifact/evidence/tables/*.csv`
- Generate: `research_artifact/evidence/reports/*.md`

**Interfaces:**
- Consumes: repository root and the ignored `.weco` laboratory.
- Produces: deterministic archives plus JSON manifests containing relative path, size, and SHA-256.

- [x] Write tests proving EXP-047 and runtime/cache/log files are excluded.
- [x] Write tests proving archive bytes and manifests are deterministic.
- [x] Implement stable ZIP timestamps, sorted paths, and SHA-256 manifests.
- [x] Copy the campaign atlas tables and final retrospectives as derived evidence views.
- [x] Build the completed-through-EXP-046 snapshot.

### Task 3: Independent artifact validator

**Files:**
- Create: `research_artifact/tools/validate_artifact.py`
- Test: `research_artifact/tests/test_validation.py`

**Interfaces:**
- Consumes: `research_artifact/` only; it must not require `.weco`.
- Produces: exit status zero and a compact inventory, or a fail-closed error.

- [x] Write tests for missing layers, hash mismatch, duplicate archive paths, and forbidden EXP-047 leakage.
- [x] Validate required files and all archive-member hashes from a clean artifact directory.
- [x] Validate that claims reference existing experiment IDs and that experiment evidence pointers resolve to archive members or tracked derived files.
- [x] Run focused tests and the standalone validator.

### Task 4: Handoff and future crystallization rule

**Files:**
- Modify: `research_artifact/PAPER.md`
- Modify: `.weco/overnight_a100/followup_run_queue.md`

**Interfaces:**
- Consumes: completed artifact validator and the existing follow-up queue.
- Produces: one lightweight post-gate crystallization step for future experiments.

- [x] Document that a running gate is never snapshotted or reorganized.
- [x] Add the post-gate sequence: close raw JSON, validate gate, rebuild artifact, validate artifact.
- [x] Run `git diff --check`, focused tests, and artifact validation.
