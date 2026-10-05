# Evidence coverage and remaining gaps

October 1, 2026. Scope is all available local evidence roots, with explicit deep
reconstruction of decision-relevant cohorts. File inventory is not a claim to
have manually read every sample or replayed every simulator transition.

The [new ledger](../../../run_data/final-round-groundwork-20261001/coverage.json)
rechecks every one of September 30's 150 complete raw histories, then adds the
six October 1 N/NR histories. All raw SHA-256 values and timely per-member feasible
minima match. There are **156 distinct complete histories / 32 recorded bases**.
These are evidence counts, not 156 independent topologies or uniformly finalized
experiments. Earlier failed/provisional finalization statuses remain explicit.

| Scope | Fresh check | Interpretation limit |
|---|---|---|
| Local ignored evidence | 60,572 filenames across 130 run_data/.weco roots at initial snapshot | Includes retained copies, source, checkpoints and reports; not experiment count |
| Earliest A100 work | Ten original rows; all four 300/600s candidate/control pairs reconstructed | Original summaries lack full arrays and separate optimizer-seed records |
| Frozen early archive | All 1,184 manifest members hash-correct; 43 gate records, 42 unique contents; straightforward paired loss summaries recalculated | Some gates are repeated copies; source/runtime/fork gaps remain |
| Weco proxy / EXP000–105 | Available roots inventoried; dated three-part September 9 retrospective reread; targeted raw checks by systems/physics | Proposal search, short screens, unrun conditional stages and numbered experiments differ |
| September complete histories | 150 raw histories across 29 bases rehashed and reconstructed | Reused cases, repeats and adaptively selected cohorts remain dependent |
| October 1 N/NR | All 241 retained files / 44,015,480 bytes; 54 source-manifest files; six raw/start/endpoint/validator agreements | Exact retained inventories, not a new remote inspection or H100 replay |
| October 1 CPU forecasting | Nine prefix/timestamp/rule/target cells plus 33 frozen historical labels independently reconstructed | Three new bases and correlated cutoffs; unchosen interventions absent |
| Official Round 2 | All 366 release files; 600 endpoints, 3,600 checkpoints, 60 means | Ten shared topologies; intermediate checkpoints can be upper bounds; competitor sources absent |
| Donor corpus | HDF5/canonical NPZ correspondence, 29,650 rows, 12,437 exact strings, lineage and concentration rechecked | Selected optimized endpoints; physical-equivalence groups and original sampling law unresolved |
| Executed source / Git | Seventeen historical archives / 1,060 memberships; 327 commits plus current tracked/untracked changes | Execution source outranks current filename; commit time is not execution time |
| Proposed new panel | Four public contexts, zero evaluations, distinct bases, no exact history/donor overlap | Outcome-blind development, not future independent confirmation |

The older cohort breakdown remains in the
[September 30 coverage ledger](../review-20260930/coverage.md). Its scope is
preserved rather than claiming that all earlier short experiments became full
budget evidence. The new [inventory](../../../run_data/final-round-groundwork-20261001/inventory.json)
lists every available filename, including ignored roots omitted by ordinary rg.

## First-run lesson, rechecked

The Weco step-30 candidate's three held-out 300s pairs improve the mean by
about .0398, but its reserved 600s pair worsens loss by about .0985. This supports
the original proxy-transfer concern on those cases/horizons. It does not establish
four-hour failure of schedules generally. The stronger public recipe later wins
six complete four-hour pairs against old48; its gain is externally attributed.
See [first-run reconstruction](../../../run_data/final-round-groundwork-20261001/first-a100.json)
and [systems review](evolution.md).

## Gaps that change interpretation

- Missing full state, parent coordinates and spectra around late discoveries
  prevent a physical explanation of October 1 O2 from scalar traces alone.
- EXP056–062 executed-source closure remains missing; present similarly named
  code cannot repair it. Early clock/runtime comparability is uneven.
- EXP079/080's missing current-start 240s action and changed action sets prevent
  the old horizon explanation from being causal evidence.
- Short EXP090/stalled-chain results describe their executed policies and costs;
  they do not reject all full-budget allocation or pause/resume methods.
- Repeated topology strings and selected donor endpoints do not supply unchosen
  action labels, known action probabilities or complete continuation states.
- Hidden topology distribution, organizer-repaired S bytes, H100 transfer and
  official-container behavior remain unverified. No new Round 3 score is claimed.
- The living paper still declares September 28 coverage; its incumbent and
  unlaunched-campaign paragraphs predate N366 and these completed panels. Update
  its supported narrative before final report preparation; it is not this schedule.
- Broad inventory is complete at its declared snapshot; scientific scrutiny of
  each early raw sample, every archive transition and all physical equivalences
  remains selective. The proposed campaign explores two architectures, not the
  entire reopened legal design space.

## Reproduction

These commands read retained evidence and write only new derived review outputs:

```bash
.venv/bin/python lab/analysis/final_round_coverage_20261001.py
.venv/bin/python lab/analysis/final_round_early_20261001.py
.venv/bin/python run_data/final-round-groundwork-20261001/physics-audit.py
.venv/bin/python run_data/final-round-groundwork-20261001/optimization-audit.py
.venv/bin/python run_data/final-round-groundwork-20261001/evolution-check.py --output /tmp/evolution-recheck.json
.venv/bin/python run_data/final-round-groundwork-20261001/skeptic-audit.py
```

The first two commands are the parent checks. Persona scripts have their own
declared output paths and scope. Preserve existing September 30 outputs and raw.
