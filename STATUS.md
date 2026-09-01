# Current Learn2Design status

Last reconciled: 2026-08-31

## Competition

- Public round 1 is complete. The organizer reported by email on 2026-08-31
  that submission **48** scored **0.885837** and ranked **31st of 43**
  evaluated participants; the best reported score was **0.019674**.
- The public leaderboard was not yet published when the email was received.
- The evaluated artifact was Codabench **48**,
  `submission_candidate_archive20_archive60.zip`.
- Codabench's last locally recorded UI status remains the stale `Submitting`
  observation from 2026-08-18; the organizer email is the newer evaluation
  evidence.
- Submission 42 is the older `submission_candidate_prefix20_reset60.zip` and was
  not replaced or deleted.
- Round 2 dates and portal state must be reverified before any submission action.

The exact submitted artifact identity is frozen in
`submissions/current/manifest.json`.

The Round 1 result, retrospective questions, and next-task evidence contract are
recorded in
`research_artifact/evidence/reports/round1_frontier_gap_handoff_2026-08-31.md`.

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

EXP-063 completed a zero-evaluation protocol audit under earlier source
fingerprint
`1e7020f1a785f2383b285073869833df89612e87190d75d335a341a1c66cd641`;
it did not audit the final executed EXP-065 source fingerprint
`32e139a817076c28667f7b741682ff6d32b0b785b27581ef7b4acc3947c64405`.
EXP-064 then completed a source-matched H100 compatibility preflight with zero
pre-clock evaluations for the final fingerprint. EXP-065 produced five
independent paired topology labels at a shared fork:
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

The cutoff-67 source snapshot does not preserve exact executed source for EXP-056--062;
the similarly named untracked main-checkout paths are not imported
or presented as fingerprint-verified execution source. Frozen raw outcomes remain
authoritative. The raw snapshot includes the EXP-063 audit, final-fingerprint
EXP-064 preflight, EXP-065 campaign/progress/summary inputs, and EXP-067
preregistration without modifying completed campaign bytes.
