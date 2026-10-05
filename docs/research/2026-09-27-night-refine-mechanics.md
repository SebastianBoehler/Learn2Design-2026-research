# Overnight mechanics qualification

All four600s mechanics checks completed and passed source-bound local validation.
These are nominal14400s prefixes. No four-hour performance result exists yet.

|Method / case|Job|Charged operator seconds|Derivative compile seconds|Direct best gain in probe|
|---|---:|---:|---:|---:|
|P / C2|2921247|3.963|—|0.000538|
|P / C3|2921248|3.553|—|0.008611|
|Q / C2|2921249|107.481|78.346|0.014954|
|Q / C3|2921250|98.696|70.088|0.004305|

All four initial populations match retained S exactly. Every probe preserved
native x/m/v/age/best_x/best_merit arrays. Both P operators accepted actually
feasible source-power trials within100s; both Q operators passed all four measured
logit directional checks and accepted feasible trials within240s.

Q C2 rejected its second trial for negative actual gain, shrank.02→.005,
then improved feasibly. Q C3 also reduced its radius, ending at.00125.
This supports the intended adaptive mechanism and repairs the previous failure
to obtain a consistent directional check. It does not isolate which repair caused
success, establish whole-policy non-regression, or rank four-hour performance.

Exact raw hashes remain mandatory. Local power reconstruction uses the frozen
numerical tolerance; all four mechanics revalidated successfully. Native S
screen-warmup memory recovery occurred before logging, exactly as in the preserved
baseline; this is not a failed allocation or a new recovery policy.

[Raw summary and receipt hashes](../../run_data/night-refine/mechanics-summary.json),
[frozen full decision](../../run_data/night-refine/decision.json),
[launch record](2026-09-27-night-refine-launch.md).

Source`eeae3efecbc5d9f9c83842a20868611f5c7bd542f8dacac8137f87801201c71e`.
