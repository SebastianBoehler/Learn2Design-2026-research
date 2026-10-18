# Learn2Design: from physical instrument to reset policy

This is the written companion to the [interactive article](index.html). It stands
alone: if the interactive diagrams disappeared, the argument, equations, evidence,
and limitations would still be recoverable here.

## The whole problem in one paragraph

A gravitational wave changes relative optical path lengths and therefore the
interference measured at a detector output. Learn2Design asks us to tune an
interferometer so its strain sensitivity is lower over 20--5000 Hz while optical
powers remain physically acceptable. But we do not submit one tuned detector. We
submit an algorithm that receives unseen topology graphs and must find strong,
physically feasible continuous settings for each graph within four hours. The
meta-level question is whether a system can learn a general way of designing
constrained scientific instruments.

## 0. Physical purpose and meta-learning purpose

Gravitational-wave strain is a relative length change:

```text
h = delta_L / L
```

In an interferometer, a relative path-length change changes the phase of returning
light. Recombining the light converts that phase difference into a measurable
change at the detector. Better strain sensitivity means resolving a smaller
change, but the optical configuration must remain experimentally meaningful.

There are two nested problems:

1. **Physical design:** for one fixed topology, choose continuous component
   settings that give low broadband strain sensitivity and satisfy power limits.
2. **Meta design:** construct one optimization algorithm that can solve the first
   problem on topology graphs it did not see during development.

A strong vector for one graph does not solve the meta problem. The submitted
object is the search rule.

## 1. Topology is the outer problem

A topology fixes the discrete optical graph: which lasers, squeezers, beam
splitters, mirrors, paths, and detector exist and how they connect. The aligned
continuous vector controls properties such as power, reflectivity, tuning, phase,
and path distance.

Topology is therefore part of the experiment configuration, not the whole
configuration. It is analogous to a circuit schematic: the wiring is fixed before
component values and supply settings are chosen. `G` is that fixed structure,
`theta` contains its tunable settings, and `(G, theta)` is one complete candidate
design. An optimizer seed changes the stochastic search on the same `G`; it does
not create a new topology.

```text
fixed graph G  ->  choose continuous theta in Theta(G)
```

The real search has roughly 200 continuous coordinates. Changing an optimizer
seed creates another attempt on the same outer example. Changing `G` creates a new
generalization example. This is why results must be paired and interpreted at the
topology level.

### One rule, many landscapes

The nested objective is `s(pi, G) = min feasible loss found within four hours`,
then `mean_G s(pi, G)` over ten hidden topologies. EXP-072's parallel-8 arm was
**parallel multistart**: chain 0 preserved the control initialization, while
chains 1--7 used independent random starts on the same topology. They did not
all depart from one identical point. Across topologies, the neighboring terms are
**per-instance algorithm selection/configuration** and **learning to optimize**.
The interactive terrain is an analytic teaching surface over abstract coordinates
`u, v`. Its height and brightness encode loss; hatching marks an independent
feasibility constraint. The 3D surface and contour map show the same function.
Playback starts paused; use the scrubber, Play/Pause, and rotation controls to
inspect it. Topology switches retain the selected progress for comparison.

The paths are scripted, not measured optimizer trajectories. A feasible seed
design initializes the archive; fixed evaluation samples update it, so scrubbing
cannot rewrite history. At 58% of the illustration one path jumps to the best
feasible observation recorded before the jump. That illustrative timing is not
the submission's 20%/60% schedule. Paths are overlaid on the surface for
legibility; the contour view removes perspective occlusion.

An optical graph describes component connections; its drawing coordinates are
not optical path lengths. A landscape describes possible settings, not locations
inside that instrument. A real two-coordinate slice would require fixing all
remaining coordinates and evaluating the objective throughout the slice. These
analytic surfaces are not such measurements. Changing topology reshapes that
schematic landscape. The target is strong expected performance, not one shared minimum or proof that every global minimum was found.

## 2. Adam coordinates are not physical coordinates

The optimizer works with unbounded coordinates `z`. Before simulation, each
coordinate is mapped into its physical interval:

```text
theta = lower + (upper - lower) * sigmoid(z)
sigmoid(z) = 1 / (1 + exp(-z))
```

Here “latent” means internal optimizer coordinates, not a learned embedding.
`z` and `theta` have the same dimensionality. Plotting `L(G, map(z))` instead of
`L(G, theta)` changes coordinate geometry without changing the designs being
represented. The linked sigmoid plot shows the current setting and the setting
after `delta_z = +1`; the same coordinate step produces less physical movement
near either bound.

The derivative of sigmoid is `sigmoid(z) * (1 - sigmoid(z))`. Near the middle of an
interval, an update in `z` produces relatively large physical movement. Near
either bound, the same update is compressed. Hence an Adam learning rate is not a
constant physical step length.

This mapping guarantees only individual box validity. It does not guarantee the
later coupled physical-feasibility test on simulated powers.

## 3. Loss, penalty, and feasibility are different objects

The simulator returns a strain-sensitivity curve and constrained optical powers.
The sensitivity reference is a parameter-optimized LIGO Voyager curve. Voyager is
a serious human-engineered baseline, not a proof of global optimality. A value of
zero matches it on the averaged logarithmic scale; a negative value is better in
simulation. For example, a value of `-1` means the geometric mean sensitivity
ratio is `0.1`, about ten times lower strain noise on that aggregate measure.
Alternative graphs and roughly 200 interacting settings can in principle find
better interference and noise-cancellation regimes than manual tuning. This does
not establish real-world buildability, robustness, or control stability.

The numerical objective is

```text
loss = mean_f(log10(S_candidate(f) / S_reference(f)))
       + sum_i penalty(power_i / threshold_i).
```

Lower is better. A negative sensitivity term means the candidate is better than
the reference on average in log space. The default squashed power penalty for a
relative excess `e = max(power / threshold - 1, 0)` is `e / (1 + e)`.

Physical feasibility is independent:

```text
feasible <=> every power_i / threshold_i <= 1.
```

Even a zero penalty function does not turn an over-threshold design into a
feasible one. For each topology, scoring selects the minimum finite loss among
physically feasible designs. The final score is the arithmetic mean of ten
topology results.

The checker assigns each constrained port one of three limits: `3.5e6 W` for
coated mirror and beam-splitter ports, `2e3 W` for their uncoated ports, and
`1e-2 W` for detector ports. After simulation it divides each power by its limit.
If the ratios are `0.57`, `1.25`, and `0.50`, the middle port fails and the whole
candidate is infeasible. Its default penalty contribution is still only
`e/(1+e) = 0.25/1.25 = 0.20`: that value guides search but cannot override the
physical flag.

## 4. Current point versus feasible archive

An optimizer may travel through an infeasible region and later recover. Therefore
"the current point must always be feasible" is unnecessarily restrictive. The
essential invariant is

```text
archive_(t+1) = better_feasible(current_(t+1), archive_t).
```

The current point is transient search state. The archive is protected scoreable
state. An infeasible current proposal can influence the future trajectory but can
never replace the feasible archive.

The archive example uses a separate 2D analytic teaching construction, with its
own labeled loss range and hatched feasibility mask. It is not a
measured UIFO landscape. Sparse checkpoints cannot reconstruct the real roughly
200-dimensional geometry, so no interpolated empirical surface is presented.

## 5. Adam is point plus memory

Adam transforms a gradient using two moving moments and a bias-correction counter:

```text
m_t = beta1 * m_(t-1) + (1 - beta1) * g_t
v_t = beta2 * v_(t-1) + (1 - beta2) * g_t^2
update_t = learning_rate * m_hat_t / (sqrt(v_hat_t) + epsilon).
```

The raw gradient may first be clipped. Two optimizers at the same `theta` can
therefore produce different next steps if `(m, v, t)` differ. Clearing Adam state
changes the causal search state even if the parameter vector stays fixed.

**Descent alignment** compares the effective Adam update direction with current
local descent. Strong positive alignment suggests accumulated memory still
supports the present gradient. Weak or negative alignment suggests memory may be
steering elsewhere. It is a diagnostic feature, not a universal reset theorem.

See [the interactive visualization guide](VISUALIZATIONS.md) for controls and the
new meta-learning and reset teaching examples.

## 6. The exact reset fork

From one byte-identical checkpoint, compare exactly three actions:

```text
continue:           (theta,  m, v, t)
reset at current:   (theta,  0, 0, 0)
reanchor and reset: (theta*, 0, 0, 0)
```

Here `theta*` is the best feasible archive. Every arm retains that archive. These
actions are not random restarts, new random initializations, orthogonal parameter
kicks, or changes to the topology.

The common checkpoint matters. Comparing unrelated finished runs confounds the
reset with initialization, trajectory, topology, and clock. A common-state fork
isolates what the state transition caused during the tail.

## 7. What the measured experiments establish

Every number below is reproduced by the validated
[`evidence.json`](data/evidence.json) bundle.

### EXP-051: exact candidate versus Adam

Ten strict 1,200-second topology-paired runs, seeds 137--146:

| Quantity | Adam | archive20/archive60 candidate |
|---|---:|---:|
| Mean loss | 2.492913 | 1.577190 |
| Paired mean delta |  | -0.915723 |
| Candidate wins |  | 6/10 |

This supports the exact candidate on that short-clock development screen. Four
topologies still favored Adam, so it does not establish uniform superiority.

### EXP-052/053: reset mechanism after one common prefix

A 600-second Adam prefix was forked into independent 600-second tails on topology
seeds 147--150:

| Tail action | Mean loss | Mean delta versus continue |
|---|---:|---:|
| Continue full state | 1.004765 | 0 |
| Reset state at current point | 0.828803 | -0.175962 |
| Reanchor archive and reset | 0.666395 | -0.338370 |

This is causal mechanism evidence, not an end-to-end submission estimate. It
cannot be arithmetically added to EXP-051.

### EXP-055: frozen online selector

After a strict 720-second exact-incumbent prefix, six topology seeds received
independent 480-second archive-reanchor and continuation tails:

| Quantity | Value |
|---|---:|
| Archive wins | 5/6 |
| Always-archive mean | 1.257049 |
| Always-continue mean | 1.816131 |
| Selector correct | 3/6 |
| Selector mean regret | 0.059818 |
| Selector maximum regret | 0.328033 |

An **online selector** is a frozen rule that reads only state available at the
fork and chooses an action before future tail results exist. It is not an oracle
that retrospectively picks the better arm. EXP-055 is prospective descriptive
evidence only. Its gate explicitly records `submission_change_authorized: false`;
it did not authorize a promotion or submission mutation.

For a compact explanation of the next, topology-level policy question, see
[the outer learning loop](meta-policy.md).

## 8. Topology dependence and four-hour transfer

Different topology graphs change optical coupling, parameterization, feasible
regions, and search geometry. A reset can rescue one graph and slightly regress
another. Ten selected public topologies reveal this heterogeneity, but they do not
prove that hidden topologies have equal difficulty or cover every edge case.

A reset at 60% is a clock fraction. It occurs at minute 12 in a 20-minute run and
minute 144 in a four-hour run. That timing transfers exactly. The measured benefit
does not: a longer trajectory may settle, escape, enter a new phase, or present a
different optimizer state. Short-clock mechanism evidence should guide a frozen
four-hour policy, not be converted into a score forecast.

The evidence ladder is:

1. schematic state transition;
2. common-prefix causal mechanism fork;
3. fresh topology-paired end-to-end development screen;
4. organizer hidden-topology evaluation.

Each rung answers a different question.

## Conclusion

Learn2Design asks an algorithm to design valid instruments across unseen discrete
structures, not merely minimize a number on one known graph. Bounded coordinates
keep individual settings legal, power checks decide physical feasibility, and a
separate archive protects the best scoreable design. Adam's memory makes resets
causally meaningful. The paired experiments support specific reset effects on
tested topologies; hidden-topology and four-hour transfer remain empirical
questions rather than assumptions.

## Run and regenerate

From the repository root:

```bash
.venv/bin/python -m concept_lab.build_data \
  --repo-root . --output docs/explainer/concept-lab/data/evidence.json
MPLCONFIGDIR=/tmp/learn2design-mpl \
  .venv/bin/python -m concept_lab.static_figures \
  --output technical_report/figures
.venv/bin/python -m http.server 8765 -d docs
```

Open `http://localhost:8765/concept-lab/`. The static supplement is in
[`technical_report/figures`](../../../technical_report/figures/). Inputs are read
only from persisted repository evidence; no simulator or GPU is used.

Evidence classes shown throughout are:

- **schematic:** an analytic teaching construction, supporting no empirical claim;
- **measured:** a value directly validated from persisted evidence;
- **inferred:** a derived interpretation with its source and limitation stated.

## Measured experiment replay

Chapter 11 now shows actual topology 376, EXP091 loss/clock replay and sparse
3D projected states, plus captured EXP092 progress. The final conclusion is
chapter 12. Read [MEASURED.md](MEASURED.md) for provenance, projection limits,
refresh commands and future telemetry overhead. A sparse point projection is
not a trajectory or measured loss surface. EXP092 currently has no vector
telemetry; the viewer says so explicitly.
