# Public NAAdam, parallel search, literature, and competition rules

Date: 2026-09-01
Scope: read-only scientific and rules audit; no participant code reuse, provider
action, or submission action

Terminal note: the later EXP-076 launch stopped during dependency setup with
zero Objective evaluations. Its frozen comparisons and conditional p2/p4/p8
stage therefore remain unevaluated; see
[`exp076_terminal_setup_failure_2026-09-01.md`](exp076_terminal_setup_failure_2026-09-01.md).

## Executive finding

The official public `NAAdamGD` is clipped Adam with decaying Gaussian noise.
Archive reanchoring, Adam-state resets, and p2/p4/p8 population execution are
separate mechanisms added by our experimental program; they are not features of
the official class.

The ingredients are established in prior research: Adam, annealed gradient
noise, perturbed gradient methods, restart and iterated-local-search strategies,
and parallel multistart/population management all predate this competition. What
is not established is that the exact Learn2Design combination, schedule, and
feasibility policy are superior on hidden UIFO topologies. That requires matched
experiments.

Round-1 rank proves the evaluated artifact's aggregate result on that round. It
does not isolate which mechanism caused the result, prove that a public
repository matches the submitted ZIP, or establish superiority under a different
runtime, topology set, seed path, or wall-clock allocation.

## What the public NAAdam recipe actually is

The official
[`NAAdamGD` source](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/learn2design/example_algorithms/na_adam_gd.py)
defines:

- Adam after global-gradient-norm clipping at `1.0`;
- learning rate `0.1` by default;
- Gaussian noise decaying from `0.3` toward `0.0`;
- exponential or linear annealing;
- noise added to the Adam update by default, with parameter injection optional;
- a relative noise cap of `0.25` times the Adam-update norm from iteration 500;
- either an iteration-based anneal (`5000` iterations by default) or a
  budget-fraction anneal.

The official
[`uifo_na_adam_gd.py` recipe](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/learn2design/scripts/uifo_na_adam_gd.py)
selects learning rate `0.1`, exponential noise, and
`noise_anneal_budget_fraction=0.5`. Therefore the source-pinned public recipe
used by EXP-076 is not merely the class defaults.

Neither source adds archive20/archive60 reanchoring, full Adam-state reset, or a
parallel population. Those are clean experimental additions:

1. `official-naadam`: the source-pinned public recipe;
2. `reset-naadam`: the same recipe plus feasible-archive reanchor/full-state
   resets at 20% and 60% of scored time;
3. p2/p4/p8: independent noisy trajectories evaluated as one batched population.

## Academic map: established principle versus unproven transfer

| Element | Primary source and established result | What it does not prove here |
|---|---|---|
| Adam | [Kingma and Ba](https://arxiv.org/abs/1412.6980) introduced adaptive first- and second-moment stochastic optimization. | It does not establish the UIFO learning rate, clipping, noise, or restart policy. |
| Annealed gradient noise | [Neelakantan et al.](https://arxiv.org/abs/1511.06807) reported that annealed Gaussian gradient noise can improve optimization of difficult deep networks. | Their models and schedule are not the Learn2Design objective or exact public recipe. |
| Langevin noise | [Welling and Teh](https://icml.cc/2011/papers/398_icmlpaper.pdf) couple stochastic gradients and calibrated noise while annealing the step size toward posterior sampling. | SGLD targets sampling and prescribes a different noise/step relationship; public NAAdam is not an SGLD implementation. |
| Perturbed gradient descent | [Jin et al.](https://proceedings.mlr.press/v70/jin17a.html) prove saddle escape for a specific perturbed-GD procedure under smooth nonconvex assumptions. | The guarantee does not transfer automatically to Adam, continuous noise, constraints, or the UIFO loss. |
| Gradient warm restarts | [Loshchilov and Hutter](https://arxiv.org/abs/1608.03983) show an anytime benefit from learning-rate warm restarts. | SGDR does not reanchor parameters to a feasible incumbent or clear Adam's entire state. |
| Reanchor/perturb/refine | [Iterated Local Search](https://arxiv.org/abs/math/0102188) formalizes repeated perturbation followed by local improvement around selected incumbent solutions. | The fixed 20/60 wall-clock policy and feasibility archive remain bespoke. |
| Multistart and parallel search | The [Handbook of Metaheuristics](https://link.springer.com/book/10.1007/b101874?detailsPage=toc) contains established multistart and parallel-strategy treatments. | More simultaneous trajectories need not improve a fixed-time result; depth and memory are traded for breadth. |
| Adaptive population replacement | [Population Based Training](https://arxiv.org/abs/1711.09846) runs workers in parallel and replaces weaker partial runs from stronger ones. | It optimizes model training and hyperparameters, not UIFO designs; resemblance does not establish equivalence. |

**Proven:** the mechanisms have scientific precedent.
**Inference:** their combination is a sensible hypothesis for multimodal UIFO
search.
**Not proven:** the exact noise cap, reset thresholds, population size, or
combination produces robust hidden-topology improvement.

## What p1, p2, p4, and p8 mean in plain language

`pN` is the number of optimizer trajectories maintained inside one algorithm
run:

- p1 follows one Adam trajectory;
- p2 follows two;
- p4 follows four;
- p8 follows eight.

JAX batches the population's objective/gradient calculation with `vmap`, letting
one GPU process several candidates in one compiled operation. This is not eight
GPUs and not automatically an eightfold speedup. The GPU reuses parallel compute
capacity, but memory consumption increases and the batched operation still has
overhead.

The scientific tradeoff is breadth versus depth. If p8 delivers `2.2x` as many
total evaluations as p1 in the same wall time, each of eight chains receives
only about `2.2 / 8 = 27.5%` of p1's optimizer generations. It explores more
trajectories but refines each one less deeply. A smaller p2 or p4 may preserve
more local refinement while still using otherwise idle GPU capacity.

EXP-076 starts every pN population from the same explicit matched fork. Chain 0
keeps the p1 noise-key path and additional chains receive deterministic,
domain-separated keys. It is therefore a controlled multi-trajectory noise test,
not classical multistart from unrelated initial points. Separate campaign arms
or processes are also different from population batching and may contend for the
same GPU.

## Round-1 baseline and ranking: exact claim boundary

The organizer's
[Round-1 post](https://www.linkedin.com/feed/update/urn:li:activity:7500275218477830146/)
states that its image shows all teams that beat the strongest baseline. The
provided graphic places the organizer `NAAdamGD` point at `0.590 +/- 0.057` and
our Round-1 result was `0.885837`, rank 31/43. Thus our evaluated submission was
numerically worse than that displayed organizer point.

This does **not** identify the executable recipe behind `0.590`. The public
evidence does not include the organizer invocation, ten topology rows, seeds,
source fingerprint, or runtime fingerprint. EXP-076 must therefore be described
as a reproduction of the **source-pinned public recipe**, not an exact
reproduction of the `0.590` organizer run.

The official [scoring contract](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md)
takes the best feasible loss on each of ten hidden topologies and then averages
the ten minima. Consequently:

- a lower mean does not prove a win on every topology;
- a few large topology wins can dominate the mean;
- a rank does not separate initialization, optimizer dynamics, batching,
  feasibility handling, compilation, or randomness;
- public participant source cannot be equated with submitted bytes without an
  organizer-provided ZIP fingerprint;
- a multi-mechanism submission does not reveal which mechanism caused its rank.

## Why rank 4 has not been replicated

The public rank-4 repository exposes a multi-mechanism portfolio combining
dataset-based starts, screening, parallel Adam refinement, and adaptive
population management. We have not run its published implementation, do not
have an organizer hash binding it to the evaluated submission, and do not have
its ten hidden raw rows. Copying or running our own p8 archive-reset optimizer is
not a reproduction of that system.

The Round-1 forensics therefore support only two bounded claims:

1. broader basin allocation is a credible explanation for part of the frontier
   gap;
2. the rank-4 public system is a hypothesis source, not a validated new baseline
   for our campaign.

## How EXP-075 and EXP-076 fit together

[`EXP-075`](exp075_terminal_result_2026-09-01.md) tested submission 48 against
our own p8 archive20/archive60 family on six fresh matched pairs plus one exact
repeat. p8 delivered `2.186x--2.220x` total throughput and won 4/6 primary pairs,
but its worst harm was `+1.539675`. On the repeated identical state, the effect
reversed from `-2.346304` to `+1.803951`. It failed the bounded-harm and repeat
gates, so the exact p8 family was rejected.

EXP-075 proves that population batching can use the GPU more efficiently. It
also proves that throughput alone is insufficient and that a favorable primary
mean can hide severe harm and same-state instability.

[`EXP-076`](../../../lab/experiments/exp076/preregistration.md) changes the
question in stages:

1. compare exact submission 48, exact public-recipe NAAdam p1, and NAAdam p1
   plus only archive20/archive60 resets;
2. require replicated loss improvement with no directional repeat
   contradiction;
3. only after a Stage-A pass, profile the selected family at p2, p4, and p8;
4. treat Stage-B loss as descriptive and nominate only the smallest population
   reaching `1.8x` throughput for a separately replicated future test.

This prevents choosing a population size before establishing that its underlying
p1 optimizer family is competitive. It also directly tests whether p2 or p4
offers a better breadth/depth balance than the rejected p8 archive-reset family.

## License and competition-rule boundary

**Verified repository facts**

- The official challenge code is [MIT licensed](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/LICENSE).
- The rank-4 fork has a root [MIT license](https://github.com/Imbernoulli/Learn2Design-2026/blob/main/LICENSE)
  whose notice names Artificial Scientist Lab; it does not separately describe
  copyright in later participant additions.
- The other reviewed public participant repository states that its original
  code and documentation are MIT licensed and upstream material retains its own
  terms; see its [repository](https://github.com/YesterdaysLemon/learn2design)
  and [license](https://github.com/YesterdaysLemon/learn2design/blob/main/LICENSE).

The official
[submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md)
do not explicitly prohibit reading public repositories. They do say that
competition entries are kept out of public pull requests to reduce copying,
list submission of work that is not one's own without attribution as a
disqualification condition, and require top-10 finalists to provide source for
manual review.

**Inference, not an organizer ruling:** an MIT license can permit use and
modification when its notice is preserved, but it does not by itself establish
competition originality or acceptable attribution. Public visibility alone also
does not grant reuse rights where no license exists.

The lowest-risk research policy is therefore:

1. use participant repositories to identify hypotheses, not as drop-in
   submissions;
2. trace mechanisms to the academic literature and independently implement one
   change at a time;
3. keep a source/provenance log and cite any participant work that materially
   influenced the design;
4. preserve applicable license notices for any reused code;
5. obtain a written organizer clarification before direct participant-code
   reuse in a competition submission.

## Process lesson

The official NAAdam source was public before our Round-1 campaign, and our
baseline table recorded NAAdam, but we did not run a source-pinned matched
reproduction. That was an inventory and prioritization failure, not evidence
that the underlying literature was unavailable. The campaign concentrated on
local Adam/reset variants before exhaustively reproducing every official
runnable baseline and before testing population breadth with adequate
replication.

The correction is procedural: inventory official baselines first, reproduce
their exact public invocations under matched identity, map mechanisms to prior
work, then run single-change ablations with fresh topologies and repeats.

## Primary source set

- Official challenge: [repository](https://github.com/artificial-scientist-lab/Learn2Design-2026),
  [NAAdam source](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/learn2design/example_algorithms/na_adam_gd.py),
  [public recipe](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/learn2design/scripts/uifo_na_adam_gd.py),
  [submission rules](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/submission.md),
  [scoring](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/scoring.md),
  and [license](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/LICENSE).
- Round-1 organizer statement:
  [LinkedIn post](https://www.linkedin.com/feed/update/urn:li:activity:7500275218477830146/).
- Participant-license audit:
  [rank-4 fork license](https://github.com/Imbernoulli/Learn2Design-2026/blob/main/LICENSE)
  and [rank-14 repository license](https://github.com/YesterdaysLemon/learn2design/blob/main/LICENSE).
- Academic sources: [Adam](https://arxiv.org/abs/1412.6980),
  [annealed gradient noise](https://arxiv.org/abs/1511.06807),
  [SGLD](https://icml.cc/2011/papers/398_icmlpaper.pdf),
  [perturbed GD](https://proceedings.mlr.press/v70/jin17a.html),
  [SGDR](https://arxiv.org/abs/1608.03983),
  [Iterated Local Search](https://arxiv.org/abs/math/0102188),
  [multistart/parallel metaheuristics](https://link.springer.com/book/10.1007/b101874?detailsPage=toc),
  and [Population Based Training](https://arxiv.org/abs/1711.09846).
