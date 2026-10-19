# fastsim: fast, exact replacement for differometor's UIFO simulation

This is a research prototype for the technical report. It is not a competition
submission. It targets differometor 0.0.5 and dfbench 0.3.3 (`UIFOProblem`,
size 3). It runs with jax 0.9.0.1 and x64 (complex128) throughout.

| file | role |
|---|---|
| `fastsim.py` | `fast_simulate(**arrays)`: same inputs and outputs as `differometor.simulate.simulate`. Also the staged pipeline used by the objective. |
| `linsys.py` | groups component evaluations by static function index; sparse matvec helper |
| `schur.py` | exact unit-pivot block elimination, one dense LU of the Schur complement, solves with implicit differentiation |
| `objective.py` | `reference_objective` (what dfbench's `Objective` evaluates in unbounded mode), `fast_objective` (mirrors `_eval_core` + `_build_aux`), `refined_reference_objective` (the reference plus 3 iterative-refinement steps, used as the accuracy yardstick) |
| `test_equivalence.py`, `test_simulate.py` | equivalence checks: `results_equivalence.json`, `results_simulate_*.json` |
| `inspect_problem.py` | workload measurements: `results_inspect_*.json` |
| `bench_cpu.py` / `bench_gpu.py` | benchmarks: `results_bench_cpu_*.json`; the GPU script is ready for an H100 |

## How dfbench calls differometor

`UIFOProblem.__init__` calls `run_build_step` three times: for the
space-, amplitude- and frequency-modulation setups. It keeps the array dicts
(`self._q_arrays` etc.; jax `ArrayImpl`). `_eval_core` calls
`differometor.simulate.simulate(**arrays, optimized_parameters=x)` once per
setup inside `jax.jit`-decorated closures. The arrays are closed over, so
`function_indices` and all index arrays are concrete constants at trace time.
`Objective` maps z to x with `sigmoid_bounding(z, bounds)`. In
`sensitivity_qamplfreq_noise` only the quantum noise of the q setup is read,
so the noise solves of the ampl and freq setups are dead code that XLA
eliminates.

## Measured workload (topology 1491006541, 187 parameters, `results_inspect_1491006541.json`)

| | q (space mod.) | ampl / freq |
|---|---|---|
| carrier system N, sweep rows | 296, 1 | 296, 1 |
| signal system N, frequency rows | 765, 50 | 696, 50 |
| component evaluations K (frequency-dependent) | 666 (493) | 459 (355) |
| matrix entries updated (of which carrier-scaled) | 1763 (916) | 1410 (632) |
| noise-matrix entries | 260 | 260 |
| switch branch evaluations (ref): rows × K × 19 | 632,700 | 436,050 |
| evaluations after grouping | 24,823 | 17,854 |
| rows eliminated exactly / Schur N | 369 / 396 | 309 / 387 |

## Bottleneck verdict

* **Confirmed:** at `simulate.py:109`, `vmap(lambda i, x: lax.switch(i, FUNCTIONS, x))`
  with a batched `i` lowers to every branch for every entry and every
  frequency row, followed by a select. That is about 25× more component
  evaluations than needed.
* **Not dominant (CPU):** the reference signal-matrix `update` costs 44 ms out
  of a total of about 1 s at batch 1. Grouping brings it to 0.7 ms. Its
  bytes, 2.6 GB per setup per point, come mostly from the dense
  `(50, 765, 766)` complex matrix that every `.at[].set` rebuilds. The switch
  itself contributes little of that.
* **Dominant (CPU):** dense LU work and dense-matrix traffic. Per point the
  reference factorises four large systems, 50 frequencies each: q signal
  (765), q adjoint `A^H` (765, refactorised), ampl (696) and freq (696).
  XLA CSE merges the q signal solve and the q covariance solve. On top of
  that come:
  * full-matrix copies (scatter, conjugation blocks, transpose);
  * XLA:CPU batch-minor relayout copies around the LAPACK call, which make
    the LU about 2.7× slower than on a plain operand;
  * dense N×N outer-product cotangents per frequency in reverse mode.
* **GPU (inference, unverified):** on the A100 profile, value (0.82 s) and
  value_and_grad (0.84 s) take almost the same time. That suggests the
  factorisation and solve path, which both share through
  `custom_linear_solve`, dominates there too, rather than the elementwise
  switch. `bench_gpu.py` will settle this.

## What fastsim changes (same model, different schedule)

1. **Grouped evaluation.** Each `FUNCTIONS[g]` runs only on its own entries.
   Entries that do not read a swept column (frequency) are evaluated once,
   not once per frequency row.
2. **Sparse description of [A | b].** The matrix is held as static entries
   plus about 1.8k dynamic entries per row. Carrier scaling and the
   sideband conjugation blocks are applied per entry. No dense matrix is
   rebuilt.
3. **Exact unit-pivot elimination (`schur.py`).** Every row has a static
   unit diagonal. A maximal set E of mutually uncoupled rows has `A_EE = I`.
   These are all source rows plus propagation rows. They are eliminated
   with no division:
   * `S = A_KK − A_KE A_EK`
   * `x_E = b_E − A_EK x_K`
   * adjoint: `S^H y_K = c_K − A_EK^H c_E`

   The dense LU shrinks from 765 to 396 (q) and from 696 to 387 (ampl/freq).
   That is about 13× fewer LU flops per point.
4. **One LU per system, reused.** The same factors serve three solves: the
   signal solve, the adjoint noise-weight solve (`lu_solve` with
   `trans=2`), and the covariance solve. The covariance solve is stacked
   with the signal right-hand side, so it costs one extra triangular solve.
5. **ampl/freq share one LU.** Their Schur blocks are identical; only the
   modulation source couplings differ. `can_share_core` verifies identical
   structure and bitwise-identical S at 3 random points at build time.
   Otherwise it falls back to two LUs. This held on all 5 tested topologies.
6. **Sparse implicit differentiation.** `lax.custom_linear_solve` runs with
   a sparse matvec, so reverse mode produces cotangents only at the dynamic
   entries. LU inputs are stop-gradient.
7. **Carrier unchanged.** The carrier is solved densely with
   `jnp.linalg.solve`, exactly as in the reference. Carrier powers (aux) are
   therefore bitwise identical.

## Equivalence (5 topology seeds × 8 points, z ~ N(0, 2²) unbounded; `results_equivalence.json`)

Seeds: 1491006541, 1, 42, 7, 2026. One seed (2026) is non-homodyne. 3
points are feasible.

| comparison | max loss rel. | max grad rel. (‖Δg‖/‖g‖) | aux powers | is_feasible |
|---|---|---|---|---|
| fast vs **refined reference** | **9.7e-16** | **1.6e-13** | rel ≤ 4.0e-14 | identical (40/40) |
| fast vs raw reference | 7.4e-10 | 2.4e-7 | **bitwise identical** (40/40) | identical (40/40) |
| raw reference vs refined reference | 7.4e-10 | 2.4e-7 | rel ≤ 4.0e-14 | identical |

**The raw reference itself is the inaccurate side.** Plain `jnp.linalg.solve`
on the 765-wide space-modulation system loses up to 7e-10 in the loss and
2e-7 in the gradient. Three independent schedules agree with each other to
≤1e-15 (loss) and ≤2e-11 (grad) but not with the raw reference (the
reordering check was run on seed 1491006541 only):

* the raw reference plus float64 iterative refinement;
* the raw reference after reordering its unknowns, `P A P^T`;
* fastsim.

Fast vs raw-reference deviations equal the raw reference's own error
point by point. Against the raw reference, the stated tolerances (1e-10
loss, 1e-8 grad) fail on 4 of 40 points. Against the accurate yardstick,
fast passes them by 5–6 orders of magnitude.

Per setup, `test_simulate.py` compares `fast_simulate` with the refined
reference: q signal ≤ 5.8e-15 and noise ≤ 1.4e-15, versus 1.7e-9 and 2.1e-10
for the raw reference; ampl/freq ≤ 5e-13.

## CPU benchmark (Apple M4 Max, 14 cores, jit, after warmup, median; `results_bench_cpu_*.json`)

CPU is only a proxy for the GPU. XLA `cost_analysis` flops exclude LAPACK
custom-call work, so the flop column understates the LU cost for both
implementations.

| seed | batch | mode | ref s | fast s | speedup | GFLOP ref / fast | GB accessed ref / fast | temp GB ref / fast |
|---|---|---|---|---|---|---|---|---|
| 1491006541 | 1 | value | 1.032 | 0.161 | 6.4× | 0.54 / 0.038 | 22.1 / 2.08 | 3.89 / 0.39 (10.0×) |
| 1491006541 | 1 | value_and_grad | 1.337 | 0.185 | 7.2× | 2.27 / 0.069 | 64.1 / 2.86 | 5.30 / 0.46 (11.6×) |
| 1491006541 | 4 | value | 4.313 | 0.647 | 6.7× | 2.16 / 0.154 | 88.5 / 8.32 | 15.58 / 1.56 (10.0×) |
| 1491006541 | 4 | value_and_grad | 9.462 | 0.678 | 14.0× | 7.54 / 0.267 | 224.9 / 11.36 | 17.43 / 2.27 (7.7×) |
| 2026 | 1 | value | 0.900 | 0.156 | 5.8× | 0.52 / 0.039 | 21.1 / 2.04 | 3.71 / 0.38 (9.7×) |
| 2026 | 1 | value_and_grad | 1.351 | 0.183 | 7.4× | 2.17 / 0.070 | 61.1 / 2.83 | 5.12 / 0.56 (9.2×) |
| 2026 | 4 | value | 3.991 | 0.612 | 6.5× | 2.09 / 0.155 | 84.3 / 8.14 | 14.83 / 1.52 (9.7×) |
| 2026 | 4 | value_and_grad | 7.959 | 0.697 | 11.4× | 7.24 / 0.273 | 214.3 / 11.23 | 16.28 / 2.22 (7.3×) |

Reference times vary by about 20–40% between runs at batch 4: it uses
15–17 GB of temp memory on a 36 GB machine. Fast times are stable within
about 3%. Not profiled in detail after the final change. By scaling the
measured bare LU time (150 ms for 50 × 664²), the two Schur LUs (50 × ~390²
each) should take about 60 ms of the 160 ms. The rest is XLA:CPU triangular
solves (measured at 29 ms per batched 664 triangle before elimination) and
the sparse scatter/gather.

## GPU benchmark (to run on H100)

```
XLA_PYTHON_CLIENT_PREALLOCATE=false python bench_gpu.py --seed 1491006541 --batches 1 8 16 32
```

Copy the whole `fastsim/` directory; the script imports its sibling modules.
It first runs a numerical check: fast vs raw vs refined reference at 4
points. Then it runs every (impl, mode, batch) in its own subprocess so that
`peak_bytes_in_use` is clean and a reference OOM does not stop the sweep. It
records:

* compile time;
* median and min wall time;
* `cost_analysis` flops and bytes;
* `memory_analysis` temp bytes;
* device peak bytes.

Output goes to `results_bench_gpu.json`. A CPU smoke test of the script is
in `results_bench_gpu_smoketest_cpu.json`.

## Caveats

* `fast_simulate` needs concrete index arrays (it raises a clear
  `TypeError` on tracers). This holds in dfbench, which closes over them.
* It uses `jax._src.lax.linalg.lu_solve` (private, jax 0.9.0.1).
* Not bitwise identical: the signal and noise path differs at rounding level
  (more accurate than the raw reference, see above). On GPU, scatter-add
  ordering may add run-to-run noise at about 1e-16.
* The LU-sharing guard checks structure plus values at 3 random points. It
  is not a symbolic proof.
* Only size-3 UIFO with the default 50 frequencies and one carrier sweep row
  has been tested.
* Next lever, if the GPU confirms the LU dominates: the matrices stay very
  sparse. Before elimination, the LU factors of the 664-wide core were 93%
  zeros; the Schur factors have not been measured. A static fill-reducing
  order or a second elimination level could shrink the dense core further.
  On GPU the LU lowers to jaxlib's `cusolver_getrf_ffi`. How that call
  batches 50·B matrices of n≈390 has not been checked.
