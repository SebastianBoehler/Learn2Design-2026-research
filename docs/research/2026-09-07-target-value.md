# Connecting target attainment to a useful meta-controller

September7 research block. Mathematical formulation and descriptive checks,
not an implemented or trained controller.

## One flag versus the score

Suppose a finite feasible incumbent q0 already exists. An action plus its
subsequent policy produces a final archived loss Q <= q0 within the remaining
budget. For finite expected improvement, the tail-integral identity gives

`E[q0-Q] = integral from -infinity to q0 of P(Q <= tau) d tau`.

This is our mathematical derivation: apply the standard tail integral to the
nonnegative random variable q0-Q and change variables. Point-mass conventions
at equality do not change the integral. No lower bound of zero is assumed.

Each probability is also the probability of reaching feasible target tau before
the deadline. Thus an action that is fastest to one easy flag can still be worse
in expected final loss. A controller should value the entire improvement
distribution, including rare strong gains and the amount of each gain.

A finite grid of thresholds can approximate this integral only with explicit
spacing/weights and tail treatment. Counting how many arbitrarily chosen flags
were captured would define another objective. Our four descriptive thresholds
are not a proposed reward function.

The incumbent cannot worsen, but an intervention can still have negative value:
it can displace a continuation that would have improved more. That opportunity
cost is invisible if we merely check that the changed arm improved itself.
EXP082's relay illustrates the distinction: its own trajectories improved while
all three full-budget matched comparisons lost.

## The two-step route to learning

First forecast the distribution of remaining improvement under the fixed native
policy. This is an observational problem for which complete historical traces
provide labels. Forecast errors should be tested by held-out topology groups;
many time cutoffs from one topology do not create many independent tasks.

Then compare actions from matched states under the same remaining clock. Only
this step provides evidence about action advantage. The state must identify the
current search population and its histories, not just the incumbent scalar.
Newborn chains, scheduled events and optimizer moments can change the future
even when current losses look identical.

A one-decision action selector is a smaller problem than a controller that acts
repeatedly. Repeated decisions also change which states are visited, so a policy
needs evaluation under its own induced trajectories. A learned continuation
forecast is not automatically an optimal allocation policy.

## A deliberately simple forecast diagnostic

Using the [15 retained continuation rows](2026-09-07-meta-continuation-data.json),
compare two unfitted forecasts of final loss: current incumbent (no future gain),
and extending the previous15-minute improvement linearly for the remaining time.
No clipping, tuning, selection, or model fitting was performed.

| Cutoff | Independent topology groups | No-gain forecast MAE | Recent-slope forecast MAE |
| --- | ---: | ---: | ---: |
| 1h | 5 | 0.181548 | 0.205830 |
| 2h | 5 | 0.060928 | 0.292302 |
| 3h | 5 | 0.023356 | 0.025693 |

These are posthoc errors on development data, not a generalization test. They
show why we should require calibration before relying on a curve forecast.
The native selection heuristic uses a different, per-slot clipped log-progress
extrapolation; this calculation does **not** evaluate or reject that heuristic.
The continuation labels include its actual future replacements and selections.

Reproduction: for each row at cutoff t, with incumbent q, recent improvement d
and endpoint y, compute `abs(q-y)` and `abs(q-d*(14400-t)/900-y)`, then average
over the five topology rows at that cutoff. Source hashes and extraction logic
are retained with the data and in `run_data/research_20260907/meta_continuation.py`.

## Why this is useful now

Time also changes the interpretation of optimizer memory. In topology380's
105–120 minute window, observed control update rate is approximately2.754/s;
rank-4's inferred per-position rate is0.369/s. Ignoring resets and rate changes,
the exponential half-life `log(0.5)/log(beta2)` converts to about252seconds for
control(beta2=.999) and187seconds for rank-4(beta2=.99). Ten times fewer history
updates does not mean ten times shorter history in wall-clock time. With their
shared beta1=.9, the analogous first-moment times are about2.4s versus17.8s.
These are rate-based diagnostics, not measured effective memory after resets or
evidence of a matched optimizer: state evolves in update steps and trajectories
differ. Window counts come from the same hash-verified topology380 raw rows.

The formulation clarifies what to measure without requiring a large neural
controller. It supports the existing full-horizon LR ablation, a later isolated
native selection-rule comparison, and inexpensive validation of continuation
forecasts before paying for action labels. It does not establish the best
number of chains, an optimal restart time, or a guaranteed route through the
high-dimensional landscape.

Related primary references: [extreme bandits](https://proceedings.mlr.press/v51/nishihara16.html),
[selecting computations](https://arxiv.org/html/1207.5879v1), and
[DACBench](https://www.ijcai.org/proceedings/2021/0230.pdf).
The derivation and its proposed connection to our score are ours; the papers
do not claim a validated Learn2Design controller.
