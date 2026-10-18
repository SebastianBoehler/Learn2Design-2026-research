# Balanced Reset and Multistart Campaign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build, validate, and run the frozen EXP-041 strict-clock reset and EXP-042 progressive-multistart campaign without exceeding its approximately $12 spend cap.

**Architecture:** One local campaign package owns frozen constants, two optimizer implementations, an arm runner, paired gates, and a sequential resume-safe launcher. Both candidates reuse the proven EXP-040 persistence/provenance pattern, generate target-dependent state only after `objective.start_logging()`, and write raw JSON before optional W&B export.

**Tech Stack:** Python 3.12, JAX, Optax, dfbench `Objective`, pytest, Bash, RunPod A100 SXM, W&B optional mirror.

## Global Constraints

- Preserve the hard `$4.00` balance floor and approximately `$12` campaign cap.
- Never touch `latenttrace`, upload to Codabench, or alter submission 42.
- Raw JSON is authoritative; W&B failure must not invalidate scientific evidence.
- All topology access, random bases, optimizer state, selection, and resets occur after `objective.start_logging()`.
- Control and candidate primary-base hashes match within each pair.
- Skip successful/active arms; never restart them.
- Keep every implementation file below 300 lines.
- `.weco/` is intentionally locally excluded from Git. Freeze its exact sources with SHA-256 fingerprints and commit only the tracked plan/spec documents, matching prior campaign practice.

---

### Task 1: Frozen protocol and shared optimizer primitives

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/protocol.py`
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/optimizer_common.py`
- Test: `.weco/overnight_a100/exp041_042_balanced_campaign/test_protocol.py`

**Interfaces:**
- Produces: `Stage(method: str, seeds: tuple[int, ...], seconds: int)`, `STAGES`, `LaneState`, `make_adam(params, learning_rate)`, `record_observation(lane, loss, feasible)`, and `run_until(objective, lane, optimizer, cutoff)`.
- Consumes: frozen design values from `docs/history/agent-plans/specs/2026-08-16-balanced-reset-multistart-campaign-design.md`.

- [ ] **Step 1: Write the failing protocol test**

```python
def test_frozen_stage_sequence():
    assert STAGES["exp041-screen"].seeds == (89, 90, 91)
    assert STAGES["exp042-screen"].seeds == (92, 93, 94)
    assert STAGES["exp041-screen"].seconds == 300
    assert STAGES["exp041-confirm"].seeds == (95, 96, 97)
    assert STAGES["exp042-confirm"].seeds == (98, 99, 100)
    assert FINAL_SEEDS == (101, 102, 103)
```

- [ ] **Step 2: Run the test and verify the missing-module failure**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_protocol.py`

Expected: FAIL because `protocol` does not exist.

- [ ] **Step 3: Implement immutable protocol constants and shared lane bookkeeping**

Use a frozen dataclass for `Stage`. Define candidate names, 0.2 learning rate, reset fractions `(0.20, 0.60)`, multistart allocations `(0.08, 0.13, 0.50)`, W&B tags, and the exact stage seeds/budgets. `LaneState.selection_key` must prefer finite feasible loss, then feasible fraction, then deterministic lane index.

- [ ] **Step 4: Run focused tests and compile the package**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_protocol.py && .venv/bin/python -m compileall -q .weco/overnight_a100/exp041_042_balanced_campaign`

Expected: PASS.

- [ ] **Step 5: Record the local checkpoint**

Append the exact test command and source SHA-256 values to `execution_journal.md`; do not force-add `.weco` to Git.

### Task 2: Strict-clock reset optimizer

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/reset_optimizer.py`
- Test: `.weco/overnight_a100/exp041_042_balanced_campaign/test_reset_optimizer.py`

**Interfaces:**
- Consumes: `make_adam`, `record_observation`, and protocol reset fractions.
- Produces: `SubmissionClockResetAdam.optimize(objective, random_seed, learning_rate=0.2)` and diagnostics `base_params`, `reset_events`, `post_second_reset_new_best`, `target_processing_inside_scored_clock`.

- [ ] **Step 1: Write a fake-clock failing test**

```python
def test_reset_clock_order_and_events():
    objective = FakeObjective(max_time=100, step_seconds=10)
    algorithm = SubmissionClockResetAdam()
    algorithm.optimize(objective, random_seed=89)
    assert objective.events.index("start_logging") < objective.events.index("random_params")
    assert objective.events.index("start_logging") < objective.events.index("optimizer_init")
    assert [round(event["fraction"], 2) for event in algorithm.reset_events] == [0.20, 0.60]
```

Also test that the first reset restores the prefix incumbent, the second retains current parameters, infeasible points never replace the incumbent, and only post-60% finite feasible improvement sets `post_second_reset_new_best=True`.

- [ ] **Step 2: Verify the tests fail before implementation**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_reset_optimizer.py`

Expected: FAIL because `SubmissionClockResetAdam` is undefined.

- [ ] **Step 3: Implement the minimal reset state machine**

Call `prepare(..., unbounded=True)`, target-independent warmup, then `start_logging()`. Generate the base and initialize Adam after logging. Trigger each reset once using `objective.time_elapsed / objective.max_time`; retain a separately copied feasible incumbent so restoring cannot alias mutable parameters.

- [ ] **Step 4: Run reset tests and source-order regression**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_reset_optimizer.py`

Expected: PASS with both branches and clock order exercised.

- [ ] **Step 5: Journal the checkpoint and fingerprint**

Record test output and SHA-256 for `reset_optimizer.py` and its test.

### Task 3: Progressive-multistart optimizer

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/multistart_optimizer.py`
- Test: `.weco/overnight_a100/exp041_042_balanced_campaign/test_multistart_optimizer.py`

**Interfaces:**
- Consumes: `LaneState`, `make_adam`, `run_until`, and allocations from `protocol.py`.
- Produces: `SubmissionClockProgressiveMultistart.optimize(...)`, `base_params`, `first_survivors`, `selected_lane`, `lane_summaries`, and `target_processing_inside_scored_clock`.

- [ ] **Step 1: Write deterministic successive-allocation tests**

```python
def test_three_lanes_are_generated_after_clock_and_allocated_8_13_50():
    objective = FakeObjective(max_time=100, step_seconds=1)
    algorithm = SubmissionClockProgressiveMultistart()
    algorithm.optimize(objective, random_seed=92)
    assert len(algorithm.base_params) == 3
    assert objective.events.index("start_logging") < objective.events.index("random_params")
    assert algorithm.allocation_cutoffs == (8.0, 16.0, 24.0, 37.0, 50.0, 100.0)
```

Add tests proving that any feasible lane beats an infeasible lane, feasibility fraction breaks equal-loss ties, lane index is the final deterministic tie-break, two survivors receive the second allocation, and the returned incumbent is the best feasible point across every lane.

- [ ] **Step 2: Verify the tests fail before implementation**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_multistart_optimizer.py`

Expected: FAIL because the multistart class is missing.

- [ ] **Step 3: Implement progressive allocation without dynamic gate logic**

Generate keys `seed*1000 + lane_index`. Run lanes sequentially to cumulative cutoffs 8%, 16%, and 24%; rank and retain two. Refine those lanes to 37% and 50%; select one and run it to budget exhaustion. Preserve all lane incumbents for final return and diagnostics.

- [ ] **Step 4: Run multistart tests**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_multistart_optimizer.py`

Expected: PASS.

- [ ] **Step 5: Journal the checkpoint and fingerprint**

Record exact tests and hashes without adding ignored campaign sources to Git.

### Task 4: Atomic arm runner and provenance

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/runner.py`
- Test: `.weco/overnight_a100/exp041_042_balanced_campaign/test_runner.py`

**Interfaces:**
- Consumes: the two optimizer classes and existing `followup_core`, `provenance`, `runtime_metrics`, `run_optimizer`, and `wandb_logging` helpers.
- Produces: `run(seed: int, seconds: int, arm: str, output_dir: Path) -> dict`.

- [ ] **Step 1: Write failing persistence and resume tests**

Test that a successful JSON is returned without rerunning, non-success JSON raises, raw JSON with `wandb_status="pending"` is written before `log_result`, and every result includes paired-base hash, loss/feasibility curve, scored duration, mechanism fields, runtime provenance, and a composite campaign fingerprint.

- [ ] **Step 2: Verify the tests fail**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_runner.py`

Expected: FAIL because `runner.run` is missing.

- [ ] **Step 3: Implement the runner by narrowing the EXP-040 pattern**

Support only `submission-clock-adam-0.2`, `submission-clock-reset20-reset60-adam-0.2`, and `submission-clock-progressive-multistart-adam-0.2`. Use a control implementation that generates the same primary base inside the clock. Catch only optional W&B export exceptions; scientific execution failures propagate.

- [ ] **Step 4: Run runner tests and compile all sources**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign/test_runner.py && .venv/bin/python -m compileall -q .weco/overnight_a100/exp041_042_balanced_campaign`

Expected: PASS.

- [ ] **Step 5: Freeze the composite source fingerprint**

Write the fingerprint and file list into `preregistration_snapshot.md` before any A100 seed is evaluated.

### Task 5: Paired gates, early stop, and conditional campaign

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/summarize.py`
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/campaign.py`
- Test: `.weco/overnight_a100/exp041_042_balanced_campaign/test_gates.py`

**Interfaces:**
- Produces: `evaluate_gate(method, control, candidate) -> dict`, `planned_tasks(stage, output_dir)`, `should_stop_early(...)`, and `next_stage(completed_reports, live_budget) -> Stage | None`.

- [ ] **Step 1: Write failing gate tests for both mechanisms**

Construct synthetic three-seed rows. Assert a reset gate passes only with 2/3 wins, lower mean, two post-60% new bests, matching bases, one fingerprint, valid durations, and clock compliance. Assert multistart additionally requires a non-primary first survivor on two seeds and a non-primary returned winner on a winning seed. Test mathematical early stop after two losses.

- [ ] **Step 2: Write failing promotion tests**

Assert failed screens return no stage; one passing screen returns its 20-minute confirmation; both passing confirmations choose the more negative predeclared normalized paired effect for final 20-minute seeds 101-103; exactly one passing confirmation selects a 30-minute final stage.

- [ ] **Step 3: Implement pure gate and scheduling functions**

Do not read W&B or logs. Load only complete raw JSON pairs, reject partial/mismatched evidence, and atomically write `gate_report.json` or `gate_report_early_stop.json`.

- [ ] **Step 4: Run all local tests**

Run: `.venv/bin/pytest -q .weco/overnight_a100/exp041_042_balanced_campaign`

Expected: all focused tests PASS.

- [ ] **Step 5: Complete preregistration and independent self-review**

Record tests, source hashes, exact gate JSON schema, cost envelope, and seed-attainability audit in `preregistration_snapshot.md`. Search for stale seeds, placeholder markers, pre-clock target access, mutable thresholds, and files over 300 lines; fix before paid work.

### Task 6: RunPod smoke, screens, promotions, and closure

**Files:**
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/run_stage.sh`
- Create: `.weco/overnight_a100/exp041_042_balanced_campaign/execution_journal.md`
- Create per stage: `.weco/overnight_a100/exp041_042_balanced_campaign/results/<stage>/gate_report.json`

**Interfaces:**
- Consumes: frozen sources and live `runpodctl` balance/pod state.
- Produces: authoritative raw JSON, reports, W&B identities when available, retrospectives, and a stopped Learn2Design pod.

- [ ] **Step 1: Validate shell and remote package before billing**

Run: `bash -n .weco/overnight_a100/exp041_042_balanced_campaign/run_stage.sh` and repeat the complete pytest/compile suite on the remote package. Verify local and remote composite fingerprints match.

- [ ] **Step 2: Start exactly one Learn2Design A100 pod and run a separate short mechanism smoke**

Discover its current SSH endpoint with `runpodctl`. The smoke must exercise both resets and all three multistart lanes, produce finite feasible output, and write outside campaign result directories. Stop on clock-order, fingerprint, feasibility, or persistence failure.

- [ ] **Step 3: Recheck balance and launch Stage 1 sequentially**

Require projected completion to remain under the `$12` cap and above `$4`. Run EXP-041 seeds 89-91 and EXP-042 seeds 92-94, control then candidate per seed. Sync every completed JSON immediately and never restart successful/active arms.

- [ ] **Step 4: Evaluate frozen reports and conditionally promote**

Launch only stages selected by `next_stage`. Before each promotion, use current balance and observed arm overhead to project the entire stage. Do not change code, seeds, duration, allocation, or gates after Stage 1 starts.

- [ ] **Step 5: Close the campaign safely**

Sync all raw artifacts, reports, logs, W&B identities, journals, and retrospectives locally. Stop the exact Learn2Design pod after verifying no evidence is remote-only; confirm zero active Learn2Design compute and journal final balance. Never touch any other pod.
