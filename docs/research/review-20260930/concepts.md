# Concepts behind the measured search problem

These are conceptual diagrams and algebra, **not new UIFO experiments or measured
response curves**. Measured figures and their raw identities are linked separately
in the [review index](README.md).

## The physical problem inside the search

```mermaid
flowchart TD
  T[Fixed public topology and parameter pairs] --> X[Search coordinates]
  X --> P[Bounded physical parameters]
  P --> F[Coherent carrier fields and sideband response]
  F --> S[Signal and strain noise across frequencies]
  F --> C[Hard, soft and detector powers]
  S --> L[Mean log strain ratio to reference]
  C --> V[Physical feasibility flag]
  L --> A[Logged value and admission time]
  V --> A
  A --> B[Best timely feasible archive]
```

The sigmoid map `p=a+(b-a)sigmoid(x)` changes parameter sensitivity by
`dp/dx=(b-a)sigmoid(x)(1-sigmoid(x))`. A small logit step has different physical
meaning for length, reflectivity, mass and phase. A coordinate-wise box radius
also permits a large dense vector: `||delta||₂` can approach `r sqrt(d)`.
The Q arrays show this issue empirically; the algebra alone does not prove a
particular rejected trial or stalled Adam trajectory.

At fixed geometry, coherent source amplitudes map linearly to carrier fields,
and an individual port power is a positive-semidefinite quadratic in those
amplitudes. Soft minimum constraints introduce branch unions. Signal/noise and
geometry remain coupled. This partial structure helps formulate a falsifiable
physical proposal; it does not turn the complete benchmark into a convex problem.
See [physics](physics.md) for actual formulas, installed-source hashes and limits.

## Why a point is not its future continuation

```mermaid
flowchart LR
  A[Best feasible archive] --> M[Final minimum]
  P[Current parameters] --> S[Optimizer and controller state]
  V[Moments and correction ages] --> S
  R[RNG and event history] --> S
  T[Remaining charged time] --> S
  S --> C[Continue]
  S --> B[Branch or reset]
  C --> F[Future timely feasible observations]
  B --> F
  F --> M
```

Copying the archive preserves a known feasible endpoint. It does not preserve
the future opportunity of a displaced chain. R's refinement preserves best
visited points; its main search initializes new moments. A controlled full-state
fork answers a different question from returning those points.

Complete state is useful for causal interventions and exact continuation. A
forecast can still use partial history features if empirical held-out calibration
supports it; the [optimization review](optimization.md) verifies existing
fixed-policy future-gain labels. Predictive sufficiency is not the same as a
complete Markov state, and prediction does not identify an unchosen action.

## Correction clocks change the update, not a theorem about score

For a constant scalar gradient starting from zero moments after a reset, assume
`beta1=.9`, `beta2=.999` and omit epsilon. Local-age correction gives unit
normalized update magnitude. If the retained global clock is `t=a+1000`, its
relative magnitude is

\[
q(a)=\frac{1-\beta_1^a}{1-\beta_1^{a+1000}}
\sqrt{\frac{1-\beta_2^{a+1000}}{1-\beta_2^a}}.
\]

For the first post-reset update, `q(1)` is approximately 2.515. That is a change
in step scale under this analytic assumption, not a prediction that either
clock yields a better feasible endpoint. Real gradients, clipping, epsilon,
selection and wall-clock scheduling change the dynamics. Scalar-versus-vector
arithmetic can also diverge before moment resets, as EXP109 demonstrates.

The accompanying interactive illustration varies `a` under these fixed analytic
assumptions. Its values should not be read as measured UIFO trajectories.

## What an equal-time comparison asks

```mermaid
flowchart LR
  I[Same evaluated donor pool] --> N[Start complete N search]
  I --> R[Spend time refining R starts]
  R --> S[Select refined points, reset main moments]
  N --> C[Compare timely feasible incumbents at the same elapsed time]
  S --> C
  C --> E[Compare complete endpoints at four hours]
```

R spends 165.3–170.8 seconds on 1,536 refinement samples in the latest five pairs.
An initial-point improvement compares R after spending that time with its own
earlier screen. The opportunity-cost comparison asks what N achieved during the
same interval. N leads at all five refinement-finish cutoffs. The complete
four-hour outcomes and mixed-clock S/R contrary cases remain separate evidence.

Breadth/depth scheduling must optimize the distribution of future feasible
minima under the remaining clock. More proposals, more accepted children or more
evaluations do not directly measure that value. Compiler, model and observation
costs can also change event timing; a small direct cost is not proof of a small
whole-policy effect.
