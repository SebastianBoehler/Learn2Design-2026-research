# Active Trajectory Expansion Phase 1 Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build and locally verify the reusable controller core plus frozen EXP-068/069 package needed to collect the first 20 topology-disjoint action-viability groups on an explicitly approved GPU pod.

**Architecture:** `lab/active_trajectory/` owns reusable causal features, action grammar, checkpointing, model, and Adam execution. `lab/experiments/exp068/` freezes the zero-evaluation compatibility preflight; `lab/experiments/exp069/` owns the 20-topology shared-prefix campaign, raw validation, gate reconstruction, and exact-pod orchestration. Later EXP-070 code consumes only the frozen EXP-069 gate and is outside this phase.

**Tech Stack:** Python 3.12, JAX, Optax, NumPy, dfbench 0.3.3+, pytest, JSON/NPY atomic persistence

**Spec:** `docs/superpowers/specs/2026-08-27-active-trajectory-expansion-design.md`

## Global Constraints

- Keep each new source file below 300 lines and add behavior through `lab/tests/`.
- Keep reusable code in `lab/`, mutable results in `run_data/`, and `.weco/` read-only.
- Use only documented public context before `objective.start_logging()`.
- Preserve one global best finite feasible archive; failure falls back to archive20/archive60.
- Keep topology seed and optimizer seed separate and persist source, base, and fork hashes.
- Do not touch Codabench, W&B, latenttrace, or any cloud resource outside exact approved pod IDs/names.
- Do not launch until focused tests, `make audit`, source freeze, compatibility preflight, and launch manifest validation pass.

---

### Task 1: Frozen action grammar and causal state schema

**Files:**
- Create: `lab/active_trajectory/__init__.py`
- Create: `lab/active_trajectory/protocol.py`
- Create: `lab/active_trajectory/features.py`
- Test: `lab/tests/test_active_trajectory_protocol.py`

**Interfaces:**
- Produces: `ActionToken(action: str, micro_windows: int)`, `Trajectory(tokens: tuple[ActionToken, ...])`, `validate_trajectory(trajectory, remaining_micro_windows)`, and `build_causal_features(snapshot) -> np.ndarray`.
- Consumes: no new project interfaces.

- [ ] **Step 1: Write failing grammar and causality tests**

```python
def test_trajectory_rejects_more_than_three_tokens() -> None:
    tokens = tuple(ActionToken(CONTINUE, 1) for _ in range(4))
    with pytest.raises(ValueError, match="one to three"):
        validate_trajectory(Trajectory(tokens), remaining_micro_windows=8)

def test_features_reject_boolean_numeric_values() -> None:
    snapshot = valid_snapshot() | {"gradient_norm": True}
    with pytest.raises(ValueError, match="gradient_norm"):
        build_causal_features(snapshot)
```

- [ ] **Step 2: Run the focused test and confirm import failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_protocol.py`
Expected: FAIL because `lab.active_trajectory` does not exist.

- [ ] **Step 3: Implement immutable tokens, exact actions/durations, and ordered finite feature encoding**

```python
ACTIONS = (CONTINUE, RESET_CURRENT, ARCHIVE_RESET, ROLE_PRIOR_RESCUE)
DURATIONS = (1, 2, 4)
MAX_TOKENS = 3

def validate_trajectory(value: Trajectory, remaining_micro_windows: int) -> None:
    if not 1 <= len(value.tokens) <= MAX_TOKENS:
        raise ValueError("trajectory must contain one to three tokens")
    if sum(token.micro_windows for token in value.tokens) > remaining_micro_windows:
        raise ValueError("trajectory exceeds remaining exploration window")
```

- [ ] **Step 4: Run the focused test**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_protocol.py`
Expected: PASS.

- [ ] **Step 5: Commit the schema checkpoint**

```bash
git add lab/active_trajectory lab/tests/test_active_trajectory_protocol.py
git commit -m "feat(meta): add causal trajectory protocol"
```

### Task 2: Deterministic generator, ensemble, and weight identity

**Files:**
- Create: `lab/active_trajectory/model.py`
- Create: `lab/active_trajectory/weights.py`
- Test: `lab/tests/test_active_trajectory_model.py`

**Interfaces:**
- Consumes: `Trajectory`, action/duration constants, and the fixed feature vector from Task 1.
- Produces: `init_model(key, feature_dim)`, `sample_trajectories(params, features, key, count=32)`, `predict_outcomes(params, features, trajectories)`, `online_update(params, batch)`, `save_weights(path, params, metadata)`, and `load_weights(path, expected_sha256)`.

- [ ] **Step 1: Write failing determinism, 32-sample, bounded-update, and tamper tests**

```python
def test_sampling_is_deterministic_and_grammar_valid() -> None:
    params = init_model(jax.random.PRNGKey(1), FEATURE_DIM)
    first = sample_trajectories(params, FEATURES, jax.random.PRNGKey(2))
    second = sample_trajectories(params, FEATURES, jax.random.PRNGKey(2))
    assert first == second and len(first) == 32
    for trajectory in first:
        validate_trajectory(trajectory, remaining_micro_windows=8)

def test_weight_loader_rejects_tampering(tmp_path: Path) -> None:
    digest = save_weights(tmp_path / "weights.npz", PARAMS, METADATA)
    (tmp_path / "weights.npz").write_bytes(b"changed")
    with pytest.raises(ValueError, match="SHA-256"):
        load_weights(tmp_path / "weights.npz", digest)
```

- [ ] **Step 2: Run and confirm the missing-module failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_model.py`
Expected: FAIL because model and weight modules do not exist.

- [ ] **Step 3: Implement pure-JAX encoders, autoregressive sampling, five outcome heads, one clipped `1e-4` update, and canonical NPZ identity**

```python
def online_update(params, batch):
    loss, grads = jax.value_and_grad(training_loss)(params, batch)
    norm = optax.global_norm(grads)
    scale = jnp.minimum(1.0, 1.0 / jnp.maximum(norm, 1e-12))
    return jax.tree.map(lambda p, g: p - 1e-4 * scale * g, params, grads), loss
```

- [ ] **Step 4: Run model tests twice to verify determinism**

Run: `for i in 1 2; do PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_model.py || exit 1; done`
Expected: PASS twice with identical generated-token assertions.

- [ ] **Step 5: Commit the model checkpoint**

```bash
git add lab/active_trajectory/model.py lab/active_trajectory/weights.py lab/tests/test_active_trajectory_model.py
git commit -m "feat(meta): add deterministic trajectory generator"
```

### Task 3: Archive-safe runtime and replayable checkpoints

**Files:**
- Create: `lab/active_trajectory/checkpoint.py`
- Create: `lab/active_trajectory/runtime.py`
- Test: `lab/tests/test_active_trajectory_runtime.py`

**Interfaces:**
- Consumes: action grammar from Task 1 and model callables from Task 2.
- Produces: `RuntimeCheckpoint`, `save_checkpoint`, `load_checkpoint`, `run_prefix`, `run_action_window`, and `run_archive_refinement`.

- [ ] **Step 1: Write failing tests for action semantics, archive preservation, replay hashes, 40/60 bounds, and fail-closed fallback**

```python
def test_invalid_model_output_returns_to_archive_refinement() -> None:
    result = run_action_window(fake_objective(), FORK, model=NanModel())
    assert result.fallback_reason == "non-finite model output"
    assert result.archive_loss <= FORK.archive_loss
    assert result.exploration_fraction <= 0.40

def test_checkpoint_tamper_is_rejected(tmp_path: Path) -> None:
    save_checkpoint(tmp_path, FORK)
    (tmp_path / "params.npy").write_bytes(b"tampered")
    with pytest.raises(ValueError, match="checkpoint mismatch"):
        load_checkpoint(tmp_path, optimizer_template())
```

- [ ] **Step 2: Run and confirm missing runtime failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_runtime.py`
Expected: FAIL because runtime modules do not exist.

- [ ] **Step 3: Implement strict-clock Adam 0.2 loops, four action transitions, global archive updates, atomic arrays/manifests, three-strike futility, and 5% overhead fallback**

```python
if consecutive_improvements_below_001 >= 3:
    return ActionWindowResult(..., fallback_reason="three-strike futility")
if model_seconds / objective.time_elapsed >= 0.05:
    return ActionWindowResult(..., fallback_reason="model overhead limit")
```

- [ ] **Step 4: Run runtime plus existing EXP-055 tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_runtime.py lab/tests/test_exp055.py`
Expected: PASS; historical EXP-055 behavior remains unchanged.

- [ ] **Step 5: Commit the runtime checkpoint**

```bash
git add lab/active_trajectory/checkpoint.py lab/active_trajectory/runtime.py lab/tests/test_active_trajectory_runtime.py
git commit -m "feat(meta): add archive-safe trajectory runtime"
```

### Task 4: EXP-068 zero-evaluation preflight

**Files:**
- Create: `lab/experiments/exp068/__init__.py`
- Create: `lab/experiments/exp068/protocol.py`
- Create: `lab/experiments/exp068/preflight.py`
- Test: `lab/tests/test_exp068.py`
- Create at freeze: `run_data/exp068_active_trajectory_preflight/preregistration.json`

**Interfaces:**
- Consumes: all Task 1-3 public interfaces.
- Produces: `build_preregistration(source_sha256, weight_sha256)`, `run_preflight(output)`, and a validated zero-Objective-evaluation JSON artifact.

- [ ] **Step 1: Write failing preregistration and zero-evaluation tests**

```python
def test_preflight_has_zero_objective_evaluations(tmp_path: Path) -> None:
    row = run_preflight(tmp_path / "probe.json")
    assert row["objective_evaluations"] == 0
    assert row["topology_seeds"] == list(range(178, 198))
    assert row["optimizer_seed"] == 69101
```

- [ ] **Step 2: Run and confirm missing EXP-068 failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_exp068.py`
Expected: FAIL because `lab.experiments.exp068` does not exist.

- [ ] **Step 3: Implement deterministic preregistration and synthetic model/checkpoint compatibility probe**

```python
payload = {
    "experiment": "EXP-068-active-trajectory-preflight",
    "objective_evaluations": 0,
    "topology_seeds": list(range(178, 198)),
    "optimizer_seed": 69101,
    "schedule": {"prefix": 0.20, "explore": 0.40, "refine": 0.40},
}
```

- [ ] **Step 4: Run EXP-068 and active-trajectory tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_active_trajectory_*.py lab/tests/test_exp068.py`
Expected: PASS and canonical JSON is stable across two builds.

- [ ] **Step 5: Commit the preflight checkpoint**

```bash
git add lab/experiments/exp068 lab/tests/test_exp068.py run_data/exp068_active_trajectory_preflight/preregistration.json
git commit -m "feat(meta): freeze EXP-068 trajectory preflight"
```

## Self-review result

- Tasks 1-3 cover reusable schema, model, runtime, archive safety, and failure fallback.
- Task 4 covers the zero-evaluation EXP-068 compatibility contract.
- EXP-069 execution follows in `2026-08-27-exp069-action-viability.md`.
- Interface names are consistent across tasks and the plan contains no placeholder implementation steps.
