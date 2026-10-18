# Round 2 assessment and remaining week

September 6, 2026. Based on canonical STATUS, frozen EXP082/088–092 evidence,
and the transferred monitoring handoff. No new campaign, upload or publication
is authorized by this document.

## Current assessment

There is no defensible numerical top-ten probability. The only verified
leaderboard result remains submission 48 in Round 1: 0.885837, rank 31/43.
Single public-topology losses around 0.44 are not comparable to a hidden
10-topology mean. A100 40GB experiments are a hardware proxy for H100 80GB.
The rank4/rank14-associated public repositories are not hash-proven copies of
the exact leaderboard ZIPs.

| Evidence | What it establishes | Decision |
| --- | --- | --- |
| EXP082 | Relay lost all three full pairs; mean delta +0.482575 | Stop this relay |
| EXP088/089 | Shared-prefix branching won once and lost once | No reliable advantage |
| EXP090 | Adaptive replacement lost both pairs; mean delta +0.083914 | Stop this allocation rule |
| EXP091 | Local 0.444933 vs wide 0.829313 on topology376 | One diagnostic pair; no general breadth claim |
| EXP092 lane A | Harness aborted recovered warmup before scored evaluations | Infrastructure failure, no rank4 result |
| EXP092 lane B | Running at the September6 14:14 CEST capture | No completed comparison yet |

The idea of preserving diverse regions and deepening promising branches remains
plausible. The tested rules have not made that idea competitive. The most useful
next evidence is a faithful complete reference recipe, including its corpus
starts, screening and diversity mechanisms. Another small reset variant does
not resolve the missing reference baseline. A learned controller or EBT program
would add training and validation requirements that are not justified this week.

## Surgical correction and replacement boundary

The future-only `lab/public_reference/phases.py` recognizes the native
`screen warm failed, fallback ` diagnostic as a recovered warmup attempt.
The native retry to batch8 is synchronous, before `start_logging`; if it fails,
its exception exits the algorithm. Every other failure message still fails
closed, as do unsuccessful status, missing donors and incomplete scored budget.
The worker and independent validator use the same interpretation.

Tests cover the exact48.17GiB diagnostic, a successful32-to-8 retry reaching the
actual worker log hook, an unsuccessful retry preserving a failed row, and all
other known mechanism failures. These are local tests, not a GPU rerun. The
deployed worker and frozen archives remain unchanged. The corrected future
harness is integrated into main under the subsequent user push authorization.

Lane B can still produce control and rank14 evidence before reaching its risky
rank4 arm. Preserve it unchanged. Completing the six-row matrix requires renewed
permission for a freshly frozen topology377 three-arm lane; a failed topology378
rank4 row would separately require replacement. Both would use the corrected
harness with unchanged native recipe bytes and fresh deployment identities.
No replacement, cancellation or retry has been launched or scheduled.

## Conditional week plan

1. **September6–7:** retain laneB evidence and finish its terminal validation.
   Repair is locally ready; resolve replacement authorization explicitly. If
   reference execution cannot be completed, report an incomplete matrix rather
   than selecting from missing comparisons.
2. **September7–8:** compare the strongest complete recipe against at most one
   mechanistically justified change on fresh matched topologies. If results are
   mixed, replicate; do not keep adding search mechanisms. Preserve native
   diversity and informed starts before testing selective deepening.
3. **September9,18:00CEST:** freeze one candidate and exact artifact identity.
   Reserve40scienceGPUh for five untouched four-hour candidate/reference pairs.
   This is a proposed confirmation budget, not launch authorization. Do not tune
   on confirmation outcomes; allow no promotion when a preregistered gate fails.
4. **September10–12:** confirm, review provenance and package the exact candidate.
   Any H100 transfer needs separate authorization and runtime gates. Keep the
   artifact review-ready by September12,noon.
5. **Submission:** the last verified portal deadline was September13,13:59CEST
   (checked September4). Recheck before any upload. No upload is authorized.

If the reference or confirmation gates slip, narrow the research claim and keep
the last validated artifact. There is no promise that additional compute will
produce top-ten performance.

## Measured visualization outcome

See [the measured replay guide](../explainer/concept-lab/MEASURED.md). Actual topology376
was reconstructed with zero Objective evaluations and an exact base-hash match.
EXP091 provides measured loss curves and12sparse vectors across three phases.
PCA retains77.08% of their variance; it does not reconstruct a path or surface.
EXP092 exposes count/time progress, with full loss traces only at arm completion;
parameter and gradient trajectories are absent. This limitation remains visible.

The separate future telemetry writer is unused by current campaigns. Local
host-copy/persistence benchmarking is documented; GPU overhead is unmeasured.
A later shareable contribution should include the export schema, projection
basis, source-row hashes, failure behavior and these limitations. Nothing has
been published.
