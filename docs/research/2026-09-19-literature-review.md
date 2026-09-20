# Literature review: structured proposals, not another LR sweep

Primary-source review begun September19; publication/version dates below are not
search-engine crawl dates. Methods and selected results/limitations were read;
no paper implementation was executed. See [measured log](2026-09-19-research-log.md)
and [local applicability](2026-09-19-correlated-proposals.md). Rankings are our
decision estimates, not published Learn2Design results.

## Decision ranking

| Rank / mechanism | Bottleneck and local precedent | API and estimated engineering | Falsification / net wall-clock tradeoff |
|---|---|---|---|
|1. Shrunk donor-correlated screening noise|Independent perturbations may break useful joint donor relationships;103 was never run. Different from101 selection-distance changes.|Public donor mapping, NumPy and existing1024-point screen; approximately1 focused implementation day plus existing harness integration, not measured.|Same N optimizer, pool and marginal noise scale; orientation control; reject full mean harm. No added objective calls; small dense CPU algebra must still be timed in-clock.|
|2. Power-response-aware selection|Different parameters can implement similar optical behavior; parameter diversity failed101/104/105.|Scalar loss and auxiliary powers available. Native already has pure/hybrid fingerprints; a simple flag ablation is cheap, genuine descriptor-gradient search is substantially larger.|Must outperform native's existing selection at4h, not just increase descriptor spread. Extra Jacobians displace search; R currently drops fingerprints after refinement.|
|3. GLENS-style learned proposal prior|Learn where local solvers converge quickly instead of predicting only immediate loss; addresses078–080 horizon mismatch.|Exact gradients available, but current donor corpus lacks required solver-iterate supervision and variable-topology conditioning. Multi-day data/model project, not launch-ready.|Measure fresh-topology best-feasible4h gain including data acquisition/training/inference. Near-stationarity alone is not lower loss.|
|4. Conditional flow / physics-guided diffusion|Amortize diverse proposal generation; an alternative to loss-surrogate exploitation099/100.|Possible offline public-data training, but representation, masks/roles and held-out topology splits unresolved. Several days or longer; training cost unmeasured.|Must beat complete N with training cost disclosed, not merely diffusion sampling latency. Require exact physical validation of every claimed design.|
|5. Full linkage optimizer / deflation / new surrogate|Correlated search or escaping known optima are plausible, but invasive.|Partial-objective API and least-squares residual API are absent; SPROUT's training bill differs sharply. Not48h-ready.|Reject applicability shortcuts, not entire families; no automatic replacement branch.|

## Primary readings

### Linkage and transferred search distributions

[Scholman, Alderliesten and Bosman, incremental RV-GOMEA](https://arxiv.org/html/2506.23738v1)
(v1 June30,2025; GECCO2025, DOI10.1145/3712256.3726418) learns joint variable
distributions and updates them incrementally. Its gray-box efficiency depends on
partial evaluation, which our public Objective does not expose. Inspected methods,
covariance discussion, benchmarks and [official C++ repository](https://github.com/renzoscholman/irv-gomea);
did not compile it. It motivates testing dependencies, not transplanting its
reported evaluation savings into our accounting. The proposed single-screen
covariance is our deliberately simpler hypothesis, not RV-GOMEA.

[Andreadis et al., fitness-based linkage and maximum-clique models](https://arxiv.org/html/2402.10757v1)
(v1 February16,2024; GECCO2024) offers a stronger dependency model, but learning
dependencies through target evaluations would add an expensive identification
stage. At roughly190 variables, a naive pairwise audit already has17,955 pairs.
Read linkage/partial-evaluation assumptions; no implementation or benchmark rerun.

[Nomura et al., warm-starting CMA-ES](https://ojs.aaai.org/index.php/AAAI/article/view/17109)
(AAAI proceedings published May18,2021) provides foundational precedent for
transferring an initial search distribution. Abstract/proceedings metadata only
in this session; not evidence for this covariance formula or optics performance.
Our old070 timeout did not falsify CMA-ES, but this proposal does not reimplement it.

### GLENS: learn solver neighborhoods rather than endpoints alone

[Li, Stellato and Beeson, GLENS](https://arxiv.org/html/2606.00366v1)
(v1 May29,2026) combines a learned neighborhood model with a solver-behavior
model trained on intermediate iterates. Read model construction, dataset protocol,
100/150/200-dimensional benchmarks and guidance ablation. This is dimensionally
closer than image-only design papers, but convergence proximity is not our
best-feasible-loss objective. The neighborhood-only model can match or beat the
combined model on some settings; stronger guidance is not uniformly better.
[Official code](https://github.com/anjianli21/GLENS) exposes training/testing;
its robot dataset-generation instructions require commercial SNOPT and additional
requested code. That is a reproduction limitation for that example, not evidence
that all numerical examples require SNOPT. No weights or datasets downloaded.
Local inference: retain future solver traces if this direction is approved;
selected donor endpoints cannot supply missing solver-behavior labels.

### Conditional flow matching: generation speed is only one bill

[Felder et al., Conditional Flow Matching for ML-Based Inverse Design Problems](https://arxiv.org/html/2609.00863v1)
(v1 September1,2026; EngOpt2026 presentation) compares flow and diffusion on beam
and heat-sink density fields. Read data/model protocol, downstream optimization
metrics, timing scope and limitations. The reported64–66× sampling advantage
compares against1000-step diffusion, not native donor search; sampling timing
excludes training, model loading and refinement. Dataset sizes are4851 and441,
with low-dimensional conditioning despite large output fields. The most diverse
generator need not produce the best downstream optimization gain.
[EngiOpt repository](https://github.com/IDEALLab/EngiOpt) was inspected, but this
session did not identify a paper-specific CFM commit from its README. Do not claim
a pinned turnkey reproduction. Local inference: evaluate downstream search, not
just generated diversity or neural inference throughput.

### Exact-physics-guided generative priors

[Seo et al., AdjointDiffusion](https://arxiv.org/html/2504.17077v1)
(v1 April23,2025) trains a structural prior and applies adjoint physics guidance
while sampling. Read training/guidance, examples and postprocessing limitations;
[official implementation](https://github.com/dongjin-seo2020/AdjointDiffusion) inspected,
not run. Roughly30,000 filtered binary masks and image-based geometric constraints
are not equivalent to our mixed-role continuous parameters and power limits.
Exact guidance avoids replacing all physics with a surrogate, but does not make
guidance or training free. Already present in earlier repo research, not a newly
discovered local idea.

[Physics-guided diffusion for disordered metamaterials](https://arxiv.org/html/2603.16209v1)
(v1 March17,2026) similarly uses an unlabeled structural dataset and exact physics
at generation time. Read the6400-image dataset, JAX integration and limitations:
the learned prior restricts accessible structures and guidance strength matters.
Label-free is not training-free. Local inference: a public-corpus prior might
be feasible later, but no claim of power-feasible Learn2Design proposals follows.

### Differentiable diversity and deflation

[Hedayatian and Nikolaidis, Soft Quality-Diversity Optimization](https://arxiv.org/html/2512.00810v2)
(first November30,2025; v2 March4,2026; ICLR2026) smooths a quality-diversity
objective for gradient optimization. Read formulation, Algorithm1 and benchmarks;
[official Soft-QD repository](https://github.com/conflictednerd/soft-qd) inspected.
Its archive-quality objective differs from our single best feasible outcome.
Descriptor gradients are additional work; native auxiliary powers are available,
but a target spectral-vector callable is not public. A native fingerprint-mode
ablation should precede importing the full algorithm. Increasing descriptor
coverage without improving the four-hour endpoint would falsify local utility.

[Bloor Riley, Webb and Baker, nonlinear least-squares deflation](https://arxiv.org/html/2409.14438v1)
(submitted September22,2024; manuscript header July2024) targets multiple local
minima using modified least-squares solvers. Read formulation and algorithms.
Our signed sensitivity-plus-penalty objective is not a documented residual-norm
problem. Optimizing squared gradient norm would change the goal to stationarity,
including undesirable stationary points. Defer until a legitimate public residual
formulation and charged derivative cost exist; this is not a drop-in BFGS rescue.

### Same domain, different baseline: SPROUT

[Ruiz-Gonzalez et al., Neural surrogates for designing gravitational wave detectors](https://arxiv.org/html/2511.19364v1)
(v1 November24,2025) uses fixed UIFO families, up to169 parameters and101 frequency
values. Read data acquisition, active learning, CPU comparison and resource
tables. Initial training uses one million designs, with another million per
round; its direct baseline uses CPU finite differences. That comparison cannot
establish superiority over our exact batched JAX gradients. The paper's original
large-run resource table and the [repository's updated reproduction instructions](https://github.com/artificial-scientist-lab/SPROUT)
describe different hardware; do not merge them into one budget estimate. The repo
retains original scripts alongside simplified ones. No model/dataset download or
training performed. A future surrogate must justify the complete acquisition bill.

## Recommendation and uncertainty

Recommend the lowest-cost identifiable proposal intervention, not the paper with
the largest reported speedup. Correlated jitter has **no local endpoint evidence**;
its appeal is a clean native comparator, no extra evaluations and a small,
falsifiable change. Between-donor covariance may encode bad transplant artifacts
rather than useful local directions. Keep that failure possibility explicit.

GLENS is the most relevant larger new approach from this search, but needs a
separate data/representation feasibility project. Power-descriptor selection is
the cheaper alternative if the user later prefers a different hypothesis; it is
not an automatic fallback consuming this campaign's unused budget.
