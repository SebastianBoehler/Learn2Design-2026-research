# October 4: W2 complete and retained

At October4 17:07:21 Berlin, W2's manager, infrastructure and four GPU lanes
are COMPLETED exit0:0. All16 full14400-second science arms and five separate
qualifications reproduce locally under their own frozen validator. Original
campaign32of64 full arms are now validated; W3/W4 remain conditional and pending.
Submission366, the approved schedule and frozen execution sources are unchanged.

## Complete initial fresh panel

Lower feasible endpoint loss is better. N is the current submitted policy;
SGR is the exact repaired physics-guided anchor; NP is the exact no-probe control.
Each row uses the same topology/base and initial optimizer seed across methods.
These four topologies were drawn without filtering their outcomes.

| Case | Topology seed | Optimizer seed | N | SGR | NP | Winner |
|---|---:|---:|---:|---:|---:|---|
| W2L1 |1915248906|303101|0.16345920015462073|0.1619679953448316|0.17773883078655664|SGR|
| W2L2 |117353019|303102|0.35785467324170567|0.36422431476968653|0.43376835332054625|N|
| W2L3 |570892381|303103|0.41458751136521005|0.35755423762096|-0.22011561579289027|NP|
| W2L4 |1525717631|303104|0.26979740585042616|0.20441866989913282|0.3530083659981721|SGR|
| Equal-topology mean |||0.3014246976529906|0.27204130440865276|0.18609998357809618|NP|

NP leads the mean, influenced by W2L3. Omitting L3 favors SGR:
N0.2637037597489175, SGR0.24353699333788367, NP0.321505183368425.
The completed L4 therefore changes the earlier partial-panel sensitivity: the
mean winner without L3 is now SGR. Omitting any other case retains NP's lead.
Every leave-one-topology-out W2 initial mean favors SGR over N. Retain the valid
L3 result and report this influence; four cases do not establish population ranking.

## Separate paired repeats

NP has no second seed. These repeats add seed replication on L1/L2, not new
topologies. Keep this stream separate from the four-case initial mean.

| Case | Repeat optimizer seed | N | SGR | SGR minus N |
|---|---:|---:|---:|---:|
| W2L1 |403101|0.19655275476934278|0.3203874935036373|0.12383473873429454|
| W2L2 |403102|0.32987828797472996|0.3638666455135365|0.03398835753880653|
| Repeat-only equal-topology mean ||0.26321552137203635|0.3421270695085869|0.07891154813655055|

N wins both repeat pairs; L1 reverses its initial ordering. Average the two
seeds within each topology before assigning equal topology weights:
L1 N0.18000597746198177/SGR0.24117774442423445;
L2 N0.3438664806082178/SGR0.36404548014161153.
This two-seed subset mean is N0.2619362290350998 versus SGR0.302611612282923.
Both W1 repeats favored SGR, whereas both W2 repeats favor N. Seed/context
stability remains unresolved; allocation differences prevent isolated seed or
component causality. Keep the approved coverage and repeat schedule.

## Mechanisms and complete curves

All12 completed SGR science arms across W1/W2 accepted zero proposals. W2L4
records5 models,0 physical trials and135.503000 probe seconds. Endpoint margins
do not establish insertion benefit or probe causality.
N and SGR's L4 best points arrived3.706/3.941 seconds before the horizon;
NP's arrived57.000 seconds before. N's L2 repeat best arrived131.127 seconds
before its horizon. N's initial L2 best arrived1.527 seconds before the horizon.
Preserve complete four-hour horizons; prefixes cannot reject four-hour families.
Sixteen complete curves reproduce exact endpoints without new Objective calls.

![Complete W2 curves](../../../run_data/october3-20261003/analysis-20261004T1508/complete-curves.png)

## Exact terminal accounting and succession

All times below are actual October4 Europe/Berlin. GPU seconds include preparation,
qualification and validation within allocations, not only scored science time.

| Role | Exact job | Start | End | GPU seconds |
|---|---:|---|---|---:|
| Infrastructure |2939071|00:00:06|00:00:16|10|
| P0 paired repeats |2939072|00:00:21|16:45:57|60336|
| P1 N |2939073|00:00:21|16:32:31|59530|
| P2 SGR |2939074|00:12:51|16:44:39|59508|
| P3 NP |2939075|00:23:03|16:54:46|59503|
| CPU manager |2937159|00:00:02|16:54:51|0|
| W2 aggregate ||||238887|

W2 used66.3575 GPU hours. W1+W2 used477955 GPU seconds=132.765278 GPU hours,
within the independent1120560-second original ceiling. The separate fifth lane's
bill remains separate. Own frozen terminal identity, nonce, source, runtime,
scientific result/driver and W2 predecessor closure checks pass read-only locally.
W2 passes the predecessor gate for W3; future admission still requires its own
infrastructure, qualification, resource and latest-start checks.

At the fresh17:41 Berlin observation W3 manager2937160 and W4 manager2937161
remain PENDING, eligible October5/6 midnight. No future GPU IDs are inferred.
Remaining32 science arms/eight topologies stay planned. Science finish bounds:
W3 October6 14:00; W4 October7 23:14:59, with final45min retention. Eligibility
is not a guaranteed GPU start. Managers retain and validate remotely without SSH.
FIFTH3 manager2939342/GPU2939344 remain RUNNING on F5-S3 at17:41, with two
full arms locally validated. Its20:09:13.602573 projected full horizon precedes
actual return/validation; H10 has no matching baseline. Campaign monitoring stays active.

## Retained evidence

Frozen source2c174791328f1f9dbf1a73d4b55821d6576754f3b46197d8547727e117b6efbc;
exact target mlcloud-galvani/galvani/gfh527/gehler/a100-galvani/normal. The158
frozen execution-source files remain retained. No new Objective calls, scheduler
mutations, retries, cancellations, uploads, source edits or authority extensions.

- [Final three science arms:47 hash-matched files,3 exact own validations](../../../run_data/october3-20261003/retention-20261004T1508/receipt.json).
- [Full W2 terminal retention:184 allocation files and own succession checks](../../../run_data/october3-20261003/wave2-terminal-retention-20261004T1508/receipt.json).
- [All16 curves, exact contexts, endpoints, means and sensitivity](../../../run_data/october3-20261003/analysis-20261004T1508/analysis.json).
- [Source, submitted ZIP,254 science/184 allocation hashes and16 exact curve checks](../../../run_data/october3-20261003/wave2-preservation-20261004T1544.json).
- [Final observer](../../../run_data/october3-20261003/observations/heartbeat-20261004T1537.json).
- [Prior N closure](wave2-n-complete.md), [third panel](wave2-third-results.md), [second panel](wave2-second-results.md), [first panel](wave2-first-results.md), [startup/qualifications](wave2-startup.md).

Six science snapshots retain254 result/driver files and all16 full arms.
Earlier qualification/runtime snapshots remain preserved. Old failed campaigns,
expired unlaunched fifth plan, submitted366 ZIP and all old raw remain preserved.

[Full repository audit](../../../run_data/october3-20261003/wave2-audit-20261004T1544.json):
2149 tests passed,3 expected fixture warnings,153.80seconds. Artifact, doctor,
23-campaign graph, compile and diff checks pass; source preservation and all16
complete curve endpoints pass with zero new Objective calls.
