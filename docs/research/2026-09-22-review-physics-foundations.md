# Physics foundations review: constrained search and joint proposal learning

Independent physics/ML review, September 22, 2026. Research began 14:53:49 UTC.
Read the current STATUS, submission/scoring contracts, submission manifest,
historical PAPER/catalog, research approach, September 22 evidence synthesis,
September 23 morning handoff and September 13 literature reviews. No Objective
evaluations, cloud inspection or new experiment results were obtained here.
RELAX, EXCHANGE, SPG and MATURE remain pending evidence for this review.

## Decision and evidence boundary

The strongest long-term physics-informed direction is learning coherent joint
design proposals, followed by exact, sustained refinement. A second credible
direction is optimizing the true power-constrained objective explicitly, but it
needs evidence that competitive chains lose useful time at power boundaries.
Neither is ready for promotion. Neither is new merely because it has a new name:
both extend ideas already deferred in the September 13 literature reviews.

The endpoint is the best physically feasible original loss before 14,400 seconds,
then the arithmetic mean over unseen topologies. A full policy includes sampling,
compilation, numerical linear algebra, logging and model inference within that
clock. Lower penalty, a faster initial descent or better predictive fit is not
the endpoint. Box feasibility is not optical feasibility.

Observed four-hour losses from the locally verified architecture closure:

| Case | Native | Fixed proposals + Adam | BASIN | QN |
|---|---:|---:|---:|---:|
| 423 | 0.356683 | -0.206510 | 0.332261 | 0.667315 |
| 424 | 0.151675 | 0.187245 | 0.160931 | 0.415228 |

The fixed-proposal result on 423 disproves an Adam-imposed nonnegative ceiling
on that instance. The harm on 424 disproves uniform benefit from that proposal
policy. QN's two full losses disfavor the executed eight-chain logit-QN policy;
they do not disprove every curvature method. BASIN's mixed endpoints do not yet
establish general benefit. Its early lead on 424 preceded replacement, so that
lead cannot establish the replacement mechanism. These are reused development
cases, not independent confirmation or a prediction of Round 3 rank.

The current source of these numbers is
[evidence synthesis](2026-09-22-evidence-synthesis-and-transfer.md) and
`run_data/architecture-search/complete-results-20260922/verification.json`.
Fixed423 lacks complete coordinate history: we cannot identify its winning
physical configuration or say which resonance it found from the scalar curve.

## Physics we can legitimately use

**Established physics.** Input-output transfer relations couple the optical
signal and quantum fluctuations. Increasing carrier power can reduce shot noise
while increasing radiation-pressure back-action; quadrature correlations and
detuning complicate that tradeoff. Filter-cavity bandwidth/detuning and squeezing
angle jointly determine frequency-dependent quadrature rotation. This supports
correlated parameter search, not “maximize power” or “maximize squeezing” rules.
[Miao et al., 2013, §§2–3](https://arxiv.org/html/1305.3957v2).

**Actual installed model.** Read-only inspection of `dfbench/problems/uifo/`
and `differometor` finds carrier/sideband linear solves, quantum covariance
propagation, radiation-pressure couplings, and separate amplitude/frequency
modulations. The sensitivity routine combines quantum, amplitude and frequency
noise in quadrature and divides by signal response. The challenge loss averages
the log10 sensitivity/reference ratio and adds squashed power penalties.
This establishes interacting response/noise physics; it does not measure a
condition number, resonant linewidth or noise decomposition for case423/424.

**Relevant primary example.** Urania found designs combining side-pumped
transducers, optomechanical amplification and filter cavities. This illustrates
why intact combinations can matter. Its topology discovery/simplification,
large CPU campaign and targeted frequency objectives differ from our fixed-graph,
four-hour differentiable search. Its use of BFGS is not evidence that our failed
QN implementation should have won.
[Krenn, Drori and Adhikari](https://arxiv.org/html/2312.04258v1).

**Do not import additional physics as an objective.** Fabrication/installation
robustness matters in real interferometers, as demonstrated by
[Richardson et al.](https://arxiv.org/abs/2201.09482), but our score does not
include their point-absorber or optical-alignment uncertainty models. Training a
robust proposal prior could be tested; silently changing the scored objective
to a robustness surrogate would answer a different question.

Other bad analogies: negative loss is not violation of a quantum limit; an
optical graph neighborhood is not necessarily an independent cavity; logit
distance is not physical response distance; every tuning is not an exact
periodic gauge. The installed surface phase contains a frequency/F0 correction.
An exact squeezer gauge alone also does not guarantee search benefit (EXP030B).
For sigmoid coordinates, dx/dz = width*s*(1-s), but Adam's scaling prevents
directly importing plain-gradient-descent conditioning formulas unchanged.

## Public interface: power Jacobians are possible, not free

Use only the supplied Objective. Public `bounds`, `optimization_pairs` and
`problem_spec` describe variables and topology; coupled entries remain one
variable. `power_thresholds` supplies physical limits. Homodyne local-oscillator
power is fixed in the scaffold, so blanket rescaling of all laser powers is not
a universal feasibility repair.

After `start_logging()`, `value_function_aux(unbounded=...)` provides a mapped
JAX-compatible callable returning `(original_loss, aux)`. Differentiating its
selected floating-point `power_values` leaves or `sensitivity_loss` with
`jax.jacrev`/JVP/VJP is a legitimate public-API construction. Standard
`value_and_grad_aux` supplies the total-loss gradient, not those Jacobians.
Exclude boolean `is_feasible` from differentiation. This is an interface/source
capability claim, not a tested memory/runtime or numerical-accuracy claim.

Custom derivative compilation is on-clock; synchronize and log real evaluated
points and original losses/aux with `log_evaluation`. Do not construct another
problem or access private simulator matrices. The public surface does not expose
the complex optical transfer matrix or individual quantum-noise spectra.
[API contract](../dfbench/Objective-API-Reference.md).

Use signed constraints c_j = P_j/Pmax_j - 1. Aux `violations` are transformed
penalties, not signed clearance. For the default penalty, p_j is zero inside
the limit and c_j/(1+c_j) outside; dp/dP = Pmax/P² outside. Its weakening far
outside and kink at the boundary are mathematical facts, not evidence that they
caused the observed four-hour losses.

## Policy A: explicit power-constraint population search

**Hypothesis.** Some useful descent directions change several optical powers
together; a local constraint model can retain sensitivity progress that scalar
penalty descent loses. This requires competitive boundary interactions, not
merely finding any feasible point.

**Complete proposed policy.** Preserve the native 1024-point screen and 16
starting chains. Operate in the same chosen coordinate chart for candidate and
control. For each chain maintain sensitivity f, all signed c, a feasible archive,
a trust radius and a local diagonal scaling estimate. Select the four largest
constraints for differentiated local models; still evaluate/check every actual
constraint at every trial. A bounded normal step reduces predicted violations;
a tangential step improves the local sensitivity model subject to that local
constraint model and trust radius. Accept by a two-dimensional f/violation
filter with sufficient progress; shrink after model failure. A small restoration
step handles infeasibility, without discarding a superior feasible archive.
Use fixed, disclosed restart rules for stagnated chains, shared with the control.
All original feasible evaluations remain eligible until the four-hour deadline.

This is a proposed approximate implementation, not a claim to reproduce a
convergent textbook SQP algorithm. The filter/normal-tangential construction is
motivated by [Fletcher et al.](https://doi.org/10.1137/S1052623499357258).
Their regularity and solver assumptions do not automatically hold here.

**Cost model.** With n variables and k selected powers, a step needs sensitivity
gradient cost G, selected-Jacobian cost J(k), one or more forward costs V, and
a small local solve. A dense k-by-n representation is inexpensive to store at
k=4, but its AD tape may not be. Reverse-mode cost is not guaranteed to equal
one ordinary gradient; changing the active set can recompile unless shapes are
fixed. Measure J(4), peak memory, compile time, accepted progress/second and
restoration time before claiming an advantage. Do not assume aux is free because
the values come from one forward pass.

**Falsifier and matched test.** First collect raw signed margins and objective
decomposition at competitive states. If there is no material boundary conflict,
deprioritize this mechanism. Then compare two full four-hour policies on 423/424
with identical starts, populations and restart rules; retain native and fixed
references. A mechanics pilot may falsify derivative correctness or feasibility
replay, but its early loss cannot reject the four-hour family. Failure is worse
full endpoint after charging derivatives, even if feasibility fraction improves.
Fresh topology-group tests are required after this development comparison.

**Learning target.** From future matched state forks, estimate which public
margin/gradient configurations predict positive *terminal* gain per charged
second from constraint-aware steps versus ordinary refinement. Current endpoint
corpus cannot supply that counterfactual. EXP031's fixed penalty homotopy differs
from this mechanism; its historical result is not a blanket constraint-method
ban, especially where an experiment's horizon was short.

## Policy B: learned joint design distribution, exact full refinement

**Hypothesis.** A transferable prior over correlated design settings can raise
the probability of entering good basins. The physical motivation is joint
power/detuning/reflectivity/length/squeezing dependence. Current data do not show
which correlations are responsible, or that learning them improves search.

**Complete proposed policy.** Train a topology-conditioned autoregressive
mixture decoder offline using variable tokens keyed by public component/property
context, including every tied-variable membership. Generate full bounded vectors
jointly rather than independent column means. A mixture supplies multimodality;
do not average incompatible operating points. No invented symmetry augmentation.
Use the frozen fixed-proposal policy as the online reference: same native screen,
same proposal count/refinement allocation and same 16-chain Adam continuation
for the remainder of the four-hour clock. Replace only half the proposal pool
with learned joint samples; keep half reference samples to preserve exploration.
Original Objective loss and exact feasibility alone determine screening/admission.
Inference, additional compile time and proposal evaluation all consume scored
time; the feasible archive covers every actual evaluation.

This is a complete mixed generative-search policy, not a claim that its decoder
alone solves the task. Keeping the known refinement engine makes the distribution
intervention interpretable without assuming small changes are the only options.
The policy can later be paired with a better engine if pending evidence supports
one; do not combine that change in its first causal comparison.

**Training and cost.** The released corpus supplies 29,650 selected endpoints,
bounded vectors, powers, 50-frequency sensitivities and ancestry. Weight topology
groups, cap dominant lineages and hold out both topology/ancestry groups. A good
likelihood or endpoint predictor is insufficient. Begin with a modest frozen
model that fits beside the simulator, not a replacement neural simulator.
Account separately for offline training/acquisition and online inference; require
full-endpoint gains after the online cost. Several days of development and new
authorized labels may be needed; no pretrained transferable model is established.

SPROUT demonstrates exact verification around a learned sensitivity/power model,
but starts with roughly a million labels and compares against CPU Finesse with
finite-difference gradients. Its speedup is not a prediction against our batched
JAX exact gradients. [Paper](https://arxiv.org/html/2511.19364v1),
[author implementation](https://github.com/artificial-scientist-lab/SPROUT).

**Falsifier and matched test.** Compare the mixed joint decoder against the
unchanged fixed-proposal policy at four hours on 423/424, then held-out topology
groups. An intact-versus-column-permuted proposal ablation must preserve marginals,
sample count and refinement budget to test joint coherence. Worse endpoint despite
better training fit rejects that executed learner. A short bad screen is only
short-horizon evidence; it does not establish a four-hour rejection.

**Learning target.** Initially learn a design distribution, honestly labelled
as such. To learn search utility, collect actual proposal/refinement trajectories
and matched continuations; predict probability and magnitude of beating the
incumbent at the remaining deadline. Train on downstream labels rather than
calling low static loss or feasibility a success label. EXP056–062 warn against
equating representation fit with utility, not against every learned proposal.

## What changed, what has not, and next decision

Compared with September13, we now have a large fixed-proposal win and harm on
matched four-hour cases, plus complete QN/BASIN traces. That motivates separating
proposal-distribution quality from local dynamics more sharply. It does not make
the missing derivative profiles, action labels or cross-topology generalization
appear. Wait for the pending long-horizon policy evidence before selecting the
next full campaign. Keep A conditional on boundary evidence; favor B as the
long-term research investment, starting with a correlation-preserving control.

Active guidance should label every historical conclusion with its horizon and
executed policy. Reopen methods excluded solely by 10–40 minute loss screens for
four-hour consideration. Preserve immutable raw history and mechanism failures;
correct the mutable inference, not the old measurements. No research argument
here authorizes a run or a submission change.
