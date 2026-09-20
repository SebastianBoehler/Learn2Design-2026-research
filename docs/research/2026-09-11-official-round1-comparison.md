# Official Round 1 comparison and next decisions

Submission213 was uploaded to Round2 at09:06CEST on September11 with the
unchanged qualified EXP112 archive. The portal recorded it as Submitting.
Its new method has no official Round1 result; the released s_boehler results
refer to the old submission. Never place development means on that leaderboard.

## Data and plots

The user supplied the [official release](https://github.com/artificial-scientist-lab/Learn2Design-2026/tree/0e204134508073a1202aaca3cf0c7c5101e10d2b/competition_data/round1).
Pinned commit0e204134508073a1202aaca3cf0c7c5101e10d2b includes43participants,
430finalruns and2580checkpoints. Data retained in
`run_data/round1-release-20260911/`; retrieval.json records hashes.
All five CSVs match the release manifest. Its README hash is stale after the
later documentation-only commit; the numerical files match.
All43means and sample SEMs were reconstructed from individual final run scores.

Artifacts: `research_artifact/evidence/round1-comparison-20260911/` contains
interactive index.html, five-page comparison.pdf, five PNG/SVG figures and a
validation receipt. Rebuild with the two scripts in
`research_artifact/tools/round1_comparison/` using the project .venv Python.

## What the data establish

| Participant | Rank | Mean final loss | Mean evaluations |
|---|---:|---:|---:|
| jagarwal | 1 | 0.01967437 | 140135.2 |
| giannischalk | 2 | 0.07087095 | 139852.6 |
| seament | 3 | 0.17141277 | 59393.3 |
| bohanlyu | 4 | 0.17975923 | 140144.0 |
| s_boehler, old submission | 31 | 0.88583737 | 56433.1 |

Rank4 beats our old method on all ten matched topologies. Run2 loss3.75750744
versus0.15082384 contributes51.0805% of the total paired gap. Excluding it
would leave our nine-run mean0.56676292: the deficit is broad, with an
additional worst-run penalty. This exclusion is diagnostic, not a score change.

Rank4's reported checkpoint means are0.33417282 at1h,0.25356657 at2h,
0.20336607 at3h and0.17975923 at4h. Its final two hours still matter.
The winner's1h reported mean0.12652850 is below rank4's exact final mean.
The winner and rank4 use almost identical mean evaluation counts but achieve
very different outcomes. Rank3 uses far fewer evaluations than rank4 yet has
a slightly better final mean. Throughput alone cannot explain the ordering.
These observations do not identify the winning implementations or prove a
particular initialization, replacement or optimizer mechanism caused the gains.

## Precision and interpretation

Early checkpoint values can be sampled upper bounds on the true best feasible
loss. Missing feasible samples stay missing; final organizer fallback scores
remain as published. Lines only connect six reported checkpoints. SEM across
ten shared topologies is not a paired significance test. The loss can be
negative; compare absolute scores and paired deltas, not physical-gain ratios.
Round1topologies are retired; later rounds use different hidden topologies.

## What convergence can suggest about the methods

The first published point is15minutes, not initialization. Low early loss can
reflect donor/learned starts, screening many candidates, effective fast local
optimization, or a combination. Our exact old source uses one random start and
archive reanchoring; the inspected public reference uses donor screening and a
population. This code evidence supports that explanation for our reference
comparison. It does not establish that every high-ranked participant used donors.

Execution patterns provide weaker evidence: jagarwal, bohanlyu and bamba each
average roughly9.7evaluations/second and every one of their ten final evaluation
counts is divisible by8. This suggests compatible batched evaluation structures,
not a unique optimizer, exact population size or shared source. giannischalk has
similar throughput but its counts do not share that divisibility pattern.

All ten bohanlyu best-result times fall between232.3and239.8minutes, consistent
with useful refinement almost to the deadline. jagarwal reaches the eventual
best in five of ten runs by30minutes while continuing each run to240minutes.
That supports heterogeneous progress: some topologies are solved early, others
need later exploration/refinement. It does not show restarts or certify optimality.
Bamba best times cluster near60minutes for seven runs and184minutes for two;
scheduled phases are a plausible hypothesis, not a recovered algorithm.
Seament's objective durations all cluster near225–226minutes; planned early
stopping or a reserved buffer is plausible, but the release does not explain why.

The next useful instrumentation is loss before local optimization, loss after
screening, best/median candidate quality, feasible count, and progress on both
wall-clock and evaluation-count axes. Those measurements can separate starting
quality, breadth, throughput and update quality. Six aggregate checkpoints alone
cannot recover Adam hyperparameters, restart mechanics or learned components.

## Next-round priorities

### Reuse the released topologies as a development benchmark

The release supplies all ten topology seeds and optimizer seeds in seeds.csv.
Reconstructing the official instances also requires matching the generator and
objective version/configuration; seed equality alone is insufficient. Verify
the generated instance identities before labeling a replay the official panel.

Published scores can serve as fixed historical comparators, avoiding a fresh
reference run for every exploratory variant. Official H100 wall-clock results
are not matched controls for our A100 runs, and early published losses can be
sampled upper bounds. Do not infer a precise speed conversion or promotion from
small historical differences. A reusable local prefix baseline for frozen
submission213 on a fixed panel would isolate variant comparisons more cheaply;
reuse it while relevant source/runtime conditions remain compatible. This local
cache and the official historical scores answer different questions.

Use the public ten as an explicitly exposed development set. Tune and select
there, then freeze the shortlist and compare it with the incumbent on fresh
held-out topologies at the full budget. Do not repeatedly inspect/tune against
the held-out set or encode topology-specific answers into the method. A1h pass
over ten cases costs10scored GPU-hours for one method, versus20for candidate
plus a reference on every pass; setup is additional. A smaller preregistered
screen followed by the full public panel may be more economical. No replay or
local baseline is launched by this methodological note.

### Retrospective calibration of fast screening

Across43official methods, rank correlation with final mean-score ordering is
0.7613at30minutes and0.8955at60minutes. Both early top-ten lists contain9of
the eventual top ten; both early top-five lists contain all eventual top five,
though their ordering differs. These are descriptive, retrospective results
averaged over10topologies, not validated error rates for screening closely related
variants on a smaller panel. Receipt: early-signal-calibration.json in the plot
artifact directory; reproducible with early_signal.py alongside the plot scripts.

Our own EXP109 is a direct warning against a strict early-loss gate. On387,
candidate-minus-native is+0.02173959at1h and-0.05399008at4h. On388it is
+0.00083855at1h and-0.00777006at4h. Both early orderings reverse; these
were the qualified method's reference comparisons. A small1hdeficit cannot
reject this intervention. By2hboth candidate comparisons are favorable.

Use30minute/1hour matched prefixes to screen broad early-search ideas, identify
large consistent deficits, feasibility problems and overhead across multiple
topologies. Record absolute loss, interval progress and paired breadth/worst harm.
Keep ambiguous near-ties and hypotheses with inactive late events out of an
automatic rejection rule. Confirm shortlisted variants with full4hour paired
runs on fresh topologies. Preserve the nominal schedule; compressing4hours of
events into1hour defines a different algorithm. This guidance does not modify
any existing frozen experiment's gates or authorize a new launch.

1. Preserve submission213 as the qualified checkpoint. Reject EXP113's tested
   survivor-retention variant; its one-topology full-budget comparison was worse.
2. Finish exact EXP113/114terminal retention/accounting once cluster connectivity
   returns. Latest09:10bounded capture still timed out at SSH banner exchange;
   unknown state is not launch authority or evidence of failure.
3. Use released per-topology curves to distinguish broad quality deficits from
   occasional poor basins and to calibrate short-horizon triage. The winner's
   early performance motivates investigating initialization/search quality, but
   choosing a specific intervention needs source or mechanism evidence first.
4. The next bounded run priority remains an independent full-four-hour mixed
   versus native comparison, at most two GPUs and one fresh matched topology.
   EXP115is unlaunched; its stale deadlines must be prospectively revised and
   frozen after predecessor closure before launch. Do not substitute a shortened
   prefix and call it endpoint confirmation. No changes to existing frozen runs.
5. Use retired official topologies only for explicitly labeled retrospective
   diagnosis; preserve fresh unseen topologies for selection and confirmation.
   Do not spend a large ten-topology replay merely to estimate a historical rank.
