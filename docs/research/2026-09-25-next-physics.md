# Optical-physics review after the complete overnight wave

September 25, 2026. Independent automated optical-discovery perspective; no
researcher is impersonated. Review started **08:20:22 UTC / 10:20:22 Berlin**.
Completion time and duration are recorded at the end. No cluster action,
instance scoring, simulator-private access or campaign-source change occurred.

## Decision

Do not promote P, M or T. The three-case means are P **0.155080**, M
**0.089729**, T **0.345452**; the strongest earlier complete fixed-proposal
policy U has mean about **0.055025** on the same cases. P423's new
**−0.253365** is a real discovery worth preserving, but does not erase
P425/P426 harm. M's 425 advantage starts before its first memory-retention
selection, so this panel cannot attribute that advantage to the flag.

The physics opportunity is to discover and preserve useful *optical response
and continuation*, not identify a universally good donor, maximize squeezing,
or move every coordinate away from its bounds. A targeted routing search and
an independently tested power-headroom method are plausible next families.
Their endpoint benefit is unproven. Better physical telemetry is a prerequisite
for interpreting either; more generic population variants alone will not
identify the optical bottleneck.

## Evidence inspected and limits

Read STATUS, submission/scoring contracts, the current research guide, frozen
overnight protocol/assignments, September24 physics and second-wave reviews.
Inspected the locally retained result/curve, lineage events, all recorded
evaluated-state snapshots and terminal incumbent arrays for arms0–8:
[raw root](../../run_data/overnight-wave/retained-20260924/arms).
All nine were locally validated by the coordinator's retention workflow;
this review independently recomputed the findings below from their arrays.
It did not rerun every file-hash validator or reconstruct missing evaluations.

| Topology | P | M | T | N | U |
|---|---:|---:|---:|---:|---:|
| 426 | .405114 | .404970 | .386294 | .159484 | .404380 |
| 425 | .313491 | .074027 | .232773 | .185342 | −.032796 |
| 423 | −.253365 | −.209809 | .417290 | .356683 | −.206510 |

The earlier P426 endpoint .154376 did not reproduce: the same acquisition,
starts and algorithm fork later returned .405114. This .250738 difference
exceeds many proposed improvements. Initialization agreement is insufficient
for reproducible late donor selection in a timed nonlinear search. The
executor scales its learning rate by elapsed scored time: equal starts do
not imply equal first updates. Do not attribute pre-selection divergence
to memory retention or label it GPU noise without a discriminating test.

**Donor identity is not a mechanism.** P423's winning lineage descends from
donor723 injected into slot5 at step2188; M423's from donor723 in slot6 at
step3641. T423 also injected donor723, into slot12 at step2318, without a win.
Its retained feasible samples from that lineage reached only 4.485641 before
the lineage disappeared; it contributed no global incumbent. The P/M winning
descendants arrived later than T's donor and still won. Remaining time and
donor identity alone therefore do not explain the difference. The actual post-kick points differ by normalized physical L2 distances
.730–.964 (logit L2 about13–14), with first feasible losses10.5867(P),
10.7833(M),10.3780(T). Thus these are not matched continuations from one
initial vector. Transplant/perturbation, correction clocks, subsequent
selection and competition remain candidate causes.

**Feasibility is present, not universally dominant.** Among retained ordinary
evaluated snapshots, feasible-row fractions span **75.0–85.3%**. These are
sparse, event-conditioned observations, not unbiased fractions of every trial.
All nine exact terminal incumbent snapshots have zero penalty. Missing signed
headroom prevents deciding whether their feasible minima lie near a limiting
power surface or well inside it.

**Boundary saturation is not a sufficient failure explanation.** Counting
normalized coordinates within 1e−6 of either public bound at exact incumbent
points gives P/M/T423 **69/69/43**, P/M/T425 **65/80/83**, and P/M/T426
**51/60/35**. Good and bad endpoints both have many saturated coordinates.
Earlier COUPLING's artificial projection did cause physically tiny initial
reflectivity moves; that specific failure does not justify globally undoing
the boundary structure of a useful interferometer.

**Local descent predictions frequently miss.** For retained adjacent
evaluated waves with unchanged event count/lineage, both endpoints feasible,
and gradient dot displacement below −1e−8, observed loss instead increases in
**24.9–33.0%** of cases across the nine arms (1,274–1,491 qualifying row-pairs
per arm). Median absolute first-order residual divided by predicted decrease
is .537–.640. This is a measured local-model mismatch, compatible with optical
curvature and finite steps. It does not measure a Hessian, identify resonance
poles, prove chaotic dynamics, or prove that monotone steps would win.

## Physical geometry and the legal observables

Public-context reconstruction performed **zero evaluations**. Cases423/425/426
have194/189/194 parameters,8/5/5 adjustable source powers, and3/6/6 squeeze
strength/angle pairs. Public thresholds were **3.5 MW hard,2 kW soft,10 mW
detector**. Source-power box bounds are0–200W; squeezing0–10dB; angles and
tuning−360–360degrees; masses.01–200kg; lengths.1–4000m. Reflectivity's actual
bounds have a tiny numerical inset. Always use supplied bounds and tied roles.

A box-valid optical configuration need not be power-feasible. Interference,
recirculation and readout cancellation couple components: neither a sum of
input powers nor parameter distance measures grouped-power headroom. A small
tuning change can change the interference pattern while leaving every box
constraint satisfied. This physical interpretation is plausible; these runs
did not retain the optical fields needed to identify the specific paths.

For native logits z and unit coordinates u=sigmoid(z), physical displacement
is scaled by u(1−u). Conversely, dividing a small logit gradient by that
Jacobian can be numerically fragile near a bound. Bound proximity alone is
not a projected-gradient/KKT certificate. Near-perfect routing may also be
useful: high/low reflection can suppress unwanted paths rather than represent
an accidental optimizer trap.

The public aux interface returns sensitivity_loss, penalty, is_feasible,
violations and grouped power_values; power_thresholds is public context.
The scalar score averages log sensitivity ratios, so it does not expose which
frequency band or noise source improved. violations are penalty outputs,
not signed clearances. Define c_i=power_i/threshold_group−1 from the raw
powers; c_i<=0 is physical feasibility. None of this grants field operators,
spectral matrices, editable topology, arbitrary laser phases or new readout
components. See [public API](../dfbench/Objective-API-Reference.md).

The frozen overnight and DRIVE artifacts omit per-group power arrays despite
already receiving aux from real calls. For the next source, retain returned
power arrays, thresholds, sensitivity/penalty decomposition and signed
headroom at paired evaluated states and actual improvement events. Preserve
their association with X, gradient, age, lineage and timestamp. This needs no
extra scoring call, but serialization time remains charged. Do not fabricate
old headroom from the scalar penalty.

## Literature actually read

All below were accessible as complete PDFs. Reading was targeted main-text
methods and the indicated appendices, not every derivation/reference.

1. **Krenn, Drori and Adhikari, Digital Discovery of Interferometric
   Gravitational Wave Detectors**, [open manuscript2312.04258v1](https://arxiv.org/pdf/2312.04258).
   Read digital-discovery methods, constraints, and simplification/input-output
   appendices. Urania alternates local/global optimization with simplification;
   its published search used roughly1.5million CPU-hours. Its later removal
   of spaces and field-based substitutions require access this challenge
   does not expose. Its thresholds/noise model must not replace our contract.
   The useful transferable principle is controlled simplification followed by
   reoptimization, with exact response verification.

2. **Krenn et al., Conceptual Understanding through Efficient Automated Design
   of Quantum Optical Experiments**, [PRX11,031044 full text](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.11.031044).
   Read §§II.A–D, graph representation, regularized optimization and iterative
   edge removal. Their graph encodes photon-pair amplitudes, not this detector's
   carrier/sideband response. We cannot substitute its perfect-matching
   calculation for Objective. It motivates retaining a simpler candidate as
   a search object rather than merely describing a complicated final vector.

3. **Krenn et al., Automated Search for New Quantum Experiments**,
   [1509.02749v2 full text](https://arxiv.org/pdf/1509.02749).
   Read algorithm/learning comparisons and supplementS8. Useful transformations
   become reusable actions; simplification can require removing several
   elements jointly. In this benchmark the analogous learned object must be a
   verified, role-compatible parameter intervention or continuation recipe,
   not an assumed transferable donor ID or a new physical component.

4. **Kimble et al., PRD65,022002**, [gr-qc/0008026v2 full text](https://arxiv.org/pdf/gr-qc/0008026).
   Revisited equations46–48; previous review read loss analysis114–123.
   Squeezing strength, angle and optomechanical coupling interact; the optimum
   generally depends on frequency. A scalar angle cannot implement an arbitrary
   frequency-dependent filter. DRIVE's tiny squeeze gains are therefore
   evidence about those tested operating points, not a universal dismissal of
   squeezed-light optimization.

## Candidate A: routing simplification followed by release

**Hypothesis.** A useful response may be easier to discover after temporarily
restricting weakly useful coupling routes, then reopening them. This differs
from COUPLING's compulsory projection of every donor reflectivity: original
parents remain intact and each proposed physical intervention is scored.

**Complete four-hour recipe.** Use the frozen native16 initialization and
native executor as the reference. At1800/3600/5400/7200s, take the four best
distinct feasible lineage archives. Per parent, rank reflectivity coordinates
by proximity to a box edge, excluding coordinates already within.001 of
either edge; rotate the eligible list between episodes. Probe up to eight
remaining coordinates individually at unit values1e−4 and
1−1e−4, plus the unchanged parent. Tied coordinates remain tied; change no
other property. These are legal near-routing settings, not removed optics.

Keep at most one feasible simplified child per parent whose loss is within
.002 of its parent and whose largest power/threshold ratio increases by no
more than.01. A tolerance admits a search branch; the official archive still
records only the real best feasible loss. Choose the child with the largest
increase in reflectivities within.001 of a bound, then lower actual loss. No qualifying
child means no replacement. Insert children into up to four worst current
chains, protect each for600s from replacement, and freeze only its changed
coordinate for300s. Exclude the parent slots from replacement and preserve their archives. Copy
the archived parent memory into each child, resetting changed coordinates;
pause those coordinates' updates, moments and ages during the freeze.
After300s release the child's coordinate at its exact physical value with
fresh memory for that coordinate; other moments belong to the child's actual
updates. After7800s no special protection remains; ordinary search continues
through14400s. Stop admitting diagnostic calls at1440 cumulative seconds,
including generation, evaluation, bookkeeping and constrained continuation
overhead; report an admitted call's overrun explicitly.

At most272 distinct probe points are proposed across the four episodes before
padding. Full16-chain updates continue; there is no claim that frozen degrees
of freedom reduce simulator time. Record each child, acceptance, actual
headroom, retained parent and released continuation.

**Predicted signature.** A child preserves useful feasible response despite
changing routing, then supplies a better descendant after release. Improvements
should survive matching parent retention and perturbation cost. **Falsifier:**
mostly infeasible children, immediate loss jumps above tolerance, or no
descendant contribution at four hours. Low parameter count or a pretty sparse
diagram alone is not success. **Decisive ablation:** same admitted children,
slots and cost, but no300s freeze; distinguish routing proposals from temporary
dimension restriction. Pair with N and compare retained U/S; do not choose the
baseline post hoc by topology. Repeats matter particularly on426.

## Candidate B: headroom-constrained source-power redistribution

**Hypothesis.** Common input-power scaling misses feasible redistribution among
independent sources. DRIVE accepted only two power repairs from infeasible
parents; it found no feasible-parent power improvement. Individual powers and
actual constraint surfaces supply a distinct test, not a larger squeeze grid.

**Complete recipe.** Keep the same native16 search. At1800s and every600s
through9000s, inspect the best four distinct feasible current lineage archives.
Operate only when a recorded grouped-power utilization is at least.9.
For each qualifying parent, hold all non-power coordinates fixed. In normalized
power coordinates, use actual central difference probes of radius.001, or
one-sided probes near bounds, to estimate sensitivity gradient and the Jacobian
of every normalized power constraint. Include a fresh parent evaluation.
Minimize g dot delta + .5 times squared norm(delta), using the measured
sensitivity gradient g, with linearized
c_i+J_i delta<=0, box bounds and infinity-norm trust radius.02.
Evaluate the proposed step through Objective; accept only actual feasible
strict improvement, with actual/predicted decrease ratio at least.1.
Otherwise halve the radius and allow one additional proposal; then stop.
Successful steps reset only changed power-coordinate memory. Cap cumulative
profile work at1440 scored seconds, and otherwise continue native search to
14400s. Every probe, rejected trial and duplicate parent is timed and logged.

For5–8 sources each model needs at most17 value points plus two trials.
Across13 rounds and four parents, the worst proposed count is988 before
padding. Actual A100 cost, not this count, controls admission. No custom
simulator derivatives or unlogged raw function path is needed.

**Predicted signature.** Identifiable active constraints, a useful finite
difference model, accepted redistribution that improves feasible sensitivity
without global power reduction, and descendants that improve the incumbent.
**Falsifiers:** few qualifying near-active parents, poor constraint prediction,
or negligible accepted gain. In particular, if incumbents have generous
headroom, this mechanism should lose priority. **Ablation:** identical power
model/probes with only box constraints and exact feasibility rejection; this
isolates whether headroom-aware directions justify their complexity.

## Next decision and schedule

Before either full-budget experiment, a zero-evaluation API/role check and a
charged short mechanics run must verify array alignment, model cost, original
loss logging, actual feasibility, state continuity and archive retention.
Such a run cannot eliminate a policy on early loss. Then run the full method
and its unchanged baseline with matched instrumentation on known423/426,
using at least two426 repetitions; extend to425 only under a separately fixed
schedule. This is a proposed future design, not launch authority.

Prioritize A if the goal is a genuinely different search representation;
prioritize B only after measuring near-active headroom. Avoid combining them
in the first experiment. Preserve P423 and donor723 histories as research
examples, but do not embed their IDs as a hardcoded solution to unseen cases.
Any learned motif/action library must use public donor data, task-disjoint
validation and genuine continuation outcomes. Final ranking remains the
14,400-second feasible score, not simplicity, model fit or local acceptance.

Review completed **08:32:30 UTC / 10:32:30 Berlin**, **12 minutes 8 seconds**
after the recorded start, with active local raw analysis, API inspection,
primary full-text reading and report writing. No idle delay was used to meet
the requested minimum. The report is 272 lines.
