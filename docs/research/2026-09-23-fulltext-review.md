# Additional research with authenticated full-text access

September 23, 2026, Asia/Shanghai. Began 00:17 local time. Research only:
no new Objective evaluations, cloud observations, jobs or submission changes.
The experimental evidence cutoff remains the completed QN/BASIN and fixed/native
development comparisons recorded in STATUS, not presumed overnight outcomes.

## What changed about access

Both Nature articles are readable in the authenticated browser through
Universitätsbibliothek Tübingen. The earlier general web reader lacked that
session. The prior abstract-only readings remain accurately labelled as such;
this follow-up uses full article bodies, captions, equations and references.

The four reviewers received the same full-text packet and instructions to reason
from first principles, specify observable mechanisms, respect the actual public
API and account for the competition's four-hour objective. Papers requiring
further institutional access can be opened through that browser; authentication
must not be assumed to transfer to ordinary search/fetch tools.

Local copyrighted texts are in ignored `run_data/literature-access-20260923/`.
The tracked [access manifest](evidence/2026-09-23-fulltext-access.json) records
source URLs, retrieval times and hashes without redistributing article bodies.
These are rendered HTML extracts, not verified PDF downloads. Equations used
below were checked in the rendered text; extraction alone is not equation review.

## Four independent perspectives

| Perspective | Review |
|---|---|
| Physics, coherent waves and gravitational-wave detectors | [Physics](2026-09-23-fulltext-physics.md) |
| Mathematical geometry and numerical optimization | [Mathematics](2026-09-23-fulltext-mathematics.md) |
| ML, representation learning and cross-task search | [ML](2026-09-23-fulltext-ml.md) |
| GPU/kernel systems and useful search per second | [Systems](2026-09-23-fulltext-systems.md) |

## Two source-level distinctions that matter

The [Nature experiment-design review](https://www.nature.com/articles/s41586-026-10898-6),
especially Box 1, search spaces, continuous exploration and simplification,
distinguishes designing an experiment's representation from optimizing its
parameters. Our competition fixes the supplied instance and score. We can change
the search policy, coordinate representation and legal use of learned assets;
we cannot import the paper's simulator rewrite or component-deletion loop as an
online substitute for the supplied Objective. An internal auxiliary merit can
guide proposals, while actual feasible evaluations still determine the score.

The [wavefront review](https://www.nature.com/articles/s41567-022-01677-x),
especially generalized control and Fisher information, derives optimal input
modes using response operators. Those results have stronger assumptions and
inputs than merely knowing a scalar objective's gradient. They do not establish
a closed-form global solution to our full detector-parameter problem. The useful
transfer is to ask what response information we can actually observe, how it
couples parameters, and whether using it earns its acquisition cost.

## Citation trails checked by the coordinating reviewer

**Global-to-local stellarator design.**
[Giuliani 2024](https://arxiv.org/html/2310.19097v2), sections 2.1–2.4, 4.2–4.3
and limitations, provides a concrete adjacent-field example: a global search
finds starts for successive local refinements, and physically meaningful
coordinates change proposal quality. It also warns that its first-stage merit
may fail to select the best later-stage designs. That reinforces evaluating our
proposals by downstream refinement, not raw loss alone. Its nondifferentiable
geometry penalties and day-scale single-core workflow differ materially from
our exact-gradient, four-hour GPU setting. This is a transferable hypothesis,
not a performance estimate or authority to alter our physical topology.

**Dimension alone does not rule out Bayesian optimization.**
[Hvarfner et al., ICML 2024](https://proceedings.mlr.press/v235/hvarfner24a.html),
with [full text](https://arxiv.org/html/2402.02229v4), sections 4–6 and appendix C,
shows how poorly scaled GP priors can make nominally global search behave locally.
Its dimensionality-scaled lengthscale prior is an inexpensive conceptual control
before declaring BO unsuitable. The benchmark includes high-dimensional tasks,
but does not establish advantage over our cheap batched exact gradients under
the same GPU clock. For us, model fitting and acquisition time are decisive.
Neither active-subspace assumptions nor a mandatory local model should be imposed
solely because the parameter vector is large.

One concrete model distinction from that paper is
`ell_i ~ LogNormal(mu0 + 0.5 log(d), sigma0)` on normalized inputs.
This is a prior-scale adjustment, not proof our optical response is smooth at
that scale. A fair comparison would include a calibrated full-dimensional model
alongside a local model, keep total search time equal, and measure the quality of
their exact-evaluated proposals after the same continuation policy.

## Central paper retrieval and remaining gaps

At the user's request, reviewers supplied specific papers and questions to the
coordinator. The university browser is the access point; ordinary search remains
useful for discovery and openly available primary versions. Institutional Nature
access was verified for the two retained articles, not every publisher.

| Requested by | Paper and purpose | Browser result this pass |
|---|---|---|
| Physics | [Ambichl et al., PRL 2017](https://doi.org/10.1103/PhysRevLett.119.033903): partial-field requirements for generalized Wigner–Smith control | Publisher security check; full text not retrieved |
| Mathematics | [Golub and Pereyra, 2003](https://doi.org/10.1088/0266-5611/19/2/201): assumptions for exact variable projection | IOP navigation timed out; no full-text claim |
| ML | [Turpin et al., 2018](https://doi.org/10.1364/OE.26.030911): verify published training/data details | Publisher navigation failed; review uses identified open author manuscript |
| ML | [Woźniak et al., 2025](https://doi.org/10.1088/2632-2153/ae1acb): local surrogate acquisition and training costs | IOP article shell and open-access label loaded; methods not retrieved through browser |

Slow travel connectivity or regional reachability may explain failures; these
observations do not establish a paywall, absent university entitlement or blocking.
Further retries are deferred. The substantive conclusions above use texts actually
read, not these unresolved requests. The user explicitly requested retaining this
coordinator-mediated workflow for future research after travel; it is now in the
current [research guide](../agents/research-approach.md).

## What the four perspectives support next

These are candidate mechanisms, not new competition results or a launch plan.

1. **Use the public physical diagnostics as optimization geometry.** Physics and
   mathematics independently propose distinguishing sensitivity improvements from
   changes in near-active power constraints. A small public-aux Jacobian can steer
   steps or define a regularized metric. The systems question is whether acquiring
   those derivatives earns more than the refinement time it displaces. A metric
   is not the optical Fisher information matrix merely because it uses derivatives.
2. **Learn which proposals deserve exact evaluation.** The ML review favors small
   local response models with separate sensitivity/feasibility information and
   exact verification. This complements exact gradients. Its decisive comparison
   uses the same proposal distribution, evaluation quota and continuation policy;
   better predictive accuracy alone is not a four-hour improvement.
3. **Investigate small source-amplitude blocks.** Fixed-geometry carrier fields
   suggest quadratic port-power structure in square-root laser power. Public
   grouped powers switch branches, and broadband optomechanical sensitivity is
   not thereby quadratic. This is a conditional structural hypothesis requiring
   local prediction checks, not an exact eigensolver for the whole problem.

The mathematical review also corrects an easy transfer error: when F=Q², maximal
information corresponds to the largest absolute eigenvalue of Q, not necessarily
its largest signed eigenvalue. More generally, measured-field control theorems
cannot be transplanted into scalar/aux feedback without their observation model.

All prospective constants in individual reviews are proposals for later selection,
not harness defaults. Preserve architectural freedom; choose and freeze a small
schedule only after incorporating validated outcomes of the current campaigns.

## Decision boundary

Literature changes which mechanisms are plausible and how to test them. It does
not supply new Learn2Design outcomes. Short screens still leave four-hour effects
unresolved; reused 423/424 remain development cases. Exact source, feasible
logging and timed costs remain binding while algorithm families remain open.
