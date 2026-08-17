# Final implementation review — 2026-08-17

This was a read-only adversarial review of submission 42, the later strict-clock
optimizer cores, experiment gates, and the campaign atlas. Findings are ordered by
severity. `P1` blocks calling submission 42 safely prize-eligible; `P2` and `P3`
are research/reporting defects rather than proof that completed raw results are
invalid.

## Findings

### P1 — submission 42 performs target-dependent initialization before logging

- Source: `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/submission_candidate_prefix20_reset60/submission.py:31`
- Rule: `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/docs/submission.md:77`
  and `:134`.

The exact source archived in submission 42's ZIP calls
`obj.random_params_unbounded()` and initializes optimizer state from those target-
dependent parameters before `obj.start_logging()` at line 49. Current rules say
Objective random samples or derived instance information used to improve candidates
must occur after logging and list pre-logging objective interaction as a
disqualification criterion.

This does not prove that Codabench will reject the artifact, but it blocks treating
ID 42 as a safely compliant final submission. Do not silently alter the frozen ZIP.
Build a new strict-clock candidate for any future upload and keep all topology
access, base generation, mapping, inference, and optimizer initialization after
`start_logging()`.

There is an organizer-side documentation conflict: the current official
`learn2design/example_algorithms/adam_gd.py:31-42` also samples and initializes
before logging. Submission 42 is therefore consistent with the example but not the
newer explicit rule text. Ask the organizers to clarify, but engineer against the
stricter rule meanwhile.

### P2 — the historical harness conflates topology and optimizer seeds

- Source: `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/run_optimizer.py:121`
- Example: `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/exp043_second_reset_ablation/runner.py:132`

The harness uses the same integer for `UIFOProblem(topology_seed=seed)` and optimizer
randomness. Paired A/B deltas remain valid because paired bases match, but the data
cannot separately estimate topology heterogeneity and optimizer stochasticity.
Future artifacts must record separate `topology_seed`, `optimizer_seed`, and
`base_hash` fields.

### P2 — multi-arm causal reset gates were omitted from atlas gate effects

- Source before correction:
  `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/analysis/campaign_atlas/metrics.py:80`

EXP-030 and EXP-033 contain two continuation controls plus a full-reset candidate.
The prior atlas only inferred arms for two-arm reports, so those decisive gates had
zero pairs and disappeared from the paired-effect summary. The atlas now uses the
per-seed median of the two continuation replicas as the control for these causal
fork reports. A focused regression test covers the schema.

### P2 — fingerprint gates compare arms to each other, not preregistration

- Source: `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/exp043_second_reset_ablation/summarize.py:57`

`single_frozen_fingerprint` passes when all arms share any non-null fingerprint; it
does not compare with preregistered `609b0c43c8423313`. EXP-041/042 use the same
pattern. Completed evidence is intact: all checked arms match their actual frozen
fingerprints. Future summarizers should accept an expected fingerprint constant and
fail closed on mismatch.

### P3 — atlas previously treated missing retention evidence as true

- Source before correction:
  `/Users/sebastianboehler/Documents/GitHub/Learn2Design-2026/.weco/overnight_a100/analysis/campaign_atlas/catalog.py:189`

The prior default overstated validation coverage and missed EXP-029's
`retained_finite_feasible_incumbent` spelling. The catalog now emits unknown for
absent evidence and recognizes all three historical field names. This did not
change loss aggregates.

## Verified sound

- Later strict-clock EXP-037/041/042/043/044 optimizer cores create target-dependent
  bases and Adam state after `start_logging()`.
- Feasible incumbents are copied rather than aliased, and scores were independently
  reconstructed from Objective histories.
- Current paired base hashes and source fingerprints match.
- Submission 42's ZIP has the required root files, one algorithm class, and no
  forbidden Differometor import; the timing defect above remains decisive.
- Focused campaign review tests passed: EXP-041/042 `15/15`, EXP-043 `19/19`.
- Rebuilt atlas ingestion tests pass `7/7`; atlas contains 243 runs, 88 groups,
  and 24 gates, including corrected EXP-030 and EXP-033 effects.

## Decision

Do not use submission 42 as the final artifact. Do not rewrite historical raw JSON.
Carry the strict-clock construction from the later experiments into the next clean
candidate, fix expected-fingerprint validation before new gates, and split topology
from optimizer randomness in all future evaluation protocols.
