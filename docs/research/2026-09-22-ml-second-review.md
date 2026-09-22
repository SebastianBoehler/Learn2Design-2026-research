# Independent ML review: learn the value of search time

September 22, 2026. Independent draft; no other new persona notes or provisional
postcurve design were read. This is a design review, not a launch or promotion.

## Evidence and what it changes

The user has opened review before bulk retention. The common
`run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`
checks complete curves, endpoints, non-evaluation hashes and mechanism events.
The trajectory diagnostics reconstruct slot lineages from call order. Full
per-evaluation-array validation remains pending. I did not independently replay
all raw arrays or validate all historical campaigns.

| Method | 423 candidate-minus-native | 424 candidate-minus-native |
|---|---:|---:|
| QN | +0.310632 | +0.263554 |
| BASIN | -0.024422 | +0.009256 |

QN's best results occur at 21.73 and 14.31 minutes, despite thousands of accepted
updates and hundreds of restart events. This rejects these complete QN policies;
it does not prove local curvature is useless. Different starts, eight versus
sixteen chains, coordinates, noise and padded evaluation cost are confounded.
QN padding is 62,540/118,780 and 75,976/134,960 post-screen evaluated points;
these fractions are not fractions of wall-clock time.

BASIN424 leads native by 0.071069 at 50 minutes, then loses by 0.009256 at four
hours. BASIN423 trails by 0.009001 at one hour, then wins by 0.024422. Therefore
short-run leadership is neither necessary nor sufficient for the better endpoint.
The two-case BASIN mean is -0.007583, below the required improvement magnitude
0.01. Its frozen advancement gate fails; neither family is promoted.

BASIN423's eventual winning scout was born at 62.07 minutes and finished at
0.332261, versus best protected anchor 0.431214. BASIN424's winner was born at
121.84 minutes and only slightly beats its best anchor (0.160931 vs 0.161763).
These are useful lineage observations, not randomized evidence that replacement
caused the gain. The winner might have lost against the replaced continuation.
BASIN424's early lead predates its first replacement entirely.

The ML formulation should be a finite-horizon sequential decision problem:
maximize expected **best feasible loss reduction at the remaining horizon**.
The search state includes population coordinates, optimizer memory, per-chain
age, feasible archive, elapsed cost and history. Instantaneous loss is an
observation, not that action value. Best-so-far curves are censored views of
ongoing trajectories, not IID labels or evidence of stationarity.

## Historical constraints on a redesign

I read the catalog, EXP055 and EXP061 raw reports, the all-experiment
retrospective, EXP121 preregistration and its targeted repeat review.

- EXP055's six-pair hand selector had mean loss 1.313659 versus always-archive
  1.257049. EXP061 had six independent labels, only one continuation win, and
  nested evaluation did not outperform always-archive. More trajectory rows do
  not repair the lack of independent action outcomes.
- EXP056-062's coordinate/role predictions sometimes improved their surrogate
  endpoint measures but did not establish better downstream optimization.
  Predicting good coordinates and predicting useful search actions are different.
- EXP121's selected allocation failed its 45-minute gate. No candidate four-hour
  comparison ran. Repeats with matching screening inputs diverged downstream;
  on402 the endpoint spread was 0.466881 despite only 72 evaluations' difference.
  Equal seeds do not make small historical deltas reliable causal estimates.
- EXP124 correlated proposals failed its development mean gate. Merely giving a
  proposal distribution covariance or a neural network is not the missing idea.
- Fixed423 reaches -0.206510 versus native +0.356683, but fixed424 loses
  (+0.187245 versus +0.151675). Any next policy must compare to these strongest
  same-case references, not claim success merely by beating native423 slightly.

## Rank 1 for the next experiment: delayed-admission memetic search

**Hypothesis:** offspring should compete after receiving useful local refinement;
replacing mature trajectories on raw destination quality and short extrapolation
wastes promising basins. Preserve a small population of late returns explicitly.

This is a new population policy built from reliable local optimization, rather
than a claim to invent a better Adam update. Unlike BASIN, a proposal first lives
beside a continuing incumbent; unlike EXP121, selection operates repeatedly on
mature basin trajectories during the full search rather than only at startup.
It overlaps established memetic search and must be described as such.

A concrete first prototype, with no learned model:

1. Use the exact common native initialization and its 16-chain full-state
   representation. Preserve the native local update, including its established
   clock/noise behavior; change population admission only. All 16 slots receive
   one gradient update per generation in four useful fixed-shape batches.
2. Until minute60 continue all chains. Keep the eight predeclared anchor slots
   intact. Among the eight remaining slots retain four incumbents using current
   best feasible loss, breaking ties by stable slot ID. Keep displaced states
   in the archive; their previously logged feasible results remain scored.
3. Fill four trial slots: two perturb distinct refined feasible archive points
   using the existing bounded/logit-valid mutation operator; two use unconsumed
   starts from the common screening pool. Freeze these proposal choices before
   the endpoint experiment. Do not tune covariance on two result topologies.
4. Pair each trial with one continuing incumbent. Advance both with identical
   numbers of local steps and retain separate clocks/moments. No trial is killed
   for the first60minutes. At minute120, compare **post-fork best feasible**
   losses for each pair. A promoted trial carries its complete state, including
   its own moments and age; it never inherits an unrelated parent's moments.
5. Two trial lineages, chosen by a seeded lottery at birth, are protected to
   minute240 regardless of their minute120 rank. In the other two pairs, keep
   the better refined state as incumbent and create one new trial, which then
   receives the final120minutes without another rejection. Duplicating a winner
   into both slots is forbidden. Stop all new admissions after minute120.
6. Always return the best legally logged feasible evaluation. Losing a current
   lineage cannot erase its score. Record parent/trial identities and state
   provenance, admissions, maturation budgets and incumbent continuations.

The literal 60/120-minute choices are conservative design choices, not fitted
optima. The point of the first implementation is to avoid the unsupported
assumption that a bad 10-minute child is a bad three-hour child. A larger redesign
could optimize these decisions later; the first experiment must freeze them.

**Cost:** no extra gradient calls per generation or training labels; all16slots
remain useful. Archive selection and pairing are cheap CPU/vector operations.
The opportunity cost is four displaced chains after one hour, plus continuing
weak lottery trials. Report actual synchronization and selection time. Protecting
only eight initial chains is not equivalent to the full native population.

**Failure modes:** maturation can be too short; protected bad trials waste time;
mutation can duplicate existing basins; best-feasible pair selection is still a
proxy for future value; ancestor correlation can concentrate the population.
The large fixed423 win may be an initialization effect that this policy misses.

**Decisive later ablation:** keep the same proposals, counts, batch shapes,
mutation times and total budget, but compare delayed admission against immediate
admission. Separately compare lottery protection with rank-only protection using
exactly equal protected slots. A third whole-policy endpoint comparison cannot
identify both effects at once. Use forked complete states, and evaluate the tails
prospectively; do not replay imagined counterfactuals from observational traces.

**What changes the choice:** if replay shows almost all accepted scouts are the
same basin under the normalized coordinates, investigate proposal geometry first.
If meaningful offspring require nearly the whole4h, reserve them earlier rather
than increase selection cleverness. If two-case differences are tiny, replicate
before attaching interpretation to signs. This candidate is ready to implement,
but its design parameters still require one coherent frozen protocol.

## Rank 2 overall, strongest long-term potential: learned search-time controller

Build an amortized action-value model over complete optimization states, trained
to decide between continued refinement, a local fork, a donor/start fork, and
resuming an archived lineage. The model predicts distributions of incremental
best-feasible improvement over specified remaining horizons and their cost.
Choose actions by expected final improvement under the actual remaining time,
with a reserved exploration allocation. This is a complete search controller,
not a learned initialization network or a regressor for immediate physical loss.

**Initial policy backbone:** the batched local optimizer and explicit population
state from rank1; bounded action set; mandatory minimum maturation; finite archive;
no private simulator access. The learned module replaces only the admission and
continuation choices, so a matched uniform scheduler is a meaningful comparator.
The action's optimizer memory/reset rule is part of its identity, not an implicit
implementation detail. Model inference and updates count in the four-hour clock.

**Labels and cost:** record real shared-state forks into at least continuation
and one alternative, with paired horizon outcomes and allocation cost. Historical
observational runs can pretrain trajectory representations and a runtime model,
but cannot manufacture the missing alternative's endpoint. A four-arm experiment
on two topologies adds at most two independent topology groups, regardless of
millions of stored evaluations. Do not pretend it is enough for a general neural
controller. A credible pilot dataset needs tens of independent public training
topologies with several paired decision states each, and held-out topology groups;
its actual GPU budget must be proposed from chosen branch horizons, not hidden
inside an allegedly free model-training stage.

**Censoring and shift:** stopped branches give a lower bound on achieved gain,
not evidence that later improvement is zero. Record stop reason and policy
propensity; forced lottery continuation supplies observations beyond selection.
Use topology-grouped training/validation/test splits, with donor exclusion too;
keep all states, repeats and ancestry from a topology on the same side. Calibrate
predictive intervals and regret against always-continue/uniform allocation on
held-out full horizons. A model with nominal uncertainty but no held-out coverage
check must not decide to discard nearly all search diversity.

A small temporal/set model can encode loss progress, feasibility, gradient norm,
step displacement, age, remaining time and public parameter-role information.
Use invariant aggregation across variable-dimensional topology graphs only after
simple trajectory features demonstrate predictive value. This avoids repeating
EXP057/058's representation-first error. No pretrained general learning-curve
model is assumed transferable to these discontinuous best-feasible trajectories.

**Decisive ablation:** same action set, starts, optimizer, maturation floors and
compute versus uniform action allocation; then shuffle the model's state features
within matched elapsed-time bins. The first tests policy value; the second tests
whether real state information, rather than altered action frequencies, matters.
Fail if net four-hour gain disappears after fitting/inference cost or calibration
fails on held-out topology groups. This is not ready for tonight's experiment;
claiming otherwise would repeat EXP061's label insufficiency.

## Primary sources and applicability

- [Jamieson and Talwalkar, non-stochastic best-arm identification](https://proceedings.mlr.press/v51/jamieson16.html)
  frames allocation to evolving optimization processes. Its favorable-condition
  results do not certify early elimination when basin trajectories reverse ranks.
- [Jaderberg et al., Population Based Training](https://arxiv.org/abs/1711.09846)
  demonstrates joint state/hyperparameter adaptation in training. Copying weights
  is an analogy for optimizer-state migration, not evidence for our objective.
- [Rakotoarison et al., In-Context Freeze-Thaw BO](https://proceedings.mlr.press/v235/rakotoarison24a.html)
  provides an amortized learning-curve allocation direction. Its HPO priors are
  not validated for multi-hour constrained physical basin transitions.
- [Cost-Sensitive Freeze-thaw BO](https://arxiv.org/abs/2510.21379)
  explicitly addresses unequal continuation costs. We still need real fork
  outcomes and must count model work against an exact-gradient baseline.
- [Fontaine and Nikolaidis, Differentiable Quality Diversity](https://papers.nips.cc/paper_files/paper/2021/hash/532923f11ac97d3e7cb0130315b067dc-Abstract.html)
  motivates preserving several useful regions. We lack validated physical
  behavior descriptors and their public derivatives; do not copy its measure-
  gradient machinery or optimize archive coverage instead of the benchmark loss.

## What the large arrays buy

Endpoints and complete curves suffice for this design discussion. Full evaluated
coordinates, gradients, feasibility and lineage states let us test whether
trajectories really enter new regions, diagnose saturation/conditioning, verify
replacement correctness, estimate trajectory features, and reproduce the exact
scores. They are valuable audit and future representation data. They are not
millions of independent examples of which unchosen action would have been better.
Waiting for every byte is not necessary to draft policies; full closure remains
necessary for claims requiring full replay. No experimental gain or top-three
ranking follows from this review.
