# Physics review after authenticated full-text reading

September 23, 2026, Shanghai. Independent research; no Objective evaluation,
cloud inspection, run launch or new overnight result. Read current STATUS,
contracts, research guide, contract design-space audit and preceding physics
review. Existing campaign outcomes retain their original evidence horizons.

## What the full texts change

The strongest useful transfer is **observable-specific control**, not importing
a scattering-matrix eigensolver into a scalar-objective API. This strengthens
the case for signed power geometry and suggests a small, physically structured
source-amplitude subproblem. It does not establish that either beats an ordinary
optimizer over four hours. Joint graph-conditioned proposals remain promising;
the papers do not supply pretrained weights or evidence of transfer to our cases.

The previous review favored coherent joint proposals and explicit constraints.
The substantive additions here are the exact operator assumptions, the distinction
between physical port powers and public grouped powers, and an implementable
amplitude-block policy whose approximation can be directly falsified.

## Sources and access depth

1. [Cao, Mosk and Rotter, 2022](https://www.nature.com/articles/s41567-022-01677-x),
   *Shaping the propagation of light in complex media*. Authenticated full HTML
   body read: transport, broadband transport, absorption, multimode fibres,
   Wigner–Smith/generalized operators, Fisher information and outlook.
2. [Klimesch et al., 2026](https://www.nature.com/articles/s41586-026-10898-6),
   *Designing physics experiments with artificial intelligence*. Authenticated
   full main body including Box 1; search spaces, simulators/surrogates,
   objectives, continuous/discrete/hybrid exploration and simplification.
3. [Bouchet, Rotter and Mosk, 2021](https://arxiv.org/html/2002.10388v3),
   *Maximum information states for coherent scattering measurements*, cited by
   Cao. Read full main article, equations 1–2 and its assumptions and experiments;
   supplementary derivations were not independently checked in full.

Local authenticated bodies and access provenance are retained under
`run_data/literature-access-20260923/`, including `access.json`. Some HTML
equations are imperfectly rendered; the Fisher formula below was cross-checked
against the primary article. No paywall-limited abstract is treated as full text.

## Operator control: the part that transfers and the part that does not

For a fixed linear medium, outgoing complex fields obey `e_out = S e_in`.
Cao's transmission channels diagonalize `T†T`. A common incident field optimized
over a frequency band instead involves a weighted integral of `T(ω)†T(ω)`.
These optimize transmitted energy with specified incident-field control, not
our frequency-averaged log sensitivity with power constraints.

Bouchet's equations give `Iθ = 4 e_in† Fθ e_in`, with
`Fθ = (∂θS)†(∂θS)`, for coherent illumination, independent quantum fluctuations
and appropriate homodyne phases. The optimum depends on the observed modes and
target parameter. Their generalized Wigner–Smith connection additionally uses
unitarity. Our squeezed, optomechanical system includes other noise contributions;
those assumptions cannot simply be imported. Neither a design-gradient outer
product nor a power-Jacobian Gram matrix is automatically this Fisher operator.

The public Objective does not expose a complex field transfer matrix, separate
quantum covariance or arbitrary incident phase controls. Operator reconstruction
would require a distinct, justified identification procedure; the papers do not
make it free. Public scalar/aux differentiation is available, but it is a
different observable and its cost must be measured.

The transferable principle is to optimize the response relevant to the actual
measurement while controlling undesirable responses. Maximizing internal power
can increase constraint violations or back-action. Detector position and role
therefore matter to a learned graph prior; a topology-size embedding alone
omits physically relevant context.

Klimesch's Box 1 explicitly presents Adam and sigmoid coordinates as an example,
and anticipates better competition algorithms. Its component deletion is not an
online option for our fixed supplied Objective. In particular, optical loss
cannot generally be eliminated just by continuously tuning a component toward
an extreme. A near-bound parameter value is not proof of component removal.

## Policy A: objective descent with signed power geometry

**Hypothesis.** Some useful directions improve sensitivity while approximately
preserving nearly saturated powers; a scalar penalty discards this distinction.
This is a refined version of the earlier constraint proposal, not a new family
invented by these papers. We have not established boundary-limited trajectories.

Use physical bounded parameters or another verified coordinate chart. Define
`f(x) = aux.sensitivity_loss`, `c_i(x) = P_i(x)/threshold_i - 1`, and
`J_A = ∂c_A/∂x` for a changing set of near-active constraints. Signed margins,
not rectified violations, retain information on the feasible side. Propose

`min_d gᵀd + 0.5 dᵀH d`

subject to `c_A + J_A d <= -margin`, physical bounds and a trust radius.
Here `g = ∇f` and `H` is a positive regularized local metric. If that subproblem
is inconsistent, a restoration step minimizes modeled violation. Exact public
evaluations decide acceptance; the linear model never certifies feasibility.
Keep a feasible archive and several independent starts; allocate the entire
remaining budget between continued refinement and new starts by a fixed policy.
No particular base optimizer, chain count or batch shape is a requirement.

**Lawful implementation.** After `start_logging()`, obtain
`objective.value_function_aux(...)`; differentiate only its floating sensitivity
and power leaves with JAX. Read thresholds from `objective.power_thresholds`.
This constructs derivatives from the public differentiable callable; the normal
`value_and_grad_aux` does not itself return a power Jacobian. Compilation and
derivative work consume scored time. Log real results through public methods;
only actual feasible evaluations enter the endpoint archive.

**Cost.** If there are `k` active powers and `d` coordinates, dense reverse-mode
rows can cost on the order of `k` reverse passes and `O(kd)` storage. A restricted
direction basis can use forward products instead; neither is assumed faster
without measurement. Reuse geometry until exact agreement deteriorates. A small
QP's CPU cost is likely secondary but still charged. Maxima and side-switching
can make power derivatives nonsmooth; trust steps must tolerate this explicitly.

**Causal contrast and falsifier.** Compare with the same initialization,
coordinate chart, archive and restart allocation but ordinary scalar-penalty
descent. Record derivative overhead, active-margin prediction errors, feasible
improvements and lost refinement time. If accurate geometry exists but buys no
additional feasible endpoint quality after its cost, the proposed mechanism has
failed on that panel. Short failures can diagnose mechanics, not reject the
four-hour family. Use full four-hour endpoints on multiple held-out topologies
before claiming transferable advantage.

## Policy B: alternating source-amplitude models and full-design search

**New conditional derivation.** Installed simulator source shows laser fields
proportional to `sqrt(power)` entering the carrier-system right-hand side. At
fixed geometry, component properties and source phases, write

`M e = B a + b0`, where `a_i = sqrt(P_laser,i)`.

Then an individual port power has the form
`p_j(a) = aᵀH_j a + 2 h_jᵀa + k_j`, with positive-semidefinite `H_j` for
real amplitude controls. Fixed sources contribute the affine term. This is a
conditional carrier statement, not a quadratic model of sensitivity: carrier
fields also change signal and quantum-noise couplings.

**Critical limitation found in code.** Public `power_values` expose grouped
hard/soft powers and detector powers. Hard/soft groups choose maximum ports and
the dominant/opposite side. They are consequently piecewise quadratic and can
switch branches as amplitudes change; the soft-side function need not be convex.
The API does not reveal every individual port or the selected branch identity.
A globally exact convex reduction would therefore be an overclaim.

**Complete policy.** Maintain diverse full designs and alternate unrestricted
full-coordinate refinement with short amplitude-block episodes. Select a small
block of optimizable laser powers from public roles, freeze every other variable,
and fit local quadratic models to public power outputs from real timed probes.
For two amplitudes, six independent samples identify a general quadratic;
additional held-out probes test model adequacy. Keep amplitudes nonnegative and
inside the public power bounds. Use the models to propose feasible power
redistributions, with a local sensitivity model or exact sensitivity gradient
for ranking. Verify every accepted proposal using the supplied Objective, then
resume full-design refinement. Discard a model after geometry changes, branch
errors or poor prediction; uncertain models do not decide physical feasibility.

**Cost and falsifier.** A `k`-amplitude full quadratic needs
`(k+1)(k+2)/2` independent coefficient measurements plus validation, so only small
blocks are plausible without substantial reuse. Every probe returns all grouped
powers, amortizing fit cost across constraints. Repeated topology-wide model
rebuilding can consume the entire benefit. If held-out errors remain material
even within a small amplitude region, or useful episodes rarely amortize fitting,
this implementation is not justified. This prerequisite is a mechanics finding,
not evidence against all source-power control at four hours.

**Matched contrast.** Compare the complete alternating policy with the same
starts/refiner and equally budgeted ordinary coordinate-block search, using
four-hour endpoints. A later quadratic-versus-linear power-model comparison
isolates the structural model. Do not compare against an unrelated initializer
and attribute the whole difference to physics. Public optimizer roles must
identify powers; do not invent free laser phases or optimize fixed homodyne LOs.

## Meta-learning and the next decision

Condition a joint proposal model on public component/edge roles, parameter bounds,
detector placement and source/squeezer roles. Preserve correlated cavity-length,
tuning, reflectivity and power patterns instead of independently shuffling them.
The model learns distributions of useful designs, not a universal resonance
formula or a claim that every graph motif is an independent optical cavity.

For A, learn when geometry acquisition repays its cost and which constraints
predict failed steps. For B, learn source-block selection and model-validity
radius from prediction errors and subsequent exact improvements. Train these
decisions against improvement after a specified adaptation budget, with censored
trajectories marked as such; endpoint quality and immediate loss are different
targets. Split by topology before training, then evaluate the complete policy
on held-out full-length runs. Avoid training a global surrogate on an assumed
uniform coverage of the released selected-design dataset.

The full texts justify a low-cost offline feasibility investigation of B and a
costed implementation study of A. They do not justify launching either here,
predicting a top-three rank, or treating pending overnight results as evidence.

Model inspection references: installed `differometor/components.py:232`,
`build.py:763`, `simulate.py:289`, `utils.py:126` and `utils.py:375`; inspected
read-only, never imported by a proposed competition optimizer. Public contract:
[Objective reference](https://github.com/artificial-scientist-lab/Learn2Design-2026/blob/53c672eca12dc36ef8e3ada91fed802ab4325bab/docs/dfbench/Objective-API-Reference.md),
aux callable, power thresholds and manual-logging sections. This source audit
supports the stated structural hypothesis; it is not an executed validation.
