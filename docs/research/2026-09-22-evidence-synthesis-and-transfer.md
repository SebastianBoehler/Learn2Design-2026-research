# What the completed evidence supports, and where to search next

September 22, 2026. Research synthesis for the next task, not a new experiment
approval. Read alongside the [morning handoff](2026-09-23-morning-handoff.md).
Overnight RELAX/EXCHANGE/SPG/MATURE results are not included before retrieval and
validation. An old RUNNING catalog label is not evidence of present live state.
The [six-perspective follow-up](2026-09-22-six-perspective-research-review.md)
adds independent first-principles reviews and new diagnostics; the
[contract audit](2026-09-22-contract-design-space.md) separates actual competition
limits from choices made by our previous experiments.

## Main judgment

The evidence supports treating this as **finite-budget discovery and refinement
of useful feasible regions**, with optimizer state and population allocation
as first-class choices. It supports architectural diversity; it does not support
an unlimited sequence of unrelated rewrites, an Adam ceiling, or a claim that
we have already identified the dominant physical or numerical bottleneck.

The strongest recent observation is that changing the proposal stage while
retaining the native Adam refinement recipe changed 423's four-hour endpoint
from +0.356683 to -0.206510, despite less time left for refinement. Adam therefore
can reach a substantially better solution on this case. Region accessibility,
proposal selection and available refinement time deserve at least as much
attention as the name of the local update rule. The winning fixed trajectory's
coordinate history is absent, so a specific basin or physical mechanism is not
established by the loss curve alone.

## Evidence ledger: different cohorts answer different questions

**Horizon correction:** historical short-screen gates are observations at their
executed budgets, not four-hour family rejections. Short-only ideas remain
eligible for newly approved full-budget testing. See the
[context audit](2026-09-22-context-cleanup.md) for checked examples and the
[active guide](../agents/research-approach.md) for the rule applied to all records.


There is no valid pooled mean across these different cases, runtimes, horizons
and gates. This consolidates the campaign families, not a new statistical
meta-analysis. The catalog and dated retrospectives retain individual experiments.

| Evidence | Supported reading | What it does not establish |
|---|---|---|
| Official Round2:0.178576,10/60; winner-0.210761, beats us9/10 | Substantial headroom exists on the official panel; the gap is not merely one failed case | Winner's algorithm, a diagnosed bottleneck, or our expected Round3 rank |
| EXP051 archive resets improved ten20-minute cases; EXP109 mixed clocks won two4h native comparisons; EXP112 beat old submission on two fresh cases | State/clock/initialization choices can matter; the retained baseline is a serious reference | Uniform restart benefit, universal noise/LR settings, or broad hidden-task gains |
| EXP093/094 strong public-reference gains; EXP095/096 native noise/decay won their comparisons | Reproduce the complete strong recipe and treat schedules/noise as substantive parts of it | Every Adam-based implementation is equivalent or adequately tuned |
| Fixed proposals415/416:mean delta-0.036320;419/421:+0.009190;423/424:-0.263811 with424harm+0.035570 | Large, heterogeneous effects; a simple proposal method remains competitive | A uniform benefit or permission to combine selected cohorts into a confirmation claim |
| CMA415/416:mean+0.039854 vs native,+0.076174 vs fixed; EXP124 correlated proposals failed development | More elaborate proposal distributions did not earn their cost in these tests | Covariance adaptation can never work, or raw candidate quality equals final utility |
| Stalled-chain full pair402:delta-0.004605, below the0.01 decision threshold | Reallocation activated but did not establish material gain | Every plateau indicates a dead trajectory or that replacement is causally beneficial |
| QN423/424:delta+0.310632/+0.263554; prior EXP082 curvature relay lost all three full pairs | These tested curvature policies are weak candidates for direct promotion | All second-order methods fail; sigmoid saturation caused this loss |
| BASIN423/424:delta-0.024422/+0.009256; mean-0.007583 misses its gate | Replacement descendants can contribute late; an early curve lead can reverse | The unobserved original parent would have done worse; the replacement caused the early lead |
| EXP055/061 selectors, EXP056–062 initialization work and EXP099/100 surrogates | Better intermediate predictions and more correlated rows need not improve final optimization | Learning is inherently unsuitable; a large new model fixes the missing labels |
| EXP075 exact repeats and EXP121 reference repeats diverged; EXP118–123 mix positive screens with failed development gates | Runtime/trajectory variability and breadth can change decisions; compare to native and strong reference as well as submission213 | A tiny single-seed gain is reliable, or a development winner is a general improvement |

Evidence anchors: [official audit](2026-09-20-round2-results-review.md),
[all-experiment retrospective](2026-09-09-all-experiment-retrospective.md),
[Round3 reset](2026-09-21-round3-strategy-reset.md),
[overnight controls](2026-09-22-overnight-first-results.md), current catalog and
`research_artifact/evidence/overnight-20260922/` verified QN/BASIN/control packet.
For CMA/EXP124/stalled exact gates use their `terminal-20260921/` closure and
local-verification JSON under `run_data/`. Historical EXP118–123 closure limits
remain as recorded; do not upgrade them because a newer campaign closed.
U420 is excluded here because this task has no verified terminal result for it.

## Why can the curves differ so much?

Four interacting explanations remain live. These are hypotheses, not discovered
physical causes or an additive decomposition of the measured score.

1. **Different regions become reachable.** A proposal stage changes which
   starts survive and which neighborhoods refinement enters. Equal starting
   losses can hide very different downstream opportunity. Test proposals using
   matched refinement horizons and budgets, not raw loss alone.
2. **Local dynamics change movement within a region.** Adam memory, noise,
   step schedules, curvature and coordinates alter trajectories. For
   u=sigmoid(z), grad_z L=diag(u(1-u)) grad_u L: boundary compression is a
   mathematical possibility, not an observed explanation for QN's plateau.
   Measure transformed gradients, displacement, rejection and feasibility.
3. **Selection trades breadth against maturation time.** Fixed423 is behind
   at1h and ahead at2h; BASIN424 shows the opposite endpoint reversal. A short
   prefix is not a sufficient ranking rule. Yet fixed421 stays worse, so
   unconditional patience is not a solution either. Compare continuation and
   replacement from matched checkpoints, with protected exploration.
4. **Implementation changes the amount of useful search that fits.** QN used
   eight chains and serial trial handling; BASIN uses sixteen full gradient
   slots. Padding exceeds half of QN evaluations, but this is not a GPU-time
   percentage. Measure exact useful progress per scored second and costs of
   gradients, values, updates, synchronization and recording.

Physics supplies plausible narrow resonances, coupling and anisotropy; scalar
losses alone do not identify the optical cause. A method is the whole policy:
initialization, coordinates, updates, memory, population, allocation and code
cost. Large policy effects justify studying those interactions, not attributing
every difference to Adam versus L-BFGS.

## Transferable research: mechanisms first, algorithm names second

Primary sources inspected September22. Nature's2026 review was accessible as
abstract/figure captions/references, not full subscription text. Recommendations
below are our inference about transfer; published wins elsewhere are not local
performance predictions. No external paper changes the legal Objective contract. Public aux autodiff can
construct additional derivatives after logging starts; it is not a free or
prevalidated Jacobian returned by the standard gradient wrapper.

| Related field / source | Mechanism worth borrowing | Local adaptation and decisive check |
|---|---|---|
| Molecular-cluster global optimization: [Wales–Doye basin hopping](https://arxiv.org/abs/cond-mat/9803344) | Rank a move by the local minimum reached after relaxation | RELAX tests a finite-tranche analogue. Compare admission using raw versus refined merit with equal evaluated proposals/work; full minimization guarantees do not carry over |
| Stochastic global optimization: [Dong–Tong replica exchange](https://arxiv.org/abs/2001.08356) | Couple exploratory and descending processes through state exchange | EXCHANGE borrows role separation. Test exchange on/off without changing noise roles or local rule; strong-convexity/unique-minimum assumptions and sampling interpretations are unverified here |
| Hyperparameter optimization: [Freeze-Thaw BO](https://arxiv.org/abs/1406.3896), [ifBO/FT-PFN, ICML2024](https://proceedings.mlr.press/v235/rakotoarison24a.html) | Allocate further budget using trajectory information and uncertainty; pause/resume candidates | Collect real continuation outcomes before fitting an allocator. Detector best-so-far curves differ from neural training curves; test calibration at several horizons and retain some uncertain late returns |
| Robotics/continuous nonconvex optimization: [GLENS,2026](https://arxiv.org/html/2606.00366v1) | Learn diverse useful start neighborhoods from intermediate solver iterates, not only final optima | Condition on legal topology context, preserve multimodality and train/test by topology. First beat a simple conditional proposal baseline after exact refinement; diffusion itself is not the hypothesis |
| Expensive simulation and local Bayesian search: [TuRBO](https://arxiv.org/abs/1910.01739) | Multiple local models with global allocation avoid one homogeneous global surrogate | Consider small local/subspace models around distinct regions. We already have batched exact gradients; charge model-fitting/acquisition cost and reject if it buys no four-hour gain |
| Photonic inverse design: [Molesky et al.](https://www.nature.com/articles/s41566-018-0246-9) | Match representation, physical constraints and gradient-based refinement | Test permitted coordinate/preconditioning choices using actual public gradients. Do not import topology changes, undocumented spectral residuals or invented constraint Jacobians |
| Same physical domain: [Neural surrogates for designing gravitational wave detectors](https://arxiv.org/abs/2511.19364) | Alternate surrogate proposals with exact simulation and correction | A useful longer-term direction only if training/acquisition plus online cost beats our strong differentiable baseline; the paper's slow CPU-simulator comparison is not ours |

[Klimesch et al., Nature2026](https://www.nature.com/articles/s41586-026-10898-6)
frames AI experimental design through search-space representation, simulator
speed/reliability, objective formulation and exploration. That is useful for our
systems view. In this challenge the supplied topology, objective and documented
simulator interface constrain the first three; we cannot claim the freedom to
invent a new optical layout merely because the broader review discusses it.

## Priority for the next several days

**First priority: discovery followed by enough useful refinement.** It has the
clearest local motivation and several independently testable architectures.
RELAX, EXCHANGE and MATURE test different aspects; their pending outcomes decide
which, if any, deserve a controlled ablation. Preserve fixed+Adam as a strong
comparator and inspect when the new incumbent was discovered and refined.

**Second priority: genuinely different legal local geometry.** SPG is already
prospective. If its diagnostics support better movement, compare geometry at a
matched solver/population. If it rejects nearly everything or sacrifices too
much throughput, diagnose those facts before another curvature rewrite.
A later bounded reduced-space trust-region method is a distinct hypothesis,
not a mandatory successor irrespective of SPG's evidence.

**Parallel data/research priority: learned proposal or continuation utility.**
The right target is downstream feasible improvement after charged refinement,
conditioned on task/state and remaining time. It is not merely low initial loss.
Keep a distribution over useful regions rather than averaging incompatible
solutions. Audit missing coordinate histories, topology labels and unobserved
counterfactual actions. Real matched intervention data are needed before a
learned allocator; independent topology count matters more than raw row count.

Hyperparameter study still belongs here. Decay beat fixed LR in EXP096, but that
is not an optimized LR/noise/population surface. Test a compact interaction
contrast when evidence suggests one (for example noise role × allocation), not
an exhaustive grid or repeated cosmetic siblings of a failed architecture.

A proposed sequence, requiring new schedule approval before compute:

1. Close the eight overnight arms. Present activation, full endpoints, timing,
   both strong controls, source-specific failures and alternative explanations.
2. Repeat the four independent personas on the same evidence packet. Each must
   name a distinct bottleneck, predicted signature and a falsifying observation.
3. Select a small diverse set of complete alternatives. Before development,
   reserve untouched topology groups and specify repeat/calibration cases.
   A fresh design must pass its own mechanism/feasibility/runtime pilot; short
   pilots reject broken ideas, not all slower-starting candidates.
4. Spend some runs reproducing and broadening the strongest candidate, not every
   run on novelty. Use full horizons and both native and strongest-policy controls.
   Reused423/424 are cheap diagnostic anchors, not permanent selection targets.
5. If a coherent policy wins, test its decisive mechanism/interaction contrast;
   then freeze it for untouched-topology confirmation and official-hardware work.
   If all four lose, revise the discovery/allocation/local-cost hypotheses from
   their traces. Do not average failures into an imagined hybrid winner.

Combining individually attractive components is itself an experiment. Their
costs compete for the same four-hour clock and their dynamics may interfere.
Our objective is a better robust search policy, not a larger collection of
optimizer names, a smoother surrogate fit, or the best retrospective423 curve.
