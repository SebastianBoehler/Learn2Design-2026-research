# W3: three full initial panels and one complete repeat pair

At October 5, 2026, 12:44:28 Berlin, four new full 14,400-second arms passed
remote validation. All four now pass EXACT isolated local replay with their own
frozen validator. Original progress is **44/64 full arms**, W3 **12/16**.
The manager and all four lanes remain RUNNING. W4 remains PENDING; no W4 GPU
IDs are registered. This is scientific progress, not wave or allocation closure.

## Matched initial panels

Lower feasible endpoint loss is better. Each initial row has the same topology,
physical base and optimizer seed. N is the current submission, SGR the surrogate
anchor and NP the no-probe anchor.

| Fresh case | N | SGR | NP | Initial winner |
|---|---:|---:|---:|---|
| W3L1 | −0.03957059708256988 | 0.03974299538651116 | −0.03730391656545078 | N |
| W3L2 | 0.36768332187704034 | **0.03078524110097458** | 0.41377492150487016 | SGR |
| W3L3 | 0.25135472886651367 | 0.2929524888068451 | **0.20479057502454973** | NP |

W3L3 has topology seed417749881, optimizer303203 and base
`af68a9eef96b8cf791912552cfdd88036af30fec557da96e19b0fe1ab68c73b9`.
NP beats N by0.04656415384196394 on this case. Across these three completed
initial topologies, equal-topology means are N0.19315581788699468,
SGR0.12116024176477695 and NP0.1937538599879897. SGR has the lower partial
mean, while each method wins one case. One scheduled initial topology remains
unfinished. Three cases do not establish population ranking or component causality.

## Separate repeats and complete two-seed subset

| Repeat case | Optimizer seed | N | SGR | Pair status |
|---|---:|---:|---:|---|
| W3L1 |403201| −0.01286062174948647 | −0.045314137596763046 | Complete; SGR wins |
| W3L2 |403202| Unfinished | −0.13099496623978582 | Unpaired; no difference yet |

The W3L2 SGR repeat uses its initial topology59312562 and base
`eaa1345c6113a36b1d3c8fa60be7d2ad149632dd6ac8fe1085da1545a23d4eae`.
Its endpoint improves over its initial SGR seed by0.1617802073407604. That is
within-method seed variation, not a paired N-versus-SGR result. Do not impute N.
W3L1 remains the only complete repeat pair. Its repeat favors SGR by0.03245351584727658;
its two-seed means still favor N: N−0.026215609416028175 versus SGR−0.0027855711051259432.
Keep initial panels, repeat-only pairs and complete two-seed subsets separate.
Average seeds within each topology before equal topology weights. NP has no repeat.

## Full returns and measured mechanism

| Newly validated arm | Actual October5 return, Berlin | Best point before horizon |
|---|---|---:|
| W3L3 NP |12:27:42.438631|195.846 seconds|
| W3L3 N |12:41:27.109912|17.913 seconds|
| W3L3 SGR |12:41:25.779284|46.874 seconds|
| W3L2 SGR repeat |12:42:57.833228|41.425 seconds|

Both new SGR arms recorded five models and zero accepted proposals. W3L3 has
five physical trials and153.86483573913574 probe seconds; the W3L2 repeat has
four trials and161.9166226387024 probe seconds. All17 completed W1–W3 SGR
science arms accepted zero proposals. Physical trial execution is now observed
in these W3 arms, but acceptance remains zero. Neither count explains endpoint
differences or establishes surrogate component benefit. Preserve full horizons.

## Evidence and remaining execution

[New science retention](../../../run_data/october3-20261003/retention-20261005T1045/receipt.json)
hash-verifies67 result/driver files,75,529,960bytes and four EXACT own-frozen
validations. Earlier127 W3 science files remain preserved; all158 source files
remain hash-matched. Replay and analysis made zero new Objective calls.
[Current runtime retention](../../../run_data/october3-20261003/wave3-runtime-retention-20261005T1046/receipt.json)
verifies82 control/runtime files and21 actual A100/4CPU/32GiB-request environment
checks, own frozen infrastructure validation and20 scored clocks with entry0.
The N repeat runtime was captured before its scored clock; no start was inferred.

[Analysis](../../../run_data/october3-20261003/analysis-20261005T1048/analysis.json)
reconstructs12 complete curves with exact endpoints and topology/base/seed contexts.
[Full curves](../../../run_data/october3-20261003/analysis-20261005T1048/complete-curves.png).
[Preservation audit](../../../run_data/october3-20261003/wave3-third-preservation-20261005T1049.json).
[Initial exact observer](../../../run_data/october3-20261003/observations/heartbeat-20261005T1044.json).

Current full-stage scored clocks retained locally, October5 Berlin:
NP W3L4 starts12:32:15.953509, N W3L4 starts12:46:00.020897 and
SGR W3L4 starts12:46:01.595886. Their projected full horizons are16:32–16:46,
before actual return and own validation. W3L2 N repeat still requires its own
actual clock and full endpoint. W3 science bound stays October6 14:00;
W4 stays eligible October6 midnight, conditional on complete predecessor closure.
Final W4 bound remains October7 23:14:59, with retention through23:59:59.
W1/W2 closed use remains477955GPU seconds plus W3infra10; running bills stay open.
PBS/F5 are closed. Failed GHB remains retained; its repaired replacement is
unapproved and unsubmitted. No new scheduler action or execution-source edit occurred.
