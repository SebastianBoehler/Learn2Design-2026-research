# Nadia Hart — contrarian optimization review

October 6, 2026. Nadia is a fictional expert archetype: imagined Waterloo
optimization doctorate and industrial scientific-ML audit experience. This lens
adds no real credentials, affiliation or evidence. Independent challenge after
reading the physics, numerical, runtime, literature and Round3 reviews, plus the
actual earlier architecture QN implementation. No source edits or Objective calls.

## Verdict

**A corrected MTB is a defensible exploratory experiment only if its hypothesis
is rewritten around batched measured continuation and recovery.** Capping steps,
screening curvature and clearing failed memory are required repairs, but they
restore safeguards already present in losing QN. They are not new efficacy evidence.
I slightly prefer a simpler guarded scaled-gradient basin policy for the next
lane because it removes a component whose additional utility remains unmeasured.
That preference is an engineering prior, not a demonstrated performance ranking.

If the team chooses MTB, retain all earlier objections. Require explicit differences
from QN, productive qualification and complete comparisons. Do not describe it
as a trust-region theorem implementation, a learned optimizer, or a method inferred
from the winner's low evaluation count. The current draft cannot be released.

## The uncomfortable historical comparison

`lab/architecture_search/quasi_newton.py` already implemented logit coordinates,
a capped L-BFGS direction, normalized curvature admissibility, memory clearing,
Armijo backtracking, deterministic donor restarts and a global feasible archive
through its evaluator. QN423/QN424 nonetheless lost full endpoints to native by
+0.310632/+0.263554, with last improvements at21.73/14.31 minutes. EXP082's
curvature relay lost all three full pairs. These are warning observations for
this design choice, not a permanent ban on a family.

The draft's criticism of GADE is valid: GADE's infeasible/invalid live steps are
not healthy accepted-parent continuation. But overcoming GADE's failure is a
low bar because GADE lost all three retained historical comparisons. The next
method must contend with N and the strongest relevant complete controls, not
merely demonstrate a better derivative-health counter than GADE.

PBS is the counterexample to the proposed proxy: tens of thousands of measured
merit moves and exact continuation replay did not yield an endpoint advantage.
The cheap falsification target is therefore downstream incumbent gain, not
accepted-step count. A productive600-second qualification remains mechanics
evidence; long-horizon quality can reverse.

Sources: [QN implementation](../../../lab/architecture_search/quasi_newton.py),
[QN cost and outcome](../2026-09-22-kernel-second-review.md),
[EXP082 terminal result](../../../research_artifact/evidence/reports/exp082_terminal_2026-09-06.md),
[PBS result](../review-20261003/block-basin-results-20261005.md).

## What could actually make revised MTB different?

| Earlier QN | Proposed corrected MTB | Testable whole-policy hypothesis |
|---|---|---|
| Eight chains; serial value-only backtracking on shrinking rejected subsets | Sixteen chains; full four-point gradient batches for all local trials | Avoid subset padding and repeated accepted-point derivative calls, while retaining useful trial information |
| Up to eight halvings within a visit; fixed initial cap0.5 | Persistent per-basin radius, smaller initial cap, one measured trial per sweep | Spread refinement across basins rather than concentrate cost on one failing line search |
| Acceptance tests total finite loss; accepted gradient can be unusable | Require measured feasibility, finite loss and finite derivatives before replacing a healthy parent | Prevent losing all productive live states while preserving globally scored rejected visits |
| Donor restarts deterministic after three failures | Explicit stalled-state recovery with stochastic donor/component proposals and lineage | Recover exploration rather than revisit the same screened donor repeatedly |

These are candidates, not completed revisions. The policy remains a bundle.
The meaningful hypothesis is better useful refinement per charged second and
longer-lived healthy exploration. It is not simply better curvature.

Counterarguments remain material. Every rejected MTB trial computes a gradient;
QN's value trials can be cheaper. More chains reduce work per basin. Persistent
halving can consume repeated sweeps. Feasibility-only admission excludes useful
penalty descent. Stochastic component proposals may never yield a productive child.
The original screen differs from old QN, confounding a solver attribution.
Evaluation fractions are not GPU-time fractions; avoid claiming a52–56% speedup
from the old padded-point count. Host/serialization cost also changes.

## Strongest cheap alternative

Use the same16 healthy sigmoid-coordinate basins, measured feasibility/derivative
admission, persistent radius caps, global feasible archive and explicit recovery,
but replace L-BFGS memory with a diagonal gradient scale and no momentum. Keep
the step cap as a maximum rather than enlarging every direction to the radius.
This is guarded scaled-gradient basin search; it is distinct from Adam's
first-moment/variance-normalized unconstrained live updates and from PBS polling.

Its appeal is lower numerical and replay complexity, not proof that first-order
search wins. It can still stagnate under sigmoid attenuation, reject necessary
uphill paths or waste gradient batches. Specify the scale/update policy completely
before qualification; do not turn this alternative into hidden configurability.

The smallest no-new-Objective discriminating test feeds the same retained finite
states/gradients into both direction policies. Test tiny Newton-like steps,
anisotropy, curvature degeneration, zero displacement and repeated-rejection
exhaustion. This distinguishes arithmetic and motion, not future optical values.

The smallest scored discrimination starts from the same screened states and
retains first displacements, feasible/finite outcomes, subsequent accepted-state
continuation, renewal survival, exact clocks and synchronized costs. The own
qualification may reject absent productive mechanics. A later complete same-state
contrast is needed to attribute benefit to secants. The present extra lane can
instead test one whole policy against retained historical N, with all initializer,
hardware, date and selection limits disclosed.

## Round3 and learned-method temptation

The statistics review reconstructs a broad deficit to top10 across ten common
official cases. Tiny neighboring-rank margins are unstable under case removal.
That argues for meaningful experimental upside, not leaderboard micro-tuning.
All ten own exact final-best times exceed228minutes. Preserve complete horizons.
Sampled intermediate upper bounds cannot identify counterfactual restart value.

The winner reports roughly71.6 times fewer value evaluations than N while winning
every case; rank2 has a comparable count and also wins every case. Therefore
throughput alone does not explain the gap. Neither observation identifies a GP,
physics prior, L-BFGS, expensive Hessian, initializer or hidden action policy.
Do not use plausible narrative as a source of competitor implementation facts.
Source: [complete paired Round3 review](round3-review.md).

[Learn2Hop](https://proceedings.mlr.press/v139/merchant21a/merchant21a.pdf) supports
learned hopping in its atomic landscapes; it does not turn our donor endpoints
into optical action labels. [Metz et al.](https://proceedings.mlr.press/v199/metz22a/metz22a.pdf)
supports accounting for optimizer architecture costs. Those costs must be paid
before any amortization claim. Parent's live IU search verified discovery access,
not licensed full text for Numerical Optimization. Open primary sources are the
current evidence; do not claim unavailable licensed content.

## Discussion: objections and resolutions

Mara's strongest supported insight is that sigmoid motion protects boundary
designs while risking attenuation. Elias agrees caps must not enlarge tiny
steps. This is a physical/numerical mechanism, not proof of MTB superiority.

Leonie/Mara's strongest objection is that the repaired safeguards duplicate QN.
I accept it. The table above identifies the remaining measurable distinctions;
without those explicit changes, corrected MTB is a cosmetic repeat of an earlier
losing policy. I communicated the objection and simpler alternative to the parent
and physics reviewer. No majority vote resolves it.

Jonas identifies a guaranteed ordinary-package failure: evidence-directory
dependency, plus preparation/replay gaps. I accept these as release blockers.
They must be repaired regardless of solver selection. Passing a lab worker alone
does not demonstrate final direct-module readiness.

The unresolved disagreement is whether curvature deserves the remaining resource.
I would withdraw my simpler-solver preference for retained evidence that curvature
changes a healthy accepted continuation productively at affordable cost, while
stagnation recovery actually executes. Even then, superiority remains the full
endpoint question. If MTB is chosen, record the choice as a bounded exploratory
test of the batched-recovery bundle, not as the review having proven curvature.

## Admission recommendation

Finish the direct-module lifecycle and fake-Objective integration tests first.
Require legal scored calls, finite active states, real displacement, later
continuation, exercised recovery, exact identities and justified replay arithmetic.
Recompute full cases against actual capacity, including validation and retention.
Do not truncate a science arm, alter existing jobs or silently retry qualification.
Keep the authorized additional GPU scope and resolved approval unchanged.
