# Index of `lab/`

`lab/` holds two kinds of code. Shared harness and analysis code is still maintained. Campaign
and method packages are frozen as they ran: their source hashes are recorded in the run
receipts, so they stay byte-identical even where today we would write them differently. Package
names follow the campaign that created them. Renaming would break those records.

The submitted method (S2fT, Codabench submission 629) is the `submission.py` inside
`submissions/final-629/learn2design-submission-CRlean-S2fT-final.zip`. The post-competition
pipeline (S2fTX) is in `.journal/day-review-20261011/fused2/` and the campaign-time fast exact solver in
`.journal/day-review-20261011/fastsim3/`; the solver's public release is
[difo](https://github.com/SebastianBoehler/difo).

## Harness and shared tools (maintained)

| Path | What it is |
|---|---|
| `experiment.py`, `experiment_context.py`, `experiment_scoring.py` | Run any optimizer on public 3×3 cases and score feasible endpoints (see `README.md`) |
| `campaigns/` | Campaign integrity primitives: Slurm and remote tasks, durable records, provenance |
| `analysis/` | Offline analysis, evidence graph, campaign audit |
| `doctor.py`, `research_context.py`, `smoke_clean_clone.py` | Repository freshness, provenance and clean-clone checks |
| `telemetry/` | Experiment instrumentation |
| `submission_clean/` | Regular-module build of a submitted policy |
| `tests/` | Tests for everything in `lab/` (run with `make test`) |

## Post-competition studies (maintained)

| Path | What it is |
|---|---|
| `transfer/` | Donor transfer to other design problems (code plus result data per family) |
| `mechanism/` | Physics of the deep designs |
| `realistic_noise/` | Deep designs under realistic losses and classical noise |
| `stability/` | Opto-mechanical stability and feedback cost |
| `finesse_check/` | Cross-check of the simulator against Finesse |
| `r3_replay/` | Replay of published Round 3 cases |
| `geometry/`, `basins/`, `structgen/` | Design-space geometry, basin and structure diagnostics |

## Frozen experiment protocols

| Path | What it is |
|---|---|
| `experiments/` | Numbered protocols `exp0xx`/`exp1xx`, each with its own source binding; the catalog in `research_artifact/catalog/` links each to its raw results |

## Frozen method families

Each family usually has a `*_method/` package (the optimizer), a `*_campaign/` package (how it was
run), and `*_package.py` / `*_validation.py` at this level (packaging and replay checks).

| Family | Idea |
|---|---|
| `block_basin_*` | Physical block basin search |
| `fifth_lane_*` | Feasible archive rescue with short Adam lifetimes |
| `gradient_de_*` | Gradient basins with differential-evolution challengers |
| `gradient_hop_*` | Gradient-guided basin hopping |
| `trust_basin_*` | Trust-region quasi-Newton basin search |
| `cma_population/` | Adaptive population proposals with native refinement |
| `nls/` | Fast start, then structural iterated local search |
| `qn_portfolio/` | Quasi-Newton portfolio in box coordinates |
| `landscape_search/`, `layout_search/`, `projected_search/`, `flight_search/`, `maturation_search/` | Search-policy studies |
| `architecture_search/`, `architecture_repair/`, `architecture_basin_repair/` | Architecture comparisons and their numeric repairs |
| `active_trajectory/`, `branching/`, `gentle_refinement/`, `night_refine/`, `native_refine_overnight/`, `refinement_clock/`, `reset_age/` | Refinement and restart studies |
| `correlated_proposals/`, `donor_structure/`, `corpus_*.py`, `basin_*.py`, `meta_actions.py` | Donor and start-proposal studies |
| `surrogate_pilot/`, `surrogate_followup/` | Offline loss surrogates |
| `parallel_*.py` | Parallel archive Adam comparison (EXP087) |
| `scalar_trace.py` | Call capture without editing the optimizer |

## Frozen campaign waves (by date)

| Path | When |
|---|---|
| `fixed_existing/`, `fixed_replication/`, `public_panel/`, `public_reference/` | September, early comparisons |
| `deadline_panel/`, `overnight_wave/`, `second_wave/`, `next_wave/`, `next_search/`, `followup_wave/`, `proposal_followup/`, `quota_dev/`, `probe_allocation/`, `stalled_chains/` | Late September waves |
| `fresh_pair/`, `fresh_panel/`, `fresh_panel_fu/`, `fresh_panel_h/` | Fresh-topology panels |
| `final_round_*` | Final-round lanes (October 1) |
| `october2_campaign/`, `october3_campaign/` | October 2–7 campaigns |
| `day_review_20261010/` | October 10 performance campaign |
| `sunday_*` | Sunday challengers and replacements |
| `round3_campaign/`, `round3_package/`, `round3_repeat/` | Round 3 confirmation and packaging |
| `rounds_visualization/`, `search_view/` | Teaching and offline views of retained runs |
| `round2.json`, `round2_usage.json` | Round 2 portal results and usage |
