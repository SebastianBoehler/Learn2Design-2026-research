# Flight review: constrained geometry and numerical optimization

September 23, 2026. Independent mathematical designs developed from the shared
complete-incumbent packet before considering the coordinator's proposed slate.
No scoring, simulator calls, cloud actions or submission changes were performed.
These are prospective algorithms, not implementations or convergence guarantees.

## Evidence and source checks

Read STATUS, competition contracts, submission213 manifest, research approach,
flight handoff, the complete scalar packet and its derived curve analysis.
Checked all twelve packet curves for increasing time, strictly decreasing loss,
endpoint agreement and final incumbent timestamps within14,400seconds.
This validates the packet's internal consistency, not remote raw-array replay.

- Fixed423 gains another0.071700 in the final hour; native423 gains0.010913.
  A shallow early slope does not establish a poor basin or insufficient potential.
- EXCHANGE424 gains0.068578 in its final hour but still loses to both controls.
  Late acceleration establishes neither success nor an excuse to extrapolate.
- SPG423 has only five strict incumbent improvements and stops at20.32minutes.
  Its code differentiates the penalized scalar, divides by the sigmoid Jacobian,
  projects onto a box, and applies a nonmonotone Armijo acceptance test. It does
  not construct the Jacobian of physical power constraints. Its failure therefore
  does not test the first algorithm below.
- RELAX423's feasible-evaluation fraction is0.909 versus native's0.837, yet its
  endpoint is worse. More feasible samples alone are not the optimization target.
- Neither native nor fixed is submission213. Any new slate lacking213 leaves
  an explicit comparison gap, even if native is currently the stronger anchor.

Actual source inspected: installed dfbench core/objective.py public raw getters,
space setters and bounds; problems/base_problem.py aux construction and loss;
problems/uifo/uifo_problem.py objective construction; lab/projected_search state
and solver. Source inspection is explanatory; proposals call only public Objective.

## The mathematical problem actually available

Use bounded coordinates x and normalized u=(x-l)/(h-l). Read finite bounds before
changing space mode; configure bounded mode before logging. Public optimization
pairs describe coordinates, including coupled entries which remain single variables.
Zero-width coordinates, if present, are fixed rather than divided by zero.

Let f be aux.sensitivity_loss and c concatenate P_group/threshold_group-1 in an
explicit, fixed group order. Physical feasibility is the returned is_feasible;
do not infer it from a small penalty or a model's constraint prediction.
The documented violations field contains penalty values, not signed constraints.
Its built-in order is hard/detector/soft; avoid silently mixing it with another
flattening order. Retain the returned scalar loss and genuine aux when logging.

After start_logging, value_function_aux(unbounded=False) legally gives a JAX
callable for f and c. Jacobians, finite differences and custom compilation are
charged. Before logging use only public context/configuration and supplied warmups.
Every exact proposal evaluated for these policies is logged with its actual aux;
maintain a separate feasible archive rather than trusting an infeasible best_loss.

The scalar includes an averaged log sensitivity ratio and power penalties.
There is no global quadratic model, supplied optical field operator, guaranteed
convexity, or verified globally smooth constraint manifold. At switching powers,
automatic differentiation describes a selected local branch. Ordinary constraint
qualification and Lipschitz-Hessian assumptions are hypotheses, not established facts.

The following constants are concrete prospective designs to freeze before testing.
They are not fitted conclusions. Each uses16 starts from the same frozen public
initialization pool as its matched reference and equal round-robin chain service;
all16 persist for the full horizon, without early-loss elimination or restarts.
An algorithm-specific donor initialization can be tested later as an interaction.

## A. Separate feasibility restoration from tangential improvement

Hypothesis: scalar penalty descent repeatedly crosses thin feasible regions while
a cheap, locally accurate power Jacobian would expose useful feasible directions.
Alternative explanations are poor basins, nonsmooth constraints, or derivative
acquisition consuming more time than the directions save.

At each accepted point compute g=grad_u f and J=Jacobian_u c. Let
v(c)=sum(max(c,0)). Maintain a per-chain radius Delta, initially0.02 in normalized
coordinates, bounded above by0.10. Use all rows in prediction/acceptance checks.

1. Normal step: minimize v(c+Jn)+1e-4||n||² subject to
   ||n||_infinity<=Delta/2 and 0<=u+n<=1. This convex subproblem is always feasible.
2. Tangential step: minimize g^Tt+||t||²/(2alpha), subject to the total box/trust
   bounds and c+J(n+t)<=max(c+Jn,0), elementwise. Set
   alpha=Delta/max(||g||_infinity,1e-12). t=0 is feasible. This permits reducing
   predicted violations but prevents sacrificing one linearized row for another.
3. Evaluate x(u+n+t) exactly. While the parent is infeasible, accept only if
   v decreases by at least10% of the model-predicted decrease. Once feasible,
   accept only physically feasible trials with f decrease at least0.1 times
   positive predicted decrease -g^T(n+t). Otherwise retain the parent.
4. Halve Delta after rejection; double it, up to the cap, after an accepted
   boundary-sized step whose actual/predicted improvement exceeds0.75.
   A zero prediction cannot pass the ratio test. At Delta<1e-10 mark that chain
   numerically stalled and retain its archive; its slot continues reporting this
   state rather than launching an unregistered replacement policy.

Use an explicitly converged convex solver with residual checks, not an inverse
of JJ^T. Rank deficiency is allowed; no exact tangent basis is necessary.
Nonfinite values and unconverged subproblems are recorded as implementation errors.
The normal/tangent construction can be overly conservative; it is deliberately
testable without claiming that every useful path stays feasible.

Four-hour schedule:0–15minutes initialize and compile the timed derivatives,
then execute these same updates with cap0.02;15–180minutes cap0.10;
180–240minutes cap0.02. Existing smaller radii are not enlarged at phase boundaries.
Compilation is part of these intervals; a long compile reduces search time.
Time quota is equally shared across chains, including their Jacobian/solver costs.

Cost: one primal plus objective gradient and r constraint derivative rows at each
accepted point, one exact trial per attempt, convex algebra on d+r variables.
Rejected attempts reuse the parent Jacobian. r is the actual total power-group
count, not presumed three merely because there are three dictionary keys.
Measure derivative seconds, subproblem seconds and accepted feasible displacement
per second. A Jacobian can be much more expensive than one gradient.

Signature: lower out-of-feasibility trial rate at matched displacement, accurate
linearized power predictions, nonzero accepted tangential progress near active rows.
Falsifier: shrinking radii and poor power prediction persist, or saved rejections
do not pay for Jacobians at four hours. Mechanism success without endpoint gain
would motivate cost reduction, not promotion.
Later causal contrast: replace J-guided constraints with a box-only model while
holding starts, radius rules, service time and exact logging fixed; separately
charge a dummy Jacobian in the control to distinguish geometry from cost effects.

## B. Block profiling with explicit interaction polls

Hypothesis: a few coupled parameters must move together across narrow resonance
features; local first-order steps and coordinatewise averages miss useful moves.
This is a derivative-free complete policy, not exact variable projection.
No claim is made that laser powers or the full objective are quadratic.

Partition coordinates deterministically from public optimization_pairs into
component/property blocks of at most4 coordinates. Preserve every coordinate and
the identity of coupled entries. Every fourth block visit instead takes up to2
coordinates from each of two successive blocks; cycle these pairs so cross-block
interactions receive scheduled service. Unrecognized properties remain ordinary
coordinates, not omitted variables. No private topology operator is reconstructed.

For a block of dimension k, construct a bounded local stencil of
(k+1)(k+2)/2 distinct points: center, two one-coordinate displacements per coordinate,
and one pair displacement per coordinate pair. Choose inward unequal displacements
at a boundary so interpolation does not collapse. Fit full local quadratic models
of f and every c row. Require scaled design condition number<=1e8; rebuild geometry
at half radius if it fails. Singular models are not silently regularized as evidence.

Generate64 fixed-seed Sobol candidates in the local block box. Evaluate model
predictions, ranking by (predicted violation, predicted f). Exactly evaluate the
four highest-ranked distinct candidates plus the two stencil poll directions with
lowest previously measured feasible loss (or violation while infeasible).
Reuse their real recorded evaluations when unchanged; never relabel model scores
as Objective observations. Accept the best physically feasible improvement; while
the parent is infeasible accept the lowest strictly improved actual violation.
Retain every true feasible improvement in the global archive.

Double the block radius after success up to0.15; halve it after failure down to
1e-8. After a full unsuccessful sweep, rotate the cross-block pairing once; this
is a scheduled search step, not a best-chain clone. At radius floor continue
other blocks; a fully stationary population is reported without invented progress.

Four-hour schedule:0–20minutes build/evaluate initial block stencils, initial
radius0.05;20–180minutes cycle all blocks with the interaction rule;
180–240minutes cap radii at0.02 and continue the same cycles. No chain selection
is based on20-minute losses. Every chain receives an equal wall-clock quota.

Cost: at most15 stencil evaluations for k=4 plus4 new candidate evaluations per
visit; two poll checks reuse existing stencil evaluations. All are batchable value
calls, with no objective gradients. Dense fits are tiny but exact-call volume can
lose badly to the available gradient evaluator. Stencil reuse must match the full
unchanged outside-block parent, not just selected coordinates.

Signature: multi-coordinate block moves improve where single-coordinate polls do
not; models predict held-out local ordering and interaction polls contribute new
incumbents. Falsifier: outside-block coupling invalidates local models faster than
their cost is recovered, or the full-budget endpoint loses despite successful fits.
Later ablations: matched random coordinate blocks versus public-context blocks;
full quadratic versus diagonal models at equal exact-evaluation budget; remove
interaction polls at equal total time. These separate semantics, curvature and cost.

## C. Signed reduced-curvature trust search

Hypothesis: useful low-curvature/negative-curvature directions are poorly represented
by diagonal scaling and positive-definite quasi-Newton updates. Existing QN loss
does not settle this: a signed curvature model proposes different directions.

Use bounded normalized coordinates and the unchanged returned scalar objective L.
At each parent form an orthonormal basis Q of at most6 columns: negative gradient,
last accepted displacement, and seeded random columns completing the basis.
Zero/dependent columns are replaced by seeded independent columns, with the count
capped by d. Estimate H_Q from central differences of public exact gradients,
projecting into Q and symmetrizing. Set differencing distance
min(1e-3,Delta/4); shorten symmetric stencils to remain within the box.
At a boundary use one-sided differences and record their lower accuracy.

Solve min_z (Q^Tg)^Tz+0.5z^TH_Qz subject to ||z||_2<=Delta and 0<=u+Qz<=1.
Use the actual signed eigenvalues; do not clip negative curvature to positive.
Also exactly test both signs of a lowest-eigenvalue boundary direction and the
bounded Cauchy direction. Accept the trial with greatest positive actual scalar
decrease whose actual/model ratio>=0.1. The feasible archive still determines score.
Reject nonfinite trials, halve radius after no acceptance, double after ratio>0.75
on a boundary step, with initial radius0.02 and maximum0.10.

Four-hour schedule:0–20minutes construct bases and perform small-radius steps;
20–180minutes full cap0.10;180–240minutes cap0.02. Rebuild Q and curvature every
accepted step; rejected steps reuse them, testing smaller-radius solutions.
All16 chains retain equal service. Infeasible scalar descent is permitted but is
never credited as a feasible improvement. Delta<1e-10 records a stalled chain.

Cost: up to12 additional gradient evaluations per accepted model, plus trial values
and a6-dimensional constrained quadratic solve. This is a costly hypothesis;
parallel evaluation does not make the derivatives free. No full Hessian is needed.
Signature: repeatable negative directional second differences predict accepted
escapes and later feasible gains. Falsifier: signs change under halved differencing
distance, predicted decreases fail, or acquisition displaces too much refinement.
Later ablation: identical Q/stencils with H_Q replaced by its positive-spectrum
version; a second matched control randomizes Q while preserving derivative cost.

## Evaluation, learning, and the practical flight slate

Compare complete14,400-second policies against native, fixed+Adam and submission213,
using matched base hashes, topology/optimizer seeds, legal initialization and
runtime.423/424 are development anchors; freeze untouched topology groups before
selection. Replication is essential for small differences. Report paired absolute
deltas, worst harm and every case, not percentages across zero or pooled step counts.

Meta-learning opportunities: predict block membership or proposal radii from public
context; predict useful Jacobian-row subsets with exact all-row acceptance checks;
learn distributions of promising subspaces from gradients. Validate on disjoint
topology/equivalence groups and measure downstream four-hour value including
inference cost. Existing endpoint donor rows cannot identify action/continuation
effects; those require new randomized matched intervention records.

Coordinator's later slate is DE recombination+relaxation, reflectivity COUPLING
continuation, and JOINT donor prior+protected refinement. Deferring A–C is reasonable
for this flight: none has a verified runtime gate and rushing bespoke derivative
or constrained solvers would obscure the scientific result. Preserve them as
untested full-budget ideas rather than claiming the overnight batch rejected them.

These three planned policies test different hypotheses only if their contracts
make the distinction explicit. DE must test coordinated population displacement;
COUPLING must restrict only the algorithm's legal proposals, never edit the supplied
topology/physical bounds, and eventually release its full search range; JOINT must
sample whole compatible donor configurations, not coordinatewise means, and account
for proposal survival time. A continuation-induced coordinate change must preserve
the actual physical point or explicitly record its intervention; old optimizer
moments do not automatically transform correctly. Include current-submission and
strong controls rather than spending every available slot on novelty.

## Literature access and precise limits

Requested Byrd/Gould/Nocedal/Waltz2004 through the coordinator early. A public
[author manuscript, revised May2003](https://optimization-online.org/wp-content/uploads/2002/11/564.pdf)
was subsequently found and its sections1–5 read through the web tool before the
coordinator reiterated central-only retrieval. No further independent retrieval.
The manuscript separates active-set identification from quadratic steps, handles
inconsistent linearizations with slacks, and assumes twice differentiable functions.
It uses a merit function, not the exact acceptance policy proposed here. It supports
the design questions, not a theorem for A or evidence of performance on UIFO.

The [Carmon et al.2017 primary proceedings page](https://proceedings.mlr.press/v70/carmon17a.html)
was checked at abstract level only. Its negative-curvature motivation assumes
smooth nonconvex objectives; no complexity result is imported to our constrained,
branch-switching, wall-clock setting. Conn/Scheinberg/Vicente's interpolation book
was requested but not retrieved; no claim of reading its methods is made.
