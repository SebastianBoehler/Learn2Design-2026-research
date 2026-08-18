# Current Learn2Design status

Last reconciled: 2026-08-18 21:35 CEST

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

EXP-055R prospectively tested a one-feature archive-versus-continuation selector
after the exact incumbent prefix on topology seeds 156–161. Archive reanchor won
5/6 pairs: always-archive mean loss was `1.257049`, always-continue was `1.816131`,
and the frozen descent-alignment selector reached `1.313659`. The selector was
correct 3/6 with mean regret `0.059818`; seed 159 was a genuine continuation win.
This supports topology/trajectory-dependent action value but rejects descent
alignment alone as a promoted controller. EXP-055R is descriptive and does not
change submission 48.

The first EXP-055 attempt was invalidated by non-finite diagnostic serialization;
EXP-055R restarted every scored row from scratch after a finite-or-null fix. One
main shard and one extension host failed operationally; incomplete paths were
archived and seeds 158–159 were recomputed fresh. All six accepted pairs share
their exact fork fingerprints and frozen campaign source fingerprint.

## Operations

- No Learn2Design experiment is active or queued.
- All EXP-055/EXP-055R pods were verified stopped after execution.
- Do not query or touch latenttrace or unrelated infrastructure.
- Raw JSON is authoritative; W&B is secondary telemetry.

## Working tree

The checkout contains substantial uncommitted report, figure, and research-artifact
work from the first-round finalization. Preserve it and form a deliberate checkpoint
before any broad cleanup or movement of historical evidence.
