# Current Learn2Design status

Last reconciled: 2026-08-26

## Competition

- Current phase: Public round 1 — August; ends 2026-08-27 01:59 CEST.
- Current submission: Codabench **48**,
  `submission_candidate_archive20_archive60.zip`.
- Last observed status: `Submitting` — organizer-controlled evaluation is pending.
- Submission 42 is the older `submission_candidate_prefix20_reset60.zip` and was
  not replaced or deleted.
- The Results tab contained no published leaderboard rows at the last check.

The exact submitted artifact identity is frozen in
`submissions/current/manifest.json`.

## Selected policy

Clipped Adam at learning rate 0.2, preserving the best finite feasible archive,
with archive reanchor plus full Adam reset at 20% and 60% of the scored clock.

EXP-051 is the strongest submission-facing public-topology evidence: candidate
mean `1.577190` versus Adam `2.492913` over ten 20-minute topology pairs, six wins,
and paired mean delta `-0.915723`. This is not a four-hour hidden-score estimate.

## Latest experiments

EXP-056--062 tested the topology-initialization branch. Typed-donor transfer and
richer graph/topology-residual endpoint models were rejected. EXP-059/060 found a
topology-disjoint endpoint signal, but EXP-062 rejected its static downstream use:
the confidence-gated role prior won 2/5, had paired mean delta `-0.236713`, and
incurred `+3.361586` worst harm. EXP-061 also found the six older common-state
labels insufficient for a learned selector.

EXP-063 completed the zero-evaluation action-label audit, and EXP-064 completed a
source-matched H100 compatibility preflight with zero pre-clock evaluations.
EXP-065 then produced five independent paired topology labels at a shared fork:
two `role-prior-rescue` wins, two `archive-reset` wins, and one best-feasible-loss
tie. Mean rescue-minus-archive delta was `-0.275701`, but the worst rescue
regression was `+2.166648`. The uniform-action lane is closed; the selector-data
lane is open. EXP-066 was the conditional two-topology extension and was not run.

EXP-067 used zero Objective evaluations to freeze a posthoc candidate rule from
those five development topologies. Raw positive cosine is ascent-like;
`descent_alignment = -raw_cosine`; the geometry is the last evaluated
gradient/update leading into the fork. The zero threshold is posthoc and needs
frozen testing on fresh topologies. There is no trained controller, and submission
48 is unchanged.

## Operations

- No Learn2Design experiment or cloud resource is active or queued in the frozen
  campaign state; this crystallization task performed no live infrastructure query.
- EXP-065 is complete and records `ran_extension: false`; EXP-067 is a local,
  zero-evaluation hypothesis freeze.
- Do not query or touch latenttrace or unrelated infrastructure.
- Raw JSON is authoritative; W&B is secondary telemetry.

## Working tree

The exact executed EXP-056/062 source remains preserved as historical evidence;
its old launch manifests must not be regenerated or reused to relaunch those runs.
The cutoff-67 snapshot adds the audited EXP-063--067 source and raw policy
preregistration without modifying completed campaign bytes.
