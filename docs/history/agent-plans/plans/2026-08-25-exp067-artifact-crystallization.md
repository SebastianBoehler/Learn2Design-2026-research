# EXP-067 Artifact Crystallization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Crystallize EXP-065 measured evidence and the zero-evaluation EXP-067 hypothesis across authoritative repository documents and deterministic artifacts.

**Architecture:** Normalized catalog/prose layers distinguish the measured EXP-065 result from the posthoc EXP-067 rule. Existing graph, LaTeX, and snapshot builders then regenerate every derived artifact from that explicit boundary.

**Tech Stack:** Python 3.12, pytest, JSON, YAML, Markdown, LaTeX, Make.

**Spec:** `docs/history/agent-plans/specs/2026-08-25-exp065-meta-policy-evidence-design.md`

## Global Constraints

- Complete `2026-08-25-exp065-meta-policy-core.md` first.
- EXP-065 is the source of all measured claims; EXP-067 has zero Objective evaluations.
- Report five independent topology samples, not ten action rows or fifteen stages.
- Keep submission 48 unchanged and perform no cloud/live action.
- Preserve raw JSON and completed `.weco/` bytes.
- Include existing related cutoff-62 work when a modified evidence file is checkpointed; exclude unrelated worktree changes.

---

### Task 1: Normalize evidence state through EXP-067

**Files:**
- Modify: `STATUS.md`, `README.md`
- Modify: `research_artifact/PAPER.md`, `research_artifact/catalog/experiments.json`
- Modify: `research_artifact/logic/claims.md`, `research_artifact/logic/experiments.md`, `research_artifact/logic/review_synthesis.md`
- Modify: `research_artifact/trace/exploration_tree.yaml`
- Modify: `research_artifact/evidence/README.md`, `research_artifact/src/index.md`
- Modify: `research_artifact/tools/snapshot_policy.py`, `research_artifact/tests/test_snapshot.py`
- Modify: `technical_report/README.md`, `technical_report/main.tex`, `technical_report/sections/evidence.tex`, `technical_report/sections/discussion.tex`
- Generate: `research_artifact/graph/experiment_graph.json`, `research_artifact/graph/experiment_graph.mmd`, `technical_report/main.pdf`

**Interfaces:**
- Consumes: EXP-065 canonical evidence and EXP-067 preregistration from the core plan.
- Produces: artifact cutoff `EXP-067`, with measured-vs-posthoc provenance explicit.

- [ ] **Step 1: Add failing snapshot assertions**

```python
manifest = json.loads((first / "evidence/manifest.json").read_text())
assert manifest["snapshot_cutoff"] == "EXP-067"
with zipfile.ZipFile(first / "evidence/raw_snapshot.zip") as archive:
    assert "run_data/exp067_policy_hypothesis/preregistration.json" in archive.namelist()
```

Extend the fixture with that raw path. Run `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' research_artifact/tests/test_snapshot.py`; expect failure at cutoff EXP-062/path exclusion.

- [ ] **Step 2: Update normalized decisions and narrative**

Every current-state layer must record: two rescue wins, two archive wins, one tie; mean rescue-minus-archive delta `-0.275701`; worst rescue regression `+2.166648`; uniform-action lane closed; selector-data lane open; five topology samples; zero trained controller; submission 48 unchanged.

Add catalog entries for completed EXP-063 audit, completed EXP-064 compatibility preflight, completed EXP-065 action labels, unrun EXP-066 extension, and completed-zero-evaluation EXP-067 hypothesis freeze. Add graph relations `EXP-062 -> EXP-063 -> EXP-064 -> EXP-065 -> EXP-067` and an EXP-065-to-EXP-066 conditional-extension relation marked unrun.

Use these exact sign statements: raw positive cosine is ascent-like; `descent_alignment = -raw_cosine`; the geometry is the last evaluated gradient/update leading into the fork. State that the zero threshold is posthoc and needs frozen testing on fresh topologies.

- [ ] **Step 3: Set snapshot policy and explicit raw inclusion**

```python
SNAPSHOT_CUTOFF = "EXP-067"
RAW_FILES = (
    ".weco/uifo_adam_proxy/last_result.json",
    ".weco/overnight_a100/exp060_confident_role_prior/final/local_model.json",
    ".weco/overnight_a100/exp060_confident_role_prior/final/local_probe_report.json",
    ".weco/overnight_a100/exp061_selector_label_audit/final/local_probe_report.json",
    "run_data/exp067_policy_hypothesis/preregistration.json",
)
```

Preserve every existing `RAW_FILES` member and append the EXP-067 path. Update tests to require the new cutoff and raw artifact.

- [ ] **Step 4: Generate graph/report and check stale cutoff language**

Run: `.venv/bin/python -m lab.analysis.graph research_artifact/catalog/experiments.json . research_artifact/graph`

Run: `make -C technical_report main.pdf`

Run: `rg -n "cutoff is EXP-062|ends at completed EXP-062|frozen through EXP-062" STATUS.md README.md docs/explainer/concept-lab research_artifact technical_report --glob '!*.zip' --glob '!*.pdf'`

Expected: no current-cutoff claim remains at EXP-062; historical findings may still mention it.

- [ ] **Step 5: Verify and commit the narrative checkpoint**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' research_artifact/tests/test_snapshot.py`

Stage the listed evidence/narrative files and their related pre-existing cutoff-62 edits, then inspect `git diff --cached --stat` before committing.

```bash
git commit -m "docs(research): crystallize evidence through EXP-067"
```

---

### Task 2: Deterministic rebuild and full audit

**Files:**
- Generate: `research_artifact/evidence/raw_snapshot.zip`, `research_artifact/evidence/manifest.json`
- Generate: `research_artifact/src/source_snapshot.zip`, `research_artifact/src/source_manifest.json`
- Generate: deterministic derived evidence tables/reports emitted by existing builders

**Interfaces:**
- Consumes: all core-plan and Task 1 outputs.
- Produces: final locally verified state; no external mutations.

- [ ] **Step 1: Rebuild and validate the complete artifact**

Run: `.venv/bin/python research_artifact/tools/build_snapshot.py --repo-root . --artifact-root research_artifact`

Run: `.venv/bin/python research_artifact/tools/validate_artifact.py`

Expected: cutoff EXP-067 and both EXP-065 raw result JSON and EXP-067 preregistration have deterministic manifest entries.

- [ ] **Step 2: Run focused Python and browser suites**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp065.py lab/tests/test_exp067_evidence.py lab/tests/test_exp067_policy.py concept_lab/tests research_artifact/tests`

Run: `node --test concept_lab/tests/*.test.mjs`

Expected: all pass.

- [ ] **Step 3: Run complete audit and worktree checks**

Run: `make audit`

Run: `git diff --check`

Run: `git status --short`

Expected: audit and whitespace checks pass; only unrelated pre-existing work remains outside the implementation checkpoint.

- [ ] **Step 4: Commit generated artifacts**

```bash
git add research_artifact/evidence research_artifact/src research_artifact/graph technical_report/main.pdf
git commit -m "chore(research): rebuild EXP-067 artifacts"
```

- [ ] **Step 5: Final evidence review**

Inspect `git log --oneline -10`, `run_data/exp067_policy_hypothesis/preregistration.json`, `docs/explainer/concept-lab/data/evidence.json`, and `research_artifact/evidence/manifest.json`. Report exact test counts, no cloud/live/submission actions, and the separately authorized fresh-topology falsification campaign as the next scientific step.
