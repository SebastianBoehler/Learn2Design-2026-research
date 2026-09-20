# Allocation, surrogates, and applicability

Companion to [search/physics review](2026-09-13-literature-search.md) and
[measured log](2026-09-13-research-log.md). Conclusions below are engineering
inferences, not claims that published benchmark wins transfer to Learn2Design.

## Closest physical application: SPROUT

[Ruiz-Gonzalez et al., v1 November 24, 2025](https://arxiv.org/html/2511.19364v1)
train sensitivity/feasibility surrogates, optimize them, then acquire simulator
labels. Their largest fixed UIFO has169parameters; this challenge's released
mixed topologies have183–196. Training starts with one million random labels;
subsequent acquisition rounds add approximately one million. The reported speed
comparison is against CPU Finesse with finite-difference gradients, not our
batched, differentiable JAX simulator. The paper reports169additional simulator
calls for a3×3gradient and uses an MI300A for surrogate optimization.
[Author implementation](https://github.com/artificial-scientist-lab/SPROUT).

**Decision:** scientifically relevant, but not a48h plug-in. Our29,650selected
optimized setups are neither that acquisition distribution nor independent
action-response labels. EXP056–062 already demonstrate the danger of predictive
fit without downstream benefit. Reopen only with topology-disjoint validation,
exact-evaluator correction, full acquisition accounting and demonstrated net
throughput. Estimate: several engineering days plus a separately authorized data
campaign; do not promise a transferable pretrained checkpoint.

The foundational [Digital Discovery paper](https://arxiv.org/html/2312.04258v1)
was initially posted December2023 and published in PRX in2025. Its broader
interferometer discovery setting does not grant this fixed-topology evaluator
permission to alter the optical graph. A loss near zero here is relative to the
challenge reference, not a universal physical bound.

## A useful negative: learning-curve prediction has an acquisition bill

[Lin et al., August20,2025, AutoML workshop](https://arxiv.org/html/2508.14818v1)
compare ordinary successive halving with latent-Kronecker-GP predictions on
Criteo neural-network training curves. Although prediction is competitive,
including the cost of fully observed training curves makes it non-Pareto-optimal
against spending more on ordinary halving. Their resource model assumes equally
costly observations and ranks a final-window average, unlike best-feasible loss
at a wall-clock deadline here.

**Inference:** try one transparent, equal-budget selection intervention before a
trained scheduler. Our proposed64×12→32×24probe allocation preserves1536gradient
points; a uniform32control separates unequal depth from useful selection.
It is an untested adaptation, not the paper's validated algorithm for optics.
EXP120 doubled-budget depth/breadth tests did not answer this question.
EXP109's late reversals warn against extending this pruning rule to main chains.

## FT-PFN / ifBO: prior mismatch before implementation

[Rakotoarison et al., ICML2024, v3 August12](https://arxiv.org/html/2404.16795v3)
use a pretrained learning-curve model for freeze-thaw allocation. Their synthetic
prior favors improving, convergent curves and smooth configuration dependence;
the reported configuration space is small compared with a190-dimensional optical
state. Resumption is central to the method.

**Decision:** deferred, as in the September9review. Archive jumps, donor
replacement, changing correction ages and large endpoint variance are not
ordinary smooth training curves. Reopen only after event-conditioned held-out
prediction beats a no-model allocator, including training and continuation cost.
Estimated integration several days; no justified48h return today.

## CFBO: price continuation, but do not import its predictor uncritically

[Lee et al., October24,2025, NeurIPS2025](https://arxiv.org/html/2510.21379v1)
combine freeze-thaw allocation with a cost-sensitive stopping rule. Its learned
predictor and task training are additional resources, not free observations.
The paper's neural-training setting differs from constrained optical search.
AppendixE reports roughly10hours on oneA100 for its100,000-iteration extrapolator
training; inexpensive per-step inference is not the whole acquisition bill.

**Inference:** adopt the accounting principle: compare expected marginal endpoint
information with cost, and stop a failed family rather than fill the queue.
Do not adopt a fitted continuation policy from a handful of reused topology
groups. EXP065/078–080 show why static similarity is not an action label.
An inexpensive preregistered branch is preferable in this48h proposal.

## Known-horizon rising bandits: useful warning, not a guarantee

[Song et al., February2026](https://arxiv.org/html/2602.10727v1)
analyze rising rewards with restrictions on expected increments and a known
horizon. The cumulative-reward objective differs from our terminal best-feasible
mean. A monotone incumbent trace alone does not establish their assumptions:
event-driven basin discoveries need not have diminishing expected increments.

**Decision:** no UCB-policy implementation in this campaign. The useful question
is whether a chain's next budget tranche pays, but resolving it requires matched
forks and topology-grouped uncertainty, not a theoretical label attached to
arbitrary convergence plots.

## Ranked decision, including cost and falsification

Costs here are planning estimates, not measured development benchmarks.

| Priority | Approach / bottleneck | Prior evidence and discriminating result | Cost / disposition |
|---|---|---|---|
| 0 | Same-hardware native/213/refine baseline | EXP092–095 changed the apparent baseline; EXP081/083 variance and H100/A100 gap remain | Four4h diagnostic arms; mandatory |
| 1 | Keep fixed refine64 as research reference | EXP118 two fresh wins, EXP120 complete public mean; second fresh win tiny | No algorithm change; confirm against native and213 |
| 2 | Budget-neutral probe selection | EXP120 rejects simply spending twice as much; compare merit promotion against uniform promotion and fixed depth | Approximately2h implementation/preflight target; six45min screens then gated4h tests |
| 3 | Joint donor coherence test | EXP103 unlaunched; column-wise prediction failures do not refute intact correlations | A separate future2–4h engineering task; equal-screen/equal-jitter intervention first |
| 4 | Response-space diversity, inspired by SQUAD | Coordinate/logit diversity failed; response diversity could differ | Approximately1–2days plus derivative/descriptor cost measurement; no48h launch |
| 5 | CiBO latent feasible proposals | Handles relevant dimensions, but learns without our existing exact gradients | Several days, pinned code/paper settings and training-cost pilot required |
| 6 | SPROUT/GITBO/FuRBO/field-bound/tree machinery | Different data, feasible-region regime, operators or code availability | Defer until the identified prerequisite changes |

For priority3, intact versus column-permuted donor arrays must preserve marginal
values, role matching, screen count, jitter and timing; measure post-jitter
correlation destruction. The old EXP103 permission is not a new authorization.
For priority4, feasibility margin must come from physical powers/thresholds, not
zero clipped penalty. Auxiliary Jacobians require timed raw differentiation;
their availability is not equivalent to free gradients in the public API.

**Recommendation:** pay first for a clean reference and the smallest falsifiable
allocation mechanism. Retain the more radical ideas as conditional research,
not a generic optimizer sweep or a promised route to zero.
