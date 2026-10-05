# Lane 3: existing-data future-progress calibration

Finish by **October 1, 10:00 Europe/Berlin (08:00 UTC)**. This lane uses retained
local telemetry; it needs no simulator runs, GPU allocation or controller change.
Planning has only inspected source/raw identities and reconstructed cutoff labels.
No predictor was fitted. Root owns the two overnight experiment lanes and their
authorized telemetry retrieval.

## Decision and admitted data

Question: do simple, frozen rules describe the remaining improvement of an
unchanged policy, and how often would a pessimistic forecast miss later gains?
This estimates fixed-policy progress, not the value of restarting, switching
policy or reallocating a chain. A favorable forecasting result does not license
an allocation controller.

The [cohort receipt](../../../run_data/overnight-20260930/analysis-plan/cohort-manifest.json)
binds every raw path, SHA, base, seed, policy identity and reconstructed endpoint.
Reproduce with `.venv/bin/python run_data/overnight-20260930/analysis-plan/inspect_cohorts.py`.

| Cohort | Usable now | Treatment |
|---|---|---|
| Historical rank4, EXP092–095, topology377–382 | Six full four-hour traces; six bases; eighteen cutoff rows | Primary historical calibration. All four executed optimizer/wrapper/worker/phase modules match the earlier forecast audit, including newly checked382 |
| Exact current N366, F1/F2/F3 and F1/F3 repeats | Five traces; three bases; fifteen cutoff rows | Separate current-policy calibration and repeat sensitivity. All share package SHA3a12230a… and the same executed algorithm fork |
| EXP098/101/105/109 records named rank4 | Eight retained traces | Excluded: execution worker/fork changes; no pooling because their method label matches |
| Official Round2 | Six sampled checkpoint summaries per run | Excluded from exact forecast labels: upper bounds and unreleased full trajectories/policies |
| Donor endpoints, R/S/Q and incomplete runs | Useful for other questions | Excluded from this lane's calibration cohort |

These eleven runs supply **nine base groups**, not33 independent examples.
Historical and current-N cohorts stay separate. Neither is an outcome-blind
sample of the hidden challenge law. Repeats and adaptively selected cases remain
visible in the results; this is a small diagnostic, not a generalization guarantee.

## Frozen extraction contract

Use cutoffs t=3,600/7,200/10,800s, endpoint T=14,400s and history window900s.
q(t) is the minimum finite physically feasible logged loss with seconds<=t.
Features contain only events at/before t:

1. q(t), in the original signed loss units.
2. q(t−900)−q(t), the prior fifteen-minute incumbent gain.
3. Physically feasible fraction among logged evaluations in (t−900,t].
4. Logged evaluated-point count in that window divided by900s.
5. Remaining fraction (T−t)/T.

Label y=q(t)−q(T), the nonnegative gain from continuing the actual full policy,
including its scheduled selection/kicks/decay. Keep q(T) as an audit label only.
Do not use final loss, best-time, total evaluations, future phase logs, finalization
status, topology ID, run/source identifiers or any future window as features.
Source/hardware/seed/base fields are provenance or grouping fields. Keep signed
q; do not log-transform it or replace feasibility with an algorithmic merit.

If no feasible point exists by a cutoff, mark that row unforecastable and report
it; do not fill q with a sibling outcome. Incomplete horizons are censored, not
zero-gain labels. The current admitted thirty-three rows all have usable q values.

Group all cutoffs/repeats by base_hash. If a newly admitted branch shares a
recorded parent/fork with another base, join that lineage group too. For scoring,
average repeats within each base/cutoff, then weight bases equally. Report the
individual rows alongside the aggregate. Never split rows or adjacent cutoffs
randomly between calibration and evaluation.

## Initial analyses, using existing data only

Use these three rules; no neural model, feature search or tuned curve family:

- Zero future gain: prediction0.
- Recent-rate extrapolation: max(0, q(t−900)−q(t))×(T−t)/900.
- Cutoff-specific cohort mean gain: average each calibration base's observed
  gain at that cutoff, then average those base means. For retrospective checks,
  leave one complete base out; recompute the statistic on the remaining bases.

For each cohort and cutoff report held-out MAE, RMSE and bias (prediction−truth)
in original loss units, per-base residuals and repeat sensitivity. A tiny cohort
does not support calibrated confidence intervals or a reliable nominal90%
prediction coverage claim; show counts and errors directly. Do not select a
winning rule using these results and relabel that choice as a held-out finding.

At diagnostic gain thresholds .001/.01/.05, show false negatives
(predicted gain<threshold, observed gain>=threshold), their denominators and
total missed gain. Also report the special plateau rows with prior900s gain
<=1e−6 but later gain>=threshold. Thresholds are fixed diagnostics, not official
stopping gates. Case378 at2h and381 at3h are known plateau examples, not fresh
confirmation. Test prefix invariance: truncating raw exactly at t must leave
every feature byte-identical; changing post-t rows cannot change those features.

## Optional prospective check on tonight's three exact-N arms

Before the new outcomes are available, root binds the three assigned topology/base
hashes, optimizer seeds, exact N package/fork, runtime, budget and local telemetry
paths in a dated receipt. Admission follows that manifest, including failed or
incomplete arms; it cannot depend on which endpoints look promising. Verify
that the planned native arms execute the current N identity. Native+refinement
arms are a different policy and stay outside this forecasting test.
Check prospective bases/lineages against both existing cohorts. A reused base
is repeat confirmation, not fresh topology evidence; label it accordingly.
The [planning overlap check](../../../run_data/overnight-20260930/analysis-plan/prospective-overlap.json)
finds no O1/O2/O3 base in either admitted cohort; their context receipt reports
zero evaluations. This records the fixed draws and does not redraw them.

Freeze this extraction contract and all three rule formulas, plus numeric
current-N cohort-mean constants from the existing five runs/three bases, before
seeing the three new endpoints. Historical rank4 data do not supply those N
constants. No refitting after the new results arrive. Store the freeze SHA/time.

As root retains local prefixes at1/2/3h, write prediction receipts with input
SHA, cutoff, extracted features, each frozen prediction and creation time. This
analysis reader only consumes local receipts and never touches remote jobs.
Prefer recording predictions before that arm's four-hour endpoint is available;
if telemetry arrives only afterward, state that the rule was prespecified but
the predictions were calculated retrospectively. Do not claim live forecasting.

After completion, compare all nine planned cutoff predictions against the three
strict four-hour feasible endpoints. Report prospective errors/missed-gain counts
separately from the existing-data leave-base-out tables. Failed finalization can
coexist with usable raw science; unresolved source/time/endpoint reconstruction
stays an explicit missing result. Do not average away an unobserved branch.

## Deliverable and time box

1. Before the first new endpoint: source/cohort receipt, cutoff CSV, rule freeze
   and numeric current-N constants. Complete historical/current retrospective
   baseline checks while the GPU lanes run; no new experiment is needed.
2. By09:35 Berlin: seal which prospective terminal receipts are present and
   reconstruct their endpoints; preserve pending/failed rows explicitly.
3. By09:45: save `lane3-results.md`, `forecast-rows.csv`, `calibration.json`, and
   two plots: predicted versus observed gain by cutoff/cohort, and missed-gain
   counts with denominators. Include exact source hashes and reproduction command.
4. At10:00: answer whether any frozen simple rule beats zero-gain error without
   concealing late-gain misses, and whether that conclusion survives the three
   new N cases. If telemetry is incomplete, publish the existing-data result and
   the exact prospective gap. No controller, submission change or extra launch.
