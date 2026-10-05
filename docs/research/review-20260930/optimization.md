# Statistical optimization and meta-learning review

September 30, 2026. Independent PhD optimization perspective. This is an analytical
role, not an impersonation or an endorsement by a named scientist. Read-only
scientific review: no Objective calls, training, resource inspection, cleanup,
submission change or existing implementation edit. Shared review window:
13:32:40–15:32:40 UTC. Main findings saved at approximately 14:08 UTC.

## Decision-changing conclusions

1. **N remains the better observed complete policy on the latest N/R panel.**
   The five paired outcomes cover three topologies, not five independent cases.
   Repeated ordering survives; a stable effect size does not. The original F1
   N-minus-R margin is −.401475, the repeat margin −.019444. F2's margin is
   −.002567 and has no second seed. Neither this panel nor the retired Round 2
   data identifies the hidden topology law or predicts a leaderboard place.
2. **The initial evaluated N/R pools are effectively controlled, but their
   continuation states are not.** All five pairs have identical feasibility for
   the first 1,024 scored samples; four have byte-equal losses, and F1 differs
   at one value by 8.88e−16. This rules out unequal initial evaluated-pool quality
   as the explanation of those five contrasts. It does not isolate refinement,
   selection, optimizer clocks, opportunity cost or numerical trajectory effects.
3. **An inherited EXP079/080 explanation is overstated.** EXP080 does not
   establish that horizon explains EXP079's different full-action winner.
   The action sets differ; the omitted current-start 240-second cell matters.
4. **Donors contain useful endpoint and limited parent-child response labels.**
   They do not contain validated intervention values. The 2,171 declared child
   links originate from only eleven distinct parent hashes. Counting child rows
   as 2,171 independent starting-state examples would inflate the evidence.
5. **Early data remain useful, but ranking correlation is insufficient for
   elimination.** Round 2's strong correlation of participant means hides an
   eventual topology winner ranked 36/60 at the published 30-minute checkpoint.
   This is a counterexample to a universal early merit rule, not a ban on
   adaptive allocation or a tested within-policy scheduler.

## Correcting the EXP079/080 causal story

The [original EXP080 report](../../../research_artifact/evidence/reports/exp080_state_retention_interaction_2026-09-03.md)
says the 240-second horizon is sufficient to recover the EXP065 rescue ordering
and explain the EXP079 mismatch. The narrowly supported part is that rescue
beats archive with both reset and retained state in EXP080's selected two-action
comparison. The explanation of the full EXP079 winner remains unresolved.

| Topology | EXP079 archive, 90s | EXP079 rescue, 90s | EXP079 current, 90s | EXP080 reset archive, first 90s | EXP080 reset rescue, first 90s |
|---|---:|---:|---:|---:|---:|
| 174 | 4.439267 | 4.353213 | **1.877920** | 4.446766 | **4.436093** |
| 176 | 3.296706 | 3.180750 | **3.045433** | 3.481855 | **3.385803** |

Rescue already beats archive at 90 seconds in both experiments. EXP079's current
start beats both on these cases. EXP080 omits current entirely, while EXP079
compares five starts. Hence there is no archive/rescue ordering discrepancy here
for a longer horizon to repair. Full action-set ranking and a two-action contrast
are different estimands. A matched current-start continuation to 240 seconds is
the missing counterfactual. Its outcome cannot be supplied by the rescue/archive
logs. The five-action 90-second screen also cannot rank four-hour policies.

The experiments share topology/base and fork identity but have different runtime
and source fingerprints; starting parameter hashes are not byte-identical.
Absolute loss differences across EXP079 and EXP080 therefore also fail to isolate
horizon. Within EXP080, retaining state changes effect magnitude without flipping
the rescue/archive winner. That result survives this correction.

Raw: [EXP079 174](../../../run_data/exp079_dynamic_action_response/results/topology174/optimizer65101/),
[EXP079 176](../../../run_data/exp079_dynamic_action_response/results/topology176/optimizer65101/),
[EXP080 174](../../../run_data/exp080_state_retention_interaction/results/topology174/optimizer65101/),
[EXP080 176](../../../run_data/exp080_state_retention_interaction/results/topology176/optimizer65101/).
The [new ledger](../../../run_data/review-20260930/optimization/state-horizon-audit.json)
reconstructs all 25 EXP079 and eight EXP080 rows, retains the three no-feasible
EXP079 outcomes, and separates historical complete minima from strict timely
minima. One EXP080 retained-archive endpoint changes by only 2.92e−7 when excluding
its late row; the reported ordering is unchanged. Preserve the historical protocol
receipt rather than retroactively changing its verdict.

## What released Round 2 data can teach about allocation

The [ranking ledger](../../../run_data/review-20260930/optimization/round2-ranking.json)
checks 600 final checkpoint/run correspondences and all 3,600 checkpoint rows.
At 180 minutes, 417 rows are sampled upper bounds and 183 are exact final bests
already reached. Our ten runs all set their last record after 180 minutes.
This proves late records, not the magnitude of final-hour improvement. The old
.053088 checkpoint-to-final difference is an upper bound on that magnitude.

Using published checkpoints, the eventual best participant for run 7 has ranks
33, 36, 18, 10, 1 at 15, 30, 60, 120, 180 minutes. Run 8's ranks are 20, 17,
12, 6, 1. A hypothetical top-half screen at 30 minutes discards run 7's final
winner. Selecting each topology's checkpoint leader has mean final regret
.160484 at 30 minutes, .162694 at 60 and .152857 at 120. Meanwhile correlation
of the ten-case participant means with final means rises .915→.938→.969.
Good aggregate ranking and low selection regret are distinct checks.

![Published-checkpoint ranking diagnostics](../../../run_data/review-20260930/optimization/round2-screening.png)

These are retrospective comparisons among different participant policies whose
source was not released. Sampled upper bounds can distort early rankings. The
experiment does not replay a scheduler, save the displaced compute, establish
the value of restarting a chain, or reveal initialization quality: fifteen minutes
already includes search. Early empirical correlations are useful for designing
screens, provided false exclusions and endpoint regret remain explicit.

One apparent 5.68e−9 upward checkpoint change is explained by identical float32
values on either side of the float64 final score. Numerical reconstruction and
exact file identity need separate tolerances; this is not corrupted raw.

## Initial pools, continuation depth and latest paired evidence

The [state/horizon ledger](../../../run_data/review-20260930/optimization/state-horizon-audit.json)
verifies each trace/result/runtime/start hash against its own evidence receipt
and reconstructs all ten N/R endpoints exactly. Original F1: R leads at one hour
.048340 versus N .071247, yet finishes .003394 versus N −.398080. F2: R leads
at three hours .330338 versus N .333690, yet finishes .323597 versus N .321030.
The repeat F1 margin also narrows sharply late. These are exact feasible logged
minima, unlike the sampled intermediate official Round 2 checkpoints.

![Exact paired feasible prefix differences](../../../run_data/review-20260930/optimization/round3-paired-prefix.png)

R's added 1,536 refinement samples cost 165.3–170.8 seconds across these five
pairs. R returns best-visited points and merits from [the refinement module](../../../lab/probe_allocation/variants.py:84).
R's first sixteen main-loop points have better minimum feasible loss than N's
pre-refinement admitted points in every pair. However, charging the elapsed time
changes the comparison: at R's exact refinement-ending timestamp, N already has
a better incumbent in all five cases.

| Pair | R refinement end, scored seconds | N incumbent at that time | R incumbent at that time |
|---|---:|---:|---:|
| F1 | 281.345 | **.556001** | 1.286374 |
| F2 | 281.717 | **.752132** | .920055 |
| F3 | 276.250 | **.790419** | 1.323388 |
| F1 repeat | 283.328 | **.520103** | 1.215666 |
| F3 repeat | 276.634 | **.820623** | 1.125568 |

Refinement genuinely improves the points it receives, yet the equal-time
incumbent comparison favors native continuation. Local improvement and
opportunity-cost-adjusted value are different questions. This does not reject
all refinement mechanisms or identify which changed component drives the loss.

The exact packaged native source then initializes fresh main-loop moments at
`assets/rank4_compatible.py:973–974`. Best-point preservation is not complete-state
continuation. N/R also use different correction clocks; no isolated causal claim
about refinement depth or moment preservation follows. The missing fourth cell
of the no-refinement/refinement × native/mixed-clock matrix would distinguish an
interaction, if that question later deserves an authorized campaign.
The existing S/R contrast does hold mixed clocks fixed on original F1 and F2;
both pairs have identical first 1,024 losses and feasibility arrays, and S's
raw/result/runtime/start receipts and endpoints pass reconstruction. R-minus-S
is +.167662 on F1, but −.025837 on F2. Refinement's observed total policy effect
under mixed clocks is therefore case-dependent. This valid two-case contrast
must not disappear into the broader warning about N/R's changed components.

Source identity, optimizer seed and equal initial observations do not make two
wall-clock policies take identical future paths. Conversely, raw variation is
not a reason to dismiss the five observed complete N wins. Outcome, mechanism
and causal attribution should remain separate.

## Donor labels and train/validation units

The [raw donor audit](../../../run_data/review-20260930/optimization/donor-label-audit.json)
checks the retained HDF5 and canonical NPZ row/loss/topology correspondence.
The 29,650 selected endpoints represent 12,437 exact topology strings. Four
strings supply 7,805 rows, 26.32%. Row-weighted inverse-Simpson topology diversity
is 44.63; this is a concentration measure, **not** independent-task sample size.
The size-three canonical subset has 28,863 rows and 11,678 strings.

![Donor concentration](../../../run_data/review-20260930/optimization/donor-concentration.png)

All 2,171 declared parent links resolve and remain within the same exact
topology, but derive from eleven parent hashes. Stored child-minus-parent losses
improve in 1,593 rows, tie within 1e−7 in 445, and worsen in 133. Those observed
outcomes may support a narrowly scoped response-prior study. Action type,
optimizer state, duration, propensity and unchosen alternatives are absent.
They do not directly label a four-hour continuation decision.

Fourteen same-topology bounded-design groups contain 485 repeated rows. The
largest groups have 226, 101 and 55 rows; many are parent-linked. This is endpoint
redundancy, not proof of duplicate executions: saturated bounded mappings can
collapse distinct unbounded states. A synthetic seeded 80/20 row split gives
58.84% of test rows a topology already in training. A claimed unseen-topology
evaluation needs topology/lineage grouping; raw row count is inadequate.

The corpus explicitly selects optimized feasible broadband records and retains
10,043 post-only simplified setups. Its sampling law therefore differs from an
unselected challenge generator. Row versus exact-topology weighting changes
its stored mean loss from 1.458505 to 2.240847. These are descriptive historical
labels, not recomputed current challenge scores. Reweighting can prevent a few
donor families dominating training, but does not recover the hidden test law.

## Forecasting observed continuation versus choosing another action

The earlier [fixed-policy dataset](../2026-09-07-meta-continuation-data.json)
contains fifteen continuation-gain rows from five topology groups, with features
restricted to information before 1h/2h/3h and targets at 4h. The [new audit](../../../run_data/review-20260930/optimization/fixed-policy-forecast-audit.json)
independently reconstructs all features and targets exactly and verifies every
raw/validation SHA. At two hours, case 378 has zero gain in its prior fifteen
minutes yet gains .025371 by four hours. At three hours, case 381 has zero recent
gain yet gains .064672 afterward. These are counterexamples to a zero-slope stop
rule, not calibrated predictors or independent fifteen-case evidence.
The campaign fingerprints differ, but all five preserved source bundles have
identical rank4 wrapper, optimizer, worker and phase module bytes, matching
their own source manifests. Pooling this small set does not mix those modules.

This qualifies the guide's statement that observational logs cannot train
validated continuation values. They can label forecasts under a fixed observed
policy; topology-group-held-out calibration remains unperformed here. Partial
history features can support empirical prediction without a complete Markov
state. Such a predictor cannot identify the value of unobserved restarts,
changed budgets or a new controller from these labels. Full-state branches and
action support address that distinct counterfactual question. The earlier
[meta-control analysis](../2026-09-07-meta-control.md:186) already makes this
distinction carefully; avoid replacing it with a universal prohibition.

## Primary-literature transfer check

Full text was reopened for the sections below. Journal/conference status is
explicit; no implementation, weights or training were executed.

| Primary source | Transferable mechanism | Limitation in this task and decision-changing check |
|---|---|---|
| [Li et al., Hyperband, JMLR 18(185), 2018](https://www.jmlr.org/papers/v18/16-558.html), §5.3/Theorem 1 and §4.4.3 | Hedge breadth/depth through several elimination brackets, with convergence-rate dependent guarantees. | The theorem needs sufficient resource relative to unknown convergence behavior; it does not promise arbitrary early ranking. Fixed deadlines, stateful chains and charged compilation require measuring whole-policy regret. Signed loss is not itself an objection to ranking, but topology-specific rescaling changes mean weighting. |
| [Swaminathan & Joachims, JMLR 16(52), 2015](https://jmlr.org/papers/v16/swaminathan15a.html), §3–4 and §4.4 | Learn/evaluate policies from propensity-augmented logged decisions while controlling variance. | Missing action support and propensities cannot be manufactured by adding a larger network. Donor endpoints and eleven parent states fail the required continuation-label contract. Prospective full-state branch outcomes or explicitly randomized known actions are needed for that claim. |
| [Wichrowska et al., ICML 2017](https://proceedings.mlr.press/v70/wichrowska17a.html), §3.2, §4.1–4.4 and §5.1 | State-conditioned updates, heterogeneous meta-training tasks, scale adaptation and varied training horizons. | This supports learned dynamics, not endpoint cloning as a learned optimizer. Their dense log-loss meta-objective cannot be copied directly onto signed feasible terminal loss. Test unseen topology groups and long-horizon stability, and include target-side model/update costs. |
| [Luby, Sinclair & Zuckerman, Information Processing Letters 47(4), 1993](https://www.cs.utexas.edu/~diz/pubs/speedup.pdf), theorem and independent restart construction | Heavy-tailed time-to-success can make restarting rational; unknown optimal cutoffs need not imply one fixed cutoff. | Their objective is expected time to a verified terminating answer under independent attempts. Our incumbent minimum at a finite deadline, correlated donor starts and retained optimizer states are different. A fixed feasible-loss target offers a diagnostic first-passage question, not their guarantee for the official mean. |
| [Swersky, Snoek & Adams, Freeze-Thaw, 2014 preprint](https://lips.cs.princeton.edu/pdfs/swersky2014freeze.pdf), §1 and §5 | Pause/resume/start decisions can use partial trajectories rather than discard all previous work. | This is explicitly a preprint here. Its exponential-decay/asymptotic-best assumptions are unverified for late basin transitions and finite feasible minima. Reusing the scheduling principle would require complete state preservation and measured predictive calibration; adopting its curve prior blindly is unjustified. |

## Useful conceptual model and next questions

The score is the minimum of the archive and future timely feasible observations.
A point and its current loss do not fully specify its future value. Search state
includes topology, representation, point, moments, correction ages, RNG,
controller state, current archive and remaining charged time. A restart may
preserve the archive while changing that entire continuation distribution.

```mermaid
flowchart LR
  D[Selected donor endpoints] --> I[Conditional initialization prior]
  P[Current point and loss] --> S[Full optimizer and controller state]
  I --> S
  S --> C[Continue this state]
  S --> R[Restart or branch]
  C --> E[Future feasible minima before deadline]
  R --> E
  A[Existing feasible archive] --> M[Terminal minimum]
  E --> M
  T[Charged time and remaining budget] --> C
  T --> R
```

Highest-value questions, without launching them:

1. Does N's complete advantage persist on a broader outcome-blind topology panel
   and matched H100 execution? F2 repeat precision and broader case coverage
   answer different uncertainties; additional seeds are not additional topologies.
2. If pursuing refinement, does a full-state continuation or native-clock
   refinement cell change the result after its complete charged cost? Define the
   state contract first; logging best points alone does not answer this.
3. Can a group-held-out donor initializer improve complete search versus the
   existing empirical donor method? Measure downstream feasible endpoints, not
   reconstruction accuracy, surrogate correlation or generated diversity alone.
4. Before learning allocation, can common-state branches supply calibrated
   horizon-dependent continuation outcomes? Retain point/moments/age/RNG/source,
   matched time and failed/missing branches; a tiny demonstration is not a router.

## Reproduction and residual gaps

Run the three [analysis scripts](../../../lab/analysis/review_optimization_20260930.py),
[donor script](../../../lab/analysis/review_optimization_20260930_corpus.py) and
[state/horizon script](../../../lab/analysis/review_optimization_20260930_paths.py)
with `.venv/bin/python`. They require NumPy, h5py and matplotlib already available
in this checkout, and perform no physics evaluations. All scripts completed and
all three measured plots were visually inspected. The scripts are below 300 lines.
The new ledgers preserve raw/source hashes and explicit comparability limits.

This review does not supply competitor source, an original topology sampling
distribution, per-chain full-state counterfactuals, complete official H100
qualification, or statistical certainty from three adaptively extended topologies.
The historical EXP079/080 advice is a verified later-correction candidate, not a
request to rewrite frozen raw or prior campaign gates during this review phase.
