# Transfer testbeds: optics first, quantitative finance as a stress test (October 19, 2026)

Proposal, nothing run yet. Question: is "archive of solved instances → donor transfer → prior-ranked
audition → parallel gradient refinement on a fast exact simulator" a general method, or specific to
the Learn2Design UIFO family? Evidence so far comes from one family (see
[fast-simulator findings](2026-10-17-fast-simulator-findings.md), [pruning study](2026-10-19-pruning-study.md)).

## What must hold for a family to be a fair test

1. Finite, informative gradients (GADE failed with about 84 % nonfinite update-gradient entries).
2. Fast exact steps. In the UIFO runs about 5× more evaluations moved mean loss by −0.079 (SE 0.022).
3. Several basins, so the initializer matters. A single-basin family cannot show transfer.
4. A shared component vocabulary or symmetry across instances, so donors can be mapped.
5. A faithful simulator. The pruning study found "depth" from open circulator ports, an unphysical
   noiseless artefact. Every family needs a fidelity check before any depth claim.

## Optics plan

Primary metric: wall-clock to reach a fixed loss threshold, and lock rate (fraction of runs reaching
the threshold), at equal compute against cold start. Pair by topology and optimizer seed; keep topology
and optimizer seeds separate.

| Step | Family | What it tests | Check before running |
|---|---|---|---|
| O1 | Larger UIFO grids or other targets in differometor | Does a size-3 archive transfer upward? Archive-size curve: 0, 8, 24, 48 donors | See "Installed differometor" below. Close to the challenge, so use it as a sanity check and ablation, not as the generality claim |
| O2 | Second optics family with a different vocabulary (Gaussian-beam/cavity design or JAX adjoint photonics) | Transfer by component vocabulary, not by the UIFO library | Find a differentiable simulator with a parity reference; confirm gradients are finite at random starts |
| O3 | Quantum-optics graphs (PyTheus-type) | Same pipeline on Krenn-lineage problems | Same two checks |

Controls at equal compute: cold start; random restarts; the library with shuffled donors (separates
"transfer helps" from "more compute helps"); library without symmetry augmentation.

Predeclared reading: transfer is supported on a family only if the library arm beats cold start on
time-to-threshold and lock rate, with the shuffled-donor control showing no comparable gain. If gains
appear only in evaluations per second, report "fast simulators help", not "the pipeline generalises".
Depth is earned on the new instance; transfer is expected to change lock rate and time-to-lock.

Fidelity audit for every family: compare the best designs against a higher-precision or independent
evaluation, and inspect them for unphysical component states (open ports, saturated bounds).

### Installed differometor (checked October 20)

Checked in `.venv` (differometor 0.0.5, dfbench 0.3.3) and `~/Documents/GitHub/differometor-fast`.

- **Sizes.** `differometor.setups.uifo(size, ...)` and `dfbench.UIFOProblem(size=...)` take any grid
  size; the docs say 50–250+ parameters depending on size. Sizes beyond 4 are not exercised anywhere
  in the repo.
- **Archive.** `dataset/dataset.h5` holds 28,863 size-3 setups on 11,678 topologies (loss min −0.399,
  median 0.702) and only 787 size-4 setups on 759 topologies (min −0.155, median 1.439). A size-4
  library therefore does not exist; a size-4 test would be transfer from size 3 to a nearly empty
  target, with a weak size-4 reference.
- **Fast simulator.** Verified for `UIFOProblem(size=3)` with `sensitivity_qamplfreq_noise` only
  (`differometor-fast` README). Size 4 has no parity check; that is a precondition for O1 at size 4,
  and its sparse-LU ordering and fill statistics change with the grid.
- **Other targets.** The fast simulator is verified on 26 GraviTune frequency bands at size 3
  (19 with every engine, 7 reaching ≤ 10 Hz with the dense fallback only). `VoyagerProblem`,
  `VoyagerTuningProblem` and `ConstrainedVoyagerProblem` also exist, with fewer parameters.
- **Reading for O1.** Two variants fit: (a) size 3, new frequency band, a library from the broadband
  objective (same topologies and simulator, different loss landscape); (b) size 4, which needs a parity
  run first. Both remain in the competition's simulator and vocabulary. Neither supports the claim that
  the method generalises; O2 and O3 are the generality test.

## Quantitative finance: candidate problems, best fit first

Finance fails criterion 5 by default: a backtest is one noisy draw of a nonstationary process, and picking
the best of many chains is a multiple-testing procedure. So rank problems by whether the "simulator" is a
defined model (deep optimum is meaningful) rather than historical data.

| Rank | Problem | Why it fits | Main risk |
|---|---|---|---|
| F1 | Stochastic-volatility calibration (Heston, rough vol) to daily implied-vol surfaces | Deterministic differentiable objective (adjoint/AAD through FFT or COS pricing), multimodal, one instance per day, so yesterday's solution is a donor | Warm-starting is already standard practice; the baseline is Levenberg–Marquardt with multi-start |
| F2 | Strategy or execution tuning in a synthetic market with a planted optimum (known generative process, simulated order book) | Ground truth is known, so overfitting and artefact exploitation are measurable exactly; the closest finance analogue of the physics setting | Synthetic results say little about real markets; use it to validate the method, not to claim edge |
| F3 | Portfolio construction with nonconvex terms (cardinality, turnover, CVaR) across many universes or windows | Analytic gradients, cheap steps, donors from similar universes | Convex relaxations may already solve most of it |
| F4 | Optimal execution with nonlinear impact (Almgren–Chriss variants) | Small, differentiable, many instances | Model risk dominates |
| F5 | Parametric strategy families on historical data with soft positions and a smooth cost model | Large library of families, fast backtester | Highest overfitting exposure; do last |

Evaluation protocol for any finance test, fixed before the first run: walk-forward or purged
combinatorial splits; selection among chains reported with a deflated Sharpe or equivalent correction;
random-restart baseline with the same trial count; no claim from in-sample numbers.

F1 benchmark and baseline: the objective is a deterministic fit to a surface, so the benchmark is
calibration error (RMSE in implied vol) at a fixed pricing-call budget. The baselines to beat are
(i) Levenberg–Marquardt from a default start, (ii) LM with multi-start, (iii) yesterday's solution as
a warm start with no library. The new arm is the donor library plus audition plus parallel gradient
refinement. Primary metrics: pricing calls to a fixed RMSE and the fraction of days reaching it. Data
needs to be settled first (own surfaces versus public ones); this is not yet decided.

Recommended order: F2 first (validate the method where truth is known), then F1 (strongest structural
match to donor transfer), then F3. Skip F5 unless F1–F3 show transfer.

## Open decisions

- Which O1 sizes and objectives exist in the installed differometor (verify before budgeting compute).
- Whether the finance track uses the user's C backtesters or a JAX/NumPy synthetic simulator for F2.
- Compute is not requested here; any cluster use needs a specific campaign request.
