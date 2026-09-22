# Sequential decisions: buy useful terminal outcomes, not attractive prefixes

September22,2026. Independent sequential-decision/metareasoning review. Read the
current STATUS, AGENTS, contracts, public API, September22 evidence synthesis and
September13 literature-allocation review before this draft; no other new persona
review was consulted. New overnight outcomes remain pending. No cloud, Objective
calls, implementation or frozen-source changes were made.

## First-principles objective

Let b be the best **legally logged feasible** loss, S the complete population
state/history, and h the seconds remaining. The value of a search policy is
V(S,b,h)=inf_policy E[b_final | S,b,h]. The outer objective averages this value
across unseen topologies. Actions change optimizer states, reveal information,
and consume time; they are not independent draws from stationary bandit arms.

A useful action comparison is the difference between two complete remaining-time
policies, including the time that evaluation, compilation, model fitting and
controller work displace. A greedy expected-improvement-per-second index is only
an approximation: a branch with negligible immediate gain can enable a later
large improvement, and another branch may already cover the same opportunity.

There is one subtle exception to the warning about cumulative rewards:
undiscounted increments r_t=b_(t-1)-b_t telescope to b_0-b_T. Such rewards encode
our endpoint exactly once a finite feasible incumbent exists. Summed raw losses,
discounted increments, mean improvement per call, or a different normalizer do
not. Even the telescoping reward does not make the process a stationary bandit
or solve its delayed-credit and state-transition problems. Use explicit handling
before the first feasible point; do not subtract infinities.

[Hay et al., Selecting Computations](https://arxiv.org/abs/1207.5879) distinguishes
selection from cumulative bandit reward. Here the distinction is stronger:
computation can directly improve the scored incumbent, not merely improve our
belief about which already-existing action is best. Optimizer memory and the
remaining deadline belong in the state, not just the latest scalar loss.

## Complementarity matters more than an algorithm's standalone rank

For a fixed collection A of experiments with specified costs and jointly defined
outcomes Y_a, incumbent-relative utility is
U(A)=E[max_(a in A) (b-Y_a)_+]. Adding a method is valuable when it improves the
cases where the current collection fails. Two methods with equal marginal
performance but perfectly correlated outcomes have little diversification value;
a worse-mean method can still cover a useful residual failure mode.

For fixed potential outcomes, the pointwise maximum gives diminishing set
marginal returns; expectation preserves this property without needing independent
outcomes. This observation does **not** establish adaptive submodularity for our
search: changing allocation changes the outcomes themselves; learning can reveal
strong complementarities; maturation returns need not be concave. The guarantees
in [Golovin–Krause](https://arxiv.org/abs/1003.3967) require the relevant adaptive
property, which has not been shown here. This paragraph's application is our
mathematical inference, not a theorem about the detector simulator.

Current fixed/native results suggest complementary failure patterns: fixed423
is much better (-0.206510 versus0.356683), whereas native424 is better (0.151675
versus0.187245). This is two reused cases, not an estimated joint distribution.
Taking the minimum of both completed four-hour runs constructs an eight-GPU-hour
oracle. It is not a demonstrated four-hour portfolio. Splitting one GPU can
remove the depth needed for either method's late gains.

[Streeter et al., Combining Multiple Heuristics Online](https://www.cs.cmu.edu/~dgolovin/papers/aaai07a.pdf)
provides scheduling and portfolio theory for time-to-solution. We can borrow
explicit accounting and state-preserving interleaving, but our continuous loss
and fixed deadline differ from their stopping-on-solution problem.
[GP-Hedge](https://mwhoffman.com/papers/hoffman_2011.pdf) also warns that portfolio
choices change later states: its regret cannot simply be equated with running
the best underlying strategy alone. Surrogate rewards for unchosen proposals
are predictions, not observed counterfactual results.

## Architecture A: protected static portfolio, viable without new training data

This deliberately simple complete policy is the control that a clever allocator
must beat. It asks whether discovery diversity repays lost refinement depth.
It is a proposal for later consideration, not an alteration to submitted jobs.

1. Use one supplied Objective and one global 14400-second clock. Reuse the exact
   common native 1024-point screen once. Construct native's 16 starts and fixed
   proposal's 16 starts, charging its 8192 value evaluations and all selection.
   Reproduce each initializer before combining them; share only byte-identical
   common work, not hypothetical free results from a separate run.
2. Retain two isolated 16-chain optimizer/controller states with separate RNG
   streams, native local schedules and recorded lineage identities. State
   includes moments, correction ages, donor/selection counters and archives.
3. Alternate one complete 16-point gradient sweep from each population. Each
   sweep uses four useful gradient batches of4. Both sixteen-slot populations
   retain their allocation; do not prune either because its 30/45-minute prefix
   is worse. Any registered native replacement operates only inside its group. All clock-dependent
   schedules use the actual shared scored clock; do not secretly give each arm
   its own four-hour timer. No migration is needed in this first version.
4. Stop at the global deadline and return the best feasible point logged by
   either population. Retain actual time spent on setup, each population's
   evaluations, updates and bookkeeping. Population width is 32 but only 16
   points are requested per sweep, so this does not require two GPUs.

**Cost:** the extra 8192 value evaluations are real; each constituent receives
roughly half the subsequent gradient sweeps, not four hours of standalone work.
The exact split in seconds can differ because event/bookkeeping costs differ.
Parameter/moment storage is tiny relative to simulator memory; throughput,
compilation and state-switch costs still require measurement. All online costs
count. Existing APIs `vmap_value_aux` and `vmap_value_and_grad_aux` suffice; no
private simulator calls or prelogging instance scores are required.

**Hypothesis:** distinct initialization paths cover complementary reachable
regions enough to offset reduced work per path. **Falsifier:** on a prospectively
chosen full-budget panel, the portfolio fails to improve the equal-topology mean
against the preset strongest single policy, or violates the preregistered harm
limit, with all setup costs charged. Tail coverage alone cannot offset a worse
mean for this competition objective.
A bad 45-minute portfolio curve cannot falsify four-hour performance.

**Mechanism check:** verify exact initializer identities,32 state slots,
full batches, correct global-clock schedules, no reset on switching, and total
actual time. **Full-budget comparison:** native16, fixed16 and the portfolio;
use current submission213 as an additional broad reference, not the sole bar.
Where valid controls already exist, candidate-only development is economical;
small effects need contemporary repeats because historical seeds are not enough.

**Attribution if promising:** compare mixed native/fixed with native/native and
fixed/fixed interleavings at the same 32-chain scheduling shape. This separates
initializer complementarity from greater breadth. Do not pretend mixing curves
predicts any of these executions. A quarter-share allocation is a later policy,
not a posthoc adjustment to rescue a failed half-share protocol.

**Failure modes:** insufficient maturation at half throughput; duplicated
regions; fixed proposal setup harms both populations; global-clock decay occurs
with fewer updates; one population is genuinely dominated. Overnight evidence
may select better constituents, but should not expand the portfolio without a
new complete budget and a predicted residual benefit.

## Architecture B: learn the value of remaining-budget schedules

Use the same legal portfolio engine, but learn a **schedule decision**, not a
physical-loss surrogate or a myopic per-chain winner. Start with one decision
at global 2h. Choose among three frozen schedules for the remaining budget:
three sweeps of A per one of B, equal alternation, or one of A per three of B.
Neither population receives zero work. All states remain resumable, and there
is no cross-population state averaging. This restricted initial action set makes
causal labels and decision regret more tractable than arbitrary switching.

Train a small distributional outcome model Q(S,b,h,allocation) for final global
best feasible loss. Inputs include public topology context, each population's
progress and feasibility history, optimizer ages, time/cost, and the shared
incumbent. Represent both populations jointly: individual expected endpoints
miss their overlap and correlated failures. Predict at the actual finite
remaining horizon, never an asymptotic optimum. Choose the allocation with the
lowest predicted endpoint; evaluate selection regret and uncertainty, not merely
loss-prediction MSE. Fixed architecture A remains the comparison policy.

**Data:** from the same complete 2h state, execute all three remaining 2h schedules
as separately accounted development branches. A twelve-topology pilot costs
12×(2h prefix +3×2h tails)=96 scoredGPUh before warmup, repeats or engineering.
This is a planning calculation, not an authorized campaign. Existing compatible
complete prefixes might reduce acquisition cost, but observational trajectories
cannot supply the two unchosen schedule outcomes. Twelve groups are a pilot,
not evidence that a neural controller generalizes.

Keep exact state/source/base identities and randomization in each branch. Fit a
small model first; decision-focused training can penalize selected-schedule
regret directly when all action outcomes exist. There is no need to differentiate
through the private simulator. [Wilder et al.](https://arxiv.org/abs/1809.05504)
shows why prediction accuracy and decision value differ; its combinatorial
optimization construction is not a ready-made detector controller.

**Split:** topology/known equivalence/lineage groups must stay together across
training, calibration and untouched testing, including donor assets and feature
normalization. Equal-weight topology loss prevents dense families dominating.
The public 29650 endpoint rows over 12437 exact topology strings are not schedule
labels; high-dimensional raw arrays do not multiply the independent task count.

**Censoring:** a best-so-far loss at an early stop is an upper bound on the
future minimum, not its final value. A target not reached at stopping time gives
a right-censored hitting time. These require different likelihoods. Rank-based
stopping is informative: retain why/how a branch was selected and randomized
continuation probabilities. Zero survival probability cannot be repaired by
importance weighting. Randomly protected full tails provide the missing support.
[Hutter et al.](https://arxiv.org/abs/1310.1947) motivates explicit censoring
models, but its runtime observations are not interchangeable with our loss bounds.

**Cost and falsifier:** include label acquisition in research cost and every
inference/feature update in online time. First measure inference overhead; keep
one 2h decision until it earns value. Fail the studied controller if held-out
full-budget decision regret does not beat equal allocation and a fixed
best-share schedule, or if uncertainty is systematically miscalibrated. A model
that picks the hindsight winner on training topologies is not evidence.

## Why importing freeze-thaw unchanged is the wrong shortcut

[Freeze-Thaw BO,2014](https://arxiv.org/abs/1406.3896) models decaying curves and
selects training work to learn the best asymptote. Our target is the best feasible
point actually obtained by a fixed deadline. Basin switches, corrections and
feasibility discovery create different events; smooth asymptote extrapolation
can confidently eliminate a late winner. [ifBO/FT-PFN](https://proceedings.mlr.press/v235/rakotoarison24a.html)
amortizes curve modeling, but a pretrained HPO prior still requires calibration
on our event-conditioned finite-horizon trajectories.

[CFBO](https://arxiv.org/abs/2510.21379) prices cost/performance and can choose
when to end the whole HPO process. We have an allotted deadline: the relevant
cost is displaced search opportunity, not an arbitrary preference for ending
before 4h. [Lin et al.,2025](https://arxiv.org/abs/2508.14818) also found that
learning-curve acquisition cost can erase a predictive scheduler's advantage.
These sources justify careful accounting, not a permanent rejection of learning.

## Choosing research experiments and reopening short-only families

There are two different information values. Inside a scored run, information is
useful only insofar as remaining actions improve that run. Across development
runs, information can improve which frozen policy we choose for future unseen
topologies. Entropy reduction about irrelevant parameters is not automatically
valuable in either setting. Ask which next deployment/research decision changes
under each possible observation, and compare that value with compute and delay.

Reopening procedure: (1) verify executed candidate horizon, activation and
comparator; (2) preserve its old outcome; (3) fix actual implementation defects;
(4) select a newly approved **complete 4h** evaluation with the intended schedule;
(5) report both early and final effects. No cosmetic algorithm change is needed
when the missing evidence is simply its proper horizon. Checked examples are
EXP075 parallel8 at 600s, EXP076R at 270s, and EXP121 selected allocation at 2700s.
They are short-horizon observations, not 4h family rejections. Conversely, QN's
current complete 4h losses and EXP082's complete relay losses remain negative
full-horizon evidence for those exact policies.

A practical research allocation should retain some full-budget slots for
short-screen losers, chosen prospectively rather than only resurrecting cases
that look attractive after later outcomes. Otherwise the observed archive is
selected twice: by early survival and by our retrospective taste. Freeze the
candidate list, topology splits and outcome rule; report all evaluated variants.
Repeated 423/424 selections, many checkpoints and oracle-best combinations must
not masquerade as independent confirmation. Broadening a real full-budget gain
and resolving repeat variance can have more decision value than a fifth rewrite.

Recommendation: first close the pending policies, then use a protected static
portfolio as the no-model test of complementarity if its constituents justify
one. Learn remaining-budget allocation only after acquiring real competing
schedule outcomes. Neither step promises a leaderboard position.
