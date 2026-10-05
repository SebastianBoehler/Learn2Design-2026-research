# Repaired fifth lane: complete and retained

Observed October 4, 2026 at **20:37:23 Berlin**. All three FIFTH3 jobs are
COMPLETED with exit `0:0`. All three full 14,400-second science arms and the
separate 600-second qualification reproduce exactly under their own frozen
validator in isolation. No new Objective evaluations were made for replay or
analysis. Submission 366 remains unchanged.

Frozen source:
`7f0b72f0dc7c24ba6c74573bcb70e4a15aab10631b35bf82696706af305a7dba`.
Scientific F5 ZIP:
`03f0aadade61bcd39029302e226209c3e8cb928769683463db337bd6ec757f27`.

## Individual results and comparison

Lower feasible loss is better. S1/S2 match the historical W1 topology, base,
optimizer seed and full horizon. Execution sources and allocation dates differ.
H10 has no matching baseline and remains a separate descriptive case.

| Full case | N — submitted reference | SGR — exact surrogate anchor | NP — no-probe anchor | F5 — repaired pilot |
|---|---:|---:|---:|---:|
| Selected W1L1, optimizer303001 | -0.0304064000 | 0.1548275672 | 0.1154975687 | 0.2489751963 |
| Selected W1L2, optimizer303002 | 0.3959430272 | 0.3848623297 | -0.0292754080 | 0.4107386338 |
| Ten-source H10, optimizer503003 | — | — | — | 0.3310533034 |

F5 loses to all three matching anchors on both selected contexts. The combined
policy's mechanisms executed, but these runs show no endpoint advantage on the
two matched cases. They do not identify which component helped or hurt, establish
a population ranking, or justify replacing the submission. Do not pool H10 with
selected contexts to claim a comparative mean. Keep the approved original schedule.
[First selected context](fifth-lane-first-results-20261004.md).
[Second selected context](fifth-lane-second-results-20261004.md).

## Final ten-source case

F5-S3 used topology143798382, optimizer503003 and base
`dfb0b92f38f573786c0350b83d68746f9c01f8a53c653fde739f86718b085a45`.
Its exact full endpoint is **0.3310533034481628**. Actual scored start was
16:09:13.602573 Berlin; actual return was **20:09:15.120186**. The best feasible
point arrived at14,347.009885788 scored seconds, **52.990114 seconds before
horizon**. All119,052 recorded value samples stayed within the scored horizon;
105,836 were feasible. The complete curve improves through late optimization.

Each full science case recorded four events,100 direct trials,64 archive
evaluations, eight new feasible insertions improving their evaluated parents,
zero archive clone insertions and four verified actual age-one updates. S3's
probe time was51.169978 seconds. This extends full-horizon mechanism execution
to one ten-source context. Parent improvement and successful continuation do
not prove a better final endpoint than a baseline. The short qualification is
excluded from full-science comparison; its different optimizer seed also prevents
using it as a matched H10 baseline.

## Exact terminal accounting

| Allocation | Exact job | Actual Berlin start → end | GPU seconds |
|---|---:|---|---:|
| Infrastructure | 2939343 | October4 07:41:24 → 07:41:34 | 10 |
| GPU lane | 2939344 | October4 07:41:39 → 20:09:21 | 44,862 |
| CPU manager | 2939342 | October4 07:41:22 → 20:09:22 | 0 |

The repaired campaign used **44,872 GPU seconds =12.464444 GPU hours**, including
infrastructure, qualification, preparation and validation. The first failed pilot
used871 seconds with zero full science arms. Cumulative actual pilot use is
**45,743 seconds =12.706389 GPU hours**, below the53,911-second pilot ceiling.
The expired FIFTH2 plan remains unlaunched and authorization FALSE. The repaired
pilot ended before its Slurm and scientific cutoffs. No extension occurred.

## Retained closure

[Final science retention](../../../run_data/fifth-20261004/science-retention-20261004T1838/receipt.json)
verifies29 new result/driver files totaling48,259,019 bytes and exact isolated
own-frozen replay. Three science snapshots preserve87 result/driver files;
qualification separately preserves29. The90 execution-source files remain verified.
Raw, traces, method arrays, optimizer state, checkpoints, continuation evidence,
logs, driver and the own validator are locally retained with matching hashes.

[Terminal retention](../../../run_data/fifth-20261004/terminal-retention-20261004T1841/receipt.json)
verifies60 allocation files, including previously retained overlaps. Exact
ledger/source/nonce/cluster/user/account/partition/QOS and terminal accounting
match. The own frozen terminal checks, driver hash manifests, four stage rows,
manager closure and actual A100/4CPU/32GiB-request/environment/runtime clocks pass.
A preliminary local closure-check draft expected a nonexistent validation
`files` field and stopped after transfer. Its snapshot is preserved at1839;
the corrected read-only check used a fresh1841 path. Scientific replay passed.

[H10 analysis](../../../run_data/fifth-20261004/analysis-20261004T1841/analysis.json)
reconstructs the complete curve and exact endpoint without new Objective calls.
[H10 curve](../../../run_data/fifth-20261004/analysis-20261004T1841/complete-curves.png).
The earlier S1/S2 analyses retain eight complete matched curves; H10 adds one.
[Preservation checks](../../../run_data/fifth-20261004/final-preservation-20261004T1845.json)
bind all old/current/retained source bundles, submitted366 ZIP, retained hashes,
nine complete curve endpoints and local document links.

The original W1/W2 campaign remains32/64 full arms closed and retained. At
20:37:24 Berlin, W3/W4 managers2937160/2937161 remain PENDING. Eligibility on
October5/6 midnight does not guarantee GPU starts; own admission checks still apply.
[Original W2 closure](wave2-results.md).
[Pilot exact observation](../../../run_data/fifth-20261004/observations/heartbeat-20261004T1837.json).
[Original exact observation](../../../run_data/october3-20261003/observations/heartbeat-20261004T1837.json).
[Scope and authorization](fifth-lane-relaunch-20261004.md).
The October7 monitor stays active for the original campaign. No retry,
replacement, released-job cancellation, upload, commit/push or cleanup occurred.

[Full repository and evidence audit](../../../run_data/fifth-20261004/final-audit-20261004T1845.json)
passes2,149 tests with three expected fixture warnings. Artifact, doctor,
23-campaign graph, compilation, diff, all frozen/retained/historical sources,
submitted366 ZIP, retained file hashes and nine complete curve endpoints pass.
