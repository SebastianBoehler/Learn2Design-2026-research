# Independent mathematical review, September 22

The problem is finite-time discovery of low **feasible** objective values, not
convergence to an arbitrary stationary point. I rank (1) relaxation-based,
multiscale basin transitions above (2) normalized-coordinate spectral projected
gradient for the next experimental slot. This is an independent design judgment,
not a theorem or a prediction of leaderboard position. I formed these choices
before seeing other new persona notes or the provisional redesign.

## Evidence and limits

The common review packet hash-checks all four arms' non-evaluation artifacts,
reconstructs complete curves and endpoints, and replays recorded mechanism events.
Full evaluation-array closure remains incomplete. The following claims therefore
use curve/event evidence, not a claim of complete raw validation.

| Policy | 423 minus native | 424 minus native | Relevant trajectory observation |
|---|---:|---:|---|
| QN | +0.310632 | +0.263554 | Final best reached at 21.73/14.31 minutes |
| BASIN | -0.024422 | +0.009256 | Both final best values occur after 235 minutes |

BASIN423's winning scout was born at about 62 minutes; protected anchors only
reached 0.431214 versus the scout's 0.332261. BASIN424's winning scout was born at
about 122 minutes, but its 0.160931 barely beats the anchors' 0.161763. These are
retrospective lineage reconstructions; array replay is pending. The first result
suggests useful basin replacement can matter; the second warns that replacement
activation does not establish benefit over continued descent.

QN's many accepted steps, curvature updates and restarts did not improve the
incumbent after its early plateau. This rules out an inactive implementation as
the sole explanation, but does not isolate local curvature, fewer chains,
coordinate conditioning, repeated restart distribution or evaluation inefficiency.
Its padding counts exceed half its post-screen evaluations on both cases; that
fraction is not a measured fraction of GPU time. EXP082's curvature relay also
lost all three four-hour comparisons. Another cosmetic curvature relay is weakly
motivated.

The fixed-proposal423 trajectory is an important counterexample to short-horizon
selection: it ultimately beats native by 0.563193 despite earlier disadvantage.
Fixed424 loses by 0.035570. CMA's two-case mean was worse than fixed and native;
EXP124 correlated proposals also failed. Hence neither a better raw starting loss
nor an elaborate proposal covariance should be assumed to predict final basin
utility. Prior topology selectors/initializers also failed; no trained selector
is justified merely by these four new trajectories.

## Geometry that is useful, and geometry that is not yet measured

Let u be normalized bounded coordinates, z their logits, J_i=u_i(1-u_i), and
F(z)=f(sigmoid(z)). Then grad_z F=J grad_u f and
H_z F=J H_u f J + diag(grad_u f times u(1-u)(1-2u)).
A small logit gradient may therefore mean near-boundary compression rather than
physical-coordinate stationarity. Curvature changes under the map too; a good
quasi-Newton model in z is not automatically a good physical-coordinate model.
This is a mathematical possibility, **not an observed explanation of our QN
failure**: the current summary does not measure saturation or projected-gradient
norms. Record these before spending an entire campaign on that explanation.

The finite box is not the physically feasible set. Power constraints can make the
latter nonconvex or disconnected. Projecting onto parameter bounds neither
projects onto physical feasibility nor proves satisfaction of constrained KKT
conditions. Gradients of the supplied total loss include its existing penalty;
we do not have permission to invent constraint Jacobians or change that penalty.

In d dimensions a dense isotropic perturbation of component scale sigma has norm
on the order of sigma sqrt(d). Sparse/block perturbations permit controlled
macroscopic movement without disturbing every optical degree of freedom. This
motivates a test; it does not establish that the unknown relevant directions are
coordinate-sparse. Arbitrary number-theoretic terminology adds no explanatory
power. Low-discrepancy coverage is not a guarantee for thin resonant feasible
regions in high dimension.

## Candidate 1: paired-parent relaxation search

**Causal hypothesis:** select jumps by their utility after local relaxation,
rather than by their immediate penalized loss, while maintaining long-lived
trajectories capable of delayed improvement. This is a different allocation and
acceptance policy from unconditional scout replacement.

Concrete starting recipe, before reconciliation with the other reviewers:

1. Reuse the exact native 1024-point initialization and all 16 selected starts.
   Slots0–7 are protected native continuations; slots8–11 are continuing parents;
   slots12–15 are trial trajectories. All 16 receive useful gradients in fixed
   batches of4. Preserve the full four-hour scored clock and all evaluated points.
2. Initially let all starts descend independently for30minutes. Subsequently,
   each trial is compared with its associated parent's *current best evaluated
   feasible point*, or with the parent's lowest recorded penalty if neither has
   a feasible point. A feasible trial supersedes an infeasible parent; an
   infeasible trial never supersedes a feasible parent. Ties retain the parent.
   A feasible improvement uses the supplied scalar loss, not an invented score.
3. On acceptance transfer the child's current optimizer state coherently. If its
   archived winning point differs from its current point, either transfer the
   archived optimizer state retained at that point or explicitly reset moments
   at the archived point. Do not silently attach current moments to old coordinates.
   On rejection preserve the parent's full state. Every feasible child evaluation
   remains eligible for the global scored incumbent even if the child is rejected.
4. Generate each next trial from the corresponding parent's best feasible point,
   otherwise its best recorded penalty point. Normalize through the documented
   mapping. Perturb k=max(1,ceil(sqrt(d))) coordinates selected without replacement,
   cycling normalized scales0.03,0.10,0.30 across children and cohorts. Reflect
   bounds with R(v)=1-abs(1-(v modulo2)); clip only to[1e-8,1-1e-8] before logit.
   Record the actual displacement, coordinate subset and clipping count.
5. Reset trial moments/age and give it30minutes of relaxation before comparison;
   do not reject an initially ugly candidate prematurely. Stop generating trials
   at120minutes; retain the last accepted or current trial trajectories through
   the remaining two hours. The existing complete native update is a sensible
   local kernel, with coherent moment-age semantics and no extra objective calls.

Thirty minutes is a deliberately finite utility proxy, not convergence to a local
minimum. A fixed512-update variant is also coherent and more reproducible in work,
but its wall-clock window must be recorded. It is about15–20minutes at the latest
BASIN throughput and may still reject late-blooming children. The eight protected
chains and final two-hour refinement reduce, but do not eliminate, that bias.

**Failure modes:** sparse perturbations miss strongly coupled escapes; greedy
acceptance repeatedly returns to the same attraction region; half the population
protects bad starts; trial windows are too short; transformed proposals violate
physical feasibility; boundaries invalidate smooth local intuitions. Record
proposal-to-relaxed merit changes, acceptances, parent distance, feasibility,
lineage age, time to next feasible incumbent, and useful evaluation throughput.

**Decisive later ablation:** hold initial states, perturbation draws,512-step trial
work and local kernel fixed. Compare acceptance determined by the child's raw
starting merit with acceptance determined by its relaxed merit. Both arms still
perform and score all trial work; only which state receives subsequent budget
changes. This is a whole-policy causal intervention, not perfectly paired future
trajectories. Separately compare sparse and dense perturbations at matched total
squared displacement if proposal geometry, rather than acceptance, appears useful.

## Candidate 2: normalized-coordinate spectral projected population

**Causal hypothesis:** remove coordinate-induced stiffness and wasteful masked
line-search batches while retaining 16 distinct trajectories. This changes both
search geometry and execution schedule; it is not a curvature-only ablation.

Use all16 native starts, maintain u in[epsilon,1-epsilon]^d, epsilon=1e-8, and
retain independent scalar spectral steps alpha, initially0.01. At each wave:

- Recover g_u=g_z/[u(1-u)] only under the verified default sigmoid contract and
  the explicit interior restriction. Evaluate the required logit points through
  the supplied public Objective. Reject nonfinite values as errors; do not claim
  a gradient for a private simulator call. An alternative legal bounded raw
  callable requires public retrieval after start_logging, honest logging, and
  charging custom compilation; it is a larger integration change.
- Set d=P(u-alpha*g_u)-u, then scale the whole direction if its infinity norm
  exceeds0.03. Evaluate the16 genuine trial points and their gradients in batches4.
- Accept if finite total loss satisfies
  f(u+d)<=max(last10 accepted losses)+1e-4*dot(g_u,d).
  On acceptance retain trial coordinates/gradient, append accepted loss and set
  alpha=clip(dot(s,s)/dot(s,y),1e-8,1) when dot(s,y)>0; otherwise alpha=1.
  On rejection retain the entire old iterate and gradient and halve alpha for
  the next wave. No nested masked line search; every slot proposes each wave.
- Independently archive every evaluated feasible point. After20 rejected waves,
  restart that chain from the next unused native screened point, resetting scalar
  state. This is explicitly a heuristic escape, not a convergence theorem.
  Keep exact restart provenance and measure repeats into the same neighborhood.

The boundary truncation excludes a tiny strip and must be disclosed. Converting
very small logit gradients amplifies roundoff; report the smallest J, gradient
finiteness and actual normalized moves. This policy should not be selected merely
because the algebra is attractive. First inspect whether existing QN states show
small J with appreciable physical projected-gradient mapping. Without that signal
I rank it below Candidate1. Heavy gradient work on rejected proposals is an
explicit cost; absence of padding does not imply better wall-clock efficiency.

**Decisive later ablation:** use the same16 chains and synchronous trial schedule
with either logit Euclidean steps or normalized-coordinate projected steps.
Compare physical projected-gradient mapping, acceptance, incumbent curves and
four-hour loss. Fixed width and scheduling prevent attributing a concurrency gain
to geometry. A norm tending to zero means local box stationarity only.

## Literature and theorem boundaries

Wales and Doye's [basin-hopping paper](https://arxiv.org/abs/cond-mat/9803344)
motivates comparing relaxed configurations. Its energy-landscape application does
not establish gains for our penalty-constrained simulator or for finite Adam
blocks. We are implementing finite local-search transitions, not exact minimization
of each basin. There is no claim of global-optimum coverage in four hours.

Birgin, Martinez and Raydan's [spectral projected-gradient paper](https://ime.unicamp.br/~martinez/bmr.pdf)
provides the bounded projection, scalar secant step and nonmonotone acceptance
ideas. Its stationarity arguments assume a continuously differentiable objective
on a neighborhood of a closed convex set and its specified algorithmic conditions.
Our power-feasible set, potential penalty kinks, coordinate truncation, restarts
and finite clock are not covered by a blanket convergence claim. This is an
engineering hypothesis inspired by that method, not a reproduction of its theorem.

## Decision, meta-learning, and immediate synthesis feedback

The approved423/424 four-run design tests two complete methods, not each listed
mechanism. Compare both with native and the strongest existing same-case result:
fixed423=-0.206510; native424=0.151675. Preserve the previously specified mean
improvement/harm gate if the root uses it; do not choose a new threshold after
seeing results. No claim of generalization from these repeatedly used cases.

Neither initial policy needs a learned predictor. A future meta-controller would
need paired continue-versus-perturb trajectory outcomes, remaining horizon,
feasibility, local geometry and right-censoring labels. Merely fitting achieved
loss across selected trajectories confounds action choice and difficulty. Split
all trajectories of each topology together, and use untouched topologies for
policy selection; historical rejected selectors are warnings about this gap.

After my independent directions were shared, the root proposed a second policy
using persistent hot/cold RMS-scaled gradient search with exchanges. That is a
reasonable alternative discovery mechanism if implemented coherently. Adaptive
RMS preconditioning, gradient drift and temperature noise do not automatically
satisfy detailed balance; a Metropolis-shaped exchange formula alone does not
make this unbiased replica-exchange sampling. Present it as an optimization
heuristic unless the full transition kernels and invariant measures are proved.
Exchange parameter/moment/age state consistently or explicitly reset it, preserve
all evaluated feasible incumbents, and log cold-to-hot-to-cold lineage effects.

Evidence: `run_data/architecture-search/complete-results-20260922/review-evidence-partial.json`,
`trajectory-diagnostics-partial.json` alongside it; `docs/agents/research-approach.md`;
`research_artifact/catalog/experiments.json`; EXP082 terminal report; public API
reference; source of `lab/architecture_search/quasi_newton.py` and `basin_portfolio.py`.
