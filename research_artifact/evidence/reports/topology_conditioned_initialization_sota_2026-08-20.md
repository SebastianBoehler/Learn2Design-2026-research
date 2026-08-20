# Topology-conditioned initialization: transferable academic evidence

Date: 2026-08-20  
Scope: bounded primary-source review for Learn2Design UIFO.  
Status: design evidence, not authorization to change the submission or launch compute.

## Bottom line

There is a credible state-of-the-art route, but no paper demonstrates it on UIFO or
supports a numerical Learn2Design gain forecast. The strongest defensible stack is:

1. encode the typed optical graph rather than its raw topology string;
2. retrieve or generate a **small, diverse initial portfolio**, including the current
   safe initialization;
3. align every proposed value by semantic component/property role, never raw vector
   index;
4. train or rank candidates by **loss after the real downstream optimizer and fixed
   clock**, not parameter reconstruction error or the corpus row's saved loss;
5. retain the frozen feasible archive and reset policy while testing initialization.

The cheapest useful next step is not a full learned optimizer or generative model. It
is a typed-graph nearest-neighbour donor baseline plus semantic parameter transport,
tested against the current initialization under the same strict clock. A GNN earns its
cost only if that simple structural prior shows signal.

## Ranked evidence by transferability to UIFO

### 1. Algorithm-aware learned warm starts — strongest training principle

Sambharya et al. map problem parameters to a warm start, unroll a fixed number of the
actual solver's iterations, and optimize a downstream fixed-point or solution loss.
Across unseen instances in control, statistics, and signal processing, the learned
instance-conditioned starts beat cold, nearest-neighbour, and shared MAML starts. In
their quadcopter QP, one learned start reduced mean OSQP time at tolerance `1e-3`
from `12.0 ms` to `0.77 ms`; training used 10,000 problems and testing used 1,000 for
most tasks ([JMLR paper](https://jmlr.org/papers/v25/23-1174.html),
[official code](https://github.com/stellatogrp/l2ws)).

**UIFO import:** optimize the initialization for what Adam can reach after budget
`B`, rather than for Euclidean distance to a corpus parameter vector. A start can be
closer to a saved optimum yet lie on a worse downstream trajectory.

**Boundary:** their theory is for contractive, linearly convergent, or averaged
fixed-point operators. It does not cover non-convex Adam, feasibility archives, or
four-hour UIFO search. The numerical speedups are not transferable effect sizes.

### 2. Solver-in-the-loop graph warm starts for non-convex physics — closest domain analogy

Deihim et al. use a GNN policy to initialize an interior-point solver for non-convex
AC optimal power flow and reward the policy by the solver's actual convergence time.
On 5,000 test states per fixed IEEE network, mean solve time changed from `0.79` to
`0.53 s` on 14 buses, `1.70` to `1.19 s` on 118 buses, and `2.98` to `2.79 s` on
300 buses; convergence was at least `99.5%` for their policy
([peer-reviewed article](https://doi.org/10.1016/j.epsr.2024.110782),
[published manuscript](https://openaccess.city.ac.uk/id/eprint/33205/)).

**UIFO import:** preserve the exact physics solver, and make the training target the
downstream quantity that consumes the budget. Feasibility and convergence must be
measured, not assumed from a plausible prediction.

**Boundary:** each reported model is evaluated on changing loads for one fixed IEEE
network. The experiments do not establish transfer to unseen graph topologies. They
optimize time-to-convergence, whereas UIFO scores best feasible loss at a fixed time.

### 3. Modality-aware warm-start portfolios — strongest warning against mean regression

Merkt et al. show that locally optimized solutions can be discontinuous and
multimodal. Their modality-aware mixture of experts produced a `99.8%` solver success
rate on 500 quadrotor trials versus `26.4%` for tuned k-nearest-neighbour regression,
`17.2%` for a single MLP, and `2.4%` for cold start. The paper explicitly shows how
averaging modes can cancel useful structure
([IEEE Transactions on Robotics paper](https://arxiv.org/abs/2010.01024),
[official implementation](https://github.com/wxmerkt/topological_memory_clustering)).

**UIFO import:** do not regress one parameter-wise mean across several good designs.
Retrieve or predict two or three distinct basins and let scored optimization decide.

**Boundary:** these are trajectory homotopy classes, not optical topologies. Their
persistent-homology machinery is not justified for UIFO; the transferable lesson is
multimodality, not their clustering algorithm.

### 4. Graph warm starts that generalize across problem dimensions

Schmidtobreick et al. represent quadratic programs as bipartite graphs and use a GNN
to predict active constraints for a dual active-set solver. The GNN reduced solver
iterations and, unlike their MLP, generalized to unseen dimensions
([L4DC 2026 paper](https://proceedings.mlr.press/v331/schmidtobreick26a.html)).

**UIFO import:** emit parameter- or role-level predictions from a typed graph rather
than a fixed-width graph-level vector. This naturally accommodates topology-dependent
parameter counts.

**Boundary:** the target is a QP active set, not a continuous non-convex optical design;
their result supports the representation, not UIFO performance.

### 5. Graph-conditioned initialization across unseen graphs

Jain et al. use a GNN to initialize QAOA and report transfer across graph instances
and to larger graph sizes, in an end-to-end differentiable MaxCut pipeline
([Quantum 6, 861](https://quantum-journal.org/papers/q-2022-11-17-861/)).

**UIFO import:** a graph encoder is a reasonable inductive bias when the instance is a
typed graph, and graph-disjoint validation is the correct unit.

**Boundary:** the experiments use MaxCut instances up to 16 qubits and predict a small
set of global circuit parameters. UIFO has roughly 200 heterogeneous, component-bound
parameters and physical feasibility constraints.

### 6. Structural donor similarity and directional transfer

Galda et al. show in QAOA that local subgraph composition can predict whether
optimized parameters transfer between graph instances. In selected 6-node to 256-node
donor/acceptor examples, direct transfer reduced the approximation ratio by `1.0%`,
`2.6%`, and `1.0%` relative to native optimization. Crucially, transfer is directional,
and a simple graph statistic can miss good or bad donors
([Frontiers primary article](https://doi.org/10.3389/frqst.2023.1200975)).

**UIFO import:** donor selection should use typed local motifs and validate direction
`donor -> target`; topology-string Hamming distance alone is not enough.

**Boundary:** the result relies on the local decomposition of depth-one QAOA's
objective. No corresponding locality theorem is known for interferometer sensitivity.

### 7. Small per-instance portfolios, not mechanism sprawl

Portfolio-selection theory shows an explicit trade-off: a larger portfolio may contain
a better setting for every instance, but raises selector complexity and can make
overfitting unavoidable even for simple selectors
([Balcan, Sandholm, and Vitercik, AAAI 2021](https://doi.org/10.1609/aaai.v35i14.17451)).
On black-box BBOB tasks, PS-AAS found small behaviorally diverse CMA-ES portfolios
with negligible virtual-best-solver error, and those portfolios outperformed the full
324-variant portfolio in every reported scenario
([PMLR paper](https://proceedings.mlr.press/v224/kostovska23a.html)).

**UIFO import:** start with `K=2`: the safe current start plus one structurally chosen
donor. Expand only when prospective topology-disjoint labels show complementary wins.

**Boundary:** these works select algorithms/configurations, not continuous UIFO
initial points, and BBOB features do not define useful optical-graph features.

## Recent multimodal result worth adapting carefully

MISO predicts multiple diverse initial solutions and either selects one or runs several
local optimizers. It reports consistent gains on three non-convex optimal-control tasks
and includes a default start in the candidate set
([paper](https://arxiv.org/abs/2411.02158),
[official code](https://github.com/EladSharony/miso)). The official implementation now
records acceptance to ICRA 2026. This is directly relevant to a UIFO initial portfolio.
Its “cannot be worse than default” property still assumes the default receives comparable
optimizer execution; scored candidate selection and splitting one fixed UIFO clock across
starts remove that automatic guarantee.

## SOTA-compatible UIFO design

Let `G` be the typed topology graph, `R_G` the mapping from semantic roles to the
Objective's parameter vector, `x_k(G)` one of `K` proposed starts, and
`A_B(G, x)` the current optimizer run for strict budget `B`. The operational target is

\[
  \min_{\phi}\;\mathbb{E}_{G\sim\mathcal{T}_{train}}
  \left[\min_{k\le K} L_B\bigl(A_B(G,R_G x_k(G;\phi))\bigr)\right],
\]

where `L_B` is the best finite **feasible** loss observed by time `B`. Validation and
test must split on topology string, not corpus row, because the corpus repeats some
topologies.

### Representation

- Nodes: the 9 ordered interior cells and 12 ordered boundary cells, with component
  type, orientation, boundary role, and fixed grid coordinate.
- Edges: physical/grid adjacency and edge type where available.
- Global features: component counts, source/readout counts, symmetry summaries, and
  parameter count.
- Outputs: values keyed by `objective.optimization_pairs`, whose documented entries
  align parameter indices with component/property roles
  ([Objective API](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/main/docs/dfbench/Objective-API-Reference.md#properties)).

This makes raw-index copying a fail-closed error. Match a donor component to the same
grid coordinate, type, orientation, and property. For unmatched roles, use the current
safe initializer; do not guess a vector permutation.

The submission cannot import `differometor` and runs without network access. Reconstruct
donor role maps offline, validate them against the pinned dfbench version, and bundle only
the compact typed donor table or trained weights. At runtime, derive the target identity
solely from the documented pre-clock `problem_spec` and `optimization_pairs` surfaces.

### UIFO-specific representation audit

Direct inspection of the public HDF5 shows that size-3 designs span 174--207 parameters,
so a fixed 194-value output is invalid. On recent topology seeds 137--161, the nearest
size-3 corpus topology by raw 21-symbol Hamming distance is still 5--8 symbols away.
Component/property pair names nevertheless overlap by 92.8--98.4% in that naive match,
which is useful for partial transport but not proof of physical equivalence: a pair name
can sit inside a changed component or neighbourhood. Therefore transport must condition
on component type, orientation, coordinate, property, and local motif, and must fill every
unmatched or context-changed role from the safe initializer.

Audit method: filter `dataset.h5` to size 3, group its 11,678 distinct topology strings,
generate public seeds 137--161 with the pinned topology generator, and minimize character
Hamming distance over the 21 non-separator symbols. Reconstruct both sides' documented
optimization pairs and count canonical pair-name intersections. The overlap statistic is
intentionally reported as an upper bound before component/motif compatibility filtering.

### Practical model ladder

1. **Typed retrieval baseline:** rank corpus donors by weighted component mismatch,
   boundary-role mismatch, and local typed-motif counts. Transport only matched roles
   from a prevalidated bundled donor table.
2. **Learned donor ranker:** train a small graph encoder on measured downstream donor
   outcomes, not saved corpus loss. Predict which donor complements the safe start.
3. **Multimodal residual decoder:** only after the ranker works, predict `K` bounded
   residuals around retrieved donors with a diversity or winner-takes-all objective.
4. **Downstream fine-tuning:** unroll a short exact Adam horizon or use prospective
   short-clock labels. Keep an untouched topology test split.

The public corpus is useful supervision but not an IID benchmark: 29,650 rows contain
12,437 distinct topology strings, and saved loss reflects the corpus-generation process.
The campaign also already warns against premature promotion: semantic initialization
helped at 5 and 20 minutes in EXP-034/035, then lost by `0.972` mean loss at the strict
submission clock in EXP-037
([campaign atlas](campaign_atlas_report.md#frozen-paired-gates)).

## Cheapest falsification sequence

### F0 — transport integrity, CPU plus one evaluation smoke test

For 50 corpus donor/target pairs, assert role uniqueness, bounds, dimensions, finite
values, and deterministic fingerprints. On a few exact-topology corpus entries, confirm
that identity transport reconstructs the saved bounded vector. Any unmatched or
ambiguous role must fall back explicitly. This rejects an unsafe transporter before a
campaign.

### F1 — structural signal without training a GNN

Use five fresh topology seeds and two strict 600-second arms:

- A: exact current initialization plus frozen archive20/archive60 policy;
- B: safe start plus one typed-retrieved donor, with the same reset policy and **same
  total 600-second clock**.

This costs `5 x 2 x 10 min = 1.67 GPU-hours`. Require all provenance/replay checks,
negative paired mean `B-A`, at least 3/5 wins, and no topology worsened by more than
`1.0`. Treat this only as a rejection screen, not promotion evidence.

### F2 — establish whether diversity, not donor quality, is the effect

Only if F1 shows signal, compare on new topologies:

- one retrieved donor;
- safe start plus donor as a two-start time-balanced portfolio;
- two structurally diverse donors plus safe start.

Freeze the total clock. If extra candidates help only when they receive extra compute,
the mechanism is resource allocation rather than topology awareness.

### F3 — learned ranker promotion gate

Train on prospective F1/F2 outcomes with topology-grouped splits. Compare the graph
ranker against typed kNN and a topology-shuffled control. Promote only if it beats both
on fresh topologies and retains the safe start for predicted low-confidence cases. A GNN
that cannot beat typed kNN is unnecessary complexity.

## What this research does and does not predict

Academic work supports the **direction**: instance-conditioned, graph-aware,
solver-in-the-loop, multimodal warm starts can materially reduce iterative optimization
cost. It does not support importing a `6%`, `30%`, `2.8x`, or any other published gain
as a UIFO score forecast. UIFO's loss, feasible set, vector semantics, four-hour budget,
and hidden topology distribution differ from every cited experiment.

The decision criterion is therefore empirical and inexpensive: spend `1.67 GPU-hours`
to test whether typed structural retrieval changes fresh-topology outcomes. If it fails,
do not fund a GNN. If it passes, the literature says the next justified improvements are
small diverse portfolios and downstream-loss training—not a broad optimizer-family
search.
