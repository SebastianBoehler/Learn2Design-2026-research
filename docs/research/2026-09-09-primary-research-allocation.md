# Fresh primary research: finite-budget allocation and continuation

September9,2026. Subtask source-reading window measured with the clock tool:
**16:01:57–16:05:31UTC**,or18:01:57–18:05:31CEST. The first search began after
the full retrospective was complete. This parallel subtask's minutes must not
be added to the parent's measured ten-minute wall-clock research window.
Main texts,methods and limitations were read at the links below;this is a
targeted source review,not a systematic literature survey or a benchmark run.

## Three substantive sources

**1. FT-PFN/ifBO,ICML2024.** The model predicts continuation distributions from
partial curves and configuration values without fitting a model at every query.
Its MFPI acquisition varies both the improvement threshold and future horizon.
The framework explicitly assumes pause/resume is possible. Its synthetic prior
expects improving,convex,saturating trends and similar curves for similar
hyperparameters. The released construction normalizes values to[0,1],supports
up to10hyperparameters,and uses1000total training-example positions;it was
trained on2million synthetic datasets in about8RTX2080GPUh. These are model
assumptions and reported costs,not claims about optical optimization.
Read §§3.2–4.2,5.2–5.3,andAppendixA.2–A.4.
[Rakotoarison etal.,In-Context Freeze-Thaw Bayesian Optimization](https://arxiv.org/html/2404.16795v3).

**Our inference:** this is a good architecture for a *validated* small
configuration-to-curve model. It is not a ready predictor for~200physical
coordinates,unobserved actions or future topology identities. Native incumbent
curves are monotone by definition,but have long flat intervals,abrupt feasible
improvements and scheduled kicks/selection. Monotonicity alone does not establish
the smooth prior. EXP097/098 already show that changing current/forecast merit
does not reliably improve endpoints. Uncertainty calibration and acquisition
choice must be tested together;prediction speed alone does not demonstrate gain.

**2. Cost-sensitive Freeze-thaw BO,October2025preprint.** CFBO maximizes a
user-defined utility of cumulative best performance and compute spent. Acquisition
selects both configuration and prospective continuation length;an adaptive
criterion stops the outer HPO process. Costs already spent are irreversible.
Its experiments use finite configuration pools,real learning-curve transfer and
task-disjoint splits. Authors identify continuous configuration optimization and
budgets across multiple tasks as limitations. Training its extrapolator takes
about10A100hours per benchmark. AppendixF notes independently predicted time
points make cumulative maxima noisy;the implementation averages groups of sampled
curves to reduce that effect. Read §§3.1–3.4,4.1,5,andAppendicesE–F.
[Lee etal.,Cost-Sensitive Freeze-thaw Bayesian Optimization](https://arxiv.org/html/2510.21379v1).

**Our inference:** outer research allocation really has a compute opportunity
cost and Friday deadline,so expected information per GPU-hour is appropriate.
The submitted algorithm instead receives a fixed4h score budget;voluntarily
ending while a feasible incumbent is retained has no ordinary score benefit.
We should transfer horizon-aware allocation between live chains,not invent a
new early-stop penalty for the competition score. Pointwise predictive intervals
also do not automatically supply a coherent distribution over complete future
trajectories or rare breakthroughs. Ten training GPU-hours without matched optical
continuation labels would consume resources without addressing this mismatch.

**3. Deadline restart theory,2016.** For independent fresh trials with hitting-time
CDF`F`,cutoff`t`,deadline`D`,and`k=floor(D/t)`,success probability is
`1-(1-F(t))^k*(1-F(D-k*t))`. The paper distinguishes minimizing expected runtime
from maximizing completion probability before a deadline;their optimal cutoffs
need not agree. Parallel results concern independent trials and require the
relevant runtime distribution. Read §§2–4 and the discussion of unknown runtime
distributions in§6.
[Lorenz,Completion Probabilities and Parallel Restart Strategies under an Imposed Deadline](https://journals.plos.org/plosone/article/file?id=10.1371/journal.pone.0164605&type=printable).

**Our inference:** define a target event as reaching feasible loss≤q before the
remaining clock ends. Our native chains share archives,selection and donor
information;their progression depends on global schedule and width-dependent
throughput. They are not independent copies with a stationary restart CDF.
EXP085R directly shows width8does not give twice width4's useful throughput.
Therefore the formula explains what information is needed,not a valid native
performance forecast. For a nonnegative final-loss variable,the identity
`E[L]=integral_0^infinity P(L>q)dq` further shows why optimizing one target-hit
probability is not equivalent to minimizing expected final loss across topologies.
This identity is our mathematical connection,not a new empirical result.

## Recent cross-checks and boundaries

The2025**Adam-PFN**paper specializes FT-PFN using real TaskSet curves and
rank-preserving CDF augmentation. Its§3.4reports an early advantage on unfamiliar
tasks that generic FT-PFN later overtakes;§4limits claims to a fixed
hyperparameter space. This supports inspecting domain and horizon mismatch;
sharing the name Adam does not supply optical continuation labels. Read§§2–4.
[Athanasiadis etal.,Tune My Adam,Please!](https://arxiv.org/html/2508.19733v2).

TheFebruary2026**CURE-UCB**preprint explicitly conditions allocation on remaining
horizon,but its model uses independent sub-Gaussian observations,nondecreasing
*concave expected rewards*,and cumulative-reward regret. Its reward depends on
an arm's own pull count. Those assumptions do not follow from our monotone
best-feasible archive;late jumps,shared state and final-minimum scoring differ.
Read§§3–4 and assumptions preceding the bounds,not every proof.
[Song etal.,Rising Multi-Armed Bandits with Known Horizons](https://arxiv.org/html/2602.10727v1).

The original**LC-PFN**was checked through its published abstract and author
description;full PDF fetches failed,so no full-paper reading claim is made.
Its right-censored synthetic training curves explain the lineage to FT-PFN;
the reported neural-training speedups are not imported into our optimizer.
[Adriaensen etal.,Efficient Bayesian Learning Curve Extrapolation](https://proceedings.neurips.cc/paper_files/paper/2023/hash/3f1a5e8bfcc3005724d246abe454c1e5-Abstract.html).

## Cheapest diagnostic and the data it can actually label

**First use0GPUhours.** Extend the existing
`docs/research/2026-09-09-retrospective-curves.json` audit with prespecified
forecast/stop decisions,using only its completed current-recipe runs. Keep all
repeats of a topology in one group. At1h/2h,compare a current-incumbent forecast,
a fixed recent log-time-slope forecast,and optionally a frozen pretrained curve
model;fit normalization only on the allowed training groups. Report every
four-hour winner incorrectly killed,worst lost improvement,endpoint error and
prediction interval coverage. Keep final feasible loss in its original units
for decisions. Do not select a threshold and report success on the same groups.

The parent audit already found1h/4h winner agreement4/6and2h/4h5/6across only
four topology groups. That is descriptive calibration,not enough groups to claim
a95%-safe stop rule. Our independent EXP082reconstruction found relay behind
at1/2/4h on all3full pairs,yet329relay improved~80.5%between2h and4h. Together
these favor gross-failure diagnostics while retaining full endpoints for
plausible survivors. They do not certify a universal freeze-thaw scheduler.

**Then distinguish two possible experiments.** A whole-run short prefix can
test comparative futility cheaply,but must retain the intended4h`max_time` and
global schedule. Shrinking`max_time` to1h moves learning-rate,selection and kick
fractions and tests a different optimizer. Pausing and later claiming an exact
continuation requires complete scientific state and correct consumed clock.
Native`_save_ckpt` omits`_chain_hist`and other controller fields;its stored
`cum_time`does not include earlier screening. Existing source audits already
identify these limitations. Until continuation parity is demonstrated,use
uninterrupted4h runs or explicitly label short diagnostics and budget a new
full run for a survivor. A saved parameter vector is insufficient.

An action policy needs a different dataset:at a common state,record feasible
archive,current point,optimizer moments and correction age,RNG state,history,
global clock,and available actions;then measure matched continuations for
alternative actions. Whole-run native traces contain chosen outcomes,not the
counterfactual value of discarded chains. The five EXP065topologies,the25
EXP079starts and eight EXP080cells do not supply a current-native four-hour
controller dataset. No extrapolator,selector or learned optimizer was trained
in this research window.

All future target evaluations,including candidate screening and predictive
adaptation,remain within the public Objective lifecycle;no simulator-private
access is needed for these diagnostics. Preclock context supports initialization,
not target evaluation labels. Objective API checkpoint wording and competition
wall-clock wording should be reconciled against the official contract before
claiming free pause/save time;this note grants no exception or launch authority.
