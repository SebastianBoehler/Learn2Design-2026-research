# Fast search in a high-dimensional design space

Research note, September 7, 2026. Literature mechanisms and proposed diagnostics;
no new algorithm, GPU run, or measured improvement is claimed here.

## What the user's capture-the-flag intuition is called

The closest terms are **target hitting time**, **first-passage time**, and
**budgeted global optimization**. A policy choosing search actions can be framed
as **finite-horizon optimal control** or, for a fixed target, a **stochastic
shortest-path problem**. The cost of an edge is computation time.

For topology G, define the feasible target set and its first encounter:

\[
A_q(G)=\{x:\mathrm{feasible}(x), L_G(x)\le q\},\qquad
\tau_q=\inf\{t:x_t\in A_q(G)\}.
\]

There are usually many acceptable points, rather than one known flag location.
The useful question is which action makes reaching a better feasible region
likely before the clock expires. COCO uses target-attainment runtimes for
optimizer assessment; here wall-clock seconds must be primary because evaluation
throughput changes with batching. Evaluation counts remain a diagnostic.
[Hansen et al., COCO performance assessment](https://arxiv.org/abs/1605.03560).

The actual competition minimizes the best feasible loss at four hours, averaged
across hidden topologies. A fixed target is an explanatory lens, not a replacement
objective. A method that reaches 0.5 quickly but never reaches 0.2 can lose to a
slow starter. Curves over several thresholds reveal this tradeoff. Local rules
also permit negative sensitivity-derived losses; zero is not a proven optimum.
See [scoring](../scoring.md) and [loss FAQ](../dfbench/FAQ.md).

## Why the shortest geometric route is not the right optimization

A straight line requires knowing where the destination is. Here we discover the
landscape by evaluating it. Jumping to a distant parameter vector is cheap;
finding out whether it is useful costs simulation time. No physical robot must
traverse every intermediate point, and intermediate evaluated designs may be
infeasible as long as the reported incumbent is feasible.

A tiny move through a badly conditioned valley may take many expensive updates.
A large donor jump can reach a promising region immediately. Conversely, distant
starts can waste most of the remaining budget recovering feasibility. Parameter
length and useful search progress are different quantities.

The most useful mental picture is a team exploring unknown valleys: starts choose
valleys, gradients descend locally, step sizes govern refinement, and replacement
moves a worker to another valley. The map remains incomplete. A* or Dijkstra on a
grid of all parameter combinations would require constructing an enormous map;
they do not provide a shortcut to the unknown objective.

## A precise bridge to the meta-learning layer

Our modeling proposal: let s include the incumbent, population, optimizer moments,
recent observations, public topology context, and remaining budget b. Actions
include continuing a block, changing step size, replacing a slot, or changing
population size. Each action consumes a measured duration c and produces state s'.
With a feasible incumbent, the finite-horizon value is conceptually

\[
V(s,b)=\min_a\mathbb E[V(s',\max(0,b-c))\mid s,a],
\qquad V(s,0)=L_{\mathrm{best,feasible}}(s).
\]

Include a stop action and the official no-feasible-result rule in a full model.
Variable action durations make this a semi-Markov formulation. Full history or a
belief over unknown landscapes is needed for an exact Markov state; a compact
feature vector is an approximation. This is a modeling connection to dynamic
programming, not a claim that we can solve a high-dimensional HJB equation now.
[Bertsekas, stochastic shortest-path lecture](https://ocw.mit.edu/courses/6-231-dynamic-programming-and-stochastic-control-fall-2015/resources/mit6_231f15_lec17/).

A learned controller would approximate action values: “With 35 minutes left,
which action improves the final incumbent most?” It should not merely predict
which chain currently has the lowest loss. A worse-looking chain may have higher
future value or reach a complementary basin. Action labels need matched forks;
observing the chosen action alone supplies no counterfactual.

Terminal recommendation quality also connects to **simple regret** and pure
exploration, rather than cumulative reward. Standard bandit theorems cannot be
imported directly: optimizing chains evolve, share resources, and interact.
[Zhao et al., 2023](https://proceedings.mlr.press/v202/zhao23g.html).

## Restarts and population width: useful equations, limited guarantees

For independent identical trials with target time tau, sharp restart at r gives

\[
\mathbb E[T_r]=\frac{\mathbb E[\min(\tau,r)]}{\Pr(\tau<r)}.
\]

This exposes the tradeoff: avoid long unsuccessful attempts without repeatedly
cutting off slow successes. The formula assumes renewal from the same independent
trial distribution and excludes restart overhead unless modeled explicitly.
Our archive resets and donor replacements retain information and change starts;
they are not these independent trials. Luby's universal restart guarantee therefore
does not prove our reset schedule optimal. A plateau alone does not establish that
continuing has lower value than restarting.
[Pal and Reuveni, 2017, Eq. 3](https://arxiv.org/html/1607.06048v3),
[Luby, Sinclair and Zuckerman, 1993](https://www.cs.utexas.edu/~diz/pubs/speedup.pdf).

For genuinely independent chains at fixed per-chain speed, failure to hit a target
by time T is the product of their failure probabilities. On one GPU, adding chains
changes each chain's speed; shared donors also induce correlation. The benefit of
an additional slot depends on both its chance of a distinct useful discovery and
the refinement time it removes from other slots. Sixteen slots are not sixteen
independent GPUs. Keeping the incumbent in one slot does not preserve its former
single-chain wall-clock trajectory.

Classical basin hopping explicitly alternates perturbation and local minimization
so search operates over attraction basins. Rank-4's donor/replacement mechanism
has that global/local flavor; an Adam-state reset alone does not change basins.
[Wales and Doye, 1997](https://doye.chem.ox.ac.uk/abstracts/jpc97.html).

## Geometry: change the ruler before assuming more exploration helps

Even steepest descent depends on how movement is measured. With a positive-definite
metric M, the locally steepest direction is proportional to -M^{-1} grad L.
Preconditioning can reduce wasted oscillation in narrow valleys. It does not
identify a distant better basin or guarantee a faster four-hour outcome.

Natural gradient uses a statistical model's Fisher metric. A scalar simulator loss
alone does not supply that statistical model. Natural evolution strategies instead
define a distribution over proposals and update its distribution parameters using
natural gradient; this is distinct from preconditioning the simulator gradient.
[Amari, 1998](https://doi.org/10.1162/089976698300017746),
[Wierstra et al., 2014](https://jmlr.org/papers/v15/wierstra14a.html).

A concrete local geometry issue already exists in the documented sigmoid mapping:
x=l+(u-l)sigmoid(z). Its Jacobian is J=(u-l)sigmoid(z)(1-sigmoid(z)).
By the chain rule, grad_z L=J grad_x L. For plain gradient descent, the induced
small physical-space step is approximately -eta J^2 grad_x L. Near bounds,
small mapped gradients can therefore reflect saturation, not a well-solved basin.
Adam changes this calculation through its moments and epsilon; do not apply the
plain-GD formula to claim exact Adam behavior. Blindly dividing by tiny J is
unstable. See [Objective mapping contract](../dfbench/Objective-API-Reference.md).

Active subspaces estimate C=E[grad L grad L^T] under a specified sampling measure
and identify directions of large average sensitivity. A clear spectral gap can
motivate reduced search, but gradients sampled in one basin only support a local
claim. Low-sensitivity directions can still lead to different basins or feasibility
boundaries. Parameter PCA identifies variance, not objective sensitivity; neither
reconstructs unseen landscape geometry. Across topologies, parameter dimensions
and component roles vary; averaging covariance matrices needs a justified semantic
alignment first, not merely matching vector indices.
[Constantine and Gleich, 2014](https://arxiv.org/abs/1408.0545).

TuRBO illustrates local models plus allocation between regions. Its lesson is to
model promising local regions rather than uniformly cover the entire space. Using
its GP machinery here would require a new wall-clock cost justification, especially
when simulator gradients are available and tens of thousands of points accrue.
[Eriksson et al., 2019](https://arxiv.org/abs/1910.01739).

## What this changes in our next experiments

1. **No extra GPU: target-attainment audit.** From validated full raw traces,
   reconstruct first feasible crossing times for fixed descriptive thresholds,
   for example 1.0, 0.5, 0.3, 0.2. Retain failures as right-censored at four hours;
   do not average only successes. Report topology-level observations rather than
   pretend individual evaluations are independent replicates. Thresholds chosen
   after seeing results are descriptive, not a preregistered selection gate.
2. **Keep EXP096 intact.** Fixed versus decaying LR is a direct refinement-speed
   test on existing 377/379 references. Inspect the whole attainment curve and
   final endpoint. An early lead that reverses is scientifically informative.
3. **If testing replacement next:** compare native rank-4 against one precise
   change to its replacement recipe, preserving width, donor screen, LR and
   budget. Separate position replacement from moment reset when defining the
   intervention. Existing native runs can serve as development references after
   identity/runtime checks; fresh confirmation comes after selection.
4. **Before learning allocation:** collect matched continue/replace forks with
   remaining time and optimizer state. Optimize final feasible improvement,
   not immediate loss decrease or generic exploration reward. Existing scalar
   logs cannot reveal counterfactual basin quality or reconstruct missing vectors.
5. **Geometry telemetry only if warranted:** sample mapping saturation and
   gradient/update alignment in a future bounded diagnostic. Measure overhead.
   Do not add full Hessians, a GP or dense trajectory logs to active runs.

Current local evidence constrains these proposals: EXP082's curvature relay lost
all three full pairs; EXP090's particular adaptive replacement rule lost both
short pairs; EXP091's wider random starts lost its one diagnostic comparison.
Those results reject tested recipes, not all curvature, allocation or multistart
methods. Conversely, renaming an old failed idea “optimal control” creates no new
evidence. See current [STATUS](../../STATUS.md) and the experiment catalog.

The immediate opportunity is to improve the decision of **where to spend the next
minute**, while retaining enough depth to finish promising trajectories. The new
mathematical framing helps specify measurements and action labels; it does not
justify replacing the validated recipe with an untrained controller this week.

## Problem-specific metric audit

Independent code reading found an important distinction in the native screen:
`C` contains unbounded logits, but its diversity coordinates are
`(C - physical_lower) / physical_range` (rank4_compatible.py, lines 914–938).
Pairwise offsets cancel, so the actual distance is

\[
d(z_i,z_j)^2=\sum_k (z_{ik}-z_{jk})^2/(u_k-l_k)^2.
\]

This is a **weighted logit metric**, not normalized physical-space distance.
The documented bounds span 1 for reflectivity, 720 degrees for tuning, and
3999.9 meters for length. For equal logit differences, the metric gives length
roughly sixteen million times less squared weight than reflectivity. Changing
physical units would change these weights despite unchanged normalized physics.
The installed Objective keeps physical bounds when switching to unbounded mode;
its overview's older parenthetical about infinite bounds is inconsistent with
that implementation. The native kick metric instead compares sigmoid(X) with
normalized bounded donor vectors.

This discrepancy identifies a testable implementation assumption, not a free
score improvement. The weighted logit metric may accidentally be a useful prior:
reflectivities strongly affect coupling, and logit distance magnifies distinctions
near bounds. Replacing the screen coordinates with sigmoid(C) restores the stated
unit-invariant physical normalization but also compresses those distinctions and
changes which basins receive all later compute. Equal normalized coordinate
weights are not equal physical or objective importance. Treat it as a new
single-change variant, preserve the native reference, and measure four-hour loss.

Farthest-point screening covers its chosen coordinate metric; it does not measure
the probability of distinct downstream minima. Even two visibly distant parameter
vectors can descend into the same basin. Conversely, nearby points on opposite
sides of a basin boundary can have different futures. Behavioral fingerprints
can improve the meaning of diversity, but similar initial power/violation vectors
do not guarantee similar final sensitivity, and their scaling is another prior.

“Diverse designs” also requires care about physical symmetries:

- The installed squeezer component uses `exp(2i*radians(angle))`, so its component
  response is 180-degree periodic. Ordinary Euclidean distance can count an
  equivalent angular setting as far away. A periodic feature representation is
  plausible only for parameters whose complete objective dependence is verified.
- Mirror tuning cannot automatically use the same rule: surface phase contains
  `2*radians(tuning)*n*(1+frequency/F0)` and a mechanical-sideband correction
  contains `exp(i*radians(tuning)*frequency/F0)`. A carrier-only symmetry need not
  be exact across frequencies and optomechanical couplings.
- Length affects propagation through `exp(-2*pi*i*f*length*n/c)`. A period at one
  frequency need not be a common period for the broadband objective. Tied space
  variables and asymmetric boundary devices also limit graph relabeling symmetry.

These observations come from read-only inspection of the installed public
simulator source, not private Objective internals or unlogged evaluations.
The general phase conventions agree with the official
[Finesse mirror description](https://finesse.ifosim.org/docs/latest/usage/model_building/elements/optics/mirror.html)
and [sideband equations](https://finesse.ifosim.org/docs/latest/usage/plane-waves/input_fields.html).
Source hashes for this audit are retained in
`run_data/research_20260907/geometry_source_audit.json`; no simulator calls ran.

## Existing measurements already illustrate hitting-time tradeoffs

The parent analysis reconstructed first feasible target crossings from twelve
previously validated, hash-matched raw rows. The table is descriptive; times are
minutes after logging starts and “>240” means not reached within the budget.

| Topology | Control to 0.5 | Rank-4 to 0.5 | Rank-4 to 0.2 |
| --- | ---: | ---: | ---: |
| 377 | 26.3 | 27.7 | 143.8 |
| 378 | 40.8 | 22.9 | >240 |
| 379 | >240 | 105.8 | >240 |
| 380 | >240 | 43.1 | 220.7 |

On 377, control reaches the easy 0.5 flag slightly earlier, but rank-4 subsequently
reaches 0.2 while control never does. On 380, reaching 0.2 requires about 3h41min.
This directly demonstrates why early target speed cannot replace final quality,
and why short experiments can miss an important late refinement phase. It does
not attribute the late gain to LR decay; EXP096 supplies that intervention.
The 378 recovery retains its already-documented allocation/NumPy RECORD caveat.
Exact rows, timestamps and source hashes:
`run_data/research_20260907/target_attainment.json`.
