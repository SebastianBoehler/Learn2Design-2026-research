# Full-text mathematics review: observable geometry versus inaccessible operators

September 23, 2026, Shanghai. Independent review; no Objective evaluations,
cluster actions, implementation or experiment launch. Current STATUS is a dated
local briefing, not a live observation. No overnight outcome is inferred here.

## Access depth and what changed

Read both authenticated HTML bodies, including equations/boxes/figure captions,
from `run_data/literature-access-20260923/`; access.json records the source URLs,
extraction paths and institutional access. No claim to have checked every cited
paper or supplementary file. Read current contracts, manifest, reasoning guide,
and the previous independent mathematics review. Also inspected the installed
public Objective getter/logging implementation and API documentation.

- [Cao, Mosk, Rotter 2022](https://www.nature.com/articles/s41567-022-01677-x):
  full main text, particularly Transport, Generalized control, Wigner–Smith,
  arbitrary observables, Fisher information and Outlook.
- [Klimesch et al. 2026](https://www.nature.com/articles/s41586-026-10898-6):
  full main text, especially Box1, parameter/topology spaces, objective terms,
  differentiation, hybrid exploration and simplification.
- [Bouchet, Rotter, Mosk primary manuscript](https://arxiv.org/html/2002.10388v2):
  complete main text and Methods, detailed supplementary S1.1–S1.5 derivations.
  Remaining experimental supplements not fully audited. PDF retrieval was too
  large; accessible primary HTML supplied the equations and methods instead.
- Attempted primary variable-projection papers from author-hosted ANU/UMD pages;
  full retrieval timed out. No new convergence claim relies on those papers.

Earlier abstract-level reading supported broad hybrid-search inspiration. The full
texts now expose a sharper distinction: optimizing an input wavefront for a fixed,
measured linear operator can reduce to an eigenproblem; optimizing this detector's
parameters changes the operator itself. Those are different mathematical problems.
Box1 also explicitly describes the sigmoid, sensitivity-plus-power-penalty objective
and overcomplete interferometer construction. These motivate public constraint
geometry more directly than another generic replacement of Adam.

## What the optical operators require

For a fixed medium and input amplitude vector a, the scattering relation is b=Sa.
A quadratic output target a*Ha under a fixed input norm has a Rayleigh-quotient
solution: its largest eigenvector. This conclusion depends on the available input
controls, target and normalization. It is not a global optimum over arbitrary
mirror positions, masses, reflectivities and laser powers.

The review defines Q_alpha=-i S^{-1} partial_alpha S. For unitary S, Q is Hermitian.
The information operator is F_alpha=(partial_alpha S)* partial_alpha S, which is
positive semidefinite even without a unitary square S. Under the stronger unitary
assumption F=Q². **My algebraic clarification:** maximizing F selects the largest
absolute eigenvalue of Q, not necessarily its largest signed eigenvalue. The
correspondence does not mean maximal positive force always maximizes information.

Bouchet's explicit measurement model adds coherent-state noise, observer and
reference-field conditions; its information is 4 a*F a. The experiment measures
complex reflection matrices at perturbed target settings. Its phase-conjugation
iteration still requires access to complex outgoing fields and reciprocity; it
does not recover the operator from a scalar objective derivative. See primary
Eqs.(1–2), Methods and supplementary S1.1/S1.3/S1.5 above.

Our public sensitivity loss, powers and gradients do not provide S, partial S,
complex field phase or per-frequency residual Jacobians. A scalar pullback
`grad L = J_response^T grad_response L` is one contracted direction and generally
cannot identify J_response, let alone an optical scattering operator. Likewise,
`grad L grad L^T` is rank-one gradient geometry, not optical Fisher information.
No noise likelihood on observations has been supplied to make it a statistical
Fisher metric either. More scalar samples do not automatically remove this
identifiability problem without a valid response model and sufficient controls.

Do not infer low optimization dimension from few dominant transmission channels:
channel dimension and detector-parameter dimension are different spaces. Nor does
linear propagation in input fields imply linear dependence on optical parameters.
Optomechanical coupling and the sensitivity objective strengthen that distinction.

## Legal geometric information is richer than one scalar

The documented public `value_function_aux(unbounded=False)` is available after
`start_logging()` and returns a JAX-compatible `(loss, aux)` callable. Aux includes
sensitivity_loss, raw per-group powers and actual physical feasibility; public
power_thresholds supplies fixed normalizations. The ordinary `has_aux=True`
gradient does **not** differentiate those diagnostics. A new timed JAX transform
can explicitly differentiate selected numerical aux outputs, subject to numerical
and runtime validation. This is a legal design possibility, not a tested fast path.

Use bounded physical coordinates theta and external normalized coordinates u:
`theta=lower+(upper-lower)*u`, `u in [0,1]^d`. Differentiate this composition
directly. That avoids dividing recorded logit gradients by a rounded sigmoid
Jacobian. It also changes the geometry and access to boundaries, so compare it
explicitly rather than claiming it repairs a proven saturation defect. Public
set_space_mode(False) must occur before logging; raw evaluations log theta and
original returned loss/aux, never internal normalized coordinates as physical ones.

Nondimensional power ratios are r_i(u)=p_i(theta(u))/threshold_i. For a selected
observable vector h(u), the pullback `M=D+J_h^T W J_h` is positive definite when
D is positive definite and W is nonnegative. It measures local changes of h plus
a regularizing coordinate cost. It is deliberately a designed metric, not a
physical Fisher matrix. It can help avoid expensive power excursions, but may
also suppress the very direction needed to reach a high-sensitivity region.

## Complete prospective policy: power-aware metric population

This is a new policy hypothesis, not an instruction to launch. Keep the original
four-hour clock, same 1,024-screen initialization and 16 selected physical starts.
Use eight uninterrupted native-style anchor trajectories and eight metric chains.
Maintain separate states; archive every actually evaluated feasible point.

1. Metric chains operate in u above. Define one aggregate per nonempty power group:
   `c_g = tau*logsumexp((r_i-1)/tau)`, tau=0.01. This upper-bounds the group's
   largest relative violation, with excess at most tau*log(number of powers).
   Do not subtract log(group size): that would destroy this upper bound.
2. Internal merit `Phi = sensitivity_loss + 10*sum(max(c_g,0))` uses a fixed
   prospective weight, unrelated to the official logged objective. At c_g=0 use
   the implementation's explicitly tested zero subgradient. This internal merit
   can be conservative even for a physically feasible point; record that bias.
3. Get the sensitivity gradient and up to three rows J=grad c_g by explicit
   reverse-mode transforms of the public aux callable. Set
   `W_gg=min(1e4,1/(0.05+abs(c_g))²)`, `D=I`, and `M=D+J^T W J`.
   Solve `v=-M^{-1} grad Phi` using the small Woodbury system, not a dense inverse.
4. Per chain set displacement radius delta=0.01 initially, bounds [1e-8,0.05].
   If v is nonzero, scale it to infinity norm at most delta, then clip u+v to the
   unit box. Recompute d from the actual clipped point. Zero v makes no trial.
   No evaluation padding is added solely to fill such a missing trial.
5. Evaluate each nonzero trial once. Accept only finite trials satisfying
   `grad Phi dot d < 0` and `Phi_trial <= Phi + 1e-4*grad Phi dot d`.
   On acceptance grow delta by 1.2; otherwise shrink by 0.5, respecting bounds.
   Rejection retains u. No inner backtracking, no geometry-chain restarts and no
   swap with anchors. Recompute accepted-state derivatives on the next sweep.
6. Run this policy until the actual four-hour deadline. A partial final batch
   contributes only real completed observations. Internal acceptance cannot erase
   a feasible record. Return the original feasible archive winner, not Phi's best.

Anchor parameters can be stored in native logit coordinates, mapped externally
before the bounded Objective call, and differentiated through the same mapping.
This integration must preserve the full reference schedule/noise/state semantics;
it does not grant a second Objective or independent budget. The metric chains
are not silently switched to Adam if their derivative path fails.

**Cost and legality.** A sweep has 16 primal centers. The eight metric chains need
up to four reverse seeds each, versus one per anchor: up to40 reverse-seed paths
versus native16, plus up to8 trial values. That is not a claim of exactly2.5x GPU
time: shared forward passes, vectorization and memory alter actual cost. Custom
JIT/compilation, derivatives, synchronization, logging and solves all count. Log
all true primal center/trial results with original loss/aux through the public
manual logger. Do not label grad Phi as the original loss gradient. Store derived
Jacobians/metric diagnostics separately, with coordinate and objective labels.

**Failure mechanism and falsifier.** Validate aux derivatives against charged
finite differences, checking dimensions, normalization, finite values and signs;
this is a mechanics test, not a short-loss ranking gate. At four hours compare
feasible endpoint, mean/worst paired effect, feasible-evaluation fraction, merit
versus physical-feasibility disagreements, accepted useful displacement and time
per sweep. More feasibility with worse endpoint can mean the metric is too
conservative or simply too expensive. An equal-architecture control sets W=0 but
still computes the same derivatives, separating geometric steering from derivative
cost. A subsequent efficient W=0 control measures the real opportunity cost.

## Variable projection: an assumption to establish, not a shortcut we have

If a model were `min_{a,b} ||y-A(b)a||²`, one could eliminate linear a via a least-
squares solve and optimize b on the reduced surface. That reduction needs the
matrix/residual structure and a suitable treatment of rank, bounds and constraints.
There is no such exposed decomposition of our summed logarithmic sensitivity.
Laser input amplitude alone being linear in an underlying field equation would
not establish it for sensitivity, shot noise, optomechanics and power feasibility.

A lawful approximate alternative is block profiling: choose a public parameter
role block, perform real bounded inner optimization for a fixed number of calls,
then update the other block. Call it nested optimization, not exact variable
projection. Its falsifier is whether saved outer difficulty exceeds all inner
work at four hours. It is lower priority until a reproducible fast/slow block or
reliable low-cost inner solve is measured. Never infer separability from names.

## Transfer and the next decision

A learned D or low-rank correction can be conditioned on public parameter roles,
normalized bounds and local observable Jacobians. Enforce D's eigenvalues within
fixed positive bounds; retain online adaptation. Predict downstream feasible
improvement per second, not merely constraint prediction or a short loss prefix.
Existing endpoint donors lack the action/constraint-derivative trajectories needed
to supervise this policy directly. Noisy pooled gradient covariance is not a
universal detector metric. New derivative data have a measurable acquisition cost.

Train and choose hyperparameters on topology-disjoint development groups, including
lineage/equivalence handling. Keep423/424 as reused development anchors. If the
architecture earns a complete four-hour comparison there, test untouched topology
families and exact hardware transfer before promotion. Short10–40-minute screens
remain valid mechanics/prefix evidence but cannot reject four-hour performance.

Compared with yesterday's trust-region and smoothing suggestions, the new priority
is **observable-aware geometry with an explicit feasibility cost**, conditional on
aux derivative runtime and current campaign evidence. The full texts do not
establish that this will win, that all constraints should be enforced internally,
or that the competition objective should be replaced by Fisher information.
