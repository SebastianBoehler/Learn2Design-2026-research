# Qualification trace matching failure, October 10

**Later14:50 follow-up:** the human authorized correction and later full-budget
starts. [Fresh qualifiers and30 replacements are now admitted](corrected-cr-qualification-launch.md).
The original failed records below remain unchanged.

At **14:31:48 Berlin**,all30 eligible four-hour experiments RUN: ten L and
twenty MAL4-old/MAL5-new controls.29 allocations started14:23:19–14:23:49;
the final L request2953769 started14:27:50. Four-hour endpoints are estimated
around18:23–18:28 plus initialization/export overhead. No four-hour endpoint is
available yet. No registered experiment remains queued.

The other30 C/R/CR science requests are terminal CANCELLED and have verified
unreleased dispositions: **zero Objective calls**. Their own pre-authorized
controllers closed only their exact held requests after matching qualifications
failed. The heartbeat performed no cancellation, release, retry or source edit.
All30 remaining controller processes match their registered owner and command.

## Actual qualification outcomes

| Variant | Job | Terminal state | End, Berlin | Semantic verdict |
|---|---|---|---|---|
| C |2953703|FAILED1:0|14:22:01|Unqualified: observed batch order differs|
| R |2953708|FAILED1:0|14:22:40|Unqualified: observed batch order differs|
| CR |2953704|FAILED1:0|14:23:33|Unqualified: observed batch order differs|
| L |2953705|COMPLETED0:0|14:23:16|Qualified, locally replayed|
| MAL4-old |2953706|COMPLETED0:0|14:22:59|Qualified, locally replayed|
| MAL5-new |2953707|COMPLETED0:0|14:23:12|Qualified, locally replayed|

All six optimization payloads retained successful2100-second results. C/R/CR
failed afterward in the semantic verifier, not in optimization or Slurm admission.
These are changed-horizon engineering samples on one topology/optimizer seed;
they do not establish four-hour performance or comparative method quality.

## Proven verifier ambiguity

The frozen verifier matches each eight-candidate observation batch to the first
exact occurrence in retained Objective history. It then requires increasing
history positions. In all three failed variants, two batches are repeats of
earlier evaluations. Their exact parameters, losses and feasibility match both
history positions0/1 and642/643. The verifier chooses0/1 even after matching
the preceding two batches at640/641. It therefore falsely reports a reversal.

The first failed observation in each variant has a complete exact increasing
assignment640,641,642,643,… . All six observations per variant match with
unchanged values, feasibility and scored-time bounds. A local counterfactual
replay changes only matching to choose the next exact occurrence after the
previous batch. Every remaining frozen source/package/runtime/history/mechanism
check then passes for C, R and CR. This diagnostic used zero Objective calls.
It demonstrates a verifier defect; it does not change any frozen verdict or
FAILED allocation, and it does not authorize release or replacement submission.

## Retained evidence and next boundary

- [Exact latest snapshot](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T123127Z/snapshot.json)
  and [validated identities/states](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T123127Z/validated-state.json).
  [Terminal qualification/closure snapshot](../../../.journal/day-review-20261010/individual-dispatch/observations/20261010T122725Z/snapshot.json)
  supplied the locally retained raw.
- [Immutable local diagnostic](../../../.journal/day-review-20261010/individual-dispatch/batch-order-diagnostic-1431.json),
  including all candidate positions and counterfactual full verdicts.
- [Diagnostic source](../../../.journal/day-review-20261010/individual-dispatch/diagnose_batch_order.py).
- [Retained terminal cache](../../../.journal/day-review-20261010/individual-dispatch/terminal-cache/day-review-20261010-individual-63e1faa2/):
  six raw qualification histories, emitted traces, original semantic verdicts,
  identity/runtime/source receipts and30 validated unreleased science closures.

The executed source aggregate remains
`26f3796f66f9f129a46bf82cd9f3d842085a86228592260dde5eb08aab0fd410`.
The active monitor remains read-only. Correcting and deploying a future verifier
requires a fresh source/qualification authority, with failed attempts retained.
Healthy released experiments continue independently. Submission449 is unchanged.
