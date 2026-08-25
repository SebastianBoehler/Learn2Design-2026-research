# UIFO 10x Exact Simulator — Phase 2: Sparse assembly, cuDSS, differentiation

**Parent plan:** [2026-08-25-uifo-10x-exact-simulator.md](2026-08-25-uifo-10x-exact-simulator.md)

### Task 4: Assemble real UIFO signal systems without dense runtime matrices

**Files:**
- Create: `lab/simulator_fast/prepared.py`
- Modify: `lab/simulator_fast/assembly.py`
- Modify: `lab/tests/test_simulator_fast_pattern.py`

**Interfaces:**
- Produces: `PreparedFastSimulation.from_problem(problem, family)`, `assemble_signal_batch(prepared, params) -> SparseSystemBatch`.
- `SparseSystemBatch` contains `pattern`, complex128 `values[frequency, nnz]`, `rhs[frequency, n]`, carrier solution, and immutable maps needed by noise stages.
- Consumes: the reference build arrays already produced by `UIFOProblem`; no benchmarked call materializes the dense signal matrix.

- [ ] **Step 1: Write a failing real-structure reconstruction test**

```python
import jax.numpy as jnp
import numpy as np
from dfbench.problems import UIFOProblem

from lab.simulator_fast.prepared import PreparedFastSimulation


def test_seed42_q_sparse_assembly_matches_dense_reference_matrix() -> None:
    problem = UIFOProblem(topology_seed=42)
    bounds = np.asarray(problem.bounds)
    params = jnp.asarray((bounds[0] + bounds[1]) / 2)
    prepared = PreparedFastSimulation.from_problem(problem, "q")
    sparse_batch = prepared.assemble_signal_batch(params)
    dense_oracle = prepared.dense_oracle_signal_batch(params)
    reconstructed = sparse_batch.pattern.reconstruct_batch(sparse_batch.values)
    np.testing.assert_allclose(reconstructed, dense_oracle, rtol=0, atol=0)
    assert sparse_batch.pattern.size == 767
    assert sparse_batch.values.shape[0] == 50
```

- [ ] **Step 2: Run and confirm the missing prepared adapter failure**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_pattern.py::test_seed42_q_sparse_assembly_matches_dense_reference_matrix`

Expected: FAIL because `PreparedFastSimulation` is undefined.

- [ ] **Step 3: Implement immutable assembly maps**

Build the CSR coordinate union from nonzero base entries, component-update write coordinates, carrier-scaled connector coordinates, and conjugated block coordinates. Resolve every write coordinate to one CSR value position during preparation. Fingerprint family, topology string, CSR arrays, and all write maps.

- [ ] **Step 4: Implement direct numerical assembly**

Mirror the reference parameter linking and component-function evaluation, but write outputs directly into CSR value vectors. Apply carrier scaling and conjugation through precomputed CSR positions. Keep the dense oracle method explicitly named, test-only, and unreachable from `simulate_fast`.

- [ ] **Step 5: Add amplitude/frequency and transfer-structure tests**

Test exact reconstruction for q, amplitude, and frequency families on development seeds 42, 180, and 181. Assert signal-pattern density remains below 1%, every row has at least one structural value, and repeated parameter points retain the same structural fingerprint.

- [ ] **Step 6: Run local assembly tests**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_pattern.py`

Expected: PASS for all three development topologies and families.

- [ ] **Step 7: Commit the direct-assembly slice**

```bash
git add lab/simulator_fast/prepared.py lab/simulator_fast/assembly.py lab/tests/test_simulator_fast_pattern.py
git commit -m "feat(simulator-fast): assemble sparse UIFO systems"
```

### Task 5: Add the cuDSS CUDA-13 XLA FFI forward solve

**Files:**
- Create: `lab/simulator_fast/cuda13-requirements.txt`
- Create: `lab/simulator_fast/native/CMakeLists.txt`
- Create: `lab/simulator_fast/native/cudss_resources.h`
- Create: `lab/simulator_fast/native/cudss_resources.cc`
- Create: `lab/simulator_fast/native/solve_handler.cc`
- Create: `lab/simulator_fast/native/bindings.cc`
- Create: `lab/simulator_fast/native/build.py`
- Create: `lab/simulator_fast/ffi.py`
- Create: `lab/tests/test_simulator_fast_ffi.py`

**Interfaces:**
- Produces: native registration capsule `l2d_cudss_solve`, `register_ffi()`, `_ffi_solve(values, rhs, pattern)`.
- Consumes: `values[batch, nnz]`, `rhs[batch, n, nrhs]`, static CSR arrays and fingerprint.

- [ ] **Step 1: Pin the Linux CUDA dependencies**

```text
jax[cuda13]==0.9.0.1
dfbench==0.3.3
nvidia-cudss-cu13==0.8.0.10
nanobind==3.0.0
```

- [ ] **Step 2: Write a GPU test that fails before native registration**

```python
import jax
import jax.numpy as jnp
import numpy as np
import pytest

from lab.simulator_fast.pattern import SparsePattern
from lab.simulator_fast.ffi import ffi_solve


@pytest.mark.skipif(jax.default_backend() != "gpu", reason="CUDA test")
def test_cudss_forward_matches_dense_complex128_solution() -> None:
    dense = jnp.array([[4 + 1j, 1 - 1j], [2 + 0j, 5 + 2j]], dtype=jnp.complex128)
    rhs = jnp.array([1 + 2j, 3 - 1j], dtype=jnp.complex128)
    rows, columns = np.nonzero(np.asarray(dense))
    pattern = SparsePattern.from_coordinates(2, rows, columns, "synthetic", 1)
    actual = ffi_solve(pattern.gather_batch(dense[None]), rhs[None, :, None], pattern)
    expected = jnp.linalg.solve(dense, rhs)
    np.testing.assert_allclose(np.asarray(actual[0, :, 0]), np.asarray(expected), rtol=1e-12, atol=1e-12)
```

- [ ] **Step 3: Add a portable native-build preflight test**

Create a temporary fake `nvidia/cu13/include/cudss.h` and `nvidia/cu13/lib/libcudss.so.0` tree. Assert `build.resolve_cudss_root(site_packages)` accepts the complete tree and rejects either missing member. This validates dependency discovery on macOS without pretending to execute CUDA.

- [ ] **Step 4: Implement the CMake dependency discovery**

`build.py` resolves `jax.ffi.include_dir()`, `python -m nanobind --cmake_dir`, the Python extension suffix, CUDA toolkit, and the installed `nvidia/cu13` root. CMake uses C++17, links `libcudss.so.0` and CUDA runtime, and sets an origin-relative rpath to the installed NVIDIA library directory.

- [ ] **Step 5: Implement RAII resources and explicit error conversion**

Wrap `cudssHandle_t`, `cudssConfig_t`, `cudssData_t`, and matrix objects in non-copyable types. Every cuDSS status is converted to an XLA FFI error containing the operation and numeric status. Set general matrix type, full view, zero-based indices, complex-double value type, uniform batch size, automatic pivoting, and deterministic mode where supported.

- [ ] **Step 6: Implement one whole-batch solve handler**

The handler consumes the CUDA stream from the XLA execution context, validates exact ranks/dtypes/dimensions, creates CSR and dense RHS/result descriptors, executes analysis for a new structural fingerprint, executes numerical factorization for every call, then solves all RHS. Analysis state is never reused across different fingerprints; numerical factors are never reused across calls with different values.

- [ ] **Step 7: Expose and register the typed FFI capsule**

`bindings.cc` returns the `XLA_FFI_Handler*` as a nanobind capsule. `ffi.py` imports the built module, registers `l2d_cudss_solve` for platform `CUDA`, and calls `jax.ffi.ffi_call` with layouts matching `[batch, nnz]` and `[batch, n, nrhs]`. CPU invocation raises `RuntimeError("cuDSS solve requires JAX CUDA backend")`.

- [ ] **Step 8: Run platform-independent tests before billing**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_ffi.py -k 'resolve_cudss_root'`

Expected: PASS; CUDA execution test skipped locally.

- [ ] **Step 9: Commit the prepared native slice without claiming execution**

```bash
git add lab/simulator_fast/cuda13-requirements.txt lab/simulator_fast/native lab/simulator_fast/ffi.py lab/tests/test_simulator_fast_ffi.py
git commit -m "feat(simulator-fast): add cuDSS FFI solve path"
```

The commit message describes the code path, not a passing GPU claim. Native execution is accepted only in Task 11.

### Task 6: Make the sparse solve differentiable by implicit differentiation

**Files:**
- Create: `lab/simulator_fast/solve.py`
- Modify: `lab/tests/test_simulator_fast_ffi.py`

**Interfaces:**
- Produces: `sparse_solve(values, rhs, pattern) -> solution` supporting vector and multi-RHS inputs.
- Consumes: `_ffi_solve`, a CSR matvec defined from `values` and `pattern`, and a conjugate-transpose solve using the transposed pattern.

- [ ] **Step 1: Write the failing implicit-gradient test**

```python
@pytest.mark.skipif(jax.default_backend() != "gpu", reason="CUDA test")
def test_sparse_solve_gradient_matches_dense_complex128_oracle() -> None:
    dense = jnp.array([[4 + 1j, 1 - 1j], [2 + 0j, 5 + 2j]], dtype=jnp.complex128)
    rhs = jnp.array([1 + 2j, 3 - 1j], dtype=jnp.complex128)
    rows, columns = np.nonzero(np.asarray(dense))
    pattern = SparsePattern.from_coordinates(2, rows, columns, "synthetic", 1)
    values = pattern.gather(dense)

    def sparse_loss(v):
        x = sparse_solve(v, rhs, pattern)
        return jnp.real(jnp.vdot(x, x))

    def dense_loss(v):
        matrix = pattern.reconstruct_jax(v)
        x = jnp.linalg.solve(matrix, rhs)
        return jnp.real(jnp.vdot(x, x))

    actual = jax.grad(sparse_loss)(values)
    expected = jax.grad(dense_loss)(values)
    np.testing.assert_allclose(np.asarray(actual), np.asarray(expected), rtol=1e-8, atol=1e-9)
```

- [ ] **Step 2: Implement CSR matvec and transposed pattern construction**

The matvec gathers `x[column_indices]`, multiplies by values, and segment-sums by row. The transposed pattern is constructed once with a deterministic map from original value positions to conjugate-transpose value positions.

- [ ] **Step 3: Implement `sparse_solve` with `jax.lax.custom_linear_solve`**

Use the JAX CSR matvec as the mathematical operator, `_ffi_solve` as the solve callback, and an explicit conjugate-transpose `_ffi_solve` as the transpose solve. `custom_linear_solve` supplies implicit differentiation, avoiding a hand-coded complex cotangent convention while producing the approved exact VJP semantics.

- [ ] **Step 4: Add multi-RHS, zero-gradient, and shape rejection tests**

Compare vector and two-column RHS outputs and gradients to `jnp.linalg.solve`. Reject float32, complex64, inconsistent batch dimensions, or pattern/value length differences before lowering.

- [ ] **Step 5: Run local validation and syntax checks**

Run: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' lab/tests/test_simulator_fast_pattern.py lab/tests/test_simulator_fast_ffi.py`

Expected locally: pattern/build-discovery tests PASS; CUDA solve tests SKIP.

- [ ] **Step 6: Commit the differentiable seam**

```bash
git add lab/simulator_fast/solve.py lab/tests/test_simulator_fast_ffi.py
git commit -m "feat(simulator-fast): define implicit sparse gradients"
```
