# Full-text ML review: local surrogate utility, not simulator imitation

September 23, 2026 Shanghai; independent reading began September 22 at 16:18 UTC.
This adds to the [previous ML review](2026-09-22-review-ml-foundations.md).
No experiment, cloud action, evaluation, implementation or submission is included.

## Access depth and sources

The root agent supplied both Nature full texts through the university-authenticated
browser. Their article bodies were read from the local text captures bound by
[`access.json`](../../run_data/literature-access-20260923/access.json):

- [Klimesch et al., Nature 2026](https://www.nature.com/articles/s41586-026-10898-6):
  Box 1; Machine learning surrogates; Automatic differentiation; Scalar and
  Vector-valued objective functions; Continuous exploration; Simplification;
  Large objective space; Experiment discovery as an AI benchmark.
- [Cao, Mosk and Rotter, Nature Physics 2022](https://www.nature.com/articles/s41567-022-01677-x):
  Generalized control, its matrix/eigenmode assumptions, and Outlook and future
  directions, including the neural-network reference 140.
The following additional primary full texts were openly accessible, separately
from the university-authenticated Nature captures:

- Nature reference 43, [Shirobokov et al., L-GSO, NeurIPS 2020](https://proceedings.neurips.cc/paper_files/paper/2020/file/a878dbebc902328b41dbf02aa87abb58-Paper.pdf):
  full main-paper method, Algorithm 1, experiments, runtime discussion and
  conclusion read; no claim to have independently reproduced its supplement.
- Cao reference 140, [Turpin et al., Optics Express 2018](https://arxiv.org/html/1805.05602):
  full main-body Sections I–V read in the author manuscript, including data
  acquisition, network comparisons and reflected/transmitted response learning.
  This is manuscript full-text access, not an inspection of its videos.

Web PDF rereads briefly timed out; the alternate official proceedings PDF and
arXiv HTML supplied the required main-body text. This agent did not manipulate shared browser tabs. The root agent was asked to
retrieve the published Turpin version and the full Woźniak et al. 2025 mutual-
information surrogate paper for a possible later evidence update.

## What changed from the earlier proposal

**Paper evidence.** Klimesch et al. explicitly describe local retraining and
simulator-verified dataset expansion as ways to avoid learning an entire design
space. They separate scalar objectives from Pareto-front exploration and discuss
simplification as a distinct design operation. Box 1's overcomplete detector grid
uses sigmoid coordinates, Adam and later component removal; the benchmark vision
invites alternative search algorithms through a defined simulator interface.
These details come from the named full-text sections, not the abstract.

**Our inference.** The most immediately actionable new question is whether a
small adaptive model can improve which proposals receive exact evaluations.
That requires neither replacing the exact gradient engine nor first training a
universal graph-to-optimum generator. Keep the earlier generative proposal idea
as a separate longer-term approach; the articles do not establish its eight-mode
architecture, data sufficiency, or topology generalization.

The review's vector-objective discussion does not turn this competition into a
multiobjective benchmark. We should learn separate sensitivity and feasibility
information where useful, while preserving the official scalar feasible minimum.
A Pareto archive may support exploration, but spending time improving a different
engineering trade-off needs a measured downstream benefit to that fixed score.
Similarly, component deletion is not an available action on the supplied fixed
Objective. Holding selected parameters constant is a legal restricted search;
it is not physically equivalent to removing a lossy optical component.

## Two traced methods alter the engineering choice

**L-GSO evidence.** The algorithm trains generative models locally, reuses nearby
samples and estimates gradients for stochastic, non-differentiable simulators.
Its experiments emphasize simulator-call efficiency and include low-dimensional
structure embedded in higher ambient dimension. The runtime discussion is crucial:
one neural-network-weight example took about twelve hours, mostly surrogate
training; LTS/LAX/CMA-ES took under an hour on toys not dominated by simulation.
Its physics example took roughly 300 hours, about 70% simulation. See Sections
2, 4 and 4.1 of the linked paper.

**Implication here.** Exact gradients are already public and batched. Importing a
GAN merely to estimate them spends money to approximate a quantity we possess.
The transferable idea is bounded local approximation with verified proposals;
its target should be decision utility or expensive response information. Low
intrinsic dimension is a hypothesis, not permission to discard parameter groups.
A wall-clock comparison is essential; function-call wins alone can reverse.

**Turpin evidence.** Training uses paired illumination and measured responses,
typically around 10,000 patterns. The reported setup acquires them in about ten
seconds; a single-layer network's typical training takes 34 seconds. A smaller
CNN does not automatically improve focusing; in the reported comparison its
parameter reduction accompanies lower enhancement. Learning relationships between
reflected and transmitted measurements permits useful control. Sections I–V
distinguish acquisition, training and application.

**Implication here.** A simple response predictor deserves a baseline before a
large graph/diffusion model. But that experiment learns a particular optical
system's response; predicting new patterns is not equivalent to transferring
across unseen detector topologies. We have endpoint examples on many systems,
usually few per system, not 10,000 uniformly informative observations per hidden
instance. The measurement-acquisition bill cannot be wished away.

Cao's eigenmode discussion assumes access to appropriate scattering information
and linear relationships between incident and outgoing fields. Linearity in
illumination does not imply linearity in our jointly varying mirror, length,
mass and power parameters. A learned scalar response cannot recover an
unobserved complex scattering matrix without additional assumptions and data.

## Representation and labels: three different quantities

| Quantity | Legitimate labels | Useful model / decision |
|---|---|---|
| Instantaneous response | Exact sensitivity loss, powers, penalties and feasibility from public aux | Local proposal admission and constraint discrimination |
| Refinement value | Start plus specified solver/state, budget and its observed later feasible result | Which starts deserve sustained refinement |
| Intervention value | Matched full-state forks with each action and identical later policy | Continue versus change policy |

Do not substitute the first label for either of the last two. A good current
response can have poor four-hour descendants; an accurate surrogate can still
allocate evaluations badly. The earlier action-value proposal remains relevant,
but neither newly read paper supplies our missing counterfactual continuation
labels or licenses reusing labels under a different future policy.

For instantaneous response, begin with separate scalar sensitivity and penalty
heads plus per-role power/violation heads, rather than regressing only a changing
weighted total. Public `value_and_grad_aux` provides the scalar gradient and aux;
it does not provide aux Jacobians. Any additional differentiation is timed and
must be validated. No public complex field matrix or full sensitivity spectrum
is assumed. Existing corpus spectra can be offline auxiliary labels only where
frequency/context definitions agree; they are not free hidden-target features.

Topology/component/property identifiers and bounded parameter values are legal
context. Keep joint interactions, but start with a small ensemble and compare it
to linear/ridge and nonlearned ranking controls. No paper establishes that a GNN,
CNN, diffusion process or coordinatewise factorization is the right model here.
Use epistemic disagreement as a heuristic to test, not a calibrated probability
or proof of safety. Retain nonfinite outputs and actual feasibility categories.

## A complete new candidate: local model-assisted proposal admission

This is a concrete prospective policy to preregister, not a claim that its chosen
constants are optimal or an instruction to launch it.

1. Preserve the supplied Objective's topology and exact native coordinate chart,
   default penalty, warmup and logging lifecycle. Ship any offline representation
   weights with the package. Public-context initialization is allowed before
   logging; target-response acquisition and adaptive fitting start after logging.
2. Perform the same verified 1,024-point native screen. Choose four centers using
   the existing fixed-proposal center rule. Retain every actual score and aux.
3. Fit a three-member small bootstrap ensemble on those actual observations,
   predicting local response residuals relative to each center. Use the native
   logit coordinates for candidate generation: Gaussian sigma 0.4, clipped to
   coordinate displacements [-1.2, 1.2] around its current center. This is an
   explicit local search region, not a change of physical bounds or inner solver.
4. For eight rounds, generate 64 candidates per center. Admit four per center by
   predicted default merit and four distinct candidates uniformly from the
   remainder. Evaluate these 32 proposals exactly, then refresh local models
   and centers using actual merit. Keep exploration draws even when predictions
   look confident. Center/model tie rules and training steps must be frozen.
5. Proposal work ends after eight rounds or twenty scored minutes, whichever
   comes first; retain completed evaluations only. This is the policy's chosen
   exploration allocation, not an early-performance rejection of the family.
6. Use stable actual-merit top-1,024 from the original screen and verified new
   proposals, then the unchanged native diverse shortlist and sixteen-start
   handoff. Run the exact native inner solver until the original four-hour
   deadline, including its native clocks, state rules, halving and restarts.
   Log genuine feasible results; model predictions never enter scoring history.

For exact inner-solver identity, use the original/fork hashes bound in the
[previous review](2026-09-22-review-ml-foundations.md), not an underspecified new
Adam implementation. Proposal generation, compilation, adaptation, inference,
extra evaluation and custom recording all consume time. A model that cannot fit
within its prospective resource envelope is an implementation feasibility result,
not evidence that all surrogate-assisted four-hour methods fail.

This policy deliberately tests **admission quality**, not surrogate gradients.
Its weakness is explicit: choosing by current predicted merit may still miss late
winners. It is a cheap first model-assisted architecture, not a substitute for
post-refinement labels. Full-budget evidence decides whether to advance it.

## Acquisition, splits and decisive contrasts

Offline response pretraining can use the public donor corpus, but its endpoint
selection bias must be measured: endpoints are not random neighborhood coverage.
Any new training acquisition should record both random local probes and adaptive
proposals, their selection probabilities/source, coordinates, feasibility and
complete refinement outcomes where requested. Do not call old unrecorded fixed
trajectories available data. New acquisitions need a separately approved schedule.

Group donor retrieval, normalization, representation training and policy selection
by topology equivalence plus initialization lineage. Reserve untouched groups
before any fitting. Balance group contributions; report size-3 and size-4 transfer
separately. Current 423/424 remain development data, regardless of how many models
or restarts are tested there. Inner adaptation on a hidden target's own timed
observations is legitimate; outer model selection on hidden evaluation outcomes
is not the topology-disjoint test being proposed.

First decisive four-hour contrast: learned admission versus uniform admission
from the **same proposal distribution**, same exact-evaluation quota and same
native continuation. Include a simple local linear model to test whether neural
capacity earns its fitting cost. Retain native and complete fixed+Adam as strong
whole-policy benchmarks. Report real elapsed cost, full feasible curves, equal-
topology paired endpoint deltas, worst harm and repeated-seed uncertainty.

Reject this proposed policy's performance claim if it predicts responses better
but has no complete endpoint benefit, or if fitting consumes more useful search
than it saves. If exact-evaluation selection improves but the four-hour result
does not, test the post-refinement target rather than declaring the representation
proven. Neither a 10–45-minute negative prefix nor a low prediction R-squared
alone rejects the whole surrogate family at four hours.

## Recommendation

Add local model-assisted proposal admission to the prospective architecture menu;
do not replace the current schedule or promote it without a complete comparison.
The new full texts strengthen a decision-focused, local-learning approach and the
need to account for acquisition and fitting time. They do not prove an Adam
ceiling, a universal learned inverse, a hidden low-dimensional manifold, or a
competition benefit from optimizing a different objective. Overnight results
remain unobserved in this review.
