# Originality constraint and source provenance

September10 11:48 update: [Submission-first decision](2026-09-10-submission-first.md)
supersedes earlier successor and delivery priorities below. Approximate native rank4
performance plus a large improvement over submission48 is required; strict
rank4 superiority is a stretch goal. Old-submission improvement alone is insufficient.
Running experiment gates and honest source attribution remain unchanged.

Updated September 8, 2026, 21:05 CEST after the user's explicit clarification.
This decision supersedes earlier public-native fallback, geometry nomination,
public-package preparation and automatic geometry384 follow-up instructions.

## Clarification: build on principles and our evidence

The user confirms this was the intended direction from the beginning: the public
method demonstrates an attainable benchmark and provides principles to understand.
Combine those lessons with our experiments, insights and data to develop a
substantive contribution, then demonstrate its incremental value against that
benchmark. This does not require reinventing every component or starting over.

Shared standard algorithms and attributed research principles can be part of our
method. The criterion is an identifiable contribution and evidence for its value,
not how many lines differ. The current one-expression ablation has not by itself
established that contribution, but its mechanism can inform a larger hypothesis.
Keep attribution explicit; do not claim the reference's existing gain as ours.

Use the existing evidence to prioritize a specific decision rule for where to
start and how to allocate remaining search time. Our historical archive/rescue
results and geometry/scaling findings are inputs to a hypothesis, not guaranteed
compatible improvements. Test the proposed contribution against the complete
reference, then ablate it from the combined candidate at the same time budget.
Keep final untouched confirmation separate. A learned search-value policy remains
a research direction: current traces do not supply reliable counterfactual labels.

Existing runs and the morning review remain useful. The follow-up decision must
consider its value for this contribution and the Thursday deadline, rather than
treat public ancestry or patch size as a reason to discard useful research.

## What native means

The reference is public rank-four-associated research code, reproduced as a
benchmark. Its identity has not been proven equal to the private ranked ZIP.
`run_data/exp092/reference/rank4.py` has SHA256
`0e4c2eb39e60c3e1082b68064469c1b9af8527616f6fbe7048ede7c7dc94fc56`.
The compatibility copy has SHA256
`54feb6fd8c3227ac9cd36fa03493ba147f219163fb17cfeea929e29670c942f3`.
Changes adapt private objective metadata and timing access to the public API;
they do not constitute our own optimizer design.

`lab/public_reference/logit_diversity.py` changes exactly one source expression:
`Cn = (C[cand] - lb_s[None, :]) / rng_s2[None, :]` becomes `Cn = C[cand]`.
The rest of the public method is reused. This is a direct derived ablation,
not an independently developed method. Neither version is eligible as our
submission under the user's requirement: use research as inspiration, not a copy.

The six-pair mean loss reduction from 1.358453 to 0.275398, approximately79.73%,
is evidence for the external reference versus our old submission. It is not
an improvement we invented. Our experimental harness and controlled ablations
are research contributions; they do not transfer authorship of the reference.

## Operational decision

- Preserve all already deployed EXP101, EXP102 and EXP104383 benchmark runs,
  their fixed bytes and scientific gates. No released job is cancelled.
- Passing a geometry gate supports a mechanism finding only. It cannot nominate
  the copied method, with or without the one-expression change, for submission.
- Keep the September9 around09:00 review. Defer the unsubmitted geometry384
  follow-up pending a revised own-method plan;13:15 is no longer a scheduled
  or automatic expected finish. The current temporary lane still ends once.
- Audit our existing optimizer and prior findings, then define a substantive
  own contribution and implementation with explicit attribution. Renaming or
  reimplementing the same public recipe is not sufficient on its own.
- Protect40scienceGPUh confirmation and12GPUh overhead. Do not spend confirmation
  on an ineligible copy. Freeze a real eligible candidate and exact protocol first.
- Wednesday15:00 freeze and Thursday20:00 delivery remain targets. There is no
  validated independently developed candidate at the public reference's level
  yet; the earlier readiness assurance depended on an ineligible fallback.
- Submission48 remains the current recorded submission. No new ZIP has been
  uploaded or authorized for upload. Do not change its manifest.

The existing overnight heartbeat has been updated to enforce this constraint,
retain the morning review and reassess the own-method path before new launches.
