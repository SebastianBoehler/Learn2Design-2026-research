# UIFO 10x Exact Simulator — Phase 1: Protocol, patterns, fixtures

**Parent plan:** [2026-08-25-uifo-10x-exact-simulator.md](2026-08-25-uifo-10x-exact-simulator.md)

### Task 1: Freeze the parity and performance protocol

**Files:**
- Create: `lab/simulator_fast/__init__.py`
- Create: `lab/simulator_fast/protocol.py`
- Create: `lab/simulator_fast/parity.py`
- Create: `lab/tests/test_simulator_fast_protocol.py`
- Create: `lab/tests/test_simulator_fast_parity.py`

**Interfaces:**
- Produces: `Thresholds`, `PointIdentity`, `Observation`, `ParityResult`, `compare_observations(reference, candidate, thresholds)`, `compare_ranking(reference_losses, candidate_losses, thresholds)`.
- Consumes: only NumPy arrays and JSON-safe identifiers.

`Observation.from_value_grad_aux(((loss, aux), gradient))` is the single adapter
from JAX `value_and_grad(..., has_aux=True)` output. It validates the tuple
shape, requires `aux["is_feasible"]`, and converts every leaf to a host NumPy
value before comparison.

- [ ] **Step 1: Write the failing protocol test**

```python
from lab.simulator_fast.protocol import (
    DEVELOPMENT_TOPOLOGY_SEEDS,
    TRANSFER_TOPOLOGY_SEEDS,
    THRESHOLDS,
)


def test_protocol_freezes_disjoint_development_and_transfer_seeds() -> None:
    assert DEVELOPMENT_TOPOLOGY_SEEDS == (42, 180, 181)
    assert TRANSFER_TOPOLOGY_SEEDS == tuple(range(201, 211))
    assert set(DEVELOPMENT_TOPOLOGY_SEEDS).isdisjoint(TRANSFER_TOPOLOGY_SEEDS)
    assert THRESHOLDS.loss_rtol == 1e-8
    assert THRESHOLDS.loss_atol == 1e-9
    assert THRESHOLDS.gradient_relative_norm_max == 1e-7
    assert THRESHOLDS.gradient_cosine_min == 1.0 - 1e-8
```

- [ ] **Step 2: Run it and confirm the missing-module failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_protocol.py`

Expected: FAIL with `ModuleNotFoundError: No module named 'lab.simulator_fast'`.

- [ ] **Step 3: Implement the immutable protocol values**

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class Thresholds:
    loss_rtol: float = 1e-8
    loss_atol: float = 1e-9
    gradient_relative_norm_max: float = 1e-7
    gradient_cosine_min: float = 1.0 - 1e-8
    geometric_speedup_min: float = 10.0
    per_topology_speedup_min: float = 8.0


THRESHOLDS = Thresholds()
DEVELOPMENT_TOPOLOGY_SEEDS = (42, 180, 181)
TRANSFER_TOPOLOGY_SEEDS = tuple(range(201, 211))
REFERENCE_VERSIONS = {
    "jax": "0.9.0.1",
    "jaxlib": "0.9.0.1",
    "dfbench": "0.3.3",
    "differometor": "0.0.5",
}
```

- [ ] **Step 4: Write failing parity tests at the approved public seam**

```python
import numpy as np

from lab.simulator_fast.parity import Observation, compare_observations
from lab.simulator_fast.protocol import THRESHOLDS


def _observation(*, feasible: bool, gradient: np.ndarray) -> Observation:
    return Observation(
        loss=1.25,
        aux={"sensitivity_loss": np.array(1.0), "penalty": np.array(0.25)},
        feasible=feasible,
        gradient=gradient,
    )


def test_parity_rejects_a_feasibility_flip() -> None:
    reference = _observation(feasible=True, gradient=np.array([1.0, 2.0]))
    candidate = _observation(feasible=False, gradient=np.array([1.0, 2.0]))
    result = compare_observations(reference, candidate, THRESHOLDS)
    assert result.passed is False
    assert result.feasibility_equal is False


def test_parity_rejects_a_gradient_direction_change() -> None:
    reference = _observation(feasible=True, gradient=np.array([1.0, 0.0]))
    candidate = _observation(feasible=True, gradient=np.array([0.0, 1.0]))
    result = compare_observations(reference, candidate, THRESHOLDS)
    assert result.passed is False
    assert result.gradient_cosine == 0.0
```

- [ ] **Step 5: Run the parity tests and confirm the undefined-interface failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_parity.py`

Expected: FAIL because `Observation` and `compare_observations` do not exist.

- [ ] **Step 6: Implement `Observation`, `ParityResult`, finite checks, loss/aux comparison, gradient norm error, cosine, and ranking comparison**

Use NumPy only. Reject missing aux keys, shape differences, non-finite values, feasibility differences, tolerance violations, or zero-norm gradient ambiguity. Return all component metrics in a frozen JSON-safe dataclass; never return only a Boolean.

- [ ] **Step 7: Run focused tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_protocol.py lab/tests/test_simulator_fast_parity.py`

Expected: PASS.

- [ ] **Step 8: Commit the protocol slice**

```bash
git add lab/simulator_fast/__init__.py lab/simulator_fast/protocol.py lab/simulator_fast/parity.py lab/tests/test_simulator_fast_protocol.py lab/tests/test_simulator_fast_parity.py
git commit -m "feat(simulator-fast): freeze parity protocol"
```

### Task 2: Add immutable sparse patterns and direct value assembly

**Files:**
- Create: `lab/simulator_fast/pattern.py`
- Create: `lab/simulator_fast/assembly.py`
- Create: `lab/tests/test_simulator_fast_pattern.py`

**Interfaces:**
- Produces: `SparsePattern.from_coordinates(size, rows, columns, family, batch_size)`, `SparsePattern.gather(dense)`, `SparsePattern.gather_batch(dense)`, `SparsePattern.reconstruct(values)`, `SparsePattern.reconstruct_batch(values)`, `SparsePattern.reconstruct_jax(values)`, `assemble_values(base_values, update_positions, update_values)`.
- Consumes: NumPy integer coordinates and JAX/NumPy numerical arrays.

- [ ] **Step 1: Write failing structural identity tests**

```python
import numpy as np
import pytest

from lab.simulator_fast.pattern import SparsePattern


def test_pattern_round_trips_independent_dense_literal() -> None:
    dense = np.array([[2 + 0j, 0, 1j], [0, 3 + 0j, 0], [4 + 0j, 0, 5 + 0j]])
    rows, columns = np.nonzero(dense)
    pattern = SparsePattern.from_coordinates(3, rows, columns, "synthetic", 1)
    np.testing.assert_array_equal(pattern.reconstruct(pattern.gather(dense)), dense)


def test_pattern_rejects_duplicate_coordinates() -> None:
    with pytest.raises(ValueError, match="duplicate"):
        SparsePattern.from_coordinates(2, [0, 0], [1, 1], "synthetic", 1)
```

- [ ] **Step 2: Run and confirm failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_pattern.py`

Expected: FAIL because `SparsePattern` is undefined.

- [ ] **Step 3: Implement sorted CSR construction and structural hashing**

`SparsePattern` stores read-only `int32` row offsets and column indices, matrix size, family, and batch size. Its SHA-256 covers a canonical JSON header plus raw array bytes. Validation requires square positive dimensions, monotonic row offsets, in-range sorted columns, no duplicates, and `row_offsets[-1] == len(column_indices)`.

- [ ] **Step 4: Add a failing direct-update test**

```python
import jax.numpy as jnp

from lab.simulator_fast.assembly import assemble_values


def test_assemble_values_updates_only_declared_csr_slots() -> None:
    base = jnp.array([2 + 0j, 1j, 3 + 0j, 4 + 0j, 5 + 0j])
    actual = assemble_values(base, jnp.array([1, 3]), jnp.array([7j, 9 + 0j]))
    expected = jnp.array([2 + 0j, 7j, 3 + 0j, 9 + 0j, 5 + 0j])
    np.testing.assert_array_equal(np.asarray(actual), np.asarray(expected))
```

- [ ] **Step 5: Implement `assemble_values` with one checked indexed update**

Reject duplicate or out-of-range update positions when the immutable assembly plan is built. The JIT-time function accepts the already-validated positions and performs only `base_values.at[positions].set(update_values)`.

- [ ] **Step 6: Run pattern and assembly tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_pattern.py`

Expected: PASS.

- [ ] **Step 7: Commit the pattern slice**

```bash
git add lab/simulator_fast/pattern.py lab/simulator_fast/assembly.py lab/tests/test_simulator_fast_pattern.py
git commit -m "feat(simulator-fast): model fixed CSR patterns"
```

### Task 3: Freeze independent development oracle fixtures

**Files:**
- Create: `lab/simulator_fast/fixtures.py`
- Create: `lab/simulator_fast/freeze_reference.py`
- Create: `lab/simulator_fast/fixtures/development_manifest.json`
- Create: `lab/simulator_fast/fixtures/development_observations.npz`
- Create: `lab/tests/test_simulator_fast_fixture.py`

**Interfaces:**
- Produces: `FrozenObservation(point_id, params, loss, aux, feasible, gradient)`, `FixtureBundle.load(manifest_path)`, `FixtureBundle.observation(point_id) -> FrozenObservation`, `FixtureBundle.require_identity()`, CLI `python -m lab.simulator_fast.freeze_reference`.
- Consumes: untouched `UIFOProblem.objective_function_aux`, `jax.value_and_grad`, protocol development seeds, deterministic point IDs.

- [ ] **Step 1: Write the failing known-reference test**

```python
from pathlib import Path

from lab.simulator_fast.fixtures import FixtureBundle


ROOT = Path(__file__).resolve().parents[2]


def test_seed42_midpoint_fixture_matches_frozen_reference_loss() -> None:
    bundle = FixtureBundle.load(
        ROOT / "lab/simulator_fast/fixtures/development_manifest.json"
    )
    row = bundle.observation("topology42-midpoint")
    assert row.loss == 6.842002820160257
    assert row.params.shape == (187,)
    bundle.require_identity()
```

- [ ] **Step 2: Run and confirm the missing fixture failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_fixture.py`

Expected: FAIL because the loader and manifest do not exist.

- [ ] **Step 3: Implement atomic fixture writing and strict loading**

The manifest records schema, seed, point ID, parameter SHA-256, observation-array member names, reference package versions, reference source-file SHA-256, and NPZ SHA-256. Loading rejects unknown schemas, missing members, hash mismatches, duplicate point IDs, non-finite values, or version drift.

- [ ] **Step 4: Implement the reference freezer for seeds 42, 180, and 181**

For each topology, freeze the bounded midpoint, two deterministic bounded random points using point seeds 1001 and 1002, and the first 32 reference Adam-0.2 checkpoints using optimizer seed 10201. Call only the untouched reference objective. Write the NPZ first to a temporary path, hash it, write the manifest temporarily, fsync both, and atomically replace both outputs.

- [ ] **Step 5: Generate fixtures and inspect source identity**

Run: `.venv/bin/python -m lab.simulator_fast.freeze_reference --output-dir lab/simulator_fast/fixtures`

Expected: exactly one manifest and one NPZ; seed 42 midpoint loss equals `6.842002820160257`; every frozen array is finite.

- [ ] **Step 6: Run the fixture test**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_fixture.py`

Expected: PASS.

- [ ] **Step 7: Commit the oracle slice**

```bash
git add lab/simulator_fast/fixtures.py lab/simulator_fast/freeze_reference.py lab/simulator_fast/fixtures/development_manifest.json lab/simulator_fast/fixtures/development_observations.npz lab/tests/test_simulator_fast_fixture.py
git commit -m "test(simulator-fast): freeze dense oracle fixtures"
```
