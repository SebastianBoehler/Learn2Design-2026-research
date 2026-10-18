# UIFO 10x Exact Simulator — Phase 3: Simulator parity and benchmark gates

**Parent plan:** [2026-08-25-uifo-10x-exact-simulator.md](2026-08-25-uifo-10x-exact-simulator.md)

### Task 7: Integrate sparse solves into an exact fast UIFO problem

**Files:**
- Create: `lab/simulator_fast/simulation.py`
- Create: `lab/simulator_fast/problem.py`
- Create: `lab/tests/test_simulator_fast_problem.py`

**Interfaces:**
- Produces: `simulate_fast(**simulation_arrays)`, `FastUIFOProblem(topology_seed=...)`.
- Consumes: `PreparedFastSimulation`, `sparse_solve`, and unchanged dfbench sensitivity, power, penalty, and feasibility functions.

- [ ] **Step 1: Write a failing end-to-end development parity test**

```python
import jax
import numpy as np
import pytest
from dfbench.problems import UIFOProblem

from lab.simulator_fast.parity import Observation, compare_observations
from lab.simulator_fast.problem import FastUIFOProblem
from lab.simulator_fast.protocol import THRESHOLDS


@pytest.mark.skipif(jax.default_backend() != "gpu", reason="CUDA test")
@pytest.mark.parametrize("topology_seed", [42, 180, 181])
def test_fast_problem_matches_reference_midpoint(topology_seed: int) -> None:
    reference = UIFOProblem(topology_seed=topology_seed)
    candidate = FastUIFOProblem(topology_seed=topology_seed)
    bounds = np.asarray(reference.bounds)
    params = jax.numpy.asarray((bounds[0] + bounds[1]) / 2)
    ref_pair = jax.value_and_grad(reference.objective_function_aux, has_aux=True)(params)
    fast_pair = jax.value_and_grad(candidate.objective_function_aux, has_aux=True)(params)
    result = compare_observations(
        Observation.from_value_grad_aux(ref_pair),
        Observation.from_value_grad_aux(fast_pair),
        THRESHOLDS,
    )
    assert result.passed, result.to_dict()
```

- [ ] **Step 2: Implement dependency-ordered sparse simulation**

Mirror reference `run_simulation_step` while replacing signal-system solves only. Compute the carrier with the untouched small dense solve; factor/solve signal RHS; construct carrier selections; solve the conjugate-transposed signal systems for noise weights; update noise sources; solve covariance RHS; then apply the unchanged noise reduction.

- [ ] **Step 3: Implement `FastUIFOProblem` without patching reference globals**

Subclass `UIFOProblem`, override `_eval_core`, and call `simulate_fast` for q, amplitude, and frequency arrays. Reuse inherited `calculate_sensitivities`, `calculate_powers`, `_calculate_loss`, and `_build_objective_function` behavior. Do not mutate `differometor.simulate.solve`, module globals, or installed files.

- [ ] **Step 4: Add all development fixture points and raw simulation-surface comparisons**

Compare carrier, signal, noise, sensitivity, grouped powers, sensitivity loss, penalty, violations, feasibility, scalar loss, and gradients for every frozen development point. Persist the first mismatch metric rather than reducing failures to one Boolean.

- [ ] **Step 5: Run platform-independent import and compile checks**

Run: `.venv/bin/python -m compileall -q lab/simulator_fast`

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_problem.py`

Expected locally: module import succeeds; CUDA parity tests SKIP.

- [ ] **Step 6: Commit the simulator integration**

```bash
git add lab/simulator_fast/simulation.py lab/simulator_fast/problem.py lab/tests/test_simulator_fast_problem.py
git commit -m "feat(simulator-fast): integrate sparse UIFO simulation"
```

### Task 8: Add decision and short-trajectory transfer gates

**Files:**
- Create: `lab/simulator_fast/trajectory.py`
- Modify: `lab/tests/test_simulator_fast_problem.py`

**Interfaces:**
- Produces: `compare_adam_trajectory(reference_problem, candidate_problem, params, steps=32) -> TrajectoryParity`.
- Consumes: clipped Optax Adam 0.2, identical initial parameters, protocol thresholds.

- [ ] **Step 1: Write a failing decision-parity test**

```python
@pytest.mark.skipif(jax.default_backend() != "gpu", reason="CUDA test")
def test_fast_problem_preserves_32_step_adam_decisions() -> None:
    reference = UIFOProblem(topology_seed=42)
    candidate = FastUIFOProblem(topology_seed=42)
    bounds = np.asarray(reference.bounds)
    params = jax.numpy.asarray((bounds[0] + bounds[1]) / 2)
    result = compare_adam_trajectory(reference, candidate, params, steps=32)
    assert result.passed, result.to_dict()
    assert result.feasibility_equal.all()
    assert result.archive_indices_equal is True
```

- [ ] **Step 2: Implement locked-step trajectory comparison**

Maintain separate reference and candidate Adam states. At each step record loss, aux, gradient metrics, update norm/cosine, feasibility, and feasible-archive index. Compare decisions before applying the next update. Reject any per-step loss outside tolerance, feasibility flip, update threshold failure, or archive-index difference.

- [ ] **Step 3: Add ranking parity portfolios**

At steps 0, 8, 16, 24, and 31, compare the current point plus deterministic `1e-5` and `1e-4` bound-scaled perturbations. Require identical ordering for every pair whose reference loss gap exceeds the approved loss tolerance; reference ties must stay within tolerance.

- [ ] **Step 4: Run local syntax checks and defer CUDA assertions**

Run: `.venv/bin/python -m compileall -q lab/simulator_fast/trajectory.py`

Expected: PASS. GPU execution remains Task 11 evidence.

- [ ] **Step 5: Commit the decision gate**

```bash
git add lab/simulator_fast/trajectory.py lab/tests/test_simulator_fast_problem.py
git commit -m "test(simulator-fast): gate optimizer decision parity"
```

### Task 9: Build fail-closed benchmark rows and transfer reporting

**Files:**
- Create: `lab/simulator_fast/benchmark.py`
- Create: `lab/simulator_fast/report.py`
- Create: `lab/tests/test_simulator_fast_benchmark.py`

**Interfaces:**
- Produces: `run_point_benchmark(...) -> dict`, `validate_raw_row(row)`, `summarize_transfer(rows) -> dict`, CLI modules for benchmark and report.
- Consumes: reference/candidate problems, fixture identities, parity results, synchronized timing samples.

- [ ] **Step 1: Write a failing row-rejection test**

```python
import pytest

from lab.simulator_fast.report import validate_raw_row


def test_timing_row_is_rejected_when_parity_failed() -> None:
    row = {
        "schema": "learn2design.simulator-fast.v1",
        "status": "success",
        "parity_passed": False,
        "reference_median_seconds": 0.260,
        "candidate_median_seconds": 0.020,
        "speedup": 13.0,
    }
    with pytest.raises(ValueError, match="parity"):
        validate_raw_row(row)
```

- [ ] **Step 2: Implement atomic synchronized benchmark rows**

Compile reference and candidate separately, execute one synchronized warm call each, alternate five synchronized timed calls to reduce drift, run parity outside the timed region, and write the complete row atomically. Include raw samples, medians, speedup, all parity metrics, topology/point identity, package versions, device identity, source fingerprint, pattern fingerprints, and compile/memory analyses.

- [ ] **Step 3: Write and implement the transfer breadth test**

```python
from lab.simulator_fast.report import summarize_transfer


def _accepted_row(seed: int, *, speedup: float) -> dict:
    return {
        "schema": "learn2design.simulator-fast.v1",
        "status": "success",
        "topology_seed": seed,
        "point_id": f"topology{seed}-midpoint",
        "mode": "batch1-value-and-gradient",
        "parity_passed": True,
        "reference_median_seconds": 0.260,
        "candidate_median_seconds": 0.260 / speedup,
        "speedup": speedup,
    }


def test_transfer_gate_requires_ten_seeds_and_eight_x_worst_case() -> None:
    rows = [_accepted_row(seed, speedup=10.5) for seed in range(201, 211)]
    rows[-1]["speedup"] = 7.99
    report = summarize_transfer(rows)
    assert report["accepted"] is False
    assert report["all_topologies_at_least_8x"] is False
```

`summarize_transfer` requires exactly seeds 201-210, at least one accepted midpoint value+gradient row per seed, no duplicate identities, geometric mean at least 10x, and minimum at least 8x. Derived reports never repair or omit raw rows.

- [ ] **Step 4: Run benchmark contract tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_benchmark.py`

Expected: PASS.

- [ ] **Step 5: Commit the benchmark slice**

```bash
git add lab/simulator_fast/benchmark.py lab/simulator_fast/report.py lab/tests/test_simulator_fast_benchmark.py
git commit -m "feat(simulator-fast): add parity-first benchmark gate"
```
