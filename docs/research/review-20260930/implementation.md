# Read-only implementation assessment

September 30, 2026. Parent-agent review of current source, selected tracked
working-tree diffs, and the exact frozen N/R/S packages. Scientific reviews were
delegated separately; this implementation assessment was not delegated.

**No findings:** no reproducible introduced defect met the review threshold in
the inspected scope. This is a limited regression assessment, not a certification
of the entire repository, official-container execution or H100 qualification.
Historical failures and scientific attribution limits remain consequential.

## Reviewed scope

| Surface | What was inspected | Verification / limitation |
|---|---|---|
| N/R/S packaging | Entry lifecycle, source copying, frozen member manifests, failure propagation, exact selected source bytes | All 19 scientific identity members in each ZIP verified; N ZIP equals current submission manifest |
| Reset-age method | State advance/clear, mixed 8+8 clocks, text patch anchors, source injection | Existing contract tests; scalar/vector arithmetic and changed trajectories are scientific limitations, not established regressions |
| R/C/U refinement | Full variant implementation, archive/state handoff and evaluation allocation | R returns best points with no optimizer state; C/U carry first-rung moments within refinement; main search initializes fresh moments |
| Generic experiment runner | Lifecycle, timing, per-member physical feasibility, complete retention before scoring/finalization | Existing scoring tests exercise signed losses, late values, nonfinite values, missing feasibility and equal-case repeat aggregation |
| Round 3 worker/validator/driver | Extraction/import, zero-evaluation admission, observers, durable result/raw retention, manifest/base/runtime checks, controller ownership | Existing contract tests; no actual scheduler action, remote inspection or official container run |
| Fresh-panel fixes | Tracked validator/worker changes, strict result-persistence module, optional telemetry normalization | Existing persistence tests pass; historical failed raw remains failed under its frozen validator |
| Auxiliary capture | Current parity-balanced version 3 and retained version 2 compatibility | Existing aux tests pass; these observations cannot substitute for Objective's timely admitted history |
| Public reference | Main optimizer lifecycle, moments, selection/kicks, fixed knobs, public-context alias, relevant warmup paths | Targeted reading of the inherited large asset; not exhaustive branch review |

The selected retained source copies and hash receipts are under
[review source](../../../run_data/review-20260930/source/). The current submission
is N366, SHA-256
`3a12230a9f149048fdf963b98a527f5e7787a808b8da8e7cba6f6b6b075c2e96`.
The adapted S comparator differs from historical submission 213. Results against
that S measure the adapted comparator, unless an exact older package is named.

## Verification completed

Two focused local pytest invocations passed **104 tests** (54 plus 50), covering:

```
lab/tests/test_round3_package.py
lab/tests/test_probe_allocation.py
lab/tests/test_reset_age.py
lab/tests/test_experiment_scoring.py
lab/tests/test_round3_worker.py
lab/tests/test_round3_admission.py
lab/tests/test_round3_driver.py
lab/tests/test_fresh_panel_result_persistence.py
lab/tests/test_aux_capture.py
```

Command prefix: `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q
-o addopts=''`. These are isolated analytic/contract fixtures, not new UIFO
experiments. Test success does not establish official runtime performance.

The current upstream **static** submission validator accepted the exact N ZIP,
with seven warnings: four private-attribute heuristics on a locally constructed
`_optimization_pairs` alias populated from public context, and three ignored
organizer-managed dependency specifications. Targeted source reading found the
alias is not an Objective-private read. Static validation does not resolve
installation, GPU memory, compilation or full-budget execution.

The pinned validator and official documents are recorded in
[upstream receipt](../../../run_data/review-20260930/upstream/receipt.json).
The full repository audit passed 1,821 tests plus artifact validation, doctor,
campaign audit and compilation. Commands, counts and remaining limits are in the
[verification receipt](../../../run_data/review-20260930/verification.json).

## Historical defects versus current gaps

The [evolution review](evolution.md) binds actual errors to receipts and repairs:
recovered warmup text misclassified as fatal, Slurm duration normalization,
transport versus worker failure, parent GPU memory probes, and directory ownership
collisions. They explain earlier operational losses; they are not automatically
defects in the current source.

Two late failures are especially informative:

- FRESH-PANEL completed four full S curves but its frozen validator accessed a
  missing `problem_spec` identity key. The current validator instead checks the
  recorded base identity; the historical failed verdict is preserved.
- H case 1 completed its curve, then strict JSON finalization failed on nonfinite
  optional telemetry. Current telemetry uses `None` for missing predicted gain,
  and failure persistence is tested. That does not retroactively manufacture a
  finalized H result.

The remaining operational gap is an inexpensive **combined producer-to-consumer
fixture** using the actual context/import, extraction, optional empty telemetry,
validator, durable finalization and next-stage admission. Individual unit tests
previously missed mismatched assumptions at those seams. This is a later-phase
test proposal, not an implementation change made during this review.

## Semantic distinctions that should survive cleanup

1. A best-point archive is not complete continuation state. Parameters, moments,
   correction ages, RNG/controller history and elapsed budget jointly determine
   the next action. R's point-only handoff is its recorded policy, not an
   accidental loss of state inferred by this review.
2. The inherited candidate-screen distance weights **logit differences** by
   inverse physical-bound width. Subtracting the lower bound cancels in pairwise
   differences; this does not become physical distance. Earlier unweighted-logit
   comparisons exist. Label the metric precisely before attributing a result to
   “physical diversity”; no new metric was implemented here.
3. The current official public-context permission supersedes conservative old
   comments. Dated legality, lifecycle requirements and method-specific choices
   need separate names; a wrapper's fixed candidate count is not an API limit.
4. Byte identity is exact. Numerical reconstruction tolerance and measured
   execution variability are separate concepts. Sunday's 1–2 ULP reconstruction
   discrepancies do not explain its endpoint harms, nor justify changing raw.

No existing implementation was edited, no deletion or cleanup was applied, and
no commit, resource operation, scientific experiment or submission action was
performed in this review.
