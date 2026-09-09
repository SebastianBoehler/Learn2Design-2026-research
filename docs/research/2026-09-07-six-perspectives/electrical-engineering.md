# Electrical engineering: optical constraints, conditioning and useful proposals

Research-only review, 7 September 2026. Canonical checkout read without mutation:
`/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026` (C below).
Installed source root V is `C/.venv/lib/python3.12/site-packages`.
No new Objective evaluation, cloud inspection, training or job launch occurred.
Evidence was checked against the canonical authority files and the September 7
synthesis, geometry, domain-transfer and telemetry notes; claims below distinguish
source deductions, literature results and untested interventions.

## Engineering conclusion and evidence ledger

The best supported submission-facing mechanism is the complete donor-screened,
multi-start, locally refined rank-4 recipe. Current completed development results
support that package, not an attribution to parallelism, Adam or any physical
prior. Preserve exact feasibility acceptance and enough late refinement. The next
engineering contribution is to measure **which constraint or coordinate impedes
productive updates**, before changing the representation or constraint handling.

| Claim | Evidence and confidence | Consequence |
|---|---|---|
| Rank-4 beats control on completed 377–380 | Canonical STATUS, completed raw identities bound in EXP096/097 comparator manifests; package-level development evidence | Strong reference, no hidden-topology/top-three inference |
| Coordinates enforce component bounds but not circuit-power limits | Executed source: V/dfbench/problems/uifo/uifo_problem.py:365–405; base_problem.py:185–201 | A bounded neural decoder cannot certify power feasibility |
| True constraint derivatives are publicly obtainable in principle | V/dfbench/core/objective.py:569–587,867–875 | Research does not require private simulator access; cost and logging still matter |
| Retained traces cannot identify the active physical bottleneck | C/docs/research/2026-09-07-telemetry-limits.md:8–12,60–76 | No evidence yet that feasible-corridor following is the missing mechanism |
| Rank-4 screen diversity has a dimensional weighting mismatch | Exact reference: C/run_data/exp092/reference/rank4_compatible.py:919–943 | A clean ablation exists; mathematical neatness is not a performance result |

Latest **locally recorded** status inspected: 381 rank-4 complete but its matched
control unfinished; 382 incomplete; EXP096/097 queued. No live status was sought.
PAPER.md explicitly has an older EXP076R narrative cutoff; it does not override
STATUS.md. Submission 48's manifest remains the archive20/archive60 artifact.

## What the implemented optical problem actually constrains

The variables are reflectivity, tuning, squeezing dB/angle, laser power, mass and
length. Bounds include laser power 0–200 W, mass 0.01–200 kg, length 0.1–4000 m,
tuning/angle −360–360 degrees and squeezing 0–10 dB. Reflectivity bounds are moved
inward by 1e-12 to avoid NaN gradients; spatial parameters can couple several
component/property pairs. Therefore a property-only donor match can preserve a
numeric range while moving to a different optical role. Public
`optimization_pairs` must retain coupled entries rather than flattening them
into independently movable lengths. [UIFO source](/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.venv/lib/python3.12/site-packages/dfbench/problems/uifo/uifo_problem.py:365)
(365–405); V/dfbench/problems/base_problem.py:247–266.

The three modeled noise contributions are quantum, amplitude and frequency noise.
Power feasibility is checked from the carrier solution, with hard-side 3.5 MW,
soft-side 2 kW and detector 10 mW thresholds. These names are **not fixed physical
port labels**: for mirrors and beamsplitters the larger side maximum becomes
hard-side power and the opposite side maximum becomes soft-side power. Isolators
are appended to the soft group. Dominance switches and port maxima introduce
nonsmooth surfaces even though the underlying carrier solve is differentiable.
Sources: V/differometor/components.py:83–90; utils.py:126–210;
V/dfbench/problems/uifo/uifo_problem.py:434–468.

For group g and entry j define dimensionless signed margin
`m[g,j] = 1 - P[g,j]/threshold[g]`; positive is feasible, zero is the boundary.
This is a normalized power margin, not Euclidean distance to the feasible set.
Save the minimum, its group/index, and the three group minima. Do not substitute
`aux['violations']`: the default contribution is `p/(1+p)`,
`p=max(P/T-1,0)`, so it is identically zero throughout the feasible interior.
For P/T=r>1 its derivative with respect to r is 1/r²: severe violations become
weakly distinguished and weakly penalized in the gradient. This follows from
V/dfbench/problems/base_problem.py:26–32,154–160,185–201. The feasibility boolean
uses exact power comparisons independently of the chosen penalty function.

There is also a serialization trap: `violations` concatenates hard, detector,
soft, while rank-4's raw-power fingerprint traverses hard, soft, detector.
Never zip these arrays without an explicit layout map. Rank-4's fingerprint uses
asinh powers and violations and then standardizes shortlist columns; describing
it as a sensitivity-spectrum fingerprint is wrong. It is not the effective
screening metric in the reference. Source: rank4_compatible.py:597–609,919–962.

### Exact differentiation is possible, but neither free nor a certificate

`value_and_grad_aux` differentiates the scalar loss with `has_aux=True`; the power
arrays are auxiliary values, **not their Jacobian**. After logging begins, public
`value_function_aux()` returns a JAX-compatible callable. Selecting normalized
powers from its output permits a JVP/VJP or a scalar active-constraint gradient.
The public `power_thresholds` property supplies the constants. This corrects any
blanket claim that the Objective contract makes constraint-gradient work
impossible. Source: V/dfbench/core/objective.py:569–587,631–637,867–875.

The getter is unlogged: compilation and all derivative evaluations consume the
clock; they need explicit count/time provenance. Only official logged evaluations
can supply accepted feasible incumbents. A full q-by-d Jacobian can require many
reverse sweeps or substantial batching memory; start with one scalar active
constraint or one proposed-direction JVP. A linearized feasible step can cross a
curved or switching boundary. Always evaluate the proposed point exactly.

### A new counterexample to an attractive physical shortcut

Uniformly scaling **all** coherent source amplitudes by s in a fixed linear
carrier system scales every port power by s². But balanced-homodyne boundary cells
include a fixed 10 mW local-oscillator laser marked `not_optimizable=True`.
Scaling only public laser-power coordinates therefore gives
`E(s)=E_LO+s*E_input`, so power includes an interference cross term and need not
decrease monotonically. Current grouped powers do not identify those terms.
Thus `alpha=min(threshold/current_power)` is not a general feasibility repair.
The exception must be established from topology/source ownership, not assumed.
Source: V/differometor/setups.py:939–954; simulate.py:287–298;
components.py:253–256. This is an analytic/source deduction, not a measured failure.

## Conditioning and representation: inspect the physical mechanism first

For `x=l+(u-l)*sigmoid(z)`, the chain rule multiplies a physical gradient by
`(u-l)*sigmoid(z)*(1-sigmoid(z))`. Small logit gradients near a bound can therefore
mean coordinate saturation, not a physical stationary point. Conversely, a
logit step near high reflectivity preserves relative changes in a tiny remaining
transmission, which can be useful. An unweighted logit metric and bounded-sigmoid
distance test different hypotheses; do not bundle them.

The carrier and sideband calculations solve dense linear systems in complex128;
the installed solver explicitly avoids phase extraction that can yield invalid
gradients. With `A(x)E=b(x)`,
`dE=A^-1(db-dA*E)`: near singular A, small parameter changes can strongly affect
the field and gradient. But a large loss gradient alone does not diagnose a bad
linear solve. Need directional consistency and perturbation checks; condition
numbers/residuals are not currently exposed in public aux. Do not downcast or
rewrite the solver merely because the device is a GPU. Source:
V/differometor/simulate.py:30–59,287–298; literature [2].

Naive periodic wrapping also needs a source proof for each role: tuning can enter
optomechanical coupling, path length affects sideband phase and signal response,
and source phase is relative to other coherent sources including the fixed LO.
Equal objective values at two points are not a proof of a global symmetry.

## Primary literature: what transfers, and what does not

1. **Urania, PRX 15,021012 (2025), II D–E and Appendix A2.** Read the physical
   constraints, local/global search and objective construction. Domain-informed
   starts plus local refinement transfer directly. The paper also reports narrow
   resonances exploiting sparse frequency samples, and examines robustness later.
   Its penalties, frequency grid and topology discovery differ from this
   evaluator. Keep the official 50-frequency score authoritative; a denser-grid
   assessment belongs to physical interpretation, not a changed submission score.
   [Full paper](https://journals.aps.org/prx/pdf/10.1103/PhysRevX.15.021012).
2. **Merging automatic differentiation and the adjoint method for photonic inverse
   design, §2.1–2.3, Eqs.1–2.** Read the forward/adjoint derivation and its API
   requirements. Scalar gradients avoid finite differences across every design
   coordinate. This supports exact local gradient use, but does not promise all
   constraint-output Jacobians at scalar-gradient cost. Learn2Design already has
   differentiable dense solves, so this paper is a diagnostic foundation rather
   than an unexploited replacement for a finite-difference oracle.
   [Inspected preprint v1](https://arxiv.org/html/2309.16731v1).
3. **AdjointDiffusion, §2.2, §3.1/3.4, §5 (2025).** The decoder prior is trained on
   synthetic filtered/binarized masks without simulated objective labels; exact
   adjoint gradients guide denoising. The inspected v1 explicitly still uses final
   binarization and island deletion, despite broader abstract phrasing. Trials use
   64×64 geometry, 60–140 steps, equal simulation counts and three stochastic seeds.
   This supports separating a cheap structural prior from exact physics. It does
   not certify coupled output-power constraints, establish four-hour throughput,
   or show that a neural representation improves our already bounded optical
   vector. A design-prior decoder and a power-margin predictor are different models.
   [Inspected sections](https://arxiv.org/html/2504.17077v1#S2.SS2);
   [published record](https://pubs.acs.org/doi/10.1021/acsphotonics.5c00993).
4. **SPROUT, §2.2–2.4, §3.1–3.2, Table 2 (2025 preprint).** This is direct UIFO
   evidence: topology patches predict log sensitivities and optical powers;
   Finesse verifies generated designs. But it starts with one million random
   labeled designs, adds one million per round, and compares with CPU Finesse
   finite-difference Adam. It fixes discrete choices during training and uses
   101 frequencies from 1 Hz–10 kHz. Its speedup is not a speedup over GPU
   Differometor reverse-mode gradients on unseen topologies. The public 29,650
   optimized designs are about 34 times fewer than its initial million, and have
   a different selection distribution. Learn proposal structure from the paper;
   do not import its speedup, noise schedule or feasibility claims untested.
   [Full preprint](https://arxiv.org/html/2511.19364v1#S2.SS4).

The corpus stores optimized descendants, physical vectors, powers and spectra,
not unbiased boundary samples. Parent/topology grouped splits are necessary;
near-boundary classification needs positive and negative examples plus calibrated
errors in normalized margin. Source: C/dataset/README.md:5,11–14,32–45,65–74.
Freinberger's pretrained geometry representation is therefore a credible long-term
proposal analogy; exact optical feasibility remains an additional problem.

## Retrospective and genuinely new hypotheses

**Keep:** the complete rank-4 portfolio and full four-hour causal LR/selection
comparisons. Static role-prior endpoint quality did not establish downstream
benefit (EXP062); throughput did not establish robustness (EXP075); the tested
curvature relay lost all three four-hour pairs (EXP082). These do not reject
domain-informed proposals inside the current portfolio.

**Revisit only with new measurements:** constraint-tangent or curvature work needs
repeated near-boundary loss of useful steps, reliable directional derivatives
and tolerable charged overhead. A donor prior needs better downstream feasible
endpoints under matched refinement, not better donor loss alone. Annealing,
Bayesian optimization and particle swarms receive no automatic benefit from the
word “optical”; all must repay displaced exact-gradient work before the deadline.

**New source-grounded hypotheses:** (a) active-side switches and detector margins,
especially with fixed LO interference, explain some discontinuous feasible duty
cycles; (b) saturated penalties can conceal the severity of unsuccessful donor
injections; (c) unit-weighted screen diversity may help through a reflectivity
prior rather than geometric basin coverage. None is established by current traces.
Measure group margins, feasibility crossings, gradient clipping/saturation and
lineage age before attributing plateau escape to any one cause.

## Two bounded experiments, conditional proposals only

**EE1 — remove only physical-range weighting in screen diversity.** Question:
does the accidental property weighting help the four-hour feasible result?
Reference is exact native rank4_compatible SHA256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`;
change only `M_sel=C[cand]` instead of `Cn`. Keep shortlist size 64, selected size
16, donors, RNG, beta2, LR, selections, kicks, reset semantics and evaluator fixed.
Use topology/optimizer/proposal seeds `(377,92101,92201)` and
`(379,92103,92203)`. Frozen rank-4 losses are 0.17578890302504138 and
0.42058379994689504; exact raw paths/hashes/base identities are in
C/run_data/exp096/reference-comparators.json.

Cost: 2×4h = 8 science A100-40 GPUh plus setup **only if** complete screen-input
identity can be established under the frozen generator/runtime; otherwise a new
paired comparison costs 16h and should be deferred if it threatens reserves.
One historical first-batch hash alone does not prove all 1,024 inputs match.
Telemetry: screen input hash, shortlist merits, selected indices/hash, typed
coordinate dispersion, selected-group margins, stable candidate/event IDs,
charged throughput and final accepted feasible minimum. Early 1h/2h endpoints
describe trajectories; schedules stay four hours. Proposed development gate:
mean candidate-minus-reference ≤−0.02, neither regression >+0.05, all identity/
clock gates pass. These are explicit decision thresholds, not statistical proof.
Otherwise kill this variant; success only nominates it for untouched confirmation.

**EE2 — sparse active-power projection, only after a diagnosed boundary signature.**
Defer beyond this freeze. Reuse the same two topology/optimizer/proposal seed
triples with the exact native recipe above. Record a full common three-hour
prefix checkpoint: parameters, moments/counter, RNG, donors, archives, lineage,
schedule/protection state and scored time. Run two one-hour tails per topology:
unchanged native continuation versus the following single intervention.
Every 16 native updates, at most one currently feasible position (lowest current
feasible loss) is eligible when its minimum margin is in [0,0.02]. Let r=P/T be
its maximum normalized power, n=grad(r), and d its proposed additive displacement
`X_next-X` (the native `upd` is subtracted), all in unbounded coordinates. Replace d
by `d - max(0,n·d - (1-r)/2)*n/(n·n)` when n is finite and nonzero; otherwise
record ineligibility. All other policies and moment updates are unchanged.
Record tied active maxima and make those queries ineligible; freeze exact
executed-dtype equality as the tie rule before the experiment.
This is a first-order proposal, requiring exact next-evaluation acceptance.

Cost: 2×3h prefixes + 4×1h tails = 10 science GPUh, plus estimated0.5–1 GPUh
setup/preflight. Online compilation/derivatives consume those tail clocks.
No existing trace substitutes for the missing full checkpoints.
Log active group/index, margin, n·d, projected step, feasibility outcome, raw-call
counts, derivative milliseconds, all native events and combined prefix/tail
incumbent. Require directional checks at eligible archived states;
perform these checks and custom compilation at the start of the candidate's
charged one-hour tail, preserving its original deadline. Include all check time
in the derivative-overhead gate; no physical work sits outside the4h comparison.
Predeclare tolerances appropriate to normalized coordinates and reject inconsistent
gradients instead of silently using them. Fifteen-/thirty-minute tail changes are
early diagnostics; the 3h+1h incumbent is the full-horizon endpoint.
Proposed development gate: mean endpoint delta ≤−0.02, no regression >+0.05,
derivative overhead ≤5% of tail clock, and fewer feasible-to-infeasible crossings
per eligible update. If fewer than ten eligible updates occur on either topology,
the mechanism was not tested adequately; do not promote. Do not expand thresholds
post hoc. The coupled policy effect, not global constrained convergence, is tested.

**Priority:** finish EXP095/096/097; consider at most EE1 if matching and spare
budget are credible. Preserve the September 9 18:00 CEST freeze, five untouched
four-hour pairs (40 GPUh), conditional transfer/repeat reserve (8 GPUh), and
packaging milestone. EE2 and learned representations do not consume those reserves.

Installed-source assertions above concern the files read locally, not equality
with an active allocation. Reproducibility hashes: dfbench/core/objective.py
`9e2c2bb54517f59efacf4c2a59908ffd55c7fb2e15089d53263ece796e71daa2`;
dfbench/problems/base_problem.py
`e7768eb3afd061b2684dbdb761e4211c9a9709852a54b45fff17d21a851ee95d`;
differometor/setups.py
`478b1a7391b28604c36d8245e13ffa4f6d0f6dc32eeac6c6feaf5c08aa06a76b`.
