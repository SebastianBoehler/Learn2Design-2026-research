# EXP-049/050 Causal Archive-Timing Design

## Objective

Turn EXP-048's preliminary timing signal into a causal controller decision without
adding mechanisms. EXP-049 isolates a fixed second archive-copy/full-Adam reset at
80% versus the identical action at 60%. Only if fixed-80 promotes does EXP-050 test
whether the unchanged EXP-048 evidence rule improves on fixed-80.

This is a rejection campaign, not a hidden-leaderboard estimate. It preserves the
hard $4 RunPod balance floor and stops after at most two five-pair gates for review.

## Why this sequence

EXP-048 won two of three pairs, but the positive evidence aligned with acting at
80% or with having already found the final best before 80%. Its only early trigger,
at 55%, lost. A paid seed-123 control also preceded the final source freeze, so the
effect estimate is preliminary. The next question is therefore whether delaying
the second action to 80% is itself useful. Testing the trigger against 60% again
would confound a late fallback with evidence-based early timing.

## Shared invariants

Both experiments use:

- one secure NVIDIA A100-SXM4-80GB campaign pod created for this work;
- Adam with learning rate 0.2;
- one topology seed shared by both arms in each pair;
- one experiment-specific optimizer seed shared by both arms;
- 600 scored seconds per arm under the strict post-start clock;
- a first global finite-feasible archive copy and full Adam-state reset at the
  first 20% crossing;
- exactly one later global finite-feasible archive copy and full Adam-state reset;
- alternating arm order and back-to-back completion of each topology pair;
- a source fingerprint, expected-results manifest, and validators frozen before
  the first paid arm; and
- durable raw JSON plus remote/local SHA-256 equality after every arm.

No third reset, generator, surrogate, donor, portfolio, bootstrap initialization,
topology lookup, Codabench upload, or submission-42 change is in scope.

## EXP-049: fixed 80% versus fixed 60%

### Identity

- Topology seeds: 126, 127, 128, 129, 130.
- Optimizer seed: 49101.
- Control: second archive-copy/full-Adam reset at the first 60% crossing.
- Candidate: the identical action at the first 80% crossing.
- Arm order: control/candidate on seeds 126, 128, and 130; candidate/control on
  seeds 127 and 129.

The second-action time is the sole treatment difference. Both arms must restore
the global finite-feasible archive available immediately before their respective
action and must reinitialize the complete Adam state.

### Gate

EXP-049 passes only if every validity condition and every performance condition
passes.

Validity conditions:

- all ten rows match the frozen source fingerprint, experiment identity, strict
  schema, scored duration, topology seed, optimizer seed, and paired base hash;
- both resets occur at their first target crossing and no extra reset occurs;
- each restored parameter hash and loss matches the preceding global feasible
  archive;
- the full optimizer state after each action matches a fresh Adam state and differs
  from its pre-action state;
- the first post-action evaluation uses the restored parameters, matches the trace,
  and is physically feasible; and
- paired first-action timing remains within the frozen tolerance.

Performance conditions, with delta defined as candidate loss minus control loss:

- fixed-80 wins at least four of five pairs;
- the median paired delta is below zero; and
- the mean paired delta is at most -0.05.

All five deltas, wins, median, mean, reset diagnostics, and final-best times are
reported even if the gate fails. No bootstrap confidence claim is made at n=5.

### Stop decision

If EXP-049 fails, stop the causal campaign. Do not run EXP-050 or the broad Adam
comparison. Fixed-60 remains an experimental reference, not a promoted submission
claim.

## EXP-050: unchanged dynamic timing versus fixed 80%

EXP-050 runs only after a valid EXP-049 pass.

### Identity

- Topology seeds: 131, 132, 133, 134, 135.
- Optimizer seed: 50101.
- Control: second archive-copy/full-Adam reset at the first 80% crossing.
- Candidate: the EXP-048 timing rule without parameter changes, with its unchanged
  80% fallback.
- Arm order: control/candidate on seeds 131, 133, and 135; candidate/control on
  seeds 132 and 134.

The candidate checks prior logged evidence at the first crossings of 40%, 45%,
..., 80%. It acts when the frozen plateau and feasibility conditions pass; if none
passes, it acts at 80%. A materially early activation occurs at or before 75%, at
least five percentage points before the control target.

### Gate

EXP-050 inherits all applicable validity conditions from EXP-049 and additionally
requires exact replay of every candidate trigger decision from prior trace rows.
Pairs without a materially early activation must follow the fixed-80 mechanism;
any unexplained divergence is investigated before gate evaluation.

Performance conditions are:

- materially early activation on at least two of five topologies;
- the candidate wins a strict majority of materially activated pairs;
- the median delta among materially activated pairs is below zero; and
- the mean delta over all five pairs is at most -0.05.

If EXP-050 passes, the unchanged dynamic rule becomes the controller candidate. If
it fails or activates too rarely, fixed-80 becomes the controller candidate.

## Execution barriers and failure handling

Before paid execution, focused unit tests and a short smoke must pass on the exact
runtime. Each paid arm is followed by synchronization, hash comparison, strict
parsing, and frozen validation before the next arm is unlocked.

A mechanical failure may be rerun only under unchanged frozen source, with the
failed artifact preserved outside the canonical results set. If experiment source
must change after a paid arm, all paid rows in that gate are disqualified and the
gate restarts under a new fingerprint. Historical and final-fingerprint rows may
not be mixed into a prospective gate.

Primary analysis uses paired final finite-feasible loss. Final-best time, feasible
evaluation density, archive loss at each action, post-action improvement, and
trigger/fallback status are descriptive mechanism diagnostics and cannot override
a failed gate.

Only the newly created campaign pod may be inspected or changed. `latenttrace` and
all unrelated pods are out of scope. The live balance is checked before creation
and before every pair. Execution stops rather than crossing the $4 floor.

## Cost boundary

The maximum campaign contains 20 paid arms at 600 seconds each: 12,000 scored GPU
seconds, or 3.33 A100-hours. At $1.59/hour this is approximately $5.30, plus small
startup and retained-storage overhead. The campaign stops after EXP-050 for human
review even when both gates pass.

## Later experiment, not authorized here

After review and separate funding approval, the selected controller may be compared
against plain Adam on ten fresh paired topologies under a 1,200-second strict clock.
The proposed breadth gate is at least seven wins, mean delta at most -0.05, and a
paired-bootstrap upper 95% bound below zero. At the current rate this later gate
would cost about $10.60 in scored A100 time.

SGDM transfer is considered only after an Adam controller passes that broad gate.
