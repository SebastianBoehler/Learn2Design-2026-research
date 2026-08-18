# Current Learn2Design status

Last reconciled: 2026-08-18 17:17 CEST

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

## Latest experiment

EXP-054 tested archive reanchor versus current-point reset at the 60% action after
the exact incumbent prefix on topology seeds 151–155. Current-point reset won 1/5;
paired mean delta was `+0.407800` and maximum regression `+1.787155`. The frozen
decision was therefore `retain-archive-reset`.

Evidence caveat: EXP-054 did not mechanically satisfy every preregistered evidence
invariant. Parameter generation occurred before `objective.start_logging()`, the
gate report did not validate clock order/full row identity, and fork checkpoint
arrays were not synchronized locally. Treat EXP-054 as descriptive failed-promotion
evidence, not a fully strict-clock confirmatory gate. The caveat does not change
submission 48 because the submitted policy was already selected by EXP-051 and
EXP-054 did not promote a replacement.

## Operations

- No Learn2Design experiment is active or queued.
- All EXP-054 pods were reported stopped after execution.
- Do not query or touch latenttrace or unrelated infrastructure.
- Raw JSON is authoritative; W&B is secondary telemetry.

## Working tree

The checkout contains substantial uncommitted report, figure, and research-artifact
work from the first-round finalization. Preserve it and form a deliberate checkpoint
before any broad cleanup or movement of historical evidence.
