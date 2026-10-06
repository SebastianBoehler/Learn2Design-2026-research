# Primary literature and engineering implications

October 6, 2026. These sources inform mechanisms and tests; none establishes
performance on Learn2Design. Reviews provide additional optics/numerics sources.

| Primary source | What it supports | Decision for this campaign |
|---|---|---|
| [Merchant et al., Learn2Hop (ICML 2021)](https://proceedings.mlr.press/v139/merchant21a/merchant21a.pdf) | Learned update rules can prioritize finding minima on atomic rough landscapes; reported transfer is across their evaluated atomic systems | Hopping is a plausible mechanism, not proof that optical donor transfer or our renewal policy works. Retain best feasible points and measure post-hop continuation |
| [Metz et al., practical tradeoffs (CoLLAs 2022)](https://proceedings.mlr.press/v199/metz22a/metz22a.pdf) | Learned optimizer architecture changes memory and computational overhead as well as optimization behavior | Include fitting/inference, synchronization and recording in wall-clock cost. More updates per second is a diagnostic, not the objective |
| [Metz et al., training pathologies (ICML 2019)](https://proceedings.mlr.press/v97/metz19a.html) | Meta-optimization itself has difficult and unstable training behavior | A late-stage learned router requires supported training targets and stability checks; do not deploy a speculative learner to consume the remaining lane |
| [Wang et al., pretrained GPs (JMLR 2024)](https://www.jmlr.org/papers/v25/23-0269.html) | Multi-task data can train GP priors for Bayesian optimization in evaluated hyperparameter tasks | Our optical endpoint corpus is a different domain with varying parameter semantics. Require grouped topology validation and calibrated predictive utility before using an amortized surrogate |
| [Swersky et al., multi-task BO (NeurIPS 2013)](https://papers.nips.cc/paper_files/paper/2013/hash/f33ba15effa5c10e873bf3842afb46a6-Abstract.html) | Correlated tasks can share information through a joint probabilistic model | Task correlation is a hypothesis to test. A topology-string neighbor is not automatically an exchangeable optical design |

## Access verification

Google Chrome's existing IU EBSCO session was inspected live. The IU discovery
page and search worked. An exact title/author search for Nocedal and Wright's
Numerical Optimization returned three records. The 2006 access action opened
[Springer's book page](https://link.springer.com/book/10.1007/978-0-387-40065-5),
which explicitly showed subscription preview content. Full-text licensing for
that book was not verified. No credentials/cookies/session stores were inspected.
The open primary papers above were read directly; do not claim licensed full text
was used. [Local access receipt](../../../run_data/official_round3/1dc4d6e7d0ff/library-access-review-20261006.json).

## Three distinct meta-learning questions

**Initialization.** Public optimized donor points can support a topology/role
conditional starting prior. Match public semantic roles, retain donor lineage,
and validate by topology groups rather than random rows from duplicated bases.
Measured N gains support its whole initialization/search recipe on named panels;
they do not isolate a learned initializer effect.

**Solver behavior.** Curvature, gradients and feasibility can drive an online
adaptive solver. This is ordinary within-task adaptation until a learned mapping
is fitted across tasks. Label it accordingly. Qualification should establish
usable motion and downstream progress, not just finite loss or admitted proposals.

**Allocation or action selection.** Complete histories can label continuation
under the observed policy. They cannot label the unobserved outcome of restarting,
switching chart or changing solver. Branch evidence, randomized interventions or
an explicit off-policy identification assumption is needed. The published six
checkpoints lack full state/action histories and do not fill this gap.

The near-term engineering choice should address a measured failure mode with
minimal machinery. A learned method remains scientifically plausible, but its
training data, validation and charged-time benefit remain additional work.
