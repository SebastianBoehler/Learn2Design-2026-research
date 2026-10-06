# Physical optics and parameter geometry review

October 6, 2026. Mara Stein is a fictional disciplinary archetype, not a real
participant or institutional endorsement. Independent read-only review; zero
Objective calls, cloud actions or execution-source edits.

## Decision

Do not freeze the unfinished MTB draft unchanged. Its strongest justified
mechanism is measured rejection that preserves a healthy parent, followed by
continued local optimization. Its current chart, step normalization, curvature
screen and basin selection leave specific unresolved failure modes. A corrected
measured L-BFGS portfolio is a defensible experiment, not demonstrated superiority.
It must distinguish itself mechanically from the earlier full-budget QN failures.

Prefer qualifying that local mechanism before adding a learned allocator,
periodic wrapping, dense optical Jacobians or a Bayesian surrogate. My preference
is conditional on useful measured physical displacement and continuing incumbent
gain after screening. If this cannot be demonstrated, additional population
machinery is not a repair.

## Evidence and limits

I read AGENTS.md, STATUS.md, the complete new-thread handoff, current submission
identity, submission/scoring contracts, research guide, catalog and reviewer
charters. Focused source review covers `lab/trust_basin_method`, its donor/space
dependencies and earlier `lab/architecture_search/quasi_newton.py` references.
This report uses raw-linked receipts rather than treating old persona advice as
instructions. Repository-wide synthesis remains the parent review's task.

Measured official Round3 evidence: the own published summary gives mean
0.17921413374404152, rank17/67, no failed/fallback runs, and observed feasibility
fraction0.9419158604326618. All ten own `runs.csv` time-to-best fields are marked
exact. They range from228.429 to239.985 minutes, with mean237.311 minutes.
This supports preserving late refinement. It does not reveal the winning
trajectory, derivative health or cause of performance. Feasibility fractions
describe recorded observations rather than all batch members. Intermediate
checkpoints remain conservative bounds. The email's separate best−0.540301 must
not replace the published ten-run minimum−0.3148308768270186 without resolving its
scope. The actual organizer-repaired execution module is unavailable.

Sources: [official own summary](../../../run_data/official_round3/1dc4d6e7d0ff/round3/participants/s_boehler/summary.json),
[official own runs](../../../run_data/official_round3/1dc4d6e7d0ff/round3/participants/s_boehler/runs.csv),
[provenance handoff](../../../run_data/official_round3/1dc4d6e7d0ff/NEW-THREAD-HANDOFF.md).
Other participants' aggregate curves cannot establish their optimizer mechanisms.

## What physical geometry actually supports

The search variables are optical design controls. Their box bounds are not the
physical feasibility boundary: the Objective supplies the independent power
feasibility flag. A finite feasible value may still have an unusable derivative,
as retained GADE observations show. A small penalty or clipped coordinate is not
a feasibility certificate.

For the documented sigmoid chart, physical parameter x=l+(h−l)sigmoid(z).
Its Jacobian is J=(h−l)u(1−u). Thus grad_z=J grad_x and the local physical motion
is approximately J delta_z. A logit step radius gives much smaller physical
movement near a bound. This is useful protection and also possible stagnation;
small gradient alone cannot distinguish them. For plain gradient descent the
induced step involves J squared; that formula does not describe Adam exactly.
Blind division by tiny J amplifies numerical error.

Optical detuning and cavity length affect frequency-dependent phase and
optomechanical response. Public parameter roles justify component grouping and
unit-aware diagnostics; they do not supply resonance linewidths or a universal
step scale. A normalized0.02 tuning step spans14.4 degrees across[-360,360].
Calling that step small because0.02 is small ignores the physical response.

The earlier [geometry source audit](../../../run_data/research_20260907/geometry_source_audit.json)
retains installed-source identities. Its
[interpretation](../2026-09-07-search-geometry.md) distinguishes a squeezer's
180-degree component periodicity from mirror and length dependence across
frequencies. Do not wrap every `tuning` parameter by one period. Component-level
periodicity is insufficient if another objective dependency breaks the symmetry.
Equivalent phases are aliases, not evidence of independent attraction basins.
No candidate algorithm should import simulator internals to obtain these facts.

Primary physics context: Buonanno and Chen show correlated shot and
radiation-pressure noise and multiple resonant dips in a specific signal-recycled
interferometer. This motivates coupled local sensitivity; it does not establish
the same effective model for every competition topology.
[Original paper](https://arxiv.org/abs/gr-qc/0102012).
[Finesse mirror documentation](https://finesse.ifosim.org/docs/latest/usage/model_building/elements/optics/mirror.html)
identifies microscopic mirror tuning in degrees. Neither source proves an exact
Learn2Design alias or a beneficial optimizer chart.

## Historical gains, failed assumptions and their origins

1. **Useful transfer is measured, not guaranteed by a donor label.** Native N's
   public-dataset screen plus continuation beats R on the completed independent
   F1/F2/F3 and retained repeat comparisons cited in the active research guide.
   This supports the complete recipe on those contexts. It does not identify donor
   transfer as its isolated cause. Donor matching by topology-string distance and
   property imputation is a declared initializer, not optical compatibility.
2. **The appealing curvature analogy already failed in concrete recipes.**
   EXP082's three full matched relay-minus-control losses are+0.857592,+0.244868,
   +0.345266; mean+0.482575. Each relay improved its own trajectory.
   [Terminal validation and raw receipts](../../../research_artifact/evidence/reports/exp082_terminal_2026-09-06.md).
   Architecture QN423/QN424 also lost full endpoints by+0.310632/+0.263554 in the
   catalog's linked result records. Those outcomes reject their configurations,
   not all second-order search. An admitted secant count is not a useful metric
   without downstream feasible endpoint gain.
3. **A correct derivative did not guarantee a useful finite optical step.**
   Sunday's fixed normalized probes clipped32/33 coordinates and sampled outside
   a useful first-order regime. The subsequent night Q repair passed measured
   logit directional checks and accepted improving feasible trials after radius
   shrinkage. Qualification repaired execution, but full policy benefit did not
   follow. [Sunday diagnosis](../2026-09-27-sunday-mechanics.md),
   [measured night transitions](../../../run_data/night-refine/mechanics-summary.json),
   [full interpretation](../2026-09-28-method-evidence-review.md).
   Origin: treating an infinitesimal derivative as a reliable finite-step model.
4. **Direct coordinates plus Adam clipping did not preserve optical designs.**
   GADE's first update moves roughly17–21% of coordinates onto chart bounds and
   loses feasibility for several parents. S2/S3 finish at their initial donor;
   about84% of counted update-gradient coordinates are nonfinite. Initial S3 is
   better than N's logged post-screen best, yet N later reaches0.410 versus
   GADE1.427. Initialization alone cannot explain the gap.
   [Hash-bound descriptive diagnosis](../../../run_data/gade-20261005/diagnosis-20261006T0938/diagnosis.json),
   [interpretation and limits](../review-20261003/gradient-de-diagnosis-20261006.md).
   Origin: assuming gradient clipping makes the first Adam displacement small;
   moment normalization can largely cancel that magnitude scaling.
5. **Late progress repeatedly defeats early ranking and plateau rules.**
   Own official exact time-to-best and independent full comparisons support
   complete horizons. A qualified600-second improvement is a mechanics check.
   A600-second failure can reject a broken execution path, not four-hour potential.

## MTB scrutiny

The following are source-derived risks, not measured MTB runtime failures.

| Draft behavior | Decision consequence | Required repair or check |
|---|---|---|
| Every nonzero direction is rescaled to exactly the radius | Tiny useful L-BFGS steps are enlarged near a minimum | Cap direction magnitude; test a small-step positive-curvature quadratic |
| Non-descent secant model is ignored for one proposal but remains stored | The next proposal can repeatedly reuse an unusable model | Clear/rebuild demonstrably invalid memory; preserve the reason |
| Pair test uses sy>1e−10 ss | Positive sy alone can still be poorly conditioned and scale-sensitive | Check finite arithmetic and normalized curvature geometry; exercise anisotropic gradients |
| Ratio uses linear −g·s only | It is not a tested quadratic trust-region agreement ratio | Describe it as measured Armijo/radius control unless a quadratic model is implemented |
| Loss-ranked top64 candidates precede healthy-gradient filtering | Sixteen healthy candidates may exist outside the cutoff | Make donor-health coverage explicit; do not silently substitute starts |
| Healthy means finite gradient, including exact zero | A saturated zero-gradient point can consume a basin slot | Separate finite, nonzero, mapped-motion and productive continuation status |
| Sixteen basins selected by loss alone | Identical/near-equivalent donors can monopolize local compute | Check distinct starts and measured displacement; distance is a proxy, not basin proof |
| Renewal replaces only non-incumbent stalled slots | The best incumbent can stall forever at the minimum radius | Preserve archive score, but qualify recovery/continuation for its live slot explicitly |
| Gradient calls evaluate all trials before acceptance | Rejections still pay derivative cost | Measure cost per useful accepted continuation, including synchronization and evidence writes |

The logit LIMIT24 also keeps extreme donors almost at bounds: u is approximately
3.8e−11 from a bound. Radius0.05 scarcely changes such a physical coordinate.
Gaussian logit perturbations of0.05/0.2/0.6 do not uniformly explore normalized
physical space. This is a declared prior; it needs qualification rather than a
claim of broad basin coverage.

Primary numerical context: the original bound-constrained limited-memory work
uses gradient projection/active constraints, not sigmoid transformation as a
universal requirement. [Author's publication record](https://users.iems.northwestern.edu/~nocedal/publications.html).
Shi et al. show why tiny gradient differences can corrupt BFGS curvature when
errors matter; their safeguards require error assumptions absent here.
[Primary paper, full text](https://arxiv.org/html/2010.04352v3).
I recommend checking secant quality, not importing their convergence theorem or
noise estimate into this deterministic but numerically difficult simulator.

## Distinct alternatives and strongest disagreements

**First preference: corrected measured logit L-BFGS portfolio.** Its contrast to
N/GADE is healthy-parent-preserving measured descent with real secant learning,
bounded proposal magnitude and explicit derivative-failure rejection. Renewal
must replenish productive trajectories rather than merely produce legal points.
An additional optimizer name is not novelty: compare its executed state policy
with earlier architecture QN before allocation.

**Distinct geometry alternative: projected normalized-physical L-BFGS.** Use the
public bounded Objective and an explicit projected-gradient active-set policy.
Use measured line-search rejection and retain feasible incumbents. This tests
whether sigmoid saturation blocks useful near-bound refinement without repeating
GADE's fixed sign-sized projected Adam updates. The risk is derivative failure
at exact physical boundaries; qualify boundary-aware motion first. No current
evidence establishes that it beats corrected logits.

**Longer-term optical alternative: role-based coupled coordinate search.** Learn
or measure local response for one component block at a time, jointly retaining
all relevant power feasibility. Exact symmetry features are permitted only for
verified full-objective invariances. PBS already shows that many accepted block
moves need not improve full endpoint, so this needs a new measured bottleneck,
not another fixed polling schedule.

I oppose an immediate TuRBO/GP layer until someone demonstrates useful surrogate
fit on source-separated topology groups and a charged-time benefit over these
local solvers. Scalar donor endpoints lack trajectory/action labels; a GP's
uncertainty does not automatically represent simulator failure or feasibility.
I also oppose treating sigmoid as uniquely correct because GADE failed: its
update scale, initializer, moments and recovery changed simultaneously.

Meta-learning should start with public parameter roles, scale, feasibility and
measured local responsiveness. Cross-topology vector indices are not a shared
feature space. Outcome-only donors can train initialization priors; they cannot
label the value of an unchosen restart, chart switch or continuation. Grouped
topology validation and full charged inference cost remain prerequisites.

## Smallest productive qualification and disagreement criteria

Before cloud execution, test analytic policy transitions for small Newton steps,
anisotropic positive curvature, failed curvature, projected zero displacement,
read-only feasibility and nonfinite derivatives. These are proposed tests;
this review did not execute them or evaluate an Objective.

Then run one source-bound600-second mechanics qualification under the intended
14,400-second schedule, using exactly the declared screen and live policy.
Retain initial points, loss/feasibility, gradients, physical mapped displacement,
proposals, decisions, memory, radii, renewal lineage, Objective clocks and cost.
The productive condition is feasible incumbent gain after the initial screen,
at least one measured accepted curvature-informed continuation, and no persistent
unchanged invalid live population. Report how many healthy basins actually move;
one lucky logged trial must not masquerade as16 productive local trajectories.

This test may reject an implementation with no usable motion or persistent
derivative failure. It cannot establish four-hour ranking or justify truncating
subsequent complete arms. Parent-retaining rejection and renewal are distinct
mechanisms; an unexercised renewal remains unqualified.

Accept another reviewer's opposing proposal if it identifies a measured bottleneck,
predicts an observable improvement, respects feasibility/public interfaces and
fits full-horizon admission including retention. Withdraw the logit preference
if matched-start measurements show projected physical steps are healthy and more
productive per charged second. Reject claimed physical symmetry without verified
dependence, claimed optical cause from mere chronology, and claimed optimizer
benefit from acceptance counts alone. Remaining uncertainty is explicit.
