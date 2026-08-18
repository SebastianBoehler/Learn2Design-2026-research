# Learn2Design full campaign retrospective

Date: 2026-08-17

## Final operational state

- EXP-048 completed; all six raw rows and its passing gate are local and
  hash-bound. The exact Learn2Design pod `oe9nshzb3gb4sb` was stopped and GPU
  billing was verified inactive.
- No experiment is active or queued. Latenttrace was never touched.
- Codabench submission 42 remains frozen. No hidden-topology score has been
  observed locally, so this report makes no leaderboard claim.
- The final implementation review found that submission 42 creates its target-
  dependent random base and Adam state before `start_logging()`. Under the current
  published rules it must not be treated as a safely prize-eligible final artifact.
  Later strict-clock experiment cores corrected this ordering; any new candidate
  must be rebuilt from that pattern rather than silently altering the frozen ZIP.
  The current official Adam example performs the same pre-clock sampling, so the
  repository contains a rule/example conflict that should be clarified with the
  organizers.
- The regenerated atlas catalogs 281 unique finite run-like artifacts. There are
  28 normalized frozen gate reports through EXP-048.

## What is actually optimized

One official run is one hidden topology and one four-hour clock. Its score is the
minimum logged finite loss whose independent physical feasibility flag is true.
The monthly and final scores are arithmetic means over ten fresh hidden topologies.
Zero is the optimized Voyager human reference; negative is better-than-human. Loss
one is not the human baseline.

Topology is therefore the outer generalization unit. An optimizer seed changes the
trajectory on one topology; it is not another leaderboard instance. Future runners
must expose separate `topology_seed` and `optimizer_seed` fields. Three-topology
gates are useful rejection screens. A submission-facing confirmation should grow
to ten untouched topologies, with optimizer replicates nested only where variance
diagnosis is needed.

As a rough retrospective diagnostic across 21 matched multi-method groups, the
median range of seed-level means was 2.44 times the mean within-seed method spread.
This is not a formal variance decomposition because the historical harness used
one integer for topology and optimizer randomness, but it reinforces that breadth
over topology instances matters at least as much as another optimizer replicate.

## Evidence summary

| Evidence | Result | What it means |
|---|---:|---|
| Official AdamGD baseline | 1.1 +/- 0.3 at 4 h | Closest external algorithm scale; not paired with our public seeds. |
| Best individual campaign artifact | 0.345 | A selected seed, not a mean or hidden-topology estimate. |
| Strongest older multi-run group | 0.611 +/- 0.006, n=2 at 20 min | Excellent development signal, but not strict submission-clock hidden-topology evidence. |
| EXP-036 semantic, 1 h | mean 1.105, n=3 | Numerically near official Adam scale, but failed its frozen robust paired gate. |
| EXP-041 reset, 30 min | 3/3 wins, mean delta -0.960 | Strong paired evidence under the official-example clock interpretation. |
| EXP-043 one vs two resets, 30 min | one-reset wins 1/3; mean delta +0.938 | Removing the second reset is not robust; effect reverses across topologies. |
| EXP-044 three vs two resets, seed 106 | +0.0508, 1.25% worse | One reused-topology probe; no monotonic benefit from adding a third reset. |
| EXP-045 event moment reset, 5 min | 0/3 wins; mean delta +1.217 | Plateau timing plus a current-point moment reset is rejected as a bundle. |
| EXP-046 archive reanchor, 5 min | 2/3 wins; mean delta -0.179 | Reanchoring at a verified feasible incumbent passed the small mechanism gate. |
| EXP-047 archive reanchor, 20 min | mean 1.244 vs 2.007; 5/10 wins | Large, rescue-dominated mean gain but insufficient breadth. |
| EXP-048 dynamic timing, 10 min | mean 1.406 vs 2.230; 2/3 wins | With action fixed, logged-evidence timing passed a small causal screen. |
| Public corpus | 823/29,650 negative; best -0.399 | Negative feasible designs are real but concentrated in 37 topology strings. |

The official baseline and corpus are anchors, not matched competitors. Campaign
arms vary in topology, clock, initialization, and evidence class. The all-run plot
is descriptive; the paired-gate table carries causal weight.

## Optimization dynamics

The catalog has quarter-clock curves for 230 runs, while dense per-step traces are
available only for the recent instrumented gates. Consequently the atlas supports
cumulative-best and late-gain summaries, not a universal per-step training-loss
story.

The fraction of curves improving by more than 0.05 in the last quarter was 45% at
five minutes, 50% at ten minutes, 43% at twenty minutes, 25% at thirty minutes,
and 17% at one hour. Median final-quarter gain is near zero at long horizons, but
means remain larger because rare late basin transitions occur. Earlier ordering
is informative but not reliable enough to declare winners from partial runs.

So four hours is not expected to mean four hours of identical Adam refinement. The
official budget includes topology-conditioned setup, global exploration, local
refinement, and recovery. A flat local trajectory is evidence to reallocate budget,
not proof the topology's attainable floor has been reached.

## Reset mechanism and state carry-forward

A reset does not start a new official run. The same four-hour `optimize()` call and
the same global best feasible design continue. At a reset boundary the optimizer
restores or keeps a parameter vector and reinitializes some or all Adam state:

- parameters are the current physical proposal or retained feasible incumbent;
- first and second moments are discarded;
- Adam's bias-correction counter returns to zero;
- the global best feasible archive survives and still determines the run score.

The first bias-corrected step after a full reset resembles a clipped sign-gradient
move. Resetting can change the basin path even though the old moments would decay
within minutes. It can also destroy useful curvature/momentum. That explains the
large topology-dependent reversals without requiring a changing objective.

Across the schedule evidence, two resets beat zero on seeds 101--103, but one
reset beat two only on seed 106 and lost badly on 104--105. A third reset at 80%
was slightly worse than two on seed 106. Reset count is therefore not monotonic.
EXP-045 further showed that a dynamic current-point moment reset can be harmful.
EXP-046/047 identified archive restoration as a selective rescue: its ten-topology
mean improved sharply, but only half the pairs won. EXP-048 then fixed the action
and changed only its time. The dynamic arm rescued seeds 123 and 124 by waiting
until 80%, but harmed seed 125 after triggering at 55%. The evidence therefore
supports a conservative state controller, not more frequent resetting: retain the
archive, cap the action count at two, and demand stronger evidence before an early
second action.

## What succeeded and what was pruned

### Retained principles

- clipped Adam at learning rate 0.2 is the strongest recent strict-clock control;
  this is a control choice, not an optimizer-family conclusion;
- preserve full decision depth and a global finite-feasible incumbent;
- use matched topology/base pairs and fresh topology confirmations;
- prewarm only instance-independent code, then perform all topology access,
  candidate generation, mapping, and adaptation after `start_logging()`;
- record raw JSON atomically and treat it as authoritative.

### Pruned implementations, not necessarily whole scientific families

- per-step feasibility filtering failed because useful paths cross infeasible space;
- equal-compute perturbed walkers lost local refinement depth;
- cold/hot restoration and history-orthogonal kicks rarely caused the claimed gain;
- penalty homotopy and the tested gauge-recenter schedule did not transfer;
- semantic initialization looked strong at 5/20 minutes but failed at one hour and
  failed again when moved fully inside the scored clock;
- the tested two-base pool committed too early and lost;
- guarded fixed-step L-BFGS produced isolated wins but failed its mechanism/robust
  gate; local curvature remains viable only behind a better basin/feasibility guard;
- progressive multistart lost both initial pairs because shallow allocation removed
  too much decision depth.
- the EXP-045 plateau scheduler is rejected only with its current-point moment-reset
  action; EXP-048 shows that timing and action cannot be generalized separately;
- unconditional archive reanchoring is not broad enough for promotion despite its
  favorable ten-topology mean.

The campaign avoided a major infinite loop by stopping branches on frozen gates.
The recurring inefficiency was repeatedly turning a promising mechanism observation
into a new schedule before fully separating topology variance, optimizer randomness,
and causal state. EXP-043 finally exposed this clearly. Future work should use fewer
mechanisms per gate, richer diagnostics, and broader topology coverage after a pass.

## Negative loss and the PRX reference

The PRX Urania work is directly relevant mechanism research but not a numerical
Learn2Design comparator. It combines a design pool, Boltzmann-biased donor selection,
noise, many adapted-BFGS local refinements, replacement, and simplification at about
1.5 million CPU-hours under a different loss and topology search regime.

The current-format corpus is the stronger same-objective attainability check. A
known entry reproduced -0.398998 with independent feasibility, zero penalty, and
power ratios below one. Negative loss is therefore valid. It is also rare: only
2.78% of public rows and 37 topology strings are negative. A fresh seed is not known
to admit a negative basin. Requiring negative loss in a generalization gate would be
wrong.

Create a separate positive-control suite on several explicit corpus topologies with
known negative designs. Do not inject the saved vector; ask whether control and
candidate can approach or cross zero from fresh starts. This tests optimizer ceiling.
Fresh random topologies separately test leaderboard generalization.

## Hybrid and graph-based direction

Gradient, evolutionary, surrogate, and generative methods are composable. The most
credible architecture is a small memetic portfolio:

1. a pretrained topology encoder, donor retriever, or generator proposes diverse
   physically plausible bases;
2. a bounded evolutionary or trust-region phase searches across basins;
3. exact gradients refine selected feasible elites;
4. an event-triggered controller reallocates clock while a global feasible archive
   survives every phase.

The hidden graph itself is fixed and must not be mutated. A graph representation is
still useful for topology-conditioned retrieval, parameter-role alignment, portfolio
selection, and cross-topology learning. The first experiment should not combine all
four stages. Ablate initialization, explorer, and refiner separately, then combine
only components that earn their wall-clock cost.

## Honest competitiveness estimate

We have a serious research campaign, not yet a hidden-score estimate. EXP-047's
strict 20-minute ten-topology archive mean of 1.244 and EXP-048's strict ten-minute
three-topology dynamic mean of 1.406 are encouraging relative to the organizer's
AdamGD scale of 1.1 at four hours, but are neither paired to that external baseline
nor long enough to claim equal convergence. Selected 0.3--0.7 artifacts demonstrate
headroom only; they do not predict the ten-topology mean.

The uncertainty is decisive. We do not have a published hidden 10-topology score,
our strongest mean is development evidence, and strict 30-minute results vary by
multiple loss units across topologies. Experienced NeurIPS participants may bring
learned topology priors, serious high-dimensional optimization, and larger compute.
On current evidence I would call the project plausibly mid-field with credible
upside, not podium-ready. A strict ten-topology 4-hour-scale confirmation near or
below 1.0 would materially change that assessment; consistent sub-0.5 would look
strong. Negative mean performance is an aspirational frontier, not yet a forecast.

## Next research sequence

1. Broaden the EXP-048 causal contrast on fresh topologies before changing another
   mechanism. Preserve exactly two archive-copy/full-reset actions.
2. Test one conservative timing change: forbid the second action before 60% unless
   a stronger feasibility-failure condition persists across consecutive checks.
3. Use time-to-target and tail-gain curves to distinguish "reset rescued a stalled
   basin" from "the control simply had less tail time"; do not infer this from final
   minima alone.
4. Only after timing transfers broadly, run a longer-horizon comparison. The
   four-hour budget may support phases, but short-run means cannot specify how many.
5. Separately build a known-negative-topology positive-control suite and later test
   a single proposer/refiner addition. Do not combine timing, donor retrieval,
   evolutionary search, and a third reset in one gate.

The research question has narrowed from "which optimizer is faster?" to "when is
abandoning the current trajectory for the preserved feasible incumbent worth its
remaining tail budget?" This shift is evidence-driven, but EXP-048 is a preliminary
three-topology screen rather than a finished controller.
