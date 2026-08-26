# EXP-069 Action Viability Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build, freeze, launch, persist, and gate the 20-topology action-viability campaign that decides whether trajectory-generator training is authorized.

**Architecture:** `lab/experiments/exp069/` owns campaign-specific stages and validation while consuming the reusable Phase 1 runtime. Exact pod identity is stored in the frozen campaign JSON and every remote command validates both ID and name before acting.

**Tech Stack:** Python 3.12, JAX, Optax, NumPy, dfbench 0.3.3+, pytest, JSON/NPY atomic persistence

**Spec:** `docs/superpowers/specs/2026-08-27-active-trajectory-expansion-design.md`

## Global Constraints

- Keep source files below 300 lines; results belong under `run_data/`.
- Freeze topology seeds 178--197, optimizer seed 69101, prefix 120 seconds, and tail 480 seconds.
- Persist source, base, fork, row, and synchronization hashes; validate locally before stopping a pod.
- Require exact approved pod ID and name. Never enumerate, stop, or modify unrelated resources.
- Do not touch Codabench, W&B, latenttrace, or submission 48.

---

### Task 1: EXP-069 viability package

**Files:**
- Create: `lab/experiments/exp069/__init__.py`
- Create: `lab/experiments/exp069/protocol.py`
- Create: `lab/experiments/exp069/runner.py`
- Create: `lab/experiments/exp069/validation.py`
- Create: `lab/experiments/exp069/summary.py`
- Create: `lab/experiments/exp069/orchestrate.py`
- Test: `lab/tests/test_exp069.py`
- Create at freeze: `run_data/exp069_action_viability/campaign.json`

**Interfaces:**
- Consumes: Phase 1 runtime, checkpoint, model, weight, and preflight interfaces.
- Produces: `run_prefix_stage`, `run_action_stage`, `validate_campaign`, `summarize_campaign`, and exact-target orchestration subcommands.

- [ ] **Step 1: Write failing identity, order, persistence, gate, and target tests**

```python
def test_orchestrator_requires_exact_approved_pod() -> None:
    with pytest.raises(ValueError, match="approved pod"):
        validate_launch_target("wrong-id", "wrong-name", frozen_campaign())

def test_gate_requires_five_wins_for_each_retained_action() -> None:
    assert summarize_campaign(rows_with_action_wins(4))["fit_generator_authorized"] is False
```

- [ ] **Step 2: Run and confirm missing EXP-069 failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp069.py`
Expected: FAIL because `lab.experiments.exp069` does not exist.

- [ ] **Step 3: Implement strict stages, validators, summary reconstruction, sync barriers, resumable attempts, and exact-pod orchestration**

```python
TOPOLOGY_SEEDS = tuple(range(178, 198))
OPTIMIZER_SEED = 69101
PREFIX_SECONDS = 120
TAIL_SECONDS = 480
ACTIONS = (CONTINUE, RESET_CURRENT, ARCHIVE_RESET, ROLE_PRIOR_RESCUE)
```

- [ ] **Step 4: Run focused tests, `make audit`, freeze source, and build campaign JSON**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp069.py lab/tests/test_active_trajectory_*.py lab/tests/test_exp068.py`
Run: `make audit`
Expected: PASS; campaign JSON contains computed source SHA-256 and an explicit unlaunched state.

- [ ] **Step 5: Commit the launch-ready checkpoint**

```bash
git add lab/experiments/exp069 lab/tests/test_exp069.py run_data/exp069_action_viability/campaign.json
git commit -m "feat(meta): prepare EXP-069 action viability campaign"
```

### Task 2: Resolve, launch, persist, and gate EXP-069

**Files:**
- Modify: `run_data/exp069_action_viability/campaign.json`
- Create during run: `run_data/exp069_action_viability/attempts/`
- Create after completion: `run_data/exp069_action_viability/gate_report.json`

**Interfaces:**
- Consumes: frozen Task 1 commit and campaign-authorized pod identity.
- Produces: 20 valid topology groups, authoritative raw rows, sync manifest, and retained-action gate.

- [ ] **Step 1: Resolve exact GPU identity, write it to campaign JSON, and report duration/cost without launching**

Run: `.venv/bin/python -m lab.experiments.exp069.orchestrate preflight --campaign run_data/exp069_action_viability/campaign.json`
Expected: PASS only when campaign JSON contains the exact approved pod ID/name; print projected GPU-hours and cost.

- [ ] **Step 2: Launch only the frozen matrix and stream atomic results**

Run: `.venv/bin/python -m lab.experiments.exp069.orchestrate launch --campaign run_data/exp069_action_viability/campaign.json`
Expected: remote source hash equals the frozen hash before the first Objective call.

- [ ] **Step 3: Resume every frozen stage without changing source or seeds**

Run: `.venv/bin/python -m lab.experiments.exp069.orchestrate resume --campaign run_data/exp069_action_viability/campaign.json`
Expected: failed rows retain unique attempt identities; completed siblings are not rerun.

- [ ] **Step 4: Synchronize, validate hashes, and reconstruct the gate locally**

Run: `.venv/bin/python -m lab.experiments.exp069.orchestrate sync --campaign run_data/exp069_action_viability/campaign.json`
Run: `.venv/bin/python -m lab.experiments.exp069.summary run_data/exp069_action_viability`
Expected: exactly 20 valid groups or an explicit invalid gate; never a partial score.

- [ ] **Step 5: Stop only the exact campaign pod after persistence passes**

Run: `.venv/bin/python -m lab.experiments.exp069.orchestrate stop --campaign run_data/exp069_action_viability/campaign.json`
Expected: exact pod reports stopped; unrelated resources are not listed or touched.

---

## Self-review result

- Task 1 covers all campaign identities, clocks, raw persistence, and five-win gate reconstruction.
- Task 2 covers exact-pod launch, resumability, synchronization, stop safety, and local authority.
- EXP-070--072 remain excluded until EXP-069 determines the retained action grammar.
