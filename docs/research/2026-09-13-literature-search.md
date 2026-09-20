# Primary literature: search, constraints and proposal quality

Research completed September13 after1218measured active seconds. Reading scope is methods, relevant results,
limitations and implementation contracts, not proof-by-proof review. Publication
dates below are not search-engine crawl dates. The [measured log](2026-09-13-research-log.md)
records timing; the [proposal](2026-09-13-48h-proposal.md) separates evidence from deductions.

## The task to which a method must transfer

Frozen EXP118/120 public bases have183–196continuous parameters for cases1–10,
size3 UIFOs and50frequency evaluations. Other topologies need not have that exact
dimension. Loss is log-sensitivity-relative-to-Voyager plus a power penalty;
physical feasibility is checked separately. The target is the minimum logged
feasible loss in14400seconds, then arithmetic mean across ten unseen topologies.
Negative loss is meaningful, not invalid. Box feasibility is not optical feasibility.

Public Objective supplies value/gradient/auxiliary batched calls. After logging
starts, public raw JAX callables permit custom derivatives with truthful logging;
extra compilation, inference, sampling and derivatives all cost scored time.
Auxiliary values include powers, not a documented complex scattering matrix.
Pre-run public context and supplied warmups are allowed, not target scoring.
One official H100SXM5/80GB,16vCPU,128GiB RAM,40GiB SSD,4h30container cap;
our matched development evidence is A100, not hardware equivalence.
Sources: [submission](../submission.md), [API](../dfbench/Objective-API-Reference.md),
`run_data/exp118/prepared-repo/lab/public_panel/bases.json` and
`lab/parallel_context.py` (read without evaluating a target).

The29,650-entry corpus contains selected optimized endpoints, variable-length
parameters,50-frequency responses, powers and ancestry. It is not29,650unbiased
topology groups, nor a dataset of unchosen continuation outcomes.
[Dataset contract](../../dataset/README.md).

## Constrained generative search: CiBO

Om etal., [paper v2](https://arxiv.org/html/2507.00480v2), first July1,2025;
revised May7,2026. Inspected §§4–6 and AppendicesD–F; also
[author implementation](https://github.com/umkiyoung/CiBO).
Flow prior, objective/constraint surrogates and a latent diffusion sampler seek
feasible high-value regions without collapsing to one mode. Benchmarks include
200D synthetic functions and124D/180D engineering/ML tasks. Those dimensions fit,
but these are derivative-free query-budget comparisons, not our gradient-rich
four-hour portfolio. V2 reports46.83seconds per Rastrigin round on RTX3090;
that is not an optical runtime estimate. Main text says training steps while
AppendixD says epochs; repository defaults also differ. Pin executed scripts
before estimating a reproduction. A learned prior can restrict exploration to
bad support; uncertainty is not automatically calibrated out of distribution.

**Deduction:** credible longer-term proposal model, not a ready replacement.
Reopen EXP056–062/099–100 only with on-policy target proposal labels and exact
feasibility verification. First establish useful joint donor structure and
selection utility. Budget all fitting and inference; compare against direct
gradient refinement using the same clock. Several-model integration is a days-
scale engineering task, not free because paper code exists.

## Feasibility-driven trust regions: FuRBO

Ascia etal., [June17,2025 v1](https://arxiv.org/html/2506.14619v1), AutoML2025;
[author code](https://github.com/paoloascia/FuRBO),
[BoTorch implementation](https://botorch.org/docs/notebooks_community/furbo).
Read §4, experimental setup and dimensionality/CPU-time appendices.
Surrogate-ranked inspector points move and resize the trust region toward likely
feasible regions; Thompson sampling chooses exact queries. Experiments span2–60D,
with a major benefit in locating hard-to-find feasible regions.

**Deduction:** our best search already obtains feasible starts, so global
first-feasibility performance is not necessarily the bottleneck. At≈190D, fitting
constraint models competes with available exact gradients. Reopen only if traces
show substantial time lost recovering physically feasible *competitive* starts.
Measure signed power margins, recovery time and eventual feasible loss; a higher
feasible fraction alone is not advancement (EXP008/021). Do not adopt a blanket
feasible-step filter. New API adapter plus profiling would cost at least a working
day; no full FuRBO lane in this48-hour proposal.

## Foundation-model active subspaces: GIT-BO

Yu etal., [v4 March5,2026](https://arxiv.org/html/2505.20685v4), first May27,2025,
ICLR2026; [official code](https://github.com/rosenyu304/GITBO).
Read §§3–5 and AppendicesF–G. TabPFN predictive-mean gradients define an active
subspace for acquisition search, up to500D. Benchmarks use H100,24CPU cores and
224GB RAM; constraint handling is penalty-transformed rather than the focus.
The differentiable implementation changes preprocessing and ensemble behavior.
The paper acknowledges inference/memory cost and failures on some tasks.

**Deduction:** investigate low-rank *exact-gradient* structure before importing a
foundation model that estimates gradients we already have. EXP032's near-identity
correction warns that low rank need not change the update; EXP100 warns against
proxy accuracy as search evidence. First test stable gradient-subspace coverage
across nearby competitive starts and held-out directions. A narrow basis could
also exclude escape directions. New models, asset licensing, mixed Torch/JAX memory
and packaging make this a later branch, not an assumed one-day implementation.

## Soft quality diversity: SQUAD

Hedayatian and Nikolaidis, [v2 March4,2026](https://arxiv.org/html/2512.00810v2),
first November30,2025, ICLR2026;
[author implementation](https://github.com/conflictednerd/soft-qd).
Read formulation, gradient update, benchmark setup and runtime discussion.
SQUAD optimizes a differentiable soft archive-quality objective, combining quality
attraction with repulsion in behavior space. It avoids a discretized archive and
tests higher-dimensional descriptors. Its success metric is not our final minimum.

**Deduction:** potentially useful for maintaining distinct *physical responses*,
not a warrant to revive unweighted logit distance (EXP101/105). A useful descriptor
must predict complementary eventual basins; raw parameter distance need not.
Power-margin descriptors are available, but their Jacobians require charged work.
An archive with higher diversity can still have a worse best feasible result.
Before adding repulsive updates, compare descriptor distance with continuation
outcomes on existing development data. No appropriate full-state labels yet;
defer an emitter implementation rather than spending a full lane on arbitrary
descriptor weights. Descriptor analysis is hours; validated gradient integration
and meaningful comparison are days.

## Physics-informed tree search

[Physics-Informed Tree Search for High-Dimensional Computational Design,
January10,2026 v1](https://arxiv.org/html/2601.06444v1), especially §§2–3,7.
Adaptive hypersphere sampling, a logistic directional surrogate and local/global
tree batching are tested on synthetic/materials/design tasks. The public
[PyPhysTree repository](https://github.com/sbanik2/PyPhysTree) is not the exact
production engine behind most reported results; §7 says that engine requires an
author request. This is an important source-identity caveat, not a failed method.

**Deduction:** a learned branching policy is not justified by a tree diagram.
Our action-label bottleneck (EXP061/065/069) remains; local source equality and
complete-search controls matter more than the physics-informed label. No direct
GW detector or wall-clock transfer is established here. Defer until actual
production semantics and suitable counterfactual labels are available.

## Bound-derived photonic initialization

Chao etal., [preprint v1 April14,2025](https://arxiv.org/html/2504.10469v1);
[Optics Express publication February23,2026](https://doi.org/10.1364/OE.585505).
Read verlan method, Purcell examples and scaling discussion in the accessible
preprint; DOI fetch failed, publication metadata came from the publisher result.
Dual field bounds guide structural initialization using Green operators and
power-conservation constraints. This is not generic random-restart optimization.

**Deduction:** high conceptual upside, but the required field/operator surface
is absent from our documented Objective. Reimplementing the private simulator
is not an admissible shortcut. A score below zero is not an optimality certificate;
these different photonic bounds do not certify an attainable near-zero UIFO mean.
No near-term lane; reconsider only if an authorized public response/operator API
and a bound for this exact constrained sensitivity objective become available.

## Fabrication-aware relaxation: BOSON inverse

Ma etal., [November12,2024 v1](https://arxiv.org/html/2411.08210v1), DATE2025.
Read §III-D and ablations. Dense auxiliary objectives and temporary relaxation
outside the fabrication subspace help escape restricted optical-design minima;
the final projection/variation-aware objective restores manufacturability.

**Deduction:** changing a restricted representation can matter, but our fixed
continuous component topology is not a lithography mask. Hardware power limits
must remain physically checked. EXP020/031 already reject particular coordinate
and penalty schedules. Reopening needs evidence of a specific blocked direction
and an exact feasible return path—not importing fabrication terminology.
No new coordinates or penalty schedules without that mechanism evidence.
