# Constraints and evidence boundaries

> **Note added December 11, 2026.** The competition rules below are as recorded in September 2026, when
> submission 42 was current. The final submission is 629 (`submissions/current/manifest.json`); repository and
> submission authority is in `AGENTS.md`. The evidence-class and negative-result definitions still apply.

## Competition rules

- Never modify or upload frozen submission 42 without explicit user authorization.
- Never upload to Codabench from this research workflow.
- Never access `objective._problem` in competition code. The organizers stated on
  2026-08-17 that private problem access is forbidden and a public topology accessor
  would be added.
- The organizers' interim response to the pre-clock ambiguity was: follow the
  official Adam procedure while they discuss the rule/example conflict. Each future
  gate must freeze its exact interpretation before execution.
- One official run retains one global best finite physically feasible design. A
  reset inside the run does not create another leaderboard trial.

## Evidence classes

- **Development:** useful for debugging or generating hypotheses; never a score
  estimate.
- **Shared checkpoint:** isolates a mechanism after a common prefix; never a
  standalone submission estimate.
- **Fresh paired:** supports causal comparison on new topologies at its tested
  clock.
- **Submission-clock:** standalone implementation respecting the frozen clock
  interpretation for that gate.
- **Hidden leaderboard:** only an actual organizer evaluation; none is inferred
  from public seeds.

## Negative-result language

A dead end means the exact implementation failed its frozen gate under the listed
topologies, optimizer seed, budget, and mechanism activation. It does not establish
that the entire method family is impossible. Reused-topology probes explain
mechanisms but cannot reverse a fresh-topology gate.

## Operational isolation

The research artifact contains no credentials and performs no remote operations.
RunPod pod IDs, billing checks, and sync barriers are provenance only. The active
Learn2Design pod and latenttrace are never selected by list position.

