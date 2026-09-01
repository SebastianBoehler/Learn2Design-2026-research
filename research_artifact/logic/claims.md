# Claims

## C01 — topology is the outer generalization unit

- **Statement:** A single topology minimum, even below zero, is not the competition
  objective; method selection must target the arithmetic mean of topology minima.
- **Status:** supported
- **Provenance:** user-revised
- **Falsification criteria:** official scoring uses optimizer replicates or a global
  minimum instead of the mean of ten topology-level minima.
- **Proof:** E00
- **Scope:** competition scoring contract available on 2026-08-17.

## C02 — fixed two-reset Adam earned broader testing

- **Statement:** Under the completed fresh submission-clock screen, the 20%/60%
  reset schedule beat matched Adam on all three confirmation topologies with mean
  paired delta `-0.960`.
- **Status:** supported-bounded
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** the frozen gate or raw paired rows fail replay, or the
  stated topology-level deltas do not reconstruct the mean.
- **Proof:** E041
- **Scope:** seeds 101–103, 1,200 seconds per arm; not a four-hour estimate.

## C03 — removing the second reset is not robust

- **Statement:** A 20%-only reset policy lost two of three matched pairs and
  increased mean loss by `0.938469` relative to the 20%/60% schedule.
- **Status:** supported-bounded
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** the six raw rows do not validate or reconstruct the
  frozen gate.
- **Proof:** E043
- **Scope:** seeds 104–106, 1,800 seconds per arm. This does not claim that every
  topology benefits from a second reset; seed 106 strongly reversed.

## C04 — a third fixed reset has no promotion evidence

- **Statement:** Adding a fixed 80% reset was `0.050760` worse than the matched
  two-reset trajectory and reduced feasible density on the tested topology.
- **Status:** rejected-for-promotion
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** the raw trajectory does not reconstruct the reported
  minimum or comparison.
- **Proof:** E044
- **Scope:** one reused topology, seed 106; this does not reject dynamically timed
  third resets on fresh topologies.

## C05 — the tested moment-only event scheduler is rejected

- **Statement:** Replacing the fixed second state reset with the EXP-045 event
  scheduler lost all three fresh pairs and increased paired mean loss by
  `1.216818`.
- **Status:** rejected
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** raw replay changes any validity condition, win count,
  or mean delta.
- **Proof:** E045
- **Scope:** seeds 107–109, 300 seconds per arm. The tested action retained current
  parameters and reset moments; this does not reject dynamically timed archive
  reanchoring.

## C06 — archive reanchoring passed the small mechanism gate

- **Statement:** At fixed 60% timing, restoring the finite-feasible archive before
  the same full Adam reset won two of three fresh pairs and improved paired mean
  loss by `0.178501`.
- **Status:** supported-preliminary
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any of the 19 frozen validity/mechanism conditions
  fails, or raw replay changes the topology outcomes.
- **Proof:** E046
- **Scope:** seeds 110–112, 300 seconds per arm; the broader EXP-047 result is
  recorded separately rather than pooled into this screen.

## C08 — fixed archive reanchoring has a rescue-dominated observed effect

- **Statement:** In the ten-topology confirmation, fixed-60% archive reanchoring
  reduced mean loss from `2.007119` to `1.243757`, but won only five of ten pairs
  and failed the preregistered seven-win breadth condition. The observed gain was
  strongly skewed toward a few rescues; ten pairs do not establish a heavy-tailed
  population distribution.
- **Status:** mixed-rejected
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any frozen validity condition fails, or replay of
  the 20 raw rows changes the win count, means, or paired deltas.
- **Proof:** E047
- **Scope:** seeds 113–122, optimizer seed 47101, 1,200 seconds per arm. The mean
  delta was `-0.763362`, median delta `+0.000574`, and bootstrap upper 95% bound
  `-0.053179`; this is public-topology mechanism evidence, not a hidden score.

## C07 — negative loss is attainable but not typical

- **Statement:** The supplied current-format corpus contains independently feasible
  negative-loss designs, while only a small minority of rows/topology strings are
  negative.
- **Status:** supported-descriptive
- **Provenance:** ai-executed
- **Falsification criteria:** rebuilding the corpus statistics changes the sign or
  feasibility of the cited best design, or shows negatives are not sparse.
- **Proof:** EATLAS
- **Scope:** optimized saved designs, not timed optimizer trials or hidden seeds.

## C09 — the EXP-048 timing policy passed a preliminary screen

- **Statement:** With both reset actions held identical, the trigger-plus-80%
  fallback policy reduced the final-row mean from `2.230409` to `1.406156`, won
  two of three fresh pairs, and passed its frozen gate. The wins aligned with 80%
  trigger/fallback actions, while the 55% trigger lost; this supports delayed
  timing more clearly than selector efficacy.
- **Status:** supported-preliminary-qualified
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any raw row, pairing, trigger replay, reset action,
  fingerprint, or clock condition fails, or the gate no longer reconstructs two
  wins and paired mean delta `-0.824254`.
- **Proof:** E048
- **Scope:** seeds 123–125, optimizer seed 48101, 600 seconds per arm. One paid
  seed-123 fixed row preceded the final freeze and was rerun. Substituting the old
  fixed loss preserves two wins but changes mean delta from `-0.824254` to
  `-0.161665`. This is not a confirmatory or four-hour estimate.

## C10 — fixed 80% timing did not replace fixed 60%

- **Statement:** Moving only the second archive-copy/full-state reset from 60% to
  80% improved the five-topology mean by `0.141659` but won only three pairs and
  failed the frozen four-win breadth condition.
- **Status:** rejected-for-promotion
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** raw replay changes validity, win count, or mean
  delta.
- **Proof:** E049
- **Scope:** seeds 126--130, optimizer seed 49101, 600 seconds per arm.

## C11 — the archive20/archive60 candidate beat paired Adam at 20 minutes

- **Statement:** The exact strict-clock candidate reduced mean loss from
  `2.492913` to `1.577190` on ten fresh paired topologies, won 6/10, and passed
  its frozen mean/bootstrap gate.
- **Status:** supported-bounded
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any paired row, source identity, or strict-clock
  invariant fails, or raw replay changes the frozen gate.
- **Proof:** E051
- **Scope:** seeds 137--146, optimizer seed 51101, 1,200 seconds per arm. This is
  public-topology short-clock evidence, not an organizer four-hour score. The
  exact ZIP is local and distinct from uploaded submission 42.

## C12 — a mid-run optimizer-state reset has consistent small forked benefit

- **Statement:** After an exact shared ten-minute Adam prefix, resetting Adam at
  the current point improved all four tested ten-minute tails with mean paired
  delta `-0.175962`; archive reanchor plus reset improved 3/4 with larger mean
  delta `-0.338370` driven by one rescue.
- **Status:** supported-preliminary
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any fork fingerprint differs across arms or raw
  replay changes the reported losses.
- **Proof:** E052, E053
- **Scope:** seeds 147--150, one optimizer seed per experiment, 600-second prefix
  plus 600-second tail. This is causal action evidence, not an end-to-end policy
  estimate.

## C13 — EXP-054 retained archive20/archive60 with an evidence caveat

- **Statement:** After the exact incumbent prefix, current-point reset won one of
  five forks against archive reanchor, with paired mean delta `+0.407800` and
  maximum regression `+1.787155`; it therefore failed every numerical promotion
  condition and archive20/archive60 was retained.
- **Status:** supported-descriptive-qualified
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** replay changes the five paired endpoint losses or
  the frozen numerical gate. Strict-clock confirmation is explicitly excluded.
- **Proof:** E054
- **Scope:** seeds 151--155, optimizer seed 54101, 720-second prefix plus
  480-second tails. Parameter generation preceded logging, the gate did not
  mechanically validate clock order/full row identity, and local fork arrays are
  absent. This is failed-promotion evidence, not a fully strict-clock estimate.

## C14 — action value varies by trajectory, but descent alignment is insufficient

- **Statement:** In the six fresh exact-prefix forks, archive reanchor beat
  continuation on five topologies and reduced mean loss by `0.559083`, while one
  topology favored continuation. The frozen descent-alignment selector chose the
  lower-loss arm only 3/6 times and underperformed always archive by `0.056610`.
- **Status:** supported-descriptive-selector-rejected
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any accepted pair loses its shared fork/source
  identity, or replay changes the six losses, 5/6 archive win count, or policy
  means.
- **Proof:** E055
- **Scope:** seeds 156--161, optimizer seed 55101, 720-second prefix plus
  480-second tails. This supports conditional action value, not a validated
  controller, a four-hour effect estimate, or a submission change.

## C15 — typed endpoint transfer did not improve downstream optimization

- **Statement:** EXP-056's frozen typed-donor initialization won only one of five
  paired ten-minute topologies and worsened paired mean loss by `0.341469`.
- **Status:** rejected
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** row replay changes identity validity, base pairing,
  win count, mean delta, or maximum regression.
- **Proof:** E056
- **Scope:** seeds 162--166; this rejects the exact transport rule, not all
  topology-conditioned initialization.

## C16 — tested graph context did not beat the simpler role prior

- **Statement:** The EXP-057 graph-role head and EXP-058 topology-residual head
  both failed their topology-disjoint endpoint gates against role-only models.
- **Status:** rejected-representation
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** frozen CPU reports reconstruct passing breadth and
  mean conditions against role-only controls.
- **Proof:** E057, E058
- **Scope:** Differometor-30k size-3 endpoint reconstruction; no Objective calls.

## C17 — endpoint predictability did not imply optimizer improvement

- **Statement:** EXP-059/060 produced robust topology-disjoint endpoint priors,
  but EXP-062's confidence-gated materialization failed downstream breadth and
  worst-regression gates under the retained optimizer.
- **Status:** supported-negative-transfer
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** the CPU gates or the ten EXP-062 rows fail identity
  replay, or EXP-062 passes its frozen downstream gate.
- **Proof:** E059, E060, E062
- **Scope:** the exact static coordinate-wise role median and five ten-minute
  downstream pairs; no universal claim about initialization or meta-learning.

## C18 — existing action labels were insufficient for a learned selector

- **Statement:** Only six independent EXP-055 common-state pairs were available,
  with one continuation win; nested selection could not beat always archive.
- **Status:** rejected-data-sufficiency
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** the frozen EXP-055 source report or nested
  leave-one-topology-out replay changes the counts and policy means.
- **Proof:** E061
- **Scope:** EXP-055 labels only; this motivated new shared-state labels and did
  not establish that a selector cannot exist.

## C19 — EXP-065 rejects either action as a uniform policy

- **Statement:** Across five paired topologies, role-prior rescue won twice,
  archive reset won twice, and one best-feasible endpoint tied. Rescue-minus-
  archive mean delta was `-0.275701`, but worst rescue regression was `+2.166648`;
  the uniform-action lane closed and the selector-data lane opened.
- **Status:** supported-bounded-mixed
- **Provenance:** ai-executed, user-confirmed
- **Falsification criteria:** any of the 15 source-fingerprinted stages fails
  identity validation, or replay changes a label, the mean, or maximum harm.
- **Proof:** E065
- **Scope:** topology seeds 173--177, optimizer seed 65101, 360-second prefixes
  and paired 240-second tails. The independent sample size is five topologies.

## C20 — the observed cosine separator is posthoc development evidence

- **Statement:** The five EXP-065 labels are compatible with a zero threshold in
  the historical raw cosine, but this separation was observed posthoc. Raw positive
  cosine is ascent-like, `descent_alignment = -raw_cosine`, and the geometry is the
  last evaluated gradient/update leading into the fork.
- **Status:** supported-development-only
- **Provenance:** ai-derived, user-confirmed
- **Falsification criteria:** raw replay changes the recorded cosine sign, fork
  timing, or development labels.
- **Proof:** E065
- **Scope:** five development topologies only; frozen testing on fresh topologies
  is required before any generalization claim.

## C21 — EXP-067 freezes a hypothesis, not a controller

- **Statement:** EXP-067 deterministically froze the zero-threshold action rule
  with zero Objective evaluations, archive fallback, and no promotion authority.
- **Status:** completed-zero-evaluation-hypothesis
- **Provenance:** ai-derived, user-confirmed
- **Falsification criteria:** the preregistration is nondeterministic, uses an
  unauthorized feature, changes source hashes, or records an Objective evaluation.
- **Proof:** E067
- **Scope:** no selector was trained, EXP-066 was not run, and submission 48 was
  unchanged. Future resource choice and fresh-topology execution remain human decisions.

## C22 — replicated fresh-topology evidence rejects parallel-8

- **Statement:** Parallel-8 passed robust primary-improvement and throughput
  checks but failed the `+0.75` worst-harm bound and exact-repeat consistency;
  the family is stopped without a long gate or submission change.
- **Status:** supported-rejected-frozen-gate
- **Provenance:** ai-executed, independently recomputed, user-authorized
- **Falsification criteria:** any of the 14 manifested rows fails identity/hash
  validation or exact gate replay changes a frozen check.
- **Proof:** E075
- **Scope:** topologies 320--322, two optimizer seeds each, 600 seconds per arm,
  plus one same-pod repeat; not a four-hour hidden-score estimate.

## C23 — EXP-076 has no scientific outcome

- **Statement:** EXP-076 stopped in dependency setup with zero Objective
  evaluations; all NAAdam, reset, and population comparisons remain unevaluated.
- **Status:** supported-terminal-infrastructure-failure
- **Provenance:** exact-hash durable failure, user-authorized
- **Falsification criteria:** a valid scientific row exists or the setup
  failure/hash does not match E076.
- **Proof:** E076

## C24 — EXP-076R rejects public NAAdam and its reset increment

- **Statement:** Under the bound H100/runtime/evaluator, official NAAdam failed
  the replicated Stage-A promotion gate and archive20/archive60 resets harmed
  both primary states; conditional p2/p4/p8 remains unrun.
- **Status:** supported-rejected-frozen-gate
- **Provenance:** ai-executed, independently recomputed, user-authorized
- **Falsification criteria:** any of the nine manifested rows fails identity or
  hash validation, or exact gate replay changes the terminal decision.
- **Proof:** E076R
- **Scope:** two 270-second primary topology/optimizer states plus one exact
  repeated three-arm state; not a hidden-UIFO or organizer-baseline estimate.
