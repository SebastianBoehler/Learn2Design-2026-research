# GraviTune optimizer baseline on differometor-fast (2026-10-21)

**Question.** Our S2fTX runs reach much deeper UIFO designs than the GraviTune dataset on every band (broadband
−0.83 vs −0.41 on our objective). GraviTune ran its own optimizer on plain differometor, so "deeper" mixes
method and compute. This baseline runs GraviTune's optimizer on our simulator at equal wall clock.

**Decision-changing check.** If GraviTune's optimizer, run on differometor-fast for the same 4 h / 2 h, reaches
S2fTX's depth on the R3 topologies, the gap was compute. If it stays near GraviTune's own dataset depths, the gap is
method.

Code: `.journal/day-review-20261011/fused2/gt_opt.py` (algorithm) and `gt_runner.py` (CLI and result.json as
`fused_runner.py`). Jobs: `fused2/gt_jobs.txt`. Tests: `lab/tests/test_gt_opt.py`. Config tabulation:
`docs/research/data/2026-10-21-gravitune-optimizer-configs.json`.

## 1. Where the optimizer comes from

The GraviTune campaign code is not public. Three sources pin it down:

- **Optimizer settings.** `/experiment_data` of all 5,901 dataset files (commit 75608e0), decoded with the dataset's
  `examples/h5_json.py`. The field meanings come from the dataset README.
- **The loop.** Differometor's public reference loop (README, `examples/voyager_optimization.py`, `uifo_optimization.py`
  at b0dc7c7) is written by the same authors. It uses raw init `U(-10, 10)`, `optax.chain(clip_by_global_norm(1.0),
  adam(0.1))`, tracks the best loss, and stops after a no-improvement patience. Its bounded map, `lo + (hi-lo)·sigmoid(p)`,
  matches dfbench's default unbounded mapping and the dataset's stored `best_parameters`.
- **NA-Adam noise.** dfbench `NAAdamGD`, the organisers' port, which takes the same noise fields.

### Settings that never vary

These are identical in all 5,901 files:

- `max_iterations` = 100,000
- `initial_guess_pool_size` = 1,000
- `loss_improvement_threshold` = 0

These are almost universal:

- `convergence_iterations` = 10,000 (5,881 files)
- `learning_rate` = 0.1 (5,434 files)
- `initialization_range` = 10 (5,694 files)
- no frequency sampling (5,524 files)
- `adaptive_learning_rate` off (5,465 files)

The fields that do vary mark three optimizer generations:

| generation | files | algorithm | clipping | noise | loss_mode |
|---|---:|---|---|---|---|
| no `optimizer_algorithm` field | 3,600 | plain Adam | 1.0 (field absent in older files) | – | – |
| `adam` | 2,025 | Adam | 1.0 | fields stored (0.08), not applied (assumed) | `full` on 664 files (re-optimisation) |
| `na_adam` | 276 | NA-Adam | 1.0 | 0.02–0.64, exponential, 5,000-iteration anneal, update injection, cap 0.25 from iteration 0 | – |

### Configs behind the best designs

Counts are runs by stored per-band loss. "Cold" means not warm-started.

| band | top 20 | top 200 | best |
|---|---|---|---|
| broadband, all runs | 18/20: `adam`, lr 0.1, clip 1, init 10, `loss_mode=full`, **all warm-started** | 172/200 same; 200/200 warm | −1.135, a re-optimisation of a pruned design |
| broadband, cold only | 16/20 no-field Adam (clip 1.0 or absent), 1 `adam`, 1 `na_adam` | 150/200 no-field Adam | −0.399 |
| post_merger | 20/20 no-field Adam, lr 0.1 | 158/200 the same config | −0.902 |
| supernova | 20/20 no-field Adam, lr 0.1, clip 1.0 (17) / absent (3) | 199/200 | −0.884 |
| cosmology | 20/20 no-field Adam | 200/200 | −0.887 |
| 29_166 (joint runs only) | 20/20 no-field Adam, clip 1.0 | 200/200 | −0.183 |

Per-run loss on single-band cold runs at lr 0.1, by generation:

| band | generation | runs | best | p10 | median |
|---|---|---:|---:|---:|---:|
| broadband | no field | 16,149 | −0.399 | 0.370 | 0.532 |
| broadband | `adam` | 11,262 | −0.263 | 0.498 | 2.597 |
| broadband | `na_adam` | 1,991 | −0.290 | 0.423 | 1.984 |
| post_merger | no field | 4,035 | −0.902 | 0.111 | 0.378 |
| supernova | no field | 2,829 | −0.884 | 0.014 | 0.466 |
| cosmology | no field | 2,067 | −0.887 | −0.420 | −0.200 |

**Choice (primary baseline):**

- plain Adam, lr 0.1, `clip_by_global_norm(1.0)`
- initial-guess pool of 1,000 raw vectors drawn from `U(-10, 10)`; the best one starts the run
- stop after 10,000 iterations without improvement (`loss < best − 0`), or at 100,000 iterations
- no LR schedule, no noise, the full frequency grid

Runs restart from a fresh pool until the budget is spent. This config is both the most common one (3,600 files plus
the 2,025 `adam` files, which differ only in metadata) and the strongest one:

- It produced every best band design.
- It produced the best cold-start broadband run.
- NA-Adam never beat it in the dataset.

The top broadband entries are not cold optimizer output. They are chains of warm-started re-optimisations from pruned
designs (`initialized_from` → `closeness_with_skip/0.5`), which no from-scratch baseline reproduces. NA-Adam
(`--set optimizer_algorithm=na_adam --set noise_std_start=0.64`) and the staircase LR are implemented as
options only.

## 2. Implementation notes and inferred semantics

- **Objective.** `differometor_fast.make_fast_objective(seed, jit_vmaps=True, band=…)`, the same core as the S2fTX
  runs. Its loss is the dfbench UIFO loss: sensitivity loss plus a squashed power penalty. The penalty is the same
  family as Differometor's `penalty/(1+penalty)`. Bounds are the competition bounds; GraviTune's
  `parameter_type_bounds` are not imported, because we optimise the competition problem.
- **Initialisation.** `U(-initialization_range, +initialization_range)` in raw (sigmoid pre-image) space, as in the
  Differometor README. This is **inferred**: the dataset says only "raw parameter initialization range".
- **Pool scoring.** The pool is scored through the logged `Objective.vmap_value` in fixed batches of `--pool-chunk 8`,
  and the pool counts against the budget. Batching only changes speed: the pool is scored either way and argmin
  picks the same row. 1000/8 needs no padding; with other sizes, padded rows are logged as evaluations.
- **Adam steps.** One logged `Objective.value_and_grad` per step, unbatched, as GraviTune did. No batched or
  fused-step extension is used in the primary baseline.
- **Staircase LR (option).** `lr·lr_reduction^k` at `lr_reduction_frequency` evenly spaced events over
  `max_iterations`. Inferred from the README ("number of decay events across optimization"); off in the baseline.
- **NA-Adam (option).** dfbench `NAAdamGD` semantics with the dataset's `noise_cap_start_iter=0`. Annealing runs over
  iterations of the current restart.
- **Untimed warm-up.** Compilation of `value_and_grad` and the pool batch shape happens before `start_logging`, as
  in dfbench algorithms.
- **Not reproduced (GraviTune-specific).** Frequency sampling (off in 94% of files), pre- and post-optimisation
  simplification, joint multi-band parameter rows, and warm-start chains.
- **result.json.** Same schema as `fused_runner.py`, with `optimizer='gravitune_adam'`, `gravitune_config`, and
  `gravitune_runs` (per restart: pool evaluations, pool best, iterations, best loss, stop reason). `best` and `curve`
  are the best **feasible** logged evaluation, as for S2fTX. `evaluations_total = eval_count`, since nothing is fused.

## 3. Smoke and reproduction results (CPU, M-series, this session)

Raw results: `docs/research/data/2026-10-21-gt-baseline-repro/*.json`. The core is differometor-fast
(perf-footprint checkout, band registry present), CPU float64.

**Smoke tests.** 90 s budget, pool 64, patience 50, so that restarts, pool scoring and convergence all fire.

| run | topology | seed | evals | evals/s | restarts | best |
|---|---|---|---:|---:|---|---:|
| bb-c1 | R3 c1 (98591154), broadband | 2026101701 | 557 | 6.2 | 3 (2 converged) | 2.066 |
| sn-c1 | R3 c1, supernova | 2026102001 | 536 | 5.9 | 3 (2 converged) | 4.678 |

Wall time is about 160 s against the 90 s budget. The difference is the untimed JIT warm-up, about 70 s on CPU.

**Reproduction on GraviTune's own topologies.** Each check uses the topology of the file that produced GraviTune's best
design for that band. Config is the full baseline (pool 1,000, patience 10,000). The cap is 12,000 evaluations: one
pool plus 11,000 Adam steps, the shortest possible GraviTune run. Results are compared with the per-run losses of that
same GraviTune file, which used the same optimizer on the same topology with different initial guesses.

| band / file | GT runs in file: best / median / max | ours seed 1 | ours seed 2 | percentile in GT file |
|---|---|---:|---:|---|
| broadband, 10b60aa3 `CDAGBFAHB-LSHSSLSSSLLS` | −0.399 / 0.43 / 3.72 (25 runs) | 1.144 | 1.725 | 72nd, 84th |
| post_merger, cfcc1720 `FGGFDBHDE-SSSLLSSLHSLS` | −0.902 / 0.27 / 2.34 (23) | 0.486 | 0.362 | 74th, 61st |
| supernova, f4338350 `BFHBDHDBA-SSLHLSSLLLSL` | −0.884 / 0.38 / 3.31 (16) | 0.482 | 4.102* | 63rd, >max |

\*supernova seed 2: the run's best total loss was 2.03 at an infeasible point. Its best feasible point is 4.10,
found at 445 s, so the run is a power-infeasible trap.

**Reading.**

- Single truncated runs land inside GraviTune's own per-run distributions, mostly in the 60th–85th percentile.
- None hits the rare negative run (1 in 16–25 per file) that GraviTune's best designs come from.
- All runs except supernova seed 2 were still improving when the evaluation cap stopped them; none reached the
  10,000-step convergence. GraviTune's runs ran to convergence, so they were at least as long.

This is consistent with a faithful reimplementation and does not reveal a defect. It is not a strong reproduction
claim: n = 2 per topology, truncated runs.

**Speed.** One unbatched `value_and_grad` costs about 0.2–0.4 s on CPU (2.5–4.3 evals/s with 4–6 concurrent
processes; 6 alone). At GPU speed, a 4 h budget should allow several GraviTune runs per topology. The runs'
`gravitune_runs` field will show how many.

## 4. Galvani job list

`fused2/gt_jobs.txt` has 30 command lines, run from `fused2/` with
`PYTHONPATH=<differometor-fast-bands>/src:<fused2>`:

- R3 c1–c10, broadband, 4 h, seed 2026101701 (`runs/gt-bb-cN`). Pairs with S2fTX seed 01.
- R3 c1–c10 on supernova and on 29_166, 2 h, seed 2026102001 (`runs/gt-<band>-cN`). Pairs with T1 arm A and arm B.

Suggested Slurm envelope, the same as T1: A100, `--time` budget + 50 min, `--mem=32G`.

**Readings (predeclared).**

- **Per pair:** Δ = S2fTX − GT.
- **Method dominates compute** on a grid iff the mean Δ ≤ −0.10 and ≥ 8/10 pairs favour S2fTX.
- **Compute explains the gap** iff GT on differometor-fast reaches within 0.05 of S2fTX on average.
- **Compute alone helps GT** iff GT's median here beats the dataset's per-run median for that band (broadband 0.53,
  supernova 0.47) by ≥ 0.2.
