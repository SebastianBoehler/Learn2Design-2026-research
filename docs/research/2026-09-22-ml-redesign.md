# ML/optimization review: redesign around basin utility

September 22, 2026. Independent ML researcher perspective, prepared for the
user-authorized comparison of two algorithms on two existing-control topologies.
This document proposes algorithms; it does not freeze source or dispatch jobs.

## Recommendation

Compare two coherent architectures: **batched quasi-Newton search from the
start** and **a persistent portfolio with locally refined scout admission**.
The second has the stronger direct motivation from our present evidence. The
first deliberately tests whether a different local solver geometry is useful.
Do not interpret either as a claim that Adam has reached a ceiling. Attribution
at this stage is to the complete architecture; component ablations come after a
useful full-horizon result.

Use the same development cases **423 and 424** for both methods. Native losses
are 0.3566827047954641 and 0.15167487074229605. Their fixed-proposal counterparts
are -0.2065099613081312 and 0.18724516197452132. This deliberately includes the
large fixed win and its harm case. It is a diagnostic contrast selected with
knowledge of previous outcomes, not an estimate on an untouched population.
Reusing their fully validated native controls saves eight GPU-hours. Bind each
new run to the native Objective/base, optimizer seed, initial pool, source,
scored budget and accelerator class; record cross-allocation runtime differences.

## What the experiment history changes

The complete normalized catalog was reviewed, including negative and unrun
branches. The following results constrain today's design most directly:

- CMA415 had a better best raw proposal (1.013607 versus fixed 1.813267), yet
  a worse final loss (0.416202 versus 0.263525). Raw objective quality is not
  downstream utility after refinement. CMA/DE failure does not reject all
  population methods; their tested proposal stage is a particular allocation.
- Fixed423 lost at one hour and won strongly at four hours. Fixed424 recovered
  substantially late but still lost. Current merit and early improvement rate
  are unreliable universal pruning rules.
- EXP097/098 forecast selection, EXP090 adaptive allocation, and the stalled
  chain study did not establish a generally beneficial learned/adaptive selector.
- EXP056–062 static role/graph initializers failed downstream or representation
  tests. EXP099 physical-feature surrogate was negative. A renamed neural
  architecture is not sufficient justification to repeat those experiments.
- EXP082's archive-to-curvature relay lost all three full comparisons, mean
  candidate-minus-control +0.482575. That was a serial SciPy BFGS phase beginning
  at 70% of the clock and returning to Adam. Today's quasi-Newton proposal must
  be different in mechanism: parallel populations from the outset, bounded
  steps, and bounded parallel line search. A late serial polish is low priority.
- EXP075 and EXP122 expose repeat sensitivity. Reused controls are useful;
  they do not remove numerical or scheduling variability.

Evidence: `research_artifact/catalog/experiments.json`,
`research_artifact/evidence/reports/exp082_terminal_2026-09-06.md`,
`docs/agents/research-approach.md`, and
`docs/research/2026-09-22-overnight-first-results.md`.

## Architecture A: batched quasi-Newton population

Hypothesis: useful basins are already present among native starts, but diagonal
first-order movement explores their local geometry inefficiently. An explicit
curvature approximation and accepted descent steps can buy more useful progress
per second. This is a hypothesis, not an inference established by the data.

Implement sixteen independent L-BFGS chains, initialized from the exact native
screen/selected-start procedure. Preserve the native objective and penalty
semantics; do not change feasibility or silently optimize a different merit.
Use public `vmap_value_and_grad_aux` and `vmap_value_aux`; all candidate and
line-search calls are logged and charged. Use the documented public space mode
and bounds, with gradients transformed consistently into the chosen coordinates.

Proposed constants to freeze before outcomes: history length 8; a four-candidate
line grid {1, 1/2, 1/4, 1/8}; maximum proposed displacement 0.25 in normalized
bounded coordinates; Armijo coefficient 1e-4; relative curvature acceptance
`s dot y > 1e-10 * norm(s) * norm(y)`. Construct projected directions before
checking descent. Only store pairs from actually accepted steps. Reject a
non-descent or nonfinite direction explicitly, clear that chain's history, and
use the defined negative-gradient direction as part of the algorithm. A failed
line grid retains the evaluated current point; it must not take an untested
step. Clear history when a chain is reseeded.

This is a bounded L-BFGS heuristic, not a claim to implement the full L-BFGS-B
active-set algorithm or to satisfy a strong-Wolfe convergence theorem. The
memory and direction mechanism needs replay tests. Keep native donor restart
opportunities at frozen clock boundaries to avoid turning the entire run into
sixteen immutable local solves; the integration owner must freeze those exact
boundaries before dispatch. No model fitting or online hyperparameter search.

The practical pattern is supported by the primary
[cuRobo report](https://curobo.org/reports/curobo_report.pdf) and
[NVIDIA solver documentation](https://github.com/NVlabs/curobo/blob/main/docs/concepts/optimization_solver.rst):
parallel L-BFGS and parallel line search can exploit batched GPU evaluation.
Their robotics speedups are not transferable performance predictions for this
simulator. Extra objective evaluations, gradient calls and compilation must be
included in this comparison; GPU parallelism is not free evaluation cost.

## Architecture B: persistent refined-basin portfolio

Hypothesis: recurrent exploration should be judged after a meaningful local
refinement tranche, while preserving long-lived exploitation. This changes the
allocation and acceptance unit from raw points to partially optimized lineages.
It is a finite-budget memetic search, not a trained value predictor.

A concrete conservative implementation uses sixteen slots and the same native
initial screen. Eight exploitation slots keep continuous optimizer state; eight
scout slots receive a guaranteed sixty-minute local refinement lifetime. At
60 and 120 scored minutes, compare each scout's best physically feasible loss
against exploitation archives. Admit up to four strictly better scouts into the
worst exploitation slots, preserving their complete local state. Unchanged
exploitation slots retain parameters, moments and correction age exactly.

Replace the scout slots at these two boundaries using a frozen 50/50 mix:
four fresh mapped-donor proposals and four independent perturbations around
uniformly drawn feasible archive members. Use the existing fixed-proposal
coordinate convention and radius unchanged, rather than inventing a new
physical metric. If no feasible archive exists, the specified four archive
proposals are not available: record the condition and use the preregistered
initial donor pool as the explicit defined proposal source. This branch must
be frozen, tested and reported, not silently improvised during a run.

At 180 minutes, permit admission but create no new scouts; continue the sixteen
surviving chains for the final hour. The best-ever feasible archive is append-only
and independent of active-slot replacement. Rank feasible archive values for
admission, not infeasible penalized merit, recent slope, or a surrogate estimate.
Tie ordering is deterministic. This proposal uses the established Adam local
kernel to isolate the *complete search architecture* from the local-solver
hypothesis in Architecture A; it is not another learning-rate adjustment.

Sixty minutes still censors possible very late payoff. Protected exploitation
slots and the final uninterrupted hour mitigate that risk; they do not eliminate
it. A failed result should not immediately trigger shorter scout lifetimes or
increasing replacement fractions. First inspect which lineages supplied the
best feasible points and how much exploitation time the new allocation displaced.

The underlying principle is the local-minimization transformation studied by
[Doye and Wales](https://arxiv.org/abs/cond-mat/9709019): transitions can be judged
on locally relaxed structures rather than raw displaced configurations. Our
finite refinement tranches do not prove actual basin membership, and physical
response similarity is only a proxy. The new algorithm is inspired by that
principle; it is not an implementation of their equilibrium sampler.

## Meta-learning target and data boundary

The eventual learning target should be the distribution of **best feasible gain
per additional wall-clock tranche**, conditioned on public topology context,
lineage state and remaining budget. Learn the downstream effect of proposing,
continuing, refining, or replacing, not only the raw loss of a candidate. Record
state/action/cost/outcome tuples now, with lineage, incumbent and local optimizer
state. Today's four arms can create observations but not causal counterfactual
labels for actions they did not take.

A learned proposal distribution can be multimodal and component-conditioned;
a small conditional density model is a reasonable first baseline before diffusion.
A trained allocator needs controlled action comparisons. The endpoint corpus has
29,650 rows but only 12,437 exact topology strings, with strongly uneven coverage;
it does not contain complete continuation alternatives. Group by topology and
parent lineage, audit canonical equivalence, and exclude evaluation cases from
fitting. Static endpoint regression accuracy is not evidence of search value.

[Andrychowicz et al.](https://papers.neurips.cc/paper/6461-learning-to-learn-by-gradient-descent-by-gradient-descent.pdf)
show learning an optimizer from a task distribution. That motivates the outer
learning problem; it does not establish that their learned update rule transfers
to UIFO or that our current experiments constitute meta-training. Current
proposals are hand-designed policies informed by experiments, with no trained
controller. Source-data audit:
`docs/research/2026-09-21-learning-data-readiness.md`.

## Readouts, decisions and minimum implementation tests

Freeze both algorithms and both cases before any candidate result is seen. Run
all four full four-hour arms unless an implementation/runtime failure invalidates
one; do not early-stop a scientific arm because its one-hour curve looks weak.
Report each candidate-minus-native and candidate-minus-fixed difference at
0.5/1/2/3/4 hours, plus equal-case mean and worst harm. As a proposed development
criterion, mean improvement of at least 0.01 with no harm above 0.02 merits a
broader independent panel; a failed criterion is retained, never rewritten.
This gate is a practical screening rule, not statistical significance or a rank
forecast. Neither algorithm has an automatic promotion or expansion entitlement.

Before launching: verify the real native screen return contract; zero pre-clock
evaluations; exact source/base/initial identity; finite feasible archive only;
no unlogged candidate acceptance; replay L-BFGS direction/history/line-search
selection; bounded-memory and line-search microbatch behavior; exact survivor
state preservation; deterministic scout ancestry/admission; and full deadline
stopping. Save all proposals, gradients needed for replay, accepted steps,
lineage transitions, feasibility flags, curves and source hashes. Measure useful
improvement per second as well as gradient calls and GPU utilization. A busy GPU
or more evaluations is a mechanism measurement, not the scientific endpoint.
