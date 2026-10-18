# Harness review and narrow repairs

September 27, 2026. GPT-6 Astra, ultra reasoning, independently reviewed additions
since `4d7fe32` at the worker, validation, telemetry and retention boundaries in
followup_wave, fresh_pair, fresh_panel and the current H/FU additions. Shared
persistence/lifecycle call sites were included. The reviewer was read-only;
the coordinating agent implemented the fixes below. No cloud actions occurred.

## Confirmed defects and repairs

### P2: Regular physical diagnostics sampled one population half

Each 16-chain wave has two eight-row gradient calls. Every 100th call selects
the same chunk, so regular version-2 records cover slots 8–15. Initial and
improvement captures do not turn that into an unbiased full-population sample.
This affected the interpretation of physical diagnostics, not the complete
Objective curve or the validated scalar endpoint.

The identical live implementations now import one
[shared observer](../../lab/campaigns/aux_capture.py). Version 3 alternates its
periodic block offset: calls100,201,300,401, covering both call parities at
approximately the previous write rate. This is sparse deterministic sampling,
not a synchronized full-population snapshot. Records label periodic, initial
and improvement selection and explicitly state post-call observation timing.
No Objective calls are added. Different writes can still perturb wall-clock
schedules; GPU overhead/performance has not been measured for this new version.

The verifier has an explicit version-2 branch for retained historical raw. It
does not relabel those records or infer missing data. Both old import paths are
preserved. Existing source-bundle manifests include `lab/campaigns/*.py`.
Previously deployed bundles retain their original observer bytes and fingerprints.

### P2: Valid scientific raw was rejected after a later allocation failure

`fresh_panel_fu.worker` snapshots raw hashes, writes `result.json`, validates,
then writes `validated.json`. The failed-allocation branch in retention excluded
only `result.json` from its inventory comparison. A failure after worker
validation therefore produced `failed raw inventory differs` solely because
`validated.json` was present.

[Retention](../../lab/fresh_panel_fu/retention.py) now validates the receipt
separately, including exact source, assignment and result SHA, then runs the full
scientific validator. Its status is `validated_raw_failed_allocation`; retained
Slurm state remains failed. Missing/invalid scientific evidence is not promoted.
The complete-success path and frozen historical receipts are unchanged.

## Verification

Both regressions were reproduced before their fixes. The cadence test observed
calls1,100,200,300,400, and the allocation test raised the exact inventory error.
After the fixes:

- **44 focused tests passed in34.67s** across auxiliary capture, F/U methods and
  infrastructure, final-result persistence, donor/power policies and fresh-panel
  validation. Tests include alternating coverage, separate improvement events,
  unchanged evaluator counts, legacy-v2 verification and tampered receipt rejection.
- All **eight actual retained F/U arms** passed their complete local source-bound
  validators with the shared version-2 reader.
- The exact retained arm0 raw was also passed through the failed-allocation path;
  it returned `validated_raw_failed_allocation`. This is a local failure-path
  check, not a claim its actual Slurm job failed.
- The panel analysis recomputed all16 curves and checked S control and U/F
  result/curve hashes. Its JSON records inputs and reproduction command.
- Current campaign catalog audit passed:11campaigns, no missing local evidence.
  The combined graph was rebuilt.
- Independent final code review found no actionable regressions. Updated document
  links, archived-context hashes and the analysis-script fingerprint also passed.

The focused command was:

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 .venv/bin/python -m pytest -q -o addopts='' \
  lab/tests/test_aux_capture.py lab/tests/test_fresh_panel_fu.py \
  lab/tests/test_fresh_panel_fu_infra.py \
  lab/tests/test_fresh_panel_result_persistence.py \
  lab/tests/test_followup_faithful_donor.py \
  lab/tests/test_followup_power_redistribution.py lab/tests/test_fresh_panel.py
```

No fresh GPU lifecycle or four-hour run verified the new observer. Full `make
audit` was not run: system make/git require Xcode licence acceptance on this
laptop. The focused tests and catalog audit/build were invoked directly through
`.venv/bin/python`; Git inspection used GitHub Desktop's bundled executable.

## Simplification and outstanding work

STATUS shrank from620 to130lines; the guide from373 to200. Exact originals and
hashes are [archived](../history/archive/context-20260927/README.md). Current guidance
corrects stale427 status, comparator selection, official-versus-discretionary
gates and the false S/H initialization explanation. A dated correction annotates
the historical pre-F/U reasoning rather than hiding it.

Eight F/U files duplicated followup_wave exactly. Only the observer being fixed
was extracted; broad optimizer consolidation would increase pre-deadline risk.
The next campaign should share lifecycle boundaries and add only its policy and
protocol. A generic plugin/configuration framework is not needed for this fix.

The full worker→result→validator→allocation-result pipeline is not covered by
one end-to-end local test. Existing tests cover persistence/finalization and
validation boundaries separately; real retained data covers the fixed retention
path. Before dispatching a new candidate, its exact source bundle still needs
its own finalization/interface smoke. This is a concrete readiness condition.
Include `lab/tests/test_aux_capture.py` in that campaign's explicit prelaunch test
list; the existing frozen campaign lists predate this new regression suite.

Post-task simplify-and-harden pass:

```yaml
simplify_and_harden:
  scope: current-task changes only
  applied:
    - shared corrected observer with preserved import paths
    - explicit failed-allocation receipt validation
    - skip null losses when deriving feasible curves
  preserved:
    - deployed source bundles and raw
    - historical gate outcomes and unrelated working-tree changes
  verification: focused tests and actual retained raw validation
  flagged:
    - new GPU observer cost and full worker lifecycle remain unmeasured
  budget_exceeded: false
  review_followup_required: true
```

Repo-local learning: review the complete finalization boundary and sampling
schedule before interpreting a richer telemetry stream as broader evidence.
No global memory, submission, commit or remote resource was modified.
