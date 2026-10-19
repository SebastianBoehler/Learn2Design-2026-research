# fastsim3: fastsim v2r as a trustworthy drop-in UIFO engine

Post-competition research code. It is not a submission. Targets dfbench 0.3.3,
differometor 0.0.5, jax 0.9.0.1 with x64, `UIFOProblem(size=3)`. The simulator
itself is fastsim v1/v2, vendored unchanged in `vendor/fastsim/`
(`vendor/SOURCES.sha256` lists the hashes of the copies taken from
`.journal/day-review-20261011/fastsim/`). Everything new lives in this directory.

## Files

| file | role |
|---|---|
| `fastobj.py` | `make_eval_core`, `install_fast_core(problem, kind)`, `make_fast_objective(topology_seed, **objective_kwargs)` |
| `refine.py` | optional refinement of the Schur-core solves (`core_refine`; off by default, see below) |
| `health.py` | build-time health screen (static-pivot backward error, growth, sharing guard); `kind="auto"` uses it |
| `parity.py` | parity harness (CPU or GPU): fast vs refined reference vs differometor, random, saturated and real design points |
| `gpu_parity.py` | the GPU parity job (50+5 topologies, all 209 designs, per-point and batched fast paths, dense fallback) |
| `screen_all.py` | `health.screen` over all parity topologies (CPU or GPU) |
| `truth.py` | double-double-residual "truth" loss and gradient (custom_vjp around a numpy solver), the adjudicator |
| `carrier_truth.py` | carrier-only conditioning and accuracy check |
| `test_objective_swap.py` | fast vs original `Objective`: same call sequence, compare every counter and history |
| `fast_runner.py` | cluster runner, ferranti `runner.py` semantics plus `--fast`, `--eval-equivalent`, `--self-check` |
| `bench_fast.py` | GPU/CPU throughput of the cores through the Objective path |
| `summarize.py` | merges parity shards into the tables below |
| `runs/` | raw outputs of every CPU run quoted here |


## Bottom line

* **Default engine** (`make_fast_objective`, `fast_runner.py --fast`): fastsim v2r
  (static-pattern sparse LU plus a dense pivoted root block), with two numerical
  additions. First, 3 refinement steps on the carrier solve (`carrier_refine=3`).
  Second, 2 refinement steps on every Schur-core solve (`core_refine=2`, including the
  implicit-diff transposes). Both were added because of failures this parity run
  found (below). Plain v2r is `carrier_refine=0, core_refine=0`.
* **The original differometor is not the yardstick at hard points.** At saturated or
  near-resonant points its own loss error reaches 1.5e-3 relative (seed 1428616627),
  and 7.5e-6 at real deep designs. A double-double "truth" (`truth.py`) agrees with the
  refined reference to about 1e-11 there.
* **Plain v2r** matches the refined reference to 1e-14 (loss) and 1e-11 (grad) on 165
  random and saturated points over 55 topologies. On real deep designs its error grows
  like eps × pivot growth. On the 31 sampled design points it stays ≤ 3.1e-9 (loss)
  and 6e-7 (grad). On the one weak topology (2140138500), the designs with growth up to
  6.9e9 reach 1.8e-7, which is worse than the original there.
* **With `core_refine=2` (fastr)** every point tested so far matches the refined
  reference at its own accuracy level: loss ≤ 1.3e-11 and grad ≤ 1.4e-8 on the weak
  topology, and the same as refin vs truth on all truth-checked designs.
  On the CPU subset (35 topologies, 76 points, `results_parity_cpu_fastr_summary.json`)
  fastr vs refin was:
  * random points: ≤ 2.3e-16 loss and 2.2e-14 grad;
  * saturated points: ≤ 5e-15 loss and 4.5e-11 grad;
  * designs: max 1.8e-10 loss (p50 2.5e-12) and max 1.2e-7 grad (p50 7.4e-11);
  * every point within 10× the conditioning floor.
* **No feasibility flip anywhere.** That holds for fast vs refin, fast vs differometor
  and every truth check.
* **Objective swap.** The fast and original `Objective`s, driven by the same call
  sequence, give identical counters, eval types, params, feasibility, penalties and
  powers. Losses agree to 1.5e-10 and grads to 7.8e-9, which is the original's own error.
  The unchanged LC16Cleanroom package runs on the fast Objective, and its replayed
  batches agree with differometor with 0 feasibility mismatches.

## 1. Parity

### Protocol (`parity.py`)

Each implementation gets one `jit(value_and_grad)` per topology in bounded x. That x
is the vector the runners log as `best_bounded`. The z-space gradient (dfbench's
sigmoid space) is the x-gradient times dx/dz, reported as `gradz`. Metrics are relative,
as norms: `loss_rel`, `grad_rel` = ||g_a − g_b|| / ||g_b||. `powers_rel` is
elementwise, so it is dominated by dark-port powers of about 1e-30 W. Equality is also
checked for `violations` and `is_feasible`.

| impl | what |
|---|---|
| `ref` | differometor 0.0.5 through `UIFOProblem._eval_core` (the competition evaluator) |
| `refin` | the same with 3 float64 iterative-refinement steps on every dense solve (v1/v2 yardstick) |
| `fast` | plain v2r (`core_refine=0`, carrier refined) |
| `fastr` | default engine (v2r + carrier refine 3 + core refine 2) |
| `fastb` | the default engine (= `fastr`) through `vmap` over all points of a topology (the optimizer path; GPU job). In the CPU smoke below it was still plain v2r |
| `dense` | v2d fallback (dense pivoted LU of S) |
| `floor` | the conditioning floor: `refin` at x·(1 ± eps), a 1-ulp relative input perturbation |

Points per topology:

* `rand0`, `rand1`: z ~ N(0, 2²).
* `edge0`: half of the coordinates N(0, 2²), the rest ±U(15, 27), i.e. saturated and
  near-resonance.
* `design:TASK`: the real design `best_bounded` from `designs/designs.jsonl`. Each
  topology also records `ref_vs_logged_abs` against the logged `best`, plus static-pivot
  health and the bitwise ampl/freq S equality behind core sharing.

### CPU results (`results_parity_cpu_summary.json`; raw in `runs/parity_cpu_{shard,b,c}*.jsonl`)

This covers 75 topologies and 196 points: the 5 legacy seeds plus 50 random seeds
(`--seed-base 20261017`), and a depth-stratified subset of 20 of the 60 design
topologies with their 2 deepest designs (31 points).

| pair | group | n | loss max | loss p50 | grad max | grad p50 | feasible equal |
|---|---|---:|---:|---:|---:|---:|---|
| fast vs refin | random | 110 | 9.7e-15 | 0 | 2.0e-13 | 1.2e-15 | yes |
| fast vs refin | saturated | 55 | 2.3e-13 | 0 | 1.1e-11 | 4.0e-16 | yes |
| fast vs refin | design | 31 | 3.1e-9 | 7.1e-12 | 6.0e-7 | 7.9e-10 | yes |
| differometor vs refin | random | 110 | 3.2e-9 | 1.5e-11 | 4.8e-8 | 8.7e-10 | yes |
| differometor vs refin | saturated | 55 | **1.5e-3** | 8.2e-13 | **6.9e-2** | 5.4e-12 | yes |
| differometor vs refin | design | 31 | 7.5e-6 | 7.3e-8 | 2.1e-4 | 1.6e-6 | yes |
| fast vs differometor | design | 31 | 7.5e-6 | 7.3e-8 | 2.1e-4 | 1.6e-6 | yes |
| dense vs refin | random + saturated | 27 | 6.9e-16 | 0 | 5.3e-14 | 3.9e-15 | yes |

* **Tolerance.** The target was loss ≤ 1e-12 and grad ≤ 1e-9 vs refin. It holds on
  every random and saturated point. On 25 of 31 design points it is exceeded, but every
  one of those 25 is within 10× of the measured conditioning floor except one
  (993592435 `s2fd`; truth below). At deep designs the floor is huge: a 1-ulp input
  change moves the loss by up to 2.3e-6 relative (p50 3.6e-10) and the gradient by up
  to 2.3e-3. A length of 4000 m has an ulp of 1e-12 m, which near a high-finesse
  resonance is a measurable phase. So the tolerance "1e-12 vs refin" is below what
  float64 inputs determine at these designs.
* **Design reproduction.** Over 31 designs, `|ref(best_bounded) − logged best|` has
  p50 4.8e-8 and max 3.8e-6. Three are above 1e-6 (73133296 ×2, 1252238931), all at
  points with floor_loss 6e-8 to 3e-7. That is consistent with the "about 1e-6
  near-resonance noise" expected.
* **Sharing guard.** `can_share_core` was true on all 75 topologies. The bitwise
  ampl/freq S equality held at every one of the 196 points.
* **Batched path.** In a CPU smoke of `gpu_parity.py` (`runs/gpu_parity_cpu_smoke*`,
  topology 42 plus the 3 deepest designs of 856219336), `fastb` (vmap over all points)
  is as accurate as per-point `fast`: vs refin 4.4e-10 / 1.8e-7 against 9.6e-11 / 1.1e-7
  at the designs, and ≤ 2e-15 at random and saturated points. On GPU this is the
  elementwise level form, which the GPU job covers.

### What the parity run found and fixed

1. **Carrier solve: v2r inherited differometor's error.** fastsim2 solves the carrier
   exactly as differometor does (one `jnp.linalg.solve`). At saturated points the loss
   hinges on dark-port carrier amplitudes about 1e-18 of the largest one. Their
   componentwise error after plain LU is O(1): 146 % at 1428616627 `edge0`
   (`carrier_truth.py`), even though cond(A) is only 90 and the normwise error is 1e-16.
   The result is a loss error of 1.5e-3 and a grad error of 7 %, in differometor and in
   unpatched v2r alike. The double-double truth (`runs/truth_1428616627.log`) agrees
   with refin to 0.0. Three refinement steps on the carrier, wrapped in
   `custom_linear_solve` so the gradient also goes through the refined transpose solve,
   fix it. The fix costs +5 % on CPU (batch 8 value_and_grad: 0.326 → 0.342 s).
   Pre-fix parity rows are kept in `runs/v2r_unrefined/`.
2. **Static pivots: one weak topology.** Topology 2140138500 has pivot growth up to
   6.9e9 at its own designs (`runs/parity_weak_2140138500.jsonl`). Plain v2r's loss
   error tracks eps × growth there:

   | design | growth | fast (v2r) loss / grad | fastr loss / grad | dense loss / grad | differometor loss / grad | floor loss |
   |---|---:|---|---|---|---|---:|
   | s2ftc | 4e4 | 3.0e-11 / 9.2e-10 | 1.1e-12 / 1.8e-9 | 3.5e-12 / 2.3e-9 | 3.0e-8 / 1.6e-6 | 4.0e-8 |
   | s2fl | 2.5e7 | 5.1e-9 / 1.2e-7 | 3.6e-12 / 3.7e-10 | 8.6e-13 / 3.0e-10 | 5.2e-9 / 2.2e-6 | 1.3e-11 |
   | s2ft | 1.3e8 | 6.6e-10 / 7.7e-8 | 4.8e-12 / 2.0e-9 | 9.3e-12 / 1.0e-9 | 8.7e-10 / 1.5e-8 | 2.9e-9 |
   | s2f | 5.2e9 | 2.1e-8 / 3.5e-6 | 1.3e-11 / 1.3e-8 | 2.1e-11 / 1.0e-8 | 5.2e-9 / 3.2e-6 | 1.8e-11 |
   | s2fe | 6.9e9 | **1.8e-7 / 9.4e-6** | 2.1e-12 / 1.4e-8 | 1.1e-12 / 2.2e-8 | 8.0e-9 / 2.5e-6 | 1.4e-11 |

   (All errors are vs refin. The `s2fh` design is omitted here; its fast error is 1.1e-10 / 2.0e-7.)
   Both fallbacks fix it: the dense pivoted LU, and refinement of the core solves
   (`refine.py`), which adds ~21 % on CPU. Because refinement adapts to every evaluated
   point, it is the default. The build-time screen can only sample a topology. It cannot
   follow an optimizer into a new resonance.

### Truth checks (`truth.py`; `runs/truth_*.log`)

`truth.py` reruns the whole reference pipeline with every dense solve done by iterative
refinement on a double-double residual (Ogita–Rump–Oishi Dot2). The gradient goes
through a custom_vjp adjoint solve done the same way. It reproduces `jnp.linalg.solve`
gradients to 1.6e-15, and an exact rational Hilbert solve (cond 1.6e13) to 1.8e-21.
Errors vs this truth, as loss / grad:

| point | differometor | refin | fast (v2r) | fastr |
|---|---|---|---|---|
| 1428616627 edge0 (saturated) | 1.5e-3 / – | 0 / – | 1.5e-3 (pre carrier fix) / – | – |
| 856219336 s2f (−0.695) | 2.5e-8 / 2.5e-6 | 9.4e-12 / 3.7e-8 | 8.8e-12 / 3.6e-8 | 1.1e-11 / 3.8e-8 |
| 856219336 s2fh (−0.701) | 7.5e-9 / 5.6e-6 | 4.9e-12 / 7.4e-9 | 4.7e-12 / 9.3e-9 | 3.8e-12 / 7.2e-9 |
| 856219336 s2fl (−0.702) | 6.5e-8 / 7.4e-7 | 1.3e-11 / 1.6e-9 | 4.1e-12 / 1.0e-9 | 9.9e-12 / 1.6e-9 |
| 856219336 s2ft (−0.742, deepest) | 7.3e-8 / 1.5e-4 | 1.7e-11 / 8.2e-8 | 7.9e-11 / 1.0e-7 | 9.8e-12 / 8.3e-8 |
| 856219336 s2ftc (−0.715) | 1.3e-7 / 5.3e-7 | 2.4e-12 / 8.7e-9 | 1.3e-11 / 1.0e-8 | 5.5e-12 / 8.5e-9 |
| 1252637451 crleans2ftc (−0.517) | 5.7e-8 / 8.8e-6 | 7.3e-12 / 2.1e-7 | 7.5e-12 / 2.1e-7 | 7.2e-12 / 2.1e-7 |
| 993592435 s2fd (the >10×-floor case) | 1.1e-8 / 2.1e-6 | 7.5e-11 / 1.6e-8 | **3.2e-9** / 2.3e-8 | 7.3e-11 / 7.9e-9 |
| 993592435 s2 | 7.2e-7 / 2.3e-5 | 1.9e-11 / 2.3e-9 | 1.4e-9 / **6.0e-7** | 2.1e-11 / 1.6e-9 |

At deep designs neither refin nor any fast variant gets below about 1e-11 loss and
1e-8 grad of truth. This floor comes from forming the systems in float64 (the matrix
entries themselves), not from the solves. Refining the core solves (fastr) cannot
change it, and only brings v2r from its LU error down to that floor (993592435). Every
feasibility flag matched truth.

### Static-pivot health and the fallback (`health.py`, `screen_all.py`; `results_screen_cpu.jsonl`)

The screen ran on 35 topologies: the 5 legacy seeds, 10 random seeds and the 20 design
topologies. Each got 4 random, 4 saturated and all of its design points. Results:

* backward error ≤ 1.5e-13 everywhere;
* growth ≤ 4e5 everywhere except **2140138500 (6.9e9): the only flagged topology**;
* `share_core` was true everywhere, and no sharing fallback was needed.

`install_fast_core(problem, kind="auto")` runs the screen, which takes about 3 min on
a CPU, and switches to `kind="dense"` when the topology is flagged. A check on seed 42
(`runs/auto_kind_check.log`) picked root and matched the problem's original
`_eval_core` to 1.8e-12. The min-pivot ratio (down to 4e-16) is reported but not gated:
it is scale-dependent, and values around 1e-12 co-occur with fully accurate results.

## 2. Objective swap

### Design (`fastobj.py`)

```python
from fastobj import make_fast_objective
obj = make_fast_objective(seed, max_time=..., save=[...], ...)   # a genuine dfbench.Objective
```

`install_fast_core(problem)` sets the **instance attribute** `problem._eval_core`
(shadowing `UIFOProblem._eval_core`), with the same signature: bounded x →
`(powers, loss, penalty, violations)`. It then calls
`problem._build_objective_function()`. That is dfbench's own code, and it re-jits
`objective_function` and `objective_function_aux` around the new core, so `_build_aux`,
`_calculate_loss` and the penalty function are dfbench's. The `Objective` is constructed
afterwards, so the following all run unmodified dfbench code on the swapped core:
space mapping (`set_space_mode` with custom unit maps), logging, budget clock, warmups,
`vmap_*` methods, aux histories, checkpoints, `problem_spec`, and `set_penalty_fn`.
`set_penalty_fn` goes through `_build_objective_function` again and keeps the fast core.
The problem class, spec, pairs and bounds are unchanged. `problem._fastsim_info` records
the kind and the refinement settings.

### Verification

* `test_objective_swap.py` → `results_objective_swap.json` (seed 1491006541). It drives
  the same mixed sequence on both Objectives: `set_space_mode` with sigmoid,
  `warmup_vmap_value_and_grad_aux(2)`, `warmup_vmap_value_aux(3)`,
  `warmup_value_and_grad`, `start_logging`, then `vmap_value_and_grad_aux`,
  `vmap_value_aux`, `value`, `value_and_grad`, `grad`, `vmap_value`,
  `value_and_grad_aux` and `__call__`. Results:
  * identical `eval_count` (12), `log_call_count` (8), `eval_type_counts`,
    `improvement_count`, `best_eval_index`, `best_batch_index` and `best_is_feasible`;
  * `is_feasible`, `params`, penalty, violations and powers histories equal (≤ 6e-14);
  * loss history within 1.5e-10 and grad history within 7.8e-9. These are differometor's
    own errors (see §1).
  The test was run twice, with plain v2r (`runs/objective_swap_core_refine0.json`) and with
  the default engine (`results_objective_swap.json`). Both pass with the same numbers.
  `set_penalty_fn(relu_penalty)` keeps the fast core.
* **Optimizer package unchanged.** `fast_runner.py --fast` ran
  `run_data/day-review-20261011/crlean-s2ft/package.zip` (sha256 2cf29dd9…, class
  LC16Cleanroom) with `optimize(objective, random_seed=0)` at `max_time` 300 s on CPU,
  seed 1491006541 (`runs/cpu300_fast_1491006541/result.json`). Status was success, with
  544 evals in 17 log calls and best feasible 5.56. The machine was at load ≈ 400 from
  other jobs, so the eval counts are not a performance number. Its `--self-check 4`
  replayed 3 logged batches (96 rows, including the best batch) through the original
  differometor core: loss_rel max 2.6e-9, **0 feasibility mismatches**.
  The run was repeated with the default engine on an idle machine
  (`runs/cpu300_default_1491006541/result.json`):
  * success: 5261 evals in 496 log calls over 304.6 s of Objective time, which is
    17.3 evals/s on CPU (micro-benchmark: batch 8 value_and_grad in 0.40 s);
  * best feasible 0.313 after 16 audition steps;
  * self-check: 4 batches (56 rows) replayed through differometor, loss_rel max 1.3e-7
    (abs 6.5e-8, differometor's own error class at these points), 0 feasibility
    mismatches.

## 3. Cluster use

Copy this whole directory (`fastobj.py`, `refine.py`, `health.py`, `parity.py`,
`gpu_parity.py`, `screen_all.py`, `truth.py`, `fast_runner.py`, `bench_fast.py`,
`summarize.py`, `vendor/`, `designs/`) to e.g. `$WORK/fastsim3`. Use the cluster venv's
python (dfbench 0.3.3, differometor 0.0.5, jax[cuda], optax 0.2.8 for the package). Every
script puts `vendor/` on `sys.path` itself.

```bash
cd $WORK/fastsim3
export XLA_PYTHON_CLIENT_PREALLOCATE=false

# GPU parity: 55 topologies x 3 points + all 209 designs (60 topologies);
# impls ref refin fast fastb fastr dense. Resumable; exit 1 on failure.
python gpu_parity.py --out results_parity_gpu.jsonl
#   split across jobs:   python gpu_parity.py --shard $i/$n --out results_parity_gpu_$i.jsonl
#   then:                python summarize.py results_parity_gpu_summary.json results_parity_gpu_*.jsonl
# Prints PASS/FAIL. Pass: every default-engine point (fastr per point, fastb batched) within
# max(1e-12 loss, 1e-9 grad, 10x conditioning floor) of refin, and feasibility equal everywhere.
# Plain v2r (`fast`) is reported, not gated; it is expected to exceed the floor on 2140138500.
# On one GPU this is roughly 115 topology builds x 6 compiles, so shard it 4-8 ways.

# throughput of the cores (each config in its own subprocess)
python bench_fast.py --batches 8 32 --configs differometor root:0:0 root:3:0 root:3:2 dense:3:2 \
    --out results_bench_fast_gpu.json

# health screen on all topologies (about 1 min each on GPU)
python screen_all.py --out results_screen_gpu.jsonl

# runner: same result.json schema as ferranti/runner.py (+ "core", "evals_per_second", "self_check")
python fast_runner.py --package PKG.zip --topology-seed S --optimizer-seed O --budget 14400 \
    --out runs/TASK --fast [--kind root|auto|dense] [--carrier-refine 3] [--core-refine 2] \
    [--eval-equivalent] [--self-check 8]
# original core, same runner:   (omit --fast)
# eval-matched fast run:         --fast --match-evals runs/ORIGINAL_TASK/result.json
```

`--eval-equivalent` records `evals_per_second` (eval_count over the Objective clock) and a
pre-run micro-benchmark of `jit(vmap(value_and_grad(aux)))` at batch 8. It runs on
`core.microbench`, before the budget clock starts. `--max-evals N` or `--match-evals
RESULT.json` caps a fast run at the evaluation count of an original-core run, which
gives an eval-equivalent comparison. `--self-check K` replays K logged batches through
the other core, 4 rows per call: the original core at batch 32 does not fit an 80 GB
H100. It records loss agreement and feasibility mismatches.

## Caveats

* No GPU number in this README is new. The H100 timings in the brief are for plain v2r.
  Refinement adds work on GPU that has not been measured; run `bench_fast.py`.
  On CPU, batch 8 value_and_grad takes 0.326 s (v2r), 0.342 s (carrier refine) and
  0.413 s (default) (`runs/bench_fast_cpu_cls.json`).
* CPU parity covers 20 of 60 design topologies with 2 designs each, plus a full check of
  2140138500. `gpu_parity.py` covers all 209 designs.
* The parity rows for `fast` were produced with an unrolled form of the carrier
  refinement. The current `custom_linear_solve` form gives the same loss (0.0
  difference) and grads within 4e-16 (`runs/check_carrier_cls.py`).
* `pivot_health` and `can_share_core` evaluate S with the unrefined carrier. That is
  harmless: they are structural and stability diagnostics.
* `gpu_parity.py` was smoke-tested end to end on CPU (`--allow-cpu`, topology 7, all six
  impls; `runs/gpu_parity_cpu_smoke2.*`). It printed PASS, with fastb vs fast at 0 loss and
  ≤ 2e-15 grad. That smoke ran before `fastb` was switched to the default engine; it has
  not been run on a GPU.
* Seeds: the random topology seeds are `np.random.default_rng(20261017).integers(0, 2**31-1, 50)`,
  prefixed by 1491006541, 1, 42, 7, 2026. Point RNG: `default_rng(seed)`.
