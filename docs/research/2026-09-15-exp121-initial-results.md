# EXP121 terminal receipt review

Evidence: `run_data/exp121/observation-20260915-122748.json`.
This review uses source-bound cluster worker validation receipts, not an
independent local revalidation of every raw trace and retained array.

Science2875932 and smoke2875931 COMPLETED0:0; exact queue empty.
All15blocks/30arms completed. Science144517seconds on2GPUs =80.287222GPUh;
smoke elapsed0. Terminal accounting debit remains pending closure validation.
Finished2026-09-15T06:31:25Z (08:31CEST /14:31Shanghai).

## Decisions

The budget-neutral selected continuation passed its mechanism/overhead gate
but failed the45min selection gate. C-minus-R on public8/10:
+0.0079169010 and+0.0004219250; mean+0.0041694130(worse).
C-minus-uniform mean is approximately-0.003174, short of required-0.01.
The early10min benefit did not survive this longer diagnostic horizon.
Do not claim a4h candidate negative: candidate4h tests were not launched.

The autonomous reference branch passed its fresh development gate and completed.
R=fixed64x24refinement; N=attributed native; S=submission213.

| Block | Topology | R loss | Paired control | Control loss |
|---|---|---:|---|---:|
|8|401|0.1775072124|N|0.1776820798|
|10|402|-0.4071136045|N|0.0009195508|
|12|403|-0.0219207509|N|0.2993688277|
|9|401|0.1673600435|S|0.1774898023|
|11|402|0.0597670526|S|0.1621264392|
|13|404|0.1542422627|S|0.3873216644|
|14|401,optimizer130102|0.1760770375|S|0.1762261088|

These are different native and213panels; do not pool them into a single matched
four-topology mean or treat the optimizer repeat as another independent topology.
Primary fresh optimizer130101, separate topology seeds401–404.

## Calibration warning and recommendation

Public3Rrepeat0.3460491373 versus0.4001186150: spread0.0540694776,
above the preregistered0.05limit. Native0.2110934555 and2130.1586653202
both beat those Rdiagnostics. Public cases are not fresh confirmation.
Fresh402same-seed Rrepeat differs0.4668806571, despite both beating their
respective paired controls. Shared-node timing, numerical trajectories and
other runtime effects require raw-trajectory investigation; cause not established.
No near-zero general mean or reliable superiority is established by one negative
endpoint. Final receipt explicitly withholds promotion.

Retain fixed refinement as a promising reference, reject this selected-probe
variant at its tested short horizon, and prioritize raw evidence validation and
repeat-variability diagnosis before any replacement campaign or upload.
Submission213 and reserved confirmation seeds remain untouched. No successor
was launched. EXP118/120local evidence/accounting obligations remain separate.
