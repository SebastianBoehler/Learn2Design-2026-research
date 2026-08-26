# Active Trajectory Expansion Design

Date: 2026-08-27  
Status: proposed for implementation and live-campaign preparation  
Submission impact: none without a later explicit upload decision

## Goal

Build a topology-conditioned generative controller that learns to propose short
optimizer-action trajectories, expands the set of feasible low-loss basins reached
on unseen topologies, and retains the existing archive20/archive60 policy as the
paired control and fail-safe. Prepare the code, pretrained weights, frozen campaign
specifications, validation, persistence, and exact launch commands needed for a
live GPU campaign.

The scientific claim under test is narrower than global minimization: a controller
trained across public topology groups can use only causal state to reach a lower
best-feasible loss within four hours than the retained fixed policy.

## Non-goals

- Do not modify or upload Codabench submission 48.
- Do not claim that the global minimum of any topology is known.
- Do not generate raw device-parameter vectors in this lane.
- Do not add optimizer families, arbitrary perturbation noise, or a hyperparameter
  portfolio.
- Do not use private objective internals or pre-clock result-producing calls.
- Do not use W&B, cloud state, or derived reports as persistence authority.

## Evidence and safety boundaries

- Topology is the independent generalization unit. Every trajectory from one
  topology belongs to exactly one train, validation, or test partition.
- Raw stage JSON, array hashes, source fingerprints, base hashes, and fork hashes
  override summaries and telemetry.
- Topology seeds and optimizer seeds are distinct fields and distinct random
  streams.
- Work before `objective.start_logging()` is limited to documented public context,
  model loading, candidate-independent setup, and objective-provided warmup.
- The global best finite feasible archive is retained across the complete run.
- No cloud action may address a pod by list position. A launch manifest must name
  exact pod IDs and names approved for this campaign.
- A stage is complete only after local synchronization and byte-hash validation.
  Pods are not stopped or deleted before that barrier passes.

## System architecture

The reusable implementation belongs under `lab/active_trajectory/`. Historical
experiment directories remain immutable and are consumed only through explicit
evidence readers.

The controller has four independent units:

1. `TopologyEncoder` converts documented `problem_spec` and
   `optimization_pairs` into a fixed-size embedding.
2. `CausalStateEncoder` normalizes online optimizer and archive observations.
3. `TrajectoryGenerator` samples one-to-three macro-action sequences conditioned
   on topology, state, and action history.
4. `OutcomeEnsemble` predicts feasible improvement, uncertainty, and runtime cost
   for each proposed sequence.

The controller samples 32 candidate sequences at a decision point, rejects invalid
sequences through the action grammar, scores the remainder with the frozen
acquisition rule, and executes one. The model is small enough that loading,
inference, and online updates together remain below 5% of scored wall time.

## Causal state representation

Every decision uses only values available at that exact scored-clock point:

- typed topology and parameter-role embedding;
- scored-clock fraction;
- current loss and best finite feasible loss expressed through relative gaps;
- rolling best-loss improvement over fixed short and long windows;
- rolling feasibility fractions over the same windows;
- current-to-archive parameter distance;
- gradient norm, update norm, and gradient/update cosine;
- raw cosine and `descent_alignment = -raw_cosine` as separate named fields;
- Adam first- and second-moment norms;
- prior macro-actions, durations, and observed archive improvements.

Absolute-loss decision thresholds are forbidden because topology difficulty varies.
Missing, non-finite, boolean-as-number, incorrectly shaped, or future-derived
features fail closed to the incumbent policy.

## Action grammar

The first grammar contains four evidence-linked macro-actions:

1. `continue`: continue Adam 0.2 from the current parameters and state.
2. `reset-current`: retain current parameters and fully reset Adam state.
3. `archive-reset`: restore the global finite feasible archive and fully reset
   Adam state.
4. `role-prior-rescue`: apply the existing confidence-gated role-prior rescue and
   fully reset Adam state; unavailable inputs make this action invalid.

A trajectory contains one to three macro-actions. One micro-window is 5% of the
arm's scored wall time. Each token includes a duration of one, two, or four
micro-windows. The sum of token durations may not exceed the remaining exploration
window. Learning rate, clipping, archive semantics, and feasibility logging remain
identical to the retained optimizer.

Unsupported actions are dropped after the viability wave; they are not retained
through synthetic class balancing.

## Model family

The first model uses JAX and Optax only:

- a shallow typed set/graph topology encoder with two 64-unit message-passing
  blocks and mean/max pooling;
- a two-layer 64-unit MLP causal-state encoder;
- an autoregressive generator with a 64-unit recurrent state and categorical heads
  for action, duration, and stop tokens;
- five bootstrapped two-layer 64-unit outcome heads predicting improvement mean,
  log variance, feasibility probability, and normalized runtime cost.

The generator is trained by advantage-weighted maximum likelihood over measured
trajectories. The outcome ensemble is trained on measured best-feasible improvement

\[
\Delta(s, \tau) = L_{\mathrm{best\ after}\ \tau}
                  - L_{\mathrm{best\ before}\ \tau},
\]

where negative is better. Infeasible trials still inherit the pre-action archive
for scoring and retain explicit feasibility labels.

The validation split selects one frozen acquisition configuration from the
preregistered Cartesian grid `uncertainty_weight in {0.0, 0.25, 0.5}` and
`regression_weight in {1.0, 2.0}` after each predicted term is standardized on the
training partition. Normalized runtime has fixed weight `0.1`. The score rewards
predicted improvement and calibrated frontier uncertainty, while penalizing
regression probability and runtime. Ties choose the smaller uncertainty weight,
then the larger regression weight. No configuration is selected from the test
topologies.

Within one hidden topology, bounded signed replay applies at most one gradient
update after each executed trajectory, with learning rate `1e-4` and global
gradient norm clipped at `1.0`. It may update the outcome heads and generator only
during the exploration window. Every topology starts from identical pretrained
bytes; online state never crosses topology boundaries. Literal discrete flow
matching is deferred until the measured corpus supports this simpler model.

## Runtime schedule

The complete four-hour policy uses a normalized 40/60 schedule:

- `0%--20%`: run the incumbent causal prefix and establish a feasible archive;
- `20%--60%`: generate, verify, and replay short action trajectories;
- `60%--100%`: disable expansion and refine the best feasible archive with the
  retained Adam configuration.

Exploration stops after three consecutive executed trajectories each improve the
global finite-feasible archive by less than `0.01` loss, when measured model
overhead reaches 5%, when no valid sequence is available, or when model/state
validation fails. All remaining time is returned to incumbent refinement.
Exploration may never extend beyond 60% of scored time, and terminal refinement
receives at least 40%.

## Experiment ladder

### EXP-068: zero-evaluation protocol and compatibility preflight

Freeze schemas, splits, action grammar, normalized schedules, model shapes, seeds,
source fingerprinting, launch manifest schema, persistence barriers, and fallback
behavior. Test deterministic loading and one synthetic online update on the target
runtime without an Objective evaluation.

### EXP-069: 20-topology action viability wave

Collect prospective shared-prefix trajectories on 20 independent development
topologies, using topology seeds 178--197 and optimizer seed 69101. Each arm has a
600-second scored clock: 120-second shared prefix, at most 240 seconds of action
execution, and at least 240 seconds of archive refinement. Counterbalance arm
order and persist every intermediate state.
`archive-reset` remains the fallback. Do not fit the generator unless all 20
topology groups are valid and each other action retained for learning wins at
least five paired final-best-feasible comparisons against `archive-reset`.
Actions failing that condition are removed before the corpus wave; if none remain,
the lane stops.

### EXP-070: topology-disjoint corpus and training

Collect the same 600-second protocol on topology seeds 198--257 with optimizer
seed 70101, producing 80 valid topology groups total. Freeze seeds 178--237 as 60
training groups and 238--257 as 20 validation groups before model fitting. All
tuning, early stopping, calibration, and acquisition selection use only those
partitions. Persist model bytes, optimizer state, training rows, split hashes,
metrics, and environment identity.

### EXP-071: untouched 20-topology end-to-end screen

Compare the frozen 40/60 controller with exact archive20/archive60 on 20 new
topologies, using topology seeds 258--277, optimizer seed 71101, and 1,200 seconds
per arm. Paired arms use the same topology seed, optimizer seed, strict clock, and
replayable base; the optimizer seed is distinct from the topology seed. Online
adaptation begins from the same pretrained bytes on every topology.

### EXP-072: untouched ten-topology four-hour confirmation

Run only after EXP-071 passes. Compare the exact submission-package candidate and
incumbent for 14,400 seconds per arm on topology seeds 278--287 with optimizer
seed 72101. This is the first submission-clock estimate; it does not authorize an
upload.

## Promotion and stop gates

Every identity, lifecycle, clock, split, raw-persistence, checkpoint-replay, and
finite-value condition is mandatory. A numerical gate is evaluated only after all
validity conditions pass.

EXP-071 must satisfy all of:

- candidate paired mean loss below control;
- one-sided paired bootstrap upper 95% bound below zero;
- at least 12 wins among 20 topologies;
- maximum paired regression no greater than `+0.5` loss;
- mean paired delta remains negative after removing the largest rescue;
- model overhead at most 5%, expansion at most 40%, and terminal refinement at
  least 40% for every accepted row.

EXP-072 applies the same conditions with at least 6 wins among 10 topologies. Any
failed gate stops promotion, preserves submission 48, and records the exact method
as rejected within its tested scope.

## Failure recovery

- Missing weights, hash mismatch, invalid features, unavailable rescue inputs,
  non-finite model outputs, invalid action tokens, or online-update failure switch
  immediately to the incumbent path without discarding the feasible archive.
- Objective or lifecycle failures invalidate the row; they are never converted to
  losses or silently rerun under changed source.
- A paid retry retains the failed row and reason, uses the same frozen source, and
  receives a new attempt identity.
- Training interruption resumes only from a hash-validated local checkpoint.
- Campaign summaries are built only from synchronized authoritative rows and fail
  on duplicates, missing arms, split contamination, or source mismatch.

## Verification

Behavior is added through focused tests in `lab/tests/`. Tests cover feature
causality, sign conventions, grammar bounds, archive preservation, deterministic
generation, group-disjoint splits, ensemble calibration inputs, online-state
isolation, overhead/futility fallback, source/base/fork hashes, row validation,
promotion reconstruction, persistence barriers, and exact submission weight
loading. `make audit` is the final local repository gate.

The live campaign may start only after the implementation plan is complete, all
local tests and the compatibility preflight pass, the exact launch manifest names
the approved pod IDs and names, and launch authorization remains explicit.
