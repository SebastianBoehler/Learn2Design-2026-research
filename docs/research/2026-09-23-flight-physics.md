# Physics: complete search policies after the overnight curves

September 23, 2026. Research only; no scoring, cloud actions or submission changes.
This review read the current contracts, manifest, research guide, flight handoff,
all eight arms and all four controls in the shared
[evidence packet](evidence/2026-09-23-complete-incumbent-curves.json), and actual
installed/public source. Compact curves establish logged incumbent history;
full new raw-array replay remains pending. Policies below are prospective,
complete 14,400-second policies, not approved launches or family verdicts.

## What the new evidence actually supports

Lower losses are better. Values below are 60 / 120 / 240 minute incumbents.

| Method | 423 | 424 |
|---|---|---|
| Native | .447139 / .403145 / .356683 | .258492 / .163463 / .151675 |
| Fixed | .462334 / .120317 / -.206510 | .413522 / .407746 / .187245 |
| RELAX | .459483 / .435842 / .430631 | .197748 / .182723 / .158837 |
| EXCHANGE | .477479 / .463887 / .402978 | .411328 / .411328 / .318798 |
| SPG | 1.787041 / 1.787041 / 1.787041 | .579580 / .554781 / .547804 |
| MATURE | .458703 / .440009 / .431200 | .233727 / .192416 / .156864 |

RELAX424 leads native at one hour and loses by two. MATURE424 also leads at
one hour and loses by two. Fixed423 reverses the opposite way. EXCHANGE424 is
flat at .411328 from approximately five minutes through two hours, then gains
.092530 by completion; its final-hour improvement alone is .068578. It still
loses decisively. An early plateau therefore proves neither a dead mechanism
nor a competitive four-hour endpoint.

SPG423 makes its last improvement at 20.32 minutes. Its accepted-proposal rate
is 4,506/58,400 = 7.72%; SPG424 accepts 3,291/66,304 = 4.96%. These are meaningful
mechanism clues, but do not distinguish overly large steps, poor coordinates,
nonmonotone acceptance behavior, inaccurate local curvature or a bad basin.
RELAX423 has 90.9% feasible evaluations against native's 83.7%, yet much worse
quality. Increasing feasibility frequency alone is not sufficient. Counts are
evaluation-level, not independent samples or proportions of elapsed GPU time.

A defensible physical hypothesis is that useful progress requires coordinated
changes of resonant optical response, source powers and quantum-noise quadrature.
Competing explanations are simpler: initialization, trajectory/numerical
sensitivity, optimizer age, candidate admission and displaced refinement time.
The curves contain no spectra, optical fields, Hessians or active-power histories
that would identify a particular optical mode or prove boundary limitation.

## Actual observables and physical structure

UIFO optimizes `reflectivity`, `tuning`, `db`, `angle`, `power`, `mass`, `length`;
parse each coordinate from public `optimization_pairs`, including tied pairs.
Public `problem_spec` supplies component roles. Laser phase is not in this list.
Never invent tunable local-oscillator phases or untie grid lengths.

The aux API supplies sensitivity-derived scalar loss, penalty, physical
feasibility and grouped hard/soft/detector powers. It does not expose per-frequency
sensitivity, separate quantum/classical noise, complex fields or transmission
matrices. Exact total gradients exist. Derivatives of aux leaves require a
custom differentiation of the public aux callable after logging starts.

Read-only source checks: `dfbench/problems/uifo/uifo_problem.py:367–395,435–468`;
`differometor/components.py:232–255,280–322,1188–1215`;
`differometor/utils.py:126` under the installed site-packages. The full simulator
runs carrier, signal and quantum-noise systems and classical modulation paths.
The optimizer must never import differometor or access the wrapped problem.

Two useful distinctions follow directly from these sources:

- Squeezer angle enters its noise block as `exp(2 i angle)` in degrees, so a
  squeezer's noise transform is exactly 180-degree periodic. Squeezing changes
  noise, not the carrier solution used for power feasibility. This does not make
  the frequency-aggregated log loss a single sinusoid or imply maximum dB wins.
- Optical tuning is not one universal phase circle: its formula involves
  incidence factors, refractive indices and `1 + frequency/F0`. Do not wrap every
  tuning coordinate by 180 or 360 degrees as an exact symmetry. Carrier fields
  are linear in square-root source powers conditional on other parameters, but
  grouped powers switch maximum/side branches; full sensitivity is not quadratic.

## A. Profile quantum-noise controls, then optimize optical design

**Bottleneck hypothesis.** A gradient step entangles noise-quadrature alignment
with geometry changes. Large squeezing at a poorly aligned angle can make a
potentially useful optical design look poor. Alternative: noise controls already
adapt rapidly, and the bottleneck is classical noise or geometric basin access.
Neither explanation is identified by the incumbent curves.

**Complete proposed policy (QPROFILE).** Use eight diverse public-context/donor
starts, with the same start pool also saved for controls. Search in normalized
bounded coordinates; powers use normalized square-root-power coordinates.
Each start maintains an incumbent, a diagonal gradient-square metric, and a
trust radius initially .02. Outer steps use exact scalar gradients, scaled by
the metric with floor 1e-8 and capped by the radius; evaluate four simultaneous
step lengths {1, 1/2, 1/4, 1/8}. Accept the lowest finite total loss that decreases
the current total loss; preserve every physically feasible evaluation separately.
On failure halve radius; on full-step success multiply by 1.25, capped at .1.
After five failed outer waves poll coordinate directions at radius and 4×radius
for the highest five scaled-gradient coordinates; reset radius to .02 afterwards.
This is a specified local heuristic, not a convergence claim.

After each 64 successful outer steps, sweep all actual squeezer blocks. For one
squeezer at a time hold everything else fixed, evaluate 12 equally spaced angles
on a legal 180-degree interval and dB at {0,5,10}, intersected with actual bounds.
Include the unchanged point and bound endpoints. Refine around the best grid
point using a 3×3 angle/dB stencil at half-grid spacing, twice. Accept only an
exact improvement; no inferred Fourier minimum enters the archive. If supplied
bounds admit less than one period, search their whole interval. With no squeezer
block, the policy is precisely the outer optimizer; record zero profile episodes.

Fix a maximum 20% cumulative wall-clock share for profiling, including its
compilation and synchronization. From 10,800 seconds, stop starting new profiles
and continue all eight starts to 14,400 seconds. No early loss culling. Log all
real probes with actual aux and retain best feasible loss regardless of acceptance.

**Cost/signature.** One squeezer sweep costs approximately 54 scalar evaluations
plus unchanged/endpoints; ordinary outer waves use one gradient and four values
per start. Profiling must show scalar improvements with invariant power outputs
within measured numerical tolerance, followed by improved optical continuation.
No ability to reuse the internal carrier factorization is assumed. Total gradient
cost and profile cost, rather than call counts alone, decide affordability.

**Falsifier/controls.** Failure of squeezer-only probes to preserve carrier powers
indicates a role/parsing/implementation error. Tiny conditional gains that vanish
after equal-time outer continuation undermine the proposed benefit. Compare full
four-hour QPROFILE against native, fixed and submission213 on matched bases;
later compare the identical outer policy with profile time replaced by ordinary
outer steps, and with random-coordinate blocks of equal evaluation cost. The
second contrast distinguishes physics-role selection from generic block search.
QPROFILE needs mechanics tests because SPG's low acceptance makes another naive
single-step projected optimizer an especially weak implementation choice.

**Meta-learning.** Learn whether a profile episode pays back after a fixed
continuation horizon from genuine paired continuation experiments. Public endpoint
records cannot supply those counterfactual labels. Condition on component roles,
current dB/angle, recent gradient changes and measured profile gains, with
whole-topology held-out splits. Do not learn from unpublished hidden instances.

## B. Feasible sensitivity search with signed power geometry

**Bottleneck hypothesis.** Scalar penalties merge useful tangential motion and
harmful power-increasing motion. Alternative: no important constraint is active,
or current failures concern resonant conditioning rather than physical feasibility.
High aggregate feasibility does not settle either explanation.

**Complete proposed policy (POWERTRUST).** Eight starts; direct normalized bounds;
set `f = aux.sensitivity_loss`, `c = powers/thresholds - 1`. At each start acquire
`grad(f)` and the Jacobian of constraints with `c > -.1`; construct them only
through public aux differentiation after logging. Solve the regularized QP
`min gᵀd + ||d||²/(2r)` subject to `c + Jd <= -.001`, bounds and an infinity-norm
radius initially .01. Cap radius at .1. Use exact evaluation and a filter that
admits lower f at no higher positive violation, or strictly smaller maximum
positive violation. An infeasible linearized QP triggers an elastic restoration
QP minimizing squared positive modeled violations, not a simulator bypass.

Halve radius after failed exact acceptance; expand by 1.5 after accurate accepted
steps (actual/model sensitivity reduction ratio in [.75,1.25]). Refresh the
Jacobian every 16 accepted steps or whenever normalized power prediction error
exceeds .02. Retain current accepted points and best feasible points separately.
At 3,600 and 7,200 seconds replace the worst two starts with the next unused
context-initialized starts; prohibit further replacements. Finish at 14,400.
The constants are an implementable preregistration candidate, not calibrated facts.

**Cost/signature.** k active power rows can cost k reverse passes, O(kd) storage
and a small QP per start. Grouped-power branch switches can invalidate the model.
Record Jacobian wall time, actual/predicted margins, step rejection and feasible
improvement per scored second. The expected signature is sustained sensitivity
improvement at near-constant active powers, not simply more feasible samples.

**Falsifier/controls/learning.** Inaccurate power predictions at decreasing trust
radii, or accurate geometry with inferior equal-time endpoints, changes the next
decision. Use the same starts, archive and replacements with scalar merit steps
as the later decisive ablation. Then compare signed margins versus rectified
violations to isolate the geometry. Learn Jacobian refresh value and constraint
selection from held-out trajectories; account for acquisition time. This overlaps
mathematical constrained optimization and should count as one schedule hypothesis,
not separate physics and mathematics experiments.

## C. Broad-to-sharp optical coupling continuation

**Bottleneck hypothesis.** Early exploration selects narrow resonances before
large-scale optical routing and noise matching are established. Restricting
extreme reflectivities initially may make useful basins easier to enter.
Alternative: extreme reflectivities are essential from the beginning; middle
reflectivity may destroy necessary routing or increase leakage. A general UIFO
graph is not a single Fabry–Perot cavity, so lower finesse is a hypothesis here,
not an asserted global theorem.

**Complete proposed policy (COUPLING).** Sixteen independent context/donor starts.
Only actual reflectivity coordinates use the time-dependent legal interval
`[lb + a(ub-lb), ub - a(ub-lb)]`, where a is .10 until 1,800 seconds, then decreases
linearly to zero at 7,200 seconds. Optimize all coordinates, including these
restricted reflectivities, with native parallel Adam; use a bounded logistic
chart for each current interval. Initial starts are clipped to its relative interior [1e-8,1-1e-8] before
inverse mapping; other roles preserve the chosen public mapping. When the interval
changes, preserve the physical current point by inverse remapping; set only the
changed reflectivity moment/age state to zero at fixed 300-second boundaries.
Use the interval for that boundary's scheduled a throughout each block. No
candidate replacement or loss-based pruning. From 7,200 seconds use original
bounds and unchanged native refinement until 14,400 seconds. Archive every real
feasible point throughout; early designs are real scored designs.

This changes candidate restrictions, never topology, power thresholds, frequencies,
fixed losses or Objective internals. It does not artificially alter the simulator
or claim that an intermediate score equals the final design's score.

**Cost/signature.** No additional simulator calls are required beyond the shared
start evaluation and normal gradients. Mapping and selective memory resets are
small but charged. Expected signatures are less extreme early reflectivities,
reduced step/gradient instability, then renewed feasible improvement as bounds
open. The compact old curves cannot establish those signatures retrospectively.
Record per-role displacement, gradient quantiles and normalized reflectivities.

**Falsifier/controls/learning.** If smoothing proxies do not improve, or the full
policy spends its second half merely recovering lost native progress, reject
this exact configuration on the tested panel. Compare full endpoints to native,
fixed and submission213, not just its own continuation stages. Decisive later
ablation is full original bounds with the identical timed selective memory resets;
a second compares projected initial starts but immediately unrestricted bounds.
These distinguish continuation from reset-age and initialization effects. Learn
opening schedules by topology only after complete training runs; reserve unseen
topologies before tuning. Do not infer learning targets from one prefix ranking.

## Literature depth and practical recommendation

The earlier authenticated [full-text physics review](2026-09-23-fulltext-physics.md)
is background, not newly reread primary evidence here. Exact fresh requests went
to the coordinator: [Buonanno & Chen 2001](https://doi.org/10.1103/PhysRevD.64.042006)
and [Danilishin & Khalili 2012](https://link.springer.com/article/10.12942/lrr-2012-5).
The coordinator subsequently retrieved the latter's authenticated full HTML to
`run_data/literature-flight-20260923/danilishin-khalili-2012.txt`. This pass read
section3.2.3's squeezing transformations, equations314–323 on power/rigidity and
bandwidth, section6.1.2 through equation404, sections6.3.1–6.3.2, and section6.3.4
through equation500. This is targeted full-text reading, not complete article or
appendix verification. Some extracted equations have typographical/rendering
problems; no implementation copies those questionable equations.

The reading strengthens joint dB/angle profiling: frequency-independent squeezing
can suppress shot noise while amplifying back-action, whereas the ideal angle
tracks frequency-dependent optomechanical coupling. Our fixed scalar angle must
therefore compromise across the scored band. Equations322–323 connect transmission
and losses to cavity bandwidth, but only under the stated cavity model; they do
not establish universal smoothing from shrinking every UIFO reflectivity interval.
Sections6.3.2/6.3.4 show why detuning, optical power and quadrature alignment cannot
be independently optimized by a universal resonance formula. This supports exact
conditional probes and makes COUPLING an empirical landscape experiment, not a
physics-guaranteed homotopy. The implementability recommendation is unchanged.

Buonanno–Chen remains metadata/abstract-depth reading via its
[primary manuscript record](https://arxiv.org/abs/gr-qc/0102012). Ambichl
PRL119033903 remains unresolved; no field-operator algorithm is justified from
its unread methods. The resolved Springer access confirms that its earlier
navigation timeout did not establish a paywall or absent university entitlement.

For today's durable schedule, C is the most implementable physics-distinct lane:
it tests landscape accessibility with near-native evaluator cost. A is a more
radical complete algorithm and deserves a full arm only after role parsing,
period handling, acceptance and cost mechanics are verified. B is valuable if
the shared aux-Jacobian implementation is ready; do not rush it to meet 09:30.
First pair candidates on reused423/424 against the strongest controls, reserve
untouched topology pairs and optimizer repeats in the frozen schedule, and keep
submission213 visible as a comparator. A good reused-case result warrants new
cases, not a claim of hidden-topology dominance. All short checks are mechanics
checks; only four-hour arms compare competition-horizon performance. Lane count,
finish overrun, source freeze and cloud authorization belong to the coordinator.
