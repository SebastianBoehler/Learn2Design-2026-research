# FRESH-PANEL-H-001: H-only continuation on four frozen public cases

Frozen September 26, 2026 before any H scoring. The user explicitly requested
the cancelled follow-ups again after FRESH-PANEL-001's four S controls completed
their 14,400-second scoring but failed in post-run validation. This is a new
campaign with four H arms; no old job is retried, resumed or modified.

## Matched question and decision

Run the unchanged H source-power redistribution policy on the exact four
public 3×3 topologies, optimizer seeds, proposal seeds and base hashes already
frozen by [FRESH-PANEL-001](../fresh_panel/preregistration.md). The H indices
are 1, 3, 5 and 7 in that protocol. Match each to its independently audited
complete S control in `controls.json`. The only source change to the original
science bundle is a post-run validator correction and its test; all other
original bundled bytes must match the original manifest. H uses one A100 and
14,400 scored Objective seconds per case. The primary endpoint is H minus S
best physically feasible loss, lower better. Report each pair, equal-case mean,
worst harm, complete curves, feasibility and runtime. Do not alter H after an
outcome or automatically replace submission 213. Any gain is public A100
transfer evidence, not hidden Round 3 or H100 validation.

## Frozen control lineage

The four original S jobs ended `FAILED 1:0` solely after scoring, when the
post-run validator requested a nonexistent `identity.problem_spec`. Their
`result.json` rows each report success, full scored time and feasible endpoint;
the independent [failure retention receipt](../../run_data/fresh-panel/failure-retention-20260926.json)
checks source, assignment, base, method fork, clock, curve, raw hashes and aux
arrays. The corrected validator must pass all four retained directories before
any H submission. `controls.json` binds the old source, receipt SHA, base-file
SHA, exact result hashes and losses. This is a cross-allocation comparison:
runtime provenance and shared-node load must be reported, and no bitwise
trajectory identity is asserted.

## Execution and stop boundary

Only `mlcloud-galvani`, cluster `galvani`, user `gfh527`, account `gehler`,
partition `a100-galvani`, QOS `normal`. Four independent lanes, each with a
five-minute zero-Objective smoke followed by one H science job through exact
`afterok`. Each science allocation requests one A100, four CPUs, 32 GiB and
04:35:00; at most four run concurrently. Maximum requested allocation is
18h40m GPU time including smoke envelopes. Fail closed on identity, source,
runtime, feasibility, validation or scheduler mismatch. No automatic retry,
requeue, cancellation of released jobs, Codabench action or remote cleanup.
Retain full source-bound raw and exact terminal accounting for every outcome.
