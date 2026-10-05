# Concrete cleanup and guidance proposals

This initial review applied **no cleanup, deletion or existing implementation
change**. Candidates below have evidence and a bounded later-phase success check.
They concern current retrieval surfaces and stale advice; file count alone does
not justify deleting campaign code or frozen evidence.

| Candidate | Evidence and dependency boundary | Later success check |
|---|---|---|
| Regenerate `docs/research/current-experiment-evolution.md` from current records | NIGHT still says active/13 retained/wave3 running, whereas current campaign JSON says completed/17 allocations/12 full endpoints; DEADLINE and ROUND3-REPEAT are omitted. Renderer exists; audit currently checks structure/links, not generated freshness | Generated page matches canonical current campaign records; dated historical graph states remain visibly historical; rerun campaign audit |
| Correct FLIGHT's current retention label | Catalog says partial; September 24 closure and currently present full-retention raw include all 18 science curves plus controls/pilots. Sixteen closure-linked receipt hashes and 18 science endpoints checked here | Link the full-retention closure and distinguish source/array checks, platform-sensitive transition replay and remote mechanism checks; avoid saying every local replay passed |
| Narrow the guide's observational-data prohibition | `docs/agents/research-approach.md` lines 203–205 prohibit validated continuation values broadly. Fifteen unchanged-policy forecast labels are verified on five topology groups | Replace with fixed-policy forecasting versus unchosen intervention-value distinction; retain grouped held-out calibration and missing counterfactual caveats |
| Correct the EXP079/080 inference in current retrieval | Historical report attributes a full-action mismatch to horizon; raw shows rescue already beats archive at 90 s and current 240 s is absent | Add a current correction pointer/index annotation; preserve frozen historical report and protocol verdict rather than rewriting raw history |
| Preserve rule versions in the current contract boundary | Aug 7 strict public prose; Aug 19 permission change; September 22 local reconciliation. Current rules freshly pinned atSeptember 30 commit | Current guidance points to current upstream and keeps only a short dated-change lesson; avoid loading obsolete persona instructions as active law |
| Consolidate current `STATUS.md` | Current file is 338 lines and repeats detailed completed campaign narratives. The latest submitted artifact and closed retention are already known | Keep artifact identity, operational state, deadline, outstanding authority and concise evidence links; detailed scientific reasoning remains in dated review/catalog |
| Update the living paper's supported claims | `technical_report/main.tex` and its sections predate complete September 30 repeats and these attribution corrections | Replace stale claims with raw-linked, horizon-specific findings; mark conceptual figures versus measured plots; preserve public authorship and H100 uncertainty |
| Add one combined local operational fixture | Historical context→validator and optional telemetry→strict finalization failures escaped separate tests | Exercise real producer/import/extraction/finalization/admission seams locally before any later expensive authorized dependency chain; report the fixture's actual scope |

## Protected material and safe order

Keep submitted ZIPs, `.weco/`, negative raw, frozen source archives, immutable
manifests, prior gate verdicts and completed retention bundles. Historical prompts
and `research_artifact/PAPER.md` already have historical status; preserve indexed
evidence rather than loading them by default. New future methods should use safe
reusable surfaces without modifying source still bound by submitted artifacts.

The legacy usage ledger is referenced by deployment/accounting code and research
reports. Its historical reservations are not current scheduler state or a complete
project bill. Deleting it or treating its sum as a live allowance would break the
evidence boundary.

Three workflow-document deletions already appear in the starting dirty inventory.
They are unrelated pre-existing changes, not cleanup performed by this review.
No blanket deletion list is supported. Any later physical deletion requires a
specific dependency search against live imports, catalog links, source manifests
and submission membership first.

A surgical order is: correct active scientific advice; refresh current closure
records and generated views; then shorten current entry points. Recheck that
frozen raw/source hashes remain unchanged, review the actual cleanup diff read-only,
and run the narrow relevant checks plus the repository audit. Do not alter an old
gate or loosen exact identity to make a historical campaign look successful.

Proposed guide wording for the data boundary:

> Observed trajectories can label future improvement under the recorded unchanged
> policy. Validate forecasts on held-out topology groups and matched source/runtime
> scope. They do not identify outcomes for unchosen interventions; controlled
> branches or appropriately supported logged decisions address that different task.

The concrete underlying findings are in [corrections](corrections.md),
[coverage](coverage.md), [evolution](evolution.md) and [implementation](implementation.md).
