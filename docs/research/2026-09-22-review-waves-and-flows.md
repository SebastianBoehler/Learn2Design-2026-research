# Waves, transport and inverse problems: independent review

September 22, 2026. Independent waves/transport/ML persona; no other new persona
review was read before this draft. Primary-source research began 15:06:57 UTC.
Scope: present contracts, public Objective API, September 22 evidence synthesis,
and September 13 literature/search-allocation notes. No cloud access, Objective
evaluations or implementation. This is a proposal, not experiment authorization.

## What the evidence actually asks us to explain

QN/BASIN raw closure is now complete: 352 files, 1,565,048,475 bytes, verified at
13:29:46 UTC. Pending RELAX/EXCHANGE/SPG/MATURE outcomes are excluded.
Fixed proposals plus Adam reached -0.206510 on 423 versus native +0.356683;
on 424 it reached +0.187245 versus native +0.151675. This is strong evidence
that useful initial regions and subsequent evolution matter, with heterogeneous
transfer. It is not evidence that Adam has reached a universal ceiling.
Fixed423's winning coordinate trajectory was not recorded: scalar curves do not
identify its optical configuration or physical reason for improvement.
BASIN424 led early and lost at four hours; fixed423 was behind at one hour and
won later. The immediate design problem is finite-time access to, and sustained
refinement within, useful feasible regions. A 10–45 minute screen cannot reject
a family at four hours; use short runs for mechanism, numerical and cost checks.
See [current synthesis](2026-09-22-evidence-synthesis-and-transfer.md).

## Two different meanings of flow

**Physical waves.** For coherent amplitudes,

`E = sum_m a_m exp(i phi_m)` and `P proportional to |E|^2`.

Cross terms make constructive and destructive interference essential. As a toy
linear passive single-loop model, with real amplitude return factor 0 < r < 1,

`E = E_in / (1-r exp(i phi))`,
`P proportional to [(1-r)^2 + 2r(1-cos(phi))]^-1`.

This follows from a geometric series. Near resonance, the denominator is
approximately `(1-r)^2 + r phi^2`: a narrow phase scale can appear as r approaches
one. It motivates measuring anisotropy and coupling; it does not establish that
this toy model describes an observed UIFO plateau or permits changing topology.
The wavefront-shaping review emphasizes coherence and interference beyond a
pure diffusion description. I could inspect its abstract, not the full article:
[Cao, Mosk & Rotter, Nature Physics 2022](https://www.nature.com/articles/s41567-022-01677-x).

Detector quality is also not simply maximal circulating power or transmission.
For a generic linear readout `x_noise = X + chi F`, defining cross-spectrum
`S_XF = E[X F*]`, elementary expansion gives

`S_noise = S_XX + |chi|^2 S_FF + 2 Re(chi* S_XF)`.

Imprecision, backaction and correlations can compete. This is a schematic
identity, not the challenge's full loss formula or a decomposition returned by
its API. The quantum-measurement review supports the underlying distinction;
its accessible abstract was used, not an inaccessible full-text equation:
[Danilishin & Khalili, 2012](https://arxiv.org/abs/1203.1706).

**Optimization flows.** `du/dt = -grad f(u)` evolves design parameters to reduce
a chosen potential. A particle-density transport equation describes the law of
an optimizer. Neither is the detector's optical-energy flow. Hydraulic downhill
analogies supply no physical proof of a good optical design or global convergence.

## What transfers from resonant inverse design—and what does not

[Chen, Johnson & Karalis, QNM filter inverse design](https://arxiv.org/html/2504.10219v2)
uses resonance poles, port couplings and a slowly varying background to specify
linear, approximately lossless two-port filters. Complex-frequency scattering
conditions avoid tracking poles directly. Their representation can make an
otherwise awkward spectral matching problem more tractable.

The transferable principle is to choose physically informative response
coordinates and derivatives. Their actual method requires scattering responses
at complex frequencies and associated derivatives; our documented Objective
provides none of those. We cannot implement their QNM residual solver, infer a
scattering matrix from scalar losses, or equate sensitivity optimization with
filter synthesis. Levenberg–Marquardt also needs a meaningful residual Jacobian;
renaming our scalar gradient is not sufficient.

What we do have: bounds, documented parameter roles, exact total-loss gradients,
and auxiliary sensitivity loss, penalty, feasibility, violations and powers.
The standard `value_and_grad_aux` returns aux unchanged: it does not differentiate
powers. After logging starts, the documented raw `value_function_aux` callable,
when available, can support timed autodiff of selected powers. Compilation,
JVP/VJP/Jacobian work, synchronization and evaluation recording all count.
Use the active coordinate map consistently; no simulator internals are needed.

## Policy A: power-margin geometry with persistent multistart search

This is a complete candidate policy, conditional on measured constraint geometry
being a bottleneck. It is distinct from box-only projection: it models physical
power margins. Use bounded Objective coordinates and normalize public bounds,
`u=(x-l)/(h-l)`. Zero-width bounds require removal from the movable coordinates.
For each documented power limit define `c_j(u)=P_j(u)/Pmax_j-1`.
Clipped violation penalties are not signed margins.

1. Start 16 independent chains using the matched native initialization. Twelve
   use the constrained rule below; four retain a frozen strong native noisy
   gradient recipe throughout all four hours. Maintain a feasible best archive
   per chain and globally. This explicit portfolio is part of the tested policy.
2. At each constrained step obtain total loss, gradient and aux. For violated or
   nearly active power limits, construct `J_c` through the public aux callable.
   Reuse a local Jacobian for at most eight accepted steps; refresh on active-set
   change or a failed margin prediction. Every derivative refresh is scored.
3. Solve a small regularized local quadratic subproblem on the host/device:
   `min_d g^T d + ||d||^2/(2h)` subject to
   `c_A + J_A d <= 0`, `-u <= d <= 1-u`, `||d||_inf <= radius`.
   Far-interior constraints remain checked at the exact trial. If the local
   inequalities are inconsistent, use a slack-penalized restoration subproblem;
   do not claim infeasible points or a linear model are physically feasible.
4. Evaluate the actual bounded trial. Feasible chains accept feasible descending
   trials; infeasible chains prioritize reduced normalized positive violation,
   then lower loss at equal violation. Shrink the radius after rejection or poor
   prediction; enlarge only after accepted, well-predicted improvement. Preserve
   the old chain state on rejection. Fixed trial limits prevent serial line-search
   overhead from consuming the entire batch. Retain exact attempted states.
5. Keep six constrained chains lifelong. At 60 and 120 minutes, reinitialize at
   most three other constrained chains only if stagnant for a full preceding
   30 minutes; archive incumbents. New chains keep the same solver, and no further
   resets occur after two hours. Run all surviving chains to the full endpoint.

For an equality-like active set the illustrative tangent projector is
`T = I - J_A^T (J_A J_A^T)^dagger J_A`, with `J_A T = 0`.
Our actual inequalities define a cone: inward motion remains allowed. Pinning
every near-active margin to equality would overconstrain useful movement.
Neither this projector nor first-order feasibility certifies nonlinear trials.

**Prediction:** if competitive chains are constrained near several coupled power
limits, feasible accepted displacement and useful descent per second improve;
margin prediction is accurate over the chosen trust radius. **Falsification:**
competitive chains are mostly interior, margin Jacobians are unstable, exact
trials repeatedly violate supposedly safe predictions, or derivative overhead
outweighs saved rejection. Measure those quantities, not just nominal step count.
Compare with the same 12+4 portfolio using box constraints only to isolate the
power model. Full-policy endpoint comparison additionally needs native and
fixed-proposal controls; one ablation alone cannot attribute portfolio effects.

This policy should not precede its missing diagnosis merely because “physics”
sounds appropriate. Existing scalar-only logs cannot supply unrecorded powers.
The API route needs a cost/availability probe after authorization; no hidden
callable fallback should silently change the proposed method.

## Policy B: island consensus transport with protected gradient maturation

This is the more direct transfer to our demonstrated discovery/refinement
problem. It changes the global proposal process while retaining a strong local
solver. Four independent islands of 16 bounded particles use a weighted center

`m = sum_i u_i exp[-beta(f_i-f_min)] / sum_i exp[-beta(f_i-f_min)]`,
`du_i = -lambda(u_i-m) dt + sigma diag(u_i-m) dW_i`.

These equations are inspired by [Pinnau et al.](https://arxiv.org/abs/1604.05648)
and [Carrillo et al.](https://arxiv.org/html/1909.09249v2). For a **fixed center**,
unconstrained componentwise noise gives
`d E||u-m||^2/dt = (-2lambda+sigma^2) E||u-m||^2`;
isotropic noise of magnitude `sigma||u-m||` instead contributes `d*sigma^2`.
This useful toy contrast is not a convergence theorem for our moving-center,
finite-particle, projected, nonconvex constrained implementation. Mean-field
concentration rates do not eliminate finite-particle coverage or dimension costs.

1. Initialize the 64 proposal particles independently and 16 native gradient
   refiners. Four refiners are lifelong anchors. All states use normalized public
   bounded coordinates; gradients are transformed consistently.
2. Allocate at most 25% of elapsed scored work to value-only transport, measured
   by actual synchronized time. Spend the remaining time on the 16 persistent
   refiners; compilation and diagnostics count inside these shares and the total.
3. Choose beta per island to avoid weight collapse, targeting effective sample
   size `ESS=(sum w)^2/sum(w^2)` of about half its particles. Reflect box overshoots,
   add a small independent noise floor, and retain a best archive outside the
   moving cloud. Evaluate exact feasibility/loss; box reflection does not enforce
   power feasibility. Distinct islands do not share a single barycenter.
4. Every 30 minutes nominate the best new proposal from each island. Give at most
   four nominees refiner slots, replacing only non-anchor residents aged at least
   60 minutes. Choose the worst mature residents by feasible incumbent, preserving
   their archives. Nominees receive a new local optimizer state and a full minimum
   maturation interval. The last admission is at 180 minutes; refinement continues
   to 240. Leave unused proposal time to the incumbent refiners.
5. Record ancestry, particle centers, ESS, accepted physical feasibility, nominee
   raw merit, downstream improvement and charged time. No learned allocator is
   necessary for this first complete policy.

The barycenter of two good optical parameter vectors can be a bad optical device;
interference is one reason to distrust interpolation, not proof that islands fix
it. Bounded reflection and the noise floor intentionally break the idealized SDE.
[MirrorCBO](https://arxiv.org/html/2501.12189v1) provides useful constrained-flow
ideas, but convex mirror theory does not certify our nonconvex power-feasible set.

**Prediction:** islands keep distinct proposal regions, and some transported
nominees yield better downstream feasible improvement than equally priced
independent proposals. **Falsification:** centers worsen exact merit, ESS repeatedly
collapses, particles lose diversity without useful nominees, or proposal overhead
reduces four-hour performance. The decisive contrast removes consensus attraction
while retaining matched island noise, evaluation budget and maturation policy.
That tests transport itself, rather than comparing unequal refinement time.

## What to learn across tasks

An active-subspace diagnostic is legal: `C=E_rho[g g^T]` identifies directions of
average variation under a specified sampling law. [Constantine & Gleich](https://arxiv.org/abs/1408.0545)
justify estimation under stated gradient and sampling assumptions. Correlated
optimizer trajectories from one basin are not independent global samples; a low
local eigenvalue is not evidence that a direction cannot provide basin escape.
Check basis stability across starts before using it for proposal anisotropy.

The meta-learning target should be downstream feasible improvement per charged
second, conditional on legal topology/parameter context, current margins,
trajectory age and remaining budget. For A, learn when extra constraint-geometry
work earns its cost. For B, learn nomination and continuation utility while
preserving multimodal proposals. Raw initial loss or a mean of successful designs
is an inadequate label. Collect real matched continuation/alternative-action
outcomes; split by topology and donor lineage. Existing selected endpoints do
not provide those counterfactual labels, regardless of their row count.

My priority is B as a distinct discovery mechanism, conditional on the pending
maturation/relaxation evidence; A moves first only if real power-margin diagnostics
support its premise. Neither literature guarantees hidden-topology gains, top-three
ranking, or a physical optimum. Preserve short-only families for full-budget tests
rather than retrospectively treating their early outcomes as four-hour failures.
