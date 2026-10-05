# What the public topology panel can tell us

September 27, 2026. This is a sampling and comparison rule for future design,
not an outcome of the still-running FRESH-PANEL-FU-001 jobs. The official
[scoring contract](../scoring.md) averages best feasible four-hour loss over
10 new hidden topologies. We do not know those topology identities or their
sampling distribution.

## The useful part of the user's argument

An already observed topology still gives a real measurement of an algorithm on
that topology. Seeing it does not make the algorithm incapable of transferring
to another topology. For a frozen method A and submitted control S, define the
paired effect on case i as `d_i = loss_A(i) - loss_S(i)`; lower is better. A
mean over more independently sampled, representative cases describes broader
public-case behavior more precisely than a mean over four, subject to the
observed variance and dependence between cases. Always show individual effects
and worst harm alongside the mean; a single large win can dominate four cases.

There is no need to spend another four hours on S for a case whose complete,
source-bound S run has already been retained under the same base, budget and
materially comparable runtime. The four fresh-panel S runs form just such a
control bank for the current U/F campaign. Reuse them for further challengers
on those four cases. If a small expected gain could be explained by the
observed run-to-run or hardware variation, repeat the relevant pair rather
than assuming the historical control is noiseless.

For a **new** topology without an S measurement, however, its challenger loss
alone does not give `d_i`. Subtracting the S mean on other topologies creates an
unpaired comparison that mixes topology difficulty with the method effect.
Measure S once on each new case, then reuse that control for any number of
challengers. A larger bank amortizes this cost; it does not require rerunning S
for every new algorithm. The present campaign spends all eight full runs on
challengers because its four matching S measurements already exist.
The ten retired Round 2 cases are another existing control bank: the organizers
released their topology/optimizer seed pairs and exact per-case scores for
submission 213, alongside the other 59 entrants. A frozen challenger can be
run on those same ten cases without first rerunning S ten times. Compare its
per-case losses with the published S losses and report the ten-case mean; an
illustrative position against the published Round 2 leaderboard is possible.
That position is a historical counterfactual, not an official Round 2 result or
a prediction of Round 3. Official Round 2 used H100; our Galvani runs use A100,
and the organizer repaired submission 213's package interface for evaluation.
Check runtime/evaluator comparability before treating cross-hardware endpoint
deltas as method effects. A small matched S replay can calibrate this gap if
the challenger is run on A100; it need not be repeated for every challenger.
See the [pinned release](../research/2026-09-20-round2-results-review.md) and
its retained [seed pairs](../../run_data/official_round2/53c672eca12d/competition_data/round2/seeds.csv)
and [submitted-policy runs](../../run_data/official_round2/53c672eca12d/competition_data/round2/participants/s_boehler/runs.csv).
For example, extending the present four-case bank to 10 paired cases for one
frozen challenger would require six new S runs and six challenger runs, not 10
new S runs. Testing a second challenger on those same six additions would add
six challenger runs and zero further S runs.

## What was actually sampled

The [fresh-panel protocol](../../lab/fresh_panel/preregistration.md) drew four
NumPy RNG topology seeds *before scoring*, then built public `UIFOProblem`
3×3 instances from those seeds. It did **not** sample four rows from the
Differometor-30k endpoint dataset. The four resulting topology strings are
distinct and had no exact match in the audited donor corpus or historical JSON;
canonical graph-equivalence closure was not established. The four cases have
190–195 parameters and 2, 5, 6 or 7 source-power coordinates. The organizers'
[benchmark guide](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench_overview.md#explanation-of-topology)
states that `size=3` is used in the competition, so these cases match its
stated grid size. The [dataset audit](2026-09-21-learning-data-readiness.md) found
29,650 endpoint rows but only 12,437 exact topology strings, with highly
uneven reuse. Random rows from that dataset would overweight repeated
topologies and reoptimization families. The dataset also contains 4×4 designs,
but their presence does not make 4×4 a required competition test. My earlier
suggestion that the current four-case panel lacked 4×4 coverage as a competition
generalization defect was incorrect.

Uniform random generator seeds can estimate behavior under that *public
generator*, if each generated topology is an independent draw and no outcome
is used to accept or reject a seed. They do not establish that the organizer's
hidden topology distribution is identical to that generator. A curated
diversity sample instead answers how the method behaves across the selected
structural groups. Unless their hidden frequencies are known, an equal mean
over such groups is not an estimated official leaderboard mean.

For the next expansion, first choose the size-3 public sampling frame and
document it. Before looking at candidate losses, inventory structural features
available without scoring: component/port counts, parameter count,
source-power count, complexity and donor-corpus proximity. Check exact strings,
declared lineage and, when implementable, canonical graph equivalence so one
family does not masquerade as many independent tasks. Then draw and freeze
case IDs/seeds reproducibly. If groups are deliberately oversampled for stress
testing, report each group's effect and the actual sampling weights; do not
silently combine them as a random-sample estimate. An N of 15, 20 or 30 is a
budget choice, not an automatic guarantee: inspect the paired-effect spread
and uncertainty as N grows.

## Development selection and transfer claims

The algorithm does the operational transfer: one frozen policy must search a
new topology using only permitted public context. Human or agent selection
among algorithms is a separate statistical step. Comparing several methods on
four cases and choosing the lowest observed mean makes that *selected* mean
optimistic on average, even if none of the methods trains weights on those
cases. The old four measurements remain valid and useful for development.
Adding new cases while keeping the selected method fixed strengthens the
estimate; repeatedly redesigning it after every addition spends information
from each new case on selection too. A final frozen public cohort, if available,
is a clean way to quantify this selection effect. Its purpose is calibrated
evidence, not a rule that seen cases cease to show any generalization.

Report the scope explicitly: matched performance on inspected public cases;
performance on later, independently selected public-generator cases; or the
organizer's hidden H100 evaluation. The latter also changes hardware from our
A100 development runs. None of those scopes should be silently substituted for
another.

## Research-method paper: structured analogies as an idea source

Shen, Druckmann and Zou, [*Unlocking LLM Creativity in Science through
Analogical Reasoning*](https://arxiv.org/abs/2605.11258), arXiv:2605.11258v1
(May 11, 2026), tests a two-step process: map objects and shared *relations*
from a research problem to another domain, then search that domain for a
transferable solution. Its main measured result is greater idea diversity and
novelty than its prompting baselines; four implemented biomedical examples
show feasibility. The authors themselves identify real-world validation as a
bottleneck. This is evidence for a way to generate candidate hypotheses, not
evidence that any such candidate improves our four-hour feasible loss.

Use the method narrowly in our retrospectives: state the measured bottleneck;
write an explicit relation map to a different field; derive one concrete
search-policy change with its time cost; name the raw signature that would
falsify it; and compare the complete policy against S and the strongest
reference on matched cases. For example, time allocation among optimizer
chains resembles an anytime portfolio decision, while restarting from donor
regions resembles retrieval followed by local search. These are idea prompts,
not supported endpoint mechanisms until a registered experiment measures them.
Track diversity of *mechanisms* rather than counting renamed variants of the
same restart or step-size policy, and give each proposal the same evidence gate.
