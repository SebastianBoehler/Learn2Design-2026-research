# EXP-049 Fixed-80 Causal Gate Implementation Plan
> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.
**Goal:** Build, freeze, validate, and launch EXP-049: five fresh 600-second pairs comparing an archive-copy/full-Adam reset at 80% against the identical action at 60%.
**Architecture:** Create an isolated `exp049_fixed_archive_timing` campaign beside EXP-048. Reuse only the frozen EXP-046 objective, state, and evidence primitives; keep EXP-048 untouched. A fixed-timing optimizer emits two auditable reset events, the runner writes fail-closed JSON, validators replay mechanism invariants, and the shell campaign enforces a remote-to-local hash barrier after every arm.
**Tech Stack:** Python 3.12, JAX 0.9.0.1, Optax, NumPy, pytest, Bash, RunPod secure A100-SXM4-80GB, `runpodctl`, SSH, rsync, jq.
## Global Constraints
- Topology seeds are exactly `126, 127, 128, 129, 130`; optimizer seed is exactly `49101`.
- Each arm receives exactly `600` scored seconds under the strict post-start clock.
- Adam learning rate is exactly `0.2`.
- Control acts at 20% and 60%; candidate acts at 20% and 80%.
- Both actions copy the current global finite-feasible archive when present and fully reset Adam state.
- Candidate promotion requires at least 4/5 wins, median paired delta below zero, and mean paired delta at most `-0.05`.
- Source and expected fingerprint freeze before the first paid arm; a later source change invalidates all paid rows in the gate.
- Preserve the hard `$4` RunPod balance floor.
- Create and touch only the new EXP-049 pod. Never inspect or modify `latenttrace` or any unrelated pod.
- Do not upload to Codabench or modify frozen submission 42.
- Keep every new Python file below the 300 LOC soft limit.
---
### Task 1: Fixed timing protocol and optimizer
**Files:**
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/protocol.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/dependency_loader.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/fixed_timing_optimizer.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/test_fixed_timing_optimizer.py`
**Interfaces:**
- Consumes: `state_tools.hash_array`, `state_tools.reset_full_state`, and the strict-clock objective contract from EXP-046.
- Produces: `FixedArchiveAdam(second_fraction: float)`, `make_algorithm(arm: str) -> FixedArchiveAdam`, `CONTROL`, `CANDIDATE`, `ARMS`, and the frozen task constants.
- [ ] **Step 1: Write failing protocol and optimizer tests**
```python
from protocol import CANDIDATE, CONTROL, SECOND_FRACTIONS
from fixed_timing_optimizer import make_algorithm
def test_arm_maps_to_only_second_treatment_difference():
    control = make_algorithm(CONTROL)
    candidate = make_algorithm(CANDIDATE)
    assert control.first_fraction == candidate.first_fraction == 0.20
    assert control.second_fraction == SECOND_FRACTIONS[CONTROL] == 0.60
    assert candidate.second_fraction == SECOND_FRACTIONS[CANDIDATE] == 0.80
def test_unknown_arm_fails_closed():
    import pytest
    with pytest.raises(ValueError, match="unknown EXP-049 arm"):
        make_algorithm("dynamic")
```
- [ ] **Step 2: Run the focused tests and verify they fail**
Run:
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing/test_fixed_timing_optimizer.py
```
Expected: collection fails because `protocol` and `fixed_timing_optimizer` do not exist.
- [ ] **Step 3: Implement the frozen protocol**
```python
CONTROL = "fixed-reset20-archive60-adam-0.2"
CANDIDATE = "fixed-reset20-archive80-adam-0.2"
ARMS = (CONTROL, CANDIDATE)
TOPOLOGY_SEEDS = tuple(range(126, 131))
OPTIMIZER_SEED = 49101
SECONDS = 600
LEARNING_RATE = 0.2
FIRST_RESET_FRACTION = 0.20
SECOND_FRACTIONS = {CONTROL: 0.60, CANDIDATE: 0.80}
SECOND_RESET_LATEST = {CONTROL: 0.62, CANDIDATE: 0.82}
MIN_DURATION_FRACTION = 0.98
REQUIRED_WINS = 4
REQUIRED_PAIRED_MARGIN = -0.05
RESTORE_RTOL = 1e-8
RESTORE_ATOL = 1e-9
ARM_ORDER = {
    126: (CONTROL, CANDIDATE),
    127: (CANDIDATE, CONTROL),
    128: (CONTROL, CANDIDATE),
    129: (CANDIDATE, CONTROL),
    130: (CONTROL, CANDIDATE),
}
```
- [ ] **Step 4: Implement the minimal fixed-timing optimizer**
Copy the proven strict-clock/archive mechanics from EXP-048 into a new class without importing or changing EXP-048. Remove trigger checks and policy imports. The public constructor and factory are:
```python
class FixedArchiveAdam(OptimizationAlgorithm):
    def __init__(self, *, second_fraction: float):
        self.first_fraction = FIRST_RESET_FRACTION
        self.second_fraction = second_fraction
        self.reset_events: list[dict] = []
        self.trace: list[dict] = []
        self.clock_events: list[str] = []
def make_algorithm(arm: str) -> FixedArchiveAdam:
    try:
        fraction = SECOND_FRACTIONS[arm]
    except KeyError as exc:
        raise ValueError(f"unknown EXP-049 arm: {arm}") from exc
    return FixedArchiveAdam(second_fraction=fraction)
```
At the first 20% and selected second-fraction crossings, record `target_fraction`, `observed_fraction`, archive hashes/loss, pre/post parameter hashes, pre/fresh/post optimizer-state hashes, and the ordinary first post-reset evaluation. Set `timing_action` to `fixed` for both arms.
- [ ] **Step 5: Run the focused tests**
Run the Task 1 pytest command. Expected: `2 passed`.
- [ ] **Step 6: Commit the independently testable optimizer unit**
```bash
git add .weco/overnight_a100/exp049_fixed_archive_timing/protocol.py .weco/overnight_a100/exp049_fixed_archive_timing/dependency_loader.py .weco/overnight_a100/exp049_fixed_archive_timing/fixed_timing_optimizer.py .weco/overnight_a100/exp049_fixed_archive_timing/test_fixed_timing_optimizer.py
git commit -m "feat(exp049): add fixed archive timing optimizer"
```
### Task 2: Fail-closed runner and evidence validator
**Files:**
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/strict_schema.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/timing_validation.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/runner.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/validate_result.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/test_validation.py`
**Interfaces:**
- Consumes: `make_algorithm(arm)`, protocol constants, EXP-046 evidence validators, and `runtime_metrics.accelerator_memory_metrics()`.
- Produces: `validate_result(row, *, topology_seed, arm, expected) -> None`, `campaign_source_fingerprint() -> str`, `require_expected_fingerprint() -> str`, and `run(...) -> dict`.
- [ ] **Step 1: Write failing identity and timing tests**
```python
import pytest
from protocol import CANDIDATE, CONTROL
from timing_validation import second_timing_exact
@pytest.mark.parametrize("arm,target", [(CONTROL, 0.60), (CANDIDATE, 0.80)])
def test_second_timing_matches_frozen_arm(arm, target):
    row = {"arm": arm, "reset_events": [{}, {
        "target_fraction": target,
        "observed_fraction": target + 0.001,
        "timing_action": "fixed",
    }]}
    assert second_timing_exact(row)
def test_candidate_cannot_act_at_control_time():
    row = {"arm": CANDIDATE, "reset_events": [{}, {
        "target_fraction": 0.60,
        "observed_fraction": 0.601,
        "timing_action": "fixed",
    }]}
    assert not second_timing_exact(row)
```
- [ ] **Step 2: Run the focused test and verify failure**
Run:
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing/test_validation.py
```
Expected: import failure for `timing_validation`.
- [ ] **Step 3: Implement strict validation**
Implement `second_timing_exact(row)` so it requires exactly two reset events, the arm's frozen target, first crossing within its arm-specific latest bound, and `timing_action == "fixed"`. Implement `validate_result` with the EXP-048 strict schema, identity, duration, clock sequence, archive-trace, first-crossing, archive restoration, state reset, first-post evaluation, and exact second-timing checks.
- [ ] **Step 4: Implement durable execution**
Port EXP-048's atomic JSON writer, canonical results-root restriction, existing-result idempotence, finite-feasible summary, and source-fingerprint logic. Change the identity to `EXP-049-fixed-archive-timing`, the new task matrix, and `make_algorithm` import. Include every new campaign source file and the reused frozen EXP-046 files in `SOURCE_PATHS`.
- [ ] **Step 5: Run Task 1 and Task 2 tests**
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing/test_fixed_timing_optimizer.py .weco/overnight_a100/exp049_fixed_archive_timing/test_validation.py
```
Expected: all tests pass.
- [ ] **Step 6: Commit the evidence unit**
```bash
git add .weco/overnight_a100/exp049_fixed_archive_timing/strict_schema.py .weco/overnight_a100/exp049_fixed_archive_timing/timing_validation.py .weco/overnight_a100/exp049_fixed_archive_timing/runner.py .weco/overnight_a100/exp049_fixed_archive_timing/validate_result.py .weco/overnight_a100/exp049_fixed_archive_timing/test_validation.py
git commit -m "feat(exp049): add fail-closed evidence runner"
```
### Task 3: Paired gate and campaign barriers
**Files:**
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/summarize.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/test_summarize.py`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/run_arm.sh`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/run_campaign.sh`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/preregistration_snapshot.md`
- Create: `.weco/overnight_a100/exp049_fixed_archive_timing/execution_journal.md`
**Interfaces:**
- Consumes: canonical result paths and `validate_result` from Task 2.
- Produces: `evaluate_gate(control, candidate, expected) -> dict`, per-arm validated barriers, and `results/gate_report.json`.
- [ ] **Step 1: Write failing performance-gate tests**
```python
from summarize import performance_conditions
def test_four_wins_negative_median_and_margin_pass():
    conditions = performance_conditions([-0.2, -0.1, -0.08, -0.06, 0.01])
    assert all(conditions.values())
def test_three_wins_do_not_promote():
    conditions = performance_conditions([-2.0, -0.1, -0.1, 0.01, 0.01])
    assert not conditions["candidate_wins_four_of_five"]
def test_large_rescue_without_mean_margin_does_not_promote():
    conditions = performance_conditions([-0.01, -0.01, -0.01, -0.01, 0.20])
    assert not conditions["paired_mean_margin"]
```
- [ ] **Step 2: Run and verify the tests fail**
Run:
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing/test_summarize.py
```
Expected: import failure for `summarize`.
- [ ] **Step 3: Implement the gate**
```python
def performance_conditions(deltas: list[float]) -> dict[str, bool]:
    complete = len(deltas) == 5 and all(math.isfinite(value) for value in deltas)
    if not complete:
        return {
            "candidate_wins_four_of_five": False,
            "paired_median_below_zero": False,
            "paired_mean_margin": False,
        }
    return {
        "candidate_wins_four_of_five": sum(value < 0 for value in deltas) >= 4,
        "paired_median_below_zero": statistics.median(deltas) < 0,
        "paired_mean_margin": statistics.fmean(deltas) <= -0.05,
    }
```
`evaluate_gate` must validate all ten rows, require paired base hashes, report all deltas and diagnostics, merge validity and performance conditions, and atomically write the gate report.
- [ ] **Step 4: Implement shell barriers**
`run_arm.sh` mirrors EXP-048's deterministic environment. `run_campaign.sh` contains one literal new pod ID after creation, exact rate/image/host/port/volume assertions, the frozen arm order, and a per-arm loop that checks the projected balance floor, executes one remote arm, copies its JSON, compares SHA-256, validates locally, and only then advances.
- [ ] **Step 5: Run the complete local test set**
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing
```
Expected: all focused EXP-049 tests pass.
- [ ] **Step 6: Commit the gate and operations unit**
```bash
git add .weco/overnight_a100/exp049_fixed_archive_timing
git commit -m "feat(exp049): add paired causal campaign gate"
```
### Task 4: Freeze and local launch readiness
**Files:**
- Modify: `.weco/overnight_a100/exp049_fixed_archive_timing/expected_source.sha256`
- Modify: `.weco/overnight_a100/exp049_fixed_archive_timing/preregistration_snapshot.md`
- Modify: `.weco/overnight_a100/exp049_fixed_archive_timing/execution_journal.md`
**Interfaces:**
- Consumes: `runner.campaign_source_fingerprint()`.
- Produces: one immutable expected fingerprint matching the tested source tree.
- [ ] **Step 1: Run syntax, focused tests, and shell checks**
```bash
python -m compileall -q .weco/overnight_a100/exp049_fixed_archive_timing
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 pytest -q .weco/overnight_a100/exp049_fixed_archive_timing
bash -n .weco/overnight_a100/exp049_fixed_archive_timing/run_arm.sh
bash -n .weco/overnight_a100/exp049_fixed_archive_timing/run_campaign.sh
```
Expected: every command exits zero.
- [ ] **Step 2: Generate the fingerprint once**
Run `campaign_source_fingerprint()` with the manifest temporarily absent, write its exact 64-character lowercase digest to `expected_source.sha256`, then run:
```bash
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 python -c 'import runner; print(runner.require_expected_fingerprint())'
```
Expected: the printed digest equals `expected_source.sha256` exactly.
- [ ] **Step 3: Record the frozen identity**
The preregistration and journal must state the exact digest, seeds, optimizer seed, arm order, 600-second budget, gate thresholds, maximum $5.30 scored charge, hard $4 floor, and prospective-freeze rule.
- [ ] **Step 4: Verify no post-freeze source drift**
```bash
git diff --check
git status --short
PYTHONPATH=.weco/overnight_a100/exp049_fixed_archive_timing:.weco/overnight_a100 python -c 'import runner; print(runner.require_expected_fingerprint())'
```
Expected: no whitespace errors; only intended EXP-049 files plus pre-existing unrelated untracked trees; fingerprint matches.
- [ ] **Step 5: Commit the frozen campaign checkpoint**
```bash
git add .weco/overnight_a100/exp049_fixed_archive_timing
git commit -m "docs(exp049): freeze fixed-80 causal gate"
```
### Task 5: Create the isolated GPU and launch EXP-049
**Files:**
- Modify: `.weco/overnight_a100/exp049_fixed_archive_timing/run_campaign.sh`
- Modify: `.weco/overnight_a100/exp049_fixed_archive_timing/execution_journal.md`
**Interfaces:**
- Consumes: frozen local campaign, RunPod template `5d7059ynwi`, network volume `z4dv28i980`, image `runpod/pytorch:1.0.2-cu1281-torch280-ubuntu2404`.
- Produces: one uniquely identified secure A100 pod and a running, barriered EXP-049 campaign.
- [ ] **Step 1: Check only account-level budget and named hardware availability**
Use `runpodctl user` for live balance/spend and the RunPod GPU availability endpoint for secure `NVIDIA A100-SXM4-80GB` in `US-MD-1`. Do not list or query pods. Require projected balance after a 2-hour launch window to remain at least `$4`.
- [ ] **Step 2: Create exactly one campaign pod**
```bash
runpodctl create pod --secureCloud --gpuType "NVIDIA A100-SXM4-80GB" --gpuCount 1 --cost 1.59 --dataCenterId US-MD-1 --networkVolumeId z4dv28i980 --templateId 5d7059ynwi --volumePath /workspace --startSSH --name learn2design-exp049-fixed80-20260817
```
Capture the returned pod ID directly. Query only that ID until SSH is ready. Verify one A100-SXM4-80GB, exact $1.59/hour rate, exact image, `/workspace` mount, and the canonical checkout.
- [ ] **Step 3: Bind the literal pod identity and re-freeze operations**
Insert the returned pod ID, SSH host, and port into `run_campaign.sh`; append them to the journal. Because the launcher is fingerprinted, regenerate `expected_source.sha256`, rerun all Task 4 checks, and commit:
```bash
git add .weco/overnight_a100/exp049_fixed_archive_timing
git commit -m "chore(exp049): bind isolated RunPod launch"
```
No paid arm may run before this final fingerprint commit.
- [ ] **Step 4: Deploy and run a noncanonical smoke**
Rsync the frozen source excluding `results/` and `__pycache__/`. Verify the remote fingerprint with `/opt/l2d-venv/bin/python`. Run a short smoke into a separate `smoke/` root that cannot satisfy the canonical paid runner identity; verify GPU/JAX imports and one archive/reset path without creating a canonical paid row.
- [ ] **Step 5: Launch the paid campaign**
Run the frozen `run_campaign.sh` from the local checkout in an observable session. Confirm the first paid task is seed 126 control, and report its process/session identity plus the live pod ID. Do not wait silently for the 600-second arm; monitor through the existing session mechanism.
- [ ] **Step 6: Enforce the first barrier before declaring launch success**
Launch success means the new pod identity is verified and the first paid arm is actively running under the frozen fingerprint. Completion of seed 126 control is a later checkpoint: copy its JSON, match SHA-256, validate locally, and record the barrier before seed 126 candidate begins.
