# Systems foundations: optimize information and progress per scored second

Independent GPU/kernel review, September22,2026. No cloud access, Objective
calls, implementation change or new experiment. Overnight RELAX, EXCHANGE, SPG
and MATURE endpoints are unavailable to this review. Their hypotheses are known;
their eventual results must change the choices below.

## Judgment from first principles

The optimization target is the expected best *feasible* loss at14400seconds over
unseen topologies. Neither accelerator occupancy, evaluation count, accepted
steps nor low initial loss is that target. A design must jointly choose what
information to acquire, how to use it, which searches survive, and how to execute
that work. A fast executor for a weak policy can still lose decisively.

I no longer recommend another direct L-BFGS sibling: QN has two complete4h
losses, beyond earlier failed EXP082 relay comparisons. However, proposals
rejected only after10–40minute performance screens remain untested at4h. Such
screens can falsify mechanics or measured overhead, not a family's endpoint
potential. EXP085R's8minute batch-width findings are a hardware clue, not a4h
population-size verdict. A late fixed423 win expressly contradicts universal
short-prefix pruning.

Two proposals below address different missing information: a local model that
reuses every acquired derivative, and a small learned update policy trained on
the actual terminal objective. They are complete research designs, not ready
launches or claims of algorithmic novelty. The September13 literature review
already discussed surrogates and learned allocation; changed evidence is stated
explicitly rather than treating those families as newly discovered.

## What is measured now

I reconstructed all244 post-initialization evaluation shards from the352-file
verified QN/BASIN packet, checking every shard SHA, each result SHA and event SHA.
A repeatable,92-line read-only procedure and derived identities/statistics are
[here](evidence/2026-09-22-systems-batch-gaps.py) and
[here](evidence/2026-09-22-systems-batch-gaps.json).

| Run | Requested gradient points | Requested value points | Actual gradient/value points | Median completed-batch gaps: gradient4/value8 |
|---|---:|---:|---:|---:|
| QN423 |19482|36758|21156/97624|0.493s/0.955s|
| QN424 |16454|42530|19544/115416|0.437s/0.843s|
| BASIN423 |115344|0|115344/0|0.495s/—|
| BASIN424 |128392|0|128392/0|0.441s/—|

A gap is current batch-end time minus previous batch-end time, classified by
current batch type. The first batch per arm has no preceding timestamp and is
excluded from timing. Counts retain padding; initial1024-point screening is
excluded. These intervals mix evaluation, synchronization, intervening updates,
recording/compression and other work. **They are not kernel timings or a causal
estimate of time saved by removing padding.** No occupancy, register pressure,
FLOPs, memory bandwidth or host/device transfer time was measured.

Nevertheless, value-only batches were not obviously cheap per point under this
executor. Two observed gradient4 intervals are close to one value8 interval;
that motivates a direct matched cost test, not a universal equality assumption.
QN spent many value batches without derivatives usable by its state update.

Completed QN iteration records accepted95.53%/90.26% of chain slots on423/424;
18833/14840 curvature pairs were admitted. The incumbent still plateaued after
roughly22/14minutes and lost both4h comparisons. Thus "all line searches fail"
is contradicted; extra accepted transitions need not reach better regions.
BASIN's much larger useful-gradient counts did not establish superiority either.

The current adapter (`lab/architecture_search/evaluation.py`) hardcodes gradient
chunks4 and value chunks8, pads with the last point, converts results to NumPy,
and records complete arrays. Recorder compression occurs every2048 actual rows.
A sparse active set pays a fixed batch cost. A persistent16-chain policy naturally
fills gradient chunks. These are observed code properties, not inferred device
limits. Full loss curves and source-bound raw packet override older partial notes.

## Hardware and numerical constraints

[JAX benchmarking](https://docs.jax.dev/en/latest/benchmarking.html) requires
synchronizing completed work and separating compilation/transfer from execution.
A candidate-only profile should record those costs, useful versus padded points,
and exact full-budget endpoints. [NVIDIA's roofline guidance](https://docs.nvidia.com/nsight-compute/ProfilingGuide/)
requires actual work and memory-traffic measurements; high GPU utilization alone
cannot diagnose arithmetic intensity, occupancy or register spilling.

[OpenXLA fusion](https://openxla.org/xla/gpu_architecture) explains why fewer
intermediate writes can help. Here public Objective calls form execution
boundaries, and larger fused regions may increase live intermediates. A custom
raw-aux loop is legally possible only after logging, with its compilation charged
and completed evaluations manually logged. It is a future measured engineering
branch, not a reason to alter the supplied simulator or hide evaluation costs.

Keep the physical evaluator, candidates and archive in float64. JAX's advice
about [bfloat16 GPU performance](https://docs.jax.dev/en/latest/gpu_performance_tips.html)
explicitly targets neural-network workloads; it is not evidence for reducing
precision in resonant optical calculations. A small proposal/update network may
later use lower precision if its *exact-evaluator downstream* result is tested.
[JAX documents](https://docs.jax.dev/en/latest/faq.html#jit-changes-the-exact-numerics-of-outputs)
that compiler algebraic rewrites can change floating-point results even when
mathematics is equivalent. The actual architecture initialization repair already
illustrates why numerical equality and immutable source identity differ.

Official hardware is H10080GB/16vCPU, whereas these records are A10040GB/4CPU.
Batch size, compiler/runtime, feasibility decisions and timing need H100 checks;
an A100 mean gain is not an established transfer result.

## Policy A: derivative-informed regional model search

**Hypothesis.** Serial line-search values discard expensive information. Small
local models, supplied with exact gradients and updated across persistent regions,
can propose more useful steps than either memory-only curvature or blind value
screening. This revisits local surrogates because we now have full exact-gradient
traces and actual composite costs; it is not a SPROUT-style global emulator.

Complete policy, with numeric choices to preregister after a mechanics/cost check:

1. Use legal donor initialization and the same complete native screen. Start eight
   independent regions from diverse selected starts; never let one model erase
   the others merely because it has the best immediate value.
2. Each region retains a bounded recent set of exact values/gradients. Build a
   four-to-eight-dimensional orthonormal subspace from recent gradient changes
   plus seeded exploratory directions; retain the full-space center. Fit a small
   derivative-informed local quadratic or GP in that subspace, with an explicit
   model-error estimate. This is an empirical local model, not a physical Hessian.
3. Generate one descent and one uncertainty-seeking candidate per region inside
   its trust region. Batch all16 candidates. A preregistered measured rule chooses
   whether every candidate gets gradients or only admitted centers do; the choice
   must include model fitting and batch-shape costs, not count calls alone.
4. Admit improvements using true evaluated total loss and preserve every feasible
   incumbent independently. Adjust radius by measured model agreement. After a
   declared series of model failures, restart only that region from an unused
   initial-screen candidate, retaining global feasible discoveries.
5. Reserve the final hour for continued refinement of the best evaluated regions
   with their fitted models/state; stop creating new regions whose opportunity
   to mature is now limited. This boundary is a hypothesis requiring ablation,
   not a guarantee that onehour is sufficient.

This combines established ingredients. [TuRBO](https://arxiv.org/abs/1910.01739)
provides a multiple-local-model/global-allocation precedent, not evidence that
our optical objective has its benchmark properties. [Derivative-enabled BO](https://arxiv.org/abs/1703.04389)
shows how gradients, including selected directional derivatives, can inform a
model. Its one-step claims depend on the assumed Bayesian model; they do not
transfer as guarantees here. We would first use bounded simple local models,
not transplant expensive full knowledge-gradient acquisition blindly.

**Cost boundary.** Memory scales with retained observations and subspace size,
not the entire history or all dense Hessians. Model fitting/acquisition must fit
inside a frozen small fraction of scored time. Because current value8 gaps are
near twice gradient4 gaps, a value-only candidate advantage is unproven. The
first test prices identical candidate arrays through the same legal API, with
public warmups and synchronized timing; it is not an endpoint screen.

**Predicted signature.** Positive model agreement on later held-out local trials,
more endpoint improvement per exact-gradient tranche, useful new feasible regions,
and lower4h loss after paying acquisition overhead. A useful model should improve
its decisions beyond simply taking the negative gradient.

**Falsifier.** Good interpolation with poor trial prediction, collapsed effective
subspace, or complete4h losses after matched resource use defeats this concrete
policy. A weak20minute prefix alone does not reject it at4h.

**Matched ablation.** Keep starts, persistent regions, trust-radius rules, proposal
count and executor identical; compare derivative-informed models against values-
only models and a no-model direction rule. Charge gradient costs explicitly; a
four-hour outcome is the decisive comparison, not model RMSE.

**Meta-learning target.** Across separate training topologies, predict which
subspace/radius/model family gives feasible improvement after a charged refinement
tranche, conditioned on remaining time and model residuals. Cross-topology
training must exclude validation cases and parent lineages. Existing selected
traces do not identify the outcomes of unchosen regions or restarts.

## Policy B: compact learned population update, trained for four-hour outcomes

**Hypothesis.** A cheap stateful update can learn useful interactions among
gradient history, parameter role, feasibility and remaining time without paying
serial trial-evaluation overhead. This is learned dynamics, not another early-loss
allocator or endpoint-coordinate regressor. Its serious prerequisite is a diverse
training-task campaign; two development topologies are plainly insufficient.

Complete policy:

1. Retain deterministic native screening and16 persistent lineages. Evaluate one
   full gradient population per sweep. Keep a global best-feasible archive with
   exact state provenance; use no learned elimination of weak early chains.
2. A shared small coordinatewise network, conditioned on pooled per-component
   statistics from documented `optimization_pairs`, maps gradient/RMS features,
   several momentum timescales, current normalized location, legal aux summaries,
   lineage age and remaining wall time to a bounded logit-space update. Cross-
   parameter information enters through pooled features, not a quadratic matrix.
3. A population-level output controls a bounded exploratory displacement for a
   fixed minority of persistent roles; the other roles refine. Preserve lineage
   state and use predeclared finite-value/descent safeguards. There is no hidden
   rescue solver whose successes are attributed to the network.
4. Meta-train on actual public-Objective tasks for expected terminal best-feasible
   loss, not average training loss or distance to selected optima. Use varied
   horizons for data efficiency but include genuine long-horizon tasks in training
   and complete4h held-out evaluation. Offline training costs remain explicit.
5. At inference, use fixed-shape gradient batches and one compiled small network;
   charge all model loading, update and logging work under the correct lifecycle.
   Keep float64 simulator inputs even if network arithmetic is lower precision.

[Metz et al.](https://proceedings.mlr.press/v199/metz22a.html) systematically
study learned-optimizer memory/compute tradeoffs and include small per-parameter
networks. Their setting is neural training, not constrained optical design; we
borrow the low-overhead architecture question, not their gains. [PES](https://proceedings.mlr.press/v139/vicol21a.html)
offers a way to manage truncated-unroll gradient estimation without storing a
full reverse-mode trajectory. It does not make full episodes free or establish
that our terminal min/feasibility objective has low-variance meta-gradients.
A [VeLO replication](https://proceedings.mlr.press/v239/rezk23a.html) is a useful
warning: massive meta-training does not ensure quality or wall-clock superiority.

**Cost boundary.** Network/update state is O(chains × parameters × small feature
count). A pilot measures update overhead relative to one full exact-gradient
sweep and numerical stability. Multi-day label acquisition/training is likely;
there is no justified promise of a competitive same-day checkpoint.

**Predicted signature.** Stable long trajectories with useful feasible-region
transitions across withheld topology families, without losing most useful-gradient
throughput. Gains survive both native and fixed+Adam comparisons at4h.

**Falsifier.** Short-horizon fit with long-horizon collapse, gains only on training
topologies, or inference overhead erasing endpoint gains rejects the trained
policy. A10–40minute mechanics pilot cannot establish its4h ranking.

**Matched ablation and meta target.** Match initialization, population roles,
perturbation schedule and exact gradients; compare learned update against the
best tuned analytic update and a small learned hyperparameter controller. A
second contrast removes component conditioning. Keep topology-level splits,
multiple independent seeds and equal test-time wall clock. Every input feature
must be derivable from public context/current logged history; do not encode
private instances or train on confirmation trajectories.

## Next decision

First validate overnight results against both native and fixed+Adam. If persistent
full batches already improve endpoints, A must earn its additional local-model
cost; if projected geometry helps, carry that empirical insight into either
policy through a matched coordinate contrast. Neither branch is automatically
admitted by this review. The reusable near-term output is an honest operation-
cost experiment and full-horizon evaluation design, not a speculative CUDA rewrite
or a claim that all previously short-screened ideas are scientifically closed.
