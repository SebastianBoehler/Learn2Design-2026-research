# Learn2Design full campaign atlas

Generated from raw JSON; exact duplicate mirrors, local gates, smokes, debug artifacts, and preflights are excluded from scored-run statistics.

## Executive read

- **315 unique finite run-like artifacts** were catalogued; **314** are performance evidence across 35 experiment labels. Diagnostic replays remain in the catalog but not in score aggregates. 260 runs include quarter-clock feasible-loss curves.
- Campaign losses range from **0.345** to **5.410** (median **3.831**). These are heterogeneous topologies, clocks, and evidence classes, not one leaderboard estimate.
- The public optimized-design corpus contains **823 negative-loss designs** out of 29,650 (2.78%), with a best saved loss of **-0.399**.
- Parsed frozen paired gates with numerical deltas: 28 total, 11 passed, 17 failed, remainder informational/implicit.
- The official 4-hour `AdamGD` baseline is 1.1 +/- 0.3. Most of our short clocks are above it; some shared-checkpoint and selected-seed arms approach or beat it, but they are not submission-equivalent 10-topology evidence.

## Evidence inventory

| Evidence scope | Rows |
|---|---|
| development | 121 |
| fresh paired | 78 |
| shared checkpoint | 57 |
| submission-clock | 45 |
| validation | 13 |

| Method family | Rows |
|---|---|
| Adam-like | 135 |
| schedule/reset | 99 |
| population/search | 42 |
| geometry/constraint | 15 |
| semantic init | 12 |
| curvature/local | 6 |
| Weco candidate | 5 |

| Scored arm seconds | Rows |
|---|---|
| 45 | 29 |
| 60 | 2 |
| 90 | 9 |
| 120 | 18 |
| 180 | 15 |
| 300 | 92 |
| 600 | 48 |
| 900 | 15 |
| 1200 | 67 |
| 1800 | 13 |
| 3600 | 6 |

## Organizer challenge baselines

These are the exact values published in the challenge README and are the closest algorithm-level external comparison. They are aggregate 4-hour results; our shorter public-seed runs are plotted beside them for scale, not treated as paired tests.

| Algorithm | Type | Mean loss | SEM |
|---|---|---|---|
| AdamGD | gradient | 1.1 | 0.3 |
| NAAdamGD | gradient | 1.2 | 0.4 |
| OptaxSGDM | gradient | 1.2 | 0.4 |
| BFGS | gradient | 1.8 | 0.2 |
| LBFGSGD | gradient | 2.9 | 0.2 |
| PyCMACMAES | evolutionary | 4.1 | 0.1 |
| RandomSearch | global | 4.8 | 0.03 |

## Strongest multi-seed campaign groups (descriptive)

Sorted by raw mean loss. This table deliberately retains evidence scope and budget because cross-row ranking without them is misleading.

| Experiment | Algorithm | Scope | Budget s | n | Mean | SEM | Best |
|---|---|---|---|---|---|---|---|
| LEGACY | adam | development | 1200 | 2 | 0.611 | 0.006 | 0.605 |
| EXP-033 | continuation-a | shared checkpoint | 1500 | 3 | 1.002 | 0.370 | 0.568 |
| EXP-033 | full-reset | shared checkpoint | 1500 | 3 | 1.008 | 0.366 | 0.577 |
| EXP-033 | continuation-a2 | shared checkpoint | 1500 | 3 | 1.010 | 0.367 | 0.561 |
| EXP-036 | semantic-overlay-adam-0.2 | fresh paired | 3600 | 3 | 1.105 | 0.414 | 0.684 |
| EXP-047 | fixed-reset20-reset60-archive-adam-0.2 | fresh paired | 1200 | 10 | 1.244 | 0.340 | 0.462 |
| EXP-048 | dynamic-reset20-archive-evidence-adam-0.2 | fresh paired | 600 | 3 | 1.406 | 0.219 | 1.057 |
| EXP-051 | submission-archive20-archive60-adam-0.2 | development | 1200 | 10 | 1.577 | 0.455 | 0.424 |
| EXP-028 | midpoint-moment-reset-adam-0.2 | shared checkpoint | 1500 | 3 | 1.729 | 1.142 | 0.408 |
| EXP-036 | random-base-adam-0.2 | fresh paired | 3600 | 3 | 1.731 | 1.237 | 0.384 |
| LEGACY | scheduled-adam | development | 600 | 2 | 1.753 | 1.009 | 0.744 |
| EXP-028 | prewarmed-fixed-adam-0.2 | shared checkpoint | 1500 | 3 | 1.834 | 1.091 | 0.704 |
| EXP-041 | submission-clock-reset20-reset60-adam-0.2 | submission-clock | 1200 | 3 | 1.836 | 1.072 | 0.545 |
| EXP-030B | squeezer-angle-gauge-recenter | shared checkpoint | 1200 | 3 | 1.851 | 1.101 | 0.657 |
| EXP-049 | fixed-reset20-archive80-adam-0.2 | fresh paired | 600 | 5 | 1.898 | 0.624 | 0.631 |
| EXP-037 | submission-clock-random-base-adam-0.2 | submission-clock | 300 | 3 | 1.986 | 0.172 | 1.810 |
| EXP-047 | fixed-reset20-reset60-current-adam-0.2 | fresh paired | 1200 | 10 | 2.007 | 0.511 | 0.475 |
| EXP-043 | submission-clock-reset20-reset60-adam-0.2 | submission-clock | 1800 | 3 | 2.022 | 1.030 | 0.687 |

## Convergence and late learning

A `meaningful late gain` is preregistered here as an improvement greater than 0.05 loss units between the 75% checkpoint and the final checkpoint. Quarter-clock resolution cannot detect short phase transitions between checkpoints.

| Arm seconds | Curves | Mean late gain | Median late gain | Fraction >0.05 |
|---|---|---|---|---|
| 90 | 9 | 0.056 | 0.051 | 55.6% |
| 120 | 18 | 0.101 | 0.068 | 55.6% |
| 180 | 11 | 0.304 | 0.175 | 72.7% |
| 300 | 80 | 0.211 | 0.022 | 45.0% |
| 600 | 46 | 0.330 | 0.103 | 56.5% |
| 900 | 15 | 0.147 | 0.000 | 26.7% |
| 1200 | 67 | 0.249 | 0.023 | 38.8% |
| 1800 | 12 | 0.214 | 0.001 | 25.0% |
| 3600 | 6 | 0.020 | 0.000 | 16.7% |

## Frozen paired gates

| Experiment | Candidate | Pairs | Wins | Mean delta | SEM | Passed |
|---|---|---|---|---|---|---|
| EXP-021 | feasible-linesearch-adam-0.2 | 3 | 0 | 1.049 | 1.049 | False |
| EXP-023 | perturbed-walkers-adam-0.2 | 3 | 2 | 0.160 | 0.416 | False |
| EXP-024 | cold-hot-filter-restoration-adam-0.2 | 3 | 0 | 0.141 | 0.097 | False |
| EXP-025 | history-orthogonal-kick-adam-0.2 | 3 | 2 | 0.131 | 0.143 | False |
| EXP-026 | stagnation-moment-reset-adam-0.2 | 3 | 1 | -0.027 | 0.265 | False |
| EXP-027 | midpoint-moment-reset-adam-0.2 | 3 | 2 | -0.459 | 0.243 | True |
| EXP-028 | midpoint-moment-reset-adam-0.2 | 3 | 3 | -0.105 | 0.096 | True |
| EXP-029 | standalone-prefix20-reset60-adam-0.2 | 3 | 2 | -0.109 | 0.142 | True |
| EXP-030 | full-reset | 3 | 2 | -0.995 | 0.839 | True |
| EXP-030B | squeezer-angle-gauge-recenter | 3 | 1 | 0.122 | 0.165 | False |
| EXP-031 | penalty-homotopy-prefix20-reset60 | 3 | 1 | 0.285 | 0.838 | False |
| EXP-033 | full-reset | 3 | 2 | 0.001 | 0.006 | False |
| EXP-034 | semantic-overlay-adam-0.2 | 3 | 3 | -1.478 | 0.844 | True |
| EXP-035 | semantic-overlay-adam-0.2 | 3 | 2 | -0.630 | 0.665 | True |
| EXP-036 | semantic-overlay-adam-0.2 | 3 | 1 | -0.626 | 0.825 | False |
| EXP-037 | submission-clock-semantic-overlay-adam-0.2 | 3 | 1 | 0.972 | 1.045 | False |
| EXP-039 | submission-clock-pool2-commit-adam-0.2 | 2 | 0 | 1.152 | 0.973 | False |
| EXP-040 | submission-clock-adam-0.2-guarded-lbfgs15 | 3 | 2 | -0.593 | 0.367 | False |
| EXP-041 | submission-clock-reset20-reset60-adam-0.2 | 3 | 2 | -0.241 | 1.877 | True |
| EXP-041 | submission-clock-reset20-reset60-adam-0.2 | 3 | 3 | -0.973 | 0.618 | True |
| EXP-042 | submission-clock-progressive-multistart-adam-0.2 | 2 | 0 | 1.514 | 0.110 | False |
| EXP-041 | submission-clock-reset20-reset60-adam-0.2 | 3 | 3 | -0.960 | 0.498 | True |
| EXP-043 | EXP-043-second-reset-ablation-candidate | 3 | 1 | 0.938 | 2.151 | False |
| EXP-045 | EXP-045-event-scheduler-screen-candidate | 3 | 0 | 1.217 | 0.428 | False |
| EXP-046 | EXP-046-archive-reanchor-screen-candidate | 3 | 2 | -0.179 | 0.135 | True |
| EXP-047 | EXP-047-archive-reanchor-confirmation-candidate | 10 | 5 | -0.763 | 0.469 | False |
| EXP-048 | EXP-048-dynamic-archive-timing-candidate | 3 | 2 | -0.824 | 1.065 | True |
| EXP-049 | EXP-049-fixed-archive-timing-candidate | 5 | 3 | -0.142 | 0.361 | False |

Negative paired delta favors the candidate. A lower final mean is not sufficient when a gate also requires a causal mechanism, feasibility, timing, or submission-clock invariant.

## What the PRX paper does and does not provide

The referenced PRX paper is closely related, not unrelated: it introduces the UIFO representation and **Urania**, a pool-based hybrid local-global search using thousands of initial designs, 1,000 parallel adapted-BFGS optimizations, Boltzmann-weighted donor selection, noise to escape local minima, solution replacement, and topology simplification. It reports roughly 1.5 million CPU-hours and 50 designs that beat optimized human topologies.

It is **not a directly plottable benchmark score** for this competition. It uses FINESSE/PyKat, target-specific frequency ranges, 100 frequency points, its own loss/penalty definition, and a vastly different compute regime. Therefore its numerical sensitivity/volume gains must not be overlaid as if they were Learn2Design four-hour losses.

The competition's statement that negative losses are expected uses the paper as physical motivation: automated discovery can outperform the best human reference. The stronger same-scale evidence is the supplied current-format design corpus: 823 saved broadband designs already evaluate below zero, although those rows are optimized designs rather than timed algorithm trials.

## Main conclusions

1. **Adam 0.2 remains the robust submission-clock incumbent.** Many alternatives win isolated seeds, but most frozen multi-seed gates fail on mean robustness, feasibility, or transfer.
2. **Five-minute results are useful filters, not final rankings.** Several curves still improve materially in their last quarter, and the topology variance is larger than many candidate effects.
3. **Longer clocks help, but returns are irregular.** The data show plateaus and occasional late jumps rather than smooth convergence; the PRX Urania traces describe the same qualitative phase-transition behavior at a much larger scale.
4. **Negative loss is real headroom, not an expectation for every run.** Reaching it likely requires basin diversity plus deep local refinement, not simply increasing one Adam entropy/noise coefficient.
5. **Shared-checkpoint wins cannot be confused with submission performance.** They reveal mechanisms; only standalone, target-clock-compliant fresh-seed runs support submission decisions.

## Files

- `run_catalog.csv`: one row per unique scored artifact.
- `experiment_summary.csv`: grouped loss/feasibility/late-gain statistics.
- `paired_gates.csv`: normalized frozen paired gates.
- `official_baselines.csv`: challenge README reference values.
- Figures `01`-`04`: campaign overview, dynamics, design frontier, and paired effects.

## Sources and comparability

- Challenge baseline values and zero-loss interpretation: `README.md`, Baselines section.
- Current-format optimized-design corpus: `dataset/dataset.h5` and `dataset/README.md`.
- Scoring contract: `docs/scoring.md`.
- Krenn, Drori, and Adhikari, *Digital Discovery of Interferometric Gravitational Wave Detectors*, Phys. Rev. X 15, 021012 (2025), DOI 10.1103/PhysRevX.15.021012.
