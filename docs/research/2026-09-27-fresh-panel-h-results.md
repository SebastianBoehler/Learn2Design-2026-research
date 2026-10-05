# Fresh public H panel: mixed transfer and one finalization failure

Observed September 27, 2026 at 00:49 Berlin. This is a public A100
development comparison against the retained submission-213 (`S`) controls,
not the hidden Round 3 evaluation. The [frozen H protocol](../../lab/fresh_panel_h/preregistration.md)
and [control identities](../../lab/fresh_panel_h/controls.json) fix the four
topologies, seeds, bases, four-hour budget and H-minus-S endpoint in advance.

## Terminal and raw accounting

All four H smoke jobs completed `0:0`. Full H jobs 2917911, 2917921 and
2917926 completed `0:0`; 2917916 ended `FAILED 1:0`. The exact-ID
[terminal/raw receipt](../../run_data/fresh-panel-h/terminal-retention-20260927.json)
binds allocation logs, smoke artifacts, source
`fd2a77ee944c702a3d3a409a401e4dcf165eb10472634357084c7c5cf0107bd0`,
and local file hashes. The three completed full arms have source-bound
[H1](../../run_data/fresh-panel-h/retention-arm-1.json),
[H5](../../run_data/fresh-panel-h/retention-arm-5.json), and
[H7](../../run_data/fresh-panel-h/retention-arm-7.json) validation receipts.
H3's 305 raw files, including its full curve and 302 readable NPZ files, are
retained under `run_data/fresh-panel-h/retained-20260927/arms/3`.

| Lane | H job | S feasible loss | H feasible loss | H − S | Evidence |
|---:|---:|---:|---:|---:|---|
| 0 | 2917911 | 0.177908 | 0.122214 | −0.055695 | Valid full arm |
| 1 | 2917916 | 0.107397 | 0.225557 | +0.118159 | Curve only; final result failed |
| 2 | 2917921 | 0.181263 | −0.158381 | −0.339644 | Valid full arm |
| 3 | 2917926 | 0.169773 | 0.411396 | +0.241623 | Valid full arm |

Lower is better. The mean H-minus-S across the **three validated** pairs is
−0.051239, with worst validated harm +0.241623. Including H3's provisional
curve endpoint gives −0.008889 across four cases, but this is **not** a
validated four-case endpoint or a preregistered success gate. H1, H5 and H7
scored 14,400.969, 14,400.681 and 14,401.179 seconds respectively. H3's
last curve sample is 14,399.901 seconds and its best feasible curve loss is
0.225557. No H3 `result.json` or `validated.json` exists.

The [four matched best-feasible curves](figures/2026-09-27-fresh-panel-h-curves.pdf)
show the full four-hour trajectories from minute 15 onward on a shared loss
scale. A [PNG preview](figures/2026-09-27-fresh-panel-h-curves.png) is also
available; H3 is dashed to mark its provisional finalization state.

## Why H3 failed after nearly all scoring

The terminal stack ends in strict `json.dumps(..., allow_nan=False)` while
writing `result.json`: `ValueError: Out of range float values are not JSON
compliant: nan`. H3's `power-stage-06.npz` has an empty direction. Replaying
the recorded model through the frozen direction function returns
`no_predicted_gain`. The frozen profile code wrote `np.nan` as
`predicted_gain` when no direction existed. The other three H arms have no
empty-direction stage. These observations identify the likely offending
field; the lost in-memory result row prevents a byte-exact confirmation.
The GPU OOM warnings in the log precede the complete curve and are not the
terminal exception. No frozen job or raw file was modified or retried.

For future bundles, the live profile code now writes `null` for absent
prediction and checks any computed prediction for finiteness. The live
worker also writes a source-bound `serialization-failure.json` naming
nonfinite field paths if final JSON serialization fails, then preserves the
nonzero exit. These future-only edits do not retroactively validate H3.

## Interpretation and next decision

H's local power mechanism engaged on every validated case: 8/16, 11/16 and
9/16 model stages accepted a feasible, sensitivity-improving trial on H1,
H5 and H7. Yet H7 finished 0.241623 worse than S. A locally favorable power
step therefore did not guarantee a better final search trajectory. H5's
large gain is real on its matched case, but H1's small gain and H7's harm
do not support replacing submission 213. H3's provisional harm reinforces
caution. Paired endpoints measure the **whole policy effect**, not the causal
effect of any one accepted power move; path changes, topology response and
remaining search time are competing explanations.

The curves show the split plainly: S has a sharp improvement around hour
1.2–1.6 on lanes 1 and 3 that H never matches; H instead has a late
breakthrough after hour 2 on lane 2. This is evidence of different search
trajectories, not proof that a particular power stage caused or prevented
either breakthrough.

Before spending another full-budget wave, inspect H5 versus H7 trajectories,
power-stage acceptance and feasibility near their winning designs. Choose
one falsifiable change and compare it prospectively with S on public cases
that were not used to tune it. Preserve the validated three-pair result and
H3's provisional prefix separately; no official Round 3 claim follows.
