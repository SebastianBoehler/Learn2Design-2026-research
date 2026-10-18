# EXP-040 Guarded L-BFGS Gate Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build, validate, preregister, and launch the frozen five-minute paired EXP-040 guarded L-BFGS rejection gate, then analyze the remaining research candidates while it runs.

**Architecture:** A small experiment package mirrors the proven EXP-039 campaign boundary: protocol constants, one optimizer core, an isolated-arm runner with atomic evidence, a success-only sequential campaign, and a pure gate evaluator. Control and candidate share one implementation; `polish_fraction=0.0` runs full Adam and `0.15` switches from the retained feasible incumbent to L-BFGS.

**Tech Stack:** Python 3.12, JAX, Optax, dfbench Objective, pytest, Bash, RunPod A100 SXM, optional W&B.

## Global Constraints

- Raw per-arm JSON is authoritative and written atomically before optional W&B export.
- All target-dependent random-base generation, initialization, evaluation, and adaptation occur after `objective.start_logging()`.
- EXP-040 uses fresh seeds 86--88, control then candidate, 300 scored seconds per arm.
- Both arms use clipped Adam `learning_rate=0.2`; candidate switches at 85% to Optax L-BFGS.
- Pass requires 2/3 wins, lower candidate mean, finite feasibility, valid duration, base/fingerprint invariants, and a post-switch feasible new best on 2/3 seeds.
- Losing the first two pairs authorizes early stop before seed 88.
- Never rerun a successful arm, touch latenttrace, upload to Codabench, alter submission 42, or cross the `$4.00` balance floor.
- The historical learning-rate audit is offline and cannot alter EXP-040 after launch.

---

## File Map

- `exp040_protocol.py` freezes names, fractions, seeds, and W&B metadata;
  `guarded_lbfgs.py` owns the shared optimizer state machine.
- `runner.py` owns isolated-arm evidence; `exp040_campaign.py` owns success-only
  sequencing; `exp040_summarize.py` owns pure gate evaluation.
- `run_exp040.sh`, focused `test_*.py` files, and
  `preregistration_snapshot.md` complete the launch package.
- `analysis/exp040_concurrent_audit.py` generates
  `analysis/2026-08-16-exp040-concurrent-audit.md`.

### Task 1: Freeze protocol and optimizer state machine

**Files:**
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/exp040_protocol.py`
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/guarded_lbfgs.py`
- Test: `.weco/overnight_a100/exp040_guarded_lbfgs/test_guarded_lbfgs.py`

**Interfaces:**
- Produces: `SubmissionClockGuardedLBFGS(polish_fraction: float)`.
- Produces diagnostics: `base_params`, `switch_fraction`, `switch_eval_count`, `lbfgs_eval_count`, `pre_switch_best_loss`, `post_switch_best_loss`, `lbfgs_new_feasible_best`, and `target_processing_inside_scored_clock`.
- Test helper: `_FakeObjective(progress_points, losses, feasible)` records
  `events`, exposes deterministic gradients, and ends after the supplied points.

- [ ] **Step 1: Write failing state-machine tests**

```python
def test_candidate_switches_once_at_85_percent():
    objective = _FakeObjective(
        progress_points=(0.0, 0.5, 0.84, 0.85, 0.9, 1.0),
        losses=(5.0, 4.0, 3.0, 3.0, 2.5, 2.0),
        feasible=(True, True, True, True, True, True),
    )
    algorithm = SubmissionClockGuardedLBFGS(polish_fraction=0.15)
    algorithm.optimize(objective, random_seed=86, learning_rate=0.2)
    assert objective.events.index("start_logging") < objective.events.index("random_params")
    assert algorithm.switch_fraction >= 0.85
    assert algorithm.lbfgs_eval_count > 0
    assert objective.events.count("lbfgs_init") == 1

def test_infeasible_tail_retains_logged_feasible_incumbent():
    objective = _FakeObjective(
        progress_points=(0.0, 0.84, 0.85, 0.9, 1.0),
        losses=(5.0, 3.0, 3.0, float("nan"), float("nan")),
        feasible=(True, True, True, False, False),
    )
    algorithm = SubmissionClockGuardedLBFGS(polish_fraction=0.15)
    algorithm.optimize(objective, random_seed=86, learning_rate=0.2)
    assert algorithm.pre_switch_best_loss == 3.0
    assert algorithm.lbfgs_new_feasible_best is False
    assert min(loss for loss, ok in objective.logged if ok) == 3.0
```

- [ ] **Step 2: Run the focused test and confirm failure**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_guarded_lbfgs.py`

- [ ] **Step 3: Add frozen constants**

```python
CONTROL = "submission-clock-adam-0.2"
CANDIDATE = "submission-clock-adam-0.2-guarded-lbfgs15"
ARMS = (CONTROL, CANDIDATE)
EXPERIMENT = "EXP-040-submission-clock-guarded-lbfgs15"
POLISH_FRACTION = 0.15
ADAM_LEARNING_RATE = 0.2
SEEDS = (86, 87, 88)
BUDGET_SECONDS = 300
```

- [ ] **Step 4: Implement the minimal shared optimizer**

Use `prepare(objective, unbounded=True, random_seed=random_seed)`, call
`objective.warmup_value_and_grad()`, then `start_logging()`. Generate the seeded
base after logging. Track the best finite-feasible `(loss, params)` during Adam.
For `polish_fraction=0.15`, switch once
`budget_progress_fraction >= 0.85`, initialize `optax.lbfgs()` from retained
parameters, log every main iterate, and preserve earlier Objective history.

- [ ] **Step 5: Run state-machine tests**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_guarded_lbfgs.py`

- [ ] **Step 6: Commit the optimizer unit**

```bash
git add .weco/overnight_a100/exp040_guarded_lbfgs/{exp040_protocol.py,guarded_lbfgs.py,test_guarded_lbfgs.py}
git commit -m "feat(experiment): add guarded L-BFGS optimizer core"
```

### Task 2: Add isolated-arm evidence runner

**Files:**
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/runner.py`
- Test: `.weco/overnight_a100/exp040_guarded_lbfgs/test_runner.py`

**Interfaces:**
- Consumes: `SubmissionClockGuardedLBFGS`, protocol constants, `write_json_atomic`, and W&B helpers.
- Produces: `run(seed: int, seconds: int, arm: str, output_dir: Path) -> dict`.
- Test helper: `successful_evidence()` returns a complete minimal success row;
  `fake_algorithm` populates all optimizer diagnostics without JAX execution.

- [ ] **Step 1: Write failing runner tests**

```python
def test_existing_success_is_returned_without_rerun(tmp_path, monkeypatch):
    output = tmp_path / "seed86" / f"tail-{CONTROL}.json"
    output.parent.mkdir(parents=True)
    expected = successful_evidence()
    output.write_text(json.dumps(expected))
    monkeypatch.setattr(runner, "build_objective", lambda *args: pytest.fail("reran"))
    assert runner.run(86, 300, CONTROL, tmp_path) == expected

def test_raw_json_is_written_before_wandb_failure(tmp_path, monkeypatch):
    monkeypatch.setattr(runner, "SubmissionClockGuardedLBFGS", fake_algorithm)
    monkeypatch.setattr(runner, "log_result", Mock(side_effect=KeyError("history")))
    result = runner.run(86, 300, CONTROL, tmp_path)
    saved = json.loads((tmp_path / "seed86" / f"tail-{CONTROL}.json").read_text())
    assert result["wandb_status"] == "failed"
    assert saved["status"] == "success"
    assert saved["best_feasible_loss"] == result["best_feasible_loss"]
```

- [ ] **Step 2: Run the runner tests and confirm failure**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_runner.py`

- [ ] **Step 3: Implement runner and fingerprint**

Record base hash, loss/feasibility curves, switch diagnostics, duration, throughput, runtime identity, and one composite fingerprint over all frozen EXP-040 sources. Persist with `wandb_status="pending"`, attempt optional export, then atomically persist final tracking status without changing scientific fields.

- [ ] **Step 4: Run runner tests**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_runner.py`

- [ ] **Step 5: Commit the evidence boundary**

```bash
git add .weco/overnight_a100/exp040_guarded_lbfgs/{runner.py,test_runner.py}
git commit -m "feat(experiment): persist EXP-040 arm evidence atomically"
```

### Task 3: Add campaign resume and frozen gate

**Files:**
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/exp040_campaign.py`
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/exp040_summarize.py`
- Test: `.weco/overnight_a100/exp040_guarded_lbfgs/test_exp040_gate.py`

**Interfaces:**
- Produces: `planned_tasks(seeds, output_dir) -> list[tuple[int, str]]`.
- Produces: `evaluate_gate(control: dict[int, dict], candidate: dict[int, dict]) -> dict`.
- Produces: `should_stop_early(control, candidate, planned_seeds) -> bool` after two completed candidate losses.
- Test helper: `make_row(loss, *, polished, base="base", fingerprint="frozen")`
  returns a duration-valid, finite-feasible, clock-valid result row.

- [ ] **Step 1: Write failing gate tests**

```python
def test_gate_requires_two_wins_lower_mean_and_two_polish_improvements():
    control = {86: make_row(3.0, polished=False), 87: make_row(4.0, polished=False), 88: make_row(2.0, polished=False)}
    candidate = {86: make_row(2.5, polished=True), 87: make_row(3.5, polished=True), 88: make_row(2.2, polished=False)}
    report = evaluate_gate(control, candidate)
    assert report["gate"]["candidate_win_count"] == 2
    assert report["gate"]["conditions"]["lbfgs_new_best_on_at_least_two"] is True
    assert report["gate"]["passed"] is True

def test_two_initial_candidate_losses_stop_before_third_seed():
    control = {86: make_row(2.0, polished=False), 87: make_row(2.5, polished=False)}
    candidate = {86: make_row(3.0, polished=False), 87: make_row(3.5, polished=False)}
    assert should_stop_early(control, candidate, (86, 87, 88)) is True
```

- [ ] **Step 2: Run and confirm failure**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_exp040_gate.py`

- [ ] **Step 3: Implement pure gate evaluation and early stop**

Compute losses as finite values or infinity, paired wins, means, and every frozen condition. Write an `early_stop` block when 2/3 wins becomes impossible. Treat malformed evidence as invalid rather than a candidate loss.

- [ ] **Step 4: Implement success-only campaign sequencing**

For each seed, execute control then candidate. After each completed pair, call the early-stop predicate. Existing success JSON is skipped; any existing non-success JSON raises.

- [ ] **Step 5: Run focused tests**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs/test_exp040_gate.py`

- [ ] **Step 6: Commit campaign and gate**

```bash
git add .weco/overnight_a100/exp040_guarded_lbfgs/{exp040_campaign.py,exp040_summarize.py,test_exp040_gate.py}
git commit -m "feat(experiment): add frozen EXP-040 campaign gate"
```

### Task 4: Preregister and verify locally

**Files:**
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/run_exp040.sh`
- Create: `.weco/overnight_a100/exp040_guarded_lbfgs/preregistration_snapshot.md`

- [ ] **Step 1: Add the exact remote entrypoint**

Set output to `results/seeds86_88_seconds300`, preserve managed-W&B/disabled behavior, run the campaign, write either `gate_report.json` or `gate_report_early_stop.json`, and create `campaign_complete.txt` only after a complete three-seed gate.

- [ ] **Step 2: Run all focused tests and static compilation**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp040_guarded_lbfgs`

Run: `.venv/bin/python -m compileall -q .weco/overnight_a100/exp040_guarded_lbfgs`

- [ ] **Step 3: Run a short local smoke**

Run one control and candidate on a reused development seed with a 10--15 second budget. Verify base hashes match, the candidate switches, JSON is atomic, and W&B failure cannot remove evidence. This smoke is non-promotional.

- [ ] **Step 4: Freeze preregistration and source fingerprint**

Record seeds, budgets, order, conditions, early stop, exact file hashes, tests, environment, cost reserve, and balance boundary before any A100 gate arm.

- [ ] **Step 5: Commit the launch package**

```bash
git add .weco/overnight_a100/exp040_guarded_lbfgs
git commit -m "chore(experiment): preregister EXP-040 A100 gate"
```

### Task 5: Launch and monitor EXP-040

- [ ] **Step 1: Recheck live RunPod state and balance**

Use `runpodctl` to verify exact pod `a89l423ohcrkym`, total spend, and projected worst-case EXP-040 reserve. Abort if the projected balance would cross `$4.00`.

- [ ] **Step 2: Synchronize the frozen package**

Transfer only the EXP-040 package and its committed shared harness dependencies to the Learn2Design pod/network volume. Verify remote hashes equal preregistration.

- [ ] **Step 3: Run A100 preflight**

Use a reused development seed and tiny budget. Require a finite feasible incumbent, a real 85% switch, non-empty L-BFGS work, valid duration, and matching remote fingerprint. Preflight is not promotion evidence.

- [ ] **Step 4: Launch exactly once**

Start `run_exp040.sh`, capture PID/log identity, and never restart a successful arm.

- [ ] **Step 5: Monitor and sync incrementally**

After each arm, validate and copy raw JSON locally before interpreting W&B. After each pair, compute the frozen early-stop state. If rejected, stop the branch and idle billing after evidence is local; if passed, stop and preregister EXP-041 separately.

### Task 6: Run concurrent offline audit

**Files:**
- Create: `.weco/overnight_a100/analysis/exp040_concurrent_audit.py`
- Create: `.weco/overnight_a100/analysis/2026-08-16-exp040-concurrent-audit.md`

- [ ] **Step 1: Test deterministic extraction on fixture records**

Verify the audit groups historical Adam learning rates, computes checkpoint-to-final gain, labels evidence horizons, and never treats adaptive cross-experiment means as paired claims.

- [ ] **Step 2: Generate LR and late-gain tables**

Aggregate `0.03`, `0.05`, `0.1`, and `0.2` evidence by horizon and seed; quantify improvement after 75%/85% where checkpoint data exists and explicitly report missing diagnostics.

- [ ] **Step 3: Rank research candidates**

Score each named candidate on novelty relative to failed branches, submission-clock validity, offline falsifiability, implementation risk, projected clock tax, and plausible upside. Preserve counterarguments and rejected-family boundaries.

- [ ] **Step 4: Diagnose optional W&B `KeyError` separately**

Reproduce with a synthetic result/history payload and the authenticated managed key without displaying it. Fix only the exporter path, run focused tests, and backfill only runs whose authoritative JSON already exists.

- [ ] **Step 5: Publish derived analysis locally**

Write the audit Markdown and update the experiment graph only from authoritative artifacts. Do not change EXP-040 or authorize EXP-041.
