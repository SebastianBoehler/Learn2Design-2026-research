# September 8: what the campaign now supports

Evidence cutoff: September 8, 11:25 CEST, after all EXP095–097 endpoints.
Operational job IDs and later results live in STATUS.md and run_data/exp098/.
This review integrates the campaign through EXP097 and yesterday's six persona
reviews. Historical reports retain their original dates and decisions. This is
an updated interpretation, not a rewrite of past experiments or a hidden-score claim.

## Decision before today's runs

The complete native rank-4-associated public recipe is our strongest development
reference. Preserve its learning-rate decay. Current-merit survivor selection is
promising but unconfirmed: its small average improvement is not robust to omitting
one topology. Today should resolve that uncertainty with contemporary controls,
not add another mechanism or train a model without the necessary labels.

EXP098 repeats selection versus native on377 and379, both methods in each fresh
allocation. Two pairs cost16scienceGPUh, including the previously reserved8h repeat
and8h additional development under today's request. The40h untouched confirmation
reserve remains intact. Review at22:30CEST determines overnight work. No overnight
candidate-dependent job is frozen before that review.

## Overnight results, now complete

All rows below passed their own frozen-source validator. Lower is better.

| Topology | Submitted48 | Original native | Current selection | Fixed LR |
|---|---:|---:|---:|---:|
|377|0.382744|0.175789|0.166559|0.213141|
|378|0.468781|0.291671|not run|not run|
|379|0.674392|0.420584|0.430784|0.432955|
|380|1.832581|0.190454|0.161137|not run|
|381|3.746873|0.182941|not run|not run|
|382|1.045349|0.390951|not run|not run|

- Native versus submission48:6/6 wins, mean delta−1.083055, median−0.454103;
  every leave-one-topology-out mean remains negative. Large rescues contribute
  substantially. These six adaptively accumulated development pairs are not a
  random hidden test set.
- Fixed LR versus native decay:0/2 wins, mean delta+0.024862. Retain decay in
  this recipe. This does not establish that decay is universally optimal.
- Current selection versus native:2/3 wins, mean delta−0.009449,
  median−0.009230, worst harm+0.010200. Omitting380 gives mean+0.000485.
  Its advantage is small and inconclusive, despite a favorable overall mean.
- Native also beat the reproduced rank14 recipe on all four377–380 comparisons.
  The public sources are rank-associated recipes, not authenticated evaluated ZIPs.

The source-hashed summaries are
`run_data/round2/six-pair-summary-20260908-1123.json` and
`run_data/exp097/paired-decision-20260908-1125.json`.
EXP096's paired decision is retained under run_data/exp096/.
No intermediate checkpoint was counted as another topology or final result.

## How our thinking evolved

| Stage | Working idea | What changed our understanding | What survives now |
|---|---|---|---|
| Early optimizer search, EXP001–040 | Better steps, perturbations, constraints or initializers could quickly improve Adam | Many selected wins failed matched tests; feasible trajectories may traverse infeasible space; exact physical symmetry did not guarantee a useful search move | Exact gradients and feasible incumbent retention; reject specific failed implementations, not every related family |
| Archive/reset work, EXP041–055 | Escape plateaus by resetting optimizer state | Reset count was nonmonotonic; restoring a good feasible design mattered separately from clearing moments; EXP051's20/60 archive policy earned the submitted control | Separate parameter action, state action and timing; keep the archive across interventions |
| Priors and conditional actions, EXP056–067 | Predict a good initialization or choose a rescue from topology features | EXP062 had2/5 wins and worst harm+3.361586; EXP065 had two rescue wins, two archive wins and a tie | Actions are heterogeneous; endpoint prediction is not action-value evidence; five labels do not train a reliable controller |
| Trajectory/control harness, EXP068–074 | More elaborate action sequences and populations could allocate time better | Clock/transport failures and incomplete comparisons sometimes prevented scientific conclusions | A failed launch is not a negative method result; persistence, exact identities and full clocks are part of the experiment |
| Replication, EXP075–083 | Throughput and individual large gains looked persuasive | EXP075 and076R had repeat sign reversals; EXP080 separated state retention on selected cases; EXP081/083 exposed divergence before resets, with first-gradient differences in083 | Repeat variability is real; same seed/base/runtime metadata does not imply the same trajectory; preserve causal uncertainty |
| Curvature and branching, EXP082–091 | Better refinement, branching or adaptive replacement might close the gap | Relay lost all three full4h pairs; branching088/089 split1–1; noise086 had a large harm; adaptive090 lost both; wide starts091 lost its diagnostic | Full horizon and complete comparator decide; more total evaluations can mean less depth per chain |
| Full public reproduction, EXP092–095 | Earlier component tests might have missed the successful complete recipe | Native beats submitted48 on6/6 and rank14 on4/4 full comparisons | The whole donor-screened portfolio is the empirical result; no one ingredient has yet earned all the credit |
| Mechanism ablations, EXP096–097 | Does decay or forecast selection explain the recipe? | Fixed LR loses both; current selection has a small mixed effect and preselection divergence | Keep decay; repeat selection with symmetric instrumentation before adoption |

The largest correction was experimental prioritization. We spent substantial effort
on variants of our own search before reproducing a strong complete public method.
That delayed a more informative reference. Another recurring error was treating an
appealing mechanism or early minimum as enough reason to propose another schedule.
The remedy is fewer changed mechanisms, full matched endpoints, and replication
where observed effects are small relative to execution variability.

Earlier reports' operational claims are dated. In particular, submission42,
no-hidden-score statements, the104GPUh ceiling, one-GPU defaults and old pre-clock
rule interpretations are superseded by the current manifest, official contract and
user authorization. Submitted48 remains unchanged. Current documented public-context
and Objective-warmup permissions are in docs/submission.md; no private bypass follows.

## What yesterday's personas add

The [six-perspective synthesis](2026-09-07-six-perspectives/synthesis.md) and its
individual reports are retained unchanged alongside this review. These were agent
perspectives, not statements by real professors. Their main value is discriminating
questions and assumptions; agreement among personas is not experimental evidence.

| Perspective | Useful contribution | Effect on our current decision |
|---|---|---|
| Physics professor | Joint donor relationships may encode useful physical structure; donor scrambling changes coherence and possibly feasibility | Structured proposals deserve study, but a scramble would explain the recipe rather than deliver today's best candidate |
| Physics PhD | Physical equivalence differs from optimizer equivalence; moment age differs from global correction age | Do not revive the already failed gauge intervention or combine survivor-state retention and local age correction |
| Electrical engineering | Box bounds do not enforce coupled optical powers; true signed power margins differ from squashed violations; diversity weighting embeds a physical-unit prior | Constraint and geometry changes need direct measurement; cleaner units alone do not establish a better score |
| Machine learning | Proposal decoder, loss surrogate, margin predictor, action-value model and learned update need different labels | A larger neural model cannot fix missing counterfactual actions or sparse boundary coverage |
| Systems | Screening is roughly1.2% of four hours; timings do not justify a large loop-cleanup claim; observation consumes budget | Preserve native arithmetic and measure costs; make today's snapshot instrumentation symmetric |
| Statistics | Checkpoints are repeated observations, not new test instances; selection and reused topology bias remain | Freeze one prospective gate, report every pair, and retain the untouched confirmation panel |

The reviews disagree on which optional intervention is most useful: survivor moments,
correction age, or unweighted logit diversity. They agree that these are different
experiments and that none is established by elegance alone. We do not resolve this
disagreement by trying every proposal before the deadline. Today's remaining
uncertainty is whether a measured small modification reproduces at all.

## The mechanism we now think we are studying

The useful abstraction is a limited wall-clock budget allocated among promising
basins: structured donor proposals, a bounded screen, several exact-gradient local
searches, selective replacement, and enough late refinement. The outcome is the
best actually evaluated feasible design by four hours. It is neither average
intermediate loss nor total evaluation count.

The native recipe bundles donor selection,1024 screened candidates,16 live slots,
Adam with different second-moment memory, decay,50%/80% selection and donor kicks.
Our earlier homogeneous parallel or reset-only experiments did not reproduce this
combination. Their failures therefore do not contradict its full-method success.
Conversely, native's success does not prove that every bundled feature contributes.

EXP097's one-hour trajectories already differed before the first survivor choice.
Current selection also removes history collection. First-batch equality does not
establish whole-screen or subsequent numerical equality. We cannot subtract an
early scalar gap from a final gap to isolate causality in a diverging trajectory.
Today's test concerns the total implementation effect, with fresh controls and
matched observation overhead; it will still not identify a uniquely causal line.

## Where external research fits, and where it does not

Yesterday's detailed readings separate several plausible longer-term directions:

- Freinberger's fixed local decoder plus real physics optimization motivates a
  proposal representation. Its cheap primitive-distance labels are not optical
  constraint labels; local code dimension is not total optimization dimension.
- SPROUT motivates separate physical-output prediction and repeated exact checks
  on optimizer-selected surrogate errors. Its label budget and finite-difference
  comparator do not give us a transferable wall-clock speedup estimate.
- Learned proposal/value-gradient approaches such as BONNI suggest occasional
  proposals only if their cost and dimensionality assumptions fit this problem.
- Finite-horizon allocation and bandit models clarify the question, but our
  interacting chains, plateau/jump archives and deterministic historical actions
  do not meet convenient independent-arm or policy-overlap assumptions.

See the [paper-transfer review](2026-09-07-six-perspectives/neural-geometry-transfer.md),
[ML review](2026-09-07-six-perspectives/machine-learning.md) and
[statistics review](2026-09-07-six-perspectives/statistics.md) for sources and scope.
This retrospective adds no new literature search or training experiment.

## Today's frozen test and tonight's decision

| Allocation | First4h arm | Second4h arm | Purpose |
|---|---|---|---|
| A: topology377, optimizer92101, proposal92201 | Current selection | Original native | Repeat the narrow original win, reversing historical order |
| B: topology379, optimizer92103, proposal92203 | Original native | Current selection | Repeat the adverse case, balance contemporary order |

Each allocation uses1A10040,4CPU,32G,9h cap and its own5min smoke gate.
Both arms use fresh isolated processes and one shared runtime/probe. Snapshot writes
at1h/2h now apply to both arms. The native algorithm asset is unchanged.
The source, deployment IDs and script hashes are frozen before execution. All
historical rows stay intact; new results are explicitly contemporary repeats.

Selection remains eligible for candidate nomination only if all four rows validate
and both new full4h deltas are strictly negative. Otherwise retain original native
as the default and close this selection modification for this deadline. Report
both runs per method/topology, repeat spreads, mean/median/worst harm and the original
mixed result. Repeats do not increase the count of independent topology groups.
This prospective practical rule is not a statistical guarantee or submission approval.

At22:30CEST review complete data; if execution is delayed, wait for full endpoints.
Then freeze an evidence-driven overnight matrix that finishes with analysis time
before September9 18:00. Do not choose an overnight mechanism now merely to keep
GPUs occupied. No new modification may evade a final-candidate repeat by changing
the candidate afterward. Tomorrow's freeze,40scienceGPUh untouched confirmation,
and September12noon packaging remain protected.

## Evidence and limitations

This review independently revalidated twelve native/control rows and all three
current-selection endpoints against retained archives, plus terminal379 retrieval,
controller/observer accounting and exact cleanup. The fixed-LR paired decision and
older experiment outcomes use their cited retained reports and prior validations;
we did not rerun every historical simulator or independently re-audit all old raw
files. Raw JSON/source fingerprints override every table here.

Sources for the historical arc: research_artifact/PAPER.md; the experiment catalog;
full_campaign_retrospective.md datedAugust17; exp049_exp053_thread_retrospective.md;
terminal reports for EXP080–091; docs/research/round2.md; yesterday's research and
six-persona syntheses. Their date and evidence scope remain attached.

A100 development performance, six selected topology wins, and two repeated pairs
do not establish hidden-topology performance, official H100 transfer or a top-ten
rank. Those uncertainties are exactly why confirmation and artifact review remain.
