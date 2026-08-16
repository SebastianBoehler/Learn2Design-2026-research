# EXP-043 Second-Reset Ablation Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and run one frozen three-seed comparison that isolates whether the 60% Adam-state reset adds value beyond the 20% restore/reset, then stop paid compute and prepare the campaign retrospective.

**Architecture:** A small local EXP-043 package owns two exact reset policies, an atomic raw-JSON runner, a pure paired gate, and resume-safe sequential orchestration. It reuses the validated strict-clock, persistence, provenance, and RunPod patterns from EXP-041 while adding checkpoint diagnostics at 20% and 60%.

**Tech Stack:** Python 3.12, JAX, Optax, dfbench `Objective`, pytest, Bash, RunPod A100 SXM.

## Global Constraints

- Freeze seeds `104-106`, `1,800` scored seconds per arm, and Adam learning rate `0.2`.
- Run the `20%+60%` control before the `20%-only` candidate for each seed.
- Run all three pairs; EXP-043 has no early stop and no paid promotion.
- Keep all target-dependent work after `objective.start_logging()`.
- Preserve the hard `$4.00` balance floor; projected scored cost is approximately `$4.77` before overhead.
- Raw JSON is authoritative; W&B is optional and disabled unless its managed secret resolves without exposure.
- Never restart successful or active work.
- Never touch `latenttrace`, Codabench, or submission 42.
- Stop the exact Learn2Design pod after evidence is local and verify `$0/hr` compute.
- Keep every implementation file below 300 lines.
- `.weco/` remains locally excluded from Git; freeze local sources by SHA-256 and commit only tracked plan/spec records.

---

### Task 1: Exact reset policies and clock diagnostics

**Files:**
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/protocol.py`
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/reset_optimizer.py`
- Test: `.weco/overnight_a100/exp043_second_reset_ablation/test_reset_optimizer.py`

**Interfaces:**
- Produces: `TwoResetAdam`, `OneResetAdam`, `CONTROL`, `CANDIDATE`, `SEEDS`, `SECONDS`, and `LEARNING_RATE`.
- Each optimizer exposes `base_params`, `reset_events`, `checkpoint_losses`, `post_sixty_new_best`, and `target_processing_inside_scored_clock`.

- [ ] **Step 1: Write failing clock and schedule tests**

```python
def test_exact_reset_schedules_and_clock_order():
    control_objective = FakeObjective(max_time=100.0, step_seconds=10.0)
    control = TwoResetAdam()
    control.optimize(control_objective, random_seed=104)
    assert control_objective.events.index("start_logging") < control_objective.events.index("random_params")
    assert [round(event["fraction"], 2) for event in control.reset_events] == [0.20, 0.60]

    candidate_objective = FakeObjective(max_time=100.0, step_seconds=10.0)
    candidate = OneResetAdam()
    candidate.optimize(candidate_objective, random_seed=104)
    assert [round(event["fraction"], 2) for event in candidate.reset_events] == [0.20]
```

Also assert both arms restore the finite-feasible incumbent at 20%, only the
control resets unchanged parameters at 60%, infeasible losses never replace an
incumbent, and both arms record 20%/60% checkpoints.

- [ ] **Step 2: Run the test and verify it fails**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp043_second_reset_ablation/test_reset_optimizer.py`

Expected: FAIL because the EXP-043 optimizer module does not exist.

- [ ] **Step 3: Implement the minimal shared reset loop**

Use one private `_ResetAdam(reset_fractions: tuple[float, ...])` implementation
and two zero-argument public wrappers with exact schedules `(0.20, 0.60)` and
`(0.20,)`. Warm only target-independent value/gradient code, call
`start_logging()`, then generate the random base and initialize Adam. Copy
finite-feasible incumbents before retention and record checkpoint loss on the
first observation at or beyond each threshold.

- [ ] **Step 4: Run focused tests and compile**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp043_second_reset_ablation/test_reset_optimizer.py && .venv/bin/python -m compileall -q .weco/overnight_a100/exp043_second_reset_ablation`

Expected: PASS.

- [ ] **Step 5: Record the local checkpoint**

Append the command, result, and SHA-256 values to
`.weco/overnight_a100/exp043_second_reset_ablation/execution_journal.md`.

### Task 2: Atomic arm runner and authoritative evidence

**Files:**
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/runner.py`
- Test: `.weco/overnight_a100/exp043_second_reset_ablation/test_runner.py`

**Interfaces:**
- Consumes: exact policies from Task 1 and the existing EXP-041 objective, provenance, runtime-metric, feasible-curve, and atomic-write helpers.
- Produces: `run(seed: int, seconds: int, arm: str, output_dir: Path) -> dict` and `campaign_source_fingerprint() -> str`.

- [ ] **Step 1: Write failing persistence tests**

```python
def test_successful_result_is_resume_safe(tmp_path, monkeypatch):
    path = output_path(tmp_path, 104, CONTROL)
    path.parent.mkdir(parents=True)
    path.write_text('{"status":"success","best_feasible_loss":1.0}')
    monkeypatch.setattr(runner, "build_objective", lambda *_: (_ for _ in ()).throw(AssertionError("rerun")))
    assert runner.run(104, 1800, CONTROL, tmp_path)["best_feasible_loss"] == 1.0
```

Add tests that non-success evidence blocks resume, raw JSON is written before
optional tracking, and each result contains duration, finite feasibility,
feasibility fraction/curve, evaluation rate, base hash, reset diagnostics,
clock compliance, accelerator provenance, and source fingerprint.

- [ ] **Step 2: Verify runner tests fail**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp043_second_reset_ablation/test_runner.py`

Expected: FAIL because `runner.py` is absent.

- [ ] **Step 3: Implement the two-arm runner**

Allow only `submission-clock-reset20-reset60-adam-0.2` and
`submission-clock-reset20-only-adam-0.2`. Persist raw evidence with
`wandb_status="pending"` first; update it to `disabled`, `success`, or `failed`
after optional tracking without changing scientific status.

- [ ] **Step 4: Run runner tests and compile the package**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp043_second_reset_ablation/test_runner.py && .venv/bin/python -m compileall -q .weco/overnight_a100/exp043_second_reset_ablation`

Expected: PASS.

- [ ] **Step 5: Freeze the source set**

Record the exact file list and composite fingerprint in
`.weco/overnight_a100/exp043_second_reset_ablation/preregistration_snapshot.md`.

### Task 3: Pure paired gate and resume-safe campaign

**Files:**
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/summarize.py`
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/campaign.py`
- Test: `.weco/overnight_a100/exp043_second_reset_ablation/test_summarize.py`
- Test: `.weco/overnight_a100/exp043_second_reset_ablation/test_campaign.py`

**Interfaces:**
- Produces: `evaluate_gate(control: dict[int, dict], candidate: dict[int, dict]) -> dict`, `planned_tasks(results_root: Path) -> list[tuple[int, str]]`, and `execute(results_root: Path) -> dict`.

- [ ] **Step 1: Write failing gate tests**

```python
def test_gate_requires_performance_validity_and_exact_schedules():
    report = evaluate_gate(valid_controls(), valid_candidates())
    assert report["gate"]["passed"] is True
    assert report["gate"]["candidate_win_count"] == 2
    assert report["gate"]["conditions"]["control_schedule_exact"] is True
    assert report["gate"]["conditions"]["candidate_schedule_exact"] is True
```

Mutate one condition at a time to prove the gate rejects one win, a non-lower
mean, invalid duration, infeasibility, pre-clock target processing, mismatched
bases, mixed fingerprints, and incorrect reset schedules.

- [ ] **Step 2: Write failing orchestration tests**

Assert task order is `(104, control)`, `(104, candidate)` through seed 106;
successful or `.active` arms are skipped; non-success evidence blocks resume;
and all three pairs run even when the first two candidates lose.

- [ ] **Step 3: Implement pure gate and sequential campaign**

Load only local raw JSON, atomically write `gate_report.json`, and never consult
W&B. Use exclusive `.active` markers removed in `finally`. Do not implement an
early-stop branch or promotion scheduler.

- [ ] **Step 4: Run the complete local test suite**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp043_second_reset_ablation`

Expected: all tests PASS.

- [ ] **Step 5: Self-review the frozen package**

Run source-fingerprint reproducibility twice, search for seeds other than
104-106, inspect all `start_logging` call order, run `rg -n 'TODO|TBD|latenttrace|codabench|submission 42'`, and verify every Python file is below 300 lines.

### Task 4: Paid execution, immediate sync, and hard closure

**Files:**
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/run_stage.sh`
- Update: `.weco/overnight_a100/exp043_second_reset_ablation/execution_journal.md`
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/results/gate_report.json`
- Create: `.weco/overnight_a100/exp043_second_reset_ablation/post_run_retrospective.md`

**Interfaces:**
- Consumes: frozen local package, live `runpodctl` balance/pod state, and the validated Learn2Design runtime.
- Produces: six authoritative raw JSON arms, one gate report, a stopped exact pod, final balance evidence, and reset-ablation conclusions for the broad retrospective.

- [ ] **Step 1: Recheck safety before starting compute**

Use `runpodctl user` and `runpodctl get pod -a`. Require live balance minus the
projected full EXP-043 cost and observed overhead to remain above `$4.00`.
Confirm no Learn2Design pod is already active and never inspect or mutate the
latenttrace pod.

- [ ] **Step 2: Start one Learn2Design A100 and validate remotely**

Start the stopped Learn2Design pod selected for this campaign, discover its
current SSH endpoint through `runpodctl`, sync the frozen package, and repeat
the complete pytest/compile suite remotely. Require the local and remote source
fingerprints to match.

- [ ] **Step 3: Run a non-campaign mechanism smoke**

Run both schedules for a short clock outside the campaign results directory.
Require finite feasibility, exact reset events, paired base match, correct clock
order, and atomic JSON before consuming seeds 104-106.

- [ ] **Step 4: Launch all three frozen pairs**

Run control then candidate for seeds 104, 105, and 106 at 1,800 scored seconds.
After every arm, copy its raw JSON to the identical local `.weco` result path,
validate status/finiteness/duration/fingerprint/reset evidence, and append the
result to the execution journal. Never restart active or successful work.

- [ ] **Step 5: Evaluate and stop billing**

Regenerate the gate solely from local raw JSON and compare it byte-for-byte
with the remote report. After all evidence is local, stop the exact Learn2Design
pod, confirm its compute cost becomes `$0/hr`, record final balance, and delete
the EXP-043 heartbeat automation. Do not launch another experiment.

- [ ] **Step 6: Write the experiment retrospective**

Report per-seed final deltas, paired mean, win count, 20%-60% and post-60%
improvements, feasibility curves/fractions, evaluation rates, whether the
60% reset helped causally, and the frozen pass/fail interpretation. Feed these
artifacts into the separate broad campaign retrospective requested by the user.
