# Kernel and systems review: a different search architecture

Date: September22,2026. Design review only; no new jobs or source changes.

## Recommendation

Test a persistent **eight-chain limited-memory quasi-Newton population** from the
start of main search, against existing native controls on423 and424. Keep the
native1024-point initial screen and its selected-start provenance. Replace the
entire Adam/main-search controller with independent curvature histories, batched
line searches, and a bounded queue of unused screened starts. This is a coherent
new search policy, not another scalar learning-rate adjustment. A second,
complementary algorithm should address proposal support or basin allocation;
choose it with the physics and machine-learning reviews.

This candidate is plausible, not predicted to win. EXP082 already rejected late
BFGS relay on all three complete comparisons. The new hypothesis is that local
curvature should direct search throughout its trajectory, across several regions,
instead of polishing a late incumbent after earlier choices have consumed most
of the budget. Success means lower complete four-hour feasible loss after paying
all trial-evaluation costs, not merely faster convergence on a synthetic function.

## What the actual implementation permits

The supplied Objective exposes `vmap_value_and_grad_aux` and `vmap_value_aux`.
The former differentiates the returned total loss, including its parameter-
dependent penalty; aux feasibility is carried separately. Use that differentiable
loss for line-search acceptance. Native's feasibility-ranking rule
`where(feasible, loss, 1000 + penalty)` is an archive ranking, not a compatible
smooth objective whose gradient is the returned gradient.

Documented `bounds`, `optimization_pairs`, `problem_spec`, space setters and
Objective-provided warmups are usable before logging. All target scoring begins
after `start_logging()`. Custom raw `value_function_aux` plus JIT is legal only
after logging, and every retained scored result must pass `log_evaluation` with
real aux. No private simulator access or simulator replacement is necessary.
For today's first comparison, public logged batch methods avoid custom-JIT
compilation and timestamp semantics becoming additional scientific variables.

Local contracts: `docs/dfbench/Objective-API-Reference.md`, `docs/submission.md`,
`docs/scoring.md`; native implementation:
`run_data/exp092/reference/rank4_compatible.py`.

## Hardware reasoning and concrete starting configuration

The simulator's forward/backward work dominates the plausible cost surface;
small optimizer matrix/vector arithmetic is not yet demonstrated to be the
bottleneck. Native performs host NumPy transfers each iteration and sequential
chunks, but removing those transfers cannot be assigned a speedup without a
synchronized profile. JAX dispatch is asynchronous: benchmark completed work
with `block_until_ready`, not Python dispatch duration. See
[JAX asynchronous dispatch](https://docs.jax.dev/en/latest/async_dispatch.html).

EXP085R measured throughput saturation near four chains on350/351: increasing
four to eight added only0.9%/0.4% total evaluations while roughly halving depth.
That was eight-minute evidence under a different portfolio, not a universal
batch optimum. Native423's retained phase log actually records gradient chunk8.
Together these justify a conservative initial population8 and gradient chunk4,
not the claim that4 is globally optimal. Value-only screening can use wider
batches because reverse-mode intermediates are absent.

Proposed frozen first configuration:

- Eight active chains; curvature memory8 pairs per chain; float64 throughout.
- Gradient batches of4, value-only line-search trial batches up to8. Warm all
  emitted shapes with public warmups; alternatively use a fixed-shape masked
  batch with explicit duplicate-evaluation accounting.
- One independent descent direction per chain from the standard L-BFGS two-loop
  recursion. Reject nonfinite or nonpositive-curvature pairs; clear history and
  use the explicitly defined steepest-descent direction when the proposed
  direction is not descent. This is algorithmic safeguarding, not hidden retry.
- Batched Armijo trials with at most6 step sizes, `1,1/2,...,1/32`, independently
  accepted per chain. A completed accepted state reuses its value; compute its
  gradient once before the next direction. Record all evaluated trial points,
  since a feasible trial may improve the official score even if not accepted.
- Keep the best feasible point globally and each chain's best feasible point.
  Screened-start queue supplies a new chain after repeated rejected line searches
  or a predeclared stagnation criterion. No resetting healthy chains simply
  because another chain is currently better. Every replacement clears only its
  own curvature history; unused starts are consumed deterministically.
- Freeze any stagnation criterion before dispatch; e.g.4 consecutive failed
  line searches triggers replacement. Avoid interpreting slow progress alone as
  failure, given the late423 improvement. Once the queue is exhausted, continue
  from retained chain incumbents under a specified policy rather than silently
  inventing new random candidates.

L-BFGS stores O(population × memory × parameters), not dense O(parameters²)
Hessians. Its extra cost is objective evaluations in line search. The official
[Optax L-BFGS documentation](https://optax.readthedocs.io/en/latest/api/generated/optax.lbfgs.html)
explicitly notes that line search spends additional evaluations to satisfy its
criterion. The [original L-BFGS method](https://users.iems.northwestern.edu/~nocedal/lbfgs.html)
is a basis, not evidence of success on these optical objectives.

## Coordinate decision

Safest first implementation retains native's tight logit mapping, making the
initial1024 pool and starts exactly comparable and leaving optimizer geometry
as the main change. It does retain saturation near parameter bounds.

An alternative is normalized bounded coordinates, `u=(x-lower)/(upper-lower)`,
with gradients transformed by the bound widths. This removes sigmoid saturation
and gives physically bounded trials, but uniform normalization does not remove
sub-wavelength sensitivity or establish a useful physical metric. If selected,
use projected displacement in the Armijo condition: `g · (u_trial-u)`, not
`alpha*g·direction` after clipping. Remove components pointing out of active
bounds. Clear curvature on material active-set changes and test boundary optima.
Call this projected limited-memory quasi-Newton, not L-BFGS-B: it is not the
complete generalized-Cauchy/subspace algorithm of L-BFGS-B. The physics review
should decide whether the changed metric is worth the extra first-run risk.

## Evidence interpretation and controls

423 and424 are the most useful development contrast available now: native
endpoints0.3566827048 and0.1516748707, versus fixed-proposal endpoints
-0.2065099613 and0.1872451620. Fixed proposals clearly do not improve every case.
A large423 win does show that keeping Adam does not impose a nonnegative floor.
It does not prove which proposal produced the winning basin.

Use BOTH cases for BOTH new algorithms, with native base identity, topology,
optimizer seeds, proposal seeds, initial screen, runtime class and logging
semantics checked. Report algorithm-native and algorithm-algorithm differences.
The latter becomes directly paired across the same two development cases;
historical native differences still have cross-allocation/runtime variability.
These are deliberately reused, outcome-known cases, useful for diagnosis and
cheap comparisons but insufficient for a hidden-panel rank/generalization claim.

CMA lost its aggregate gates on415/416; DE lost on420. Those results weaken the
case for another expensive blind proposal stage. The late423 fixed-proposal win
supports retaining long-horizon coverage rather than spending all compute on
short prefix selection. EXP082 and earlier projection/curvature failures must be
named in the new protocol; do not present quasi-Newton as previously untested in
all forms.

## Implementation, checks and retained evidence

Keep components small: pure direction/history state, batched line-search
controller, public-Objective adapter, screened-start queue, recorder/validator.
Reuse validated packaging/dispatch machinery; no alterations to frozen campaigns.

Before the real four-hour runs, test independent-chain two-loop recursion against
an explicit dense inverse-BFGS calculation on small quadratics; descent and
curvature safeguards; slot-local reset; masked line-search acceptance and exact
rejected trial logging; budget stop before/after every completed batch; and a
bounded quadratic with its optimum on a boundary if projection is chosen.
Test nonfinite objectives without accepting NaN states. A real allowed short
mechanism check must verify runtime/API/aux and finite accepted steps; it cannot
establish an endpoint advantage. No undeclared extra scored campaign is implied.

Retain full curves, starts, all trial losses/feasibility, accepted positions,
curvature admission/reset counts, accepted step sizes, failed-search counts,
replacement provenance and per-operation elapsed times. Distinguish evaluations
per second from accepted improvements per second. If evaluations increase but
endpoints worsen, hardware utilization alone did not solve the relevant problem.

A learned follow-on could choose continuation versus queued restart from these
complete states, but observations alone are not causal action labels. Keep this
first policy deterministic and collect the data needed to design a later matched
branching experiment. Avoid bolting an untrained meta-controller onto this run.

## Domain-specific systems findings and implementation decision

Targeted searches used **XLA HLO fusion and compilation boundaries**, **roofline
arithmetic intensity**, **GPU occupancy and register pressure**, **host-device
synchronization**, **batched limited-memory BFGS**, and **parallel Armijo line
search versus strong Wolfe curvature conditions**. These sharpen the questions;
they do not constitute measured hardware profiling of our simulator.

[OpenXLA's GPU architecture](https://openxla.org/xla/gpu_architecture) explains
fusion's role in reducing intermediate memory traffic. A fused loop is useful
only across its actual compilation boundaries; Python public-Objective calls
remain separate boundaries. Large fusion is not automatically a gain: live
intermediates can increase register pressure and reduce occupancy. NVIDIA's
[CUDA best-practices guide](https://docs.nvidia.com/cuda/archive/12.8.0/cuda-c-best-practices-guide/)
discusses both host/device transfer costs and resource-limited occupancy. A
roofline diagnosis would need measured FLOPs/bytes and attained bandwidth,
plus kernel timing; current retained evaluation counts cannot distinguish
bandwidth-bound simulation from register pressure or synchronization overhead.
No claim of a measured roofline bottleneck is made here.

For algorithm A, parallel Armijo backtracking spends value-only evaluations;
strong Wolfe/zoom also tests directional curvature and can require gradients
at trial points. [Optax's L-BFGS guidance](https://optax.readthedocs.io/en/latest/_collections/examples/lbfgs.html)
recommends sufficient decrease plus curvature. Our bounded Armijo search is an
explicit cost tradeoff, not equivalent to strong Wolfe: it does not guarantee
positive curvature. We therefore admit an exact-gradient curvature pair only
when `s·y > 1e-10 ||s|| ||y||`, with finite operands/results; otherwise clear
that chain's history. Persistent curvature rejection is useful negative evidence
about this choice and must be retained alongside improvement per second.

The implementation now freezes logit coordinates,8 chains, memory8, direction
infinity norm at most0.5, Armijo coefficient1e-4, **8 trials** from1 through1/128,
and restart after **3** failed searches. These supersede the preliminary6-trial/
4-failure suggestions above. Restarts take the least-used initial-screen
candidate in stable merit order, starting with unused candidates. There is no
Gaussian restart, adaptive hidden controller, or speculative fused evaluator.
Accepted-point gradients are evaluated exactly once after value-only line search;
all trials still pass the parent's logged public-Objective adapter.

Nine focused analytic tests pass: dense inverse-BFGS equivalence, slot-local
curvature safeguards, finite descent/direction cap, quadratic and Rosenbrock
convergence, stable restart provenance, evaluated-trial provenance and budget
exception propagation. This validates implementation mechanics, not GPU speed
or optical endpoint performance. The final utility remains the complete
four-hour best feasible loss; throughput normalized by feasible improvement is
a diagnostic rather than a substitute for that score.
