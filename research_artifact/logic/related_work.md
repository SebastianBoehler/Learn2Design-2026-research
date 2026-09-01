# Related work and typed dependencies

## R01 — Agent-Native Research Artifacts

- **Citation:** Liu et al., *The Last Human-Written Paper: Agent-Native Research
  Artifacts*, arXiv:2604.24658v3, 2026.
- **Type:** artifact-structure dependency.
- **Import:** separate scientific logic, executable source, exploration graph, and
  raw evidence; link claims to experiments and exact evidence.
- **Bound:** the protocol improves information recovery and reproduction but does
  not guarantee scientific truth. Structured failure records may also over-anchor
  later agents, so every dead end remains scope-bounded.
- **URL:** https://arxiv.org/abs/2604.24658

## R02 — digital discovery of interferometric detectors

- **Citation:** Krenn, Drori, and Adhikari, *Digital Discovery of Interferometric
  Gravitational Wave Detectors*, Physical Review X 15, 021012, 2025.
- **Type:** mechanism and attainability dependency.
- **Import:** pool-based global/local search, donor selection, perturbation, and
  deep local refinement can discover non-human interferometer designs.
- **Bound:** different simulator, objective, frequency grid, and compute scale;
  numerical results are not Learn2Design benchmark scores.
- **DOI:** https://doi.org/10.1103/PhysRevX.15.021012

## R03 — Learn2Design challenge specification

- **Type:** evaluator and implementation dependency.
- **Import:** objective interface, feasibility rule, score aggregation, baselines,
  public dataset, and submission constraints.
- **Evidence:** `source:README.md`, `source:docs/scoring.md`,
  `source:docs/submission.md`, `source:docs/dfbench_overview.md`.

## R04 — adaptive restart for accelerated gradients

- **Citation:** O'Donoghue and Candès, *Adaptive Restart for Accelerated Gradient
  Schemes*, Foundations of Computational Mathematics 15, 715--732, 2015.
- **Type:** trigger-design analogy.
- **Import:** restart decisions can respond to observed harmful momentum instead
  of a universal iteration count.
- **Bound:** their guarantees concern accelerated convex schemes and do not cover
  Adam, feasibility archives, or this constrained non-convex objective.
- **DOI:** https://doi.org/10.1007/s10208-013-9150-3

## R05 — flexible restart in non-convex optimization

- **Citation:** Zhou et al., *Proximal Gradient Algorithm with Momentum and
  Flexible Parameter Restart for Nonconvex Optimization*, IJCAI 2020,
  1445--1451.
- **Type:** non-convex restart context.
- **Import:** flexible restart schedules can retain convergence guarantees for a
  particular proximal-gradient family, so dynamic timing is not inherently
  incompatible with non-convex optimization.
- **Bound:** the theorem does not transfer to archive jumps or Adam moments and
  cannot select our trigger threshold or reset count.
- **DOI:** https://doi.org/10.24963/ijcai.2020/201

## R06 — optimizer resets under changing objectives

- **Citation:** Asadi, Fakoor, and Sabach, *Resetting the Optimizer in Deep RL: An
  Empirical Study*, NeurIPS 2023.
- **Type:** state-reset mechanism contrast.
- **Import:** stale optimizer moments can be harmful when the underlying
  optimization problem changes.
- **Bound:** Learn2Design's objective is static; our reset benefit must therefore
  be attributed to trajectory/basin effects, not assumed non-stationarity.
- **URL:** https://papers.nips.cc/paper_files/paper/2023/hash/e4bf5c3245fd92a4554a16af9803b757-Abstract-Conference.html

## R07 — stochastic gradient descent with warm restarts

- **Citation:** Loshchilov and Hutter, *SGDR: Stochastic Gradient Descent with
  Warm Restarts*, ICLR 2017.
- **Type:** mechanism contrast.
- **Import:** restart cycles can reallocate local refinement time, and cycle
  lengths need not be equal.
- **Bound:** SGDR raises a learning-rate schedule while retaining parameters; it
  is not a full Adam-state reset or feasible-archive jump.
- **URL:** https://arxiv.org/abs/1608.03983

## R08 — classical basin hopping

- **Citation:** Wales and Doye, *Global Optimization by Basin-Hopping and the
  Lowest Energy Structures of Lennard-Jones Clusters Containing up to 110 Atoms*,
  Journal of Physical Chemistry A 101, 5111--5116, 1997.
- **Type:** global/local search mechanism contrast.
- **Import:** explicit perturbation, local minimization, and acceptance transform
  search into basin-to-basin moves.
- **Bound:** resetting Adam or reanchoring at an existing archive does not itself
  create new proposals and should not be called basin hopping.
- **DOI:** https://doi.org/10.1021/jp970984n

## R09 — universal independent restart schedules

- **Citation:** Luby, Sinclair, and Zuckerman, *Optimal Speedup of Las Vegas
  Algorithms*, Information Processing Letters 47, 173--180, 1993.
- **Type:** restart-allocation analogy.
- **Import:** bounded restart schedules can hedge against unknown heavy-tailed
  completion times.
- **Bound:** the theory assumes independent randomized trials; Learn2Design resets
  share a clock, trajectory, topology, and persistent archive.
- **DOI:** https://doi.org/10.1016/0020-0190(93)90029-9

## R10 — Hyperband resource allocation

- **Citation:** Li et al., *Hyperband: A Novel Bandit-Based Approach to
  Hyperparameter Optimization*, JMLR 18, 2018.
- **Type:** experiment-efficiency dependency.
- **Import:** screen more configurations cheaply and allocate larger budgets only
  to survivors.
- **Bound:** it supports the campaign funnel but does not prescribe an in-run
  reset time or prove that a ten-minute ordering transfers.
- **URL:** https://jmlr.csail.mit.edu/papers/v18/16-558.html

## R11 — learning to optimize over a problem distribution

- **Citation:** Chen et al., *Learning to Optimize: A Primer and A Benchmark*,
  JMLR 23(189), 2022.
- **Type:** meta-objective and terminology dependency.
- **Import:** train an optimization method on a distribution of related problems
  and evaluate it on held-out problems; this is the closest formal umbrella for
  "one way of searching across many topologies."
- **Bound:** the survey stresses that learned optimizers commonly fail out of
  distribution. Learn2Design needs topology-disjoint validation and cannot turn
  empirical transfer into a global-optimality guarantee.
- **URL:** https://www.jmlr.org/papers/v23/21-0308.html

## R12 — learned evolution strategies through MetaBBO

- **Citation:** Lange et al., *Discovering Evolution Strategies via
  Meta-Black-Box Optimization*, ICLR 2023.
- **Type:** learned population-update precedent.
- **Import:** a permutation-invariant attention rule learned on representative
  tasks generalized to unseen problems, population sizes, and horizons. This
  suggests learning interactions between concurrent search chains rather than
  running eight independent Adams forever.
- **Bound:** the method is gradient-free and was meta-trained on analytic and
  neuroevolution tasks, not constrained interferometer topologies.
- **URL:** https://iclr.cc/virtual/2023/poster/11005

## R13 — learned exploration/exploitation control

- **Citation:** Ma et al., *Auto-configuring Exploration-Exploitation Tradeoff in
  Evolutionary Computation via Deep Reinforcement Learning*, GECCO 2024,
  1497--1505.
- **Type:** online population-control precedent.
- **Import:** GLEET conditions population-level exploration/exploitation choices
  on search state and tests transfer across problem instances, dimensions, and
  population sizes. It is a closer analogy to conditional basin allocation than
  a static topology-to-parameter predictor.
- **Bound:** its PSO/DE action space, objectives, and training benchmarks differ;
  the architecture does not validate any Learn2Design action or feature.
- **DOI:** https://doi.org/10.1145/3638529.3653996

## R14 — learned multiple initial solutions

- **Citation:** Sharony et al., *Learning Multiple Initial Solutions to
  Optimization Problems*, arXiv:2411.02158, 2024; accepted at ICRA 2026.
- **Type:** topology-conditioned multistart precedent.
- **Import:** MISO predicts a diverse set of initial solutions for one instance,
  optionally runs local optimizers in parallel, and includes a default start.
  This is the closest published framing to a learned replacement for EXP-072's
  seven random extra starts.
- **Bound:** its default-start guarantee assumes comparable downstream execution;
  eight Learn2Design chains share one fixed wall-clock budget, so preserving chain
  zero does not guarantee an equal or better score.
- **URL:** https://arxiv.org/abs/2411.02158

## R15 — per-instance algorithm selection and instance spaces

- **Citation:** Smith-Miles and Muñoz, *Instance Space Analysis for Algorithm
  Testing: Methodology and Software Tools*, ACM Computing Surveys 55(12), 2023.
- **Type:** cross-topology diagnosis and selector-design dependency.
- **Import:** represent problem instances by features, visualize regions where
  algorithms succeed, and learn a per-instance selection map. For Learn2Design,
  the instance is `G`; candidates can be a small frozen portfolio of starts or
  search actions.
- **Bound:** topology descriptors alone may miss within-run basin state. A useful
  selector may need both graph features and causal trajectory features, and must
  beat the single best fixed policy on held-out topologies.
- **DOI:** https://doi.org/10.1145/3572895

## R16 — coordinated parallel multistart

- **Citation:** Larson and Wild, *Asynchronously Parallel Optimization Solver for
  Finding Multiple Minima*, Mathematical Programming Computation 10, 303--332,
  2018.
- **Type:** classical parallel-search mechanism precedent.
- **Import:** multistart workers can use shared history to avoid redundant local
  runs and search for multiple high-quality minima. This motivates diversity and
  chain-allocation logic beyond independent random starts.
- **Bound:** its finite-minima theory and derivative-free tests do not establish
  that a four-hour, roughly 200-dimensional UIFO run identifies every minimum.
- **DOI:** https://doi.org/10.1007/s12532-017-0131-4

## R17 — MetaBBO evaluation discipline

- **Citation:** Ma et al., *MetaBox: A Benchmark Platform for Meta-Black-Box
  Optimization with Reinforcement Learning*, NeurIPS 2023 Datasets and
  Benchmarks Track.
- **Type:** benchmark-design dependency.
- **Import:** separate meta-training tasks from realistic held-out problem
  instances and measure final quality, evaluations, and runtime. The same
  separation maps naturally to public topology development versus hidden
  Learn2Design evaluation.
- **Bound:** MetaBox is a benchmark family, not an optimizer, and most of its
  tasks do not reproduce UIFO constraints, gradients, or wall-clock economics.
- **URL:** https://papers.nips.cc/paper_files/paper/2023/hash/232eee8ef411a0a316efa298d7be3c2b-Abstract-Datasets_and_Benchmarks.html
